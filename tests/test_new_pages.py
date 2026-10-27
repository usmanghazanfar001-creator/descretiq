"""Translator page/API, the Guides hub and the long-form guides."""
import html, json, os, re
import pytest
import app as A
from content.articles import ARTICLES
from content.faqs import FAQS
from content.seo import EXTRA_TOOLS
from logic_engine import relations_ops
from logic_engine.predicate_translator import translate, PATTERNS

BASE = "https://descretiq.online"
H = {"X-Forwarded-Proto": "https", "Referer": BASE + "/predicate-logic-translator"}


@pytest.fixture(scope="module")
def client():
    return A.app.test_client()


def get(client, p):
    r = client.get(p, base_url=BASE, headers=H)
    assert r.status_code == 200, p
    return r.get_data(as_text=True)


def words(h):
    h = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", h, flags=re.S)
    return len(html.unescape(h).split())


def csrf(client):
    return re.search(r'name="csrf-token" content="([^"]+)"', get(client, "/predicate-logic-translator")).group(1)


# ------------------------------------------------------------------ translator page
def test_translator_page_content(client):
    h = get(client, "/predicate-logic-translator")
    assert len(re.findall(r"<h1[ >]", h)) == 1
    assert words(h) >= 700
    for name, example, _ in PATTERNS:                       # the pattern table is generated from the engine
        assert html.escape(example, quote=False) in html.unescape(h) or example in html.unescape(h)
    assert html.unescape(h).count("∀x (Dog(x) → Mammal(x))") >= 1
    assert 'id="faq"' in h and len(FAQS["predicate-logic-translator"]) == 4
    assert 'for="trInput"' in h and 'aria-live="polite"' in h


def test_translator_schema(client):
    h = get(client, "/predicate-logic-translator")
    g = json.loads(re.search(r'application/ld\+json">(.*?)</script>', h, re.S).group(1))["@graph"]
    assert {"WebApplication", "FAQPage", "BreadcrumbList"} <= {n["@type"] for n in g}


def test_translator_api_success_and_refusal(client, monkeypatch):
    import database
    monkeypatch.setattr(database, "log_history", lambda *a, **k: None)
    tok = csrf(client)
    hdr = {**H, "X-CSRFToken": tok}
    r = client.post("/api/predicate/translate", json={"sentence": "Every student has a mentor"}, headers=hdr, base_url=BASE)
    assert r.status_code == 200 and r.get_json()["ok"]
    res = r.get_json()["result"]
    assert res["formula"] == "∀x (Student(x) → ∃y (Mentor(y) ∧ Have(x, y)))" and "ast" not in res
    r = client.post("/api/predicate/translate", json={"sentence": "The sky is <script>alert(1)</script>"}, headers=hdr, base_url=BASE)
    assert r.status_code == 400 and not r.get_json()["ok"]
    assert "<script>" not in r.get_data(as_text=True), "user input must never be echoed back"
    assert len(r.get_json()["supported"]) == len(PATTERNS)
    r = client.post("/api/predicate/translate", json={}, headers=hdr, base_url=BASE)
    assert r.status_code == 400


def test_translator_api_requires_csrf(client):
    r = client.post("/api/predicate/translate", json={"sentence": "All dogs are mammals"}, headers=H, base_url=BASE)
    assert r.status_code == 400


# ------------------------------------------------------------------ guides
def test_hub_lists_everything(client):
    h = get(client, "/guides")
    for slug in ARTICLES:
        assert f'href="/{slug}"' in h
    assert 'href="/predicate-logic-translator"' in h


def test_home_links_to_new_content_in_one_click(client):
    h = get(client, "/")
    for slug in list(ARTICLES) + ["predicate-logic-translator", "guides"]:
        assert f'href="/{slug}"' in h or f"href='/{slug}'" in h, slug


@pytest.mark.parametrize("slug", list(ARTICLES))
def test_article(client, slug):
    a = ARTICLES[slug]
    h = get(client, "/" + slug)
    assert len(re.findall(r"<h1[ >]", h)) == 1
    assert words(h) >= 650, f"{slug}: {words(h)} words"
    assert "Last updated" in h and a["published"] <= a["updated"]
    g = json.loads(re.search(r'application/ld\+json">(.*?)</script>', h, re.S).group(1))["@graph"]
    art = next(n for n in g if n["@type"] == "Article")
    assert art["headline"] == a["h1"] and art["datePublished"] == a["published"] and art["author"]["@id"].endswith("#organization")
    bc = next(n for n in g if n["@type"] == "BreadcrumbList")["itemListElement"]
    assert [b["name"] for b in bc] == ["Home", "Guides", a["crumb"]] and bc[2]["item"] == f"{BASE}/{slug}"
    assert re.search(rf'<a class="btn btn-accent" href="/{a["cta"][0]}">', h)
    rel = re.search(r'<nav[^>]*aria-labelledby="related-heading".*?</nav>', h, re.S).group(0)
    assert len(re.findall(r'<a href="/[a-z-]+">', rel)) >= 3
    # every table is well formed: each row has as many cells as the header
    for sec in a["sections"]:
        for b in sec["blocks"]:
            if b[0] == "table":
                assert all(len(r) == len(b[1]) for r in b[2]), (slug, sec["id"])


def test_tool_pages_link_to_the_new_content(client):
    assert 'href="/predicate-logic-translator"' in get(client, "/predicate-logic")
    assert 'href="/how-to-find-a-recurrence-relation"' in get(client, "/recurrence-relations")
    assert 'href="/how-to-simplify-boolean-expressions"' in get(client, "/boolean-algebra")
    assert 'href="/how-to-make-a-truth-table"' in get(client, "/propositional-logic")
    assert 'href="/mathematical-induction-examples"' in get(client, "/proofs")


def test_translator_waits_for_the_deferred_script_before_using_its_helpers(client):
    """Regression (found in a real browser): app.min.js is deferred, so calling postJSON() while the inline script runs fails."""
    h = get(client, "/predicate-logic-translator")
    script = h.split("{% block")[0].split("<script>")[-1]
    assert "document.addEventListener('DOMContentLoaded', runTranslate);" in script
    assert not re.search(r"^runTranslate\(\);", script, re.M), "must not be called at top level"


# ------------------------------------------------------------------ every dedicated tool page
@pytest.mark.parametrize("slug", list(EXTRA_TOOLS))
def test_extra_tool_schema_faq_parity_and_content(client, slug):
    h = get(client, "/" + slug)
    assert len(re.findall(r"<h1[ >]", h)) == 1 and words(h) >= 700, f"{slug}: {words(h)} words"
    g = json.loads(re.search(r'application/ld\+json">(.*?)</script>', h, re.S).group(1))["@graph"]
    assert {"WebApplication", "FAQPage", "BreadcrumbList"} <= {n["@type"] for n in g}
    faq = next(n for n in g if n["@type"] == "FAQPage")["mainEntity"]
    sec = re.search(r'<section[^>]*id="faq".*?</section>', h, re.S).group(0)
    visible = [(html.unescape(q.strip()), html.unescape(a.strip())) for q, a in re.findall(r"<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>", sec, re.S)]
    assert visible == [(e["name"], e["acceptedAnswer"]["text"]) for e in faq] == FAQS[slug]
    assert f'href="/{slug}"' in get(client, "/"), "linked from the home page"
    assert f'href="/{slug}"' in get(client, "/guides"), "linked from the guides hub"


def test_closure_page_script_waits_for_the_deferred_helpers(client):
    h = get(client, "/transitive-closure-calculator")
    script = h.split("</head>")[1].split("<script>")[-1]
    assert "document.addEventListener('DOMContentLoaded', runClosure);" in script
    assert not re.search(r"^runClosure\(\);", script, re.M)
    assert "/api/relations/closure" in script and "esc(data.error" in script, "errors must be escaped before display"
    for label in ("tcSet", "tcPairs", "tcType"):
        assert f'for="{label}"' in h


def test_closure_page_default_example_matches_the_engine():
    """The page is pre-filled with the worked example; the 12 pairs quoted in the text come from the real engine."""
    r = relations_ops.relation_closure("1,2,3,4", "(1,2),(2,3),(3,4),(4,2)", "transitive")
    assert len(r["closure"]) == 12 and [2, 2] in r["closure"] and [3, 3] in r["closure"] and [1, 1] not in r["closure"]
    r2 = relations_ops.relation_closure("1,2,3,4", "(1,2),(2,3),(3,4),(4,2)", "reflexive-transitive")
    assert len(r2["closure"]) == 13                       # plus (1,1)


def test_relations_page_no_longer_competes_for_the_closure_query(client):
    h = get(client, "/relations")
    title = html.unescape(re.search(r"<title>(.*?)</title>", h, re.S).group(1))
    assert "Transitive Closure" not in title and 'href="/transitive-closure-calculator"' in h
