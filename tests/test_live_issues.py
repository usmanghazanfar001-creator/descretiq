import re
"""Regression tests for issues found on the live site (Lighthouse report + user screenshots)."""
import os, re, subprocess, sys
import pytest
import app as A

ROOT = os.path.join(os.path.dirname(__file__), "..")
BASE = "https://descretiq.online"
H = {"X-Forwarded-Proto": "https", "Referer": BASE + "/algorithms-complexity"}


def run_py(code, **env):
    e = {**os.environ, **env}
    for k, v in list(e.items()):
        if v is None: e.pop(k)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT, env=e)
    assert r.returncode == 0, r.stderr[-600:]
    return r.stdout


def test_contact_email_defaults_to_the_correct_address():
    out = run_py("import app; c=app.app.test_client(); print(c.get('/contact').get_data(as_text=True))",
                 CONTACT_EMAIL="", DATABASE_URL=None)
    assert "usmanghazanfar001@gmail.com" in out
    assert "usmanghazanfar@gmail.com" not in out and "SET-CONTACT" not in out


def test_contact_email_env_var_still_overrides():
    out = run_py("import app; print(app.app.test_client().get('/contact').get_data(as_text=True))",
                 CONTACT_EMAIL="someone@else.org", DATABASE_URL=None)
    assert "someone@else.org" in out


def test_pdf_export_requires_login_and_says_so_as_json():
    c = A.app.test_client()
    h = c.get("/algorithms-complexity", base_url=BASE, headers=H).get_data(as_text=True)
    tok = re.search(r'name="csrf-token" content="([^"]+)"', h).group(1)
    r = c.post("/api/export/pdf", json={"title": "T", "lines": ["x"]}, headers={**H, "X-CSRFToken": tok}, base_url=BASE)
    assert r.status_code == 401 and r.is_json and "log in" in r.get_json()["error"].lower()


def test_pdf_error_message_is_truthful():
    js = open(os.path.join(ROOT, "static/js/main.js"), encoding="utf-8").read()
    assert "unavailable on this server" not in js
    assert "res.status === 401" in js and "log in (it is free)" in js
    assert "unavailable on this server" not in open(os.path.join(ROOT, "static/js/app.min.js"), encoding="utf-8").read()


def test_analytics_loads_after_page_load_not_in_the_head():
    out = run_py("import app; print(app.app.test_client().get('/').get_data(as_text=True))",
                 GA_MEASUREMENT_ID="G-TEST123", CONTACT_EMAIL="a@b.co", DATABASE_URL=None)
    head = out.split("</head>")[0]
    assert not re.search(r'<script[^>]*\bsrc="https://www\.googletagmanager\.com', head), "gtag.js must not be a parser-inserted script"
    assert "requestIdleCallback" in head and "gtag('config', 'G-TEST123')" in head
    # AdSense tag must stay in the HTML source (AdSense verifies it there)
    out = run_py("import app; print(app.app.test_client().get('/').get_data(as_text=True))",
                 ADSENSE_PUBLISHER_ID="pub-1234567890123456", CONTACT_EMAIL="a@b.co", DATABASE_URL=None)
    assert re.search(r'<script async src="https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js\?client=ca-pub-1234567890123456"', out)


def test_lock_icon_only_shows_to_visitors_who_are_not_logged_in(monkeypatch):
    """Regression: the padlock on Quiz/Practice was shown to logged-in users too."""
    from types import SimpleNamespace
    import routes.auth as auth
    c = A.app.test_client()
    anon = c.get("/", base_url=BASE, headers={"X-Forwarded-Proto": "https"}).get_data(as_text=True)
    assert anon.count('aria-label="Free account required"') >= 4          # sidebar + home cards, Quiz and Practice
    assert "Free account required." in anon

    monkeypatch.setattr(auth, "current_user", lambda: SimpleNamespace(username="tester", id=1, is_admin=False))
    logged_in = c.get("/", base_url=BASE, headers={"X-Forwarded-Proto": "https"}).get_data(as_text=True)
    # The padlock *element* must be gone. (The inlined critical CSS legitimately contains the text ".bi-lock", because
    # anonymous visitors see that icon, so a plain substring search is the wrong check.)
    assert not re.search(r'class="[^"]*\bbi-lock\b[^"]*"', logged_in) and "Free account required" not in logged_in
    assert ">Quiz" in logged_in and "Practice" in logged_in      # still listed, just unlocked
    assert "tester" in logged_in


def _home(**env):
    return run_py("import app; print(app.app.test_client().get('/').get_data(as_text=True))",
                  CONTACT_EMAIL="a@b.co", DATABASE_URL=None, ADSENSE_PUBLISHER_ID="pub-1234567890123456", **env)


def test_adsense_deferral_is_off_by_default_and_opt_in():
    default = _home(ADSENSE_DEFER=None)
    assert re.search(r'<script async src="https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js\?client=ca-pub-1234567890123456"', default)
    for mode in ("load", "interaction"):
        out = _home(ADSENSE_DEFER=mode)
        head = out.split("</head>")[0]
        assert not re.search(r'<script[^>]*\bsrc="https://pagead2', head), "no parser-inserted ad tag when deferred"
        assert "client=ca-pub-1234567890123456" in head and "createElement('script')" in head
        assert ("addEventListener(ev, load" in head) == (mode == "interaction")
    assert re.search(r'<script async src="https://pagead2', _home(ADSENSE_DEFER="bogus")), "unknown values must fall back to the normal tag"


def test_analytics_deferral_is_off_by_default_and_opt_in():
    ga = dict(GA_MEASUREMENT_ID="G-TEST123", CONTACT_EMAIL="a@b.co", DATABASE_URL=None)
    cmd = "import app; print(app.app.test_client().get('/').get_data(as_text=True))"
    default = run_py(cmd, GA_DEFER=None, **ga).split("</head>")[0]
    assert "requestIdleCallback" in default and "setTimeout(once, 6000)" not in default
    out = run_py(cmd, GA_DEFER="interaction", **ga).split("</head>")[0]
    assert "setTimeout(once, 6000)" in out and "addEventListener(ev, once" in out
    assert not re.search(r'<script[^>]*\bsrc="https://www\.googletagmanager\.com', out), "still never a parser-inserted gtag tag"
    assert "gtag('config', 'G-TEST123')" in out, "events must still queue in dataLayer straight away"
    bogus = run_py(cmd, GA_DEFER="bogus", **ga).split("</head>")[0]
    assert "requestIdleCallback" in bogus, "unknown values fall back to the default"
