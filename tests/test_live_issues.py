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
