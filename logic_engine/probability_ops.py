"""Probability engine: sample spaces, conditional probability, Bayes' theorem,
expected value and variance for discrete distributions.

All arithmetic is exact (fractions.Fraction), so 0.1 / 0.3 is exactly 1/3 and never 0.33333333333333337. Inputs may be
decimals ("0.25"), fractions ("1/4"), integers or floats; floats are read through their shortest decimal text, so a
float 0.1 means one tenth. Each result keeps the original float `probability` and adds `fraction`, `percent` and a
ready-to-print `display`.
"""
import math
from decimal import Decimal
from fractions import Fraction


class ProbabilityError(Exception):
    pass


# ------------------------------------------------------------------ helpers
def _fr(x):
    """Any number-like input -> exact Fraction."""
    if isinstance(x, Fraction):
        return x
    if isinstance(x, bool):
        raise ProbabilityError("Enter a number, not true/false.")
    if isinstance(x, int):
        return Fraction(x)
    if isinstance(x, float):
        if not math.isfinite(x):
            raise ProbabilityError("Numbers must be finite.")
        return Fraction(repr(x))
    text = str(x).strip()
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        raise ProbabilityError("Could not read that number. Use a decimal such as 0.25 or a fraction such as 1/4.") from None


def _terminating(fr):
    d = fr.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    return d == 1


def _approx(fr):
    """About four significant digits, without scientific notation."""
    x = float(fr)
    if x == 0:
        return "0"
    digits = max(0, 3 - math.floor(math.log10(abs(x))))
    text = f"{x:.{digits}f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def _num(fr):
    """Exact text: integers and terminating decimals as decimals, everything else as a fraction."""
    if fr.denominator == 1:
        return str(fr.numerator)
    if _terminating(fr):
        text = format(Decimal(fr.numerator) / Decimal(fr.denominator), "f")
        return text.rstrip("0").rstrip(".") if "." in text else text
    return f"{fr.numerator}/{fr.denominator}"


def _val(fr):
    """Exact value, plus a decimal approximation when it is not a terminating decimal: '1/6 ≈ 0.1667'."""
    exact = _num(fr)
    return exact if _terminating(fr) else f"{exact} \u2248 {_approx(fr)}"


def _pct(fr):
    return _approx(fr * 100) + "%"


def _prob(x, name):
    p = _fr(x)
    if not (0 <= p <= 1):
        raise ProbabilityError(f"{name} must be between 0 and 1 (got {_num(p)}).")
    return p


def _result(p, steps, **extra):
    out = {"probability": float(p), "fraction": f"{p.numerator}/{p.denominator}", "percent": _pct(p),
           "display": _val(p) + f" ({_pct(p)})", "steps": steps}
    out.update(extra)
    return out


# ------------------------------------------------------------------ operations
def event_probability(favorable, total):
    f, t = _fr(favorable), _fr(total)
    if t <= 0:
        raise ProbabilityError("Total outcomes must be positive.")
    if f < 0 or f > t:
        raise ProbabilityError("Favorable outcomes must be between 0 and the total.")
    p = f / t
    steps = [f"P(E) = favorable / total = {_num(f)} / {_num(t)} = {_val(p)}"]
    return _result(p, steps)


def conditional_probability(p_a_and_b, p_b):
    ab, b = _prob(p_a_and_b, "P(A\u2229B)"), _prob(p_b, "P(B)")
    if b <= 0:
        raise ProbabilityError("P(B) must be positive to condition on B.")
    if ab > b:
        raise ProbabilityError("P(A \u2229 B) cannot exceed P(B).")
    p = ab / b
    steps = [f"P(A|B) = P(A\u2229B) / P(B) = {_num(ab)} / {_num(b)} = {_val(p)}"]
    return _result(p, steps)


def check_independence(p_a, p_b, p_a_and_b, tol=Fraction(1, 10 ** 6)):
    a, b, ab = _prob(p_a, "P(A)"), _prob(p_b, "P(B)"), _prob(p_a_and_b, "P(A\u2229B)")
    if ab > min(a, b):
        raise ProbabilityError("P(A \u2229 B) cannot exceed P(A) or P(B).")
    expected = a * b
    steps = [f"Independent iff P(A\u2229B) = P(A)\u00b7P(B). Here P(A)\u00b7P(B) = {_num(a)} \u00d7 {_num(b)} = {_num(expected)}, "
             f"and P(A\u2229B) = {_num(ab)}."]
    exact = ab == expected
    independent = exact or abs(ab - expected) <= tol
    if exact:
        steps.append("The two values are equal, so the events are independent.")
    elif independent:
        steps.append("The values agree to within rounding, so the events are treated as independent.")
    else:
        steps.append(f"The values differ by {_num(abs(ab - expected))}, so the events are NOT independent.")
    return {"independent": independent, "expected_if_independent": float(expected), "steps": steps}


def bayes_theorem(p_b_given_a, p_a, p_b):
    """P(A|B) = P(B|A)*P(A) / P(B)"""
    ba, a, b = _prob(p_b_given_a, "P(B|A)"), _prob(p_a, "P(A)"), _prob(p_b, "P(B)")
    if b <= 0:
        raise ProbabilityError("P(B) must be positive.")
    numerator = ba * a
    if numerator > b:
        raise ProbabilityError(f"These values are impossible: P(A\u2229B) = P(B|A)\u00b7P(A) = {_num(numerator)} exceeds P(B) = {_num(b)}.")
    p = numerator / b
    steps = [
        "Bayes' Theorem: P(A|B) = P(B|A)\u00b7P(A) / P(B)",
        f"= ({_num(ba)} \u00d7 {_num(a)}) / {_num(b)}",
        f"= {_num(numerator)} / {_num(b)}",
        f"= {_val(p)}",
    ]
    return _result(p, steps)


def _natural_frequencies(p_a, p_ba, p_bna):
    """The same calculation as counts of people: 'out of N cases...'. None if no tidy population size exists."""
    for n in (100, 1000, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7):
        a = n * p_a
        ab = a * p_ba
        na = n * (1 - p_a)
        nab = na * p_bna
        if all(x.denominator == 1 for x in (a, ab, na, nab)):
            a, ab, na, nab = int(a), int(ab), int(na), int(nab)
            tot = ab + nab
            if tot == 0:
                return None
            share = Fraction(ab, tot)
            return [
                f"Imagine {n:,} cases.",
                f"{a:,} of them have A (that is P(A) = {_num(p_a)}); {na:,} do not.",
                f"Of the {a:,} with A, {ab:,} also have B (a fraction {_num(p_ba)}).",
                f"Of the {na:,} without A, {nab:,} have B (a fraction {_num(p_bna)}).",
                f"Everyone with B: {ab:,} + {nab:,} = {tot:,}. Only {ab:,} of those {tot:,} have A, so P(A|B) = {ab:,}/{tot:,} = {_val(share)}.",
            ]
    return None


def bayes_theorem_partition(p_b_given_a, p_a, p_b_given_not_a, p_not_a=None):
    """Full-form Bayes using the law of total probability:
    P(B) = P(B|A)P(A) + P(B|A')P(A')"""
    ba, a, bna = _prob(p_b_given_a, "P(B|A)"), _prob(p_a, "P(A)"), _prob(p_b_given_not_a, "P(B|A')")
    if p_not_a is None:
        na = 1 - a
    else:
        na = _prob(p_not_a, "P(A')")
        if a + na != 1:
            raise ProbabilityError("A and A' must partition the outcomes, so P(A) + P(A') must equal 1.")
    t1, t2 = ba * a, bna * na
    p_b = t1 + t2
    if p_b <= 0:
        raise ProbabilityError("P(B) comes out as 0, so P(A|B) is undefined. Check that P(B|A) and P(B|A') are not both 0.")
    steps = [
        "Law of total probability: P(B) = P(B|A)\u00b7P(A) + P(B|A')\u00b7P(A')",
        f"= ({_num(ba)} \u00d7 {_num(a)}) + ({_num(bna)} \u00d7 {_num(na)}) = {_num(t1)} + {_num(t2)} = {_num(p_b)}",
    ]
    steps += bayes_theorem(ba, a, p_b)["steps"]
    p = t1 / p_b
    out = _result(p, steps, p_b=float(p_b), p_a_and_b=float(t1))
    freq = _natural_frequencies(a, ba, bna)
    if freq:
        out["natural_frequencies"] = freq
    return out


def expected_value_variance(values, probabilities):
    values = [_fr(v) for v in values]
    probs = [_fr(p) for p in probabilities]
    if len(values) != len(probs):
        raise ProbabilityError("Values and probabilities must have the same length.")
    if not values:
        raise ProbabilityError("Provide at least one value.")
    if any(p < 0 for p in probs):
        raise ProbabilityError("Probabilities cannot be negative.")
    if any(p > 1 for p in probs):
        raise ProbabilityError("Each probability must be at most 1.")
    total_p = sum(probs)
    if abs(total_p - 1) > Fraction(1, 10 ** 6):
        raise ProbabilityError(f"Probabilities must sum to 1 (got {_num(total_p)}).")

    ev = sum(v * p for v, p in zip(values, probs))
    ev_terms = " + ".join(f"({_num(v)}\u00d7{_num(p)})" for v, p in zip(values, probs))
    steps = []
    if total_p != 1:
        steps.append(f"The probabilities sum to {_num(total_p)}, which is 1 within rounding; the calculation uses them as entered.")
    steps.append(f"E[X] = \u03a3 x\u00b7P(x) = {ev_terms} = {_val(ev)}")

    ev_x2 = sum(v * v * p for v, p in zip(values, probs))
    variance = ev_x2 - ev * ev
    steps.append(f"E[X\u00b2] = \u03a3 x\u00b2\u00b7P(x) = {_val(ev_x2)}")
    steps.append(f"Var(X) = E[X\u00b2] \u2212 (E[X])\u00b2 = {_num(ev_x2)} \u2212 ({_num(ev)})\u00b2 = {_val(variance)}")
    std_dev = math.sqrt(variance) if variance >= 0 else float("nan")
    root = None
    if variance >= 0 and variance.numerator >= 0:
        rn, rd = math.isqrt(variance.numerator), math.isqrt(variance.denominator)
        if rn * rn == variance.numerator and rd * rd == variance.denominator:
            root = Fraction(rn, rd)
    steps.append(f"Standard deviation = \u221aVar(X) = {_val(root) if root is not None else _approx(Fraction(std_dev))}")

    return {"expected_value": float(ev), "variance": float(variance), "std_dev": std_dev,
            "expected_value_exact": _val(ev), "variance_exact": _val(variance), "steps": steps}
