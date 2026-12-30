import streamlit as st

from src.config import DEFAULT_CONFIG
from src.models import ProcessedDocument
from src.pdf_engine import PDFProcessingError, process_pdf_bytes
from src.ui_renderer import build_reader_html

st.set_page_config(page_title="FocusReader • Enterprise Edition", layout="wide")

st.markdown(
    """
<style>
    .block-container {
        padding-top: 0.45rem;
        padding-bottom: 2.2rem;
        max-width: 100%;
    }
    header[data-testid="stHeader"] {
        display: none;
    }
    .hero-header {
        text-align: center;
        margin-bottom: 0.4rem;
    }
    .hero-title {
        font-size: 1.35rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #f8fafc;
        margin: 0;
        display: inline-flex;
        align-items: center;
        gap: 8px;
    }
    .hero-badge {
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        padding: 2px 8px;
        border-radius: 999px;
        background: rgba(255, 75, 75, 0.16);
        color: #ff6b6b;
        border: 1px solid rgba(255, 75, 75, 0.35);
    }
    div[data-testid="stFileUploader"] section {
        padding: 0.35rem 0.75rem;
        min-height: 44px;
        border-radius: 8px;
    }
    div[data-testid="stFileUploader"] section > div {
        padding: 0;
    }
    div[data-testid="stFileUploader"] small {
        display: none;
    }
</style>
""",
    unsafe_allow_html=True,
)

@st.cache_data(show_spinner="Rendering pages, Table of Contents & visual lines...")
def get_cached_document(pdf_bytes: bytes) -> ProcessedDocument:
    return process_pdf_bytes(pdf_bytes, DEFAULT_CONFIG)

def render_footer() -> None:
    footer_html = (
        '<div style="position:fixed;bottom:0;left:0;right:0;background:#0e1117;'
        'border-top:1px solid #262730;padding:6px 16px;text-align:center;'
        'font-size:12px;color:#cbd5e1;z-index:99999;">'
        '🎯 <strong>FocusReader • Enterprise Edition</strong> • Built by '
        '<strong>T A Srinivas (Srinivasta)</strong> • Tanakala AI Solutions '
        '<span style="margin:0 8px;color:#64748b;">|</span>'
        '<a href="https://linkedin.com" target="_blank" '
        'rel="noopener noreferrer" '
        'style="color:#60a5fa;text-decoration:none;font-weight:500;">LinkedIn</a>'
        '<span style="margin:0 8px;color:#64748b;">•</span>'
        '<a href="https://github.io" target="_blank" '
        'rel="noopener noreferrer" '
        'style="color:#60a5fa;text-decoration:none;font-weight:500;">Website</a>'
        '<span style="margin:0 8px;color:#64748b;">•</span>'
        '<a href="mailto:tasrinivass@gmail.com" '
        'style="color:#60a5fa;text-decoration:none;font-weight:500;">Email</a>'
        '</div>'
    )
    st.markdown(footer_html, unsafe_allow_html=True)

def main() -> None:
    if "pdf_bytes" not in st.session_state:
        st.session_state.pdf_bytes = None
        st.session_state.pdf_name = None

    # Landing state: show full hero title & uploader
    if st.session_state.pdf_bytes is None:
        st.markdown(
            '<div class="hero-header"><h1 class="hero-title">FocusReader '
            '<span class="hero-badge">Enterprise Edition</span></h1></div>',
            unsafe_allow_html=True,
        )
        _, center_col, _ = st.columns([1.3, 1.4, 1.3])
        with center_col:
            uploaded_file = st.file_uploader(
                "Open PDF",
                type=["pdf"],
                label_visibility="collapsed",
            )
        if uploaded_file:
            st.session_state.pdf_bytes = uploaded_file.getvalue()
            st.session_state.pdf_name = uploaded_file.name
            st.rerun()

        _, info_col, _ = st.columns([1, 2, 1])
        with info_col:
            st.info(
                "Upload a PDF above to launch FocusReader in distraction-free mode. "
                "Click '☰ Controls' (or press H) anytime to reveal settings."
            )
        render_footer()
        return

    # Reading state: collapse header & uploader into a tiny single-button bar
    top_left, top_mid, top_right = st.columns([1, 4, 1])
    with top_left:
        if st.button("📂 New PDF", use_container_width=True):
            st.session_state.pdf_bytes = None
            st.session_state.pdf_name = None
            st.rerun()
    with top_mid:
        st.markdown(
            '<div style="text-align:center;padding-top:4px;font-size:13px;color:#94a3b8;">'
            f'Reading <strong>{st.session_state.pdf_name}</strong> · '
            'Click <strong>☰ Controls</strong> (or press <strong>H</strong>) for tools</div>',
            unsafe_allow_html=True,
        )

    try:
        doc = get_cached_document(st.session_state.pdf_bytes)
    except PDFProcessingError as err:
        st.error(str(err))
        render_footer()
        return

    if not doc.lines:
        st.warning("No selectable text lines detected in this PDF (it may be a scanned image).")
        render_footer()
        return

    reader_html = build_reader_html(doc=doc, filename=st.session_state.pdf_name)
    st.iframe(reader_html, height=780)
    render_footer()

if __name__ == "__main__":
    main()
