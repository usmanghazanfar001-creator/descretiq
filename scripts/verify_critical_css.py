"""
Proves the critical CSS is safe. For every public page, at phone/tablet/desktop sizes and in light and dark mode:
  1. render the first screen normally (critical + full CSS)
  2. render it with the full stylesheet BLOCKED (critical CSS only)
  3. compare the two pixel by pixel
and, on phone size, delay the full stylesheet by 1.2 s and measure layout shift when it finally arrives.

    python scripts/verify_critical_css.py [--base URL] [--max-diff 0.5] [--max-cls 0.02]
Exit status 1 if any page differs by more than --max-diff percent of pixels or shifts more than --max-cls.
Needs a running server and Playwright + Pillow (dev only).
"""
import argparse
import io
import re
import sys
import time
import urllib.request

ROOT_SIZES = [("phone", 390, 844, "light"), ("phone", 390, 844, "dark"), ("tablet", 820, 1100, "light"),
              ("desktop", 1366, 768, "light"), ("desktop", 1366, 768, "dark")]


def paths(base):
    xml = urllib.request.urlopen(urllib.request.Request(base + "/sitemap.xml", headers={"X-Forwarded-Proto": "https"})).read().decode()
    return [re.sub(r"https://descretiq\.online", "", u) or "/" for u in re.findall(r"<loc>([^<]+)</loc>", xml)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:5055")
    ap.add_argument("--max-diff", type=float, default=0.5, help="max percent of first-screen pixels allowed to differ")
    ap.add_argument("--max-cls", type=float, default=0.02)
    ap.add_argument("--pages", type=int, default=0)
    ap.add_argument("--skip-pixels", action="store_true", help="only run the layout-shift phase")
    args = ap.parse_args()
    from PIL import Image, ImageChops
    from playwright.sync_api import sync_playwright

    pg_list = paths(args.base)[: args.pages or None]
    worst, failures, cls_rows = [], [], []

    def shot(page, url, theme, block):
        page.add_init_script(f"try{{localStorage.setItem('dmc-theme','{theme}')}}catch(e){{}}")
        if block:
            page.route(re.compile(r".*/app\.min\.css.*"), lambda r: r.abort())
        page.goto(args.base + url, wait_until="load" if block else "networkidle")
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(350)
        data = page.screenshot(animations="disabled", caret="hide")
        return Image.open(io.BytesIO(data)).convert("RGB")

    with sync_playwright() as p:
        b = p.chromium.launch()
        for label, w, h, theme in ([] if args.skip_pixels else ROOT_SIZES):
            for url in pg_list:
                imgs = []
                for block in (False, True):
                    ctx = b.new_context(viewport={"width": w, "height": h})
                    imgs.append(shot(ctx.new_page(), url, theme, block))
                    ctx.close()
                diff = ImageChops.difference(*imgs).convert("L").point(lambda v: 255 if v > 30 else 0)
                pct = 100.0 * sum(1 for v in diff.getdata() if v) / (w * h)
                worst.append((pct, label, theme, url))
                if pct > args.max_diff:
                    failures.append((pct, label, theme, url))
                    diff.save(f"/tmp/critdiff_{label}_{theme}_{url.strip('/').replace('/', '_') or 'home'}.png")
            print(f"{label}/{theme}: checked {len(pg_list)} pages, worst so far {max(worst)[0]:.3f}% ({max(worst)[3]})", flush=True)

        for url in pg_list:                                   # layout shift when the full stylesheet arrives late
            ctx = b.new_context(viewport={"width": 390, "height": 844})
            page = ctx.new_page()
            page.add_init_script("window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true})")

            def slow(route):
                time.sleep(1.2)
                try:
                    route.continue_()
                except Exception:
                    pass
            page.route(re.compile(r".*/app\.min\.css.*"), slow)
            page.goto(args.base + url, wait_until="load")
            page.wait_for_timeout(1800)
            cls_rows.append((page.evaluate("window.__cls"), url))
            ctx.close()
        b.close()

    print("\nlargest first-screen pixel differences (critical-only vs full):")
    for pct, label, theme, url in sorted(worst, reverse=True)[:8] if worst else []:
        print(f"  {pct:6.3f}%  {label:7} {theme:5} {url}")
    print("largest layout shift when the full stylesheet arrives 1.2 s late:")
    for v, url in sorted(cls_rows, reverse=True)[:6]:
        print(f"  CLS {v:.4f}  {url}")
    bad_cls = [(v, u) for v, u in cls_rows if v > args.max_cls]
    print(f"\n{len(failures)} pixel-diff failures, {len(bad_cls)} CLS failures "
          f"(limits: {args.max_diff}% pixels, CLS {args.max_cls})")
    sys.exit(1 if failures or bad_cls else 0)


if __name__ == "__main__":
    main()
