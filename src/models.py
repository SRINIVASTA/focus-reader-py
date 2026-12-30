from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class LineBox:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    marginalia: bool
    words: int
    global_idx: int
    page: int
    page_line: int


@dataclass(frozen=True)
class PageData:
    page: int
    width: float
    height: float
    img: str
    line_indices: list[int]
    crop: list[float]


@dataclass(frozen=True)
class TocEntry:
    level: int
    title: str
    page: int


@dataclass(frozen=True)
class ProcessedDocument:
    doc_id: str
    toc: list[TocEntry]
    pages: list[PageData]
    lines: list[LineBox]
    total_words: int
    page_count: int

    def to_dict(self) -> dict:
        return asdict(self)
