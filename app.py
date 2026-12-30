import json
import fitz  # PyMuPDF
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="LineFocus PDF Reader", layout="wide")

st.title("LineFocus PDF Reader")
st.caption("Upload a PDF to read line-by-line without distractions. Use Up/Down arrow keys or click any line.")

uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

# Sidebar controls for customizing the reading experience
with st.sidebar:
    st.header("Reader Settings")
    font_size = st.slider("Font Size (px)", min_value=14, max_value=32, value=20)
    dim_opacity = st.slider("Dimmed Text Opacity", min_value=0.05, max_value=0.60, value=0.20, step=0.05)
    theme = st.radio("Theme", ["Dark", "Light", "Sepia"])

if uploaded_file is not None:
    # Extract lines using PyMuPDF
    pdf_bytes = uploaded_file.read()
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    
    lines = []
    for page_num, page in enumerate(doc):
        text = page.get_text("text")
        page_lines = [line.strip() for line in text.split("\n") if line.strip()]
        if page_lines:
            lines.append(f"--- Page {page_num + 1} ---")
            lines.extend(page_lines)

    if not lines:
        st.warning("No readable text found in this PDF. It might be a scanned image.")
    else:
        # Theme color palettes
        themes = {
            "Dark": {"bg": "#121212", "text": "#f5f5f5", "highlight": "#262626", "accent": "#4da6ff"},
            "Light": {"bg": "#ffffff", "text": "#1a1a1a", "highlight": "#f0f4f8", "accent": "#0066cc"},
            "Sepia": {"bg": "#f4ecd8", "text": "#433422", "highlight": "#e9dec3", "accent": "#8b5a2b"},
        }
        colors = themes[theme]
        lines_json = json.dumps(lines)

        # Custom HTML/JS component for zero-lag keyboard & click navigation
        reader_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            body {{
                background-color: {colors['bg']};
                color: {colors['text']};
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                font-size: {font_size}px;
                line-height: 1.7;
                margin: 0;
                padding: 40px 20px;
                display: flex;
                justify-content: center;
            }}
            #container {{
                max-width: 800px;
                width: 100%;
                padding-bottom: 50vh;
            }}
            .line {{
                opacity: {dim_opacity};
                padding: 8px 14px;
                border-radius: 6px;
                cursor: pointer;
                transition: opacity 0.15s ease, background-color 0.15s ease;
                border-left: 4px solid transparent;
            }}
            .line:hover {{
                opacity: 0.65;
            }}
            .line.active {{
                opacity: 1.0;
                background-color: {colors['highlight']};
                border-left: 4px solid {colors['accent']};
                font-weight: 500;
            }}
            .page-marker {{
                font-size: 0.75em;
                text-transform: uppercase;
                letter-spacing: 1px;
                margin-top: 24px;
            }}
            #controls {{
                position: fixed;
                bottom: 16px;
                right: 24px;
                background: {colors['highlight']};
                border: 1px solid {colors['accent']};
                padding: 8px 14px;
                border-radius: 20px;
                font-size: 13px;
                color: {colors['text']};
                box-shadow: 0 4px 12px rgba(0,0,0,0.2);
            }}
        </style>
        </head>
        <body>
            <div id="container"></div>
            <div id="controls">Line <span id="counter">1</span> / {len(lines)} • Use ↑ / ↓ or Click</div>

            <script>
                const lines = {lines_json};
                const container = document.getElementById('container');
                const counter = document.getElementById('counter');
                let currentIndex = 0;

                // Render all lines
                lines.forEach((text, index) => {{
                    const div = document.createElement('div');
                    div.className = 'line' + (text.startsWith('--- Page') ? ' page-marker' : '');
                    div.textContent = text;
                    div.onclick = () => setFocus(index);
                    container.appendChild(div);
                }});

                const lineElements = document.querySelectorAll('.line');

                function setFocus(index) {{
                    if (index < 0 || index >= lineElements.length) return;
                    lineElements[currentIndex].classList.remove('active');
                    currentIndex = index;
                    const activeEl = lineElements[currentIndex];
                    activeEl.classList.add('active');
                    counter.textContent = currentIndex + 1;
                    activeEl.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
                }}

                // Initialize first line
                if (lineElements.length > 0) {{
                    setFocus(0);
                }}

                // Keyboard navigation
                window.addEventListener('keydown', (e) => {{
                    if (e.key === 'ArrowDown' || e.key === 'j' || e.key === ' ') {{
                        e.preventDefault();
                        setFocus(currentIndex + 1);
                    }} else if (e.key === 'ArrowUp' || e.key === 'k') {{
                        e.preventDefault();
                        setFocus(currentIndex - 1);
                    }}
                }});
            </script>
        </body>
        </html>
        """

        components.html(reader_html, height=700, scrolling=True)
