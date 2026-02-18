"""
SELENE Demo — Clinical Summary View (mocked report generation).

PDF export is attempted if `markdown` and `xhtml2pdf` are installed,
otherwise a plain-text download is offered.
"""

import io
import re
from datetime import datetime, timedelta

import streamlit as st

from demo_navigation import render_header_with_back
from mocks import mock_format_report_for_pdf, mock_generate_insights_report

# ---------------------------------------------------------------------------
# PDF generation (best-effort — falls back to .txt if libs missing)
# ---------------------------------------------------------------------------

_PDF_CSS = """
@page { size: A4; margin: 2cm; }
body {
    font-family: Helvetica, Arial, sans-serif;
    font-size: 11pt; line-height: 1.5; color: #1a1a1a;
}
.header { text-align: center; margin-bottom: 20px; }
.header h1 { font-size: 22pt; margin-bottom: 4px; color: #2c3e50; }
.header .stage { font-style: italic; font-size: 12pt; color: #555; }
.header .date  { font-style: italic; font-size: 10pt; color: #777; }
hr { border: none; border-top: 1px solid #ccc; margin: 16px 0; }
h1 { font-size: 18pt; color: #2c3e50; margin-top: 18px; }
h2 { font-size: 15pt; color: #2c3e50; margin-top: 14px; }
h3 { font-size: 13pt; color: #34495e; margin-top: 12px; }
ul, ol { margin-left: 18px; margin-bottom: 8px; }
li { margin-bottom: 4px; }
p  { margin-bottom: 6px; }
.disclaimer {
    margin-top: 30px; font-style: italic; font-size: 9pt;
    color: #888; border-top: 1px solid #ddd; padding-top: 10px;
}
"""


def _try_generate_pdf(report_data: dict) -> bytes | None:
    """Try to build a PDF; return None if dependencies missing."""
    try:
        import markdown as md_lib
        from xhtml2pdf import pisa
    except ImportError:
        return None

    report_html = md_lib.markdown(
        report_data["report_content"],
        extensions=["extra", "sane_lists", "smarty", "nl2br"],
    )

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{_PDF_CSS}</style></head>
<body>
    <div class="header">
        <h1>{report_data["title"]}</h1>
        <p class="stage">Stage: {report_data["user_stage"]}</p>
        <p class="date">Generated: {report_data["generated_date"]}</p>
    </div><hr>
    {report_html}
    <div class="disclaimer">{report_data["disclaimer"]}</div>
</body></html>"""

    buf = io.BytesIO()
    status = pisa.CreatePDF(io.StringIO(html), dest=buf)
    if status.err:
        return None
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Section splitter (same logic as production)
# ---------------------------------------------------------------------------


def _split_report_sections(report_text: str) -> list[tuple[str, str]]:
    """Split a markdown report into (header, body) pairs on ### boundaries."""
    parts = re.split(r"^###\s+", report_text, flags=re.MULTILINE)
    sections = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        header, _, body = part.partition("\n")
        sections.append((header.strip(), body.strip()))
    return sections


# ---------------------------------------------------------------------------
# View
# ---------------------------------------------------------------------------


def render_clinical():
    """Render the clinical summary page with mocked AI insights."""
    render_header_with_back("back_clinical")

    st.markdown('<div class="page-title">Clinical AI Summary</div>', unsafe_allow_html=True)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # Date Range Selector
    today = datetime.now()
    thirty_days_ago = today - timedelta(days=30)

    date_range = st.date_input(
        "Select Report Period",
        value=(thirty_days_ago.date(), today.date()),
        max_value=today.date(),
        key="clinical_date_range_picker",
    )

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date_dt = datetime.combine(date_range[0], datetime.min.time())
        end_date_dt = datetime.combine(date_range[1], datetime.max.time())

        last_range = st.session_state.get("last_clinical_range")
        current_range = (date_range[0], date_range[1])

        if "clinical_report" not in st.session_state or last_range != current_range:
            with st.spinner("Generating insights report..."):
                success, result, metrics = mock_generate_insights_report(
                    start_date=start_date_dt, end_date=end_date_dt
                )

                if success:
                    st.session_state.clinical_report = result
                    st.session_state.last_clinical_range = current_range
                    st.session_state.clinical_metrics = metrics
                    st.success("Report generated successfully!")
                else:
                    st.error(f"{result}")
                    if "clinical_report" in st.session_state:
                        del st.session_state.clinical_report

        # Display the report
        if "clinical_report" in st.session_state:
            report_text = st.session_state.clinical_report

            st.markdown("---")
            sections = _split_report_sections(report_text)

            for header, body in sections:
                with st.container(border=True):
                    st.markdown(f"### {header}")
                    st.markdown(body)

            st.markdown("---")

            # Export button
            col1, col2, col3 = st.columns([1, 1, 1])
            with col2:
                user_profile = st.session_state.get("user_profile", {})
                metrics_for_pdf = st.session_state.get("clinical_metrics")
                report_data = mock_format_report_for_pdf(report_text, user_profile, metrics_for_pdf)
                report_data["title"] = f"Clinical Summary ({date_range[0]} to {date_range[1]})"

                pdf_bytes = _try_generate_pdf(report_data)
                if pdf_bytes:
                    st.download_button(
                        label="Export PDF",
                        data=pdf_bytes,
                        file_name=f"clinical_summary_{date_range[0]}_{date_range[1]}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                    )
                else:
                    # Fallback: plain-text download
                    st.download_button(
                        label="Export Report (.txt)",
                        data=report_text.encode("utf-8"),
                        file_name=f"clinical_summary_{date_range[0]}_{date_range[1]}.txt",
                        mime="text/plain",
                        use_container_width=True,
                    )
        else:
            st.info("Select a date range above to generate your clinical insights report.")
    else:
        st.info("Please select a complete date range (Start and End date).")
