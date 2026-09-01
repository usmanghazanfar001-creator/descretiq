"""Probability engine: sample spaces, conditional probability, Bayes' theorem,
expected value and variance for discrete distributions."""


class ProbabilityError(Exception):
    pass


def event_probability(favorable, total):
    if total <= 0:
        raise ProbabilityError("Total outcomes must be positive.")
    if favorable < 0 or favorable > total:
        raise ProbabilityError("Favorable outcomes must be between 0 and the total.")
    p = favorable / total
    steps = [f"P(E) = favorable / total = {favorable} / {total} = {p}"]
    return {"probability": p, "steps": steps}


def conditional_probability(p_a_and_b, p_b):
    if p_b <= 0:
        raise ProbabilityError("P(B) must be positive to condition on B.")
    if not (0 <= p_a_and_b <= 1) or not (0 <= p_b <= 1):
        raise ProbabilityError("Probabilities must be between 0 and 1.")
    if p_a_and_b > p_b + 1e-9:
        raise ProbabilityError("P(A \u2229 B) cannot exceed P(B).")
    p = p_a_and_b / p_b
    steps = [f"P(A|B) = P(A\u2229B) / P(B) = {p_a_and_b} / {p_b} = {p}"]
    return {"probability": p, "steps": steps}


def check_independence(p_a, p_b, p_a_and_b, tol=1e-9):
    expected = p_a * p_b
    steps = [f"Independent iff P(A\u2229B) = P(A)\u00b7P(B): {p_a_and_b} vs {p_a}\u00d7{p_b} = {expected}"]
    independent = abs(p_a_and_b - expected) < 1e-6
    steps.append("Independent." if independent else "NOT independent (values differ).")
    return {"independent": independent, "expected_if_independent": expected, "steps": steps}


def bayes_theorem(p_b_given_a, p_a, p_b):
    """P(A|B) = P(B|A)*P(A) / P(B)"""
    if p_b <= 0:
        raise ProbabilityError("P(B) must be positive.")
    numerator = p_b_given_a * p_a
    p = numerator / p_b
    steps = [
        f"Bayes' Theorem: P(A|B) = P(B|A)\u00b7P(A) / P(B)",
        f"= ({p_b_given_a} \u00d7 {p_a}) / {p_b}",
        f"= {numerator} / {p_b}",
        f"= {p}",
    ]
    return {"probability": p, "steps": steps}


def bayes_theorem_partition(p_b_given_a, p_a, p_b_given_not_a, p_not_a=None):
    """Full-form Bayes using the law of total probability:
    P(B) = P(B|A)P(A) + P(B|A')P(A')"""
    if p_not_a is None:
        p_not_a = 1 - p_a
    p_b = p_b_given_a * p_a + p_b_given_not_a * p_not_a
    steps = [
        f"Law of total probability: P(B) = P(B|A)P(A) + P(B|A')P(A')",
        f"= ({p_b_given_a}\u00d7{p_a}) + ({p_b_given_not_a}\u00d7{p_not_a}) = {p_b}",
    ]
    result = bayes_theorem(p_b_given_a, p_a, p_b)
    steps += result["steps"]
    return {"probability": result["probability"], "p_b": p_b, "steps": steps}


def expected_value_variance(values, probabilities):
    if len(values) != len(probabilities):
        raise ProbabilityError("Values and probabilities must have the same length.")
    if not values:
        raise ProbabilityError("Provide at least one value.")
    total_p = sum(probabilities)
    if abs(total_p - 1) > 1e-6:
        raise ProbabilityError(f"Probabilities must sum to 1 (got {total_p}).")
    if any(p < 0 for p in probabilities):
        raise ProbabilityError("Probabilities cannot be negative.")

    ev = sum(v * p for v, p in zip(values, probabilities))
    ev_terms = " + ".join(f"({v}\u00d7{p})" for v, p in zip(values, probabilities))
    steps = [f"E[X] = \u03a3 x\u00b7P(x) = {ev_terms} = {ev}"]

    ev_x2 = sum((v ** 2) * p for v, p in zip(values, probabilities))
    variance = ev_x2 - ev ** 2
    steps.append(f"E[X\u00b2] = \u03a3 x\u00b2\u00b7P(x) = {ev_x2}")
    steps.append(f"Var(X) = E[X\u00b2] - (E[X])\u00b2 = {ev_x2} - {ev}\u00b2 = {variance}")
    std_dev = variance ** 0.5 if variance >= 0 else float("nan")
    steps.append(f"Standard deviation = \u221aVar(X) = {std_dev}")

    return {"expected_value": ev, "variance": variance, "std_dev": std_dev, "steps": steps}
