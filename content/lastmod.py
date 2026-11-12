"""
Honest per-page <lastmod> for the sitemap.

content/lastmod.json stores, for every public page, a fingerprint of the content that page is built from and the date
that fingerprint last changed. Search engines discount <lastmod> on sites where every page claims the same recent date,
so the date only moves when the page's own content does.

After editing page content run:   python scripts/update_lastmod.py
(tests/test_seo_extras.py fails if the file is stale, so the date cannot be forgotten.)
"""
import hashlib
import json
import os

PATH = os.path.join(os.path.dirname(__file__), "lastmod.json")
FALLBACK = "2026-10-21"          # used only for a page that has no record yet


def fingerprint(key):
    """Short hash of everything that determines what page `key` says."""
    from content.articles import ARTICLES
    from content.faqs import FAQS
    from content import GUIDES
    from content.glossary import GLOSSARY
    from content.seo import EXTRA_TOOLS, PAGES, TOOLS
    parts = [src[key] for src in (TOOLS, EXTRA_TOOLS, ARTICLES, PAGES) if key in src]
    parts += [GUIDES.get(key), FAQS.get(key)]
    if key in ("home", "guides", "learning-path"):        # index pages whose visible content is the list of other pages
        from routes.main import MODULES
        parts.append([m["slug"] for m in MODULES])
    if key in ("home", "guides"):                         # ...and these two also list the guides and extra tools
        parts += [list(ARTICLES), list(EXTRA_TOOLS)]
    if key == "learning-path":
        from routes.pages import LEARNING_PATH
        parts.append(LEARNING_PATH)
    if key == "glossary":
        parts.append(GLOSSARY)
    if key in ("home", "solve"):                           # pages whose visible content lives in their template
        try:
            with open(os.path.join(os.path.dirname(__file__), "..", "templates", f"{key}.html"), encoding="utf-8") as fh:
                parts.append(fh.read())
        except OSError:
            pass
    blob = json.dumps(parts, sort_keys=True, default=str, ensure_ascii=False)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def load():
    try:
        with open(PATH, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


_cache = {}


def lastmod_for(key):
    if not _cache:
        _cache.update(load())
    return _cache.get(key, {}).get("date", FALLBACK)
