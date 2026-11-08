"""Critical CSS: inlined for the first paint, full stylesheet loaded without blocking, never stale, never required for no-JS.
The visual guarantee (first screen identical with/without the full stylesheet, no layout shift) is checked by
scripts/verify_critical_css.py, which needs a browser; these tests guard the wiring and freshness."""
import gzip
import hashlib
import os
import re

import pytest

import app as A

ROOT = os.path.join(os.path.dirname(__file__), "..")
BASE = "https://descretiq.online"
H = {"X-Forwarded-Proto": "https"}
CRIT = os.path.join(ROOT, "static", "css", "critical.min.css")
FULL = os.path.join(ROOT, "static", "css", "app.min.css")
c = A.app.test_client()


def _assets_dict():
    with A.app.test_request_context("/"):
        return next(r["assets"] for r in (f() for f in A.app.template_context_processors[None]) if "assets" in r)


@pytest.fixture
def critical_on(monkeypatch):
    """The site default is OFF (see critical_css_enabled); these tests exercise the CRITICAL_CSS=1 mode."""
    monkeypatch.setitem(_assets_dict(), "critical_css", A.load_critical_css(A.app.static_folder))


def page(path="/"):
    return c.get(path, base_url=BASE, headers=H).get_data(as_text=True)


def test_critical_css_is_not_older_than_the_stylesheet_it_was_cut_from():
    head = open(CRIT, encoding="utf-8").read(40)
    built_from = re.match(r"/\*src:([0-9a-f]{12})\*/", head)
    assert built_from, "critical.min.css has no source stamp"
    now = hashlib.sha256(open(FULL, "rb").read()).hexdigest()[:12]
    assert built_from.group(1) == now, (
        "static/css/app.min.css changed after critical.min.css was built. Run: python scripts/build_assets.py && "
        "python scripts/build_critical_css.py (server running), then python scripts/verify_critical_css.py")


def test_critical_css_stays_small():
    css = open(CRIT, encoding="utf-8").read()
    assert len(css) < 60_000 and len(gzip.compress(css.encode())) < 14_000       # it is added to every HTML response
    assert len(css) < 0.6 * len(open(FULL, encoding="utf-8").read())              # and must be a real subset, not a copy


@pytest.mark.parametrize("path", ["/", "/propositional-logic", "/euclidean-algorithm-explained", "/guides", "/about"])
def test_pages_inline_critical_css_and_load_the_rest_without_blocking(path, critical_on):
    h = page(path)
    head = h.split("</head>")[0]
    assert head.count("<style>") == 1
    full = re.findall(r'<link rel="stylesheet" href="(/static/css/app\.min\.css[^"]*)"([^>]*)>', head)
    assert len(full) == 2                                                          # the async one and the <noscript> fallback
    async_link, noscript_link = full
    assert 'media="print"' in async_link[1] and "this.media='all'" in async_link[1]
    assert "media=" not in noscript_link[1]
    assert "<noscript><link rel=\"stylesheet\" href=\"/static/css/app.min.css" in head
    assert head.index("<style>") < head.index('media="print"')                    # the first screen never waits for the file


def test_theme_is_set_before_any_css_so_dark_mode_does_not_flash(critical_on):
    head = page("/").split("</head>")[0]
    assert head.index("dmc-theme") < head.index("<style>")


def test_inline_css_defines_fonts_with_absolute_urls_that_work_from_any_page(critical_on):
    css = page("/number-theory").split("<style>")[1].split("</style>")[0]
    assert "@font-face" in css and "font-display" in css
    assert "../fonts/" not in css                                                  # a relative URL would 404 from /some/path
    for url in re.findall(r"url\((?:\"|')?(/static/fonts/[^)\"']+)", css):
        assert c.get(url, base_url=BASE, headers=H).status_code == 200, url


def test_variables_for_both_themes_are_inline():
    css = open(CRIT, encoding="utf-8").read()
    assert ":root" in css and "data-theme" in css and "--ink" in css


def test_standalone_auth_pages_keep_their_blocking_stylesheet():
    for path in ("/login", "/register"):
        h = page(path)
        assert re.search(r'<link rel="stylesheet" href="/static/css/app\.min\.css', h) and "media=\"print\"" not in h


def test_loader_strips_the_build_stamp_and_cannot_close_the_style_element(tmp_path):
    (tmp_path / "css").mkdir()
    (tmp_path / "css" / "critical.min.css").write_text("/*src:0123456789ab*/a{content:\"</style>\"}", encoding="utf-8")
    out = A.load_critical_css(str(tmp_path))
    assert not out.startswith("/*src:") and "</style>" not in out and out.startswith("a{content:")


def test_missing_critical_file_loads_as_empty(tmp_path):
    assert A.load_critical_css(str(tmp_path)) == ""


def test_pages_fall_back_to_a_normal_blocking_stylesheet_when_there_is_no_critical_css(monkeypatch):
    monkeypatch.setitem(_assets_dict(), "critical_css", "")
    h = page("/")
    head = h.split("</head>")[0]
    assert "<style>" not in head and "<noscript>" not in head
    assert re.search(r'<link rel="stylesheet" href="/static/css/app\.min\.css[^"]*">', head)
    assert "media=\"print\"" not in head                  # plain blocking link: guaranteed styled, just not as fast


# ------------------------------------------------------------------ font fallbacks (layout shift on font swap)
def test_metric_matched_fallback_fonts_are_defined_and_actually_used():
    """'Inter Fallback' used to be defined in the build but never referenced by any font stack, so it did nothing."""
    css = open(FULL, encoding="utf-8").read()
    for family, size in (("Inter Fallback", "107.5%"), ("Space Grotesk Fallback", "111.3%")):
        face = re.search(r'@font-face\{font-family:"%s";([^}]*)\}' % family, css)
        assert face, family
        body = face.group(1)
        assert f"size-adjust:{size}" in body and "ascent-override" in body and "descent-override" in body and "line-gap-override:0%" in body
        assert 'local("Arial")' in body and 'local("Liberation Sans")' in body            # Android/Linux have no Arial
    assert re.search(r"--font-body:\s*'Inter',\s*'Inter Fallback'", open(os.path.join(ROOT, "static/css/style.css"), encoding="utf-8").read())
    assert re.search(r"--font-display:\s*'Space Grotesk',\s*'Space Grotesk Fallback'", open(os.path.join(ROOT, "static/css/style.css"), encoding="utf-8").read())


def test_fallback_faces_are_in_the_inline_critical_css_too(critical_on):
    """The first paint happens before the full stylesheet arrives, so the fallbacks must already exist then."""
    inline = re.sub(r"\s+", "", page("/").split("<style>")[1].split("</style>")[0])      # whitespace differs by CSS serializer
    faces = {m.split('font-family:"')[1].split('"')[0]: m for m in re.findall(r"@font-face\{[^}]*\}", inline) if "Fallback" in m}
    assert set(faces) == {"InterFallback", "SpaceGroteskFallback"}                         # spaces are stripped above
    assert "size-adjust:107.5%" in faces["InterFallback"] and "ascent-override:90.1%" in faces["InterFallback"]
    assert "size-adjust:111.3%" in faces["SpaceGroteskFallback"] and "ascent-override:88.4%" in faces["SpaceGroteskFallback"]
    assert "--font-body:'Inter','InterFallback'" in inline.replace('"', "'").replace("'InterFallback'", "'InterFallback'")


def test_font_build_does_not_delete_fonts_before_the_new_ones_exist():
    src = open(os.path.join(ROOT, "scripts", "build_assets.py"), encoding="utf-8").read()
    body = src.split("def build_fonts():")[1].split("# ----")[0]
    assert body.index("instantiateVariableFont") < body.index("os.remove(old)")      # build first, clean up after


# ------------------------------------------------------------------ the opt-in switch
@pytest.mark.parametrize("value,expected", [("1", True), ("true", True), ("YES", True), (" on ", True), ("", False), ("0", False),
                                              ("false", False), ("no", False), ("maybe", False)])
def test_critical_css_is_opt_in_via_environment(value, expected):
    assert A.critical_css_enabled({"CRITICAL_CSS": value}) is expected
    assert A.critical_css_enabled({}) is False


def test_default_site_behaviour_is_the_normal_blocking_stylesheet():
    """Until the owner sets CRITICAL_CSS=1 the pages are exactly as before: one blocking <link>, no inline <style>."""
    assert not os.environ.get("CRITICAL_CSS")
    head = page("/").split("</head>")[0]
    assert "<style>" not in head and "<noscript>" not in head and 'media="print"' not in head
    assert re.search(r'<link rel="stylesheet" href="/static/css/app\.min\.css\?v=[0-9a-f]+">', head)
