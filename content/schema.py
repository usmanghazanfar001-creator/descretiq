"""
Build schema.org JSON-LD as plain Python dicts. Templates serialise them with
Flask's |tojson filter (which escapes <, > and & safely), so there is no
hand-written JSON and no HTML-entity leakage into structured data.
"""
import os

from .faqs import FAQS
from .seo import SITE_NAME


def _org(base):
    return {
        "@type": "Organization",
        "@id": f"{base}/#organization",
        "name": SITE_NAME,
        "url": f"{base}/",
        "logo": {"@type": "ImageObject", "url": f"{base}/static/img/favicon-512.png",
                 "width": 512, "height": 512},
    }


_OG_DIR = os.path.join(os.path.dirname(__file__), "..", "static", "img", "og")
_OG_CARDS = None


def og_image_url(base, key):
    """Per-page social card (static/img/og/<key>.png, built by scripts/build_og_images.py) or the site default."""
    global _OG_CARDS
    if _OG_CARDS is None:
        try:
            _OG_CARDS = {f[:-4] for f in os.listdir(_OG_DIR) if f.endswith(".png")}
        except OSError:
            _OG_CARDS = set()
    return f"{base}/static/img/og/{key}.png" if key in _OG_CARDS else f"{base}/static/img/og-default.png"


def _website(base, description):
    return {
        "@type": "WebSite",
        "@id": f"{base}/#website",
        "url": f"{base}/",
        "name": SITE_NAME,
        "description": description,
        "inLanguage": "en",
        "publisher": {"@id": f"{base}/#organization"},
    }


def _breadcrumb(base, url, crumb, parent=None):
    items = [("Home", f"{base}/")]
    if parent:
        items.append((parent[0], f"{base}{parent[1]}"))
    items.append((crumb, url))
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)],
    }


def build_jsonld(key, data, is_tool, base, url):
    """Return a list of JSON-LD objects for the page identified by `key`."""
    if key == "home":
        return [_org(base), _website(base, data["desc"])]

    graph = []
    if is_tool:
        graph.append({
            "@type": "WebApplication",
            "@id": f"{url}#app",
            "name": data["h1"],
            "url": url,
            "description": data["desc"],
            "applicationCategory": "EducationalApplication",
            "operatingSystem": "Any (web browser)",
            "browserRequirements": "Requires JavaScript",
            "isAccessibleForFree": True,
            "inLanguage": "en",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "publisher": {"@id": f"{base}/#organization"},
        })
        faqs = FAQS.get(key, [])
        if faqs:
            graph.append({
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faqs
                ],
            })
    elif data.get("kind") == "article":
        graph.append({
            "@type": "Article", "@id": f"{url}#article", "headline": data["h1"], "description": data["desc"],
            "url": url, "mainEntityOfPage": url, "inLanguage": "en",
            "datePublished": data["published"], "dateModified": data["updated"],
            "image": og_image_url(base, key),
            "author": {"@id": f"{base}/#organization"}, "publisher": {"@id": f"{base}/#organization"},
        })
    else:
        graph.append({"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
                      "name": data["title"], "description": data["desc"],
                      "isPartOf": {"@id": f"{base}/#website"}, "inLanguage": "en"})
    graph.append(_breadcrumb(base, url, data["crumb"], data.get("parent")))
    return graph
