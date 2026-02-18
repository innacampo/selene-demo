"""
SELENE Demo — Chat Interface (fully mocked).
"""

from datetime import datetime

import streamlit as st

from demo_navigation import render_header_with_back
from mocks import (
    mock_call_medgemma_stream,
    mock_clear_current_session,
    mock_contextualize_query,
    mock_ensure_session_id,
    mock_list_past_sessions,
    mock_load_current_session,
    mock_query_chat_history,
    mock_query_knowledge_base,
    mock_save_message,
    mock_switch_to_session,
)


def _init_chat_state() -> None:
    """Initialize session state variables for chat."""
    mock_ensure_session_id()
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = mock_load_current_session()
    if "chat_persisted_count" not in st.session_state:
        st.session_state.chat_persisted_count = len(st.session_state.chat_history)


def _add_message(role: str, content: str, rag_sources: list[str] = None) -> None:
    """Append a message to the in-memory chat history."""
    st.session_state.chat_history.append(
        {"role": role, "content": content, "timestamp": datetime.now().strftime("%I:%M %p")}
    )
    mock_save_message(role, content, len(st.session_state.chat_history) - 1, rag_sources or [])
    st.session_state.chat_persisted_count = len(st.session_state.chat_history)


def render_chat() -> None:
    """Render the chat page with mocked LLM responses."""
    _init_chat_state()
    render_header_with_back("back_chat")

    # Header
    col1, col2 = st.columns([3, 1])
    col1.markdown('<div class="page-title">Chat with Selene</div>', unsafe_allow_html=True)
    if col2.button("+ New", use_container_width=True):
        mock_clear_current_session()
        st.rerun()

    # Past Sessions Sidebar
    sessions = mock_list_past_sessions(limit=5)
    curr_id = st.session_state.get("chat_session_id")
    if [s for s in sessions if s["session_id"] != curr_id]:
        with st.expander("Past Conversations", expanded=False):
            for s in sessions:
                if s["session_id"] == curr_id:
                    continue
                if st.button(f"{s['first_message'][:40]}...", key=s["session_id"]):
                    mock_switch_to_session(s["session_id"])
                    st.rerun()

    # Message Display
    for msg in st.session_state.chat_history:
        role = "assistant" if msg["role"] == "bot" else "user"
        with st.chat_message(role):
            st.markdown(msg["content"])

    # Chat Input
    if prompt := st.chat_input("Ask about symptoms, HRT, or research..."):
        _add_message("user", prompt)
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            resp_container = st.empty()

            history_buffer = st.session_state.chat_history[:-1][-4:]

            with st.spinner("Thinking..."):
                search_query = mock_contextualize_query(prompt, history_buffer)
                context, sources, _ = mock_query_knowledge_base(search_query)
                relevant_chats = mock_query_chat_history(
                    query=search_query,
                    top_k=1,
                    role_filter="bot",
                    exclude_session_id=curr_id,
                )
                chat_context = ""

            # Stream the mock response
            full_response = ""
            for chunk in mock_call_medgemma_stream(
                prompt=prompt,
                context=context,
                chat_context=chat_context,
                recent_history=history_buffer,
            ):
                full_response += chunk
                resp_container.markdown(full_response + "▌")

            resp_container.markdown(full_response)

            # Sources Expander
            if sources or relevant_chats:
                with st.expander("Sources", expanded=False):
                    if sources:
                        st.markdown(f"**Research:** {', '.join(sources)}")
                    if relevant_chats:
                        st.markdown("**Related Past Discussions found.**")

        _add_message("bot", full_response, sources)
