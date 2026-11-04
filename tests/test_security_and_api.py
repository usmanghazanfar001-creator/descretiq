"""Regression tests for the security / robustness audit: open redirect, history spoofing, session key, hostile API
input, request limits, the AI tutor's rate limit and honest labelling, and the home-page counters."""
import json
import os
import re
import subprocess
import sys

import pytest

import app as A
import database
import routes.main as rmain
from routes.auth import safe_next

ROOT = os.path.join(os.path.dirname(__file__), "..")
BASE = "https://descretiq.online"
H = {"X-Forwarded-Proto": "https"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A client on a throw-away SQLite database with CSRF off (CSRF itself is covered in other tests)."""
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.setitem(database._init_state, "done", False)
    monkeypatch.setitem(database._init_state, "running", False)
    monkeypatch.setitem(rmain._COUNTS, "value", None)
    A.app.config["WTF_CSRF_ENABLED"] = False
    yield A.app.test_client()
    A.app.config["WTF_CSRF_ENABLED"] = True


def post(c, url, body, **kw):
    return c.post(url, data=json.dumps(body), content_type="application/json", base_url=BASE, headers=H, **kw)


def register(c, name="student_one", pw="correct-horse-1"):
    return c.post("/register", data={"username": name, "password": pw, "confirm": pw}, base_url=BASE, headers=H)


# ------------------------------------------------------------------ open redirect
@pytest.mark.parametrize("bad", ["https://evil.example", "//evil.example", "/\\evil.example", "javascript:alert(1)",
                                  "evil.example", "///evil.example", "/ok\r\nSet-Cookie: x=1", "", None])
def test_safe_next_rejects_off_site_targets(bad):
    assert safe_next(bad, "/home") == "/home"


@pytest.mark.parametrize("good", ["/history", "/quiz?topic=logic", "/graph-theory#top"])
def test_safe_next_keeps_on_site_paths(good):
    assert safe_next(good, "/home") == good


def test_login_never_redirects_off_site(client):
    register(client, "u_redirect")
    client.get("/logout", base_url=BASE, headers=H)
    r = client.post("/login", data={"username": "u_redirect", "password": "correct-horse-1", "next": "https://evil.example"},
                    base_url=BASE, headers=H)
    assert r.status_code == 302 and "evil.example" not in r.headers["Location"]
    client.get("/logout", base_url=BASE, headers=H)
    r = client.post("/login", data={"username": "u_redirect", "password": "correct-horse-1", "next": "/history"},
                    base_url=BASE, headers=H)
    assert r.headers["Location"].endswith("/history")


# ------------------------------------------------------------------ registration rules
@pytest.mark.parametrize("name,pw", [("ab", "longenough1"), ("has space", "longenough1"), ("<script>", "longenough1"),
                                      ("okname", "short")])
def test_registration_rejects_weak_or_odd_input(client, name, pw):
    r = client.post("/register", data={"username": name, "password": pw, "confirm": pw}, base_url=BASE, headers=H)
    assert r.status_code == 200                      # re-rendered form with a message, no account created
    assert database.get_user_by_username(name) is None


# ------------------------------------------------------------------ history spoofing
def test_anonymous_visitors_cannot_write_into_another_users_history(client):
    register(client, "victim_user")
    client.get("/logout", base_url=BASE, headers=H)
    anon = A.app.test_client()
    post(anon, "/api/propositional/truth-table", {"expression": "P & Q", "username": "victim_user"})
    names = {r["username"] for r in database.get_history(limit=50)}
    assert "victim_user" not in names and "guest" in names


# ------------------------------------------------------------------ session key
def _key_in_subprocess(env_overrides):
    env = {k: v for k, v in os.environ.items() if k not in ("SECRET_KEY", "DATABASE_URL", "VERCEL")}
    env.update(env_overrides)
    code = "import app; print('KEY=' + app.app.config['SECRET_KEY'])"
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT, env=env)
    return re.search(r"KEY=(\S+)", r.stdout).group(1) if r.returncode == 0 and "KEY=" in r.stdout else r.stderr[-300:]


def test_session_key_is_never_the_public_default_in_production():
    default = "discrete-math-calculator-dev-secret-key-change-in-production"
    assert _key_in_subprocess({"SECRET_KEY": "x" * 40}) == "x" * 40
    derived = _key_in_subprocess({"VERCEL": "1", "DATABASE_URL": "postgres://u:p@h/db"})
    assert derived != default and len(derived) == 64
    assert derived == _key_in_subprocess({"VERCEL": "1", "DATABASE_URL": "postgres://u:p@h/db"})   # stable across instances
    random_key = _key_in_subprocess({"VERCEL": "1"})
    assert random_key != default and len(random_key) == 64


# ------------------------------------------------------------------ hostile API input
HOSTILE = [None, [1, 2], "text", 7, {}, {"n": "abc"}, {"n": 10 ** 400}, {"expression": 5}, {"a": None, "b": None}]
ENDPOINTS = ["/api/counting/factorial", "/api/numtheory/prime", "/api/numtheory/gcd", "/api/numtheory/lcm",
             "/api/numtheory/factorize", "/api/propositional/truth-table", "/api/sets/compute",
             "/api/matrices/compute", "/api/relations/analyze", "/api/graph-algorithms/dijkstra"]


@pytest.mark.parametrize("url", ENDPOINTS)
@pytest.mark.parametrize("body", HOSTILE)
def test_api_never_returns_a_500_or_html(client, url, body):
    r = post(client, url, body)
    assert r.status_code in (200, 400), (url, body, r.status_code)
    assert r.is_json, (url, body)


def test_non_json_content_type_is_a_clean_400(client):
    r = client.post("/api/counting/factorial", data="n=5", content_type="text/plain", base_url=BASE, headers=H)
    assert r.status_code == 400 and r.is_json and r.get_json()["ok"] is False


def test_oversized_request_is_rejected(client):
    r = client.post("/api/propositional/truth-table", data=json.dumps({"expression": "P" * 400_000}),
                    content_type="application/json", base_url=BASE, headers=H)
    assert r.status_code == 413 and r.is_json


@pytest.mark.parametrize("url,body", [
    ("/api/counting/factorial", {"n": 10 ** 7}),
    ("/api/counting/permutation", {"n": 10 ** 6, "r": 5}),
    ("/api/propositional/truth-table", {"expression": " | ".join("ABCDEFGHIJKLMNOP")}),
    ("/api/propositional/truth-table", {"expression": "(" * 3000 + "P" + ")" * 3000}),
    ("/api/sets/compute", {"set_a": ",".join(map(str, range(101))), "set_b": "1"}),
    ("/api/matrices/compute", {"matrix_a": ";".join(",".join("1" for _ in range(30)) for _ in range(30)), "matrix_b": "",
                               "operation": "determinant"}),
])
def test_expensive_inputs_are_refused_quickly_with_a_helpful_message(client, url, body):
    import time
    t = time.time()
    r = post(client, url, body)
    assert time.time() - t < 1.5
    assert r.status_code == 400 and r.get_json()["error"]


def test_large_prime_and_factorization_are_instant_and_correct(client):
    import time
    t = time.time()
    r = post(client, "/api/numtheory/prime", {"n": 2 ** 61 - 1}).get_json()
    assert r["result"]["is_prime"] is True
    f = post(client, "/api/numtheory/factorize", {"n": 999999937 * 999999929}).get_json()["result"]
    assert f["factors"] == [999999929, 999999937]
    assert time.time() - t < 1.5
    over = post(client, "/api/numtheory/prime", {"n": 10 ** 30})
    assert over.status_code == 400 and "10^19" in over.get_json()["error"]


def test_gcd_endpoint_never_returns_a_negative_gcd(client):
    r = post(client, "/api/numtheory/gcd", {"a": 410, "b": -108}).get_json()
    assert r["result"]["gcd"] == 2


# ------------------------------------------------------------------ AI tutor
def test_tutor_requires_login(client):
    r = post(client, "/api/tutor/ask", {"question": "What is 5 choose 2?"})
    assert r.status_code == 401


def test_tutor_is_not_indexable_and_not_in_sitemap(client):
    h = client.get("/tutor", base_url=BASE, headers=H, follow_redirects=True).get_data(as_text=True)
    assert "noindex" in h
    assert "/tutor" not in client.get("/sitemap.xml", base_url=BASE, headers=H).get_data(as_text=True)


def test_tutor_uses_the_calculator_result_and_labels_unverified_answers(client, monkeypatch):
    from logic_engine import ai_tutor
    seen = {}

    def fake_complete(system, user_message, max_tokens=900):
        seen["msg"] = user_message
        return "explanation text"
    monkeypatch.setattr(ai_tutor, "_complete", fake_complete)
    register(client, "tutor_user")

    ok = post(client, "/api/tutor/ask", {"question": "What is 5 choose 2?"}).get_json()
    assert ok["ok"] and ok["verified"] is True and ok["result"]["value"]["result"] == 10      # from combination(), not the model
    assert "Verified result" in seen["msg"]

    unv = post(client, "/api/tutor/ask", {"question": "Why is the sky blue in a graph?"}).get_json()
    assert unv["ok"] and unv["verified"] is False and unv["topic"] is None

    too_long = post(client, "/api/tutor/ask", {"question": "x" * 501})
    assert too_long.status_code == 400
    assert post(client, "/api/tutor/hint", {"question": "x" * 501}).status_code == 400


def test_tutor_daily_limit_returns_429(client, monkeypatch):
    from logic_engine import ai_tutor
    monkeypatch.setattr(ai_tutor, "_complete", lambda *a, **k: "ok")
    monkeypatch.setenv("AI_DAILY_LIMIT", "3")
    register(client, "limit_user")
    codes = [post(client, "/api/tutor/hint", {"question": "gcd of 12 and 18?"}).status_code for _ in range(5)]
    assert codes == [200, 200, 200, 429, 429]


def test_tutor_without_api_key_fails_politely(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    register(client, "nokey_user")
    r = post(client, "/api/tutor/hint", {"question": "gcd of 12 and 18?"})
    assert r.status_code == 502 and "isn't configured" in r.get_json()["error"] or "isn't installed" in r.get_json()["error"]
    assert "sk-" not in r.get_data(as_text=True)


def test_ai_tutor_link_only_shown_when_configured(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert "/tutor" not in client.get("/about", base_url=BASE, headers=H).get_data(as_text=True)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-not-real")
    assert 'href="/tutor"' in client.get("/about", base_url=BASE, headers=H).get_data(as_text=True)


# ------------------------------------------------------------------ home page counters
def test_home_page_never_shows_zero_counters_in_the_html(client):
    h = client.get("/", base_url=BASE, headers=H).get_data(as_text=True)
    values = re.findall(r'class="value"[^>]*>([^<]*)<', h)
    assert len(values) == 4 and all(v.strip() not in ("", "0") for v in values), values
    assert "data-count" not in re.sub(r'data-stat="[a-z_]+" data-count="\d+"', "", h)      # only live-refresh hooks remain


@pytest.mark.parametrize("q,key,expected", [
    ("what is the gcd of 48 and 18?", "gcd", 6), ("greatest common divisor of 48 and 18", "gcd", 6),
    ("gcd(48, 18)", "gcd", 6), ("hcf of 12, 18", "gcd", 6),
    ("lcm of 4 and 6", "lcm", 12), ("least common multiple of 4 & 6", "lcm", 12), ("LCM(4,6)", "lcm", 12),
])
def test_tutor_router_recognises_natural_gcd_lcm_questions(q, key, expected):
    from logic_engine import tutor_router
    routed = tutor_router.route_question(q)
    assert routed is not None and routed.verified, q
    assert routed.result[key] == expected
