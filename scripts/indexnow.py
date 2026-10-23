"""
Tell IndexNow search engines (Bing, Yandex, Seznam, Naver and the AI assistants that use their indexes) that your pages
exist or changed. Run it after each deploy:

    python scripts/indexnow.py            # submits every URL in the sitemap
    python scripts/indexnow.py --dry-run  # only prints what it would send

Google does not support IndexNow; for Google use Search Console (sitemap + URL Inspection -> Request indexing).
The key file is served automatically at https://descretiq.online/<key>.txt (see app.py).
"""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("CANONICAL_DOMAIN", "https://descretiq.online")

ENDPOINT = "https://api.indexnow.org/indexnow"


def build_payload():
    import app as A
    base = A.app.config["CANONICAL_DOMAIN"]
    xml = A.app.test_client().get("/sitemap.xml", base_url=base, headers={"X-Forwarded-Proto": "https"}).get_data(as_text=True)
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    host = A.app.config["CANONICAL_HOST"]
    return {"host": host, "key": A.INDEXNOW_KEY, "keyLocation": f"{base}/{A.INDEXNOW_KEY}.txt", "urlList": urls}


def main():
    payload = build_payload()
    print(f"{len(payload['urlList'])} URLs for {payload['host']} (key file: {payload['keyLocation']})")
    if "--dry-run" in sys.argv:
        print("\n".join(payload["urlList"]))
        return
    req = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print("IndexNow response:", r.status, "(200/202 = accepted)")


if __name__ == "__main__":
    main()
