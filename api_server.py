"""FastAPI bridge for LeadFormFillerAgent frontend integration."""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import os
from pathlib import Path
from typing import Any, AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from lead_form_agent.agent import LeadFormAgent

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")

# Keep browser binaries local to this project runtime so API and installer
# use the same path (prevents "Executable doesn't exist" mismatches).
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "0")


class RunAgentRequest(BaseModel):
    """Payload accepted by the run-agent endpoint."""

    url: str = Field(..., min_length=5)
    lead_data: dict[str, Any]
    api_key: str
    headless: bool = True
    request_delay: float = 0.8


app = FastAPI(title="LeadFormFillerAgent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

screenshots_dir = Path("screenshots").resolve()
screenshots_dir.mkdir(parents=True, exist_ok=True)
app.mount("/screenshots", StaticFiles(directory=str(screenshots_dir)), name="screenshots")


@app.get("/health")
async def health() -> JSONResponse:
    """Simple readiness check."""
    return JSONResponse({"status": "ok"})


@app.post("/run-agent")
async def run_agent(payload: RunAgentRequest) -> StreamingResponse:
    """Run one fill session and stream updates via SSE."""
    queue: asyncio.Queue[tuple[str, dict[str, Any]]] = asyncio.Queue()

    def emit(event: str, data: dict[str, Any]) -> None:
        queue.put_nowait((event, data))

    def status_callback(message: str) -> None:
        emit("status", {"message": message})

    def screenshot_callback(path: str) -> None:
        file_name = Path(path).name
        emit(
            "screenshot",
            {
                "path": path,
                "url": f"http://localhost:8001/screenshots/{file_name}",
                "file_name": file_name,
            },
        )

    async def worker() -> None:
        try:
            emit("status", {"message": "Initializing LeadFormAgent..."})
            agent = LeadFormAgent(
                openai_api_key=payload.api_key,
                headless=payload.headless,
                request_delay_min=0.3,
                request_delay_max=payload.request_delay,
                status_callback=status_callback,
                screenshot_callback=screenshot_callback,
            )
            result = await agent.fill_form(payload.url, payload.lead_data)
            emit("result", result.model_dump())
        except Exception as exc:
            logger.exception("run-agent failed: %s", exc)
            emit("error", {"message": str(exc)})
        finally:
            emit("done", {"message": "stream_complete"})

    task = asyncio.create_task(worker())

    async def event_stream() -> AsyncGenerator[str, None]:
        try:
            yield _sse("status", {"message": "SSE stream connected."})
            while True:
                event, data = await queue.get()
                yield _sse(event, data)
                if event == "done":
                    break
        finally:
            if not task.done():
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )


def _sse(event: str, data: dict[str, Any]) -> str:
    """Build one SSE frame."""
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"

