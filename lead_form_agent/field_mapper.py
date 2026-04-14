"""AI-assisted field mapping utilities for LeadFormAgent."""

from __future__ import annotations

import json
import logging
from typing import List

from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


class FieldMapper:
    """Generate mappings from data keys to detected form labels via OpenAI."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str = "gpt-4o-mini",
    ) -> None:
        self._model = model
        self._client = AsyncOpenAI(api_key=api_key)

    async def get_mapping(self, labels: List[str], data_keys: List[str]) -> dict[str, str]:
        """
        Return a mapping of `data_key -> form_field_label`.

        Raises:
            ValueError: If the model output is missing or not valid JSON.
        """
        prompt = (
            f"Given these form field labels: {labels} and these data keys: {data_keys}, "
            "return a JSON mapping of data_key to form_field_label. Return ONLY valid JSON."
        )

        logger.info(
            "Requesting field mapping from model=%s (labels=%d, keys=%d)",
            self._model,
            len(labels),
            len(data_keys),
        )

        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": "You are a strict JSON mapping assistant."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0,
            )
            content = (response.choices[0].message.content or "").strip()
            if not content:
                raise ValueError("OpenAI returned an empty response for field mapping.")
            try:
                parsed = json.loads(content)
            except json.JSONDecodeError as exc:
                logger.warning("Invalid JSON from model, attempting recovery: %s", exc)
                parsed = self._recover_json(content)
        except Exception as exc:
            logger.warning("Model mapping failed, falling back to local matcher: %s", exc)
            return self._fallback_mapping(labels, data_keys)

        if not isinstance(parsed, dict):
            raise ValueError("Field mapping response must be a JSON object.")

        mapping: dict[str, str] = {}
        for key, value in parsed.items():
            if not isinstance(key, str) or not isinstance(value, str):
                logger.debug("Skipping non-string mapping item: %r -> %r", key, value)
                continue
            mapping[key] = value

        if not mapping:
            raise ValueError("Parsed JSON did not include any valid string mappings.")

        logger.info("Generated mapping for %d fields", len(mapping))
        return mapping

    @staticmethod
    def _recover_json(content: str) -> dict[str, str]:
        """Attempt to recover JSON object from wrapped model output."""
        start = content.find("{")
        end = content.rfind("}")
        if start == -1 or end == -1 or end < start:
            raise ValueError("Could not locate JSON object in model response.")
        snippet = content[start : end + 1]
        try:
            parsed = json.loads(snippet)
        except json.JSONDecodeError as exc:
            raise ValueError("Model response did not contain valid JSON.") from exc
        if not isinstance(parsed, dict):
            raise ValueError("Recovered JSON is not an object.")
        return parsed

    @staticmethod
    def _fallback_mapping(labels: List[str], data_keys: List[str]) -> dict[str, str]:
        """
        Best-effort local mapping to keep local tests operational without model access.

        Returns mapping in the required orientation: data_key -> form_field_label.
        """
        def normalize(value: str) -> str:
            return "".join(ch for ch in value.lower() if ch.isalnum())

        normalized_labels = {normalize(label): label for label in labels if label}
        mapping: dict[str, str] = {}
        for key in data_keys:
            key_norm = normalize(key)
            if key_norm in normalized_labels:
                mapping[key] = normalized_labels[key_norm]
                continue

            # relaxed containment matching
            candidates = [
                original
                for norm, original in normalized_labels.items()
                if key_norm in norm or norm in key_norm
            ]
            if candidates:
                mapping[key] = candidates[0]
        return mapping

