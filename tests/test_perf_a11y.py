"""
Performance and accessibility guard-rails (static checks on rendered HTML + built assets).
The real scores come from Lighthouse/axe; these tests stop the known causes of regressions from coming back.
"""
import gzip, glob, html, json, os, re
import pytest
import app as A
from routes.main import MODULES

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")
BASE = "https://descretiq.online"
HDR = {"X-Forwarded-Proto": "https"}
ALLOWED_THIRD_PARTY = {"www.googletagmanager.com", "pagead2.googlesyndication.com"}   # ads / analytics only


@pytest.fixture(scope="module")
def client():
    return A.app.test_client()


def paths():
    return ["/"] + ["/" + m["slug"] for m in MODULES if not m.get("gated")] + \
           ["/predicate-logic-translator", "/transitive-closure-calculator", "/guides", "/how-to-make-a-truth-table", "/how-to-simplify-boolean-expressions",
            "/how-to-find-a-recurrence-relation", "/mathematical-induction-examples",
            "/about", "/contact", "/glossary", "/learning-path", "/editorial-policy", "/privacy-policy", "/terms-of-service", "/login", "/register"]


def get(client, p):
    r = client.get(p, base_url=BASE, headers=HDR)
    assert r.status_code == 200, p
    return r.get_data(as_text=True)


# ------------------------------------------------------------------ performance
@pytest.mark.parametrize("path", paths())
def test_no_third_party_render_blocking_assets(client, path):
    head = get(client, path).split("</head>")[0]
    hosts = set(re.findall(r'(?:src|href)="https?://([^/"]+)', head))
    hosts -= {"descretiq.online", "schema.org"}
    assert hosts <= ALLOWED_THIRD_PARTY, f"{path}: third-party hosts in <head>: {hosts}"
    assert "fonts.googleapis.com" not in head and "cdn.jsdelivr.net" not in head


@pytest.mark.parametrize("path", paths())
def test_scripts_do_not_block_parsing(client, path):
    h = get(client, path)
    for tag in re.findall(r"<script\b[^>]*\bsrc=[^>]*>", h):
        assert " defer" in tag or " async" in tag, f"{path}: blocking script {tag}"


def test_fonts_preloaded_and_present(client):
    h = get(client, "/")
    pre = re.findall(r'<link rel="preload" href="(/static/fonts/[^"]+)" as="font" type="font/woff2" crossorigin>', h)
    assert len(pre) >= 3
    for p in pre:
        assert os.path.isfile(os.path.join(ROOT, p.lstrip("/")))
    css = open(os.path.join(ROOT, "static/css/app.min.css"), encoding="utf-8").read()
    assert "font-display:swap" in css and "Inter Fallback" in css
    for f in re.findall(r"url\(\.\./fonts/([^)]+)\)", css):
        assert os.path.isfile(os.path.join(ROOT, "static/fonts", f)), f


def test_theme_applied_before_first_paint(client):
    h = get(client, "/")
    assert h.index("dmc-theme") < h.index("app.min.css"), "theme snippet must run before the stylesheet to avoid a flash"


def test_gzip_and_security_headers(client):
    for p in ["/", "/boolean-algebra", "/static/css/app.min.css", "/static/js/app.min.js"]:
        r = client.get(p, base_url=BASE, headers={**HDR, "Accept-Encoding": "gzip"})
        assert r.headers.get("Content-Encoding") == "gzip", p
        plain = client.get(p, base_url=BASE, headers=HDR)
        assert gzip.decompress(r.data) == plain.data, p
        assert int(r.headers["Content-Length"]) < len(plain.data) / 2
        assert r.headers["X-Content-Type-Options"] == "nosniff" and "Referrer-Policy" in r.headers
    # tiny / non-text responses are left alone
    r = client.get("/static/fonts/" + os.listdir(os.path.join(ROOT, "static/fonts"))[0], base_url=BASE, headers={**HDR, "Accept-Encoding": "gzip"})
    assert "Content-Encoding" not in r.headers


def test_page_weight_budget():
    kb = lambda p: os.path.getsize(os.path.join(ROOT, p)) / 1024
    assert gzip.compress(open(os.path.join(ROOT, "static/css/app.min.css"), "rb").read()).__len__() / 1024 < 25
    assert gzip.compress(open(os.path.join(ROOT, "static/js/app.min.js"), "rb").read()).__len__() / 1024 < 15
    assert kb("static/js/app.min.js") < 40
    for f in glob.glob(os.path.join(ROOT, "static/fonts/*.woff2")):
        assert os.path.getsize(f) / 1024 < 40, f


def test_every_used_icon_and_bootstrap_class_survives_the_purge():
    css = open(os.path.join(ROOT, "static/css/app.min.css"), encoding="utf-8").read()
    srcs = glob.glob(os.path.join(ROOT, "templates/**/*.html"), recursive=True) + [os.path.join(ROOT, "static/js/main.js")] + \
           glob.glob(os.path.join(ROOT, "routes/*.py"))
    text = "\n".join(open(p, encoding="utf-8").read() for p in srcs)
    icon_defs = set(re.findall(r"\.(bi-[a-z0-9-]+)::before", open(os.path.join(ROOT, "tools/node_modules/bootstrap-icons/font/bootstrap-icons.css")).read())) \
        if os.path.isdir(os.path.join(ROOT, "tools/node_modules")) else None
    used_icons = set(re.findall(r"\bbi-[a-z0-9]+(?:-[a-z0-9]+)*", text))
    for i in used_icons:
        if icon_defs is None or i in icon_defs:
            assert f".{i}::before" in css, f"icon {i} missing from build: run python scripts/build_assets.py"
    bs = set(open(os.path.join(ROOT, "tools/bootstrap-classes.txt")).read().split())
    used = {w for w in re.findall(r"[A-Za-z][\w-]*", text) if w in bs}
    missing = sorted(c for c in used if not re.search(rf"\.{re.escape(c)}(?![\w-])", css))
    assert not missing, f"Bootstrap classes used but purged (add to safelist or rebuild): {missing[:15]}"


# ------------------------------------------------------------------ accessibility
@pytest.mark.parametrize("path", paths())
def test_landmarks_and_skip_link(client, path):
    h = get(client, path)
    assert len(re.findall(r"<main\b", h)) == 1, f"{path}: exactly one <main>"
    assert 'class="skip-link"' in h or path in ("/login", "/register")
    assert re.search(r'<html lang="en"', h) and "<title>" in h


@pytest.mark.parametrize("path", paths())
def test_controls_have_accessible_names(client, path):
    h = get(client, path)
    for m in re.finditer(r"<(input|select|textarea)\b([^>]*)>", h):
        a = m.group(2)
        if re.search(r'type="(hidden|submit|button)"', a):
            continue
        i = re.search(r'\bid="([^"]+)"', a)
        assert "aria-label" in a or (i and re.search(rf'<label[^>]*for="{re.escape(i.group(1))}"', h)), f"{path}: unlabeled {a[:70]}"
    for m in re.finditer(r"<button\b([^>]*)>(.*?)</button>", h, re.S):
        text = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        assert text or "aria-label" in m.group(1), f"{path}: button with no name {m.group(1)[:70]}"


@pytest.mark.parametrize("path", paths())
def test_icons_are_decorative_or_named(client, path):
    h = get(client, path)
    for m in re.finditer(r'<i class="bi [^"]*"([^>]*)>', h):
        assert "aria-hidden" in m.group(1) or "aria-label" in m.group(1), f"{path}: {m.group(0)}"


def test_definition_list_is_valid(client):
    h = get(client, "/glossary")
    for dl in re.findall(r"<dl>(.*?)</dl>", h, re.S):
        assert not re.search(r"<h[1-6]", dl), "<h2> inside <dl> is invalid"


def test_contrast_tokens():
    def lum(c):
        c = c.lstrip("#"); r, g, b = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
        return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)
    cr = lambda a, b: (max(lum(a), lum(b)) + .05) / (min(lum(a), lum(b)) + .05)
    css = open(os.path.join(ROOT, "static/css/style.css"), encoding="utf-8").read()
    light = re.search(r":root\{ --code-color: (#[0-9a-fA-F]{6})", css).group(1)
    dark = re.search(r'\[data-theme="dark"\]\{ --code-color: (#[0-9a-fA-F]{6})', css).group(1)
    assert cr(light, "#F5F6FC") >= 4.5 and cr(light, "#FFFFFF") >= 4.5
    assert cr(dark, "#0A0B16") >= 4.5


def test_only_defined_colour_tokens_are_used():
    """Regression: the consent banner used var(--bg-elevated)/var(--border), which do not exist, so it was always
    white (unreadable in dark mode). Every var(--token) in templates/CSS must be defined or come from Bootstrap."""
    css = open(os.path.join(ROOT, "static/css/style.css"), encoding="utf-8").read()
    defined = set(re.findall(r"(--[a-z0-9-]+)\s*:", css))
    used = set()
    for p in glob.glob(os.path.join(ROOT, "templates", "*.html")) + [os.path.join(ROOT, "static/css/style.css")]:
        used |= set(re.findall(r"var\((--[a-z0-9-]+)", open(p, encoding="utf-8").read()))
    unknown = {u for u in used if u not in defined and not u.startswith("--bs-")}
    assert not unknown, f"undefined CSS variables: {sorted(unknown)}"


def test_bootstrap_tables_follow_the_site_theme():
    """Regression: .table used Bootstrap's light-theme colours, giving black text on the dark background."""
    css = open(os.path.join(ROOT, "static/css/style.css"), encoding="utf-8").read()
    assert "--bs-table-color: var(--ink)" in css and "--bs-table-bg: transparent" in css


def test_buttons_in_rows_do_not_wrap_their_label():
    css = open(os.path.join(ROOT, "static/css/style.css"), encoding="utf-8").read()
    assert ".d-flex > .btn" in css and "white-space: nowrap" in css


def test_touch_targets_and_focus_styles():
    css = open(os.path.join(ROOT, "static/css/style.css"), encoding="utf-8").read()
    assert "min-height: 48px" in css and ":focus-visible" in css and "prefers-reduced-motion" in css
    assert not re.search(r"(?<!main)(?<!main):focus[^{]*\{\s*outline:\s*none", css), "no rule may remove the focus outline without a replacement"


def test_sidebar_text_colours_keep_their_contrast():
    """Regressions found by PageSpeed on desktop: the section label had opacity (3.6:1) and the dark-theme active
    badge was white on light purple (3.0:1). Both only show on wide screens, where the sidebar is visible."""
    css = open(os.path.join(ROOT, "static/css/style.css"), encoding="utf-8").read()
    label = re.sub(r"/\*.*?\*/", "", re.search(r"\.nav-section-label\{([^}]*)\}", css).group(1), flags=re.S)
    assert "opacity" not in label, "opacity lowers text contrast"
    assert re.search(r'\[data-theme="dark"\] \.side-link\.active \.num\{ color: var\(--bg\)', css)
