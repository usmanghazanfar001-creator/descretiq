import os, re, sys
import app as A

BASE = "https://descretiq.online"


def test_key_file_is_served_as_plain_text():
    c = A.app.test_client()
    r = c.get(f"/{A.INDEXNOW_KEY}.txt", base_url=BASE, headers={"X-Forwarded-Proto": "https"})
    assert r.status_code == 200 and r.mimetype == "text/plain" and r.get_data(as_text=True) == A.INDEXNOW_KEY
    assert re.fullmatch(r"[0-9a-f]{32}", A.INDEXNOW_KEY)


def test_payload_covers_the_whole_sitemap():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
    import indexnow
    p = indexnow.build_payload()
    assert p["host"] == "descretiq.online" and p["keyLocation"] == f"{BASE}/{A.INDEXNOW_KEY}.txt"
    assert all(u.startswith(BASE) for u in p["urlList"]) and len(p["urlList"]) == len(set(p["urlList"]))
    for must in ["/predicate-logic-translator", "/how-to-find-a-recurrence-relation", "/boolean-algebra"]:
        assert BASE + must in p["urlList"]
    assert 20 <= len(p["urlList"]) <= 10000
