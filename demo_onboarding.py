"""
SELENE Demo — Onboarding UI (mocked persistence).
"""

import json
from datetime import datetime
from pathlib import Path

import streamlit as st

from demo_constants import NEURO_SYMPTOM_DESCRIPTIONS as NEURO_SYMPTOMS

STAGES_METADATA_PATH = Path(__file__).parent / "mock_data" / "stages.json"


def _load_stages_metadata() -> dict:
    """Load stage definitions from the bundled metadata file."""
    try:
        with open(STAGES_METADATA_PATH, encoding="utf-8") as f:
            data = json.load(f)
            return data.get("stages", {})
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_profile(profile_data: dict):
    """Save user profile to session state (no file I/O)."""
    profile_data["created_at"] = datetime.now().isoformat()
    profile_data["last_updated"] = datetime.now().isoformat()
    st.session_state.user_profile = profile_data
    st.session_state.onboarding_complete = True


def render_onboarding() -> None:
    """Render the multi-step onboarding UI."""

    st.markdown('<div class="selene-header">SELENE</div>', unsafe_allow_html=True)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # Header
    st.markdown(
        """
        <div style="text-align: center; margin-bottom: 40px;">
            <h2 style="color: #8DA4C2; font-size: 22px; font-weight: 400;
                       letter-spacing: 2px; margin-bottom: 15px;">
                Finding Your Place on the Map
            </h2>
            <p style="color: #555; font-size: 16px; line-height: 1.7;
                      max-width: 650px; margin: 0 auto; font-weight: 300;">
                Menopause is not a single event; it is a multi-year neuroendocrine
                transition. To tailor your insights, we need to understand where your
                system currently sits on the physiological timeline.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Stage selection
    st.markdown(
        '<div class="form-label">Please select the description that most closely aligns '
        'with your experience over the last 6 months:</div>',
        unsafe_allow_html=True,
    )

    stages_metadata = _load_stages_metadata()
    stage_choice = st.radio(
        "Stage",
        options=list(stages_metadata.keys()),
        format_func=lambda x: stages_metadata[x]["title"],
        label_visibility="collapsed",
        key="stage_radio",
    )

    # Display details for selected stage
    if stage_choice:
        stage = stages_metadata[stage_choice]
        st.markdown(
            f"""
            <div style="background-color: #E8F0F8; border: 1px solid #d0dff0;
                        border-radius: 15px; padding: 20px; margin: 20px 0;">
                <p style="color: #555; margin: 0 0 10px 0; font-size: 14px;">
                    <strong>Cycle Pattern:</strong> {stage.get("cycle_description", "N/A")}
                </p>
                <p style="color: #555; margin: 0; font-size: 14px;">
                    <strong>The Science:</strong> {stage.get("neuro_science", "N/A")}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Neuro-check section
    st.markdown(
        """
        <div style="text-align: center; margin: 40px 0 20px 0;">
            <h3 style="color: #8DA4C2; font-size: 16px; font-weight: 500;
                       letter-spacing: 1.5px;">
                Optional: The "Neuro-Check"
            </h3>
            <p style="color: #777; font-size: 14px; margin-top: 10px;">
                Beyond your cycle, are you noticing "internal" shifts?
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Symptom checkboxes
    neuro_selected = []
    for key, label in NEURO_SYMPTOMS.items():
        if st.checkbox(label, key=f"neuro_{key}"):
            neuro_selected.append(key)

    st.markdown("<br>", unsafe_allow_html=True)

    # Save button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button(
            "Save Local Baseline & Continue",
            key="save_profile",
            use_container_width=True,
        ):
            profile = {
                "stage": stage_choice,
                "stage_title": stages_metadata[stage_choice]["title"],
                "neuro_symptoms": neuro_selected,
            }
            save_profile(profile)
            st.success("✓ Profile saved!")
            st.rerun()
