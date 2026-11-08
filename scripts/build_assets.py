"""
Build the front-end assets (run from the project root).

    cd tools && npm ci && cd ..          # once
    python scripts/build_assets.py       # after editing style.css, main.js, or adding classes/icons

Produces (all first-party, so the page has NO third-party CSS/JS/font origins):
    static/css/app.min.css     fonts @font-face + PURGED Bootstrap + icon CSS + style.css, minified
    static/js/app.min.js       Bootstrap Tab plugin (the only plugin used) + main.js, minified
    static/fonts/*.woff2       self-hosted Inter / Space Grotesk / JetBrains Mono (latin, + greek where covered)
                               and a Bootstrap-Icons font subset containing only the icons the site uses
    static/build-manifest.json hashes of the inputs + font filenames (read by app.py and the tests)

Needs: pip install fonttools brotli rcssmin
"""
import glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile
import rcssmin
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLS = os.path.join(ROOT, "tools")
NM = os.path.join(TOOLS, "node_modules")
STATIC = os.path.join(ROOT, "static")
BIN = os.path.join(NM, ".bin")

def read(p): return open(p, encoding="utf-8").read()
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
def run(cmd, **kw):
    r = subprocess.run(cmd, cwd=kw.pop("cwd", ROOT), capture_output=True, text=True, **kw)
    if r.returncode: sys.exit(f"FAILED: {' '.join(cmd)}\n{r.stdout}\n{r.stderr}")
    return r.stdout

# ------------------------------------------------------------------ fonts
LATIN = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
GREEK = "U+0370-0377,U+037A-037F,U+0384-038A,U+038C,U+038E-03A1,U+03A3-03FF"
# family, npm package, subsets served, weight range actually used by the site
FAMILIES = [
    ("Inter",          "inter",          ["latin", "greek"], (400, 700)),
    ("Space Grotesk",  "space-grotesk",  ["latin"],          (500, 700)),
    ("JetBrains Mono", "jetbrains-mono", ["latin", "greek"], (400, 600)),
]

def build_fonts():
    out_dir = os.path.join(STATIC, "fonts"); os.makedirs(out_dir, exist_ok=True)
    css, files = [], {}
    for fam, pkg, subs, (w0, w1) in FAMILIES:
        for sub in subs:
            src = os.path.join(NM, "@fontsource-variable", pkg, "files", f"{pkg}-{sub}-wght-normal.woff2")
            font = TTFont(src, recalcTimestamp=False)
            instancer.instantiateVariableFont(font, {"wght": (w0, w1)}, inplace=True)   # drop unused weights
            tmp = tempfile.mktemp(suffix=".woff2"); font.flavor = "woff2"; font.save(tmp)
            h = sha(tmp)[:8]; name = f"{pkg}-{sub}.{h}.woff2"
            shutil.move(tmp, os.path.join(out_dir, name)); files[f"{pkg}-{sub}"] = name
            css.append(f'@font-face{{font-family:"{fam}";font-style:normal;font-display:swap;font-weight:{w0} {w1};'
                       f'src:url(../fonts/{name}) format("woff2");unicode-range:{LATIN if sub == "latin" else GREEK}}}')
    # Fallbacks with matching metrics: a system font scaled/offset to the web font's proportions, so text does not move
    # when the web font arrives and swaps in (layout shift). Values: size-adjust = average glyph width ratio (English
    # letter-frequency weighted) vs Arial; ascent/descent/line-gap are the web font's metrics divided by that ratio.
    # Computed with fontTools; the Inter figures match the previous hand-set ones, which were defined but never used.
    local = 'local(\"Arial\"),local(\"Liberation Sans\"),local(\"Arimo\"),local(\"Helvetica\")'
    css.append(f'@font-face{{font-family:\"Inter Fallback\";src:{local};size-adjust:107.5%;ascent-override:90.1%;descent-override:22.4%;line-gap-override:0%}}')
    css.append(f'@font-face{{font-family:\"Space Grotesk Fallback\";src:{local};size-adjust:111.3%;ascent-override:88.4%;descent-override:26.2%;line-gap-override:0%}}')
    for old in glob.glob(os.path.join(out_dir, "*.woff2")):         # remove stale fonts only after every new one was built
        if os.path.basename(old) not in files.values():
            os.remove(old)
    return "\n".join(css), files

# ------------------------------------------------------------------ icons
def used_icons():
    scan = (glob.glob(os.path.join(ROOT, "templates", "**", "*.html"), recursive=True) + glob.glob(os.path.join(ROOT, "routes", "*.py"))
            + glob.glob(os.path.join(ROOT, "logic_engine", "*.py")) + glob.glob(os.path.join(ROOT, "content", "*.py"))
            + [os.path.join(ROOT, "static", "js", "main.js"), os.path.join(ROOT, "app.py")])
    found = set()
    for p in scan: found |= set(re.findall(r"\bbi-[a-z0-9]+(?:-[a-z0-9]+)*", read(p)))
    return found

def build_icons():
    css = read(os.path.join(NM, "bootstrap-icons", "font", "bootstrap-icons.css"))
    mapping = {m.group(1): m.group(2) for m in re.finditer(r"\.(bi-[a-z0-9-]+)::before\s*\{\s*content:\s*\"\\([0-9a-f]+)\"", css)}
    wanted = sorted(i for i in used_icons() if i in mapping)
    base = re.search(r"\.bi::before,[^{]*\{[^}]*\}", css).group(0)
    base = base.strip()
    font = TTFont(os.path.join(NM, "bootstrap-icons", "font", "fonts", "bootstrap-icons.woff2"), recalcTimestamp=False)
    opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = []; opts.notdef_outline = False; opts.name_IDs = []; opts.hinting = False
    sub = subset.Subsetter(opts); sub.populate(unicodes=[int(mapping[i], 16) for i in wanted]); sub.subset(font)
    tmp = tempfile.mktemp(suffix=".woff2"); font.flavor = "woff2"; font.save(tmp)
    name = f"bootstrap-icons.{sha(tmp)[:8]}.woff2"; shutil.move(tmp, os.path.join(STATIC, "fonts", name))
    rules = "".join(f'.{i}::before{{content:"\\{mapping[i]}"}}' for i in wanted)
    face = f'@font-face{{font-family:"bootstrap-icons";font-style:normal;font-weight:400;font-display:swap;src:url(../fonts/{name}) format("woff2")}}'
    return face + base + rules, name, wanted

# ------------------------------------------------------------------ css / js
def build_css(font_css, icon_css):
    d = tempfile.mkdtemp()
    run([os.path.join(BIN, "purgecss"), "--config", "tools/purgecss.config.cjs", "--output", d])
    bs = read(os.path.join(d, "bootstrap.min.css")); bs = re.sub(r"^@charset\s+\"UTF-8\";", "", bs)
    # every class that Bootstrap defines (selectors only, comments stripped); used by tests/test_perf_a11y.py
    orig = re.sub(r"/\*.*?\*/", "", read(os.path.join(NM, "bootstrap", "dist", "css", "bootstrap.min.css")), flags=re.S)
    classes = set()
    for prelude in re.findall(r"([^{}]+)\{", orig):
        if not prelude.lstrip().startswith("@"): classes |= set(re.findall(r"\.([a-zA-Z_][\w-]*)", prelude))
    open(os.path.join(TOOLS, "bootstrap-classes.txt"), "w").write("\n".join(sorted(classes)))
    full = font_css + "\n" + bs + "\n" + icon_css + "\n" + read(os.path.join(STATIC, "css", "style.css"))
    out = rcssmin.cssmin(full)
    open(os.path.join(STATIC, "css", "app.min.css"), "w", encoding="utf-8").write(out)
    return len(read(os.path.join(NM, "bootstrap", "dist", "css", "bootstrap.min.css"))), len(bs), len(out)

def build_js():
    d = tempfile.mkdtemp()
    entry = os.path.join(d, "tab-entry.js")
    open(entry, "w").write(f"import Tab from '{NM}/bootstrap/js/dist/tab.js'; window.bootstrap = window.bootstrap || {{}}; window.bootstrap.Tab = Tab;")
    tab = run([os.path.join(BIN, "esbuild"), entry, "--bundle", "--minify", "--format=iife", "--target=es2020"])
    # main.js stays a classic script (its top-level functions are globals used by inline onclick handlers), so it is
    # minified WITHOUT bundling/wrapping; esbuild never renames top-level names of a plain script.
    main = run([os.path.join(BIN, "esbuild"), os.path.join(STATIC, "js", "main.js"), "--minify", "--target=es2020"])
    out = tab.strip() + ";\n" + main.strip() + "\n"
    open(os.path.join(STATIC, "js", "app.min.js"), "w", encoding="utf-8").write(out)
    return len(out)

def main():
    font_css, fonts = build_fonts()
    icon_css, icon_font, icons = build_icons()
    bs_full, bs_purged, css_total = build_css(font_css, icon_css)
    js_total = build_js()
    manifest = {
        "inputs": {"style.css": sha(os.path.join(STATIC, "css", "style.css")), "main.js": sha(os.path.join(STATIC, "js", "main.js")),
                   "tools/package.json": sha(os.path.join(TOOLS, "package.json")), "icons": sorted(icons)},
        "fonts": {**fonts, "bootstrap-icons": icon_font},
    }
    json.dump(manifest, open(os.path.join(STATIC, "build-manifest.json"), "w"), indent=1)
    kb = lambda n: f"{n/1024:.1f} KB"
    print(f"bootstrap.css {kb(bs_full)} -> purged {kb(bs_purged)};  app.min.css {kb(css_total)};  app.min.js {kb(js_total)}")
    print(f"icons kept: {len(icons)};  fonts:", {k: v for k, v in manifest['fonts'].items()})
    for f in sorted(glob.glob(os.path.join(STATIC, "fonts", "*.woff2"))): print(f"  {os.path.basename(f):48}{kb(os.path.getsize(f))}")

if __name__ == "__main__":
    main()
