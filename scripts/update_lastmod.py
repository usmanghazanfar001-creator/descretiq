"""Refresh content/lastmod.json: a page's date changes only when its content fingerprint does.

    python scripts/update_lastmod.py                 # today's date (UTC)
    python scripts/update_lastmod.py --date 2026-11-05
    python scripts/update_lastmod.py --seed 2026-10-21   # first run only: record current content under an older date
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
os.environ.pop("DATABASE_URL", None)

from content import lastmod   # noqa: E402


def public_keys():
    from content.articles import ARTICLES
    from content.seo import EXTRA_TOOLS, PAGES
    from routes.main import MODULES
    keys = set(PAGES) | set(ARTICLES) | set(EXTRA_TOOLS) | {m["slug"] for m in MODULES if not m.get("gated")}
    return sorted(keys)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    ap.add_argument("--seed", help="record every page under this date (use once, on content you did not just change)")
    ap.add_argument("--out", default=lastmod.PATH)
    args = ap.parse_args()
    old = lastmod.load()
    new, changed = {}, []
    for key in public_keys():
        fp = lastmod.fingerprint(key)
        if args.seed:
            new[key] = {"hash": fp, "date": args.seed}
        elif key in old and old[key]["hash"] == fp:
            new[key] = old[key]
        else:
            new[key] = {"hash": fp, "date": args.date}
            changed.append(key)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(new, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    print(f"{len(new)} pages recorded; {len(changed)} changed -> {args.date}" if not args.seed else f"{len(new)} pages seeded at {args.seed}")
    for k in changed:
        print("  updated:", k)


if __name__ == "__main__":
    main()
