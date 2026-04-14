"""Screenshot management for LeadFormAgent."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from re import sub
from typing import Any

from playwright.async_api import Page

logger = logging.getLogger(__name__)


class ScreenshotManager:
    """Persist Playwright screenshots with consistent naming."""

    def __init__(self, output_dir: str | Path = "screenshots") -> None:
        self.output_dir = Path(output_dir).expanduser().resolve()
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.debug("Screenshot output directory set to %s", self.output_dir)

    async def save(
        self,
        page: Page,
        name: str,
        *,
        full_page: bool = True,
        metadata: dict[str, Any] | None = None,
    ) -> Path:
        """
        Capture and save a screenshot from a Playwright page.

        Returns:
            Path: Absolute path to the saved screenshot file.
        """
        safe_name = self._sanitize(name)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        file_name = f"{timestamp}_{safe_name}.png"
        file_path = self.output_dir / file_name

        await page.screenshot(path=str(file_path), full_page=full_page)
        logger.info("Saved screenshot: %s", file_path)
        if metadata:
            logger.debug("Screenshot metadata for %s: %s", file_name, metadata)
        return file_path

    @staticmethod
    def _sanitize(value: str) -> str:
        cleaned = sub(r"[^a-zA-Z0-9._-]+", "_", value.strip())
        return cleaned[:120] or "screenshot"
