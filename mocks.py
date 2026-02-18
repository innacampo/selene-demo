"""
SELENE Demo — Mock Backend.

Provides canned responses and in-memory storage so the full UI can run
without Ollama, ChromaDB, or any external services.
"""

import random
import time
from datetime import datetime

import streamlit as st

# ---------------------------------------------------------------------------
# Canned LLM responses keyed by topic keywords
# ---------------------------------------------------------------------------

_CANNED_RESPONSES = {
    "sleep": (
        "Sleep disturbances during the menopause transition are primarily driven by "
        "**declining estrogen and progesterone**, which destabilize the hypothalamic "
        "thermoregulatory center.\n\n"
        "### What the Research Shows\n"
        "- **3 AM awakenings** correlate with cortisol surges triggered by vasomotor instability.\n"
        "- Progesterone is a natural GABA-A receptor agonist — its decline directly reduces sleep quality.\n"
        "- Studies show that **cognitive behavioral therapy for insomnia (CBT-I)** is the first-line treatment.\n\n"
        "### Practical Suggestions\n"
        "1. Maintain consistent sleep/wake times (even on weekends)\n"
        "2. Keep bedroom temperature at 65–68°F (18–20°C)\n"
        "3. Consider magnesium glycinate (200–400 mg) before bed\n\n"
        "*This is educational information, not medical advice. Consult your healthcare provider.*"
    ),
    "hot flash": (
        "Hot flashes (vasomotor symptoms) are the hallmark of the menopause transition, "
        "affecting approximately **80% of women**.\n\n"
        "### Mechanism\n"
        "The narrowing of the **thermoneutral zone** in the hypothalamus — caused by "
        "estrogen withdrawal — means even minor temperature shifts trigger a full "
        "vasodilation + sweating response.\n\n"
        "### Evidence-Based Approaches\n"
        "- **HRT** remains the most effective treatment (reduces frequency by 75%)\n"
        "- **SSRIs/SNRIs** (e.g., paroxetine 7.5 mg) are FDA-approved non-hormonal options\n"
        "- **Stellate ganglion block** is an emerging intervention\n"
        "- Layered clothing and cooling pillows help manage episodes\n\n"
        "*This is educational information, not medical advice. Consult your healthcare provider.*"
    ),
    "brain fog": (
        "**Cognitive changes during perimenopause are real and measurable.** Research using "
        "fMRI confirms altered hippocampal activity during the transition.\n\n"
        "### Key Facts\n"
        "- Estrogen receptors (ERα, ERβ) are dense in the hippocampus and prefrontal cortex\n"
        "- Verbal memory and processing speed are most commonly affected\n"
        "- Studies show these changes are typically **temporary** — cognitive function "
        "often recovers in postmenopause\n\n"
        "### Supportive Strategies\n"
        "1. Aerobic exercise (150 min/week) increases BDNF and hippocampal volume\n"
        "2. Mediterranean diet rich in omega-3s supports neuronal membrane integrity\n"
        "3. Adequate sleep is critical for memory consolidation\n\n"
        "*This is educational information, not medical advice. Consult your healthcare provider.*"
    ),
    "hrt": (
        "**Hormone Replacement Therapy (HRT)** is the most effective treatment for "
        "vasomotor symptoms and has been extensively re-evaluated since the WHI study.\n\n"
        "### Current Understanding (2024)\n"
        "- The **timing hypothesis** is well-supported: HRT initiated within 10 years of "
        "menopause onset shows cardiovascular benefit\n"
        "- Transdermal estradiol + micronized progesterone is the preferred regimen\n"
        "- Risk-benefit profile is favorable for most symptomatic women under 60\n\n"
        "### Important Considerations\n"
        "- Individual risk assessment is essential (breast cancer history, thrombotic risk)\n"
        "- Duration should be re-evaluated annually with your provider\n"
        "- Bioidentical ≠ safer — the term is marketing, not science\n\n"
        "*This is educational information, not medical advice. Consult your healthcare provider.*"
    ),
    "default": (
        "That's an important question about your health during the menopause transition.\n\n"
        "### What We Know\n"
        "The menopause transition involves complex neuroendocrine changes that can affect "
        "virtually every body system. The **hypothalamic-pituitary-ovarian (HPO) axis** is "
        "at the center of these changes.\n\n"
        "### General Guidance\n"
        "- Track your symptoms consistently to identify patterns\n"
        "- Bring your SELENE reports to healthcare appointments\n"
        "- Evidence-based lifestyle modifications (exercise, nutrition, sleep hygiene) "
        "form the foundation of symptom management\n\n"
        "Would you like me to explore a specific aspect of this topic in more detail?\n\n"
        "*This is educational information, not medical advice. Consult your healthcare provider.*"
    ),
}


def _pick_response(prompt: str) -> str:
    """Select a canned response based on keyword matching."""
    prompt_lower = prompt.lower()
    for keyword, response in _CANNED_RESPONSES.items():
        if keyword == "default":
            continue
        if keyword in prompt_lower:
            return response
    return _CANNED_RESPONSES["default"]


# ---------------------------------------------------------------------------
# Mock: LLM streaming
# ---------------------------------------------------------------------------


def mock_call_medgemma_stream(prompt: str, context: str = "", chat_context: str = "",
                              recent_history: list = None):
    """Yield chunks of a canned response to simulate LLM streaming."""
    response = _pick_response(prompt)
    words = response.split(" ")
    chunk = ""
    for i, word in enumerate(words):
        chunk += word + " "
        if i % 3 == 2:  # yield every 3 words
            yield chunk
            chunk = ""
            time.sleep(0.02)
    if chunk:
        yield chunk


def mock_contextualize_query(prompt: str, history: list) -> str:
    """Return the prompt unchanged (no real LLM rewriting)."""
    return prompt


def mock_query_knowledge_base(query: str):
    """Return mock RAG results."""
    sources = ["STRAW+10 Staging Criteria (2012)", "NAMS Position Statement (2022)"]
    context = (
        "The STRAW+10 staging system classifies reproductive aging into stages "
        "based on menstrual cycle changes and hormonal markers. The menopause "
        "transition involves significant neuroendocrine shifts."
    )
    return context, sources, []


def mock_query_chat_history(query: str, top_k: int = 1, role_filter: str = "bot",
                            exclude_session_id: str = None):
    """Return empty chat history results."""
    return []


# ---------------------------------------------------------------------------
# Mock: Chat DB
# ---------------------------------------------------------------------------


def mock_ensure_session_id():
    """Ensure a session ID exists in state."""
    if "chat_session_id" not in st.session_state:
        st.session_state.chat_session_id = f"demo-{datetime.now().strftime('%Y%m%d%H%M%S')}"


def mock_save_message(role: str, content: str, index: int, rag_sources: list):
    """No-op save (everything stays in session state)."""
    pass


def mock_load_current_session() -> list:
    """Return current in-memory chat history."""
    return st.session_state.get("chat_history", [])


def mock_list_past_sessions(limit: int = 5) -> list:
    """Return a couple of fake past sessions for UI demonstration."""
    return [
        {
            "session_id": "demo-past-001",
            "first_message": "What are the stages of menopause?",
            "created_at": "2026-02-15T10:30:00",
        },
        {
            "session_id": "demo-past-002",
            "first_message": "Tell me about HRT options and risks",
            "created_at": "2026-02-14T14:20:00",
        },
    ]


def mock_switch_to_session(session_id: str):
    """Switch to a fake past session with a sample conversation."""
    st.session_state.chat_session_id = session_id
    st.session_state.chat_history = [
        {
            "role": "user",
            "content": "What are the stages of menopause?",
            "timestamp": "10:30 AM",
        },
        {
            "role": "bot",
            "content": (
                "The menopause transition is classified using the **STRAW+10** system into "
                "distinct stages:\n\n"
                "1. **Late Reproductive** — Cycles shorten slightly\n"
                "2. **Early Transition** — Cycle variability begins (7+ day differences)\n"
                "3. **Late Transition** — 60+ days between periods\n"
                "4. **Early Postmenopause** — First 5 years after final period\n"
                "5. **Late Postmenopause** — Endocrine stability\n\n"
                "*This is educational information, not medical advice.*"
            ),
            "timestamp": "10:30 AM",
        },
    ]
    st.session_state.chat_persisted_count = len(st.session_state.chat_history)


def mock_clear_current_session():
    """Clear the in-memory chat."""
    st.session_state.chat_history = []
    st.session_state.chat_persisted_count = 0
    st.session_state.chat_session_id = f"demo-{datetime.now().strftime('%Y%m%d%H%M%S')}"


# ---------------------------------------------------------------------------
# Mock: Pulse / Data Manager
# ---------------------------------------------------------------------------


def mock_save_pulse_entry(entry: dict):
    """Save pulse entry to session state."""
    if "pulse_history" not in st.session_state:
        st.session_state.pulse_history = []
    entry["timestamp"] = datetime.now().isoformat()
    entry["date"] = datetime.now().strftime("%Y-%m-%d")
    st.session_state.pulse_history.append(entry)


# ---------------------------------------------------------------------------
# Mock: Clinical Report / Insights Generator
# ---------------------------------------------------------------------------

_SAMPLE_REPORT = """### Sleep & Thermoregulation Analysis

Based on your logged data, your sleep patterns show the characteristic **3 AM awakening pattern** commonly associated with the late transition stage. This correlates with vasomotor instability as the hypothalamus recalibrates its thermoneutral zone.

**Key Observations:**
- Fragmented sleep reported on 60% of logged days
- Hot flash intensity averaging "Warm" to "Flashing" range
- Sleep disruptions correlate with higher hot flash days (r=0.72)

### Cognitive & Mood Assessment

Your clarity logs indicate intermittent brain fog episodes, consistent with the temporary cognitive changes documented in perimenopause research. Verbal memory and processing speed are the domains most commonly affected.

**Pattern:**
- Brain fog days tend to follow poor sleep nights
- Focused days correlate with restorative sleep (p < 0.05)

### Hormonal Context

As someone in the **Late Transition** stage, you are in the peak window of neuroendocrine variability. The HPO axis is progressively downregulating, causing:
- Erratic estradiol fluctuations
- Declining progesterone (affects GABA-A receptor activity)
- Rising FSH levels

### Recommendations for Your Provider

1. **Sleep Assessment:** Consider CBT-I referral given consistent sleep fragmentation
2. **Vasomotor Management:** Discuss transdermal estradiol if not contraindicated
3. **Cognitive Support:** Aerobic exercise prescription (150 min/week target)
4. **Monitoring:** Repeat symptom assessment in 30 days to track trajectory

---
*This report is generated for educational purposes only and does not constitute medical advice. Please share with your healthcare provider for clinical interpretation.*"""


def mock_generate_insights_report(start_date=None, end_date=None):
    """Return a pre-written sample clinical report."""
    metrics = {
        "word_count": 247,
        "section_count": 4,
        "generation_time_seconds": 3.2,
        "context_completeness": 0.85,
    }
    return True, _SAMPLE_REPORT, metrics


def mock_format_report_for_pdf(report_text: str, user_profile: dict, metrics=None) -> dict:
    """Format report data for PDF generation."""
    return {
        "title": "Clinical Summary (Demo)",
        "user_stage": user_profile.get("stage_title", "Late Transition"),
        "generated_date": datetime.now().strftime("%B %d, %Y"),
        "report_content": report_text,
        "disclaimer": (
            "This report is generated for educational purposes only and does not "
            "constitute medical advice. Please share with your healthcare provider."
        ),
    }
