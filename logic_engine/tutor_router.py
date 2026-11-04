"""
Deterministic router for the AI Discrete Math Tutor.

The tutor must never let the language model invent a mathematical
answer when a real calculator already exists for that question. This
module tries, with a set of regex patterns, to recognize a natural
language question as one of a fixed set of known problem types and
extract its parameters. If it succeeds, it calls the *existing,
already-tested* deterministic engine (logic_engine.number_theory,
counting_ops, sets_ops, propositional, relations_ops, ...) and returns
a verified result with a full step trace.

If nothing matches, `route_question` returns None and the caller
(routes/tutor.py) must clearly label the response as an unverified,
best-effort AI explanation rather than a checked calculation — see
Part 4 / Part 6 of the product spec ("never pretend an AI-generated
answer is formally verified").

Adding a new pattern here is the way to grow deterministic coverage
over time without touching the AI prompt.
"""
import re

from . import number_theory as nt
from . import counting_ops as co
from . import sets_ops as so
from . import propositional as pl
from . import relations_ops as ro


class RoutedResult:
    """A verified answer produced by a deterministic engine."""
    def __init__(self, topic, module_slug, question_restated, result, formula=None):
        self.topic = topic
        self.module_slug = module_slug
        self.question_restated = question_restated
        self.result = result
        self.formula = formula
        self.verified = True


def _num(s):
    s = s.strip()
    return int(s)


# --- Number theory -----------------------------------------------------

_PAIR = r"(?:\s+of)?\s*\(?\s*(-?\d+)\s*(?:,|and|&)\s*(-?\d+)\s*\)?"     # "(48, 18)", "of 48 and 18", "48 & 18"
_RE_GCD = re.compile(r"\b(?:gcd|hcf|greatest common (?:divisor|factor)|highest common factor)" + _PAIR, re.I)
_RE_LCM = re.compile(r"\b(?:lcm|least common multiple|lowest common multiple)" + _PAIR, re.I)
_RE_PRIME_CHECK = re.compile(r"\bis\s+(-?\d+)\s+(?:a\s+)?prime\b", re.I)
_RE_FACTORIZE = re.compile(r"\b(?:factori[sz]e|prime factori[sz]ation of)\s+(-?\d+)", re.I)
_RE_MOD_INVERSE = re.compile(
    r"\b(?:inverse|modular inverse)\s+of\s+(-?\d+)\s+mod(?:ulo)?\s+(-?\d+)", re.I
)

# --- Combinatorics -------------------------------------------------------

_RE_NCR = re.compile(r"\bC\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)|\b(\d+)\s+choose\s+(\d+)\b", re.I)
_RE_NPR = re.compile(r"\bP\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", re.I)
_RE_FACTORIAL = re.compile(r"\b(\d+)\s*!|\bfactorial of\s+(\d+)\b", re.I)

# --- Set theory ------------------------------------------------------

_RE_SETS = re.compile(
    r"A\s*=\s*(\{[^}]*\}|[^,;B]+?)\s*[,;]?\s*B\s*=\s*(\{[^}]*\}|[^,;]+)", re.I
)

# --- Propositional logic --------------------------------------------

_RE_TRUTHTABLE_ASK = re.compile(
    r"\btruth table for\s+(.+?)\s*[\?\.]*$|\bis\s+(.+?)\s+a\s+tautology\b|"
    r"\bis\s+(.+?)\s+a\s+contradiction\b|classify\s+(.+?)\s*[\?\.]*$", re.I
)

# --- Relations ---------------------------------------------------------

_RE_RELATION = re.compile(
    r"R\s*=\s*(\{[^}]*\})\s*(?:on|over)\s*(\{[^}]*\})", re.I
)
_RE_RELATION_ASK = re.compile(
    r"\b(reflexive|irreflexive|symmetric|antisymmetric|transitive|equivalence)\b", re.I
)


def route_question(question):
    """Returns a RoutedResult if the question matches a known deterministic
    pattern, otherwise None. Order matters: more specific patterns first."""
    q = question.strip()
    if not q:
        return None

    # Modular inverse (must come before a bare gcd match, since it also
    # contains two numbers)
    m = _RE_MOD_INVERSE.search(q)
    if m:
        a, mod = _num(m.group(1)), _num(m.group(2))
        try:
            result = nt.modular_inverse(a, mod)
            return RoutedResult(
                "Number Theory", "number-theory",
                f"Find the modular inverse of {a} modulo {mod}",
                result, formula="a\u00b9 mod m via the Extended Euclidean Algorithm"
            )
        except nt.NumberTheoryError as e:
            return RoutedResult(
                "Number Theory", "number-theory",
                f"Find the modular inverse of {a} modulo {mod}",
                {"error": str(e)}, formula="Extended Euclidean Algorithm"
            )

    m = _RE_GCD.search(q)
    if m:
        a, b = _num(m.group(1)), _num(m.group(2))
        result = nt.gcd_steps(a, b)
        return RoutedResult("Number Theory", "number-theory",
                             f"Find GCD({a}, {b})", result,
                             formula="Euclidean Algorithm")

    m = _RE_LCM.search(q)
    if m:
        a, b = _num(m.group(1)), _num(m.group(2))
        lcm_val = nt.lcm(a, b)
        gcd_val = nt.gcd_steps(a, b)["gcd"]
        return RoutedResult("Number Theory", "number-theory",
                             f"Find LCM({a}, {b})",
                             {"a": a, "b": b, "gcd": gcd_val, "lcm": lcm_val},
                             formula="LCM(a,b) = |a\u00d7b| / GCD(a,b)")

    m = _RE_FACTORIZE.search(q)
    if m:
        n = _num(m.group(1))
        try:
            result = nt.prime_factorization(n)
            return RoutedResult("Number Theory", "number-theory",
                                 f"Prime factorization of {n}", result,
                                 formula="Trial division")
        except nt.NumberTheoryError as e:
            return RoutedResult("Number Theory", "number-theory",
                                 f"Prime factorization of {n}", {"error": str(e)})

    m = _RE_PRIME_CHECK.search(q)
    if m:
        n = _num(m.group(1))
        return RoutedResult("Number Theory", "number-theory",
                             f"Is {n} prime?",
                             {"n": n, "is_prime": nt.is_prime(n)},
                             formula="Trial division up to \u221an")

    # Combinatorics
    m = _RE_NCR.search(q)
    if m:
        groups = [g for g in m.groups() if g is not None]
        n, r = _num(groups[0]), _num(groups[1])
        try:
            val = co.combination(n, r)
            return RoutedResult("Counting", "counting", f"Find C({n}, {r})",
                                 {"n": n, "r": r, "value": val},
                                 formula="C(n,r) = n! / (r!(n-r)!)")
        except co.CountingError as e:
            return RoutedResult("Counting", "counting", f"Find C({n}, {r})",
                                 {"error": str(e)})

    m = _RE_NPR.search(q)
    if m:
        n, r = _num(m.group(1)), _num(m.group(2))
        try:
            val = co.permutation(n, r)
            return RoutedResult("Counting", "counting", f"Find P({n}, {r})",
                                 {"n": n, "r": r, "value": val},
                                 formula="P(n,r) = n! / (n-r)!")
        except co.CountingError as e:
            return RoutedResult("Counting", "counting", f"Find P({n}, {r})",
                                 {"error": str(e)})

    m = _RE_FACTORIAL.search(q)
    if m:
        n = _num(m.group(1) or m.group(2))
        try:
            val = co.factorial(n)
            return RoutedResult("Counting", "counting", f"Find {n}!",
                                 {"n": n, "value": val}, formula="n! = n\u00d7(n-1)\u00d7...\u00d71")
        except co.CountingError as e:
            return RoutedResult("Counting", "counting", f"Find {n}!", {"error": str(e)})

    # Relation property check (before generic set match, since it also has braces)
    m = _RE_RELATION.search(q)
    if m and _RE_RELATION_ASK.search(q):
        pairs_text, set_text = m.group(1), m.group(2)
        try:
            result = ro.analyze_relation(set_text, pairs_text)
            return RoutedResult("Relations", "relations",
                                 f"Analyze relation R = {pairs_text} on {set_text}",
                                 result, formula="Direct property check against the definition")
        except ro.RelationError as e:
            return RoutedResult("Relations", "relations",
                                 f"Analyze relation R = {pairs_text} on {set_text}",
                                 {"error": str(e)})

    # Set theory (A = {...}, B = {...})
    m = _RE_SETS.search(q)
    if m:
        a_text, b_text = m.group(1).strip().rstrip(".,"), m.group(2).strip().rstrip(".,")
        try:
            result = so.all_operations(a_text, b_text)
            return RoutedResult("Set Theory", "set-theory",
                                 f"Set operations on A = {so.fmt(so.parse_set(a_text))}, "
                                 f"B = {so.fmt(so.parse_set(b_text))}",
                                 result, formula="Standard set operation definitions")
        except so.SetError as e:
            return RoutedResult("Set Theory", "set-theory", "Set operations",
                                 {"error": str(e)})

    # Propositional logic: truth table / tautology / contradiction / classify
    m = _RE_TRUTHTABLE_ASK.search(q)
    if m:
        expr = next((g for g in m.groups() if g), None)
        expr = _to_logic_syntax(expr)
        try:
            result = pl.classify(expr)
            return RoutedResult("Propositional Logic", "propositional-logic",
                                 f"Classify: {expr}", result,
                                 formula="Exhaustive truth table over all variable assignments")
        except pl.LogicSyntaxError as e:
            return RoutedResult("Propositional Logic", "propositional-logic",
                                 f"Classify: {expr}", {"error": str(e)})

    return None


def _to_logic_syntax(expr):
    """Best-effort normalization of natural phrasing ('and', 'or', 'not',
    'implies') into the tokens logic_engine.propositional expects."""
    if not expr:
        return expr
    e = expr.strip().rstrip("?. ")
    replacements = [
        (r"\bimplies\b", "->"), (r"\biff\b", "<->"),
        (r"\bif and only if\b", "<->"),
        (r"\band\b", "AND"), (r"\bor\b", "OR"), (r"\bnot\b", "NOT"),
    ]
    for pat, repl in replacements:
        e = re.sub(pat, repl, e, flags=re.I)
    return e
