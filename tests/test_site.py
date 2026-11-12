"""Audit the rendered site for AdSense-readiness issues. Run: python tests/test_site.py"""
import os, re, sys, html
os.environ.setdefault("CANONICAL_DOMAIN", "https://descretiq.online")
os.environ.setdefault("ADSENSE_PUBLISHER_ID", "pub-1234567890123456")   # test value, either spelling works
os.environ.setdefault("CONTACT_EMAIL", "hello@descretiq.online")
os.environ.pop("DATABASE_URL", None)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import app as A
from routes.main import MODULES
from content.seo import EXTRA_TOOLS
from content.articles import ARTICLES

c = A.app.test_client(); FAILS = []
def check(cond, msg):
    if not cond: FAILS.append(msg); print("FAIL", msg)
def words(h):
    h = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S)
    return len(html.unescape(re.sub(r"<[^>]+>", " ", h)).split())
def meta(h, n):
    m = re.search(rf'<meta name="{n}" content="([^"]*)"', h); return m.group(1) if m else None

# 1. calculator pages: 200, unique meta description, enough prose, guide present, ads present
descs, titles = {}, {}
for m in MODULES:
    if m.get("gated"): continue
    h = c.get("/" + m["slug"]).get_data(as_text=True)
    check('id="studyGuide"' in h, f'{m["slug"]}: study guide missing')
    check(words(h) >= 850, f'{m["slug"]}: only {words(h)} words')
    d = meta(h, "description"); descs[m["slug"]] = d
    check(d and 60 <= len(d) <= 320, f'{m["slug"]}: description length {len(d or "")}')
    check("index" in (meta(h, "robots") or "") and "noindex" not in meta(h, "robots"), f'{m["slug"]}: should be indexable')
    check("client=ca-pub-1234567890123456" in h, f'{m["slug"]}: AdSense script missing/invalid client id')
    t = re.search(r"<title>(.*?)</title>", h, re.S).group(1).strip(); titles[m["slug"]] = t
check(len(set(descs.values())) == len(descs), "meta descriptions are not unique")
check(len(set(titles.values())) == len(titles), "titles are not unique")

# 2. content/trust pages
for p in ["/", "/about", "/contact", "/editorial-policy", "/glossary", "/learning-path", "/privacy-policy", "/terms-of-service"]:
    r = c.get(p); h = r.get_data(as_text=True)
    check(r.status_code == 200, f"{p}: status {r.status_code}")
    check("example.com" not in h.replace("support@example.com", "") or "example.com" not in h, f"{p}: placeholder example.com visible")
    check(meta(h, "description") not in descs.values(), f"{p}: shares a calculator description")
check("hello@descretiq.online" in c.get("/contact").get_data(as_text=True), "contact email not shown")
check("Third parties may place and read cookies" in c.get("/privacy-policy").get_data(as_text=True), "privacy: third-party ad disclosure")
check("Fabricated" not in c.get("/about").get_data(as_text=True), "about")

# 3. no ads + noindex on utility and error pages
for p in ["/login", "/register", "/nonexistent-page"]:
    h = c.get(p, follow_redirects=True).get_data(as_text=True)
    check("adsbygoogle.js" not in h, f"{p}: ads script present on utility page")
    check("noindex" in (meta(h, "robots") or ""), f"{p}: should be noindex")
check(c.get("/nonexistent-page").status_code == 404, "404 status code")
for p in ["/quiz", "/practice"]:
    h = c.get(p, follow_redirects=True).get_data(as_text=True)
    check("adsbygoogle.js" not in h, f"{p}: ads on gated page")

# 4. sitemap / robots / ads.txt
sm = c.get("/sitemap.xml").get_data(as_text=True)
check("/login" not in sm and "/register" not in sm and "/quiz" not in sm and "/practice" not in sm, "sitemap lists utility/gated URLs")
for p in ["/about", "/contact", "/glossary", "/learning-path", "/editorial-policy"]:
    check(p in sm, f"sitemap missing {p}")
check(sm.count("<url>") == 10 + len(EXTRA_TOOLS) + len(ARTICLES) + sum(1 for m in MODULES if not m.get("gated")), "sitemap URL count")
check("Mediapartners-Google" in c.get("/robots.txt").get_data(as_text=True), "robots: AdSense crawler rule")
check(c.get("/ads.txt").get_data(as_text=True).strip() == "google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0", "ads.txt format")

# 5. ads.txt fallback to the committed file when env var absent (and ca- prefix accepted)
for val in ["ca-pub-1234567890123456"]:
    os.environ["ADSENSE_PUBLISHER_ID"] = val
    import importlib; importlib.reload(A)
    cc = A.app.test_client()
    check("pub-1234567890123456, DIRECT" in cc.get("/ads.txt").get_data(as_text=True) and "ca-pub" not in cc.get("/ads.txt").get_data(as_text=True), "ads.txt must use pub- form even if env has ca-")
    check("client=ca-pub-1234567890123456" in cc.get("/about").get_data(as_text=True) and "client=ca-ca-" not in cc.get("/about").get_data(as_text=True), "script must use ca-pub- once")
os.environ.pop("ADSENSE_PUBLISHER_ID"); importlib.reload(A); cc = A.app.test_client()
txt = cc.get("/ads.txt").get_data(as_text=True)
check("DIRECT" in txt, "ads.txt fallback to file is empty")

print("\nALL SITE CHECKS PASSED" if not FAILS else f"\n{len(FAILS)} FAILED")
sys.exit(1 if FAILS else 0)
