"""Sidebar and content panel renderers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st


@dataclass(slots=True)
class SidebarConfig:
    uploaded_file: Any
    headless_mode: bool
    request_delay: float
    gemini_api_key: str
    start_clicked: bool
    stop_clicked: bool


def render_sidebar(is_running: bool) -> SidebarConfig:
    """Render branded sidebar controls."""
    st.sidebar.markdown("## Lead Form Filler Agent")
    st.sidebar.markdown("<div class='cc-nav-title'>Command Nav</div>", unsafe_allow_html=True)
    st.sidebar.markdown("<div class='cc-nav-item'>Control Room</div>", unsafe_allow_html=True)
    st.sidebar.markdown("<div class='cc-nav-item'>Execution Feed</div>", unsafe_allow_html=True)
    st.sidebar.markdown("<div class='cc-nav-item'>Visual Audit</div>", unsafe_allow_html=True)
    st.sidebar.markdown("---")

    uploaded_file = st.sidebar.file_uploader(
        "Upload lead source",
        type=["csv", "json"],
        help="Upload leads.csv or leads.json",
    )
    headless_mode = st.sidebar.checkbox("Headless Mode", value=True)
    request_delay = st.sidebar.slider(
        "Request Delay (seconds)",
        min_value=0.3,
        max_value=1.0,
        value=0.8,
        step=0.1,
    )
    st.sidebar.markdown("---")
    gemini_api_key = st.sidebar.text_input(
        "GEMINI_API_KEY",
        type="password",
        help="Required for model-assisted field mapping.",
    )
    status_html = (
        "<span class='status-pill'>Connected</span>"
        if gemini_api_key.strip()
        else "<span class='status-pill'>Missing</span>"
    )
    st.sidebar.markdown(f"API Status: {status_html}", unsafe_allow_html=True)
    st.sidebar.markdown("---")
    start_clicked = st.sidebar.button(
        "Start Agent",
        width="stretch",
        type="primary",
        disabled=is_running,
    )
    stop_clicked = st.sidebar.button(
        "Stop Run",
        width="stretch",
        disabled=not is_running,
    )
    return SidebarConfig(
        uploaded_file=uploaded_file,
        headless_mode=headless_mode,
        request_delay=request_delay,
        gemini_api_key=gemini_api_key.strip(),
        start_clicked=start_clicked,
        stop_clicked=stop_clicked,
    )


def render_metrics(results: list[dict[str, Any]]) -> None:
    """Render top KPI cards."""
    metric_cols = st.columns(3)
    with metric_cols[0]:
        st.metric("Processed Leads", len(results))
    with metric_cols[1]:
        successes = sum(1 for item in results if item.get("success"))
        st.metric("Successful Fills", successes)
    with metric_cols[2]:
        model_times = [
            result.get("model_response_time_ms")
            for result in results
            if result.get("model_response_time_ms") is not None
        ]
        avg_ms = (sum(model_times) / len(model_times)) if model_times else 0.0
        st.metric("Model Intelligence", f"Gemini 1.5 Flash | {avg_ms:.0f} ms")


def render_results(results: list[dict[str, Any]]) -> None:
    """Render results table and screenshot audit views."""
    tabs = st.tabs(["Results", "Visual Audit"])
    with tabs[0]:
        query = st.text_input("Search results", placeholder="Search by status, message, or field name...")
        frame = pd.DataFrame(results)
        if not frame.empty:
            frame["fields_filled"] = frame["fields_filled"].apply(lambda x: ", ".join(x))
            frame["skipped_fields"] = frame["skipped_fields"].apply(lambda x: ", ".join(x))
            frame["screenshot_paths"] = frame["screenshot_paths"].apply(lambda x: ", ".join(x))
            if query.strip():
                q = query.strip().lower()
                mask = frame.apply(lambda row: q in row.astype(str).str.lower().str.cat(sep=" "), axis=1)
                frame = frame[mask]
        st.dataframe(frame, width="stretch", hide_index=True)

    with tabs[1]:
        if not results:
            st.info("No visual audit data yet.")
            return
        selected = st.selectbox(
            "Lead run",
            options=list(range(len(results))),
            format_func=lambda i: f"Lead #{i + 1} - {'Success' if results[i].get('success') else 'Failed'}",
        )
        shots = results[selected].get("screenshot_paths", [])
        if not shots:
            st.warning("No screenshots found for this lead.")
            return
        st.markdown("### Visual Timeline")
        for idx, shot in enumerate(shots, start=1):
            file_name = Path(shot).name
            timestamp = _format_shot_timestamp(file_name)
            st.markdown(
                (
                    "<div style='border:1px solid #e9ecef;border-radius:14px;padding:0.75rem 0.9rem;"
                    "margin-bottom:0.9rem;background:#ffffff;box-shadow:0 8px 20px rgba(0,0,0,0.07);'>"
                    f"<div style='font-weight:700;color:#000;margin-bottom:0.2rem;'>Frame {idx}</div>"
                    f"<div style='font-size:0.84rem;color:#6c757d;margin-bottom:0.45rem;'>Captured at {timestamp}</div>"
                    "</div>"
                ),
                unsafe_allow_html=True,
            )
            st.image(shot, caption=file_name, width="stretch")


def _format_shot_timestamp(file_name: str) -> str:
    """Extract human-readable timestamp from screenshot filename prefix."""
    token = file_name.split("_", maxsplit=1)[0]
    try:
        parsed = datetime.strptime(token, "%Y%m%dT%H%M%S%fZ")
        return parsed.strftime("%Y-%m-%d %H:%M:%S UTC")
    except ValueError:
        return "Unknown time"

