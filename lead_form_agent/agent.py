"""Core LeadFormAgent orchestration module."""

from __future__ import annotations

import asyncio
import logging
import os
import random
import time
from dataclasses import dataclass
from typing import Any, Callable

from playwright.async_api import Browser, Error as PlaywrightError
from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError
from playwright.async_api import Playwright, async_playwright
from pydantic import BaseModel, Field

from .field_mapper import FieldMapper
from .form_detector import FormDetector, FormField
from .screenshot_manager import ScreenshotManager

logger = logging.getLogger(__name__)

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


class FormNotFoundError(RuntimeError):
    """Raised when no form fields are detected on target page."""


class FormFillResult(BaseModel):
    """Represents final execution status for one form fill attempt."""

    success: bool
    fields_filled: list[str] = Field(default_factory=list)
    skipped_fields: list[str] = Field(default_factory=list)
    screenshot_paths: list[str] = Field(default_factory=list)
    model_response_time_ms: float | None = None
    message: str | None = None


@dataclass(slots=True)
class _BrowserSettings:
    headless: bool
    user_agent: str


class LeadFormAgent:
    """AI-enabled Playwright agent that fills lead forms robustly."""

    def __init__(
        self,
        *,
        openai_api_key: str | None = None,
        headless: bool | None = None,
        user_agent: str | None = None,
        screenshot_dir: str = "screenshots",
        request_delay_min: float = 0.3,
        request_delay_max: float = 0.8,
        status_callback: Callable[[str], None] | None = None,
        screenshot_callback: Callable[[str], None] | None = None,
    ) -> None:
        resolved_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if not resolved_key:
            raise ValueError("OPENAI_API_KEY is required.")

        self._settings = _BrowserSettings(
            headless=self._resolve_headless(headless),
            user_agent=user_agent or os.getenv("DEFAULT_USER_AGENT", DEFAULT_USER_AGENT),
        )
        self._detector = FormDetector()
        self._mapper = FieldMapper(api_key=resolved_key)
        self._screenshots = ScreenshotManager(screenshot_dir)
        self._request_delay_min = max(0.1, min(request_delay_min, request_delay_max))
        self._request_delay_max = max(self._request_delay_min, request_delay_max)
        self._status_callback = status_callback
        self._screenshot_callback = screenshot_callback

    async def fill_form(self, url: str, lead_data: dict[str, Any]) -> FormFillResult:
        """
        Navigate to target URL, detect fields, map data, and attempt to fill.

        Returns:
            FormFillResult with status, details, and screenshot references.
        """
        logger.info("Starting form fill on %s", url)
        self._emit_status("Launching browser context...")
        screenshot_paths: list[str] = []
        fields_filled: list[str] = []
        skipped_fields: list[str] = []
        model_response_time_ms: float | None = None

        async with async_playwright() as playwright:
            browser = await self._launch_browser(playwright)
            context = await browser.new_context(user_agent=self._settings.user_agent)
            page = await context.new_page()
            initial_url = ""

            try:
                self._emit_status("Navigating to target page...")
                await page.goto(url, wait_until="domcontentloaded", timeout=45000)
                await page.wait_for_timeout(500)
                initial_url = page.url
                screenshot_paths.append(await self._capture_screenshot(page, "page_loaded"))

                self._emit_status("Analyzing page and detecting fields...")
                fields = await self._detector.detect_fields(page)
                if not fields:
                    raise FormNotFoundError(f"No form fields found on page: {url}")

                field_label_candidates = [self._best_label(f) for f in fields]
                data_keys = list(lead_data.keys())
                self._emit_status("Gemini mapping fields...")
                model_start = time.perf_counter()
                raw_mapping = await self._mapper.get_mapping(field_label_candidates, data_keys)
                model_response_time_ms = (time.perf_counter() - model_start) * 1000
                label_to_data_key = {
                    label.strip().lower(): key for key, label in raw_mapping.items() if label
                }

                for field in fields:
                    label = self._best_label(field)
                    match_key = label_to_data_key.get(label.lower())
                    if not match_key:
                        skipped_fields.append(label)
                        continue

                    value = lead_data.get(match_key)
                    if value is None or str(value).strip() == "":
                        skipped_fields.append(label)
                        continue

                    self._emit_status(f"Simulating mouse movement for: {label}")
                    filled = await self._fill_field_with_retries(page, field, value)
                    if filled:
                        fields_filled.append(f"{match_key}->{label}")
                    else:
                        skipped_fields.append(label)

                screenshot_paths.append(await self._capture_screenshot(page, "after_fill"))
                self._emit_status("Attempting to submit form...")
                await self._attempt_submit(page, fields)
                self._emit_status("Evaluating submission success signals...")
                success = await self._detect_success(page, initial_url)
                if success:
                    screenshot_paths.append(await self._capture_screenshot(page, "success_state"))
                message = "Form submission success detected." if success else "No success signal detected."

                return FormFillResult(
                    success=success,
                    fields_filled=fields_filled,
                    skipped_fields=skipped_fields,
                    screenshot_paths=screenshot_paths,
                    model_response_time_ms=model_response_time_ms,
                    message=message,
                )
            except Exception as exc:
                logger.exception("Form fill failed: %s", exc)
                self._emit_status(f"Execution failed: {exc}")
                try:
                    screenshot_paths.append(await self._capture_screenshot(page, "error_state"))
                except Exception as screenshot_exc:  # pragma: no cover
                    logger.warning("Failed to capture error screenshot: %s", screenshot_exc)
                return FormFillResult(
                    success=False,
                    fields_filled=fields_filled,
                    skipped_fields=skipped_fields,
                    screenshot_paths=screenshot_paths,
                    model_response_time_ms=model_response_time_ms,
                    message=f"Error: {exc}",
                )
            finally:
                await context.close()
                await browser.close()

    async def _fill_field_with_retries(
        self, page: Page, field: FormField, value: Any, retries: int = 3
    ) -> bool:
        text_value = str(value).strip()
        if not text_value:
            return False

        for attempt in range(1, retries + 1):
            try:
                await self._human_delay()
                await self._random_mouse_movement(page)
                await self._fill_using_primary_strategy(field, text_value)
                return True
            except Exception as exc:
                logger.debug("Primary fill failed (attempt=%d): %s", attempt, exc)
                alternatives = (
                    self._fill_click_then_type,
                    self._fill_via_keyboard_insert,
                    self._fill_via_evaluate,
                )
                for alt_strategy in alternatives:
                    try:
                        await self._human_delay()
                        await self._random_mouse_movement(page)
                        await alt_strategy(field, text_value)
                        return True
                    except Exception as alt_exc:
                        logger.debug(
                            "Alternative strategy %s failed: %s",
                            alt_strategy.__name__,
                            alt_exc,
                        )
        return False

    async def _fill_using_primary_strategy(self, field: FormField, value: str) -> None:
        element_type = (field.input_type or "").lower()
        tag_name = (field.tag_name or "").lower()

        if tag_name == "select":
            await field.element.select_option(label=value)
            return
        if element_type == "checkbox":
            should_check = value.lower() in {"true", "yes", "1", "on", "checked"}
            await field.element.set_checked(should_check)
            return
        if element_type == "radio":
            await field.element.check()
            return
        await field.element.fill(value)

    async def _fill_click_then_type(self, field: FormField, value: str) -> None:
        await field.element.click(timeout=5000)
        await field.element.press("ControlOrMeta+A")
        await field.element.type(value, delay=random.randint(35, 95))

    async def _fill_via_keyboard_insert(self, field: FormField, value: str) -> None:
        await field.element.focus()
        await field.element.press("ControlOrMeta+A")
        await field.element.press("Backspace")
        await field.element.type(value, delay=random.randint(25, 80))

    async def _fill_via_evaluate(self, field: FormField, value: str) -> None:
        await field.element.evaluate(
            """
            (element, valueArg) => {
              element.value = valueArg;
              element.dispatchEvent(new Event("input", { bubbles: true }));
              element.dispatchEvent(new Event("change", { bubbles: true }));
            }
            """,
            value,
        )

    async def _detect_success(self, page: Page, start_url: str) -> bool:
        try:
            await page.wait_for_load_state("networkidle", timeout=2500)
        except PlaywrightTimeoutError:
            pass

        if start_url and page.url != start_url:
            logger.info("Success signal: URL changed from %s to %s", start_url, page.url)
            return True

        success_markers = [
            "thank you",
            "thanks for",
            "successfully submitted",
            "submission received",
            "your response has been recorded",
        ]
        body_text = (
            await page.locator("body").inner_text(timeout=4000)
            if await page.locator("body").count() > 0
            else ""
        ).lower()
        found = any(marker in body_text for marker in success_markers)
        if found:
            logger.info("Success signal: thank-you/success message found in page body.")
        return found

    async def _attempt_submit(self, page: Page, fields: list[FormField]) -> None:
        """Best-effort submit action with multiple strategies."""
        submit_selectors = [
            "button[type='submit']",
            "input[type='submit']",
            "button:has-text('Submit')",
            "button:has-text('Send')",
            "button:has-text('Get Started')",
            "button:has-text('Request')",
        ]
        for selector in submit_selectors:
            locator = page.locator(selector).first
            try:
                if await locator.count() > 0 and await locator.is_visible():
                    await self._human_delay()
                    await locator.click(timeout=3000)
                    return
            except Exception:
                continue

        # Fallback: press Enter on the last fillable field.
        if fields:
            try:
                await fields[-1].element.press("Enter")
            except Exception:
                logger.debug("Fallback submit via Enter failed.")

    async def _random_mouse_movement(self, page: Page) -> None:
        viewport = page.viewport_size or {"width": 1280, "height": 720}
        width = max(300, int(viewport["width"]))
        height = max(200, int(viewport["height"]))
        x = random.randint(20, width - 20)
        y = random.randint(20, height - 20)
        steps = random.randint(6, 20)
        try:
            await page.mouse.move(x, y, steps=steps)
        except PlaywrightError:
            logger.debug("Mouse move skipped due to page state.")

    async def _human_delay(self) -> None:
        await asyncio.sleep(random.uniform(self._request_delay_min, self._request_delay_max))

    @staticmethod
    def _best_label(field: FormField) -> str:
        for candidate in (
            field.label_text,
            field.aria_label,
            field.placeholder,
            field.name,
            field.element_id,
        ):
            if candidate and candidate.strip():
                return candidate.strip()
        return "unlabeled_field"

    @staticmethod
    def _resolve_headless(headless: bool | None) -> bool:
        if headless is not None:
            return headless
        env_value = os.getenv("HEADLESS", "true").strip().lower()
        return env_value not in {"false", "0", "no", "off"}

    def _emit_status(self, message: str) -> None:
        logger.info(message)
        if self._status_callback is not None:
            try:
                self._status_callback(message)
            except Exception:  # pragma: no cover
                logger.debug("Status callback failed for message: %s", message)

    async def _capture_screenshot(self, page: Page, name: str) -> str:
        """Capture screenshot and emit callback for real-time UIs."""
        path = str(await self._screenshots.save(page, name))
        if self._screenshot_callback is not None:
            try:
                self._screenshot_callback(path)
            except Exception:  # pragma: no cover
                logger.debug("Screenshot callback failed for %s", path)
        return path

    async def _launch_browser(self, playwright: Playwright) -> Browser:
        """
        Launch browser with resilient fallbacks for local environments.

        Strategy:
        1) Chromium with installed Chrome channel (more stable on some macOS setups)
        2) Bundled Chromium with requested headless mode
        3) Bundled Chromium in headed mode as final fallback
        """
        attempts: list[dict[str, Any]] = [
            {"headless": self._settings.headless, "channel": "chrome"},
            {"headless": self._settings.headless},
        ]
        if self._settings.headless:
            attempts.append({"headless": False})

        last_error: Exception | None = None
        for opts in attempts:
            try:
                self._emit_status(
                    f"Launching browser (headless={opts.get('headless')}, channel={opts.get('channel', 'default')})..."
                )
                return await playwright.chromium.launch(**opts)
            except Exception as exc:
                last_error = exc
                logger.warning("Browser launch attempt failed with options=%s: %s", opts, exc)

        if last_error is None:
            raise RuntimeError("Browser launch failed with unknown error.")
        raise RuntimeError(f"Failed to launch browser after retries: {last_error}")

