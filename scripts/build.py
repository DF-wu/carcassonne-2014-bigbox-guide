#!/usr/bin/env python3
"""Build the Carcassonne 2014 Big Box Quick-Start & Rules Logic Reference Manual.

Default output: dist/index.html (relative assets/crops/*.png) + dist/assets/crops/ + dist/.nojekyll
Optional flag: --standalone embeds all 41 images as base64 data URIs into dist/index.html.
"""
import argparse
import base64
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CROPS_SRC = ROOT / "assets" / "crops"
DIST = ROOT / "dist"
PDF_NAME = "Carcassonne_2014_BigBox_快速上手與規則速查手冊.pdf"
REPO_URL = "https://github.com/DF-wu/carcassonne-2014-bigbox-guide"
PAGES_URL = "https://df-wu.github.io/carcassonne-2014-bigbox-guide/"

_b64_cache: dict[str, str] = {}
_used_assets: set[str] = set()
_standalone = False


def asset_img(name: str, cls: str = "", style: str = "", alt: str = "") -> str:
    _used_assets.add(name)
    src_file = CROPS_SRC / f"{name}.png"
    if not src_file.exists():
        raise FileNotFoundError(f"Missing crop asset: {src_file}")
    if _standalone:
        if name not in _b64_cache:
            data = src_file.read_bytes()
            _b64_cache[name] = f"data:image/png;base64,{base64.b64encode(data).decode('ascii')}"
        src = _b64_cache[name]
    else:
        src = f"assets/crops/{name}.png"
    c = f' class="{cls}"' if cls else ""
    s = f' style="{style}"' if style else ""
    return f'<img src="{src}"{c}{s} alt="{alt or name}" loading="eager">'


def wheel_badge(n: str) -> str:
    return f'<span class="wb">{n}</span>'


FAVICON_SVG = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='14' fill='%23163E6B'/%3E"
    "%3Cpath d='M32 10c-5 0-9 4-9 9 0 3.5 2 6.5 5 8l-9 7 4 6 5-3v15h8V42l5 10h8L40 37l5 3 4-6-9-7c3-1.5 5-4.5 5-8 0-5-4-9-9-9z' fill='%23FFE6A0'/%3E"
    "%3C/svg%3E"
)

CSS = """
@page {
  size: A4 portrait;
  margin: 0;
}
* { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0;
  background: #dce3ec;
  font-family: "Noto Sans CJK TC", "Noto Sans TC", -apple-system, BlinkMacSystemFont, "PingFang TC", "Microsoft JhengHei", sans-serif;
  color: #182230;
  font-size: 8.1pt;
  line-height: 1.36;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

/* ===== Screen-only Sticky Toolbar ===== */
.toolbar {
  position: sticky; top: 0; z-index: 999;
  background: #143A66; color: #fff;
  padding: 8px 16px;
  display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
  box-shadow: 0 2px 10px rgba(0,0,0,0.22);
  font-size: 13px;
}
.toolbar-left { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.toolbar-brand {
  font-family: "Noto Serif CJK TC", "Noto Serif TC", serif;
  font-weight: 700; color: #FFE6A0; letter-spacing: 0.4px; font-size: 14px; white-space: nowrap;
}
.toolbar-nav { display: flex; gap: 6px; flex-wrap: wrap; }
.toolbar-nav a {
  color: #E2ECF7; text-decoration: none; padding: 4px 8px; border-radius: 5px;
  border: 1px solid rgba(255,255,255,0.22); font-size: 12px; font-weight: 600; white-space: nowrap;
}
.toolbar-nav a:hover { background: rgba(255,255,255,0.16); }
.toolbar-actions { display: flex; align-items: center; gap: 7px; flex-wrap: wrap; }
.search-box {
  display: flex; align-items: center; background: rgba(255,255,255,0.14);
  border: 1px solid rgba(255,255,255,0.3); border-radius: 6px; padding: 2px 6px; gap: 4px;
}
.search-box input {
  background: transparent; border: none; color: #fff; outline: none;
  width: 135px; font-size: 12px; font-family: inherit;
}
.search-box input::placeholder { color: #CBD5E1; }
.search-count { font-size: 11px; color: #FFE6A0; font-weight: 700; white-space: nowrap; }
.search-btn {
  background: transparent; border: none; color: #E2ECF7; cursor: pointer;
  font-size: 12px; padding: 1px 4px; border-radius: 4px; font-weight: 700;
}
.search-btn:hover { background: rgba(255,255,255,0.18); }
.btn-pdf, .btn-gh {
  color: #fff; text-decoration: none; border-radius: 6px;
  padding: 5px 10px; font-weight: 700; font-size: 12px; white-space: nowrap;
  border: 1px solid rgba(255,255,255,0.32); background: rgba(255,255,255,0.12);
}
.btn-pdf:hover, .btn-gh:hover { background: rgba(255,255,255,0.22); }
.print-btn {
  background: #E8B84B; color: #1A2330; border: none; border-radius: 6px;
  padding: 6px 12px; font-weight: 700; font-size: 12px; cursor: pointer; white-space: nowrap;
}
.print-btn:hover { background: #F2CA66; }

/* ===== Screen-only Module Filter Panel ===== */
.filter-panel {
  width: 210mm; max-width: calc(100% - 16px);
  margin: 12px auto 0 auto;
  background: #fff; border: 1px solid #9FB3C8; border-top: 4px solid #235B3F;
  border-radius: 8px; padding: 10px 14px;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.08);
  font-size: 12.5px; line-height: 1.45;
}
.fp-top { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; margin-bottom: 8px; }
.fp-title { font-weight: 700; color: #163E6B; font-size: 13.5px; }
.fp-presets { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; font-size: 12px; }
.fp-preset-btn {
  background: #EFF4F9; border: 1px solid #9FB3C8; color: #163E6B;
  border-radius: 5px; padding: 3px 8px; cursor: pointer; font-weight: 700; font-size: 11.5px;
}
.fp-preset-btn:hover { background: #DCE8F4; }
.fp-hide-toggle { display: inline-flex; align-items: center; gap: 4px; cursor: pointer; color: #334155; font-weight: 600; }
.fp-pills { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; }
.exp-pill {
  display: inline-flex; align-items: center; gap: 5px; cursor: pointer;
  padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 700;
  border: 1.5px solid #B8C4D4; background: #F8FAFC; color: #475569;
  user-select: none; transition: all 0.12s ease;
}
.exp-pill.fixed { background: #E3ECF6; border-color: #163E6B; color: #163E6B; cursor: default; }
.exp-pill.active { background: #235B3F; border-color: #1A442F; color: #fff; }
.fp-summary {
  background: #F4F8F5; border: 1px solid #B7D1BF; border-radius: 6px;
  padding: 7px 11px; font-size: 12px; color: #1E293B;
  display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px 14px;
}
.fp-summary strong { color: #163E6B; }
.fp-summary .fp-start-note { grid-column: 1 / -1; color: #1A4D33; border-top: 1px dashed #B7D1BF; padding-top: 5px; }

/* Filter states (screen only) */
@media screen {
  .exp-dimmed { opacity: 0.25 !important; filter: grayscale(0.55); transition: opacity 0.15s ease; }
  body.hide-inactive .exp-dimmed { display: none !important; }
  mark.srch-hit { background: #FFE066; color: #111827; padding: 0 1px; border-radius: 2px; }
  mark.srch-hit.current { background: #FF8A00; color: #fff; outline: 2px solid #B42318; }
}

.site-attribution {
  width: 210mm; max-width: calc(100% - 16px);
  margin: 0 auto 24px auto; padding: 10px 14px;
  font-size: 11.5px; color: #475569; text-align: center; line-height: 1.5;
}
.site-attribution a { color: #163E6B; font-weight: 600; text-decoration: none; }
.site-attribution a:hover { text-decoration: underline; }

/* ===== Print Mode: Exact 4-Page A4 Master Reference ===== */
@media print {
  html, body { background: #fff !important; }
  .toolbar, .filter-panel, .site-attribution { display: none !important; }
  .sheet { margin: 0 !important; box-shadow: none !important; border-radius: 0 !important; }
  .exp-dimmed { opacity: 1 !important; filter: none !important; }
  tr.exp-dimmed { display: table-row !important; }
  div.exp-dimmed, .exp-dimmed { display: revert !important; }
  mark.srch-hit { background: transparent !important; color: inherit !important; outline: none !important; }
}

.sheet {
  width: 210mm;
  height: 297mm;
  margin: 7mm auto;
  padding: 7.5mm 9.5mm 9mm 9.5mm;
  background: #FCFBF7;
  position: relative;
  overflow: hidden;
  page-break-after: always;
  break-after: page;
  box-shadow: 0 4px 18px rgba(0,0,0,0.2);
}
.sheet:last-of-type { page-break-after: auto; break-after: auto; }

/* Header & Footer */
.sh-head {
  display: flex; align-items: center; justify-content: space-between; gap: 3mm;
  background: linear-gradient(90deg, #163E6B 0%, #24578C 100%);
  color: #fff; padding: 1.8mm 3.5mm; border-radius: 2mm; margin-bottom: 1.8mm;
  border-bottom: 2pt solid #E3B34C;
}
.sh-head h1 {
  margin: 0; font-family: "Noto Serif CJK TC", "Noto Serif TC", serif;
  font-size: 13pt; letter-spacing: 0.7pt; color: #FFF1C2;
}
.sh-head .sh-sub { font-size: 7.8pt; color: #DCE8F6; font-weight: 600; margin-top: 0.3mm; }
.sh-pg {
  background: rgba(255,255,255,0.16); border: 0.8pt solid #F0CC75; color: #FFF4CE;
  padding: 0.8mm 2.8mm; border-radius: 5mm; font-size: 7.6pt; font-weight: 700; white-space: nowrap;
}
.sh-foot {
  position: absolute; bottom: 2.8mm; left: 9.5mm; right: 9.5mm;
  border-top: 0.6pt solid #CBD5E1; padding-top: 0.8mm;
  display: flex; justify-content: space-between; font-size: 6.45pt; color: #64748B;
  white-space: nowrap;
}

/* Section Title */
.sec {
  display: flex; align-items: center; gap: 1.8mm;
  font-family: "Noto Serif CJK TC", "Noto Serif TC", serif;
  font-size: 9.4pt; font-weight: 700; color: #163E6B;
  background: linear-gradient(90deg, #DCE7D3 0%, #EEF4EA 75%, transparent 100%);
  border-left: 3.5pt solid #235B3F;
  padding: 0.65mm 2.2mm; margin: 1.5mm 0 1mm 0; border-radius: 0 1.2mm 1.2mm 0;
}
.sec.blue { background: linear-gradient(90deg, #D3E3F5 0%, #EDF3FA 75%, transparent 100%); border-left-color: #163E6B; }
.sec.red { background: linear-gradient(90deg, #F8D9D6 0%, #FDEEEE 80%, transparent 100%); border-left-color: #B42318; color: #7A1811; }
.sec.amber { background: linear-gradient(90deg, #F9E9C8 0%, #FDF6E8 80%, transparent 100%); border-left-color: #B06A00; color: #6B3F00; }
.sec .badge {
  background: #163E6B; color: #fff; font-family: "Noto Sans CJK TC", "Noto Sans TC", sans-serif;
  font-size: 7pt; padding: 0.2mm 1.6mm; border-radius: 0.9mm; font-weight: 700; flex-shrink: 0;
}
.sec.red .badge { background: #B42318; }
.sec.amber .badge { background: #B06A00; }
.sec.green .badge { background: #235B3F; }

.wb {
  display: inline-flex; align-items: center; justify-content: center;
  width: 3.8mm; height: 3.8mm; border-radius: 50%;
  background: #E9DEC7; border: 0.9pt solid #6F5127; color: #4A3214;
  font-size: 6.5pt; font-weight: 900; vertical-align: middle; line-height: 1;
}
img { max-width: 100%; height: auto; display: block; }
img.inl { display: inline-block; vertical-align: middle; height: 4mm; width: auto; }
img.sym { height: 4.5mm; width: auto; margin: 0 auto; }

.table-wrap { width: 100%; }

/* Tables */
table.t {
  width: 100%; border-collapse: collapse; font-size: 7.2pt; line-height: 1.25; margin-bottom: 1mm;
}
table.t th {
  background: #1F4E7D; color: #fff; font-weight: 700; padding: 0.8mm 1.4mm;
  border: 0.6pt solid #163E6B; text-align: left;
}
table.t td {
  border: 0.55pt solid #B8C4D4; padding: 0.68mm 1.3mm; vertical-align: middle; background: #fff;
}
table.t tr:nth-child(even) td { background: #F7FAFC; }
table.t td.c, table.t th.c { text-align: center; }
table.t.score th { background: #2B4C74; }
table.t.score th.inc { background: #8A381D; }
table.t.score td.mid { text-align: center; background: #F3F6F1; width: 22mm; padding: 0.6mm; }
table.t.score td.mid img { max-height: 11.5mm; width: auto; margin: 0 auto; border-radius: 0.6mm; }

/* Decision Tree (4 start combos) */
.start-grid {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 2mm; margin-bottom: 1.5mm;
}
.start-card {
  border: 0.8pt solid #9FB3C8; background: #fff; border-radius: 1.5mm; padding: 1.1mm 1.5mm;
  font-size: 7pt; line-height: 1.28;
}
.start-card .st-cond {
  background: #E8F0F8; color: #163E6B; font-weight: 700; text-align: center;
  padding: 0.5mm 1mm; border-radius: 1mm; margin-bottom: 1mm; font-size: 7.4pt;
}
.start-card.pri .st-cond { background: #D9EDE2; color: #1A4D33; }
.start-card strong.arr { color: #B42318; }

/* Flowchart on Page 1 */
.flow { display: flex; flex-direction: column; gap: 0; }
.fstep {
  display: flex; gap: 2.2mm; align-items: stretch;
  border: 0.9pt solid #8EA7C4; border-radius: 1.6mm; background: #fff; overflow: hidden;
}
.fstep .fnum {
  width: 19mm; flex-shrink: 0; color: #fff; padding: 1.4mm 1mm;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  text-align: center; font-weight: 700; font-size: 8.6pt; line-height: 1.2;
}
.fstep .fnum small { font-size: 6.4pt; font-weight: 600; opacity: 0.92; margin-top: 0.4mm; }
.fstep.s1a .fnum { background: #1B4D89; }
.fstep.s1b .fnum { background: #2D6A9F; }
.fstep.s2  .fnum { background: #2A6244; }
.fstep.s2b .fnum { background: #4F772D; }
.fstep.s3  .fnum { background: #A25418; }
.fstep.s4  .fnum { background: #6B3B78; }
.fstep .fbody { flex: 1; padding: 1.05mm 2mm; font-size: 7.25pt; line-height: 1.28; }
.fstep .ftitle { font-weight: 700; font-size: 8pt; color: #102A43; margin-bottom: 0.35mm; }
.fbranches { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5mm; margin-top: 0.7mm; }
.fbranch {
  border-radius: 1mm; padding: 0.75mm 1.4mm; font-size: 6.85pt; line-height: 1.26;
  border: 0.7pt solid #D4A76A; background: #FFF8EC;
}
.fbranch.hill { border-color: #6B9475; background: #F1F8F2; }
.fbranch.shep { border-color: #5C8B69; background: #EFF6F0; }
.farrow {
  text-align: center; color: #1B4D89; font-size: 7.5pt; font-weight: 900; line-height: 1;
  margin: 0.3mm 0;
}
.six-pick {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.2mm; margin-top: 0.8mm;
}
.pick-pill {
  background: #F4F7FA; border: 0.6pt solid #B8C4D4; border-radius: 0.9mm;
  padding: 0.6mm 1.2mm; font-size: 7pt; display: flex; align-items: center; gap: 1mm;
}
.pick-pill img { height: 4.8mm; width: auto; flex-shrink: 0; }

/* Tags */
.tag {
  display: inline-block; padding: 0.15mm 1.3mm; border-radius: 0.8mm;
  font-size: 6.5pt; font-weight: 700; white-space: nowrap;
}
.tag.fol { background: #DBEAFE; color: #1E40AF; border: 0.5pt solid #93C5FD; }
.tag.spc { background: #FEF3C7; color: #92400E; border: 0.5pt solid #FCD34D; }
.tag.ok  { background: #DCFCE7; color: #166534; }
.tag.no  { background: #FEE2E2; color: #991B1B; }
.tag.zero { background: #B42318; color: #fff; }
.red-t { color: #B42318; font-weight: 700; }
.blue-t { color: #1650A0; font-weight: 700; }
.green-t { color: #1D6439; font-weight: 700; }
.amber-t { color: #9A5500; font-weight: 700; }

/* Logic diagram Page 2 */
.logic-box {
  display: grid; grid-template-columns: 1fr auto 1fr auto 1.45fr; gap: 1.4mm; align-items: stretch;
  margin: 1.2mm 0;
}
.lstep {
  border: 0.8pt solid #9BB0C5; background: #fff; border-radius: 1.4mm; padding: 1.1mm 1.6mm;
  font-size: 6.95pt; line-height: 1.27;
}
.lstep h4 { margin: 0 0 0.5mm 0; font-size: 7.6pt; color: #163E6B; border-bottom: 0.6pt solid #D9E2EC; padding-bottom: 0.3mm; }
.larr { display: flex; align-items: center; justify-content: center; font-size: 12pt; font-weight: 900; color: #163E6B; }
.hill-cases {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.6mm; margin-top: 1mm;
}
.hcase {
  border: 0.7pt solid #B8C4D4; background: #fff; border-radius: 1.2mm; padding: 0.9mm 1.4mm;
  font-size: 6.85pt; line-height: 1.26;
}
.hcase .hc-title { font-weight: 700; color: #1D4D34; margin-bottom: 0.3mm; }
.hill-ex-row {
  display: flex; gap: 2.5mm; align-items: center; background: #fff;
  border: 0.7pt solid #B8C4D4; border-radius: 1.4mm; padding: 1.1mm 1.8mm; margin-top: 1.1mm;
}
.redline-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 1.4mm; margin-top: 0.8mm; }
.redline {
  background: #FEF3F2; border: 0.7pt solid #E6A8A2; border-left: 3pt solid #B42318;
  border-radius: 0 1.2mm 1.2mm 0; padding: 0.9mm 1.6mm; font-size: 6.95pt; line-height: 1.27;
}
.callout-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1.6mm; margin: 1mm 0; }
.callout {
  background: #F0F6FC; border: 0.8pt solid #95B4D4; border-left: 3pt solid #163E6B;
  border-radius: 0 1.2mm 1.2mm 0; padding: 1mm 1.8mm; font-size: 7pt; line-height: 1.28;
}
.callout.green { background: #F1F8F3; border-color: #8FB89A; border-left-color: #235B3F; }

/* Zero-score minefield cards Page 3 */
.mine-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 1.6mm; margin: 1.2mm 0 1.8mm 0; }
.mine {
  background: #FEF2F2; border: 0.9pt solid #DC8E87; border-top: 2.8pt solid #B42318;
  border-radius: 1mm; padding: 1.2mm 1.4mm; text-align: center; font-size: 6.9pt; line-height: 1.28;
}
.mine .m0 { font-size: 10.5pt; font-weight: 900; color: #B42318; line-height: 1.1; margin: 0.3mm 0; }
.mine strong { color: #7A1811; }

/* Wheel cards Page 3 */
.wof-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.8mm; margin-top: 1.2mm; }
.wof-c {
  border: 0.8pt solid #BFA982; background: #fff; border-radius: 1.4mm; padding: 1.4mm 1.8mm;
  display: flex; gap: 2mm; align-items: flex-start; font-size: 7.15pt; line-height: 1.3;
}
.wof-c.self { border-color: #C78C26; background: #FFFBF0; }
.wof-c.pest { border-color: #C96A5B; background: #FFF6F4; }
.wof-c .wi { width: 13mm; flex-shrink: 0; text-align: center; }
.wof-c .wi img { height: 11.5mm; width: auto; margin: 0 auto 0.4mm auto; }
.wof-c .wt { font-weight: 700; font-size: 8.1pt; color: #5C2B10; margin-bottom: 0.3mm; }
.wof-c .who { font-size: 6.3pt; font-weight: 700; background: #E3ECF6; color: #163E6B; padding: 0.1mm 1.2mm; border-radius: 2mm; display: inline-block; margin-bottom: 0.5mm; }
.wof-c.self .who { background: #FBE5B6; color: #7D4A00; }
.wof-c.pest .who { background: #FADAD5; color: #8A1E14; }
.crown-bar {
  display: grid; grid-template-columns: repeat(3, 1fr) 1.15fr; gap: 1.6mm;
  background: #FFF9EC; border: 0.8pt solid #D4AC5A; border-radius: 1.2mm;
  padding: 1.2mm 2mm; margin-top: 1.5mm; align-items: center; font-size: 7.1pt;
}
.crown-item { display: flex; align-items: center; gap: 1.4mm; }
.crown-item img { height: 6.8mm; width: auto; flex-shrink: 0; }
.wof-legend-box {
  margin-top: 2mm; display: flex; gap: 3mm; align-items: center;
  background: #F4F7FA; border: 0.8pt solid #9BB0C5; border-radius: 1.4mm; padding: 1.5mm 2.3mm;
}

/* Special Tiles Grid Page 4 */
.trap-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 1.6mm; margin: 1.2mm 0 1.8mm 0; }
.trap {
  border: 0.7pt solid #B8C4D4; background: #fff; border-radius: 1.2mm; padding: 1.1mm;
  text-align: center; font-size: 6.65pt; line-height: 1.25;
}
.trap img { height: 15mm; width: auto; margin: 0 auto 0.6mm auto; border-radius: 0.5mm; }
.trap .tt { font-weight: 700; color: #163E6B; font-size: 6.9pt; margin-bottom: 0.2mm; }

/* Q&A Grid Page 4 */
.qa-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1.4mm 2.2mm; margin-top: 1mm; }
.qa {
  border: 0.6pt solid #C5D0DC; border-left: 2.5pt solid #163E6B;
  background: #fff; border-radius: 0 1mm 1mm 0; padding: 1.1mm 1.8mm;
  font-size: 6.95pt; line-height: 1.3;
}
.qa .q { font-weight: 700; color: #163E6B; margin-bottom: 0.25mm; }
.qa .a { color: #1F2933; }

.supp-grid { margin-top: 2.2mm; display: grid; grid-template-columns: 1.25fr 1fr; gap: 2.2mm; }
.end-steps {
  display: grid; grid-template-columns: repeat(5, 1fr); gap: 1.6mm; margin-top: 1.2mm;
}
.estep {
  border: 0.8pt solid #7BA186; background: #F4F9F5; border-radius: 1.2mm;
  padding: 1.2mm 1.5mm; font-size: 6.8pt; line-height: 1.28;
}
.estep .eh { font-weight: 700; color: #1B4D32; font-size: 7.4pt; margin-bottom: 0.4mm; display: flex; align-items: center; gap: 0.8mm; }
.chk { display: inline-block; width: 2.8mm; height: 2.8mm; border: 0.9pt solid #1B4D32; background: #fff; border-radius: 0.4mm; flex-shrink: 0; }
.de-box {
  margin-top: 2.4mm; display: flex; justify-content: space-between; align-items: center; gap: 3mm;
  background: #163E6B; color: #fff; border-radius: 1.6mm; padding: 2mm 3.5mm; font-size: 7.3pt;
}

/* ===== Responsive Mobile & Tablet Layout (screen only) ===== */
@media screen and (max-width: 860px) {
  body { font-size: 13px; line-height: 1.5; background: #e8edf3; }
  .toolbar { padding: 8px 10px; gap: 8px; }
  .toolbar-brand { font-size: 13.5px; }
  .toolbar-nav { width: 100%; }
  .toolbar-nav a { font-size: 11.5px; padding: 3px 7px; }
  .toolbar-actions { width: 100%; justify-content: space-between; }
  .search-box { flex: 1; min-width: 140px; }
  .search-box input { width: 100%; }
  .filter-panel { margin: 10px 8px 0 8px; max-width: calc(100% - 16px); }
  .sheet {
    width: calc(100% - 16px); max-width: 100%; height: auto;
    overflow: visible; padding: 12px; margin: 10px 8px; border-radius: 10px;
  }
  .sh-head { flex-wrap: wrap; padding: 10px 12px; border-radius: 8px; }
  .sh-head h1 { font-size: 15px; line-height: 1.35; }
  .sh-head .sh-sub { font-size: 11.5px; }
  .sh-pg { font-size: 11px; padding: 3px 8px; }
  .sec { font-size: 13px; padding: 6px 10px; margin: 12px 0 8px 0; }
  .sec .badge { font-size: 11px; padding: 2px 6px; }
  .table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; margin-bottom: 6px; }
  table.t { font-size: 11.5px; min-width: 620px; }
  table.t th, table.t td { padding: 6px 8px; }
  .start-grid, .fbranches, .six-pick, .callout-grid, .hill-cases,
  .redline-grid, .wof-grid, .crown-bar, .qa-grid, .supp-grid, .end-steps {
    grid-template-columns: 1fr; gap: 8px;
  }
  .mine-grid, .trap-grid { grid-template-columns: repeat(2, 1fr); gap: 8px; }
  .logic-box { grid-template-columns: 1fr; gap: 6px; }
  .larr { transform: rotate(90deg); font-size: 18px; line-height: 1; padding: 2px 0; }
  .fstep { flex-direction: column; }
  .fstep .fnum { width: 100%; flex-direction: row; gap: 6px; padding: 6px 10px; font-size: 13px; }
  .fstep .fnum small { margin-top: 0; font-size: 11px; }
  .fstep .fbody, .fbranch, .pick-pill, .start-card, .lstep, .hcase, .redline,
  .callout, .mine, .wof-c, .crown-bar, .trap, .qa, .estep, .de-box {
    font-size: 12px !important; line-height: 1.45 !important; padding: 8px 10px !important;
  }
  .fstep .ftitle, .lstep h4, .wof-c .wt, .trap .tt, .estep .eh { font-size: 13px !important; }
  .hill-ex-row, .wof-legend-box, .de-box { flex-direction: column; align-items: flex-start; }
  .hill-ex-row > div:first-child, .wof-legend-box > div:first-child { width: 100% !important; max-width: 240px; }
  .wof-c .wi { width: 52px; }
  .wof-c .wi img { height: 40px; }
  .trap img { height: 74px; }
  .tag { font-size: 10.5px; }
  .sh-foot {
    position: static; margin-top: 14px; padding-top: 8px;
    flex-direction: column; gap: 2px; white-space: normal; font-size: 10.5px;
  }
  .site-attribution { margin: 8px auto 20px auto; max-width: calc(100% - 16px); }
}
"""

JS = """
(() => {
  const EXP_META = {
    ic:  { name: "主教堂與餐館", tiles: 18, time: 15, pawn: "首領 ×1" },
    tb:  { name: "小豬與建築師", tiles: 24, time: 15, pawn: "建築師 ×1、小豬 ×1" },
    hs:  { name: "綿羊與山丘",   tiles: 18, time: 10, pawn: "牧羊人 ×1" },
    wof: { name: "命運之輪",     tiles: 12, time: 20, pawn: null },
    riv: { name: "河流",         tiles: 12, time: 5,  pawn: null },
  };

  const state = { ic: true, tb: true, hs: true, wof: true, riv: true };
  const pills = [...document.querySelectorAll(".exp-pill[data-toggle]")];
  const hideCheck = document.getElementById("hideInactive");
  const sumTiles = document.getElementById("sumTiles");
  const sumTime = document.getElementById("sumTime");
  const sumPawns = document.getElementById("sumPawns");
  const sumStart = document.getElementById("sumStart");

  function applyFilter() {
    let tiles = (state.wof || state.riv) ? 71 : 72;
    let time = 35;
    const pawns = ["手下 ×8（1 計分＋7 備用）"];
    Object.entries(EXP_META).forEach(([k, m]) => {
      if (state[k]) {
        tiles += m.tiles;
        time += m.time;
        if (m.pawn) pawns.push(m.pawn);
      }
    });

    sumTiles.textContent = `${tiles} 片${(state.wof || state.riv) ? "（已移除深背起始版圖）" : "（含深背起始版圖）"}`;
    sumTime.textContent = `約 ${time} 分鐘`;
    sumPawns.textContent = pawns.join("、");

    if (state.wof && state.riv) {
      sumStart.innerHTML = "<strong>起始步驟：</strong>移除深背起始版圖 → <strong>命運之輪圖板</strong>置中（大豬放幸運格）→ <strong>河源</strong>貼圖板向外流出，先拼完 10 片河道與河口 → 再洗抽一般版圖堆。";
    } else if (state.wof) {
      sumStart.innerHTML = "<strong>起始步驟：</strong>移除深背起始版圖 → <strong>命運之輪圖板</strong>置中（大豬放幸運格，朝箭頭方向）→ 直接從混合牌堆開始遊戲。";
    } else if (state.riv) {
      sumStart.innerHTML = "<strong>起始步驟：</strong>移除深背起始版圖 → <strong>河源</strong>置中，輪流拼完 10 片河道與河口（禁 U 型迴轉）→ 再洗抽一般版圖堆。<strong>忽略基本版 ①②③。</strong>";
    } else {
      sumStart.innerHTML = "<strong>起始步驟：</strong>取出深背<strong>起始版圖（D）</strong>正面朝上置中 → 其餘洗勻疊放 → <strong>忽略基本版 16 片上的 ①②③ 符號</strong>。";
    }

    pills.forEach(p => {
      const k = p.dataset.toggle;
      p.classList.toggle("active", !!state[k]);
      p.setAttribute("aria-pressed", String(!!state[k]));
    });

    document.querySelectorAll("[data-exp]").forEach(el => {
      const req = el.dataset.exp.split(",").map(s => s.trim()).filter(Boolean);
      const matchMode = el.dataset.expMatch || "any";
      const active = matchMode === "all"
        ? req.every(k => state[k])
        : req.some(k => state[k]);
      el.classList.toggle("exp-dimmed", !active);
    });

    document.body.classList.toggle("hide-inactive", !!(hideCheck && hideCheck.checked));
  }

  pills.forEach(p => {
    p.addEventListener("click", () => {
      const k = p.dataset.toggle;
      state[k] = !state[k];
      applyFilter();
    });
  });
  document.getElementById("presetBase").addEventListener("click", () => {
    Object.keys(state).forEach(k => state[k] = false);
    applyFilter();
  });
  document.getElementById("presetAll").addEventListener("click", () => {
    Object.keys(state).forEach(k => state[k] = true);
    applyFilter();
  });
  hideCheck.addEventListener("change", applyFilter);
  applyFilter();

  // ===== Quick Keyword Search =====
  const input = document.getElementById("searchInput");
  const countEl = document.getElementById("searchCount");
  const prevBtn = document.getElementById("searchPrev");
  const nextBtn = document.getElementById("searchNext");
  const clearBtn = document.getElementById("searchClear");
  let hits = [];
  let hitIdx = -1;

  function clearMarks() {
    document.querySelectorAll("mark.srch-hit").forEach(m => {
      const parent = m.parentNode;
      parent.replaceChild(document.createTextNode(m.textContent), m);
      parent.normalize();
    });
    hits = [];
    hitIdx = -1;
    countEl.textContent = "";
  }

  function highlightTerm(term) {
    clearMarks();
    const q = term.trim();
    if (!q) return;
    const escaped = q.replace(/[.*+?^${}()|[\\]\\\\]/g, "\\\\$&");
    const re = new RegExp(escaped, "gi");
    const targets = document.querySelectorAll(".sheet");
    targets.forEach(sheet => {
      const walker = document.createTreeWalker(sheet, NodeFilter.SHOW_TEXT, {
        acceptNode(node) {
          if (!node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
          const p = node.parentElement;
          if (!p || p.tagName === "SCRIPT" || p.tagName === "STYLE" || p.closest(".sh-foot")) {
            return NodeFilter.FILTER_REJECT;
          }
          return NodeFilter.FILTER_ACCEPT;
        }
      });
      const textNodes = [];
      let n;
      while ((n = walker.nextNode())) textNodes.push(n);
      textNodes.forEach(node => {
        const val = node.nodeValue;
        re.lastIndex = 0;
        if (!re.test(val)) return;
        re.lastIndex = 0;
        const frag = document.createDocumentFragment();
        let last = 0, match;
        while ((match = re.exec(val)) !== null) {
          if (match.index > last) frag.appendChild(document.createTextNode(val.slice(last, match.index)));
          const mark = document.createElement("mark");
          mark.className = "srch-hit";
          mark.textContent = match[0];
          frag.appendChild(mark);
          hits.push(mark);
          last = match.index + match[0].length;
        }
        if (last < val.length) frag.appendChild(document.createTextNode(val.slice(last)));
        node.parentNode.replaceChild(frag, node);
      });
    });

    if (hits.length > 0) {
      hitIdx = 0;
      focusHit(hitIdx);
    } else {
      countEl.textContent = "0 筆";
    }
  }

  function focusHit(i) {
    if (!hits.length) return;
    hits.forEach(h => h.classList.remove("current"));
    hitIdx = (i + hits.length) % hits.length;
    const cur = hits[hitIdx];
    cur.classList.add("current");
    countEl.textContent = `${hitIdx + 1}/${hits.length}`;
    cur.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  let debounce = null;
  input.addEventListener("input", () => {
    clearTimeout(debounce);
    debounce = setTimeout(() => highlightTerm(input.value), 120);
  });
  input.addEventListener("keydown", e => {
    if (e.key === "Enter") {
      e.preventDefault();
      if (!hits.length && input.value.trim()) highlightTerm(input.value);
      else focusHit(e.shiftKey ? hitIdx - 1 : hitIdx + 1);
    } else if (e.key === "Escape") {
      input.value = "";
      clearMarks();
    }
  });
  prevBtn.addEventListener("click", () => focusHit(hitIdx - 1));
  nextBtn.addEventListener("click", () => focusHit(hitIdx + 1));
  clearBtn.addEventListener("click", () => {
    input.value = "";
    clearMarks();
    input.focus();
  });
})();
"""


def footer(pg: int) -> str:
    return (
        f'<div class="sh-foot">'
        f'<span>卡卡頌 2014 大盒版速查手冊｜譯名依新天鵝堡官方正體中文</span>'
        f'<span>可雙面列印 2 張 A4（長邊翻頁）放桌邊速查 · 第 {pg}／4 頁</span>'
        f'</div>'
    )


def build_html() -> str:
    p1 = f"""
    <section class="sheet" id="p1">
      <div class="sh-head">
        <div>
          <h1>卡卡頌 2014 大盒版｜快速上手與規則邏輯速查手冊</h1>
          <div class="sh-sub">開局模組配置 · 起始版圖決策樹 · 嚴格回合執行流程圖（含所有跨擴充精準時機）</div>
        </div>
        <div class="sh-pg">第 1 頁／共 4 頁</div>
      </div>

      <div class="sec"><span class="badge">A</span> 模組化開局配置總表（2–8 人；所有擴充皆可自由搭配）</div>
      <div class="table-wrap">
      <table class="t">
        <thead>
          <tr>
            <th style="width:17%;">遊戲模組</th>
            <th class="c" style="width:7%;">符號</th>
            <th class="c" style="width:9%;">增加時間</th>
            <th style="width:18%;">每人起始配件</th>
            <th style="width:26%;">場上版圖／公共配件</th>
            <th style="width:23%;">開局特別提醒</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>基本版</strong></td>
            <td class="c">無</td>
            <td class="c">約 35 分</td>
            <td>8 名<strong>手下</strong>（1 名放計分板 0 格，7 名備用）</td>
            <td>72 片版圖（含 1 片深背起始版圖）、計分板</td>
            <td>若<strong>不玩</strong>命運之輪，忽略基本版 16 片上的 {wheel_badge("1")}{wheel_badge("2")}{wheel_badge("3")}！</td>
          </tr>
          <tr data-exp="ic">
            <td><strong>主教堂與餐館</strong></td>
            <td class="c">{asset_img("p9_sym","sym")}</td>
            <td class="c">＋15 分</td>
            <td><strong>首領</strong> ×1（算作手下）</td>
            <td>18 片版圖、8 片雙面 50/100 計分片</td>
            <td>50/100 計分片過 50 分時領取，過 100 翻面</td>
          </tr>
          <tr data-exp="tb">
            <td><strong>小豬與建築師</strong></td>
            <td class="c">{asset_img("p10_sym","sym")}</td>
            <td class="c">＋15 分</td>
            <td><strong>建築師</strong> ×1、<strong>小豬</strong> ×1（特殊棋子）</td>
            <td>24 片版圖、20 貨物（葡萄酒9/麥子6/布匹5）</td>
            <td>勘誤：<code>HK</code> 版圖實際只有 <strong>1 片</strong>（非 2 片）</td>
          </tr>
          <tr data-exp="hs">
            <td><strong>綿羊與山丘</strong></td>
            <td class="c">{asset_img("p12_sym","sym")}</td>
            <td class="c">＋10 分</td>
            <td><strong>牧羊人</strong> ×1（特殊棋子）</td>
            <td>18 片版圖、<strong>18 張</strong>羊／狼圓片面朝下洗勻</td>
            <td>勘誤：3隻羊<strong>×5</strong>、4隻羊<strong>×2</strong>（合計 18 張）</td>
          </tr>
          <tr data-exp="wof">
            <td><strong>命運之輪</strong></td>
            <td class="c">{asset_img("p14_sym","sym")}</td>
            <td class="c">＋20 分</td>
            <td>無額外個人棋子</td>
            <td>12 片版圖、命運之輪圖板、<strong>大豬</strong> ×1</td>
            <td><strong>移除</strong>深背起始版圖；大豬放「幸運」格朝箭頭方向</td>
          </tr>
          <tr data-exp="riv">
            <td><strong>河流</strong></td>
            <td class="c">{asset_img("p16_sym","sym")}</td>
            <td class="c">＋5 分</td>
            <td>無額外個人棋子</td>
            <td>12 片（河源 1、河道 10、河口 1）</td>
            <td>無綿羊與山丘時，河上綿羊與葡萄園<strong>無功能</strong></td>
          </tr>
        </tbody>
      </table>
      </div>
      <div style="font-size:6.8pt; color:#475569; margin:-0.4mm 0 1.4mm 0;">
        ※ <strong>首次教學建議：</strong>可先用「基本版（暫不放農夫）」玩一局，熟悉拼放、佔領與多數判定後，再加入農夫與各擴充。
      </div>

      <div class="sec blue"><span class="badge">B</span> 起始版圖優先權決策樹（開局前先看有無加入「河流」或「命運之輪」）</div>
      <div class="start-grid">
        <div class="start-card pri" data-exp="wof,riv" data-exp-match="all">
          <div class="st-cond">同時加入：河流 ＋ 命運之輪</div>
          <strong class="arr">1.</strong> 移除基本版深背起始版圖。<br>
          <strong class="arr">2.</strong> <strong>命運之輪圖板</strong>置中（大豬放幸運格）。<br>
          <strong class="arr">3.</strong> <strong>河源</strong>貼圖板向外流出；依序拼完 10 片河道與<strong>河口</strong>後，再洗抽一般版圖堆。
        </div>
        <div class="start-card" data-exp="wof">
          <div class="st-cond">僅加入：命運之輪</div>
          <strong class="arr">1.</strong> 移除深背起始版圖。<br>
          <strong class="arr">2.</strong> <strong>命運之輪圖板</strong>置中取代起始版圖，大豬放幸運格，豬鼻朝箭頭方向。<br>
          <strong class="arr">3.</strong> 一般版圖可拼接於圖板四周所有地景邊。
        </div>
        <div class="start-card" data-exp="riv">
          <div class="st-cond">僅加入：河流</div>
          <strong class="arr">1.</strong> 移除深背起始版圖。<br>
          <strong class="arr">2.</strong> <strong>河源</strong>置中、河口放旁，洗勻 10 片河道輪流拼放，最後接上<strong>河口</strong>。<br>
          <strong class="arr">3.</strong> 河流拼放期間不可 U 型迴轉；河流本身不可放人。
        </div>
        <div class="start-card">
          <div class="st-cond">皆不加入（基本／其他擴充）</div>
          <strong class="arr">1.</strong> 取出背面顏色較深的<strong>起始版圖（D）</strong>正面朝上置中。<br>
          <strong class="arr">2.</strong> 其餘所有選用版圖洗勻疊放。<br>
          <strong class="arr">3.</strong> 由最年輕或約定玩家先手，順時針輪流進行。
        </div>
      </div>

      <div class="sec green"><span class="badge">C</span> 標準回合嚴格執行流程圖（每一步都按順序走，絕不可跳步或倒序！）</div>
      <div class="flow">
        <div class="fstep s1a">
          <div class="fnum">1A<small>抽版圖＆<br>前置觸發</small></div>
          <div class="fbody">
            <div class="ftitle">抽 1 片版圖並公開展示給所有玩家（確認有無特殊符號）</div>
            <div class="fbranches">
              <div class="fbranch" data-exp="wof">
                <strong>分支 ①：印有命運之輪 {wheel_badge("1")}{wheel_badge("2")}{wheel_badge("3")}（必先執行！）</strong><br>
                將該片先正面朝上放面前 → <strong>①</strong> 順時針移大豬 1/2/3 格 → <strong>②</strong> 執行停下格事件 → <strong>③</strong> 結算並收回該扇區<strong>皇冠格</strong>手下。<br>
                <span class="red-t">邏輯關鍵：</span>即使待會這片版圖無處可放被迫棄置，命運之輪<strong>依然已經觸發</strong>！
              </div>
              <div class="fbranch hill" data-exp="hs">
                <strong>分支 ②：繪有「山丘」 {asset_img("p12_hill_tile","inl")}</strong><br>
                <strong>立刻再盲抽 1 片版圖（絕不可偷看！）</strong>面朝下墊在山丘版圖正下方，組成雙層版圖再擺放。<br>
                <span class="green-t">邏輯關鍵：</span>底牌<strong>永不翻看、不觸發命運之輪</strong>；若山丘是整場最後一片則直接單層擺放。
              </div>
            </div>
          </div>
        </div>
        <div class="farrow">▼</div>

        <div class="fstep s1b">
          <div class="fnum">1B<small>擺放版圖</small></div>
          <div class="fbody">
            <div class="ftitle">必須將版圖拼放到場上合法位置</div>
            • 至少 <strong>1 條邊</strong>與既有版圖「邊對邊」相接（<strong>僅斜角觸碰非法！</strong>）；所有接觸邊地景必須完全吻合（路接路／城接城／草接草／河接河）。<br>
            • <strong>河流特規：</strong>不可造成 U 型迴轉（轉回同側）。｜<strong>無處可放：</strong>將該版圖永久移出遊戲，再回 <strong>1A 重抽 1 片</strong>。
          </div>
        </div>
        <div class="farrow">▼</div>

        <div class="fstep s2">
          <div class="fnum">2<small>派遣棋子<br>（可選）</small></div>
          <div class="fbody">
            <div class="ftitle">最多從個人供應區派出 1 枚我方棋子（以下 6 選 1 互斥，亦可不放）</div>
            <div class="six-pick">
              <div class="pick-pill">{asset_img("p17_icon_normal")}<span><strong>一般手下</strong>（剛放版圖）</span></div>
              <div class="pick-pill" data-exp="ic">{asset_img("p17_icon_large")}<span><strong>首領</strong>（剛放版圖，算 2 票）</span></div>
              <div class="pick-pill" data-exp="tb">{asset_img("p17_icon_builder")}<span><strong>建築師</strong>（僅路／城，須已有我方手下）</span></div>
              <div class="pick-pill" data-exp="tb">{asset_img("p17_icon_pig")}<span><strong>小豬</strong>（僅草原，須已有我方農夫）</span></div>
              <div class="pick-pill" data-exp="hs">{asset_img("p17_icon_shepherd")}<span><strong>牧羊人</strong>（剛放草原→<strong>立刻抽 1 圓片!</strong>）</span></div>
              <div class="pick-pill" data-exp="wof">{asset_img("p17_icon_crown_f")}<span><strong>手下／首領</strong>（命運之輪空皇冠格）</span></div>
            </div>
            <div style="font-size:6.9pt; color:#334155; margin-top:0.7mm;">
              • <strong>派牧羊人立刻抽圓片：</strong>羊→放牧羊人旁；<strong>狼→立刻收回牧羊人並把狼洗回！</strong>（合法與否完整判定見<strong>第 2 頁</strong>。）
            </div>
          </div>
        </div>
        <div class="farrow">▼</div>

        <div class="fstep s2b" data-exp="hs">
          <div class="fnum">2B<small>牧羊人<br>照料檢查</small></div>
          <div class="fbody">
            <div class="ftitle">若步驟 1B 剛放的版圖「擴展了原本就在場上、屬於我方牧羊人的草原」→ 強制二選一！</div>
            <div class="fbranches">
              <div class="fbranch shep"><strong>選項 ①：擴充羊群</strong> — 再抽 1 張圓片：抽羊→加入羊群；抽狼→<strong>該草原全部牧羊人＋所有羊與狼清空（0 分）</strong>！</div>
              <div class="fbranch shep"><strong>選項 ②：趕羊入廄</strong> — 該草原內<strong>每位牧羊人</strong>各自獲得（羊圓片＋河流永久羊）總數 × 1 分；所有羊圓片洗回，所有牧羊人收回。</div>
            </div>
            <div style="font-size:6.8pt; color:#334155; margin-top:0.5mm;">
              ※ 注意順序：<strong>先執行步驟 2（放棋子），再執行 2B（照料羊群）</strong>！所以不能抽狼失牧羊人後同回合又放回去。（剛在步驟 2 才放的新牧羊人不算擴展。）
            </div>
          </div>
        </div>
        <div class="farrow">▼</div>

        <div class="fstep s3">
          <div class="fnum">3<small>立即計分<br>與收回</small></div>
          <div class="fbody">
            <div class="ftitle">檢查本次放版圖是否完成了道路、城堡或修道院（草原／農夫遊戲中不計分！）</div>
            依嚴格順序結算每個已完成地形：<strong>① 貨物歸屬：</strong>含貨物城堡由「放下最後一片版圖者」領取標記（與有無騎士無關） → <strong>② 控制權：</strong>計總票數＋山丘破平手（見第 2 頁） → <strong>③ 計分：</strong>含餐館／主教堂／葡萄園加成（見第 3 頁） → <strong>④ 收回：</strong>該完成地形上所有<strong>手下、首領、建築師</strong>收回供應區。<br>
            <span class="red-t">禁令：</span>本回合步驟 3 收回的手下，<strong>絕不可</strong>回頭補放回剛剛那片版圖！
          </div>
        </div>
        <div class="farrow">▼</div>

        <div class="fstep s4" data-exp="tb">
          <div class="fnum">4<small>建築師<br>雙重回合</small></div>
          <div class="fbody">
            <div class="ftitle">檢查：步驟 1B 的版圖是否「延伸（含完成）」了原本已有我方建築師的道路或城堡？</div>
            • <strong>是（且目前是本回合第 1 動）：</strong><strong>完整重跑 1A → 1B → 2 → 2B → 3 一整次！</strong>（第 2 動可再抽命運之輪／山丘、可放人、可把第 1 動完成後收回的建築師重新派上場！）<br>
            • <strong>禁止連鎖：</strong>第 2 動即使再次延伸有建築師的路／城，<strong>絕不會獲得第 3 動！</strong>　• <strong>剛放建築師那一動不觸發雙重回合！</strong>
          </div>
        </div>
      </div>

      {footer(1)}
    </section>"""

    p2 = f"""
    <section class="sheet" id="p2">
      <div class="sh-head">
        <div>
          <h1>第 2 頁｜全棋子放人判定矩陣 ＆ 多數控制權邏輯</h1>
          <div class="sh-sub">快速判斷「現在可不可以把這枚棋子放在那裡？」· 區分「手下」與「特殊棋子」· 山丘破平手嚴謹判定</div>
        </div>
        <div class="sh-pg">第 2 頁／共 4 頁</div>
      </div>

      <div class="sec blue"><span class="badge">D</span> 「我現在可不可以放這枚棋子？」全棋子合法性判定矩陣</div>
      <div class="table-wrap">
      <table class="t">
        <thead>
          <tr>
            <th style="width:15%;">棋子（分類）</th>
            <th style="width:11%;">可放地形</th>
            <th style="width:31%;">嚴格放置條件（必須同時滿足）</th>
            <th class="c" style="width:8%;">多數票數</th>
            <th class="c" style="width:8%;">山丘破局</th>
            <th style="width:27%;">何時收回 ＆ 連帶收回規則</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>一般手下</strong><br><span class="tag fol">手下</span><br><span style="font-size:6.4pt; color:#475569;">強盜／騎士／修士／農夫</span></td>
            <td>• 道路（站）<br>• 城堡（站）<br>• 修道院（站）<br>• 草原（<strong class="red-t">躺</strong>）</td>
            <td>
              1. 必須放在<strong>剛放的版圖</strong>。<br>
              2. 該連通地形內<strong>不得有任何手下</strong>（不分敵我、含首領）。<br>
              3. <span class="green-t">例外：</span>有牧羊人／建築師／小豬<strong>不會</strong>擋住手下！
            </td>
            <td class="c"><strong>1 票</strong></td>
            <td class="c"><span class="tag ok">適用</span></td>
            <td>• 道路／城堡／修道院：<strong>完成計分後</strong>收回。<br>• <strong>農夫：終局前永不收回</strong>（除命運之輪「瘟疫」外）。<br>• 若收回的是該區<strong>我方最後手下</strong>，同區建築師／小豬<strong>立刻連帶收回</strong>！</td>
          </tr>
          <tr data-exp="ic">
            <td><strong>首領</strong><br><span class="tag fol">手下</span><br><span style="font-size:6.4pt; color:#475569;">主教堂與餐館</span></td>
            <td>同一般手下（路／城／修／草）</td>
            <td>與一般手下<strong>完全相同</strong>；不可與己方或敵方任何手下／首領同處一區。</td>
            <td class="c"><strong class="blue-t">2 票</strong><br><span style="font-size:6pt;">(非雙倍分)</span></td>
            <td class="c"><span class="tag ok">適用</span></td>
            <td>與一般手下完全相同。當作農夫平躺時同樣留至終局。<strong>注意：</strong>命運之輪「稅收／饑荒／暴風雨／宗教裁判所／皇冠格」中，首領皆只算 <strong>1 名</strong>！</td>
          </tr>
          <tr data-exp="tb">
            <td><strong>建築師</strong><br><span class="tag spc">特殊棋子</span><br><span style="font-size:6.4pt; color:#475569;">小豬與建築師</span></td>
            <td>• 道路<br>• 城堡<br><span class="red-t">✗ 禁放草原／修道院</span></td>
            <td>
              1. 必須放在<strong>剛放的版圖</strong>，且該版圖<strong>延續了</strong>目標路／城。<br>
              2. 該連通地形內<strong>必須已有至少 1 名「我方」手下</strong>（強盜／騎士／首領）。<br>
              3. <span class="green-t">不阻擋：</span>可與他方手下及建築師共存！
            </td>
            <td class="c"><strong>0 票</strong><br><span style="font-size:6pt;">(不計多數)</span></td>
            <td class="c"><span class="tag no">不適用</span></td>
            <td>• 該道路／城堡<strong>完成計分後</strong>，與手下一併收回。<br>• <span class="red-t">連帶收回：</span>若我方在該區<strong>最後 1 名手下</strong>因瘟疫等被移除，建築師<strong>立刻收回</strong>（0 分）！</td>
          </tr>
          <tr data-exp="tb">
            <td><strong>小豬</strong><br><span class="tag spc">特殊棋子</span><br><span style="font-size:6.4pt; color:#475569;">小豬與建築師</span></td>
            <td>• 草原<br><span class="red-t">✗ 禁放路／城／修道院</span></td>
            <td>
              1. 必須放在<strong>剛放的版圖</strong>，且該版圖<strong>延續了</strong>目標草原。<br>
              2. 該連通草原內<strong>必須已有至少 1 名「我方」農夫</strong>（一般手下或首領）。<br>
              3. <span class="green-t">不阻擋：</span>可與他方農夫、小豬、牧羊人共存！
            </td>
            <td class="c"><strong>0 票</strong><br><span style="font-size:6pt;">(不計多數)</span></td>
            <td class="c"><span class="tag no">不適用</span></td>
            <td>• 正常情況下留在草原至<strong>遊戲結束</strong>。<br>• <span class="red-t">連帶收回：</span>若我方在該草原的<strong>最後 1 名農夫</strong>因瘟疫等被移除，小豬<strong>立刻收回</strong>！<br>• 終局只有<strong>取得該草原多數（含平手）</strong>時小豬才 +1 分／城。</td>
          </tr>
          <tr data-exp="hs">
            <td><strong>牧羊人</strong><br><span class="tag spc">特殊棋子</span><br><span style="font-size:6.4pt; color:#475569;">綿羊與山丘</span></td>
            <td>• 草原<br><span class="red-t">✗ 禁放路／城／修道院</span></td>
            <td>
              1. 必須放在<strong>剛放的版圖</strong>的草原上。<br>
              2. 該連通草原內<strong>不得已有其他牧羊人</strong>（不論敵我）。<br>
              3. <span class="green-t">獨立系統：</span>草原已有<strong>農夫／小豬</strong>時<strong>仍可放牧羊人</strong>！<br>
              4. 放下時<strong>立刻抽 1 張</strong>羊／狼圓片。
            </td>
            <td class="c"><strong>0 票</strong><br><span style="font-size:6pt;">(不影響農夫)</span></td>
            <td class="c"><span class="tag no">不適用</span></td>
            <td>• 放時抽到狼：<strong>立刻收回</strong>（狼洗回）。<br>• 擴展草原選擇<strong>趕羊入廄</strong>或抽到狼：該草原<strong>全部牧羊人</strong>收回。<br>• <span class="red-t">終局留在場上得 0 分！</span></td>
          </tr>
          <tr data-exp="wof">
            <td><strong>手下／首領<br>放「皇冠格」</strong><br><span class="tag fol">手下</span></td>
            <td>命運之輪外圈<strong>空皇冠格</strong></td>
            <td>
              1. 本回合<strong>沒有</strong>在地圖版圖放任何棋子。<br>
              2. 選 1 個目前<strong>空著的皇冠格</strong>（每格限站 1 人）。<br>
              3. 即使剛才大豬停在這格，步驟 4 仍可再站回去！
            </td>
            <td class="c"><strong>不適用</strong></td>
            <td class="c"><span class="tag no">不適用</span></td>
            <td>• 當大豬日後<strong>停在</strong>該扇區（經過不算）→ 計分（3／6／3+3）後收回。<br>• <span class="red-t">不受瘟疫影響！</span>不可藉由瘟疫主動收回。<br>• <span class="red-t">終局留在皇冠格得 0 分！</span></td>
          </tr>
        </tbody>
      </table>
      </div>

      <div class="callout-grid">
        <div class="callout green" data-exp="hs">
          <strong>系統獨立原則：農夫 ⊥ 牧羊人（互不阻擋！）</strong><br>
          草原上的「農夫／小豬」與「牧羊人／羊群」屬於<strong>兩套完全獨立的佔領與計分系統</strong>：<br>
          • 草原已有紅方農夫（＋小豬），藍方<strong>仍可</strong>派牧羊人進去（紅方自己也可）。<br>
          • 草原已有紅方牧羊人，藍方<strong>仍可</strong>派農夫進去。惟同一草原<strong>最多只靠合併才會出現 2 名以上牧羊人</strong>（不可直接派進去）。
        </div>
        <div class="callout" data-exp="tb">
          <strong>依附原則：建築師／小豬 必須綁定「我方同區手下」</strong><br>
          • <strong>不能單獨派上場：</strong>不能直接把建築師放在空路或空城，也不能把小豬放在空草原，更不能依附在「別人的」手下上。<br>
          • <strong>失去支撐立刻解散：</strong>建築師與小豬屬於「特殊棋子」，本身<strong>不能</strong>阻擋瘟疫，但只要「我方在該區域最後 1 名手下」被瘟疫移走，同區建築師／小豬<strong>立刻連帶收回</strong>（0 分）！
        </div>
      </div>

      <div class="sec"><span class="badge">E</span> 多數歸屬 ＆ 山丘破平手 3 步驟嚴謹邏輯判定圖（遊戲中與終局均適用！）</div>
      <div class="logic-box">
        <div class="lstep">
          <h4>第 1 步：計算每位玩家的總票數</h4>
          只加總該連通地形中的<strong>「手下」</strong>：<br>
          • 一般手下 ＝ <strong>1 票</strong><br>
          • 首領 ＝ <strong>2 票</strong><br>
          • 建築師／小豬／牧羊人 ＝ <strong>0 票</strong><br>
          <span style="color:#64748B;">（距離遠近無關，只要連通就算！）</span>
        </div>
        <div class="larr">▶</div>
        <div class="lstep">
          <h4>第 2 步：比大小（唯一最高 vs 平手）</h4>
          • <strong>只有 1 位最高票：</strong>該玩家<strong>獨得全額分數</strong>！（其他較少者 0 分，<strong>山丘無效</strong>。）<br>
          • <strong>2 位以上並列最高票：</strong>進入<strong>第 3 步</strong>檢查山丘！<br>
          <span style="color:#64748B;">（例：紅 2 票、藍 2 票、綠 1 票 → 綠已淘汰，只比紅與藍！）</span>
        </div>
        <div class="larr">▶</div>
        <div class="lstep" style="border-color:#2B6244; background:#F5FAF6;" data-exp="hs">
          <h4 style="color:#1D4D34;">第 3 步：山丘破平手判定（僅限平手群內！）</h4>
          檢查<strong>「並列最高票的那些玩家」</strong>中，誰在該地形內<strong>至少有 1 名手下（含首領）站在山丘版圖上</strong>：<br>
          • <strong>僅 1 位</strong>有山丘手下 → <strong>該玩家獨得全分</strong>，其餘 0 分！<br>
          • <strong>0 位</strong>有山丘手下 → 維持平手，<strong>平手各方各得全分</strong>！<br>
          • <strong>≥ 2 位</strong>各自都有山丘手下 → <strong class="red-t">維持平手！</strong>各方<strong>各得全分</strong>！
        </div>
      </div>

      <div class="hill-cases" data-exp="hs">
        <div class="hcase">
          <div class="hc-title">範例 ①：山丘成功破局（1 vs 0）</div>
          紅：1 名騎士（站山丘）｜藍：1 名騎士（平地）<br>
          → 票數 1:1 平手，僅紅有山丘手下 → <strong class="green-t">紅獨得全分，藍 0 分！</strong>
        </div>
        <div class="hcase">
          <div class="hc-title">範例 ②：雙方都在山丘（1 vs 1 或 2 vs 1）</div>
          紅：2 名騎士（<strong>都在山丘</strong>）｜藍：2 名騎士（<strong>1 山丘 1 平地</strong>）<br>
          → 兩位皆至少有 1 名站山丘 → <strong class="blue-t">平手維持！紅藍各得全分！</strong>（官方標準規則不比山丘人數多寡。）
        </div>
        <div class="hcase">
          <div class="hc-title">範例 ③：落後者站山丘（無效！）</div>
          紅：首領（平地＝2 票）｜藍：騎士（站山丘＝1 票）<br>
          → 紅 2 票未平手 → <strong class="red-t">紅直接獨得全分，藍站山丘沒用！</strong>
        </div>
      </div>

      <div class="hill-ex-row" data-exp="hs">
        <div style="width:36mm; flex-shrink:0;">{asset_img("p12_hill_ex")}</div>
        <div style="font-size:7pt; line-height:1.3;">
          <strong>原版圖解（P.12）：</strong>城內紅、藍各 1 名騎士平手，但紅方騎士站在<strong>山丘版圖</strong>上，打破平手由<strong class="red-t">紅方獨得 10 分</strong>，藍方得 0 分。<br>
          <strong>常見迷思：</strong>同一片山丘版圖上的<strong>所有地形</strong>（城堡、道路與兩側草原）都享有山丘破局效果；「山丘」本身不是地形，不需要把棋子「放進」旗子裡，只要放在該片版圖的任一合法地形上即可！
        </div>
      </div>

      <div class="sec red"><span class="badge">F</span> 實戰最易犯錯的 4 大放人紅線（開局先唸一遍！）</div>
      <div class="redline-grid">
        <div class="redline"><strong>紅線 ①：斜角永遠不算相連！</strong><br>兩片版圖只有角落碰到時，道路、城堡與草原都還是「兩塊獨立區域」，因此雙方都可以放人（直到之後有版圖把它們邊對邊連通）。</div>
        <div class="redline" data-exp="riv"><strong>紅線 ②：河流本身絕不可放人！</strong><br>在河流版圖上可以把手下放到旁邊的城堡、道路或草原上，但<strong>不能站在河道上</strong>。橋樑／修道院旁邊若要放強盜，記得看道路是否被切段！</div>
        <div class="redline"><strong>紅線 ③：不可把剛收回的手下放回原片！</strong><br>完成計分的順序永遠是：<strong>①放版圖 → ②放手下 → ③計分 → ④收回手下</strong>。所以手上 0 名手下時，即使這一片會完成自己的舊城堡，這回合也不能放人！</div>
        <div class="redline" data-exp="ic,hs,wof"><strong>紅線 ④：中立與裝飾區域不可放人！</strong><br>主教堂與餐館的「城牆旁裝飾短通道」（見第 4 頁圖鑑）絕不可放強盜；大豬、羊／狼圓片屬於中立配件，不屬於任何玩家。</div>
      </div>

      {footer(2)}
    </section>"""

    p3 = f"""
    <section class="sheet" id="p3">
      <div class="sh-head">
        <div>
          <h1>第 3 頁｜遊戲中 vs 終局計分總表 ＆ 命運之輪精算卡</h1>
          <div class="sh-sub">所有分數公式一眼對照 · 終局 5 大歸零地雷警示 · 德文無字命運之輪 6 圖示精確對照與算式</div>
        </div>
        <div class="sh-pg">第 3 頁／共 4 頁</div>
      </div>

      <div class="sec"><span class="badge">G</span> 全地形計分雙欄對照總表（記得：<strong class="red-t">只算版圖「片數」，不算區段數！</strong>）</div>
      <div class="table-wrap">
      <table class="t score">
        <thead>
          <tr>
            <th style="width:15%;">計分項目</th>
            <th style="width:32%;">遊戲進行中【已完成】</th>
            <th class="mid" style="width:20%;">圖示</th>
            <th class="inc" style="width:33%;">遊戲結束【未完成／終局計分】</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>道路</strong>（強盜）<br><span style="font-size:6.3pt;color:#475569;">兩端接路口/城/修或閉環</span></td>
            <td>• 一般道路：<strong>1 分／片</strong><br>• 含 <strong>≥1 座湖濱餐館</strong>：<strong>2 分／片</strong><br><span style="font-size:6.3pt;color:#64748B;">（多座餐館不重複加倍；僅計有餐館那段）</span></td>
            <td class="mid">{asset_img("p17_sum_road")}</td>
            <td>• 一般道路：<strong>1 分／片</strong><br>• 含 <strong>≥1 座湖濱餐館</strong>：<span class="tag zero">0 分</span><br><span style="font-size:6.3pt;color:#7A1811;">連基本 1 分都歸零！</span></td>
          </tr>
          <tr>
            <td><strong>城堡</strong>（騎士）<br><span style="font-size:6.3pt;color:#475569;">城牆完全封閉無缺口</span></td>
            <td>• 一般城堡：<strong>2 分／片 ＋ 2 分／盾牌</strong><br>• 含 <strong>≥1 座主教堂</strong>：<strong>3 分／片 ＋ 3 分／盾牌</strong><br><span style="font-size:6.3pt;color:#64748B;">（同片含 2 個城區段仍只算 1 片！）</span></td>
            <td class="mid">{asset_img("p17_sum_city")}</td>
            <td>• 一般城堡：<strong>1 分／片 ＋ 1 分／盾牌</strong><br>• 含 <strong>≥1 座主教堂</strong>：<span class="tag zero">0 分</span><br><span style="font-size:6.3pt;color:#7A1811;">版圖與盾牌全數歸零！</span></td>
          </tr>
          <tr>
            <td><strong>修道院</strong>（修士）<br><span style="font-size:6.3pt;color:#475569;">3×3 周圍 8 格全滿</span></td>
            <td>• 基本完成：<strong>9 分</strong>（含本身共 9 片）<br>• <strong>葡萄園加成：</strong>周圍 8 格內每座 <strong>＋3 分</strong><br><span style="font-size:6.3pt;color:#64748B;">（同一葡萄園可同時加分給多座相鄰修道院）</span></td>
            <td class="mid">{asset_img("p17_sum_monastery")}</td>
            <td>• 未完成修道院：<strong>1 分／片</strong>（含本身與相鄰已有版圖）<br>• 相鄰葡萄園：<span class="tag zero">0 分</span></td>
          </tr>
          <tr data-exp="hs">
            <td><strong>綿羊</strong>（牧羊人）<br><span style="font-size:6.3pt;color:#475569;">主動趕羊入廄時結算</span></td>
            <td>• <strong>趕羊入廄：1 分／隻羊</strong><br>（羊圓片 1–4 隻 ＋ <strong>河流永久羊</strong>，可重複計！）<br>• <strong>抽到狼：</strong><span class="tag zero">0 分</span>（全員羊與牧羊人清空）</td>
            <td class="mid">{asset_img("p17_sum_sheep")}</td>
            <td>• 遊戲結束時仍留在場上的牧羊人與所有羊圓片：<span class="tag zero">0 分</span></td>
          </tr>
          <tr>
            <td><strong>草原</strong>（農夫）<br><span style="font-size:6.3pt;color:#475569;">被路/城/邊界分隔</span></td>
            <td style="color:#64748B;">遊戲中<strong>不計分、不收回</strong>。<br>（例外：命運之輪觸發「<strong>饑荒</strong>」時暫時發分，詳見下方。）</td>
            <td class="mid">{asset_img("p17_sum_farmer")}</td>
            <td>• 該草原<strong>農夫多數（含平手）</strong>者：<br>　每座相鄰<strong>已完成城堡</strong> <strong>3 分</strong><br>• <strong>且該草原有自己的小豬：</strong>每座再 <strong>＋1 分（共 4 分）</strong><br><span style="font-size:6.3pt;color:#64748B;">（未完成城堡不計！一城可同時給多片草原計分！）</span></td>
          </tr>
          <tr data-exp="tb">
            <td><strong>貨物標記</strong><br><span style="font-size:6.3pt;color:#475569;">小豬與建築師</span></td>
            <td>完成含貨物符號的城堡時，<strong>放下最後一片版圖者</strong>領取該城所有對應貨物標記（<strong>與有無騎士無關！</strong>）。</td>
            <td class="mid">{asset_img("p17_sum_goods","inl","height:6.5mm;")}</td>
            <td>• <strong>葡萄酒／麥子／布匹</strong>各自獨立比較數量：<br>　最多者得 <strong>10 分</strong>（若平手，平手玩家<strong>各得 10 分</strong>！）</td>
          </tr>
          <tr data-exp="wof">
            <td><strong>命運之輪皇冠格</strong></td>
            <td>大豬<strong>停在</strong>該扇區時結算並收回：<strong>3 / 6 分</strong>（見下方）。</td>
            <td class="mid">{asset_img("p17_sum_crowns","inl","height:5.5mm;")}</td>
            <td>• 遊戲結束時仍留在皇冠格上的手下：<span class="tag zero">0 分</span></td>
          </tr>
        </tbody>
      </table>
      </div>
      <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:2mm; font-size:6.9pt; color:#334155; background:#F1F5F9; padding:1mm 2mm; border-radius:1mm; margin-bottom:1.6mm;">
        <span><strong>50 / 100 計分片用法：</strong>第一次過 50 分格領片朝「50」；第二次過翻至「100」；再過再領第 2 片朝「50」。</span>
        <span><strong>首領計分提醒：</strong>首領是搶「多數控制權」，<strong>得分不翻倍！</strong></span>
      </div>

      <div class="sec red"><span class="badge">H</span> 終局 5 大「歸零地雷」警戒（中後期務必盯緊！）</div>
      <div class="mine-grid">
        <div class="mine" data-exp="ic"><strong>未完成之<br>湖濱餐館道路</strong><div class="m0">0 分</div>原本 1 分／片全歸零！可刻意塞餐館害對手！</div>
        <div class="mine" data-exp="ic"><strong>未完成之<br>主教堂城堡</strong><div class="m0">0 分</div>版圖與盾牌全歸零！卡死對手大城必殺技！</div>
        <div class="mine" data-exp="hs"><strong>未完成修道院<br>旁之葡萄園</strong><div class="m0">0 分</div>修道院本身仍 1 分／片，但葡萄園無 ＋3 加分！</div>
        <div class="mine" data-exp="hs"><strong>終局仍留在場上<br>的牧羊人與羊</strong><div class="m0">0 分</div>務必在倒數幾回合找機會主動「趕羊入廄」！</div>
        <div class="mine" data-exp="wof"><strong>終局仍留在<br>皇冠格上的手下</strong><div class="m0">0 分</div>最後若剩沒幾片版圖，別再派人上去空等！</div>
      </div>

      <div data-exp="wof">
      <div class="sec amber"><span class="badge">I</span> 命運之輪 6 大事件精算卡（圖示直接對應德文大盒版無文字圖板！）</div>
      <div style="font-size:7.1pt; color:#5C3400; margin-bottom:0.8mm;">
        抽到帶 {wheel_badge("1")}{wheel_badge("2")}{wheel_badge("3")} 的版圖時：<strong>順時針移大豬 1/2/3 格 → 僅執行「停下來那一格」的事件 → 結算該扇區皇冠格</strong>（經過的扇區一律不觸發！）。
      </div>
      <div class="wof-grid">
        <div class="wof-c self">
          <div class="wi">{asset_img("p14_w_fortune")}<span style="font-size:5.8pt;color:#64748B;">FORTUNE</span></div>
          <div>
            <div class="wt">幸運</div>
            <span class="who">僅當前回合玩家</span><br>
            立刻獲得 <strong>3 分</strong>。<br>
            <span style="color:#64748B;">（開局大豬起點位於此格，順時針往稅收前進。）</span>
          </div>
        </div>
        <div class="wof-c">
          <div class="wi">{asset_img("p14_w_taxes")}<span style="font-size:5.8pt;color:#64748B;">TAXES</span></div>
          <div>
            <div class="wt">稅收</div>
            <span class="who">所有玩家</span><br>
            對自己<strong>每座有騎士的城堡</strong>：<br>
            <strong>（己方騎士數 ＋ 該城盾牌數）× 己方騎士數</strong><br>
            <span style="font-size:6.45pt;color:#475569;">例：2 己騎士＋2 盾 → <strong>2×(2+2)=8 分</strong>！首領只算 1 騎士。</span>
          </div>
        </div>
        <div class="wof-c">
          <div class="wi">{asset_img("p14_w_famine")}<span style="font-size:5.8pt;color:#64748B;">FAMINE</span></div>
          <div>
            <div class="wt">饑荒</div>
            <span class="who">所有玩家</span><br>
            對自己<strong>每一名農夫</strong>：<br>
            所在草原每座<strong>已完成城堡 1 分</strong>！<br>
            <strong class="amber-t">關鍵：不需擁有草原農夫多數！</strong>（同草 2 名農夫算 2 次；首領算 1 人。）
          </div>
        </div>
        <div class="wof-c">
          <div class="wi">{asset_img("p14_w_storm")}<span style="font-size:5.8pt;color:#64748B;">STORM</span></div>
          <div>
            <div class="wt">暴風雨</div>
            <span class="who">所有玩家</span><br>
            個人供應區內<strong>每名尚未派出的手下</strong>得 <strong>1 分</strong>。<br>
            <span style="color:#64748B;">（含待命中的首領，各算 1 分；<strong>不含</strong>建築師、小豬、牧羊人！）</span>
          </div>
        </div>
        <div class="wof-c">
          <div class="wi">{asset_img("p14_w_inquisition")}<span style="font-size:5.8pt;color:#64748B;">INQUISITION</span></div>
          <div>
            <div class="wt">宗教裁判所</div>
            <span class="who">所有玩家</span><br>
            場上自己<strong>每一名修士</strong>（修道院內的手下／首領）得 <strong>2 分</strong>。<br>
            <span style="color:#64748B;">（首領一樣只算 1 名修士＝2 分。）</span>
          </div>
        </div>
        <div class="wof-c pest">
          <div class="wi">{asset_img("p14_w_pest")}<span style="font-size:5.8pt;color:#64748B;">PESTILENCE</span></div>
          <div>
            <div class="wt">瘟疫</div>
            <span class="who">全員（當前回合先選）</span><br>
            必須從<strong>地圖版圖</strong>收回 <strong>1 名手下</strong>（一般手下或首領，0 分）。<br>
            <strong class="red-t">禁止：</strong>不可收皇冠格上者、不可收建築師/小豬/牧羊人！<br>
            <span style="font-size:6.4pt;color:#7A1811;">※ 若導致該區無己方手下，連帶收回建築師／小豬！</span>
          </div>
        </div>
      </div>

      <div class="crown-bar">
        <div class="crown-item">{asset_img("p15_crown_1")}<div><strong>1 格扇區獨佔</strong><br>得 <strong class="amber-t">3 分</strong>並收回</div></div>
        <div class="crown-item">{asset_img("p15_crown_2a")}<div><strong>2 格扇區獨佔 1 人</strong><br>得 <strong class="amber-t">6 分</strong>並收回</div></div>
        <div class="crown-item">{asset_img("p15_crown_2b")}<div><strong>2 格扇區皆有人</strong><br>各得 <strong class="amber-t">3 分</strong>（同一人亦 3+3）</div></div>
        <div style="font-size:6.55pt; color:#5C3400; border-left:0.7pt solid #D4AC5A; padding-left:2mm; line-height:1.3;">
          <strong>稅收視覺小例：</strong>{asset_img("p15_taxes_ex","inl","height:10mm; float:right; margin-left:1.2mm;")}
          藍：2 騎＋2 盾＝<strong>8 分</strong><br>紅：1 騎＋2 盾＝<strong>3 分</strong>
        </div>
      </div>

      <div class="wof-legend-box">
        <div style="width:19mm; flex-shrink:0;">{asset_img("p19_wof_board")}</div>
        <div style="font-size:7.15pt; line-height:1.36;">
          <strong>大盒版無字圖板對照提示（德文版專用）：</strong>2014 大盒版的命運之輪圖板為了跨語言發行移除了文字，請記住順時針順序永遠固定為：
          <strong>① 幸運（紅輪）→ ② 稅收（錢袋／金幣）→ ③ 饑荒（麥穗）→ ④ 暴風雨（烏雲雨）→ ⑤ 宗教裁判所（主教帽）→ ⑥ 瘟疫（老鼠）</strong>。
          圖板邊緣印有的城堡、道路與草原地景皆屬於正常地圖的一部分，可依一般規則拼接並派人佔領（外圈 1–2 格皇冠座才是皇冠格）。
        </div>
      </div>
      </div>

      {footer(3)}
    </section>"""

    p4 = f"""
    <section class="sheet" id="p4">
      <div class="sh-head">
        <div>
          <h1>第 4 頁｜易看錯特殊版圖圖鑑 ＆ 10 大邏輯判決 ＆ 終局結算清單</h1>
          <div class="sh-sub">實戰最常吵架的 10 個視覺陷阱 · 跨擴充嚴謹 Q&amp;A 仲裁 · 防漏算終局 5 步結算勾選單</div>
        </div>
        <div class="sh-pg">第 4 頁／共 4 頁</div>
      </div>

      <div class="sec blue"><span class="badge">J</span> 實戰最易看錯的 10 個特殊版圖陷阱（直接拿出來比對！）</div>
      <div class="trap-grid">
        <div class="trap">{asset_img("p8_turn_2")}<div class="tt">① 斜角不相連</div>角落碰到不算連通！道路、城堡、草原各自獨立。</div>
        <div class="trap" data-exp="ic">{asset_img("p9_feat_1")}<div class="tt">② 四座獨立城堡</div><span style="color:#64748B;">主教堂與餐館</span><br>四邊城堡彼此<strong>不通</strong>，各自獨立計分。</div>
        <div class="trap" data-exp="ic">{asset_img("p9_feat_3")}<div class="tt">③ 短通道禁放人</div><span style="color:#64748B;">主教堂與餐館</span><br>打紅叉的兩段短道純裝飾，<strong>禁放強盜</strong>！</div>
        <div class="trap" data-exp="ic">{asset_img("p9_feat_4")}<div class="tt">④ 餐館只算右段</div><span style="color:#64748B;">主教堂與餐館</span><br>湖濱餐館<strong>僅影響右側</strong>那一段道路！</div>
        <div class="trap" data-exp="ic">{asset_img("p9_feat_5")}<div class="tt">⑤ 城堡切開草原</div><span style="color:#64748B;">主教堂與餐館</span><br>照此擺法，左右兩塊草原<strong>一分為二</strong>。</div>

        <div class="trap" data-exp="tb">{asset_img("p10_feat_bridge")}<div class="tt">⑥ 橋樑不是路口</div><span style="color:#64748B;">小豬與建築師</span><br>左右與上下各自分開直通；草原切為 <strong>4 塊</strong>（另一片 3 塊）。</div>
        <div class="trap" data-exp="tb">{asset_img("p10_feat_cottage")}<div class="tt">⑦ 小屋非餐館</div><span style="color:#64748B;">小豬與建築師</span><br>路終止於小屋（無湖泊），<strong>不是</strong>餐館！</div>
        <div class="trap" data-exp="hs">{asset_img("p12_feat_1")}<div class="tt">⑧ 兩城間草原不通</div><span style="color:#64748B;">綿羊與山丘</span><br>兩座城堡邊緣相接處，中間草原<strong>並未相連</strong>！</div>
        <div class="trap" data-exp="hs">{asset_img("p12_feat_3_ex2")}<div class="tt">⑨ 不對稱雙城全連</div><span style="color:#64748B;">綿羊與山丘</span><br>兩片如此相拼，圖中所有城堡區段<strong>全部連成 1 城</strong>！</div>
        <div class="trap" data-exp="hs">{asset_img("p12_feat_4_ex2")}<div class="tt">⑩ 雙城雙草皆不通</div><span style="color:#64748B;">綿羊與山丘</span><br>如此相拼，兩座城堡<strong>不通</strong>，上下草原也<strong>不通</strong>！</div>
      </div>

      <div class="sec"><span class="badge">K</span> 10 大跨擴充嚴謹邏輯判決（Q&amp;A 爭議仲裁）</div>
      <div class="qa-grid">
        <div class="qa" data-exp="tb"><div class="q">Q1. 剛放上「建築師」的那一動，能立刻觸發雙重回合嗎？</div><div class="a"><strong>不行！</strong>雙重回合只能在「<strong>後續回合</strong>」放下版圖、延伸已有建築師的路／城時觸發。</div></div>
        <div class="qa" data-exp="tb"><div class="q">Q2. 雙重回合第 1 動就「完成」該路／城，還能抽第 2 片嗎？</div><div class="a"><strong>可以！</strong>以延伸版圖完成它仍觸發雙重回合；先計分並收回手下與建築師，第 2 動甚至可<strong>立刻重派建築師</strong>！</div></div>
        <div class="qa" data-exp="tb,wof,hs"><div class="q">Q3. 第 2 動抽到「命運之輪」或「山丘」怎麼處理？</div><div class="a"><strong>完全照常執行！</strong>第 2 動仍重跑完整 <strong>1A→1B→2→2B→3</strong>；但無論是否又延伸建築師路，<strong>絕無第 3 動</strong>。</div></div>
        <div class="qa" data-exp="hs,wof"><div class="q">Q4. 「山丘」墊底那片版圖若是命運之輪 ①②③，會轉輪嗎？</div><div class="a"><strong>不會！</strong>底牌必須盲抽、面朝下墊底，<strong>永遠不可查看</strong>，也不屬於任何地形或觸發任何符號。</div></div>
        <div class="qa" data-exp="hs"><div class="q">Q5. 平手雙方都在山丘上，但我是 2 名、對手只有 1 名，誰贏？</div><div class="a"><strong>平手，雙方各得全分！</strong>官方標準規則只判斷「平手玩家群內有沒有至少 1 名手下站在山丘上」，不比山丘上人數。</div></div>
        <div class="qa" data-exp="ic,wof"><div class="q">Q6. 「首領」在命運之輪或算分時，有什麼算 2、什麼算 1？</div><div class="a"><strong>僅在「多數控制權比較」算 2 票！</strong>得分本身不翻倍；且在稅收、饑荒、暴風雨、宗教裁判所、皇冠格中皆只算 <strong>1 名手下</strong>。</div></div>
        <div class="qa" data-exp="wof,tb"><div class="q">Q7. 「瘟疫」迫使我收回某區最後一名手下，建築師／小豬呢？</div><div class="a">建築師與小豬<strong>不能</strong>用來擋瘟疫；一旦同區失去最後一名己方手下，建築師或小豬<strong>立刻連帶收回（0 分）</strong>！</div></div>
        <div class="qa" data-exp="hs"><div class="q">Q8. 草原上有別人的農夫，我還能派牧羊人嗎？多個牧羊人怎算？</div><div class="a"><strong>可以！</strong>農夫與牧羊人系統獨立互不阻擋。若合併導致多牧羊人同草，<strong>共享全部羊群</strong>；一人趕羊→<strong>全員滿分收回</strong>；一人抽狼→<strong>全員清空 0 分</strong>！</div></div>
        <div class="qa" data-exp="riv,hs"><div class="q">Q9. 「河流」版圖上畫的綿羊與葡萄園怎麼計算？</div><div class="a">僅在加入《綿羊與山丘》時有效：河流上的綿羊是<strong>永久綿羊</strong>，每次在同一草原「趕羊入廄」都<strong>可重複計分</strong>，且不會被狼吃掉（狼只洗回圓片）。</div></div>
        <div class="qa" data-exp="tb"><div class="q">Q10. 玩家放版圖完成別人的「含貨物城堡」，誰拿貨物標記？</div><div class="a"><strong>放下最後一片版圖的玩家拿！</strong>不管城裡有誰的騎士（即使城裡完全沒有任何騎士），貨物永遠歸該片版圖的擺放者（商人）所有。</div></div>
      </div>

      <div class="supp-grid">
        <div style="background:#FFF8EC; border:0.8pt solid #D4A76A; border-radius:1.4mm; padding:1.5mm 2.2mm; font-size:7pt; line-height:1.34;" data-exp="hs">
          <strong style="color:#7A4A00;">特別補充：牧羊人與「同回合放人＋照料」先後邏輯</strong><br>
          若我方牧羊人已在草原 A，本回合我放一片版圖<strong>擴展了草原 A</strong>，必須嚴格遵守：<strong>① 先決定要不要在剛放版圖上派棋子（步驟 2） → ② 再決定「擴充羊群」或「趕羊入廄」（步驟 2B）</strong>。<br>
          因此：不能先擴充羊群抽到狼讓牧羊人彈回，再順手把牧羊人放回剛才那片版圖！
        </div>
        <div style="background:#F0F6FC; border:0.8pt solid #95B4D4; border-radius:1.4mm; padding:1.5mm 2.2mm; font-size:7pt; line-height:1.34;">
          <strong style="color:#163E6B;">實戰順暢小口訣（每回合唸這 4 句）</strong><br>
          <strong>1.</strong> 有數先轉輪，有山先墊底。<br>
          <strong>2.</strong> 拼圖邊對邊，放人看衝突。<br>
          <strong>3.</strong> 舊羊二選一，完城先領貨。<br>
          <strong>4.</strong> 多數比山丘，築師再一動。
        </div>
      </div>

      <div class="sec green" style="margin-top:2.4mm;"><span class="badge">L</span> 遊戲結束標準 5 步結算清單（照順序邊計分邊收回棋子，防漏防重算！）</div>
      <div class="end-steps">
        <div class="estep"><div class="eh"><span class="chk"></span>① 未完成道路</div>• 一般：1 分／片<br>• 含餐館：<strong class="red-t">0 分</strong><br>• 記得套用<strong>山丘破局</strong>！<br>→ <strong>收回強盜與建築師</strong></div>
        <div class="estep"><div class="eh"><span class="chk"></span>② 未完成城堡</div>• 一般：1 分／片＋1／盾<br>• 含主教堂：<strong class="red-t">0 分</strong><br>• 記得套用<strong>山丘破局</strong>！<br>→ <strong>收回騎士與建築師</strong></div>
        <div class="estep"><div class="eh"><span class="chk"></span>③ 未完成修道院</div>• 1 分／片（本身＋相鄰已有版圖）<br>• 葡萄園：<strong class="red-t">0 分</strong><br>→ <strong>收回修士</strong></div>
        <div class="estep"><div class="eh"><span class="chk"></span>④ 草原農夫</div>• 先清牧羊人（<strong class="red-t">0 分</strong>）<br>• 僅計<strong>已完成城堡</strong> ×3（多數且有小豬 ×4）<br>• 套用<strong>山丘破局</strong>！<br>→ <strong>收回農夫與小豬</strong></div>
        <div class="estep" data-exp="tb"><div class="eh"><span class="chk"></span>⑤ 貨物與總分</div>• 葡萄酒最多 <strong>+10</strong><br>• 麥子最多 <strong>+10</strong><br>• 布匹最多 <strong>+10</strong><br>（平手皆得 10 分）<br>→ 核對 50/100 計分片，<strong>最高分勝出！</strong></div>
      </div>

      <div class="de-box">
        <div>
          <strong style="color:#FFE6A0; font-size:8.2pt;">快速對應德文原盒關鍵詞（方便與德國盒內元件核對）</strong><br>
          <span>Inns &amp; Cathedrals＝Wirtshäuser &amp; Kathedralen（主教堂與餐館）｜Traders &amp; Builders＝Händler &amp; Baumeister（小豬與建築師）｜Hills &amp; Sheep＝Schafe &amp; Hügel（綿羊與山丘）｜Wheel of Fortune＝Schicksalsrad（命運之輪）｜River＝Der Fluss（河流）</span>
        </div>
        <div style="text-align:right; color:#DCE8F6; font-size:6.8pt; white-space:nowrap;">
          平手判定：<strong>再玩一局決勝負！</strong><br>詳情與原始碼見 GitHub 專案
        </div>
      </div>

      {footer(4)}
    </section>"""

    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>卡卡頌 2014 大盒版 — 快速上手與規則邏輯速查手冊</title>
<meta name="description" content="卡卡頌 2014 大盒版（Big Box 5）正體中文快速上手與規則邏輯速查手冊，支援擴充篩選、關鍵字速搜、手機查閱與 A4 雙面 4 頁完美列印，譯名依台灣新天鵝堡官方版本統一。">
<meta property="og:title" content="卡卡頌 2014 大盒版 — 快速上手與規則邏輯速查手冊">
<meta property="og:description" content="含嚴格回合流程圖、全棋子放人矩陣、山丘破局判定、計分雙欄表、命運之輪無字圖板精算卡與 10 大跨擴充邏輯 Q&amp;A。可線上互動查閱或下載 4 頁 A4 雙面列印版 PDF。">
<meta property="og:type" content="website">
<meta property="og:url" content="{PAGES_URL}">
<link rel="icon" type="image/svg+xml" href="{FAVICON_SVG}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;600;700;900&family=Noto+Serif+TC:wght@700;900&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
  <header class="toolbar">
    <div class="toolbar-left">
      <div class="toolbar-brand">卡卡頌 2014 大盒版｜速查手冊</div>
      <nav class="toolbar-nav" aria-label="章節導覽">
        <a href="#p1">1. 開局與流程</a>
        <a href="#p2">2. 放人矩陣</a>
        <a href="#p3">3. 計分與命運之輪</a>
        <a href="#p4">4. 特殊版圖與判決</a>
      </nav>
    </div>
    <div class="toolbar-actions">
      <div class="search-box" role="search">
        <input id="searchInput" type="search" placeholder="搜尋規則（如：稅收、山丘）" aria-label="搜尋規則關鍵字">
        <span id="searchCount" class="search-count" aria-live="polite"></span>
        <button id="searchPrev" class="search-btn" type="button" title="上一筆">↑</button>
        <button id="searchNext" class="search-btn" type="button" title="下一筆">↓</button>
        <button id="searchClear" class="search-btn" type="button" title="清除">✕</button>
      </div>
      <a class="btn-pdf" href="./{PDF_NAME}" download>下載 A4 PDF</a>
      <button class="print-btn" type="button" onclick="window.print()">列印 A4 雙面</button>
      <a class="btn-gh" href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a>
    </div>
  </header>

  <section class="filter-panel" aria-label="本場擴充勾選器">
    <div class="fp-top">
      <div class="fp-title">本場擴充勾選器（僅影響網頁檢視；列印 A4 時一律輸出完整 4 頁總表）</div>
      <div class="fp-presets">
        <button class="fp-preset-btn" type="button" id="presetBase">僅基本版</button>
        <button class="fp-preset-btn" type="button" id="presetAll">全擴充大盒</button>
        <label class="fp-hide-toggle"><input type="checkbox" id="hideInactive"> 隱藏未勾選規則</label>
      </div>
    </div>
    <div class="fp-pills">
      <span class="exp-pill fixed" aria-label="基本版必選">✓ 基本版（固定）</span>
      <button class="exp-pill active" type="button" data-toggle="ic" aria-pressed="true">主教堂與餐館</button>
      <button class="exp-pill active" type="button" data-toggle="tb" aria-pressed="true">小豬與建築師</button>
      <button class="exp-pill active" type="button" data-toggle="hs" aria-pressed="true">綿羊與山丘</button>
      <button class="exp-pill active" type="button" data-toggle="wof" aria-pressed="true">命運之輪</button>
      <button class="exp-pill active" type="button" data-toggle="riv" aria-pressed="true">河流</button>
    </div>
    <div class="fp-summary">
      <div><strong>版圖總數：</strong><span id="sumTiles">155 片</span></div>
      <div><strong>預估時間：</strong><span id="sumTime">約 100 分鐘</span></div>
      <div><strong>每人棋子：</strong><span id="sumPawns">手下 ×8、首領 ×1、建築師 ×1、小豬 ×1、牧羊人 ×1</span></div>
      <div class="fp-start-note" id="sumStart"></div>
    </div>
  </section>

  {p1}
  {p2}
  {p3}
  {p4}

  <footer class="site-attribution">
    非營利玩家整理速查手冊，專有名詞依台灣<strong>新天鵝堡（Swan Panasia）</strong>官方正體中文譯名與官方更正啟事校訂。<br>
    <em>Carcassonne</em> 遊戲設計與智慧財產權歸屬 Klaus-Jürgen Wrede、Hans im Glück Verlags-GmbH、Doris Matthäus、Z-Man Games 與新天鵝堡所有。<br>
    原始碼、CI/CD 建置腳本與勘誤紀錄：<a href="{REPO_URL}" target="_blank" rel="noopener">{REPO_URL}</a>
    ｜ <a href="./{PDF_NAME}" download>下載 A4 雙面列印版 PDF（4 頁）</a>
  </footer>

  <script>{JS}</script>
</body>
</html>
"""


def main() -> None:
    global _standalone
    parser = argparse.ArgumentParser(description="Build Carcassonne 2014 Big Box quick-start web manual.")
    parser.add_argument("--standalone", action="store_true", help="Inline all PNG assets as base64 data URIs.")
    args = parser.parse_args()
    _standalone = args.standalone

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / ".nojekyll").write_text("", encoding="utf-8")

    html = build_html()
    out_html = DIST / "index.html"
    out_html.write_text(html, encoding="utf-8")

    if not _standalone:
        dest_crops = DIST / "assets" / "crops"
        dest_crops.mkdir(parents=True, exist_ok=True)
        for name in sorted(_used_assets):
            shutil.copy2(CROPS_SRC / f"{name}.png", dest_crops / f"{name}.png")

    print(
        f"Built {out_html} ({len(html):,} chars, {len(_used_assets)} assets, "
        f"mode={'standalone-b64' if _standalone else 'relative-assets'})"
    )


if __name__ == "__main__":
    main()
