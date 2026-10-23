"""Translator page/API, the Guides hub and the long-form guides."""
import html, json, os, re
import pytest
import app as A
from content.articles import ARTICLES
from content.faqs import FAQS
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
