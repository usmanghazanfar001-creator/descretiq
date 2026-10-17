"""
Build schema.org JSON-LD as plain Python dicts. Templates serialise them with
Flask's |tojson filter (which escapes <, > and & safely), so there is no
hand-written JSON and no HTML-entity leakage into structured data.
"""
from .faqs import FAQS
from .seo import TOOLS, PAGES, SITE_NAME


def _org(base):
    return {
        "@type": "Organization",
        "@id": f"{base}/#organization",
        "name": SITE_NAME,
        "url": f"{base}/",
        "logo": {"@type": "ImageObject", "url": f"{base}/static/img/favicon-512.png",
                 "width": 512, "height": 512},
    }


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


def _breadcrumb(base, url, crumb):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{base}/"},
            {"@type": "ListItem", "position": 2, "name": crumb, "item": url},
        ],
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
    else:
        graph.append({"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
                      "name": data["title"], "description": data["desc"],
                      "isPartOf": {"@id": f"{base}/#website"}, "inLanguage": "en"})
    graph.append(_breadcrumb(base, url, data["crumb"]))
    return graph
