"""
SELENE Demo — Page config & session state init.
"""

import json
from pathlib import Path

import streamlit as st


STAGES_METADATA_PATH = Path(__file__).parent / "mock_data" / "stages.json"


def init_page_config():
    """Initialize Streamlit page configuration."""
    st.set_page_config(page_title="SELENE (Demo)", layout="centered")


def init_session_state():
    """Initialize session state variables."""
    if "page" not in st.session_state:
        st.session_state.page = "home"

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "onboarding_complete" not in st.session_state:
        st.session_state.onboarding_complete = False

    if "pulse_history" not in st.session_state:
        st.session_state.pulse_history = []
