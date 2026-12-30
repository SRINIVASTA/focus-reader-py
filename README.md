# FocusReader — Attentive PDF Reader

A distraction-free, layout-preserving PDF reader built with **Python**, **PyMuPDF**, and **Streamlit**—designed to keep visual focus anchored line-by-line without reflowing typography or losing spatial context.

## About

FocusReader provides a fast, enterprise-structured reading workspace that renders original PDF page geometry (preserving drop caps, footnotes, margins, and multi-column layouts) while overlaying an interactive spotlight mask or reading ruler.

Built and maintained by [@SRINIVASTA](https://github.com/SRINIVASTA), this repository pairs a cached **PyMuPDF** layout and bounding-box analyzer with a zero-lag HTML5/CSS/JS interactive reader, automated **Ruff** linting, and **Pytest** CI pipelines.

<img src="assets/desktop.png" alt="FocusReader Desktop Interface">

## Modules in this repo

| Module | Description |
| :--- | :--- |
| `app.py` | Streamlit web gateway with centered hero header, compact PDF uploader, and `@st.cache_data` document caching. |
| `src/config.py` | Frozen `ReaderConfig` dataclass managing page limits, 2x DPI render scale, marginalia thresholds, and crop padding. |
| `src/models.py` | Strongly-typed dataclasses (`LineBox`, `PageData`, `TocEntry`, `ProcessedDocument`) for clean data serialization. |
| `src/pdf_engine.py` | PyMuPDF layout engine that extracts 2x PNG page canvases, PDF bookmarks (TOC), margin crop boxes, and normalized line coordinates. |
| `src/ui_renderer.py` | Standalone HTML5/CSS/JS reader builder supporting 1/3/5-line focus, Dim/Ruler modes, `Shift` Peek, Auto-Scroll WPM, and `localStorage` bookmarks. |
| `tests/test_pdf_engine.py` | Automated Pytest suite validating line extraction, marginalia detection, corrupted PDF handling, and page limits using in-memory PDFs. |

### Architecture & Workflow

```mermaid
flowchart TD
    subgraph User_Interface_Layer["User Interface Layer — Streamlit Cloud / Localhost 8501"]
        A["app.py<br>Streamlit Web Gateway & Hero UI"] e1@-->|"Upload PDF Bytes"| B{"SHA-256 Cache Check"}
    end

    subgraph PDF_Analysis_Layer["PDF Layout & Geometry Engine"]
        B e2@-->|"Cache Miss"| C["src/pdf_engine.py<br>PyMuPDF Layout & TOC Analyzer"]
        C e3@-->|"2x DPI Render"| D["High-Res Page PNGs"]
        C e4@-->|"BBox Normalization"| E["Line Coordinates & Marginalia Tags"]
        C e5@-->|"Bounds Detection"| F["Auto Margin Crop & TOC Tree"]
    end

    subgraph Data_Model_Layer["Typed Serialization Layer"]
        D & E & F e6@-->|"Structured Payload"| G["src/models.py<br>ProcessedDocument Dataclass"]
    end

    subgraph Interactive_Reader_Layer["Zero-Lag Browser Reader Engine"]
        G e7@-->|"XSS-Safe JSON"| H["src/ui_renderer.py<br>HTML5 / CSS / JS Spotlight Canvas"]
        H e8@-->|"Focus Controls"| I["1/3/5 Line Dim Mask & Ruler Bar"]
        H e9@-->|"Navigation & Speed"| J["Shift Peek, Wheel Step, Search & WPM Auto-Scroll"]
        H e10@-->|"State Persistence"| K["Jump-Back Stack & LocalStorage Position"]
    end

    e1@{ animate: true }
    e2@{ animate: true }
    e3@{ animate: true }
    e4@{ animate: true }
    e5@{ animate: true }
    e6@{ animate: true }
    e7@{ animate: true }
    e8@{ animate: true }
    e9@{ animate: true }
    e10@{ animate: true }
```

### Key Capabilities

* **Original Page Geometry & Zoom:** Preserves exact document typography and layout with `−` / `+` zoom, **Fit Width**, **Fit Page**, and **Margin Crop**.
* **Spotlight Mask & Reading Ruler:** Switch between **Dim** (customizable opacity spotlight) and **Ruler** (underline guide) across **1, 3, or 5 lines**, or toggle focus off (`F`).
* **Instant Peek & Wheel Stepping:** Click **Peek** (or hold **`Shift`**) to momentarily reveal the full unmasked page, and toggle **Wheel** mode to step line-by-line with your mouse wheel.
* **Smart Navigation & Persistence:** Auto-skips running headers and page numbers, extracts the PDF **Table of Contents**, supports **`Ctrl/Cmd + F`** search, tracks **↩ Back** jump history, and saves your reading position in `localStorage`.

## Repository Structure

```text
focus-reader-py/
├── .github/
│   └── workflows/
│       └── ci.yml                # Automated Ruff linter & Pytest CI pipeline
├── .streamlit/
│   └── config.toml               # Dark theme, XSRF security, & 25 MB upload limit
├── assets/
│   └── desktop.png               # Application preview screenshot
├── src/
│   ├── __init__.py
│   ├── config.py                 # Reader configuration & threshold constants
│   ├── models.py                 # Typed document & bounding-box dataclasses
│   ├── pdf_engine.py             # PyMuPDF page renderer & line coordinate extractor
│   └── ui_renderer.py            # Interactive HTML/CSS/JS reader generator
├── tests/
│   ├── __init__.py
│   └── test_pdf_engine.py        # Unit tests for PDF parsing & validation
├── .gitignore
├── app.py                        # Main Streamlit web entry point
├── pyproject.toml                # Ruff & Pytest configuration
├── README.md
└── requirements.txt              # Pinned Python dependencies
```

## Installation & Local Setup

You can clone and run FocusReader locally across Windows, macOS, and Linux:

### 1. Clone the repository

```bash
git clone https://github.com
cd focus-reader-py
```

### 2. Set up Python environment

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Launch the application

```bash
streamlit run app.py
```

Open your browser and navigate to `http://localhost:8501`.

### 4. Run Linting & Unit Tests

```bash
pip install pytest ruff
ruff check src tests app.py
pytest -v
```

## License

This repository is licensed under the MIT License — Copyright (c) 2026 [SRINIVASTA](https://github.com/SRINIVASTA).

## Disclaimer

This project is intended for personal productivity, focused reading, and educational study. Users are responsible for respecting copyright laws and licensing terms for any PDF documents opened in the application.

## ⭐ Support & Contribution

If you clone, test, or build upon this repository, please consider giving it a **Star (⭐)** on GitHub—it helps others discover the project and supports continued development.

* **Found a bug or have an idea?** Open an [Issue](https://github.com).
* **Want to improve the code?** Feel free to **Fork** this repository and submit a Pull Request.

---

* **Lead Architect & Developer:** [Srinivasta](https://github.com/SRINIVASTA)

### 🌐 Let’s Connect

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/srinivas-t-a-557637119/)
[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=for-the-badge&logo=kaggle&logoColor=white)](https://www.kaggle.com/srinivasta)
[![Email](https://img.shields.io/badge/Email-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:tasrinivass@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/SRINIVASTA)
[![Website](https://img.shields.io/badge/Website-000000?style=for-the-badge&logo=website&logoColor=white)](https://srinivasta.github.io)

💡 *Engineered with spatial document analysis to keep long-form reading calm, focused, and distraction-free.*
