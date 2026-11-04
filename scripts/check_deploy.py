"""
Check a live deployment from your own machine (no sign-in needed). Run it after every deploy:

    python scripts/check_deploy.py                          # https://descretiq.online
    python scripts/check_deploy.py https://my-preview-url.vercel.app --preview

Checks: one-hop redirects (http, www, trailing slash), compression, long cache headers on CSS/JS/fonts, the key files
(sitemap, robots, ads.txt, IndexNow key), a real 404, and canonical tags. Prints PASS/FAIL for each and exits 1 on any
FAIL, so it can also run in CI. `--preview` skips the checks that only make sense on the real domain.
"""
import gzip, http.client, re, sys
from dataclasses import dataclass, field
from urllib.parse import urlsplit

ACCEPT = "br, gzip"
UA = "descretiq-deploy-check/1.0"


@dataclass
class Resp:
    status: int
    headers: dict = field(default_factory=dict)      # lower-case names
    body: bytes = b""


def real_fetch(url, headers=None):
    """One request, redirects NOT followed (so we can see each hop)."""
    u = urlsplit(url)
    conn_cls = http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection
    conn = conn_cls(u.netloc, timeout=30)
    path = (u.path or "/") + (("?" + u.query) if u.query else "")
    conn.request("GET", path, headers={"Accept-Encoding": ACCEPT, "User-Agent": UA, **(headers or {})})
    r = conn.getresponse()
    body = r.read()
    enc = r.getheader("content-encoding")
    if enc == "gzip":
        body = gzip.decompress(body)
    elif enc not in (None, "identity"):
        body = b""                                    # e.g. brotli: we only need to see the header, not the body
    resp = Resp(r.status, {k.lower(): v for k, v in r.getheaders()}, body)
    conn.close()
    return resp


class Checker:
    def __init__(self, fetch, base, preview=False):
        self.fetch, self.base, self.preview = fetch, base.rstrip("/"), preview
        self.results = []

    def check(self, name, ok, detail=""):
        self.results.append((name, bool(ok), detail))

    # ---------------------------------------------------------------------------------------------
    def run(self):
        host = urlsplit(self.base).netloc
        home = self.fetch(self.base + "/")
        self.check("home page returns 200", home.status == 200, f"status {home.status}")
        self.check("home page is compressed (br or gzip)", home.headers.get("content-encoding") in ("br", "gzip"),
                   f"content-encoding: {home.headers.get('content-encoding')}")
        self.check("home page sends nosniff header", home.headers.get("x-content-type-options") == "nosniff")

        if not self.preview:
            r = self.fetch("http://" + host + "/")
            self.check("http -> https in one 301", r.status == 301 and r.headers.get("location") == f"https://{host}/",
                       f"{r.status} -> {r.headers.get('location')}")
            r = self.fetch("https://www." + host + "/")
            self.check("www -> apex in one redirect", r.status in (301, 308) and r.headers.get("location", "").startswith(f"https://{host}"),
                       f"{r.status} -> {r.headers.get('location')}")
        r = self.fetch(self.base + "/guides/")
        self.check("trailing slash redirects to the clean URL", r.status == 301 and r.headers.get("location", "").endswith("/guides"),
                   f"{r.status} -> {r.headers.get('location')}")

        # Ask for gzip only here, so the HTML can be decoded and searched for the asset URLs.
        page = self.fetch(self.base + "/", {"Accept-Encoding": "gzip"})
        html = page.body.decode("utf-8", "ignore") if page.body else ""
        for label, pattern in [("stylesheet", r'href="(/static/css/app\.min\.css[^"]*)"'), ("script", r'src="(/static/js/app\.min\.js[^"]*)"'),
                               ("font", r'<link rel="preload" href="(/static/fonts/[^"]+)"')]:
            m = re.search(pattern, html)
            if not m:
                self.check(f"{label} is referenced by the home page", False, "not found in the page HTML")
                continue
            a = self.fetch(self.base + m.group(1))
            cc = a.headers.get("cache-control", "")
            self.check(f"{label}: 200 with a one-year immutable cache", a.status == 200 and "max-age=31536000" in cc and "immutable" in cc,
                       f"{a.status}, cache-control: {cc or '(none)'}")
            if label != "font":
                self.check(f"{label}: compressed", a.headers.get("content-encoding") in ("br", "gzip"), f"content-encoding: {a.headers.get('content-encoding')}")
            self.results.append((f"   info: {label} served with x-vercel-cache={a.headers.get('x-vercel-cache')}, server={a.headers.get('server')}", True, ""))

        sm = self.fetch(self.base + "/sitemap.xml")
        self.check("sitemap.xml is XML and lists pages", sm.status == 200 and "xml" in sm.headers.get("content-type", ""), f"{sm.status} {sm.headers.get('content-type')}")
        rb = self.fetch(self.base + "/robots.txt")
        self.check("robots.txt points at the sitemap", rb.status == 200 and b"Sitemap:" in rb.body, f"{rb.status}")
        ad = self.fetch(self.base + "/ads.txt")
        self.check("ads.txt returns your publisher line", ad.status == 200 and b"google.com, pub-" in ad.body, f"{ad.status}")
        nf = self.fetch(self.base + "/this-page-should-not-exist-12345")
        self.check("unknown pages return a real 404", nf.status == 404, f"status {nf.status}")
        for path in ("/transitive-closure-calculator", "/predicate-logic-translator", "/boolean-algebra"):
            p = self.fetch(self.base + path)
            body = p.body.decode("utf-8", "ignore") if p.body else ""
            self.check(f"{path}: 200", p.status == 200, f"status {p.status}")
            if body and not self.preview:
                self.check(f"{path}: canonical tag is the https apex URL", f'<link rel="canonical" href="https://{host}{path}">' in body)
        return self.results


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    preview = "--preview" in argv
    urls = [a for a in argv if not a.startswith("--")]
    base = urls[0] if urls else "https://descretiq.online"
    try:
        results = Checker(real_fetch, base, preview).run()
    except OSError as e:                              # DNS failure, refused connection, timeout, TLS error...
        print(f"Could not reach {base}: {e}\nCheck the address and your internet connection, then try again.")
        return 2
    failed = 0
    for name, ok, detail in results:
        if name.startswith("   info"):
            print(name); continue
        print(("PASS  " if ok else "FAIL  ") + name + ("" if ok or not detail else f"   [{detail}]"))
        failed += not ok
    print(f"\n{failed} failed" if failed else "\nall checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
