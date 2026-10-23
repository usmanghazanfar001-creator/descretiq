"""
English -> predicate logic translator (rule based, deliberately limited).

It recognises a fixed set of sentence patterns, builds a small formula tree (AST), and renders it as Unicode and
ASCII. Sentences outside those patterns are rejected with a clear message and the list of supported patterns:
it never guesses. Because the result is an AST, the logical equivalences shown to the user ("No A are B" is
the same as "not (some A is B)", and so on) are checked exhaustively over small finite models in
tests/test_translator.py.

Formula tree nodes (tuples):
    ("forall", var, body)   ("exists", var, body)   ("exists1", var, body)
    ("imp", a, b)  ("and", a, b)  ("or", a, b)  ("not", a)
    ("pred", Name, (var, ...))
"""
import itertools
import re


class TranslateError(Exception):
    pass


# --------------------------------------------------------------------------- rendering
_SYM = {"forall": ("∀", "forall "), "exists": ("∃", "exists "), "exists1": ("∃!", "exists! ")}
_OP = {"imp": (" → ", " -> "), "and": (" ∧ ", " & "), "or": (" ∨ ", " | ")}


def render(node, unicode=True):
    u = 0 if unicode else 1

    def r(n, left_operand=False):
        t = n[0]
        if t == "pred":
            return f"{n[1]}({', '.join(n[2])})"
        if t == "not":
            c = n[1]
            inner = r(c)
            return ("¬" if unicode else "~") + (f"({inner})" if c[0] in _OP else inner)
        if t in _OP:
            def side(c):
                s = r(c, left_operand=True) if c is n[1] else r(c)
                return f"({s})" if c[0] in _OP else s
            return side(n[1]) + _OP[t][u] + side(n[2])
        # quantifier: scope runs to the right, so wrap it only when it is a left operand
        body = n[2]
        b = r(body)
        b = f"({b})" if body[0] in _OP else b
        text = f"{_SYM[t][u]}{n[1]} {b}"
        return f"({text})" if left_operand else text

    return r(node)


# --------------------------------------------------------------------------- evaluation (used by the tests)
def evaluate(node, domain, interp, env=None):
    """Truth value of `node` in a finite model. interp maps predicate name -> set of tuples."""
    env = env or {}
    t = node[0]
    if t == "pred":
        return tuple(env[v] for v in node[2]) in interp[node[1]]
    if t == "not":
        return not evaluate(node[1], domain, interp, env)
    if t == "and":
        return evaluate(node[1], domain, interp, env) and evaluate(node[2], domain, interp, env)
    if t == "or":
        return evaluate(node[1], domain, interp, env) or evaluate(node[2], domain, interp, env)
    if t == "imp":
        return (not evaluate(node[1], domain, interp, env)) or evaluate(node[2], domain, interp, env)
    vals = [evaluate(node[2], domain, interp, {**env, node[1]: d}) for d in domain]
    if t == "forall":
        return all(vals)
    if t == "exists":
        return any(vals)
    if t == "exists1":
        return sum(vals) == 1
    raise ValueError(t)


def predicates_of(node):
    """{name: arity} for every predicate in the tree."""
    out = {}

    def walk(n):
        if n[0] == "pred":
            out[n[1]] = len(n[2])
        else:
            for c in n[1:]:
                if isinstance(c, tuple):
                    walk(c)
    walk(node)
    return out


# --------------------------------------------------------------------------- words -> predicate names
_IRREG = {"children": "child", "men": "man", "women": "woman", "people": "person", "mice": "mouse",
          "geese": "goose", "feet": "foot", "teeth": "tooth", "lives": "life", "wolves": "wolf", "leaves": "leaf",
          "knives": "knife", "criteria": "criterion", "data": "datum"}
_VERB_IRREG = {"has": "have", "does": "do", "goes": "go", "is": "be"}
_ARTICLES = {"a", "an", "the"}
_QUANT_WORDS = {"every", "each", "all", "some", "any", "no", "one", "a", "an", "least", "exactly"}


def _guard(tokens, what):
    if len(tokens) > 3:
        raise TranslateError(f"The {what} is too long to translate reliably. Try a shorter sentence.")
    if any(t in _QUANT_WORDS for t in tokens):
        raise TranslateError("This sentence needs a second quantifier in a form the translator does not support. "
                             "Supported two-quantifier forms are “Every A (verb) some B” and “Some A (verb) every B”.")


def singular(w):
    if w in _IRREG:
        return _IRREG[w]
    if len(w) > 3 and w.endswith("ies"):
        return w[:-3] + "y"
    if re.search(r"(ses|xes|zes|ches|shes)$", w) and len(w) > 4:
        return w[:-2]
    if w.endswith("s") and not re.search(r"(ss|us|is)$", w) and len(w) > 2:
        return w[:-1]
    return w


def verb_base(w):
    if w in _VERB_IRREG:
        return _VERB_IRREG[w]
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if re.search(r"(ses|xes|zes|ches|shes)$", w):
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def _camel(tokens):
    return "".join(t.capitalize() for t in tokens)


class _Ctx:
    """Collects the predicate meanings so the answer can explain them."""

    def __init__(self):
        self.meaning = {}          # name -> English meaning with variable placeholders

    def note(self, name, text):
        self.meaning.setdefault(name, text)


def _noun_pred(phrase, var, ctx):
    toks = [t for t in phrase.split() if t not in _ARTICLES]
    if not toks:
        raise TranslateError("A noun is missing.")
    toks = toks[:-1] + [singular(toks[-1])]
    name = _camel(toks)
    ctx.note(name, f"{var} is a {' '.join(toks)}")
    return ("pred", name, (var,))


def _property_pred(phrase, var, ctx, plural_copula):
    """Predicate for the part after 'is/are': a noun (with article or plural) or an adjective."""
    toks = phrase.split()
    had_article = bool(toks) and toks[0] in _ARTICLES
    toks = [t for t in toks if t not in _ARTICLES]
    if not toks:
        raise TranslateError("A property is missing after 'is/are'.")
    _guard(toks, "property")
    noun_like = had_article or (plural_copula and singular(toks[-1]) != toks[-1])   # 'mammals', 'people', 'children' ...
    if noun_like:
        toks = toks[:-1] + [singular(toks[-1])]
    name = _camel(toks)
    ctx.note(name, f"{var} is {'a ' if noun_like else ''}{' '.join(toks)}")
    return ("pred", name, (var,))


def _verb_pred(tokens, var, ctx):
    """Predicate for an intransitive verb phrase such as 'barks' or 'can fly'; returns (node, negated?)."""
    toks = list(tokens)
    negated = False
    joined = " ".join(toks)
    m = re.match(r"^(?:do not|does not|don't|doesn't) (.+)$", joined)
    if m:
        negated, toks = True, m.group(1).split()
    elif toks[:1] in (["cannot"], ["can't"]):
        negated, toks = True, ["can"] + toks[1:]
    elif toks[:2] == ["can", "not"]:
        negated, toks = True, ["can"] + toks[2:]
    if not toks:
        raise TranslateError("A verb is missing.")
    _guard(toks, "verb phrase")
    if toks[0] in {"can", "must", "will", "should", "may"}:
        parts = [toks[0]] + [verb_base(t) for t in toks[1:2]] + toks[2:]
    else:
        parts = [verb_base(toks[0])] + toks[1:]
    name = _camel(parts)
    ctx.note(name, f"{var} {' '.join(parts)}" if parts[0] in {"can", "must", "will", "should", "may"} else f"{var} {' '.join([toks[0]] + toks[1:])}")
    return ("pred", name, (var,)), negated


# --------------------------------------------------------------------------- sentence handling
_UNIV = r"(?:all|every|each|any)"
_EXIST = r"(?:some|at least one)"


def _normalise(text):
    s = text.strip().lower()
    s = re.sub(r"[.!?]+$", "", s)
    s = s.replace("’", "'")
    s = re.sub(r"\b(isn't)\b", "is not", s)
    s = re.sub(r"\b(aren't)\b", "are not", s)
    s = re.sub(r"\s+", " ", s)
    return s


def _predicate_phrase(phrase, var, ctx, plural_copula, copula):
    """Convert the predicate part (after the subject) to a formula over `var`.
    Supports 'not', and a single 'and' / 'or'."""
    phrase = phrase.strip()
    if " and " in phrase and " or " in phrase:
        raise TranslateError("Please use either 'and' or 'or' in one sentence, not both.")
    op = "and" if " and " in phrase else "or" if " or " in phrase else None
    parts = re.split(r"\s+(?:and|or)\s+", phrase) if op else [phrase]
    if len(parts) > 2:
        raise TranslateError("Only two properties can be joined with 'and' or 'or'.")
    nodes = []
    for part in parts:
        neg = False
        if part.startswith("not "):
            neg, part = True, part[4:]
        if copula:
            node = _property_pred(part, var, ctx, plural_copula)
        else:
            node, vneg = _verb_pred(part.split(), var, ctx)
            neg = neg or vneg
        nodes.append(("not", node) if neg else node)
    return nodes[0] if len(nodes) == 1 else (op, nodes[0], nodes[1])


def _subject_pred(phrase, var, ctx):
    toks = phrase.split()
    if not toks or len(toks) > 3:
        raise TranslateError("The subject (the group you are talking about) should be one to three words, e.g. 'dogs' or 'red cars'.")
    return _noun_pred(phrase, var, ctx)


def _quant(kind, var, subject, rest):
    """Universal pairs with 'implies', existential with 'and'."""
    if kind == "forall":
        return ("forall", var, ("imp", subject, rest))
    return ("exists", var, ("and", subject, rest))


PATTERNS = [
    # (name, example sentence, short description)
    ("All A are B", "All dogs are mammals", "∀x (A(x) → B(x))"),
    ("Some A are B", "Some cats are black", "∃x (A(x) ∧ B(x))"),
    ("No A are B", "No student is lazy", "∀x (A(x) → ¬B(x))"),
    ("Not all A are B", "Not all birds can fly", "¬∀x (A(x) → B(x))"),
    ("Exactly one A is B", "Exactly one prime is even", "∃!x (A(x) ∧ B(x))"),
    ("There is an A that is B", "There exists a student who is not lazy", "∃x (A(x) ∧ B(x))"),
    ("Every A (verb) some B", "Every student has a mentor", "∀x (A(x) → ∃y (B(y) ∧ R(x, y)))"),
    ("Some A (verb) every B", "Some student likes every course", "∃x (A(x) ∧ ∀y (B(y) → R(x, y)))"),
    ("All / some A (verb)", "Every dog barks", "∀x (A(x) → V(x))"),
]


def translate(sentence):
    """Return a dict describing the translation, or raise TranslateError."""
    if not sentence or not sentence.strip():
        raise TranslateError("Type a sentence to translate.")
    if len(sentence) > 200:
        raise TranslateError("Please keep the sentence under 200 characters.")
    s = _normalise(sentence)
    ctx = _Ctx()
    x, y = "x", "y"
    steps, equivalents = [], []
    pattern = None

    # ---- exactly one
    m = re.match(rf"^exactly one (.+?) (is|are) (.+)$", s)
    if m:
        A = _subject_pred(m.group(1), x, ctx)
        B = _predicate_phrase(m.group(3), x, ctx, False, True)
        ast = ("exists1", x, ("and", A, B))
        pattern = "Exactly one A is B"
        steps.append("“Exactly one” is the unique existential quantifier ∃!, which says there is one and only one such x.")
        steps.append("The two properties are joined with ∧, because both must hold for the same x.")
        ax = ("and", A, B)
        ay = _swap(ax, x, y)
        equivalents.append(("Written out with ∃ and ∀",
                            ("exists", x, ("and", ax, ("forall", y, ("imp", ay, ("pred", "Eq", (y, x))))))))
        return _result(ast, pattern, ctx, steps, equivalents)

    # ---- not all
    m = re.match(rf"^not {_UNIV} (.+?) (is|are) (.+)$", s) or re.match(rf"^not {_UNIV} (.+?) (can .+|[a-z]+s?)$", s)
    if m and not re.match(rf"^not {_UNIV} (.+?) (is|are) not ", s):
        copula = len(m.groups()) == 3
        A = _subject_pred(m.group(1), x, ctx)
        B = (_predicate_phrase(m.group(3), x, ctx, m.group(2) == "are", True) if copula
             else _predicate_phrase(m.group(2), x, ctx, False, False))
        inner = ("forall", x, ("imp", A, B))
        ast = ("not", inner)
        pattern = "Not all A are B"
        steps.append("“All A are B” is ∀x (A(x) → B(x)); “not all” puts a negation ¬ in front of the whole statement.")
        equivalents.append(("Push the negation inside (some A is not B)", ("exists", x, ("and", A, ("not", B)))))
        return _result(ast, pattern, ctx, steps, equivalents)

    # ---- no A is B
    m = re.match(r"^no (.+?) (is|are) (.+)$", s)
    if m:
        A = _subject_pred(m.group(1), x, ctx)
        B = _predicate_phrase(m.group(3), x, ctx, m.group(2) == "are", True)
        ast = ("forall", x, ("imp", A, ("not", B)))
        pattern = "No A are B"
        steps.append("“No” means every A fails to be B: ∀ with a negated property.")
        equivalents.append(("As a negated existential (there is no A that is B)", ("not", ("exists", x, ("and", A, B)))))
        return _result(ast, pattern, ctx, steps, equivalents)

    # ---- there exists / there is
    m = re.match(r"^there (?:is|are|exists|exist)(?: at least one| some| an| a)? (.+?) (?:that|who|which|such that it) (?:is|are) (.+)$", s)
    if m:
        A = _subject_pred(m.group(1), x, ctx)
        B = _predicate_phrase(m.group(2), x, ctx, False, True)
        ast = ("exists", x, ("and", A, B))
        pattern = "There is an A that is B"
        steps.append("“There is / there exists” is the existential quantifier ∃.")
        steps.append("Both properties must hold for the same x, so they are joined with ∧ (not →).")
        return _result(ast, pattern, ctx, steps, equivalents)

    # ---- copula: all / some  A is|are B
    m = re.match(rf"^({_UNIV}|{_EXIST}) (.+?) (is|are) (.+)$", s)
    if m:
        kind = "forall" if re.match(_UNIV, m.group(1)) else "exists"
        A = _subject_pred(m.group(2), x, ctx)
        B = _predicate_phrase(m.group(4), x, ctx, m.group(3) == "are", True)
        ast = _quant(kind, x, A, B)
        pattern = "All A are B" if kind == "forall" else "Some A are B"
        _quantifier_steps(kind, m.group(1), steps)
        return _result(ast, pattern, ctx, steps, equivalents)

    # ---- two quantifiers with a verb: Q1 A verb Q2 B
    m = re.match(rf"^({_UNIV}|{_EXIST}) (.+?) ([a-z]+) ({_UNIV}|{_EXIST}|an|a|one) (.+)$", s)
    if m and m.group(3) not in {"is", "are", "can", "must", "will", "should", "may"}:
        k1 = "forall" if re.match(_UNIV, m.group(1)) else "exists"
        k2 = "forall" if re.match(_UNIV, m.group(4)) else "exists"
        A = _subject_pred(m.group(2), x, ctx)
        B = _noun_pred(m.group(5), y, ctx)
        verb = verb_base(m.group(3))
        rel = _camel([verb])
        ctx.note(rel, f"{x} {m.group(3)} {y}")
        inner = _quant(k2, y, B, ("pred", rel, (x, y)))
        ast = _quant(k1, x, A, inner)
        pattern = ("Every A (verb) some B" if (k1, k2) == ("forall", "exists")
                   else "Some A (verb) every B" if (k1, k2) == ("exists", "forall") else "Two quantifiers")
        steps.append(f"Two quantifiers, in the order the sentence states them: {_sym(k1)} for “{m.group(1)}”, then {_sym(k2)} for “{m.group(4)}”. Their order matters.")
        steps.append("The verb becomes a two-place predicate " + rel + "(x, y); each quantifier gets its own variable.")
        return _result(ast, pattern, ctx, steps, equivalents)

    # ---- intransitive verb: Q A verb-phrase
    m = re.match(rf"^({_UNIV}|{_EXIST}|no) ([a-z]+) (.+)$", s)
    if m:
        quant = m.group(1)
        A = _subject_pred(m.group(2), x, ctx)
        B = _predicate_phrase(m.group(3), x, ctx, False, False)
        if quant == "no":
            ast = ("forall", x, ("imp", A, ("not", B)))
            pattern = "No A are B"
            steps.append("“No” means every A fails to do this: ∀ with a negated property.")
            equivalents.append(("As a negated existential", ("not", ("exists", x, ("and", A, B)))))
        else:
            kind = "forall" if re.match(_UNIV, quant) else "exists"
            ast = _quant(kind, x, A, B)
            pattern = "All / some A (verb)"
            _quantifier_steps(kind, quant, steps)
        return _result(ast, pattern, ctx, steps, equivalents)

    raise TranslateError("This sentence is not one of the patterns the translator understands.")


def _sym(kind):
    return "∀" if kind == "forall" else "∃"


def _quantifier_steps(kind, word, steps):
    if kind == "forall":
        steps.append(f"“{word}” signals the universal quantifier ∀.")
        steps.append("A universal statement pairs the groups with → (if x is an A, then x is a B). Using ∧ here would wrongly claim everything is an A.")
    else:
        steps.append(f"“{word}” signals the existential quantifier ∃.")
        steps.append("An existential statement pairs the groups with ∧ (there is an x that is both A and B). Using → here would be true whenever anything is not an A.")


def _swap(node, old, new):
    if node[0] == "pred":
        return ("pred", node[1], tuple(new if v == old else v for v in node[2]))
    return tuple(_swap(c, old, new) if isinstance(c, tuple) else c for c in node)


# --------------------------------------------------------------------------- explanation
def _say(node, ctx):
    """Plain-English reading of a formula tree."""
    t = node[0]
    if t == "pred":
        return ctx.meaning.get(node[1], f"{node[1]}({', '.join(node[2])})")
    if t == "not":
        return "it is not the case that " + _say(node[1], ctx)
    if t == "and":
        return f"{_say(node[1], ctx)} and {_say(node[2], ctx)}"
    if t == "or":
        return f"{_say(node[1], ctx)} or {_say(node[2], ctx)}"
    if t == "imp":
        return f"if {_say(node[1], ctx)}, then {_say(node[2], ctx)}"
    body = _say(node[2], ctx)
    if t == "forall":
        return f"for every {node[1]}: {body}"
    if t == "exists":
        return f"there is some {node[1]} such that {body}"
    return f"there is exactly one {node[1]} such that {body}"


def _result(ast, pattern, ctx, steps, equivalents):
    # Predicate meanings use the variable they were created with; show them in standard x / y form.
    preds = []
    for name, arity in predicates_of(ast).items():
        args = ", ".join(["x", "y"][:arity]) if arity != 1 else "x"
        preds.append({"symbol": f"{name}({args})", "meaning": ctx.meaning.get(name, name)})
    return {
        "pattern": pattern,
        "formula": render(ast),
        "ascii": render(ast, unicode=False),
        "reading": (lambda t: t[0].upper() + t[1:] + ".")(_say(ast, ctx)),
        "predicates": preds,
        "steps": steps,
        "equivalents": [{"label": l, "formula": render(f).replace("Eq(y, x)", "y = x")} for l, f in equivalents],
        "equivalent_asts": [f for _, f in equivalents],
        "ast": ast,
    }


def public(result):
    """JSON-safe copy (drops the AST)."""
    return {k: v for k, v in result.items() if k not in ("ast", "equivalent_asts")}


def all_models(domain_size, preds):
    """Every interpretation of the given predicates over a domain of the given size (for exhaustive tests)."""
    domain = list(range(domain_size))
    slots = []
    for name, arity in preds.items():
        for tup in itertools.product(domain, repeat=arity):
            slots.append((name, tup))
    for bits in itertools.product([False, True], repeat=len(slots)):
        interp = {n: set() for n in preds}
        for (name, tup), b in zip(slots, bits):
            if b:
                interp[name].add(tup)
        yield domain, interp
