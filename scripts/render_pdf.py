#!/usr/bin/env python3
"""Render dist/index.html to an exact 4-page A4 PDF via Playwright Chromium with strict layout checks."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
HTML_PATH = DIST / "index.html"
PDF_PATH = DIST / "Carcassonne_2014_BigBox_快速上手與規則速查手冊.pdf"
EXPECTED_PAGES = 4


def main() -> None:
    if not HTML_PATH.exists():
        print(f"[ERROR] Missing {HTML_PATH}. Run scripts/build.py first.")
        sys.exit(1)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport={"width": 1240, "height": 1754}, device_scale_factor=2)
        page = context.new_page()

        # Block external network requests during CI PDF export so local fonts-noto-cjk render deterministically & fast
        page.route("**/*", lambda route: route.abort() if route.request.url.startswith(("http://", "https://")) else route.continue_())

        page.goto(HTML_PATH.as_uri(), wait_until="load", timeout=60000)
        page.evaluate("() => document.fonts.ready")
        page.emulate_media(media="print")
        page.wait_for_timeout(200)

        img_report = page.evaluate(
            """() => {
                const imgs = [...document.querySelectorAll('img')];
                const bad = imgs
                    .filter(img => !img.complete || img.naturalWidth === 0)
                    .map(img => img.getAttribute('src')?.slice(0, 120) || '(no src)');
                return { total: imgs.length, bad };
            }"""
        )
        print(f"[render_pdf] Images: {img_report['total']} total, {len(img_report['bad'])} broken")
        if img_report["bad"]:
            for b in img_report["bad"]:
                print(f"  [BROKEN IMG] {b}")
            browser.close()
            sys.exit(1)

        layout = page.evaluate(
            """() => {
                return [...document.querySelectorAll('.sheet')].map((el, idx) => {
                    const ch = el.clientHeight;
                    const sh = el.scrollHeight;
                    const cw = el.clientWidth;
                    const sw = el.scrollWidth;
                    const foot = el.querySelector('.sh-foot');
                    let bottomCollide = 0;
                    let headroom = ch;
                    if (foot) {
                        const fRect = foot.getBoundingClientRect();
                        let maxBottom = 0;
                        for (const child of el.children) {
                            if (child === foot || child.classList.contains('sh-foot')) continue;
                            const cr = child.getBoundingClientRect();
                            maxBottom = Math.max(maxBottom, cr.bottom);
                            if (cr.bottom > fRect.top + 1) {
                                bottomCollide = Math.max(bottomCollide, Math.round(cr.bottom - fRect.top));
                            }
                        }
                        headroom = Math.round(fRect.top - maxBottom);
                    }
                    return {
                        page: idx + 1,
                        clientH: ch,
                        scrollH: sh,
                        overflowY: sh - ch,
                        clientW: cw,
                        scrollW: sw,
                        overflowX: sw - cw,
                        bottomCollide,
                        headroom,
                    };
                });
            }"""
        )

        ok = True
        if len(layout) != EXPECTED_PAGES:
            print(f"[ERROR] Expected {EXPECTED_PAGES} .sheet pages, found {len(layout)}")
            ok = False

        for r in layout:
            status = "OK" if (r["overflowY"] <= 0 and r["overflowX"] <= 0 and r["bottomCollide"] == 0) else "FAIL"
            print(
                f"  [{status}] Page {r['page']}: scrollH={r['scrollH']}/{r['clientH']} "
                f"(overflowY={r['overflowY']:+d}px, overflowX={r['overflowX']:+d}px, "
                f"bottomCollide={r['bottomCollide']}px, headroom={r['headroom']}px)"
            )
            if status != "OK":
                ok = False

        # Ensure screen-only chrome is hidden in print mode
        hidden_check = page.evaluate(
            """() => {
                const check = sel => {
                    const el = document.querySelector(sel);
                    return el ? getComputedStyle(el).display : 'missing';
                };
                return {
                    toolbar: check('.toolbar'),
                    filterPanel: check('.filter-panel'),
                    attribution: check('.site-attribution'),
                };
            }"""
        )
        print(f"[render_pdf] Print-hidden chrome: {hidden_check}")
        for k, v in hidden_check.items():
            if v != "none":
                print(f"[ERROR] Expected {k} to be display:none in print mode, got {v}")
                ok = False

        page.pdf(
            path=str(PDF_PATH),
            format="A4",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            prefer_css_page_size=True,
        )
        browser.close()

    print(f"[render_pdf] Wrote {PDF_PATH} ({PDF_PATH.stat().st_size:,} bytes)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
