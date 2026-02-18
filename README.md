# SELENE Demo (Standalone)

A fully self-contained demo of the SELENE interface with **all functionality mocked**.
No LLM, no ChromaDB, no Ollama required — just Streamlit.

## Quick Start

```bash
# From the project root
pip install streamlit
streamlit run demo/app.py
```

## What's Mocked

| Real Component            | Demo Replacement                          |
|---------------------------|-------------------------------------------|
| MedGemma LLM (Ollama)    | Canned responses with simulated streaming |
| ChromaDB vector store     | In-memory session state                   |
| Chat history DB           | In-memory session state                   |
| Pulse data persistence    | In-memory session state                   |
| Clinical report generator | Pre-written sample report                 |
| User profile storage      | In-memory session state                   |
| PDF export                | Placeholder (requires `markdown`, `xhtml2pdf`) |

## Purpose

- UI/UX review and feedback without infrastructure setup
- Demonstrations and presentations
- Design iteration
- Onboarding new contributors to the codebase
