"""SEO / performance additions: visible breadcrumbs, per-page social cards, honest per-page lastmod,
deferred rendering of long blocks, root apple-touch-icon."""
import html as htmllib
import json
import os
import re

import pytest
from PIL import Image

import app as A
from content import lastmod
from content.articles import ARTICLES
from content.seo import EXTRA_TOOLS, PAGES

ROOT = os.path.join(os.path.dirname(__file__), "..")
BASE = "https://descretiq.online"
H = {"X-Forwarded-Proto": "https"}
c = A.app.test_client()


def get(path):
    return c.get(path, base_url=BASE, headers=H)


def sitemap_urls():
    return re.findall(r"<loc>([^<]+)</loc>", get("/sitemap.xml").get_data(as_text=True))


def jsonld(html):
    nodes = []
    for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        d = json.loads(blob)
        nodes += d.get("@graph", [d])
    return nodes


# ------------------------------------------------------------------ breadcrumbs
@pytest.mark.parametrize("url", [u for u in sitemap_urls() if u != BASE + "/"])
def test_visible_breadcrumb_matches_the_structured_data(url):
    html = get(url.replace(BASE, "")).get_data(as_text=True)
    nav = re.search(r'<nav class="breadcrumbs" aria-label="Breadcrumb">(.*?)</nav>', html, re.S)
    assert nav, url
    visible = [re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", "", li))).strip() for li in re.findall(r"<li>(.*?)</li>", nav.group(1), re.S)]
    schema = [n for n in jsonld(html) if n.get("@type") == "BreadcrumbList"][0]["itemListElement"]
    assert visible == [i["name"] for i in schema], url                      # what a visitor sees is what the markup says
    assert 'aria-current="page"' in nav.group(1)
    hrefs = re.findall(r'<a href="([^"]+)"', nav.group(1))
    assert hrefs[0] == "/" and all(h.startswith("/") for h in hrefs)


def test_home_page_has_no_breadcrumb_and_private_pages_neither():
    assert 'class="breadcrumbs"' not in get("/").get_data(as_text=True)
    assert 'class="breadcrumbs"' not in get("/login").get_data(as_text=True)


def test_article_trail_goes_through_guides():
    html = get("/euclidean-algorithm-explained").get_data(as_text=True)
    assert '<a href="/guides">Guides</a>' in html


# ------------------------------------------------------------------ social cards
def all_keys():
    return sorted({u.replace(BASE, "").strip("/") for u in sitemap_urls()} - {""})


@pytest.mark.parametrize("key", all_keys())
def test_every_page_has_its_own_valid_social_card(key):
    path = os.path.join(ROOT, "static", "img", "og", key + ".png")
    assert os.path.exists(path), f"run python scripts/build_og_images.py ({key})"
    im = Image.open(path)
    assert im.size == (1200, 630)
    assert os.path.getsize(path) < 60_000                                    # social crawlers and slow links
    html = get("/" + key).get_data(as_text=True)
    assert f'content="{BASE}/static/img/og/{key}.png"' in html
    assert html.count(f"/static/img/og/{key}.png") >= 2                        # og:image and twitter:image


def test_article_schema_image_is_the_pages_own_card():
    html = get("/dijkstras-algorithm-explained").get_data(as_text=True)
    art = [n for n in jsonld(html) if n.get("@type") == "Article"][0]
    assert art["image"] == f"{BASE}/static/img/og/dijkstras-algorithm-explained.png"


def test_image_alt_text_is_specific_to_the_page():
    html = get("/number-theory").get_data(as_text=True)
    alts = re.findall(r'(?:og|twitter):image:alt" content="([^"]*)"', html)
    assert len(alts) == 2 and all(htmllib.unescape(a) == "GCD & CRT Calculator | Discretiq" for a in alts)
    assert "Home | Discretiq" not in get("/").get_data(as_text=True)               # the home page keeps its descriptive alt
    assert "free discrete mathematics calculators with step-by-step solutions" in get("/").get_data(as_text=True)


# ------------------------------------------------------------------ lastmod
def test_lastmod_file_is_current_so_dates_cannot_be_forgotten():
    recorded = lastmod.load()
    keys = {u.replace(BASE, "").strip("/") or "home" for u in sitemap_urls()}
    assert keys <= set(recorded), f"pages without a record: {sorted(keys - set(recorded))} (run scripts/update_lastmod.py)"
    stale = [k for k in keys if recorded[k]["hash"] != lastmod.fingerprint(k)]
    assert not stale, f"content changed without a new lastmod: {stale}. Run: python scripts/update_lastmod.py"


def test_sitemap_lastmod_is_per_page_and_valid():
    xml = get("/sitemap.xml").get_data(as_text=True)
    dates = re.findall(r"<lastmod>([^<]+)</lastmod>", xml)
    assert len(dates) == xml.count("<url>") and all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) for d in dates)
    assert len(set(dates)) >= 2                                              # not one date stamped on everything
    import datetime as _dt
    tomorrow = (_dt.datetime.now(_dt.timezone.utc).date() + _dt.timedelta(days=1)).isoformat()   # never a future date
    assert max(dates) <= tomorrow and min(dates) >= "2026-01-01"


def test_new_articles_are_dated_when_they_were_written():
    xml = get("/sitemap.xml").get_data(as_text=True)
    for slug in ("euclidean-algorithm-explained", "discrete-math-formulas"):
        assert f"<loc>{BASE}/{slug}</loc><lastmod>2026-11-05</lastmod>" in xml
    assert f"<loc>{BASE}/glossary</loc><lastmod>2026-10-21</lastmod>" in xml        # untouched page keeps its real date


def test_fingerprint_changes_with_content_and_is_stable_otherwise():
    before = lastmod.fingerprint("big-o-notation-explained")
    assert before == lastmod.fingerprint("big-o-notation-explained")
    ARTICLES["big-o-notation-explained"]["intro"] = list(ARTICLES["big-o-notation-explained"]["intro"]) + ["x"]
    try:
        assert lastmod.fingerprint("big-o-notation-explained") != before
    finally:
        ARTICLES["big-o-notation-explained"]["intro"].pop()
    assert lastmod.fingerprint("big-o-notation-explained") == before


# ------------------------------------------------------------------ performance / misc
def test_long_offscreen_blocks_are_deferred_but_stay_in_the_html():
    home = get("/").get_data(as_text=True)
    assert home.count("defer-render") >= 3
    assert "What makes these discrete mathematics calculators different" in home      # still indexable text
    tool = get("/number-theory").get_data(as_text=True)
    assert 'id="studyGuide"' in tool and "study-guide defer-render" in tool and "faq-section defer-render" in tool
    css = open(os.path.join(ROOT, "static", "css", "style.css"), encoding="utf-8").read()
    assert re.search(r"\.defer-render\s*\{[^}]*content-visibility:\s*auto", css)
    assert "contain-intrinsic-size: auto" in css                                       # no jump when scrolling back


def test_hero_and_first_screen_are_never_deferred():
    home = get("/").get_data(as_text=True)
    hero = home.split('class="hero-panel')[1].split("</div>")[0]
    assert "defer-render" not in hero
    for m in re.finditer(r"<h1[^>]*>", home):
        assert "defer-render" not in m.group(0)


def test_root_apple_touch_icon_exists():
    r = get("/apple-touch-icon.png")
    assert r.status_code == 200 and r.mimetype == "image/png" and r.data[:8] == b"\x89PNG\r\n\x1a\n"
    assert get("/apple-touch-icon-precomposed.png").status_code == 200


def test_ad_script_stays_out_of_the_html_when_deferral_is_enabled(monkeypatch):
    """The setting that removes AdSense's main-thread cost from the first load (see README / AUDIT_CHANGES.md)."""
    A.app.config["ADSENSE_PUBLISHER_ID"] = "ca-pub-1234567890123456"
    try:
        A.app.config["ADSENSE_DEFER"] = "interaction"
        html = get("/number-theory").get_data(as_text=True)
        assert '<script async src="https://pagead2.googlesyndication.com' not in html
        assert "createElement('script')" in html and "scroll" in html
        A.app.config["ADSENSE_DEFER"] = ""
        assert '<script async src="https://pagead2.googlesyndication.com' in get("/number-theory").get_data(as_text=True)
    finally:
        A.app.config["ADSENSE_PUBLISHER_ID"] = ""
        A.app.config["ADSENSE_DEFER"] = ""
