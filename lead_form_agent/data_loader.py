"""Data loading utilities for LeadFormAgent."""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)


class LeadDataLoader:
    """Load lead records from CSV or JSON files."""

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path).expanduser().resolve()

    async def get_row(self, index: int) -> dict[str, Any]:
        """
        Return a single lead record as a dictionary by row index.

        Raises:
            FileNotFoundError: If the source file does not exist.
            ValueError: If the file extension is unsupported.
            IndexError: If index is out of bounds.
        """
        if index < 0:
            raise IndexError("Index must be non-negative.")

        if not self.file_path.exists():
            logger.error("Lead data file not found: %s", self.file_path)
            raise FileNotFoundError(f"File not found: {self.file_path}")

        suffix = self.file_path.suffix.lower()
        if suffix == ".csv":
            records = await self._load_csv_records()
        elif suffix == ".json":
            records = await self._load_json_records()
        else:
            raise ValueError(
                f"Unsupported file type '{self.file_path.suffix}'. Use CSV or JSON."
            )

        if index >= len(records):
            raise IndexError(
                f"Requested index {index} is out of range for {len(records)} records."
            )

        row = records[index]
        if not isinstance(row, dict):
            raise ValueError("Loaded record is not a dictionary.")

        logger.info("Loaded lead row index=%s from %s", index, self.file_path.name)
        return row

    async def _load_csv_records(self) -> list[dict[str, Any]]:
        logger.debug("Loading CSV lead data from %s", self.file_path)
        data_frame = await asyncio.to_thread(pd.read_csv, self.file_path)
        records: list[dict[str, Any]] = data_frame.to_dict(orient="records")
        logger.debug("Loaded %s CSV records", len(records))
        return records

    async def _load_json_records(self) -> list[dict[str, Any]]:
        logger.debug("Loading JSON lead data from %s", self.file_path)
        raw_data = await asyncio.to_thread(self.file_path.read_text, "utf-8")
        parsed = json.loads(raw_data)

        if isinstance(parsed, dict):
            records: list[dict[str, Any]] = [parsed]
        elif isinstance(parsed, list):
            records = [item for item in parsed if isinstance(item, dict)]
            if len(records) != len(parsed):
                logger.warning(
                    "JSON list contains non-dictionary rows; filtered invalid entries."
                )
        else:
            raise ValueError("JSON content must be an object or list of objects.")

        logger.debug("Loaded %s JSON records", len(records))
        return records
