"""Form field detection utilities for LeadFormAgent."""

from __future__ import annotations

import logging
from typing import Any

from playwright.async_api import ElementHandle, Page
from pydantic import BaseModel, ConfigDict

logger = logging.getLogger(__name__)


class FormField(BaseModel):
    """Represents a discovered form control and associated metadata."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    element: ElementHandle
    label_text: str | None = None
    placeholder: str | None = None
    name: str | None = None
    element_id: str | None = None
    aria_label: str | None = None
    tag_name: str | None = None
    input_type: str | None = None


class FormDetector:
    """Detect input controls and infer user-facing metadata."""

    _FIELD_SELECTOR = "input:not([type='hidden']), select, textarea"

    async def detect_fields(self, page: Page) -> list[FormField]:
        """Scan the page and return detected fields with metadata."""
        handles = await page.query_selector_all(self._FIELD_SELECTOR)
        logger.info("Detected %d candidate form elements", len(handles))

        fields: list[FormField] = []
        for handle in handles:
            metadata = await self._extract_metadata(handle)
            field = FormField(
                element=handle,
                label_text=self._clean(metadata.get("label_text")),
                placeholder=self._clean(metadata.get("placeholder")),
                name=self._clean(metadata.get("name")),
                element_id=self._clean(metadata.get("element_id")),
                aria_label=self._clean(metadata.get("aria_label")),
                tag_name=self._clean(metadata.get("tag_name")),
                input_type=self._clean(metadata.get("input_type")),
            )
            fields.append(field)

        logger.info("Returning %d normalized form fields", len(fields))
        return fields

    async def _extract_metadata(self, handle: ElementHandle) -> dict[str, Any]:
        """Extract metadata for one element from the browser context."""
        metadata = await handle.evaluate(
            """
            (element) => {
              const normalize = (value) => {
                if (value === null || value === undefined) return null;
                const trimmed = String(value).trim();
                return trimmed.length ? trimmed : null;
              };

              const labels = element.labels
                ? Array.from(element.labels).map((l) => normalize(l.textContent)).filter(Boolean)
                : [];

              let labelText = labels.length ? labels.join(" ") : null;
              if (!labelText) {
                const wrapperLabel = element.closest("label");
                if (wrapperLabel) {
                  labelText = normalize(wrapperLabel.textContent);
                }
              }

              return {
                label_text: labelText,
                placeholder: normalize(element.getAttribute("placeholder")),
                name: normalize(element.getAttribute("name")),
                element_id: normalize(element.getAttribute("id")),
                aria_label: normalize(element.getAttribute("aria-label")),
                tag_name: normalize(element.tagName ? element.tagName.toLowerCase() : null),
                input_type: normalize(element.getAttribute("type")),
              };
            }
            """
        )
        if not isinstance(metadata, dict):
            logger.debug("Unexpected metadata shape; returning empty dict")
            return {}
        return metadata

    @staticmethod
    def _clean(value: Any) -> str | None:
        if value is None:
            return None
        text = str(value).strip()
        return text or None

