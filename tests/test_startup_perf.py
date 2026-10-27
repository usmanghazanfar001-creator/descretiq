"""Cold-start and delivery performance: lazy database initialisation, DB-free home page, static files on the CDN."""
import json, os, subprocess, sys, threading
import pytest
import app as A
import database
import routes.main as rmain

ROOT = os.path.join(os.path.dirname(__file__), "..")
BASE = "https://descretiq.online"
H = {"X-Forwarded-Proto": "https"}


def run_py(code):
    env = {**os.environ, "CONTACT_EMAIL": "a@b.co"}
    env.pop("DATABASE_URL", None)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT, env=env)
    assert r.returncode == 0, r.stderr[-800:]
    # first-time initialisation prints a one-off generated-admin-password notice; only read our own marked lines
    return "\n".join(l[len("RESULT "):] for l in r.stdout.splitlines() if l.startswith("RESULT "))


@pytest.fixture
def fresh_state(monkeypatch):
    monkeypatch.setitem(database._init_state, "done", False)
    monkeypatch.setitem(database._init_state, "running", False)
    monkeypatch.setitem(rmain._COUNTS, "value", None)
    monkeypatch.setitem(rmain._COUNTS, "at", 0.0)


# ------------------------------------------------------------------ lazy initialisation
def test_importing_and_serving_content_pages_never_touches_the_database():
    out = run_py("""
import database, tempfile, os
p = os.path.join(tempfile.mkdtemp(), 'x.db'); database.DB_PATH = p
import app
c = app.app.test_client(); h = {'X-Forwarded-Proto': 'https'}
for path in ['/', '/about', '/guides', '/glossary', '/boolean-algebra', '/how-to-make-a-truth-table', '/predicate-logic-translator', '/sitemap.xml']:
    assert c.get(path, base_url='https://descretiq.online', headers=h).status_code == 200, path
print('RESULT db file created by content pages:', os.path.exists(p))
c.get('/api/stats', base_url='https://descretiq.online', headers=h)
import sqlite3
tables = {r[0] for r in sqlite3.connect(p).execute("select name from sqlite_master where type='table'")}
print('RESULT after first DB use:', os.path.exists(p), 'history' in tables and 'quiz_questions' in tables)
""")
    assert out.splitlines() == ["db file created by content pages: False", "after first DB use: True True"]


def test_seed_defaults_match_a_freshly_initialised_database():
    out = run_py("""
import database, tempfile, os
database.DB_PATH = os.path.join(tempfile.mkdtemp(), 'x.db')
database.ensure_initialised()
c = database._connect()
import json
print('RESULT', json.dumps({'quiz_questions': c.execute('select count(*) n from quiz_questions').fetchone()['n'],
                  'practice_problems': c.execute('select count(*) n from practice_problems').fetchone()['n']}))
""")
    assert json.loads(out) == rmain.SEED_COUNTS


def test_initialisation_runs_once_even_with_concurrent_requests(fresh_state, monkeypatch):
    calls = []
    def slow_init():
        calls.append(1)
        import time; time.sleep(0.05)
    monkeypatch.setattr(database, "init_db", slow_init)
    monkeypatch.setattr(database, "_connect", lambda: object())
    threads = [threading.Thread(target=database.get_connection) for _ in range(12)]
    [t.start() for t in threads]; [t.join(5) for t in threads]
    assert not any(t.is_alive() for t in threads), "deadlock"
    assert len(calls) == 1
    database.get_connection(); database.get_connection()
    assert len(calls) == 1


def test_initialisation_may_call_get_connection_without_deadlocking(fresh_state, monkeypatch):
    """Helpers used by init_db may themselves call get_connection(); that must not re-enter or hang."""
    monkeypatch.setattr(database, "_connect", lambda: object())
    def init_that_reenters():
        database.get_connection()
    monkeypatch.setattr(database, "init_db", init_that_reenters)
    t = threading.Thread(target=database.get_connection); t.start(); t.join(5)
    assert not t.is_alive() and database._init_state["done"]


def test_failed_initialisation_is_retried_not_remembered(fresh_state, monkeypatch):
    monkeypatch.setattr(database, "_connect", lambda: object())
    attempts = []
    def flaky():
        attempts.append(1)
        if len(attempts) == 1:
            raise RuntimeError("database unavailable")
    monkeypatch.setattr(database, "init_db", flaky)
    with pytest.raises(RuntimeError):
        database.get_connection()
    assert not database._init_state["done"] and not database._init_state["running"]
    database.get_connection()
    assert len(attempts) == 2 and database._init_state["done"]


def test_calculator_requests_still_work_on_a_database_that_was_never_initialised():
    """The original bug the import-time init was added for: 'no such table: history' on first use."""
    out = run_py("""
import database, tempfile, os, re
database.DB_PATH = os.path.join(tempfile.mkdtemp(), 'x.db')
import app
c = app.app.test_client(); h = {'X-Forwarded-Proto': 'https', 'Referer': 'https://descretiq.online/boolean-algebra'}
B = 'https://descretiq.online'
tok = re.search(r'name="csrf-token" content="([^"]+)"', c.get('/boolean-algebra', base_url=B, headers=h).get_data(as_text=True)).group(1)
r = c.post('/api/boolean/truth-table', json={'expression': 'A AND B'}, headers={**h, 'X-CSRFToken': tok}, base_url=B)
print('RESULT', r.status_code)
""")
    assert out == "200"


# ------------------------------------------------------------------ home page without the database
def test_home_page_renders_without_any_database_access(fresh_state, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("the home page must not open a database connection")
    monkeypatch.setattr(database, "get_connection", boom)
    r = A.app.test_client().get("/", base_url=BASE, headers=H)
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert 'data-stat="quiz_questions" data-count="18"' in html and 'data-stat="practice_problems" data-count="7"' in html


def test_stats_api_caches_and_survives_a_database_outage(fresh_state, monkeypatch):
    c = A.app.test_client()
    real = database.get_connection
    n = []
    def counting():
        n.append(1); return real()
    monkeypatch.setattr(database, "get_connection", counting)
    r1 = c.get("/api/stats", base_url=BASE, headers=H); r2 = c.get("/api/stats", base_url=BASE, headers=H)
    assert r1.get_json() == r2.get_json() == rmain.SEED_COUNTS and len(n) == 1, "second call must come from the cache"
    assert "s-maxage=600" in r1.headers["Cache-Control"]
    rmain._COUNTS["at"] = 0.0                                              # expire the cache
    def down(*a, **k): raise RuntimeError("db down")
    monkeypatch.setattr(database, "get_connection", down)
    r3 = c.get("/api/stats", base_url=BASE, headers=H)
    assert r3.status_code == 200 and r3.get_json() == rmain.SEED_COUNTS     # falls back to the last known counts


# ------------------------------------------------------------------ static files are served by the CDN, not the function
def test_vercel_config_serves_static_files_from_the_cdn_with_a_safe_fallback():
    cfg = json.load(open(os.path.join(ROOT, "vercel.json")))
    builds = {b["use"]: b["src"] for b in cfg["builds"]}
    assert builds["@vercel/python"] == "api/index.py" and builds["@vercel/static"] == "static/**"
    routes = cfg["routes"]
    kinds = ["filesystem" if r.get("handle") == "filesystem" else "static-headers" if r.get("src", "").startswith("/static/") else "catch-all" for r in routes]
    assert kinds == ["static-headers", "filesystem", "catch-all"], "files must be tried before the function, and the function must stay as the fallback"
    assert routes[0]["continue"] is True and "immutable" in routes[0]["headers"]["cache-control"]
    assert routes[-1]["dest"] == "api/index.py"


def test_every_static_url_the_pages_use_exists_as_a_file():
    import re
    c = A.app.test_client()
    for path in ["/", "/boolean-algebra", "/guides"]:
        h = c.get(path, base_url=BASE, headers=H).get_data(as_text=True)
        for url in re.findall(r'(?:href|src)="(/static/[^"?]+)', h):
            assert os.path.isfile(os.path.join(ROOT, url.lstrip("/"))), url
