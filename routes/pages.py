"""
Informational pages: About, Contact, Editorial & Accuracy Policy, Glossary,
Learning Path.

These exist for readers first (who runs this site, how accurate is it, how do I
learn the topics in a sensible order) and also satisfy the transparency
expectations of ad programs such as Google AdSense: a clear publisher identity,
a working contact route, and an explanation of how the content is produced.
"""
import re
from flask import Blueprint, render_template
from content.glossary import GLOSSARY
from content.articles import ARTICLES
from content.seo import EXTRA_TOOLS

pages_bp = Blueprint("pages", __name__)

LEARNING_PATH = [
    {"stage": "Stage 1: Reasoning and proof",
     "why": "Everything else depends on reading statements precisely and justifying them. Start here even if it feels abstract.",
     "slugs": ["propositional-logic", "predicate-logic", "proofs", "set-theory"]},
    {"stage": "Stage 2: Functions, relations and counting",
     "why": "These build the vocabulary of mappings and structure, and teach you how to count possibilities without listing them.",
     "slugs": ["functions", "relations", "counting", "number-theory"]},
    {"stage": "Stage 3: Graphs and matrices",
     "why": "Graphs model networks and dependencies; matrices let you compute with them. Trees are the most heavily used special case.",
     "slugs": ["graph-theory", "trees", "graph-algorithms", "matrices"]},
    {"stage": "Stage 4: Logic in hardware and computation",
     "why": "Here the earlier ideas become circuits, machines and measures of efficiency.",
     "slugs": ["boolean-algebra", "logic-circuits", "automata", "algorithms-complexity"]},
    {"stage": "Stage 5: Sequences, chance and structure",
     "why": "These topics combine the earlier tools and are easiest once you are comfortable with proofs, counting and modular arithmetic.",
     "slugs": ["recurrence-relations", "probability", "algebraic-structures", "coding-theory"]},
]


@pages_bp.route("/about")
def about():
    return render_template("about.html", guide_count=len(ARTICLES))


@pages_bp.route("/contact")
def contact():
    return render_template("contact.html")


@pages_bp.route("/editorial-policy")
def editorial_policy():
    return render_template("editorial_policy.html")


@pages_bp.route("/glossary")
def glossary():
    from routes.main import MODULES
    titles = {m["slug"]: m["title"] for m in MODULES}
    def anchor(term):
        return re.sub(r"[^a-z0-9]+", "-", term.lower().replace("φ", "phi")).strip("-")
    terms = [(t, d, s, anchor(t)) for t, d, s in sorted(GLOSSARY, key=lambda x: x[0].lower())]
    letters = sorted({t[0][0].upper() for t in terms})
    return render_template("glossary.html", terms=terms, titles=titles, letters=letters)


@pages_bp.route("/learning-path")
def learning_path():
    from routes.main import MODULES
    by_slug = {m["slug"]: m for m in MODULES}
    stages = [{**s, "modules": [by_slug[x] for x in s["slugs"]]} for s in LEARNING_PATH]
    return render_template("learning_path.html", stages=stages)


@pages_bp.route("/guides")
def guides():
    return render_template("guides.html", articles=list(ARTICLES.items()), tools=list(EXTRA_TOOLS.items()))


def _article_view(slug):
    def view():
        return render_template("article.html", article=ARTICLES[slug])
    view.__name__ = "article_" + slug.replace("-", "_")
    return view


for _slug in ARTICLES:
    pages_bp.add_url_rule("/" + _slug, endpoint="article_" + _slug.replace("-", "_"), view_func=_article_view(_slug))


@pages_bp.route("/transitive-closure-calculator")
def transitive_closure_calculator():
    return render_template("closure_calculator.html")
