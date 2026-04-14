"""Theme helpers for the Streamlit Command Center."""

from __future__ import annotations

import streamlit as st


def apply_custom_theme() -> None:
    """Inject Studio White luxury theme CSS."""
    st.markdown(
        """
        <style>
        :root {
            --bg: #ffffff;
            --sidebar: #f8f9fa;
            --card: #ffffff;
            --text: #212529;
            --header: #000000;
            --muted: #6c757d;
            --border: #e9ecef;
            --cyan: #00e5ff;
            --magenta: #ff00d4;
        }
        html, body, [class*="css"] {
            font-family: "Inter", "Avenir Next", "SF Pro Display", "Segoe UI", sans-serif;
            background-color: var(--bg);
            color: var(--text);
        }
        .stApp {
            background: #ffffff;
            color: var(--text);
        }
        [data-testid="stSidebar"] {
            background: var(--sidebar);
            border-right: 1px solid #edf0f2;
            box-shadow: inset -1px 0 0 rgba(0, 0, 0, 0.04), 0 8px 30px rgba(0, 0, 0, 0.06);
        }
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2rem;
        }
        .cc-title {
            color: var(--header);
            font-size: 1.95rem;
            font-weight: 800;
            letter-spacing: 0.2px;
            margin-bottom: 0.25rem;
        }
        .cc-subtitle {
            color: var(--muted);
            margin-bottom: 1.2rem;
        }
        .cc-nav-title {
            font-size: 0.82rem;
            color: #495057;
            letter-spacing: 1.2px;
            font-weight: 700;
            text-transform: uppercase;
            margin-bottom: 0.4rem;
        }
        .cc-nav-item {
            color: #343a40;
            border: 1px solid #e9ecef;
            border-radius: 12px;
            padding: 0.45rem 0.65rem;
            margin-bottom: 0.45rem;
            background: #ffffff;
        }
        .stTextInput>div>div>input,
        .stNumberInput input,
        .stSelectbox div[data-baseweb="select"] > div,
        .stTextArea textarea {
            background: #ffffff !important;
            color: var(--text) !important;
            border: 1px solid #dee2e6 !important;
            border-radius: 12px !important;
        }
        .stTextInput>div>div>input:focus,
        .stTextArea textarea:focus {
            border-color: var(--cyan) !important;
            box-shadow: 0 0 0 3px rgba(0, 229, 255, 0.15) !important;
        }
        [data-testid="baseButton-primary"] {
            background: linear-gradient(90deg, var(--cyan), var(--magenta)) !important;
            color: #000000 !important;
            border: none;
            border-radius: 14px !important;
            min-height: 46px !important;
            font-weight: 800 !important;
            letter-spacing: 0.2px !important;
            box-shadow: 0 10px 26px rgba(255, 0, 212, 0.22), 0 6px 18px rgba(0, 229, 255, 0.25) !important;
        }
        [data-testid="baseButton-secondary"] {
            background: #ffffff !important;
            color: #495057 !important;
            border: 1px solid #dee2e6 !important;
            border-radius: 14px !important;
            min-height: 44px !important;
        }
        [data-testid="baseButton-secondary"]:hover {
            background: #f8f9fa !important;
        }
        .status-pill {
            display: inline-block;
            border: 1px solid #dfe3e6;
            border-radius: 999px;
            padding: 0.2rem 0.65rem;
            font-size: 0.82rem;
            margin-left: 0.5rem;
        }
        [data-testid="stMetric"] {
            background: var(--card);
            border: 1px solid #e9ecef;
            border-radius: 14px;
            padding: 0.85rem 1rem;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
        }
        [data-testid="stMetricLabel"] {
            color: #495057 !important;
            font-weight: 600 !important;
        }
        [data-testid="stMetricValue"] {
            color: #000000 !important;
            font-weight: 800 !important;
        }
        [data-testid="stStatusWidget"] {
            border: 1px solid #e9ecef;
            border-radius: 14px;
            background: #ffffff;
            animation: cc-fade-up 260ms ease-out;
        }
        @keyframes cc-fade-up {
            from { opacity: 0; transform: translateY(3px); }
            to { opacity: 1; transform: translateY(0); }
        }
        [data-testid="stProgressBar"] > div > div {
            background: linear-gradient(90deg, var(--magenta), var(--cyan)) !important;
        }
        [data-testid="stSliderThumbValue"] {
            color: var(--magenta) !important;
        }
        [data-baseweb="slider"] [role="slider"] {
            background: var(--magenta) !important;
            border-color: var(--magenta) !important;
            box-shadow: 0 0 0 6px rgba(255, 0, 212, 0.15) !important;
        }
        [data-baseweb="tab-list"] {
            border-bottom: 1px solid #eef1f4 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

