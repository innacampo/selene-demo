"""
SELENE Demo — Standalone Streamlit Entry Point.

Usage:
    streamlit run demo/app.py

All backend functionality (LLM, ChromaDB, persistence) is mocked.
Only `streamlit` is required as a dependency.
"""

import sys
from pathlib import Path

# Ensure the demo directory is on sys.path so sibling modules resolve.
_DEMO_DIR = Path(__file__).resolve().parent
if str(_DEMO_DIR) not in sys.path:
    sys.path.insert(0, str(_DEMO_DIR))

import streamlit as st

from demo_config import init_page_config, init_session_state
from demo_onboarding import render_onboarding
from demo_styles import load_css
from views import render_chat, render_clinical, render_home, render_pulse

# ----------------------------
# Page Router
# ----------------------------
PAGE_ROUTES = {
    "home": render_home,
    "chat": render_chat,
    "clinical": render_clinical,
    "pulse": render_pulse,
}


def main() -> None:
    """Primary demo application loop."""
    init_page_config()
    init_session_state()
    load_css()

    # Check if onboarding is complete
    if not st.session_state.get("onboarding_complete", False):
        render_onboarding()
        return

    # Normal app flow
    current_page = st.session_state.get("page", "home")

    if current_page in PAGE_ROUTES:
        PAGE_ROUTES[current_page]()
    else:
        render_home()


main()
