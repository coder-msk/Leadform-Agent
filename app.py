"""Streamlit Command Center for LeadFormAgent."""

from __future__ import annotations

import asyncio
import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from lead_form_agent.agent import LeadFormAgent
from ui.panels import render_metrics, render_results, render_sidebar
from ui.theme import apply_custom_theme


def init_state() -> None:
    """Initialize session state for resilient multi-lead processing."""
    defaults: dict[str, Any] = {
        "run_results": [],
        "status_feed": [],
        "last_uploaded_path": None,
        "is_running": False,
        "stop_requested": False,
        "run_queue": [],
        "current_index": 0,
        "run_config": {},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def parse_uploaded_file(uploaded_file: Any) -> list[dict[str, Any]]:
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix == ".csv":
        frame = pd.read_csv(uploaded_file)
        return frame.to_dict(orient="records")
    if suffix == ".json":
        raw_data = json.loads(uploaded_file.getvalue().decode("utf-8"))
        if isinstance(raw_data, dict):
            return [raw_data]
        if isinstance(raw_data, list):
            return [row for row in raw_data if isinstance(row, dict)]
    raise ValueError("Unsupported file payload. Use leads.csv or leads.json.")


def persist_upload(uploaded_file: Any) -> str:
    suffix = Path(uploaded_file.name).suffix.lower()
    target_dir = Path(tempfile.gettempdir()) / "lead_form_agent_uploads"
    target_dir.mkdir(parents=True, exist_ok=True)
    file_path = target_dir / f"active_leads{suffix}"
    file_path.write_bytes(uploaded_file.getvalue())
    st.session_state["last_uploaded_path"] = str(file_path)
    return str(file_path)


def push_status(message: str) -> None:
    st.session_state["status_feed"].append(f"[{time.strftime('%H:%M:%S')}] {message}")


def run_agent_for_lead(
    *,
    url: str,
    lead_data: dict[str, Any],
    headless_mode: bool,
    delay_max: float,
    api_key: str,
) -> dict[str, Any]:
    async def _run() -> dict[str, Any]:
        agent = LeadFormAgent(
            openai_api_key=api_key,
            headless=headless_mode,
            request_delay_min=0.3,
            request_delay_max=delay_max,
            screenshot_dir="screenshots",
            status_callback=push_status,
        )
        return (await agent.fill_form(url, lead_data)).model_dump()

    return asyncio.run(_run())


def start_run(url: str, lead_rows: list[dict[str, Any]], headless_mode: bool, delay: float, api_key: str) -> None:
    st.session_state["status_feed"] = []
    st.session_state["is_running"] = True
    st.session_state["stop_requested"] = False
    st.session_state["run_queue"] = lead_rows
    st.session_state["current_index"] = 0
    st.session_state["run_config"] = {
        "url": url,
        "headless_mode": headless_mode,
        "delay": delay,
        "api_key": api_key,
    }


def process_next_lead() -> None:
    """Process one lead per rerun so Stop can interrupt batch runs."""
    if not st.session_state["is_running"]:
        return

    queue: list[dict[str, Any]] = st.session_state["run_queue"]
    idx = st.session_state["current_index"]
    total = len(queue)
    status_box = st.status("Agent Thought Process", expanded=True)
    progress = st.progress(idx / total if total else 0.0)

    if st.session_state["stop_requested"]:
        st.session_state["is_running"] = False
        status_box.update(label="Execution stopped by operator", state="error", expanded=False)
        return

    if idx >= total:
        st.session_state["is_running"] = False
        status_box.update(label="Execution complete", state="complete", expanded=False)
        st.success(f"Run completed for {total} leads.")
        return

    config = st.session_state["run_config"]
    lead_data = queue[idx]
    push_status(f"Starting lead {idx + 1}/{total}...")
    status_box.update(label=f"Processing lead {idx + 1}/{total}", state="running")
    for msg in st.session_state["status_feed"][-10:]:
        status_box.write(msg)

    try:
        os.environ["OPENAI_API_KEY"] = config["api_key"]
        result = run_agent_for_lead(
            url=config["url"],
            lead_data=lead_data,
            headless_mode=config["headless_mode"],
            delay_max=config["delay"],
            api_key=config["api_key"],
        )
    except Exception as exc:
        result = {
            "success": False,
            "fields_filled": [],
            "skipped_fields": [],
            "screenshot_paths": [],
            "message": f"Execution error: {exc}",
            "model_response_time_ms": None,
        }

    result["lead_index"] = idx
    st.session_state["run_results"].append(result)
    st.session_state["current_index"] = idx + 1
    progress.progress((idx + 1) / total)
    push_status(f"Lead {idx + 1}/{total} complete. Success={result.get('success')}")
    for msg in st.session_state["status_feed"][-10:]:
        status_box.write(msg)

    time.sleep(0.2)
    st.rerun()


def main() -> None:
    st.set_page_config(page_title="Lead Form Filler Agent", page_icon=":sparkles:", layout="wide")
    apply_custom_theme()
    init_state()

    st.markdown("<div class='cc-title'>Lead Form Filler Agent</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='cc-subtitle'>Studio White command center for premium, high-conviction lead form execution and visual QA.</div>",
        unsafe_allow_html=True,
    )

    config = render_sidebar(is_running=st.session_state["is_running"])
    target_url = st.text_input("Target Website URL", placeholder="https://example.com/lead-form")

    if config.stop_clicked:
        st.session_state["stop_requested"] = True

    if config.start_clicked:
        if not target_url.strip():
            st.error("Please provide a target URL.")
        elif config.uploaded_file is None:
            st.error("Please upload leads.csv or leads.json.")
        elif not config.gemini_api_key:
            st.error("Please provide GEMINI_API_KEY.")
        else:
            try:
                persist_upload(config.uploaded_file)
                lead_rows = parse_uploaded_file(config.uploaded_file)
                if not lead_rows:
                    raise ValueError("No valid lead rows found.")
                start_run(
                    url=target_url.strip(),
                    lead_rows=lead_rows,
                    headless_mode=config.headless_mode,
                    delay=config.request_delay,
                    api_key=config.gemini_api_key,
                )
                st.rerun()
            except Exception as exc:
                st.error(f"Failed to start run: {exc}")

    render_metrics(st.session_state["run_results"])

    if st.session_state["is_running"]:
        process_next_lead()
    elif st.session_state["status_feed"]:
        with st.status("Agent Thought Process", expanded=False):
            for msg in st.session_state["status_feed"][-12:]:
                st.write(msg)

    render_results(st.session_state["run_results"])


if __name__ == "__main__":
    main()
