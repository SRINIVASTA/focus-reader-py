import fitz
import pytest

from src.config import ReaderConfig
from src.pdf_engine import PDFProcessingError, process_pdf_bytes


def _create_sample_pdf(pages_text: list[str]) -> bytes:
    doc = fitz.open()
    for text in pages_text:
        page = doc.new_page(width=595, height=842)
        page.insert_text((72, 120), text, fontsize=12)
    return doc.tobytes()


def test_extracts_visual_lines_and_metadata() -> None:
    pdf_bytes = _create_sample_pdf([
        "Chapter One\nFirst body sentence.\nSecond body sentence.",
        "Page Two Header\nThird body sentence.",
    ])
    result = process_pdf_bytes(pdf_bytes)

    assert result.page_count == 2
    assert len(result.lines) == 5
    assert result.lines[0].text == "Chapter One"
    assert result.lines[0].page == 1
    assert result.lines[3].page == 2
    assert result.total_words == 14


def test_detects_marginalia_in_header_and_footer() -> None:
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    page.insert_text((72, 30), "RUNNING HEADER", fontsize=9)
    page.insert_text((72, 300), "Actual body paragraph text.", fontsize=12)
    page.insert_text((280, 820), "1", fontsize=9)

    result = process_pdf_bytes(doc.tobytes())
    assert result.lines[0].marginalia is True
    assert result.lines[1].marginalia is False
    assert result.lines[2].marginalia is True


def test_raises_on_corrupted_pdf() -> None:
    with pytest.raises(PDFProcessingError, match="corrupted"):
        process_pdf_bytes(b"not-a-valid-pdf")


def test_enforces_max_page_limit() -> None:
    pdf_bytes = _create_sample_pdf(["Page 1", "Page 2", "Page 3"])
    strict_config = ReaderConfig(max_pages=2)
    with pytest.raises(PDFProcessingError, match="maximum limit"):
        process_pdf_bytes(pdf_bytes, config=strict_config)
