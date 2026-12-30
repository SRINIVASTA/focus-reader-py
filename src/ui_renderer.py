import html
import json

from src.models import ProcessedDocument

def _get_reader_styles() -> str:
    return """
  :root {
    --bg: #0e1117;
    --panel: #1b1d22;
    --text: #f3f4f6;
    --muted: #9ca3af;
    --border: #2e323b;
    --accent: #60a5fa;
    --dim-color: rgba(10, 12, 18, 0.65);
    --img-filter: none;
  }
  [data-theme="sepia"] {
    --bg: #ebe3d1;
    --panel: #f7f1e3;
    --text: #3b2f23;
    --muted: #7c6a56;
    --border: #dcd0b8;
    --accent: #9a5b25;
    --dim-color: rgba(45, 34, 22, 0.56);
    --img-filter: sepia(0.28) brightness(0.97);
  }
  [data-theme="dark"] {
    --bg: #111215;
    --panel: #1b1d22;
    --text: #f3f4f6;
    --muted: #9ca3af;
    --border: #2e323b;
    --accent: #60a5fa;
    --dim-color: rgba(0, 0, 0, 0.72);
    --img-filter: invert(0.90) hue-rotate(180deg) contrast(0.92);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    height: 100vh;
    display: flex;
    overflow: hidden;
  }
  /* Floating Toggle Button (Always accessible) */
  #zen-toggle {
    position: fixed;
    top: 12px;
    left: 12px;
    z-index: 80;
    background: var(--panel);
    color: var(--text);
    border: 1px solid var(--border);
    box-shadow: 0 4px 12px rgba(0,0,0,0.14);
    border-radius: 999px;
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 600;
    opacity: 0.85;
    transition: opacity 0.15s ease;
  }
  #zen-toggle:hover { opacity: 1; border-color: var(--accent); }

  #sidebar {
    width: 280px;
    background: var(--panel);
    border-right: 1px solid var(--border);
    padding: 46px 14px 14px 14px;
    display: flex;
    flex-direction: column;
    gap: 11px;
    overflow-y: auto;
    font-size: 12.5px;
    flex-shrink: 0;
    transition: margin-left 0.2s ease, opacity 0.2s ease;
  }
  body.zen-mode #sidebar {
    margin-left: -280px;
    opacity: 0;
    pointer-events: none;
  }
  .doc-title {
    font-weight: 600;
    font-size: 13px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    padding-bottom: 6px;
    border-bottom: 1px solid var(--border);
  }
  .group { display: flex; flex-direction: column; gap: 5px; }
  .label {
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
    font-weight: 600;
    display: flex;
    justify-content: space-between;
  }
  .row { display: flex; gap: 4px; flex-wrap: wrap; align-items: center; }
  button, input, select {
    background: var(--bg);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 4px 8px;
    font-size: 12px;
    cursor: pointer;
  }
  button:hover { border-color: var(--accent); }
  button.active {
    background: var(--accent);
    color: #fff;
    border-color: var(--accent);
    font-weight: 600;
  }
  input[type="text"], input[type="number"] { width: 100%; cursor: text; }
  input[type="range"] { width: 100%; padding: 0; }
  #toc-box {
    max-height: 130px;
    overflow-y: auto;
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 4px;
    background: var(--bg);
  }
  .toc-item {
    padding: 3px 6px;
    border-radius: 4px;
    cursor: pointer;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    font-size: 11.5px;
  }
  .toc-item:hover { background: var(--panel); color: var(--accent); }
  #viewport {
    flex: 1;
    overflow: auto;
    padding: 20px 24px 90px 24px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 22px;
    position: relative;
  }
  .page-wrapper {
    position: relative;
    background: #fff;
    box-shadow: 0 8px 24px rgba(0,0,0,0.12);
    border-radius: 2px;
    overflow: hidden;
    flex-shrink: 0;
  }
  .page-inner {
    position: relative;
    width: 100%;
    height: 100%;
    transform-origin: top left;
  }
  .page-inner img {
    display: block;
    width: 100%;
    height: 100%;
    user-select: none;
    filter: var(--img-filter);
  }
  .dim-top, .dim-bottom {
    position: absolute;
    left: 0;
    right: 0;
    background: var(--dim-color);
    pointer-events: none;
    transition: opacity 0.12s ease;
  }
  .dim-top { top: 0; }
  .dim-bottom { bottom: 0; }
  .focus-band {
    position: absolute;
    left: 0;
    right: 0;
    pointer-events: none;
    border-top: 1.5px solid var(--accent);
    border-bottom: 1.5px solid var(--accent);
    background: rgba(37, 99, 235, 0.05);
    transition: top 0.08s ease, height 0.08s ease, opacity 0.12s ease;
  }
  .ruler-line {
    position: absolute;
    left: 3%;
    right: 3%;
    height: 2.5px;
    background: var(--accent);
    pointer-events: none;
    display: none;
  }
  .focus-off .dim-top, .focus-off .dim-bottom, .focus-off .focus-band, .focus-off .ruler-line,
  .peeking .dim-top, .peeking .dim-bottom, .peeking .focus-band, .peeking .ruler-line {
    opacity: 0 !important;
  }
  .line-hitbox { position: absolute; cursor: pointer; }
  .line-hitbox:hover { background: rgba(37, 99, 235, 0.13); }
  #hud {
    position: fixed;
    bottom: 14px;
    right: 22px;
    background: var(--panel);
    border: 1px solid var(--border);
    box-shadow: 0 6px 20px rgba(0,0,0,0.18);
    border-radius: 999px;
    padding: 6px 14px;
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    z-index: 50;
    transition: opacity 0.2s ease, transform 0.2s ease;
  }
  body.zen-mode #hud {
    opacity: 0;
    pointer-events: none;
    transform: translateY(16px);
  }
  #jump-back {
    display: none;
    background: var(--accent);
    color: #fff;
    border: none;
    border-radius: 999px;
    padding: 3px 10px;
    font-weight: 500;
  }
  #help-modal {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.45);
    z-index: 100;
    align-items: center;
    justify-content: center;
  }
  #help-card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px 22px;
    max-width: 360px;
    width: 90%;
    font-size: 13px;
    line-height: 1.6;
  }
"""
def build_reader_html(doc: ProcessedDocument, filename: str) -> str:
    """Renders the interactive LineFocus reader HTML/JS bundle."""
    payload_json = json.dumps(doc.to_dict()).replace("</", "<\\/")
    safe_name = html.escape(filename, quote=True)
    styles = _get_reader_styles()

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>{styles}</style>
</head>
<body data-theme="light" class="zen-mode">
  <button id="zen-toggle" onclick="toggleZenMode()" title="Show/Hide all controls (H)">☰ Controls</button>

  <aside id="sidebar">
    <div class="doc-title" title="{safe_name}">{safe_name}</div>
    <button onclick="window.top.location.href='?reset=1'" style="width:100%;font-weight:600;">📂 Open New PDF</button>

    <div class="group" id="toc-group" style="display:none;">
      <div class="label">Contents</div>
      <div id="toc-box"></div>
    </div>

    <div class="group">
      <div class="label"><span>Jump to page</span><span id="page-indicator">1 / {doc.page_count}</span></div>
      <div class="row">
        <input type="number" id="page-input" min="1" max="{doc.page_count}" value="1" style="width:72px;" />
        <button onclick="jumpToPageInput()">Go</button>
      </div>
    </div>

    <div class="group">
      <div class="label"><span>Find text in document</span><span id="search-status"></span></div>
      <div class="row">
        <input type="text" id="search-input" placeholder="Find text…" style="flex:1;" onkeydown="if(event.key==='Enter') findNext(1)" />
        <button onclick="findNext(-1)">‹</button>
        <button onclick="findNext(1)">›</button>
      </div>
    </div>

    <div class="group">
      <div class="label"><span>Focus (F)</span><span>Lines</span></div>
      <div class="row">
        <button id="focus-toggle" class="active" onclick="toggleFocusEnabled()">On</button>
        <button id="win-1" class="active" onclick="setWindowSize(1)">1</button>
        <button id="win-3" onclick="setWindowSize(3)">3</button>
        <button id="win-5" class="active" onclick="setWindowSize(5)">5</button>
        <button id="mode-dim" class="active" onclick="setFocusMode('dim')">Dim</button>
        <button id="mode-ruler" onclick="setFocusMode('ruler')">Ruler</button>
      </div>
    </div>

    <div class="group">
      <div class="label"><span>Dim Opacity</span><span id="opacity-label">60%</span></div>
      <input type="range" id="opacity-slider" min="15" max="90" value="60" oninput="setDimOpacity(this.value)" />
    </div>

    <div class="group">
      <div class="label"><span>Zoom</span><span id="zoom-label">115%</span></div>
      <div class="row">
        <button onclick="changeZoom(-0.15)">−</button>
        <button onclick="changeZoom(0.15)">+</button>
        <button onclick="fitWidth()">Fit W</button>
        <button onclick="fitPage()">Fit P</button>
        <button id="crop-btn" onclick="toggleCrop()">Crop</button>
      </div>
    </div>

    <div class="group">
      <div class="label">Color Theme</div>
      <div class="row">
        <button id="theme-light" class="active" onclick="setTheme('light')">Light</button>
        <button id="theme-sepia" onclick="setTheme('sepia')">Sepia</button>
        <button id="theme-dark" onclick="setTheme('dark')">Dark</button>
      </div>
    </div>

    <div class="group">
      <div class="label"><span>Auto-Scroll Speed</span><span id="wpm-label">Off</span></div>
      <div class="row">
        <button id="auto-btn" onclick="toggleAutoPlay()">▶ Play</button>
        <input type="range" id="wpm-slider" min="120" max="600" step="20" value="240" style="flex:1;" oninput="updateWpm(this.value)" />
      </div>
    </div>

    <div class="group">
      <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">
        <input type="checkbox" id="skip-marginalia" checked /> Skip running headers &amp; page #
      </label>
      <button onclick="toggleHelp()" style="margin-top:4px;">Keyboard Shortcuts (?)</button>
    </div>
  </aside>

  <main id="viewport"></main>

  <div id="hud">
    <span id="stats-label">~1 min left · 0%</span>
    <button id="jump-back" onclick="jumpBack()">↩ Back</button>
    <button onclick="stepLine(-1)" title="Previous line (↑)">↑</button>
    <button onclick="stepLine(1)" title="Next line (↓)">↓</button>
    <button id="peek-btn" onclick="togglePeek()" title="Toggle Peek On/Off (or hold Shift)">Peek</button>
    <button id="wheel-btn" onclick="toggleWheelMode()" title="Scroll wheel steps lines">Wheel</button>
  </div>

  <div id="help-modal" onclick="if(event.target===this) toggleHelp()">
    <div id="help-card">
      <strong>FocusReader Shortcuts</strong>
      <ul style="padding-left:18px; margin:8px 0;">
        <li><b>H</b>: Show / Hide all controls (Clean Reading Mode)</li>
        <li><b>↓ / ↑</b> or <b>J / K</b>: Next / previous line</li>
        <li><b>Hold Shift</b>: Peek at full unmasked page</li>
        <li><b>F</b>: Toggle focus mask On / Off</li>
        <li><b>1 / 3 / 5</b>: Switch focus line window</li>
        <li><b>Space</b>: Toggle Auto-Scroll Play / Pause</li>
        <li><b>Ctrl/Cmd + F</b>: Open controls &amp; search</li>
      </ul>
      <button onclick="toggleHelp()" style="width:100%;">Close</button>
    </div>
  </div>
  <script>
    const DOC = {payload_json};
    const STORAGE_KEY = 'linefocus_pos_' + DOC.doc_id;
    const viewport = document.getElementById('viewport');

    let currentIdx = 0;
    let windowSize = 1;
    let focusMode = 'dim';
    let focusEnabled = true;
    let cropEnabled = false;
    let wheelStepMode = false;
    let isPeeking = false;
    let zoomScale = 1.15;
    let historyStack = [];
    let searchMatches = [];
    let searchCursor = -1;
    let autoTimer = null;
    let wpm = 240;

    function toggleZenMode(forceOpen = null) {{
      const isZen = forceOpen === true ? false : (forceOpen === false ? true : !document.body.classList.contains('zen-mode'));
      document.body.classList.toggle('zen-mode', isZen);
      document.getElementById('zen-toggle').textContent = isZen ? '☰ Controls' : '✕ Hide UI';
    }}

    if (DOC.toc && DOC.toc.length > 0) {{
      document.getElementById('toc-group').style.display = 'flex';
      const tocBox = document.getElementById('toc-box');
      DOC.toc.forEach(item => {{
        const div = document.createElement('div');
        div.className = 'toc-item';
        div.style.paddingLeft = ((item.level - 1) * 10 + 6) + 'px';
        div.textContent = `${{item.title}} (p.${{item.page}})`;
        div.onclick = () => {{
          const pObj = DOC.pages.find(p => p.page === item.page);
          if (pObj && pObj.line_indices.length) selectLine(pObj.line_indices[0], true);
        }};
        tocBox.appendChild(div);
      }});
    }}

    DOC.pages.forEach(p => {{
      const wrap = document.createElement('div');
      wrap.className = 'page-wrapper';
      wrap.id = 'page-' + p.page;

      const inner = document.createElement('div');
      inner.className = 'page-inner';

      const img = document.createElement('img');
      img.src = 'data:image/png;base64,' + p.img;
      inner.appendChild(img);

      const dimTop = document.createElement('div'); dimTop.className = 'dim-top';
      const dimBot = document.createElement('div'); dimBot.className = 'dim-bottom';
      const band = document.createElement('div'); band.className = 'focus-band';
      const ruler = document.createElement('div'); ruler.className = 'ruler-line';
      inner.append(dimTop, dimBot, band, ruler);

      p.line_indices.forEach(gIdx => {{
        const line = DOC.lines[gIdx];
        const hit = document.createElement('div');
        hit.className = 'line-hitbox';
        hit.style.left = (line.x0 * 100) + '%';
        hit.style.top = (line.y0 * 100) + '%';
        hit.style.width = ((line.x1 - line.x0) * 100) + '%';
        hit.style.height = ((line.y1 - line.y0) * 100) + '%';
        hit.onclick = () => selectLine(gIdx, true);
        inner.appendChild(hit);
      }});

      wrap.appendChild(inner);
      viewport.appendChild(wrap);
    }});

    function applyZoom() {{
      document.getElementById('zoom-label').textContent = Math.round(zoomScale * 100) + '%';
      DOC.pages.forEach(p => {{
        const wrap = document.getElementById('page-' + p.page);
        const inner = wrap.querySelector('.page-inner');
        const box = cropEnabled ? p.crop : new Array(0, 0, 1, 1);
        const cx0 = box.at(0);
        const cy0 = box.at(1);
        const cx1 = box.at(2);
        const cy1 = box.at(3);
        const cropW = Math.max(0.2, cx1 - cx0);
        const cropH = Math.max(0.2, cy1 - cy0);

        const fullW = p.width * zoomScale;
        const fullH = p.height * zoomScale;

        wrap.style.width = (fullW * cropW) + 'px';
        wrap.style.height = (fullH * cropH) + 'px';
        inner.style.width = fullW + 'px';
        inner.style.height = fullH + 'px';
        inner.style.transform = `translate(${{-cx0 * fullW}}px, ${{-cy0 * fullH}}px)`;
      }});
      renderFocus(false);
    }}

    function changeZoom(delta) {{
      zoomScale = Math.min(2.6, Math.max(0.5, zoomScale + delta));
      applyZoom();
    }}

    function fitWidth() {{
      const p = DOC.pages[0];
      const cropW = cropEnabled ? (p.crop.at(2) - p.crop.at(0)) : 1;
      zoomScale = (viewport.clientWidth - 64) / (p.width * cropW);
      applyZoom();
    }}

    function fitPage() {{
      const p = DOC.pages[0];
      const cropH = cropEnabled ? (p.crop.at(3) - p.crop.at(1)) : 1;
      zoomScale = (viewport.clientHeight - 64) / (p.height * cropH);
      applyZoom();
    }}

    function toggleCrop() {{
      cropEnabled = !cropEnabled;
      document.getElementById('crop-btn').classList.toggle('active', cropEnabled);
      applyZoom();
    }}

    function toggleFocusEnabled() {{
      focusEnabled = !focusEnabled;
      const btn = document.getElementById('focus-toggle');
      btn.textContent = focusEnabled ? 'On' : 'Off';
      btn.classList.toggle('active', focusEnabled);
      viewport.classList.toggle('focus-off', !focusEnabled);
    }}

    function setWindowSize(n) {{
      windowSize = n;
      [1, 3, 5].forEach(k => document.getElementById('win-' + k).classList.toggle('active', k === n));
      renderFocus(false);
    }}

    function setFocusMode(mode) {{
      focusMode = mode;
      document.getElementById('mode-dim').classList.toggle('active', mode === 'dim');
      document.getElementById('mode-ruler').classList.toggle('active', mode === 'ruler');
      renderFocus(false);
    }}

    function setDimOpacity(val) {{
      document.getElementById('opacity-label').textContent = val + '%';
      const alpha = val / 100;
      const theme = document.body.dataset.theme;
      const rgb = theme === 'dark' ? '0, 0, 0' : (theme === 'sepia' ? '45, 34, 22' : '15, 23, 42');
      document.documentElement.style.setProperty('--dim-color', `rgba(${{rgb}}, ${{alpha}})`);
    }}

    function setTheme(t) {{
      document.body.dataset.theme = t;
      ['light', 'sepia', 'dark'].forEach(k => document.getElementById('theme-' + k).classList.toggle('active', k === t));
      setDimOpacity(document.getElementById('opacity-slider').value);
    }}

    function setPeek(active) {{
      isPeeking = active;
      viewport.classList.toggle('peeking', isPeeking);
      document.getElementById('peek-btn').classList.toggle('active', isPeeking);
    }}

    function togglePeek() {{
      setPeek(!isPeeking);
    }}

    function toggleWheelMode() {{
      wheelStepMode = !wheelStepMode;
      document.getElementById('wheel-btn').classList.toggle('active', wheelStepMode);
    }}

    function toggleHelp() {{
      const modal = document.getElementById('help-modal');
      modal.style.display = modal.style.display === 'flex' ? 'none' : 'flex';
    }}
    function toggleAutoPlay() {{
      const btn = document.getElementById('auto-btn');
      if (autoTimer) {{
        clearInterval(autoTimer);
        autoTimer = null;
        btn.textContent = '▶ Play';
        btn.classList.remove('active');
        document.getElementById('wpm-label').textContent = 'Off';
      }} else {{
        btn.textContent = '⏸ Pause';
        btn.classList.add('active');
        scheduleNextAutoStep();
      }}
    }}

    function updateWpm(val) {{
      wpm = parseInt(val, 10);
      if (autoTimer) scheduleNextAutoStep();
    }}

    function scheduleNextAutoStep() {{
      if (autoTimer) clearInterval(autoTimer);
      document.getElementById('wpm-label').textContent = wpm + ' WPM';
      const msPerWord = 60000 / wpm;
      autoTimer = setInterval(() => {{
        if (currentIdx >= DOC.lines.length - 1) {{
          toggleAutoPlay();
          return;
        }}
        stepLine(1);
      }}, Math.max(450, msPerWord * 9));
    }}

    function selectLine(newIdx, recordHistory = false) {{
      if (newIdx < 0 || newIdx >= DOC.lines.length) return;
      if (recordHistory && newIdx !== currentIdx) {{
        const prev = DOC.lines[currentIdx];
        historyStack.push(currentIdx);
        const jb = document.getElementById('jump-back');
        jb.style.display = 'inline-block';
        jb.textContent = `↩ Back to p.${{prev.page}}, line ${{prev.page_line}}`;
      }}
      currentIdx = newIdx;
      try {{ localStorage.setItem(STORAGE_KEY, String(currentIdx)); }} catch (e) {{}}
      renderFocus(true);
    }}

    function jumpBack() {{
      if (!historyStack.length) return;
      const prevIdx = historyStack.pop();
      const jb = document.getElementById('jump-back');
      if (!historyStack.length) jb.style.display = 'none';
      else {{
        const top = DOC.lines[historyStack[historyStack.length - 1]];
        jb.textContent = `↩ Back to p.${{top.page}}, line ${{top.page_line}}`;
      }}
      currentIdx = prevIdx;
      renderFocus(true);
    }}

    function stepLine(dir) {{
      const skip = document.getElementById('skip-marginalia').checked;
      let next = currentIdx + dir;
      while (next >= 0 && next < DOC.lines.length && skip && DOC.lines[next].marginalia) {{
        next += dir;
      }}
      if (next >= 0 && next < DOC.lines.length) selectLine(next, false);
    }}

    function jumpToPageInput() {{
      const pNum = parseInt(document.getElementById('page-input').value, 10);
      const pageObj = DOC.pages.find(p => p.page === pNum);
      if (pageObj && pageObj.line_indices.length) {{
        selectLine(pageObj.line_indices[0], true);
      }}
    }}

    function findNext(dir = 1) {{
      const q = document.getElementById('search-input').value.trim().toLowerCase();
      if (!q) return;
      searchMatches = DOC.lines.filter(l => l.text.toLowerCase().includes(q)).map(l => l.global_idx);
      const status = document.getElementById('search-status');
      if (!searchMatches.length) {{
        status.textContent = '0 matches';
        return;
      }}
      searchCursor = (searchCursor + dir + searchMatches.length) % searchMatches.length;
      status.textContent = `${{searchCursor + 1}} / ${{searchMatches.length}}`;
      selectLine(searchMatches[searchCursor], true);
    }}

    function renderFocus(shouldScroll) {{
      const activeLine = DOC.lines[currentIdx];
      const activePage = activeLine.page;

      document.getElementById('page-indicator').textContent = `${{activePage}} / ${{DOC.page_count}}`;
      document.getElementById('page-input').value = activePage;

      const pct = Math.round(((currentIdx + 1) / DOC.lines.length) * 100);
      const wordsLeft = DOC.lines.slice(currentIdx).reduce((acc, l) => acc + l.words, 0);
      const minsLeft = Math.max(1, Math.round(wordsLeft / 220));
      document.getElementById('stats-label').textContent = `~${{minsLeft}} min left · ${{pct}}%`;

      const half = Math.floor(windowSize / 2);
      const pageObj = DOC.pages[activePage - 1];
      const firstPageIdx = pageObj.line_indices[0];
      const lastPageIdx = pageObj.line_indices[pageObj.line_indices.length - 1];
      const startIdx = Math.max(firstPageIdx, currentIdx - half);
      const endIdx = Math.min(lastPageIdx, currentIdx + half);

      const topPct = Math.max(0, DOC.lines[startIdx].y0 * 100 - 0.4);
      const botPct = Math.min(100, DOC.lines[endIdx].y1 * 100 + 0.4);

      DOC.pages.forEach(p => {{
        const wrap = document.getElementById('page-' + p.page);
        const dimTop = wrap.querySelector('.dim-top');
        const dimBot = wrap.querySelector('.dim-bottom');
        const band = wrap.querySelector('.focus-band');
        const ruler = wrap.querySelector('.ruler-line');

        if (p.page !== activePage) {{
          dimTop.style.height = focusMode === 'dim' ? '100%' : '0%';
          dimBot.style.height = '0%';
          band.style.display = 'none';
          ruler.style.display = 'none';
        }} else if (focusMode === 'dim') {{
          dimTop.style.height = topPct + '%';
          dimBot.style.height = (100 - botPct) + '%';
          band.style.display = 'block';
          band.style.top = topPct + '%';
          band.style.height = (botPct - topPct) + '%';
          ruler.style.display = 'none';
        }} else {{
          dimTop.style.height = '0%';
          dimBot.style.height = '0%';
          band.style.display = 'none';
          ruler.style.display = 'block';
          ruler.style.top = botPct + '%';
        }}
      }});

      if (shouldScroll) {{
        const activeWrap = document.getElementById('page-' + activePage);
        const cy0 = cropEnabled ? pageObj.crop.at(1) : 0;
        const cropH = cropEnabled ? (pageObj.crop.at(3) - pageObj.crop.at(1)) : 1;
        const relY = ((topPct / 100) - cy0) / cropH;
        const targetY = activeWrap.offsetTop + (activeWrap.offsetHeight * relY) - (viewport.clientHeight / 2);
        viewport.scrollTo({{ top: Math.max(0, targetY), behavior: 'smooth' }});
      }}
    }}

    viewport.addEventListener('wheel', e => {{
      if (!wheelStepMode) return;
      e.preventDefault();
      stepLine(e.deltaY > 0 ? 1 : -1);
    }}, {{ passive: false }});

    window.addEventListener('keydown', e => {{
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'f') {{
        e.preventDefault();
        toggleZenMode(true);
        document.getElementById('search-input').focus();
        return;
      }}
      if (document.activeElement.tagName === 'INPUT') return;
      if (e.key === 'Shift') setPeek(true);
      else if (e.key.toLowerCase() === 'h') toggleZenMode();
      else if (e.key === 'ArrowDown' || e.key === 'j') {{ e.preventDefault(); stepLine(1); }}
      else if (e.key === 'ArrowUp' || e.key === 'k') {{ e.preventDefault(); stepLine(-1); }}
      else if (e.key.toLowerCase() === 'f') toggleFocusEnabled();
      else if (e.key === '1' || e.key === '3' || e.key === '5') setWindowSize(parseInt(e.key, 10));
      else if (e.key === ' ') {{ e.preventDefault(); toggleAutoPlay(); }}
      else if (e.key === '?') toggleHelp();
    }});

    window.addEventListener('keyup', e => {{
      if (e.key === 'Shift') setPeek(false);
    }});

    let savedPos = null;
    try {{ savedPos = localStorage.getItem(STORAGE_KEY); }} catch (e) {{}}
    if (savedPos !== null && parseInt(savedPos, 10) < DOC.lines.length) {{
      currentIdx = parseInt(savedPos, 10);
    }} else {{
      const firstBody = DOC.lines.findIndex(l => !l.marginalia);
      currentIdx = firstBody >= 0 ? firstBody : 0;
    }}

    applyZoom();
    renderFocus(true);
  </script>
</body>
</html>"""
