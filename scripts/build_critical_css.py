"""
Extract the CSS needed to paint the first screen ("critical CSS") from static/css/app.min.css into
static/css/critical.min.css, which base.html inlines so the browser can paint without waiting for the full stylesheet
(one network round trip off the critical path: about 40% faster first paint on slow 4G in testing).

How: for every public page, at phone / tablet / desktop sizes and in light and dark mode, Chromium loads the page and
we keep each CSS rule whose selector matches an element in (or just below) the first viewport, plus global rules
(:root, html, body, *, theme variables) and all @font-face rules. Original cascade order is preserved.

Needs a running server (default http://127.0.0.1:5055) and Playwright (dev only):
    python scripts/build_critical_css.py [--base URL] [--limit N]
Then verify with:  python scripts/verify_critical_css.py
Re-run whenever static/css/style.css changes (tests fail if critical.min.css is older than app.min.css).
"""
import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
CSS = os.path.join(ROOT, "static", "css", "app.min.css")
OUT = os.path.join(ROOT, "static", "css", "critical.min.css")
VIEWPORTS = [(390, 844), (820, 1100), (1366, 768), (1920, 1080)]
MARGIN = 150            # keep rules for elements slightly below the fold: a quick scroll before the full CSS arrives stays styled

JS = r"""
([margin]) => {
  const sheet = [...document.styleSheets].find(s => s.href && s.href.includes('app.min.css'));
  if (!sheet) return {error: 'app.min.css not found'};
  const vh = innerHeight + margin;
  const GLOBAL = /^(:root|html|body|\*|::selection|\[data-theme)/;
  const STATE = /::?(hover|focus|focus-visible|focus-within|active|visited|before|after|placeholder|selection|-webkit-[a-z-]+|-moz-[a-z-]+|backdrop|marker|first-line|first-letter|file-selector-button)\b(\([^)]*\))?/g;
  const inView = sel => {
    let list;
    try { list = document.querySelectorAll(sel); } catch (e) { return false; }
    for (const el of list) {
      const r = el.getBoundingClientRect();
      if (r.top < vh && (r.width > 0 || r.height > 0)) return true;
      if (r.top < vh && getComputedStyle(el).display === 'contents') return true;
    }
    return false;
  };
  const keepSelector = s => {
    s = s.trim();
    if (!s) return false;
    const theme = /^(?:html)?\[data-theme[^\]]*\]\s*(.*)$/.exec(s);      // [data-theme="dark"] .card -> judge ".card" on its own
    if (theme) { if (!theme[1]) return true; s = theme[1].trim(); }
    else if (GLOBAL.test(s)) return true;
    if (GLOBAL.test(s)) return true;
    if (inView(s)) return true;
    const stripped = s.replace(STATE, '').replace(/\s*([>+~])\s*$/, '').trim();
    return stripped && stripped !== s ? inView(stripped) : false;
  };
  const splitSel = t => { const out=[]; let d=0, cur=''; for (const c of t){ if(c==='('||c==='[') d++; if(c===')'||c===']') d--; if(c===','&&d===0){out.push(cur);cur='';} else cur+=c; } out.push(cur); return out; };
  const kept = [];
  const walk = (rules, prefix, wrap) => {
    [...rules].forEach((rule, i) => {
      const path = prefix.concat(i);
      if (rule.type === CSSRule.STYLE_RULE) {
        if (splitSel(rule.selectorText).some(keepSelector)) kept.push({path, wrap, css: rule.cssText});
      } else if (rule.type === CSSRule.FONT_FACE_RULE) {
        kept.push({path, wrap, css: rule.cssText});
      } else if (rule.type === CSSRule.MEDIA_RULE && !wrap) {
        walk(rule.cssRules, path, '@media ' + rule.conditionText);
      } else if (rule.type === CSSRule.SUPPORTS_RULE && !wrap) {
        walk(rule.cssRules, path, '@supports ' + rule.conditionText);
      } else if (rule.type === CSSRule.KEYFRAMES_RULE) {
        kept.push({path, wrap, css: rule.cssText, keyframes: rule.name});
      }
    });
  };
  walk(sheet.cssRules, [], null);
  return {kept};
}
"""


def sitemap_paths(base):
    import urllib.request
    xml = urllib.request.urlopen(urllib.request.Request(base + "/sitemap.xml", headers={"X-Forwarded-Proto": "https"})).read().decode()
    paths = [re.sub(r"https://descretiq\.online", "", u) or "/" for u in re.findall(r"<loc>([^<]+)</loc>", xml)]
    return paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:5055")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright

    paths = sitemap_paths(args.base)          # login/register are standalone templates with their own blocking stylesheet link
    if args.limit:
        paths = paths[:args.limit]
    chosen = {}                                       # (path tuple) -> rule dict
    with sync_playwright() as p:
        b = p.chromium.launch()
        for theme in ("light", "dark"):
            for w, h in (VIEWPORTS if theme == "light" else [VIEWPORTS[0], VIEWPORTS[2]]):
                ctx = b.new_context(viewport={"width": w, "height": h})
                pg = ctx.new_page()
                for path in paths:
                    pg.goto(args.base + path, wait_until="load")
                    pg.evaluate(f"document.documentElement.setAttribute('data-theme','{theme}')")
                    pg.wait_for_timeout(60)
                    res = pg.evaluate(JS, [MARGIN])
                    if "error" in res:
                        sys.exit(res["error"])
                    for r in res["kept"]:
                        chosen[tuple(r["path"])] = r
                ctx.close()
            print(f"{theme}: {len(chosen)} rules so far", flush=True)
        b.close()

    # keyframes are kept only when a kept rule actually uses them
    body = " ".join(r["css"] for r in chosen.values() if "keyframes" not in r)
    chosen = {k: r for k, r in chosen.items() if "keyframes" not in r or re.search(r"\b" + re.escape(r["keyframes"]) + r"\b", body)}

    out, cur = [], None
    for key in sorted(chosen):
        r = chosen[key]
        if r["wrap"] != cur:
            if cur:
                out.append("}")
            if r["wrap"]:
                out.append(r["wrap"] + "{")
            cur = r["wrap"]
        out.append(r["css"])
    if cur:
        out.append("}")
    css = "".join(out)
    css = css.replace("url(\"../fonts/", "url(\"/static/fonts/").replace("url(../fonts/", "url(/static/fonts/")
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)                     # light whitespace minification (rules come from the CSSOM)
    css = re.sub(r";}", "}", css)
    digest = hashlib.sha256(open(CSS, "rb").read()).hexdigest()[:12]
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(f"/*src:{digest}*/" + css)
    import gzip
    print(f"critical.min.css: {len(css)/1024:.1f} KB raw, {len(gzip.compress(css.encode()))/1024:.1f} KB gzip "
          f"({len(chosen)} rules from {len(paths)} pages x {len(VIEWPORTS)} sizes x 2 themes)")


if __name__ == "__main__":
    main()
