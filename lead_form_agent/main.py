"""CLI entry point for LeadFormAgent runtime."""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from .agent import FormNotFoundError, LeadFormAgent
from .data_loader import LeadDataLoader


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments for the LeadFormAgent run."""
    parser = argparse.ArgumentParser(
        description="Fill web lead forms using Playwright + OpenAI mapping intelligence."
    )
    parser.add_argument("--url", required=True, help="Target lead form URL.")
    parser.add_argument(
        "--lead-file",
        required=True,
        help="Path to CSV or JSON file containing lead data.",
    )
    parser.add_argument(
        "--row",
        required=True,
        type=int,
        help="Zero-based row index in the lead data source.",
    )
    return parser.parse_args()


async def run(args: argparse.Namespace) -> int:
    """Run the full CLI flow and return process exit code."""
    lead_file = Path(args.lead_file).expanduser().resolve()
    loader = LeadDataLoader(lead_file)

    try:
        lead_data: dict[str, Any] = await loader.get_row(args.row)
        agent = LeadFormAgent()
        result = await agent.fill_form(args.url, lead_data)

        print("=== LeadFormAgent Result ===")
        print(json.dumps(result.model_dump(), indent=2))
        return 0 if result.success else 1
    except FormNotFoundError as exc:
        logging.exception("Form detection failed: %s", exc)
        print("=== LeadFormAgent Result ===")
        print(
            json.dumps(
                {
                    "success": False,
                    "error": str(exc),
                    "message": "No form fields were found on target page.",
                },
                indent=2,
            )
        )
        return 1
    except Exception as exc:
        logging.exception("LeadFormAgent failed: %s", exc)
        print("=== LeadFormAgent Result ===")
        print(json.dumps({"success": False, "error": str(exc)}, indent=2))
        return 1


def main() -> None:
    """Synchronous CLI wrapper."""
    load_dotenv()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    args = parse_args()
    raise SystemExit(asyncio.run(run(args)))


if __name__ == "__main__":
    main()

