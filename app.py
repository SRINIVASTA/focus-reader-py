import streamlit as st
import streamlit.components.v1 as components

from src.config import DEFAULT_CONFIG
from src.models import ProcessedDocument
from src.pdf_engine import PDFProcessingError, process_pdf_bytes
from src.ui_renderer import build_reader_html

st.set_page_config(page_title="LineFocus — Attentive PDF Reader", layout="wide")

st.markdown(
    """
<style>
    .block-container { padding-top: 0.75rem; padding-bottom: 0rem; max-width: 100%; }
    header[data-testid="stHeader"] { display: none; }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Rendering pages, Table of Contents & visual lines...")
def get_cached_document(pdf_bytes: bytes) -> ProcessedDocument:
    return process_pdf_bytes(pdf_bytes, DEFAULT_CONFIG)


def main() -> None:
    col1, col2 = st.columns([3, 1])
    with col1:
        uploaded_file = st.file_uploader("Open PDF", type=["pdf"], label_visibility="collapsed")
    with col2:
        st.caption("LineFocus • Enterprise Edition")

    if not uploaded_file:
        st.info(
            "Upload a PDF above to launch LineFocus with original page layout, "
            "1/3/5 line focus, Dim/Ruler, Margin Crop, TOC, Shift-to-Peek, and Auto-Scroll WPM."
        )
        return

    try:
        doc = get_cached_document(uploaded_file.getvalue())
    except PDFProcessingError as err:
        st.error(str(err))
        return

    if not doc.lines:
        st.warning("No selectable text lines detected in this PDF (it may be a scanned image).")
        return

    reader_html = build_reader_html(doc=doc, filename=uploaded_file.name)
    components.html(reader_html, height=DEFAULT_CONFIG.viewport_height, scrolling=False)


if __name__ == "__main__":
    main()
