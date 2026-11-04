"""The helper scripts people run themselves: scripts/psi.py (median PageSpeed) and scripts/check_deploy.py."""
import os, sys, gzip
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import psi, check_deploy
from check_deploy import Resp, Checker

HOME_HTML = ('<link rel="preload" href="/static/fonts/inter-latin.abc12345.woff2" as="font">'
             '<link rel="stylesheet" href="/static/css/app.min.css?v=0123456789"><script defer src="/static/js/app.min.js?v=0123456789"></script>')


# ------------------------------------------------------------------ psi.py
def fake_psi(perf, tbt, lcp, site_ms, ads_ms, ga_ms, field=None):
    mk = lambda v, **k: {"numericValue": v, **k}
    return {"lighthouseResult": {
        "categories": {"performance": {"score": perf / 100}, "accessibility": {"score": 1.0}, "best-practices": {"score": 1.0}, "seo": {"score": 1.0}},
        "audits": {"first-contentful-paint": mk(1400), "largest-contentful-paint": mk(lcp), "total-blocking-time": mk(tbt),
                   "cumulative-layout-shift": mk(0.01), "speed-index": mk(2600),
                   "bootup-time": {"details": {"items": [
                       {"url": "https://descretiq.online/static/js/app.min.js?v=1", "total": site_ms},
                       {"url": "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js", "total": ads_ms},
                       {"url": "https://www.googletagmanager.com/gtag/js?id=G-X", "total": ga_ms}]}}}},
        "loadingExperience": {"overall_category": field} if field else {}}


def test_parse_result_extracts_scores_metrics_and_hosts():
    r = psi.parse_result(fake_psi(63, 900, 4200, 100, 3000, 700))
    assert r["scores"] == {"performance": 63, "accessibility": 100, "best-practices": 100, "seo": 100}
    assert r["metrics"]["LCP"] == 4.2 and r["metrics"]["TBT"] == 900 and r["metrics"]["CLS"] == 0.01
    assert r["script_ms_by_host"]["pagead2.googlesyndication.com"] == 3000


def test_median_beats_a_single_noisy_run():
    runs = [psi.parse_result(fake_psi(p, t, 2500, 100, a, 500)) for p, t, a in [(63, 900, 3000), (75, 300, 1200), (74, 320, 1300)]]
    s = psi.summarise(runs)
    assert s["scores"]["performance"]["median"] == 74 and s["scores"]["performance"]["all"] == [63, 75, 74]
    assert s["metrics"]["TBT"] == 320
    assert s["script_ms_by_host"]["pagead2.googlesyndication.com"] == 1300


def test_third_party_share_separates_your_code_from_google_scripts():
    s = psi.summarise([psi.parse_result(fake_psi(70, 300, 2500, 200, 600, 200))])      # 200 yours of 1000 total
    assert s["script_first_party_ms"] == 200 and s["script_total_ms"] == 1000 and s["third_party_share"] == pytest.approx(0.8)


def test_psi_main_prints_a_report(monkeypatch, capsys):
    data = iter([fake_psi(63, 900, 4200, 100, 3000, 700), fake_psi(75, 300, 2400, 100, 1200, 500), fake_psi(74, 320, 2500, 100, 1300, 500)])
    monkeypatch.setattr(psi, "fetch", lambda *a, **k: next(data))
    psi.main(["https://descretiq.online/", "--runs", "3"])
    out = capsys.readouterr().out
    assert "performance: 74 [63, 75, 74]" in out and "third party" in out and "pagead2.googlesyndication.com" in out
    assert "none yet" in out


def test_psi_reports_field_data_when_google_has_it(monkeypatch, capsys):
    monkeypatch.setattr(psi, "fetch", lambda *a, **k: fake_psi(80, 100, 2000, 100, 100, 100, field="FAST"))
    psi.main(["--runs", "1"])
    assert "FAST" in capsys.readouterr().out


# ------------------------------------------------------------------ check_deploy.py
def good_site(host="descretiq.online"):
    base = f"https://{host}"
    static = {"cache-control": "public, max-age=31536000, immutable", "content-encoding": "br", "server": "Vercel", "x-vercel-cache": "HIT"}
    pages = {
        "/": Resp(200, {"content-encoding": "br", "x-content-type-options": "nosniff"}, HOME_HTML.encode()),
        "/static/css/app.min.css?v=0123456789": Resp(200, dict(static)),
        "/static/js/app.min.js?v=0123456789": Resp(200, dict(static)),
        "/static/fonts/inter-latin.abc12345.woff2": Resp(200, {"cache-control": "public, max-age=31536000, immutable"}),
        "/sitemap.xml": Resp(200, {"content-type": "application/xml; charset=utf-8"}, b"<urlset/>"),
        "/robots.txt": Resp(200, {}, b"Sitemap: https://descretiq.online/sitemap.xml"),
        "/ads.txt": Resp(200, {}, b"google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0"),
        "/guides/": Resp(301, {"location": f"{base}/guides"}),
    }
    for p in ("/transitive-closure-calculator", "/predicate-logic-translator", "/boolean-algebra"):
        pages[p] = Resp(200, {}, f'<link rel="canonical" href="https://{host}{p}">'.encode())

    def fetch(url, headers=None):
        if url == f"http://{host}/":
            return Resp(301, {"location": f"https://{host}/"})
        if url == f"https://www.{host}/":
            return Resp(308, {"location": f"https://{host}/"})
        path = url.replace(base, "")
        if path == "/" and (headers or {}).get("Accept-Encoding") == "gzip":
            return Resp(200, {"content-encoding": "gzip"}, HOME_HTML.encode())
        return pages.get(path, Resp(404))
    return fetch


def outcome(fetch, **kw):
    return {name: ok for name, ok, _ in Checker(fetch, "https://descretiq.online", **kw).run() if not name.startswith("   info")}


def test_a_healthy_deployment_passes_every_check():
    res = outcome(good_site())
    assert res and all(res.values()), [n for n, ok in res.items() if not ok]


def test_detects_static_files_that_are_not_cached_for_a_year():
    site = good_site()
    def bad(url, headers=None):
        r = site(url, headers)
        if url.endswith("app.min.css?v=0123456789"):
            return Resp(200, {"cache-control": "public, max-age=0, must-revalidate", "content-encoding": "br"})
        return r
    res = outcome(bad)
    assert not res["stylesheet: 200 with a one-year immutable cache"] and res["script: 200 with a one-year immutable cache"]


def test_detects_missing_https_redirect_and_redirect_chains():
    site = good_site()
    def bad(url, headers=None):
        if url == "http://descretiq.online/":
            return Resp(200)                          # http is served instead of redirected
        if url == "https://www.descretiq.online/":
            return Resp(301, {"location": "https://www.descretiq.online/home"})     # a chain, not the apex
        return site(url, headers)
    res = outcome(bad)
    assert not res["http -> https in one 301"] and not res["www -> apex in one redirect"]


def test_detects_soft_404_and_missing_ads_txt():
    site = good_site()
    def bad(url, headers=None):
        if "should-not-exist" in url:
            return Resp(200)                          # soft 404
        if url.endswith("/ads.txt"):
            return Resp(200, {}, b"")
        return site(url, headers)
    res = outcome(bad)
    assert not res["unknown pages return a real 404"] and not res["ads.txt returns your publisher line"]


def test_preview_mode_skips_domain_only_checks():
    names = set(outcome(good_site(), preview=True))
    assert "http -> https in one 301" not in names and "www -> apex in one redirect" not in names
    assert "stylesheet: 200 with a one-year immutable cache" in names
