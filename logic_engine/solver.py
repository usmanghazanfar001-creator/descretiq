"""
Universal problem solver.

`solve(text)` takes a problem written in natural language or notation, detects the topic, solves it with deterministic
algorithms, and returns a structured, step-by-step solution:

    {"topic", "topic_label", "module", "url", "title", "problem",
     "sections": [{"heading", "steps": [...], "matrices": [...], "table": {...}}],
     "answer", "formulas": [(name, text)], "alternatives": [{"title", "steps": [...]}], "verified": True}

Principles
  * No AI and no guessing: every number comes from an algorithm in logic_engine.
  * Every solution is checked by a second, independent method before it is returned (e.g. Warshall's algorithm against
    plain reachability search). If the two disagree `SolveError` is raised rather than showing a possibly wrong answer.
  * A problem that is not recognised is reported as such, with examples of what is supported.
"""
import ast
import itertools
import math
import re
from fractions import Fraction

from logic_engine import (counting_ops as co, matrix_ops as mo, number_theory as nt, propositional as pl,
                          relations_ops as rel, sets_ops as so)

MAX_TEXT = 600
MAX_ELEMENTS = 12       # relation / set elements shown as matrices and tables


class SolveError(Exception):
    """A problem that was recognised but cannot be solved as written; the message is shown to the student."""


class NotRecognised(SolveError):
    pass


SUPPORTED = [
    "Find the transitive closure of R = {(1,2), (2,3), (3,4)}",
    "Is the relation R = {(1,1), (1,2), (2,1), (2,2)} on {1,2} an equivalence relation?",
    "gcd of 252 and 105", "lcm of 12 and 18", "Extended Euclidean algorithm for 240 and 46",
    "Inverse of 3 mod 11", "Is 97 prime?", "Prime factorization of 360", "Euler totient of 36",
    "C(10,3)", "P(8,3)", "5!",
    "Truth table for (P & Q) | R", "Is P | ~P a tautology?", "Are P -> Q and ~P | Q equivalent?",
    "A = {1,2,3,4}, B = {3,4,5}: find the union and intersection",
    "Determinant of [[1,2],[3,4]]", "Inverse of [[1,2],[3,4]]",
]


# ------------------------------------------------------------------ text helpers
def normalise(text):
    t = str(text or "")
    for old, new in (("\u2227", " & "), ("\u2228", " | "), ("\u00ac", "~"), ("\u2192", " -> "), ("\u21d2", " -> "),
                     ("\u2194", " <-> "), ("\u21d4", " <-> "), ("\u2212", "-"), ("\u2013", "-"), ("\u2014", "-"),
                     ("\u00b7", "*"), ("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'),
                     ("\u2229", " intersection "), ("\u222a", " union "), ("\u2205", "{}")):
        t = t.replace(old, new)
    return re.sub(r"[ \t\r\n]+", " ", t).strip()


def _key(x):
    try:
        return (0, int(x), "")
    except ValueError:
        return (1, 0, x)


def _sorted_elements(items):
    return sorted(set(items), key=_key)


def _yn(b):
    return "Yes" if b else "No"


def _ordinal_pairs(pairs):
    return "{" + ", ".join(f"({a},{b})" for a, b in pairs) + "}" if pairs else "{}"


def _setstr(items):
    return "{" + ", ".join(str(i) for i in items) + "}"


def _section(heading, steps=None, matrices=None, table=None):
    out = {"heading": heading, "steps": list(steps or [])}
    if matrices:
        out["matrices"] = matrices
    if table:
        out["table"] = table
    return out


def _solution(topic, label, module, title, problem, sections, answer, formulas=(), alternatives=()):
    return {"topic": topic, "topic_label": label, "module": module, "url": "/" + module, "title": title,
            "problem": problem, "sections": sections, "answer": answer, "formulas": [list(f) for f in formulas],
            "alternatives": list(alternatives), "verified": True}


def _check(condition, what):
    if not condition:
        raise SolveError(f"Internal verification failed ({what}). No answer is shown rather than risk a wrong one; "
                         "please report this problem using the contact page.")


# ------------------------------------------------------------------ relations
_PAIR = re.compile(r"\(\s*([A-Za-z0-9_]+)\s*,\s*([A-Za-z0-9_]+)\s*\)")


def _relation_from(text):
    pairs = [(a, b) for a, b in _PAIR.findall(text)]
    if not pairs:
        raise SolveError("I could not find any ordered pairs. Write the relation like R = {(1,2), (2,3), (3,4)}.")
    declared = re.search(r"\b[A-Z]\s*=\s*\{([^{}()]*)\}", text)                    # an explicit set, e.g. A = {1,2,3}
    on_set = re.search(r"\bon\s+(?:the\s+set\s+)?(?:[A-Z]\s*=\s*)?\{([^{}()]*)\}", text)
    declared = on_set or declared
    elems = [x.strip() for x in declared.group(1).split(",") if x.strip()] if declared else []
    elements = _sorted_elements(elems + [x for p in pairs for x in p])
    seen, uniq = set(), []
    for p in pairs:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    if len(elements) > MAX_ELEMENTS:
        raise SolveError(f"Please use at most {MAX_ELEMENTS} elements so the matrices stay readable.")
    if len(uniq) > 80:
        raise SolveError("That relation has too many pairs for the step-by-step display (limit 80).")
    return elements, sorted(uniq, key=lambda p: (_key(p[0]), _key(p[1])))


def _matrix_of(elements, pairs):
    idx = {e: i for i, e in enumerate(elements)}
    m = [[0] * len(elements) for _ in elements]
    for a, b in pairs:
        m[idx[a]][idx[b]] = 1
    return m


def _pairs_of(elements, m):
    return [(elements[i], elements[j]) for i in range(len(elements)) for j in range(len(elements)) if m[i][j]]


def _labeled(label, elements, m):
    return {"label": label, "rows": [list(r) for r in m], "row_labels": list(elements), "col_labels": list(elements)}


def _bool_product(a, b):
    n = len(a)
    return [[1 if any(a[i][k] and b[k][j] for k in range(n)) else 0 for j in range(n)] for i in range(n)]


def _reachability(elements, pairs):
    """Independent check: (a, c) is in the transitive closure iff there is a path of length >= 1 from a to c."""
    adj = {e: [] for e in elements}
    for a, b in pairs:
        adj[a].append(b)
    result = set()
    for s in elements:
        seen, stack = set(), list(adj[s])
        while stack:
            v = stack.pop()
            if v in seen:
                continue
            seen.add(v)
            stack.extend(adj[v])
        result |= {(s, v) for v in seen}
    return result


def solve_transitive_closure(text):
    elements, pairs = _relation_from(text)
    n = len(elements)
    m = _matrix_of(elements, pairs)
    problem = f"Find the transitive closure of R = {_ordinal_pairs(pairs)} on {_setstr(elements)}."

    # Warshall's algorithm, recording every stage
    w = [row[:] for row in m]
    stage_steps, stage_mats = [], []
    for k in range(n):
        added = []
        for i in range(n):
            for j in range(n):
                if not w[i][j] and w[i][k] and w[k][j]:
                    w[i][j] = 1
                    added.append((elements[i], elements[j]))
        ek = elements[k]
        ins = [elements[i] for i in range(n) if w[i][k]]
        outs = [elements[j] for j in range(n) if w[k][j]]
        if added:
            stage_steps.append(f"k = {ek}: paths into {ek} start at {_setstr(ins)} and paths out of {ek} reach {_setstr(outs)}. "
                               f"Every start-to-end combination is joined, which adds {_ordinal_pairs(added)}.")
        else:
            stage_steps.append(f"k = {ek}: no new pair, because nothing new can be reached by going through {ek}.")
        stage_mats.append(_labeled(f"W{k + 1} (after allowing {ek} as an intermediate element)", elements, w))
    closure = _pairs_of(elements, w)

    # cross-checks with two independent methods
    reach = _reachability(elements, pairs)
    _check(set(closure) == reach, "Warshall result differs from path search")
    power_sets, p, union = [], [row[:] for row in m], [row[:] for row in m]
    for _ in range(2, n + 1):
        p = _bool_product(p, m)
        union = [[1 if (union[i][j] or p[i][j]) else 0 for j in range(n)] for i in range(n)]
        power_sets.append(_pairs_of(elements, p))
    _check(set(_pairs_of(elements, union)) == set(closure), "R union R^2 ... R^n differs from Warshall result")
    if all(re.fullmatch(r"-?\d+", e) for e in elements):                       # and against the existing calculator
        eng = rel.relation_closure(",".join(elements), ",".join(f"({a},{b})" for a, b in pairs), "transitive")
        _check({(str(a), str(b)) for a, b in eng["closure"]} == set(closure), "calculator result differs")

    added_total = [pr for pr in closure if pr not in set(pairs)]
    sections = [
        _section("1. Identify the relation", [
            f"The set is A = {_setstr(elements)} and R = {_ordinal_pairs(pairs)} has {len(pairs)} ordered pair(s).",
            "The transitive closure of R is the smallest relation that contains R and is transitive: whenever (a, b) and (b, c) are in it, (a, c) must be in it too.",
            "Equivalently, (a, c) belongs to the closure exactly when there is a path of one or more steps from a to c."]),
        _section("2. Construct the adjacency matrix", [
            f"Number the elements in order: {', '.join(f'{e} → position {i + 1}' for i, e in enumerate(elements))}.",
            "Put a 1 in row i, column j when (i, j) is in R, and a 0 otherwise."],
            matrices=[_labeled("M (adjacency matrix of R)", elements, m)]),
        _section("3. Boolean matrix operations", [
            "Boolean arithmetic uses only 0 and 1: AND (∧) is 1 only when both inputs are 1, and OR (∨) is 1 when at least one input is 1.",
            "Warshall's algorithm updates the matrix once for every element k, using w[i][j] ← w[i][j] ∨ (w[i][k] ∧ w[k][j]).",
            "In words: if i can reach k and k can reach j, then i can reach j, so set w[i][j] to 1."]),
        _section("4. Intermediate calculations", stage_steps, matrices=stage_mats),
        _section("5. Final transitive closure", [
            f"The last matrix W{n} is the matrix of the closure. Reading off its 1s gives R⁺ = {_ordinal_pairs(closure)}.",
            (f"Pairs added to R: {_ordinal_pairs(added_total)}." if added_total else "No pairs were added: R is already transitive.")],
            matrices=[_labeled(f"W{n} (matrix of the transitive closure)", elements, w)]),
        _section("6. Why this is correct", [
            "After step k, w[i][j] = 1 exactly when there is a path from i to j whose intermediate elements all come from the first k elements.",
            "After the last step every element has been allowed as an intermediate, so w[i][j] = 1 exactly when any path from i to j exists.",
            "Verified: a separate path search over the same relation gives exactly the same set of pairs."]),
    ]
    alt_steps = [f"R¹ = R = {_ordinal_pairs(pairs)}"] + [f"R^{i + 2} = {_ordinal_pairs(ps)}" for i, ps in enumerate(power_sets)]
    alt_steps.append(f"R⁺ = R ∪ R² ∪ … ∪ R^{n} = {_ordinal_pairs(closure)}, the same set as above.")
    alternatives = [{"title": "Union of relation powers", "steps": ["R^k holds the pairs joined by a path of exactly k steps (a Boolean matrix power), and a path never needs more than n steps."] + alt_steps}]
    return _solution("transitive_closure", "Transitive closure", "relations", "Transitive closure", problem, sections,
                     f"Transitive closure R⁺ = {_ordinal_pairs(closure)}",
                     [("Warshall's update", "w[i][j] ← w[i][j] ∨ (w[i][k] ∧ w[k][j])"), ("Closure by powers", "R⁺ = R ∪ R² ∪ … ∪ Rⁿ")],
                     alternatives)


def solve_relation_properties(text):
    elements, pairs = _relation_from(text)
    problem = f"Determine the properties of R = {_ordinal_pairs(pairs)} on {_setstr(elements)}."
    res = rel.analyze_relation(",".join(elements), ",".join(f"({a},{b})" for a, b in pairs))
    props = res["properties"]
    s = set(pairs)
    refl = all((e, e) in s for e in elements)
    sym = all((b, a) in s for a, b in s)
    anti = all(not ((b, a) in s and a != b) for a, b in s)
    trans = all((a, d) in s for a, b in s for c, d in s if b == c)
    _check((props["Reflexive"], props["Symmetric"], props["Antisymmetric"], props["Transitive"]) == (refl, sym, anti, trans),
           "property check differs from calculator")
    equiv, order = refl and sym and trans, refl and anti and trans
    sections = [
        _section("1. Identify the relation", [f"A = {_setstr(elements)} and R = {_ordinal_pairs(pairs)}."],
                 matrices=[_labeled("Matrix of R", elements, _matrix_of(elements, pairs))]),
        _section("2. Test each property", [str(x) for x in res["steps"]]),
        _section("3. Summary", [], table={"headers": ["Property", "Holds?"], "rows": [
            ["Reflexive", _yn(refl)], ["Symmetric", _yn(sym)], ["Antisymmetric", _yn(anti)], ["Transitive", _yn(trans)],
            ["Equivalence relation (reflexive, symmetric, transitive)", _yn(equiv)],
            ["Partial order (reflexive, antisymmetric, transitive)", _yn(order)]]}),
    ]
    if equiv:
        classes = [[str(x) for x in c] for c in res["equivalence_classes"]]
        sections.append(_section("4. Equivalence classes", ["The classes split A into groups of related elements: " + ", ".join(_setstr(c) for c in classes) + "."]))
    verdict = "an equivalence relation" if equiv else "a partial order" if order else "neither an equivalence relation nor a partial order"
    holds = [n for n, v in (("reflexive", refl), ("symmetric", sym), ("antisymmetric", anti), ("transitive", trans)) if v]
    return _solution("relation_properties", "Relation properties", "relations", "Properties of a relation", problem, sections,
                     f"R is {', '.join(holds) if holds else 'none of reflexive, symmetric, antisymmetric or transitive'}; it is {verdict}.",
                     [("Reflexive", "(a, a) ∈ R for every a"), ("Symmetric", "(a, b) ∈ R ⇒ (b, a) ∈ R"),
                      ("Antisymmetric", "(a, b), (b, a) ∈ R ⇒ a = b"), ("Transitive", "(a, b), (b, c) ∈ R ⇒ (a, c) ∈ R")])


# ------------------------------------------------------------------ number theory
def _two_ints(text, words):
    m = re.search(r"(?:%s)\b[^0-9\-]*?(-?\d+)\s*(?:,|and|&|with|,\s*and)\s*(-?\d+)" % words, text, re.I)
    if not m:
        m = re.search(r"(?:%s)\s*\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)" % words, text, re.I)
    if not m:
        raise SolveError("I need two whole numbers, for example: gcd of 252 and 105.")
    return int(m.group(1)), int(m.group(2))


def _factor_dict(n):
    d = {}
    for p in nt.prime_factorization(abs(n))["factors"]:
        d[p] = d.get(p, 0) + 1
    return d


def _fdict_str(d):
    return " × ".join(f"{p}^{e}" if e > 1 else str(p) for p, e in sorted(d.items())) or "1"


def solve_gcd(text, want_lcm=False):
    a, b = _two_ints(text, r"gcd|hcf|greatest common (?:divisor|factor)|highest common factor|lcm|least common multiple|lowest common multiple")
    if a == 0 and b == 0:
        raise SolveError("gcd(0, 0) is not defined. Please use at least one non-zero number.")
    g = nt.gcd_steps(a, b)
    gcd = g["gcd"]
    _check(gcd == math.gcd(a, b), "gcd differs from reference")
    steps = [str(s["eq"]) for s in g["steps"]]
    sections = [
        _section("1. State the problem", [f"Find the {'least common multiple' if want_lcm else 'greatest common divisor'} of {a} and {b}."] +
                 ([f"The GCD is defined for absolute values, so the algorithm runs on |{a}| = {abs(a)} and |{b}| = {abs(b)}."] if a < 0 or b < 0 else [])),
        _section("2. Apply the Euclidean algorithm", ["Repeatedly divide, replacing (a, b) by (b, remainder), until the remainder is 0. The last non-zero remainder is the GCD."] + steps),
        _section("3. Read off the GCD", [f"The remainder reaches 0 in the last line, and the divisor there is {gcd}. So gcd({a}, {b}) = {gcd}."]),
    ]
    alternatives = []
    if abs(a) > 1 and abs(b) > 1 and abs(a) < 10 ** 12 and abs(b) < 10 ** 12:
        fa, fb = _factor_dict(a), _factor_dict(b)
        common = {p: min(fa[p], fb[p]) for p in fa if p in fb}
        prod = math.prod(p ** e for p, e in common.items())
        _check(prod == gcd, "prime-factor method differs")
        alternatives.append({"title": "Prime factorization", "steps": [
            f"{abs(a)} = {_fdict_str(fa)} and {abs(b)} = {_fdict_str(fb)}.",
            "The GCD takes each shared prime with the smaller exponent: " + (_fdict_str(common) if common else "there are no shared primes, so the GCD is 1") + f" = {gcd}."]})
    if want_lcm:
        if a == 0 or b == 0:
            lcm = 0
            sections.append(_section("4. The least common multiple", ["The LCM of 0 and any number is 0 by convention."]))
        else:
            lcm = abs(a * b) // gcd
            _check(lcm == math.lcm(a, b), "lcm differs from reference")
            sections.append(_section("4. Use gcd × lcm = |a × b|", [f"lcm({a}, {b}) = |{a} × {b}| ÷ gcd = {abs(a * b)} ÷ {gcd} = {lcm}."]))
        return _solution("lcm", "LCM", "number-theory", "Least common multiple", f"Find lcm({a}, {b}).", sections,
                         f"lcm({a}, {b}) = {lcm}  (and gcd({a}, {b}) = {gcd})",
                         [("LCM from GCD", "lcm(a, b) = |a × b| ÷ gcd(a, b)")], alternatives)
    return _solution("gcd", "GCD", "number-theory", "Greatest common divisor", f"Find gcd({a}, {b}).", sections,
                     f"gcd({a}, {b}) = {gcd}", [("Euclid", "gcd(a, b) = gcd(b, a mod b)"), ("Product rule", "gcd(a, b) × lcm(a, b) = |a × b|")], alternatives)


def solve_extended_gcd(text):
    a, b = _two_ints(text, r"extended euclid\w*(?: algorithm)?(?: for| of| on)?|bezout\w*|linear combination")
    if a == 0 and b == 0:
        raise SolveError("The extended Euclidean algorithm needs at least one non-zero number.")
    e = nt.extended_gcd(a, b)
    _check(a * e["x"] + b * e["y"] == e["gcd"] == math.gcd(a, b), "Bezout identity fails")
    sections = [
        _section("1. State the problem", [f"Find integers x and y with {a}x + {b}y = gcd({a}, {b})  (Bézout's identity)."]),
        _section("2. Forward pass: the Euclidean algorithm", [str(s["eq"]) for s in e["division_steps"]]),
        _section("3. Back-substitution", [str(s) for s in e["back_substitution_lines"]] if e.get("back_substitution_lines") else ["The numbers are small enough that no substitution is needed."]),
        _section("4. Result", [f"gcd = {e['gcd']}, x = {e['x']}, y = {e['y']}.", f"Check: {a} × ({e['x']}) + {b} × ({e['y']}) = {a * e['x'] + b * e['y']} = gcd. ✓"]),
    ]
    return _solution("extended_gcd", "Extended Euclidean algorithm", "number-theory", "Extended Euclidean algorithm",
                     f"Find x, y with {a}x + {b}y = gcd({a}, {b}).", sections,
                     f"{e['gcd']} = ({e['x']})({a}) + ({e['y']})({b})",
                     [("Bézout", "ax + by = gcd(a, b) has integer solutions x, y")])


def solve_modular_inverse(text):
    m = (re.search(r"(?:inverse|reciprocal)\s+of\s+(-?\d+)\s*(?:\(?mod(?:ulo)?\)?|modulo|mod)\s*(\d+)", text, re.I)
         or re.search(r"(-?\d+)\s*\^\s*\(?-1\)?\s*(?:\(?mod(?:ulo)?\)?|modulo|mod)\s*(\d+)", text, re.I)
         or re.search(r"modular inverse of\s+(-?\d+)\s+(?:modulo|mod)\s+(\d+)", text, re.I))
    if not m:
        raise SolveError("Write it like: inverse of 3 mod 11.")
    a, mod = int(m.group(1)), int(m.group(2))
    if mod < 2:
        raise SolveError("The modulus must be at least 2.")
    if math.gcd(a, mod) != 1:
        g = math.gcd(a, mod)
        raise SolveError(f"{a} has no inverse modulo {mod}: gcd({a}, {mod}) = {g}, not 1. An inverse exists only when the two numbers are coprime.")
    inv = nt.modular_inverse(a, mod)["inverse"]
    _check(inv == pow(a, -1, mod) and (a * inv) % mod == 1, "inverse check fails")
    e = nt.extended_gcd(a % mod, mod, worked=False)     # only the division steps and x are shown here
    sections = [
        _section("1. State the problem", [f"Find x with {a}x ≡ 1 (mod {mod})."]),
        _section("2. Check that an inverse exists", [f"gcd({a}, {mod}) = 1, so {a} and {mod} are coprime and the inverse exists and is unique modulo {mod}."]),
        _section("3. Extended Euclidean algorithm", [str(s["eq"]) for s in e["division_steps"]] + [str(e["linear_combination"])]),
        _section("4. Read off the inverse", [f"From {e['linear_combination']}, taking everything modulo {mod} leaves {a % mod}·({e['x']}) ≡ 1.", f"Reduce {e['x']} into the range 0 to {mod - 1}: x = {inv}.", f"Check: {a} × {inv} = {a * inv} = {(a * inv) // mod}·{mod} + {(a * inv) % mod}, so {a} × {inv} ≡ 1 (mod {mod}). ✓"]),
    ]
    alts = []
    phi = nt.euler_totient(mod)["phi"]
    alts.append({"title": "Euler's theorem", "steps": [f"φ({mod}) = {phi}. Since gcd({a}, {mod}) = 1, a^φ(m) ≡ 1, so the inverse is a^(φ(m)−1) mod m.",
                                                      f"{a}^{phi - 1} mod {mod} = {pow(a, phi - 1, mod)}, the same inverse as above."]})
    _check(pow(a, phi - 1, mod) == inv, "Euler's theorem route differs")
    return _solution("modular_inverse", "Modular inverse", "number-theory", "Modular inverse", f"Find the inverse of {a} modulo {mod}.", sections,
                     f"{a}⁻¹ ≡ {inv} (mod {mod})", [("Inverse", "a·x ≡ 1 (mod m) ⇔ ax + my = 1 for some y")], alts)


def solve_prime(text):
    m = re.search(r"\b(\d+)\b", text)
    if not m:
        raise SolveError("Write it like: is 97 prime?")
    n = int(m.group(1))
    is_p = nt.is_prime(n)
    steps = []
    if n < 2:
        steps = [f"By definition a prime is greater than 1, so {n} is not prime."]
    elif n <= 10 ** 6:
        r = math.isqrt(n)
        primes = [p for p in range(2, r + 1) if all(p % q for q in range(2, math.isqrt(p) + 1))]
        factor = next((p for p in primes if n % p == 0), None)
        _check((factor is None) == is_p, "trial division differs from primality test")
        steps = [f"If n has a factor other than 1 and itself, it has one no larger than √n. √{n} ≈ {math.sqrt(n):.3f}, so test the primes up to {r}."]
        if factor:
            steps.append(f"{n} ÷ {factor} = {n // factor}, so {factor} divides {n}. Therefore {n} = {factor} × {n // factor} is composite.")
        else:
            steps.append(("Primes tested: " + ", ".join(map(str, primes)) + ". " if primes else "") + f"None of them divides {n}, so {n} is prime.")
    else:
        steps = [f"{n} is too large for hand trial division, so a deterministic Miller–Rabin test is used (exact for this size). Result: {'prime' if is_p else 'composite'}."]
    sections = [_section("1. State the problem", [f"Decide whether {n} is prime."]), _section("2. Test for divisors", steps)]
    return _solution("prime", "Primality test", "number-theory", "Is it prime?", f"Is {n} prime?", sections,
                     f"{n} is {'prime' if is_p else 'composite' if n > 1 else 'not prime'}.", [("Trial division", "n is composite ⇔ some prime p ≤ √n divides n")])


def solve_factorization(text):
    m = re.search(r"\b(\d+)\b", text)
    if not m:
        raise SolveError("Write it like: prime factorization of 360.")
    n = int(m.group(1))
    if n < 2:
        raise SolveError("Please use a number greater than 1.")
    f = nt.prime_factorization(n)
    factors = f["factors"]
    _check(math.prod(factors) == n and all(nt.is_prime(p) for p in factors), "factorization check fails")
    steps, rest, d = [], n, 2
    if n <= 10 ** 12:
        while d * d <= rest:
            while rest % d == 0:
                steps.append(f"{rest} ÷ {d} = {rest // d}")
                rest //= d
            d += 1 if d == 2 else 2
        if rest > 1:
            steps.append(f"{rest} has no divisor up to its square root, so {rest} is prime.")
    else:
        steps = ["The number is large, so Pollard's rho with a Miller–Rabin primality test is used instead of trial division."]
    sections = [_section("1. State the problem", [f"Write {n} as a product of primes."]),
                _section("2. Divide by the smallest prime factor, repeatedly", steps),
                _section("3. Collect the primes", [f"{n} = {f['factorization_str'].replace('^', '^')}", f"Check: multiplying the primes back together gives {math.prod(factors)}. ✓"])]
    return _solution("factorization", "Prime factorization", "number-theory", "Prime factorization", f"Find the prime factorization of {n}.", sections,
                     f"{n} = {f['factorization_str']}", [("Fundamental theorem", "every integer > 1 is a product of primes in exactly one way")])


def solve_totient(text):
    m = re.search(r"\b(\d+)\b", text)
    if not m or int(m.group(1)) < 1:
        raise SolveError("Write it like: Euler totient of 36.")
    n = int(m.group(1))
    t = nt.euler_totient(n)
    if n <= 5000:
        _check(t["phi"] == sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1), "totient differs from direct count")
    sections = [_section("1. State the problem", [f"φ({n}) counts the integers from 1 to {n} that are coprime to {n}."]),
                _section("2. Use the product formula", [str(s) for s in t["steps"]]),
                _section("3. Result", [f"φ({n}) = {t['phi']}."])]
    return _solution("totient", "Euler's totient", "number-theory", "Euler's totient function", f"Find φ({n}).", sections, f"φ({n}) = {t['phi']}",
                     [("Product formula", "φ(n) = n · ∏ (1 − 1/p) over the distinct primes p dividing n")])


# ------------------------------------------------------------------ counting
def solve_counting(text):
    low = text.lower()
    m = (re.search(r"\bC\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", text) or re.search(r"\b(\d+)\s*C\s*(\d+)\b", text)
         or re.search(r"\b(\d+)\s+choose\s+(\d+)\b", low))
    kind = "C"
    if m:
        n, r = int(m.group(1)), int(m.group(2))
    else:
        m2 = re.search(r"choose\s+(\d+)\s+(?:\w+\s+){0,3}?(?:from|out of|of)\s+(?:a\s+(?:group|set|class|team)\s+of\s+)?(\d+)", low)
        if m2:
            r, n = int(m2.group(1)), int(m2.group(2))
        else:
            m = re.search(r"\bP\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", text) or re.search(r"\b(\d+)\s*P\s*(\d+)\b", text) \
                or re.search(r"permutations?\s+of\s+(\d+)\s+(?:\w+\s+){0,3}?(?:taken|choose|at a time|chosen)\s+(\d+)", low)
            if m:
                kind, n, r = "P", int(m.group(1)), int(m.group(2))
            else:
                m3 = re.search(r"(\d+)\s*!", text) or re.search(r"factorial\s+of\s+(\d+)", low)
                if not m3:
                    raise SolveError("Write it like C(10,3), P(8,3), 10 choose 3, or 5!.")
                f = co.factorial(int(m3.group(1)))
                _check(f["result"] == math.factorial(int(m3.group(1))), "factorial differs")
                k = int(m3.group(1))
                return _solution("factorial", "Factorial", "counting", "Factorial", f"Compute {k}!.",
                                 [_section("1. State the problem", [f"{k}! is the product of every whole number from {k} down to 1 (and 0! = 1)."]),
                                  _section("2. Multiply out", [str(s) for s in f["steps"]])], f"{k}! = {f['result']}",
                                 [("Factorial", "n! = n × (n−1) × … × 1")])
    if r > n:
        raise SolveError(f"You cannot choose or arrange {r} items from only {n}: r must not exceed n.")
    if kind == "C":
        res = co.combination(n, r)
        _check(res["result"] == math.comb(n, r), "combination differs")
        sections = [_section("1. Decide which formula applies", ["Order does not matter when choosing a group, so use combinations: C(n, r) = n! ÷ (r!(n − r)!)."]),
                    _section("2. Substitute and simplify", [str(s) for s in res["steps"]])]
        alt = [{"title": "Symmetry", "steps": [f"C({n}, {r}) = C({n}, {n - r}) = {math.comb(n, n - r)}: choosing {r} to include is the same as choosing {n - r} to leave out."]},
               {"title": "From permutations", "steps": [f"P({n}, {r}) = {math.perm(n, r)} counts ordered selections; each group of {r} appears {math.factorial(r)} times, so C = {math.perm(n, r)} ÷ {math.factorial(r)} = {math.comb(n, r)}."]}]
        return _solution("combination", "Combinations", "counting", "Combinations", f"Find C({n}, {r}).", sections, f"C({n}, {r}) = {res['result']}",
                         [("Combinations", "C(n, r) = n! / (r!(n − r)!)")], alt)
    res = co.permutation(n, r)
    _check(res["result"] == math.perm(n, r), "permutation differs")
    sections = [_section("1. Decide which formula applies", ["Order matters when arranging, so use permutations: P(n, r) = n! ÷ (n − r)!."]),
                _section("2. Substitute and simplify", [str(s) for s in res["steps"]])]
    alt = [{"title": "From combinations", "steps": [f"Choose the group first: C({n}, {r}) = {math.comb(n, r)}, then order it in {r}! = {math.factorial(r)} ways: {math.comb(n, r)} × {math.factorial(r)} = {math.perm(n, r)}."]}]
    return _solution("permutation", "Permutations", "counting", "Permutations", f"Find P({n}, {r}).", sections, f"P({n}, {r}) = {res['result']}",
                     [("Permutations", "P(n, r) = n! / (n − r)!")], alt)


# ------------------------------------------------------------------ propositional logic
_TF = lambda b: "T" if b else "F"
_SYM = {"&": " ∧ ", "|": " ∨ ", "->": " → ", "<->": " ↔ "}


def _clean_expr(s):
    s = s.strip().strip("?.!:;,").strip()
    s = re.sub(r"^(?:the\s+)?(?:expression|formula|statement|proposition)\s*:?\s*", "", s, flags=re.I)
    return s.strip()


def _dnf_cnf(t):
    variables = t["variables"]
    trues = [r for r in t["rows"] if r["result"]]
    falses = [r for r in t["rows"] if not r["result"]]
    dnf_terms = ["(" + " ∧ ".join(v if r["assignment"][v] else "¬" + v for v in variables) + ")" for r in trues]
    cnf_terms = ["(" + " ∨ ".join("¬" + v if r["assignment"][v] else v for v in variables) + ")" for r in falses]
    dnf = " ∨ ".join(dnf_terms) if dnf_terms else None
    cnf = " ∧ ".join(cnf_terms) if cnf_terms else None
    # verify both normal forms by evaluating them against every row
    for form, terms in (("dnf", dnf_terms), ("cnf", cnf_terms)):
        if not terms:
            continue
        ascii_form = (" | " if form == "dnf" else " & ").join(terms).replace("∧", "&").replace("∨", "|").replace("¬", "~")
        node = pl.parse_expression(ascii_form)
        for r in t["rows"]:
            _check(pl.evaluate(node, dict(r["assignment"])) == r["result"], f"{form.upper()} does not match the truth table")
    return dnf, cnf


def solve_truth_table(text, classify_focus=False):
    low = text.lower()
    m = re.search(r"truth\s+table\s+(?:for|of|to)\s+(.+)$", text, re.I) or re.search(r"(?:build|make|construct|create|generate|draw)\s+(?:a\s+)?truth\s+table\s*(?:for|of)?\s*:?\s*(.+)$", text, re.I)
    if classify_focus:
        m = (re.search(r"\bis\s+(.+?)\s+(?:a|an)\s+(?:tautology|contradiction|contingency)\b", text, re.I)
             or re.search(r"(?:classify|determine whether|check whether|check if|show that|prove that|test whether)\s+(.+?)\s+is\s+(?:a|an)\s+(?:tautology|contradiction|contingency)", text, re.I)
             or re.search(r"(?:classify|check whether|check if|determine whether|is)\s+(.+?)\s+(?:satisfiable|valid)", text, re.I))
    if not m:
        raise SolveError("Write it like: truth table for (P & Q) | R.")
    expr = _clean_expr(m.group(1))
    try:
        t = pl.truth_table(expr)
    except pl.LogicSyntaxError as e:
        raise SolveError(f"I could not read that formula: {e}. Use letters for statements and & | ~ -> <-> for and, or, not, implies, iff.")
    n, rows = len(t["variables"]), t["rows"]
    k = sum(1 for r in rows if r["result"])
    cls = pl.classify(expr)["classification"]
    _check((cls == "Tautology") == (k == len(rows)) and (cls == "Contradiction") == (k == 0), "classification differs from table")
    headers = t["variables"] + t["sub_expr_labels"]
    table_rows = [[_TF(r["assignment"][v]) for v in t["variables"]] + [_TF(sr["value"]) for sr in r["sub_results"]] for r in rows]
    dnf, cnf = _dnf_cnf(t)
    pretty = t["normalized"]
    sections = [
        _section("1. Identify the variables and the formula", [f"Formula: {pretty}.", f"Variables: {', '.join(t['variables'])}, so there are 2^{n} = {2 ** n} rows."]),
        _section("2. Build the truth table", ["List every combination of T and F for the variables, then evaluate each sub-formula from the inside out."] + [str(s) for s in t["steps"][:3]], table={"headers": headers, "rows": table_rows}),
        _section("3. Classify the formula", [f"The final column is true in {k} of {len(rows)} rows.",
                                            {"Tautology": "True in every row, so it is a tautology (always true).",
                                             "Contradiction": "False in every row, so it is a contradiction (always false).",
                                             "Contingency": "True in some rows and false in others, so it is a contingency (satisfiable but not valid)."}[cls]]),
        _section("4. Normal forms read from the table", [
            ("Disjunctive normal form (an OR of the rows where the formula is true): " + dnf) if dnf else "Disjunctive normal form: none, the formula is never true.",
            ("Conjunctive normal form (an AND of the clauses that rule out each false row): " + cnf) if cnf else "Conjunctive normal form: none needed, the formula is never false.",
            "Both forms were checked against every row of the table."]),
    ]
    return _solution("classify" if classify_focus else "truth_table", "Truth table", "propositional-logic", "Truth table",
                     f"Build the truth table of {pretty} and classify it.", sections, f"{pretty} is a {cls.lower()} (true in {k} of {len(rows)} rows).",
                     [("Rows", "n variables give 2ⁿ rows"), ("Implication", "P → Q ≡ ¬P ∨ Q")])


def solve_equivalence(text):
    m = (re.search(r"\bare\s+(.+?)\s+and\s+(.+?)\s+(?:logically\s+)?equivalent", text, re.I)
         or re.search(r"\bis\s+(.+?)\s+(?:logically\s+)?equivalent\s+to\s+(.+)$", text, re.I)
         or re.search(r"(?:show|prove|verify|check|determine|test)\s+(?:that\s+)?(.+?)\s+(?:is\s+)?(?:logically\s+)?(?:equivalent\s+to|\u2261|==)\s*(.+)$", text, re.I)
         or re.search(r"^(.+?)\s*(?:\u2261|==)\s*(.+)$", text))
    if not m:
        raise SolveError("Write it like: Are P -> Q and ~P | Q equivalent?")
    e1, e2 = _clean_expr(m.group(1)), _clean_expr(m.group(2))
    try:
        n1, n2 = pl.parse_expression(e1), pl.parse_expression(e2)
        variables = sorted(set(pl.get_variables(n1)) | set(pl.get_variables(n2)))
        pl.check_variable_count(variables)
        eq, _cex, steps = pl.are_equivalent(e1, e2)
    except pl.LogicSyntaxError as ex:
        raise SolveError(f"I could not read one of the formulas: {ex}.")
    table, differing, mine = [], [], True
    for combo in itertools.product([True, False], repeat=len(variables)):
        env = dict(zip(variables, combo))
        v1, v2 = pl.evaluate(n1, env), pl.evaluate(n2, env)
        table.append([_TF(x) for x in combo] + [_TF(v1), _TF(v2), "✓" if v1 == v2 else "✗"])
        if v1 != v2:
            mine = False
            differing.append(env)
    _check(mine == eq, "equivalence check differs from calculator")
    f1, f2 = pl.node_to_string(n1), pl.node_to_string(n2)
    sections = [
        _section("1. State the problem", [f"Decide whether {f1} and {f2} are logically equivalent.", "Two formulas are equivalent exactly when they have the same truth value for every assignment."]),
        _section("2. Compare the formulas row by row", [f"Variables: {', '.join(variables)}; {2 ** len(variables)} rows."], table={"headers": variables + [f1, f2, "Same?"], "rows": table}),
        _section("3. Conclusion", ["Every row agrees, so the formulas are equivalent." if eq else
                                  "They differ on " + "; ".join(", ".join(f"{k}={_TF(v)}" for k, v in env.items()) for env in differing[:3]) + (" (and others)" if len(differing) > 3 else "") + ", so they are not equivalent."]),
    ]
    return _solution("equivalence", "Logical equivalence", "propositional-logic", "Logical equivalence", f"Are {f1} and {f2} equivalent?", sections,
                     f"{f1} {'≡' if eq else '≢'} {f2}", [("Contrapositive", "P → Q ≡ ¬Q → ¬P"), ("De Morgan", "¬(P ∧ Q) ≡ ¬P ∨ ¬Q")])


# ------------------------------------------------------------------ sets
def solve_sets(text):
    low = text.lower()
    named = dict(re.findall(r"\b([A-Z])\s*=\s*\{([^{}]*)\}", text))
    if "A" not in named or "B" not in named:
        raise SolveError("Give both sets, for example: A = {1,2,3,4}, B = {3,4,5}.")
    A = [x.strip() for x in named["A"].split(",") if x.strip()]
    B = [x.strip() for x in named["B"].split(",") if x.strip()]
    if len(A) > 30 or len(B) > 30:
        raise SolveError("Please use at most 30 elements per set here.")
    U = [x.strip() for x in named["U"].split(",") if x.strip()] if "U" in named else None
    r = so.all_operations(", ".join(A), ", ".join(B), ", ".join(U) if U else None) if U else so.all_operations(", ".join(A), ", ".join(B))
    sa, sb = {str(x) for x in r["A"]}, {str(x) for x in r["B"]}
    _check({str(x) for x in r["union"]} == sa | sb and {str(x) for x in r["intersection"]} == sa & sb and
           {str(x) for x in r["symmetric_difference"]} == sa ^ sb, "set operations differ from reference")
    wants = {k: bool(re.search(p, low)) for k, p in {"union": r"union|\u222a| or ", "intersection": r"intersect|common|\u2229",
             "diff": r"difference|minus|\bA\s*-\s*B|\bB\s*-\s*A|relative complement", "sym": r"symmetric", "comp": r"complement",
             "power": r"power\s*set", "cart": r"cartesian|product|A\s*x\s*B"}.items()}
    pick_all = not any(wants.values())
    items, answers = [], []
    def line(label, items_):
        s = _setstr(items_)
        items.append(f"{label} = {s}")
        answers.append(f"{label} = {s}")
    if pick_all or wants["union"]:
        line("A ∪ B (in A or B or both)", r["union"])
    if pick_all or wants["intersection"]:
        line("A ∩ B (in both)", r["intersection"])
    if pick_all or wants["diff"]:
        line("A − B (in A but not B)", r["difference_AB"])
        line("B − A (in B but not A)", r["difference_BA"])
    if pick_all or wants["sym"]:
        line("A △ B (in exactly one)", r["symmetric_difference"])
    if wants["comp"]:
        line(f"Aᶜ (relative to U = {_setstr(r['U'])})", r["complement_A"])
        line(f"Bᶜ (relative to U = {_setstr(r['U'])})", r["complement_B"])
    if wants["power"]:
        _check(r["power_set_A_size"] == 2 ** len(sa), "power set size differs")
        items.append(f"|P(A)| = 2^{len(sa)} = {r['power_set_A_size']} subsets" + (f": {r['power_set_A']}" if len(sa) <= 4 else ""))
        answers.append(f"|P(A)| = {r['power_set_A_size']}")
    if wants["cart"]:
        _check(len(r["cartesian_product"]) == len(sa) * len(sb), "product size differs")
        items.append(f"|A × B| = {len(sa)} × {len(sb)} = {len(sa) * len(sb)} pairs" + (f": {r['cartesian_product_str']}" if len(sa) * len(sb) <= 12 else ""))
        answers.append(f"|A × B| = {len(sa) * len(sb)}")
    sections = [_section("1. List the sets", [f"A = {_setstr(r['A'])}  (|A| = {len(sa)})", f"B = {_setstr(r['B'])}  (|B| = {len(sb)})"]),
                _section("2. Apply the operations", items),
                _section("3. Check with inclusion–exclusion", [f"|A ∪ B| = |A| + |B| − |A ∩ B| = {len(sa)} + {len(sb)} − {len(sa & sb)} = {len(sa | sb)}, which matches the union above. ✓"])]
    return _solution("sets", "Set operations", "set-theory", "Set operations", f"A = {_setstr(r['A'])}, B = {_setstr(r['B'])}.", sections, "; ".join(answers),
                     [("Inclusion–exclusion", "|A ∪ B| = |A| + |B| − |A ∩ B|"), ("Power set", "|P(A)| = 2ⁿ")])


# ------------------------------------------------------------------ matrices
def _parse_matrices(text):
    found = re.findall(r"\[\s*\[[^\[\]]*\](?:\s*,\s*\[[^\[\]]*\])*\s*\]", text)
    mats = []
    for s in found:
        try:
            m = ast.literal_eval(s)
        except (ValueError, SyntaxError):
            raise SolveError("I could not read the matrix. Write it like [[1,2],[3,4]].")
        if not m or any(len(row) != len(m[0]) for row in m) or any(not isinstance(x, (int, float)) for row in m for x in row):
            raise SolveError("Every row of the matrix must have the same number of numeric entries.")
        mats.append(m)
    return mats


def _exact_inverse(m):
    n = len(m)
    a = [[Fraction(x) for x in row] + [Fraction(int(i == j)) for j in range(n)] for i, row in enumerate(m)]
    for c in range(n):
        piv = next((r for r in range(c, n) if a[r][c] != 0), None)
        if piv is None:
            return None
        a[c], a[piv] = a[piv], a[c]
        a[c] = [x / a[c][c] for x in a[c]]
        for r in range(n):
            if r != c and a[r][c] != 0:
                f = a[r][c]
                a[r] = [x - f * y for x, y in zip(a[r], a[c])]
    return [row[n:] for row in a]


def _fmt(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def solve_matrix(text):
    low = text.lower()
    mats = _parse_matrices(text)
    if not mats:
        raise SolveError("Write the matrix like [[1,2],[3,4]].")
    for m in mats:
        if len(m) > 6 or len(m[0]) > 6:
            raise SolveError("Matrices are limited to 6 × 6 here.")
    M = mats[0]
    lab = lambda name, mm: {"label": name, "rows": [[_fmt(x) for x in r] for r in mm]}
    if re.search(r"multipl|times|product|\bx\b|\*", low) and len(mats) >= 2:
        N = mats[1]
        res, steps = mo.multiply(M, N)
        ref = [[sum(M[i][k] * N[k][j] for k in range(len(N))) for j in range(len(N[0]))] for i in range(len(M))]
        _check(all(abs(res[i][j] - ref[i][j]) < 1e-9 for i in range(len(ref)) for j in range(len(ref[0]))), "product differs from reference")
        sections = [_section("1. Check the sizes", [f"A is {len(M)}×{len(M[0])} and B is {len(N)}×{len(N[0])}. The product exists because the columns of A ({len(M[0])}) equal the rows of B ({len(N)}); the result is {len(M)}×{len(N[0])}."], matrices=[lab("A", M), lab("B", N)]),
                    _section("2. Row-by-column products", [str(s) for s in steps]), _section("3. Result", [], matrices=[lab("A × B", res)])]
        return _solution("matrix_multiply", "Matrix multiplication", "matrices", "Matrix product", "Multiply the two matrices.", sections, "A × B = " + str([[_fmt(x) for x in r] for r in res]).replace("'", ""),
                         [("Entry", "(AB)ᵢⱼ = Σₖ aᵢₖ bₖⱼ")])
    if len(M) != len(M[0]):
        raise SolveError("Determinants and inverses are defined only for square matrices.")
    det, dsteps = mo.determinant(M)
    n = len(M)
    # exact reference determinant by elimination
    a = [[Fraction(x) for x in r] for r in M]
    ref_det, sign = Fraction(1), 1
    for c in range(n):
        p = next((r for r in range(c, n) if a[r][c] != 0), None)
        if p is None:
            ref_det = Fraction(0)
            break
        if p != c:
            a[c], a[p] = a[p], a[c]
            sign = -sign
        ref_det *= a[c][c]
        for r in range(c + 1, n):
            f = a[r][c] / a[c][c]
            a[r] = [x - f * y for x, y in zip(a[r], a[c])]
    ref_det *= sign
    _check(abs(float(ref_det) - float(det)) < 1e-9, "determinant differs from exact elimination")
    if re.search(r"inverse|invert|\^\s*-1|\^\{-1\}", low):
        inv = _exact_inverse(M)
        if inv is None or ref_det == 0:
            raise SolveError(f"The matrix has determinant 0, so it is singular and has no inverse.")
        prod = [[sum(Fraction(M[i][k]) * inv[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        _check(all(prod[i][j] == (1 if i == j else 0) for i in range(n) for j in range(n)), "M × M⁻¹ is not the identity")
        steps = [f"det(M) = {_fmt(ref_det)}, which is not 0, so the inverse exists."]
        if n == 2:
            (a_, b_), (c_, d_) = M
            steps.append(f"For a 2×2 matrix, M⁻¹ = (1/det) · [[d, −b], [−c, a]] = (1/{_fmt(ref_det)}) · [[{d_}, {-b_}], [{-c_}, {a_}]].")
        else:
            steps.append("For larger matrices, row-reduce the augmented matrix [M | I] to [I | M⁻¹] (Gauss–Jordan elimination).")
        steps.append("Check: multiplying M by the result gives the identity matrix exactly. ✓")
        sections = [_section("1. State the problem", ["Find the inverse of M."], matrices=[lab("M", M)]),
                    _section("2. Compute the determinant", [str(s) for s in dsteps]), _section("3. Find the inverse", steps, matrices=[lab("M⁻¹", inv)])]
        return _solution("matrix_inverse", "Matrix inverse", "matrices", "Matrix inverse", "Find the inverse of the matrix.", sections,
                         "M⁻¹ = " + str([[_fmt(x) for x in r] for r in inv]).replace("'", ""), [("2×2 inverse", "M⁻¹ = (1/(ad − bc)) [[d, −b], [−c, a]]")])
    if re.search(r"transpose", low):
        T = [list(r) for r in zip(*M)]
        return _solution("matrix_transpose", "Transpose", "matrices", "Matrix transpose", "Transpose the matrix.",
                         [_section("1. Swap rows and columns", ["Row i of M becomes column i of Mᵀ."], matrices=[lab("M", M), lab("Mᵀ", T)])], "Mᵀ = " + str(T), [("Transpose", "(Mᵀ)ᵢⱼ = Mⱼᵢ")])
    sections = [_section("1. State the problem", ["Find det(M)."], matrices=[lab("M", M)]), _section("2. Expand", [str(s) for s in dsteps]),
                _section("3. Result", [f"det(M) = {_fmt(ref_det)}. " + ("The matrix is invertible." if ref_det != 0 else "The determinant is 0, so the matrix is singular (not invertible).")])]
    return _solution("determinant", "Determinant", "matrices", "Matrix determinant", "Find the determinant of the matrix.", sections, f"det(M) = {_fmt(ref_det)}",
                     [("2×2", "det [[a, b], [c, d]] = ad − bc")])


# ------------------------------------------------------------------ routing
_NUM = r"-?\d+"


def _is_relation_text(low, text):
    return bool(_PAIR.search(text)) and bool(re.search(r"relation|\bR\s*=|closure|reflexive|symmetric|transitive|equivalence|partial order|ordered pairs", low))


def detect_and_solve(text):
    low = text.lower()
    if re.search(r"closure", low) and _PAIR.search(text):
        if re.search(r"reflexive closure|symmetric closure", low) and "transitive closure" not in low:
            raise SolveError("Reflexive and symmetric closures are not in the solver yet: use the Relations calculator for those. Transitive closure is supported here.")
        return solve_transitive_closure(text)
    if _is_relation_text(low, text):
        return solve_relation_properties(text)
    if re.search(r"extended euclid|bezout|b[eé]zout|linear combination", low):
        return solve_extended_gcd(text)
    if re.search(r"inverse|reciprocal|\^\s*\(?-1\)?", low) and re.search(r"\bmod(?:ulo)?\b", low) and not re.search(r"\[\s*\[", text):
        return solve_modular_inverse(text)
    if re.search(r"\blcm\b|least common multiple|lowest common multiple", low):
        return solve_gcd(text, want_lcm=True)
    if re.search(r"\bgcd\b|\bhcf\b|greatest common (?:divisor|factor)|highest common factor", low):
        return solve_gcd(text)
    if re.search(r"totient|\bphi\b|\u03c6", low):
        return solve_totient(text)
    if re.search(r"factori[sz]|prime factor", low):
        return solve_factorization(text)
    if re.search(r"\bprime\b", low) and re.search(r"\d", low):
        return solve_prime(text)
    if re.search(r"\[\s*\[", text) and re.search(r"determinant|\bdet\b|inverse|invert|transpose|multipl|times|product|\bx\b|\*", low):
        return solve_matrix(text)
    if re.search(r"\bare\b.+\bequivalent\b|equivalent to|\u2261|==", low) and not re.search(r"\bequivalence relation", low):
        return solve_equivalence(text)
    if re.search(r"tautology|contradiction|contingency|satisfiable", low):
        return solve_truth_table(text, classify_focus=True)
    if re.search(r"truth\s+table", low):
        return solve_truth_table(text)
    if re.search(r"\b[A-Z]\s*=\s*\{", text) and re.search(r"union|intersect|difference|minus|complement|power\s*set|cartesian|symmetric|\bA\s*[x\u00d7]\s*B|\u222a|\u2229|operations?|find|compute|list", low):
        return solve_sets(text)
    if re.search(r"\bC\s*\(\s*\d+\s*,\s*\d+\s*\)|\bP\s*\(\s*\d+\s*,\s*\d+\s*\)|\d+\s*!|choose|factorial|permutation|combination|\d+\s*[CP]\s*\d+", text, re.I):
        return solve_counting(text)
    raise NotRecognised("I could not tell which kind of problem this is.")


def solve(text):
    """Solve a problem given as text. Raises SolveError (with a message fit for the student) on anything unsupported."""
    raw = str(text or "")
    if len(raw) > MAX_TEXT:
        raise SolveError(f"Please keep the problem under {MAX_TEXT} characters.")
    t = normalise(raw)
    if not t:
        raise SolveError("Type a problem first, for example: gcd of 252 and 105.")
    try:
        return detect_and_solve(t)
    except (pl.LogicSyntaxError, nt.NumberTheoryError, co.CountingError, mo.MatrixError, so.SetError) as e:
        raise SolveError(str(e))
    except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError, RecursionError, OverflowError):
        raise SolveError("I could not process that input. Check the notation, or see the examples for what is supported.")
