import base64
import hashlib
import fitz  # PyMuPDF

from src.config import DEFAULT_CONFIG, ReaderConfig
from src.models import LineBox, PageData, ProcessedDocument, TocEntry


class PDFProcessingError(Exception):
    """Raised when a PDF is invalid, encrypted, or exceeds page limits."""


def process_pdf_bytes(
    pdf_bytes: bytes,
    config: ReaderConfig = DEFAULT_CONFIG,
) -> ProcessedDocument:
    """Extracts page images, Table of Contents, margin crop boxes, and visual line coordinates."""
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise PDFProcessingError("Unable to open PDF. The file may be corrupted.") from exc

    if doc.needs_pass:
        raise PDFProcessingError("Password-protected PDFs are not supported.")

    if len(doc) > config.max_pages:
        raise PDFProcessingError(f"Document exceeds the maximum limit of {config.max_pages} pages.")

    doc_hash = hashlib.sha256(pdf_bytes).hexdigest()[:16]
    toc = [TocEntry(level=lvl, title=title, page=page) for lvl, title, page in doc.get_toc()]

    pages_data: list[PageData] = []
    all_lines: list[LineBox] = []
    total_words = 0

    for page_idx, page in enumerate(doc):
        rect = page.rect
        w, h = rect.width, rect.height

        pix = page.get_pixmap(
            matrix=fitz.Matrix(config.render_dpi_scale, config.render_dpi_scale),
            alpha=False,
        )
        img_b64 = base64.b64encode(pix.tobytes("png")).decode("ascii")

        text_dict = page.get_text("dict")
        raw_lines: list[dict] = []
        min_x0, min_y0, max_x1, max_y1 = 1.0, 1.0, 0.0, 0.0

        for block in text_dict.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                spans = line.get("spans", [])
                line_text = "".join(s.get("text", "") for s in spans).strip()
                if not line_text:
                    continue

                x0, y0, x1, y1 = line["bbox"]
                nx0 = max(0.0, x0 / w)
                ny0 = max(0.0, y0 / h)
                nx1 = min(1.0, x1 / w)
                ny1 = min(1.0, y1 / h)

                min_x0 = min(min_x0, nx0)
                min_y0 = min(min_y0, ny0)
                max_x1 = max(max_x1, nx1)
                max_y1 = max(max_y1, ny1)

                is_marginalia = (
                    ny1 < config.marginalia_top_threshold
                    or ny0 > config.marginalia_bottom_threshold
                )
                raw_lines.append({
                    "text": line_text,
                    "x0": nx0,
                    "y0": ny0,
                    "x1": nx1,
                    "y1": ny1,
                    "marginalia": is_marginalia,
                    "words": len(line_text.split()),
                })

        raw_lines.sort(key=lambda item: (round(item["y0"], 3), item["x0"]))

        page_line_indices: list[int] = []
        for line_idx, item in enumerate(raw_lines):
            global_idx = len(all_lines)
            line_box = LineBox(
                text=item["text"],
                x0=item["x0"],
                y0=item["y0"],
                x1=item["x1"],
                y1=item["y1"],
                marginalia=item["marginalia"],
                words=item["words"],
                global_idx=global_idx,
                page=page_idx + 1,
                page_line=line_idx + 1,
            )
            all_lines.append(line_box)
            page_line_indices.append(global_idx)
            total_words += line_box.words

        pad = config.crop_padding
        crop_box = (
            [
                max(0.0, min_x0 - pad),
                max(0.0, min_y0 - pad),
                min(1.0, max_x1 + pad),
                min(1.0, max_y1 + pad),
            ]
            if raw_lines
            else [0.0, 0.0, 1.0, 1.0]
        )

        pages_data.append(
            PageData(
                page=page_idx + 1,
                width=w,
                height=h,
                img=img_b64,
                line_indices=page_line_indices,
                crop=crop_box,
            )
        )

    return ProcessedDocument(
        doc_id=doc_hash,
        toc=toc,
        pages=pages_data,
        lines=all_lines,
        total_words=total_words,
        page_count=len(doc),
    )
