from dataclasses import dataclass


@dataclass(frozen=True)
class ReaderConfig:
    max_pages: int = 250
    render_dpi_scale: float = 2.0
    marginalia_top_threshold: float = 0.065
    marginalia_bottom_threshold: float = 0.935
    crop_padding: float = 0.03
    default_wpm: int = 240
    viewport_height: int = 740


DEFAULT_CONFIG = ReaderConfig()
