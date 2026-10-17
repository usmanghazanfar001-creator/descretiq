"""
Minify static/css/style.css -> style.min.css and static/js/main.js -> main.min.js.

Edit the source files, then run:   python scripts/build_assets.py
Needs:  pip install rcssmin rjsmin
tests/test_seo.py fails if the .min files are out of date, so you cannot
forget to rebuild before deploying.
"""
import os
import rcssmin, rjsmin

ROOT = os.path.join(os.path.dirname(__file__), "..", "static")
JOBS = [("css/style.css", "css/style.min.css", rcssmin.cssmin),
        ("js/main.js", "js/main.min.js", rjsmin.jsmin)]

def build():
    for src, dst, fn in JOBS:
        with open(os.path.join(ROOT, src), encoding="utf-8") as fh:
            out = fn(fh.read())
        with open(os.path.join(ROOT, dst), "w", encoding="utf-8") as fh:
            fh.write(out)
        print(f"{src}: -> {dst} ({len(out)} bytes)")

if __name__ == "__main__":
    build()
