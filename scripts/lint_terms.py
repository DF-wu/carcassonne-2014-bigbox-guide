#!/usr/bin/env python3
"""Lint terminology, asset links, privacy hygiene, and optional PDF integrity."""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
HTML_PATH = DIST / "index.html"
PDF_PATH = DIST / "Carcassonne_2014_BigBox_快速上手與規則速查手冊.pdf"

FORBIDDEN_TERMS = [
    "隨從", "大米寶", "大手下", "旅館", "大教堂", "商人與建築師",
    "農田", "僧侶", "修道士", "城市", "紅酒", "穀物",
    "山丘與綿羊", "米寶", "草地", "土地板塊",
]

PRIVATE_PATTERNS = [
    r"/home/",
    r"tmp-7",
    r"dfder\.tw",
    r"gho_[A-Za-z0-9]{10,}",
]


def check_terms(label: str, text: str) -> bool:
    hits = [(w, text.count(w)) for w in FORBIDDEN_TERMS if text.count(w)]
    if hits:
        print(f"[FAIL] [{label}] Forbidden non-official terms found: {hits}")
        return False
    print(f"[PASS] [{label}] Terminology lint clean ({len(text):,} chars, 0 forbidden hits)")
    return True


def check_assets(html: str) -> bool:
    srcs = sorted(set(re.findall(r'<img[^>]+src="([^"]+)"', html)))
    missing = []
    for s in srcs:
        if s.startswith("data:") or s.startswith("http"):
            continue
        p = DIST / s
        if not p.exists():
            missing.append(s)
    if missing:
        print(f"[FAIL] Missing image assets referenced in dist/index.html: {missing}")
        return False
    print(f"[PASS] All {len(srcs)} image references resolved cleanly")
    return True


def check_privacy() -> bool:
    bad = []
    scan_exts = {".py", ".yml", ".yaml", ".md", ".txt", ".html", ".css", ".js"}
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if ".git" in p.parts or "__pycache__" in p.parts:
            continue
        if p.name == "lint_terms.py":
            continue
        if p.suffix.lower() not in scan_exts and p.name not in {"LICENSE", ".gitignore"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for pat in PRIVATE_PATTERNS:
            if re.search(pat, txt):
                bad.append((str(p.relative_to(ROOT)), pat))
    if bad:
        print(f"[FAIL] Private/sensitive patterns detected: {bad}")
        return False
    print("[PASS] Privacy hygiene check clean (0 leaked paths/tokens)")
    return True


def check_pdf() -> bool:
    if not PDF_PATH.exists():
        print(f"[FAIL] Missing PDF: {PDF_PATH}")
        return False

    ok = True
    info = subprocess.check_output(["pdfinfo", str(PDF_PATH)], text=True)
    m_pages = re.search(r"Pages:\s+(\d+)", info)
    m_size = re.search(r"Page size:\s+([\d.]+)\s+x\s+([\d.]+)\s+pts", info)
    pages = int(m_pages.group(1)) if m_pages else -1
    w = float(m_size.group(1)) if m_size else 0
    h = float(m_size.group(2)) if m_size else 0

    if pages != 4:
        print(f"[FAIL] [PDF] Expected 4 pages, got {pages}")
        ok = False
    elif not (593 <= w <= 597 and 840 <= h <= 844):
        print(f"[FAIL] [PDF] Expected A4 size (~595x842 pts), got {w}x{h} pts")
        ok = False
    else:
        print(f"[PASS] [PDF] Exact {pages} pages A4 ({w} x {h} pts)")

    fonts = subprocess.check_output(["pdffonts", str(PDF_PATH)], text=True)
    if "NotoSansCJK" not in fonts and "NotoSerifCJK" not in fonts:
        print("[FAIL] [PDF] Expected embedded Noto CJK fonts in PDF output!")
        print(fonts[:1200])
        ok = False
    else:
        print("[PASS] [PDF] Embedded Noto CJK fonts verified")

    pdf_text = subprocess.check_output(["pdftotext", str(PDF_PATH), "-"], text=True)
    if not check_terms("PDF", pdf_text):
        ok = False
    return ok


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-pdf", action="store_true", help="Also verify dist PDF metadata, fonts, and text.")
    args = parser.parse_args()

    if not HTML_PATH.exists():
        print(f"[FAIL] Missing {HTML_PATH}")
        sys.exit(1)

    html = HTML_PATH.read_text(encoding="utf-8")
    ok = True
    ok = check_terms("HTML", html) and ok
    ok = check_assets(html) and ok
    ok = check_privacy() and ok
    if args.check_pdf:
        ok = check_pdf() and ok

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
