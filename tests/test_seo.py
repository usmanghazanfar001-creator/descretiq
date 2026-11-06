"""
SEO regression tests. Run:  pytest -q

Fetches every public route and checks the things that matter to search engines:
status, one H1, title/description length and uniqueness, canonical, social tags,
valid JSON-LD (and FAQ schema == visible FAQ), internal links, redirects without
chains or loops, sitemap/robots, real 404/500 codes, and fresh minified assets.
"""
import html, json, re, subprocess, sys, os
import xml.etree.ElementTree as ET
import pytest
import app as A
from content.seo import TOOLS, PAGES, EXTRA_TOOLS
from content.articles import ARTICLES
from content.faqs import FAQS

BASE = "https://descretiq.online"
HERE = os.path.dirname(__file__)


@pytest.fixture(scope="module")
def client():
    return A.app.test_client()


def sitemap_paths(client):
    root = ET.fromstring(client.get("/sitemap.xml").data)
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    return [u.find("s:loc", ns).text.replace(BASE, "") or "/" for u in root.findall("s:url", ns)]


@pytest.fixture(scope="module")
def paths(client):
    return sitemap_paths(client)


def page(client, path):
    r = client.get(path, base_url=BASE, headers={"X-Forwarded-Proto": "https"})
    return r, r.get_data(as_text=True)


def meta(h, attr, name):
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)"', h)
    return html.unescape(m.group(1)) if m else None


def jsonld(h):
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    return [json.loads(b) for b in blocks]          # raises if invalid JSON


def types(h):
    out = []
    for block in jsonld(h):
        assert block["@context"] == "https://schema.org"
        out += [n["@type"] for n in block["@graph"]]
    return out


# ---------------------------------------------------------------- every route
def test_sitemap_covers_all_pages(paths):
    expected = {"/"} | {"/" + k for k in list(TOOLS) + list(EXTRA_TOOLS) + list(ARTICLES) + list(PAGES) if k != "home"}
    assert set(paths) == expected
    assert len(paths) == len(set(paths))


def test_every_page(client, paths):
    titles, descs = set(), set()
    for path in paths:
        r, h = page(client, path)
        assert r.status_code == 200, path
        assert len(re.findall(r"<h1[ >]", h)) == 1, f"{path}: need exactly one H1"
        assert re.search(r'<html lang="en"', h), path
        assert 'name="viewport" content="width=device-width' in h, path
        assert 'rel="icon"' in h, path
        title = html.unescape(re.search(r"<title>(.*?)</title>", h, re.S).group(1).strip())
        desc = meta(h, "name", "description")
        assert 50 <= len(title) <= 60, f"{path}: title {len(title)} chars: {title}"
        assert 140 <= len(desc) <= 160, f"{path}: description {len(desc)} chars"
        titles.add(title); descs.add(desc)
        # canonical: https, non-www, no trailing slash
        want = BASE + path
        assert f'<link rel="canonical" href="{want}">' in h, path
        assert meta(h, "property", "og:url") == want
        # social tags
        assert meta(h, "property", "og:title") == title
        assert meta(h, "property", "og:description") == desc
        slug = path.strip("/")
        want_img = BASE + ("/static/img/og-default.png" if not slug else f"/static/img/og/{slug}.png")   # each page has its own card
        assert meta(h, "property", "og:image") == want_img, path
        assert meta(h, "name", "twitter:card") == "summary_large_image"
        assert meta(h, "name", "twitter:title") == title
        assert meta(h, "name", "twitter:image")
        assert "index" in meta(h, "name", "robots") and "noindex" not in meta(h, "name", "robots")
        jsonld(h)                                   # parses
    assert len(titles) == len(paths) and len(descs) == len(paths), "titles/descriptions must be unique"


def test_first_word_keyword_in_h1(client):
    for slug, d in TOOLS.items():
        _, h = page(client, "/" + slug)
        h1 = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1)))
        assert h1.strip() == d["h1"]
        assert d["title"].split(" – ")[0].lower().split()[0] in h1.lower(), slug


def test_heading_levels_never_skip(client, paths):
    for path in paths:
        _, h = page(client, path)
        prev = 0
        for lvl in [int(x) for x in re.findall(r"<h([1-6])[ >]", h)]:
            assert not (prev and lvl > prev + 1), f"{path}: H{prev} followed by H{lvl}"
            prev = lvl


def test_discrete_spelled_correctly(client):
    for path in ["/"] + ["/" + k for k in TOOLS]:
        _, h = page(client, path)
        assert not re.search(r"descrete|discreet math", h, re.I), path
    _, home = page(client, "/")
    assert "Discrete Mathematics Calculators" in home


# ------------------------------------------------------------------ structured data
def test_home_schema(client):
    _, h = page(client, "/")
    assert {"WebSite", "Organization"} <= set(types(h))


@pytest.mark.parametrize("slug", list(TOOLS))
def test_tool_schema_and_faq_parity(client, slug):
    _, h = page(client, "/" + slug)
    assert {"WebApplication", "FAQPage", "BreadcrumbList"} <= set(types(h))
    graph = jsonld(h)[0]["@graph"]
    app_ = next(n for n in graph if n["@type"] == "WebApplication")
    assert app_["applicationCategory"] == "EducationalApplication" and app_["offers"]["price"] == "0"
    faq = next(n for n in graph if n["@type"] == "FAQPage")
    assert 3 <= len(faq["mainEntity"]) <= 5
    # schema must equal the visible FAQ, entity-free
    sec = re.search(r'<section[^>]*id="faq".*?</section>', h, re.S).group(0)
    visible = [(html.unescape(q.strip()), html.unescape(a.strip()))
               for q, a in re.findall(r"<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>", sec, re.S)]
    in_schema = [(e["name"], e["acceptedAnswer"]["text"]) for e in faq["mainEntity"]]
    assert visible == in_schema == FAQS[slug]
    assert not re.search(r"&(#\d+|[a-z]+);", json.dumps(in_schema)), "HTML entities leaked into JSON-LD"
    bc = next(n for n in graph if n["@type"] == "BreadcrumbList")["itemListElement"]
    assert [b["position"] for b in bc] == [1, 2] and bc[1]["item"] == f"{BASE}/{slug}"


# ------------------------------------------------------------------ content
@pytest.mark.parametrize("slug", list(TOOLS))
def test_tool_content(client, slug):
    _, h = page(client, "/" + slug)
    text = html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", h, flags=re.S))
    assert len(text.split()) >= 700, f"{slug}: thin page"
    assert "<h2" in h and "<h3" in h
    assert 'id="studyGuide"' in h and 'id="faq"' in h
    rel = re.search(r'<nav[^>]*aria-labelledby="related-heading".*?</nav>', h, re.S).group(0)
    assert len(re.findall(r'<a href="/[a-z-]+">', rel)) >= 3


def test_target_keyword_coverage(client):
    def body(path): return page(client, path)[1].lower()
    b = body("/boolean-algebra")
    for kw in ["boolean calculator", "boolean logic calculator", "boolean expression calculator"]:
        assert kw in b, kw
    assert "how to find a recurrence relation" in body("/recurrence-relations")
    r = body("/relations"); assert "transitive closure calculator" in html.unescape(r) or "transitive closure" in r
    p = body("/predicate-logic"); assert "predicate logic calculator" in p and "translate english into predicate logic" in p
    l = body("/propositional-logic"); assert "logic calculator" in l and "predicate logic calculator" in l
    assert "discrete mathematics calculators" in body("/")


# ------------------------------------------------------------------ links
def test_internal_links_and_assets(client, paths):
    seen, bad = set(), []
    for path in paths:
        _, h = page(client, path)
        for href in re.findall(r'(?:href|src)="(/[^"#]*)"', h):
            href = html.unescape(href)
            if href in seen: continue
            seen.add(href)
            r = client.get(href, base_url=BASE, headers={"X-Forwarded-Proto": "https"})
            if r.status_code in (301, 302):
                nxt = client.get(r.headers["Location"].replace(BASE, ""), base_url=BASE,
                                 headers={"X-Forwarded-Proto": "https"})
                if nxt.status_code != 200 or nxt.status_code in (301, 302):
                    bad.append((href, "redirect chain", r.status_code))
            elif r.status_code != 200:
                bad.append((href, r.status_code))
    assert not bad, bad


def test_every_page_one_click_from_home(client, paths):
    _, h = page(client, "/")
    links = set(re.findall(r'href="(/[a-z-]*)"', h))
    missing = [p for p in paths if p != "/" and p not in links]
    assert not missing, missing


# ------------------------------------------------------------------ redirects
def get(client, url, proto="https", host=None):
    return client.get(url, base_url=f"http://{host or 'descretiq.online'}", headers={"X-Forwarded-Proto": proto})


@pytest.mark.parametrize("host,proto,url,expect", [
    ("descretiq.online", "http", "/", BASE + "/"),
    ("www.descretiq.online", "https", "/boolean-algebra", BASE + "/boolean-algebra"),
    ("www.descretiq.online", "http", "/trees?x=1", BASE + "/trees?x=1"),          # two problems, still ONE hop
    ("descretiq.online", "https", "/boolean-algebra/", BASE + "/boolean-algebra"),
    ("www.descretiq.online", "http", "/boolean-algebra/", BASE + "/boolean-algebra"),
])
def test_single_hop_301(client, host, proto, url, expect):
    r = get(client, url, proto, host)
    assert r.status_code == 301 and r.headers["Location"] == expect
    final = get(client, expect.replace(BASE, ""), "https", "descretiq.online")
    assert final.status_code == 200, "target must not redirect again (no chain / loop)"


def test_no_redirect_on_canonical_https(client):
    for p in ["/", "/boolean-algebra", "/sitemap.xml", "/robots.txt"]:
        assert get(client, p).status_code == 200


def test_www_preferred_setup_also_works(monkeypatch):
    """If you make www the primary host, set CANONICAL_DOMAIN=https://www.descretiq.online:
    apex -> www in one hop, www stays put (no loop)."""
    monkeypatch.setenv("CANONICAL_DOMAIN", "https://www.descretiq.online")
    c = A.create_app().test_client()
    r = c.get("/trees", base_url="http://descretiq.online", headers={"X-Forwarded-Proto": "https"})
    assert r.status_code == 301 and r.headers["Location"] == "https://www.descretiq.online/trees"
    r = c.get("/trees", base_url="http://www.descretiq.online", headers={"X-Forwarded-Proto": "https"})
    assert r.status_code == 200
    assert 'href="https://www.descretiq.online/trees"' in r.get_data(as_text=True)


def test_legacy_vercel_domain_redirects_in_one_hop(client, monkeypatch):
    monkeypatch.setenv("LEGACY_DOMAINS", "discretiq.vercel.app")
    r = client.get("/trees?x=1", base_url="https://discretiq.vercel.app", headers={"X-Forwarded-Proto": "https"})
    assert r.status_code == 301 and r.headers["Location"] == BASE + "/trees?x=1"


def test_other_hosts_untouched(client):
    # localhost / preview URLs must not be redirected to production
    r = client.get("/boolean-algebra", base_url="http://localhost")
    assert r.status_code == 200


# ------------------------------------------------------------------ sitemap / robots / errors
def test_sitemap_xml(client, paths):
    r = client.get("/sitemap.xml")
    assert r.mimetype == "application/xml"
    root = ET.fromstring(r.data)
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    for u in root.findall("s:url", ns):
        assert u.find("s:loc", ns).text.startswith(BASE)
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", u.find("s:lastmod", ns).text)
        assert not u.find("s:loc", ns).text.endswith("/") or u.find("s:loc", ns).text == BASE + "/"


def test_robots(client):
    r = client.get("/robots.txt")
    assert r.mimetype == "text/plain"
    assert f"Sitemap: {BASE}/sitemap.xml" in r.get_data(as_text=True)
    # robots.txt itself must be the canonical host even when requested via www
    r2 = client.get("/robots.txt", base_url="http://localhost")
    assert f"Sitemap: {BASE}/sitemap.xml" in r2.get_data(as_text=True)


def test_real_404_not_soft_404(client):
    r, h = page(client, "/this-page-does-not-exist")
    assert r.status_code == 404
    assert "noindex" in meta(h, "name", "robots")
    assert "adsbygoogle.js" not in h
    assert len(re.findall(r"<h1[ >]", h)) == 1


def test_real_500(client, monkeypatch):
    import routes.main as rmain
    def boom(*a, **k): raise RuntimeError("simulated failure")
    monkeypatch.setattr(rmain, "cached_counts", boom)          # an unexpected error while rendering the home page
    A.app.config.update(PROPAGATE_EXCEPTIONS=False, TESTING=False)
    try:
        r = client.get("/", base_url=BASE, headers={"X-Forwarded-Proto": "https"})
    finally:
        A.app.config.update(PROPAGATE_EXCEPTIONS=None, TESTING=True)
    assert r.status_code == 500 and "Something went wrong" in r.get_data(as_text=True)


# ------------------------------------------------------------------ performance
def test_static_assets_cached_and_versioned(client):
    _, h = page(client, "/boolean-algebra")
    css = re.search(r'href="(/static/css/app\.min\.css\?v=[0-9a-f]{10})"', h)
    js = re.search(r'<script defer src="(/static/js/app\.min\.js\?v=[0-9a-f]{10})"', h)
    assert css and js, "first-party, versioned, deferred assets"
    assert "chart.js" not in h.lower(), "unused 200KB Chart.js must not load"
    cc = client.get(css.group(1)).headers["Cache-Control"]
    assert "max-age=31536000" in cc and "s-maxage=31536000" in cc and "immutable" in cc


def test_built_assets_match_sources():
    """app.min.css / app.min.js are build outputs: fail if style.css or main.js changed without rebuilding."""
    import hashlib
    m = json.load(open(os.path.join(HERE, "..", "static", "build-manifest.json")))
    sha = lambda p: hashlib.sha256(open(os.path.join(HERE, "..", p), "rb").read()).hexdigest()[:16]
    assert m["inputs"]["style.css"] == sha("static/css/style.css"), "run: python scripts/build_assets.py"
    assert m["inputs"]["main.js"] == sha("static/js/main.js"), "run: python scripts/build_assets.py"


def test_og_image_dimensions():
    from PIL import Image
    assert Image.open(os.path.join(HERE, "..", "static", "img", "og-default.png")).size == (1200, 630)


# ------------------------------------------------------------------ existing checks, run in subprocesses
@pytest.mark.parametrize("script", ["verify_guides.py", "site_audit.py"])
def test_existing_audits(script):
    r = subprocess.run([sys.executable, os.path.join(HERE, script)], capture_output=True, text=True, cwd=os.path.join(HERE, ".."))
    assert r.returncode == 0, r.stdout[-800:] + r.stderr[-800:]
