"""Counting module: factorial, permutation, combination, addition/product rule, pigeonhole."""
import math


class CountingError(Exception):
    pass


MAX_N = 1000   # 1000! has 2,568 digits: large enough for any coursework, small enough to answer instantly


def _check_n(*values):
    for v in values:
        if v > MAX_N:
            raise CountingError(f"Please use values up to {MAX_N:,}; larger inputs would produce unreadably long results.")


def factorial(n):
    if n < 0:
        raise CountingError("Factorial undefined for negative numbers")
    _check_n(n)
    result = math.factorial(n)
    if n <= 1:
        steps = [f"By definition, 0! = 1! = 1, so {n}! = 1."]
    else:
        expansion = " \u00d7 ".join(str(i) for i in range(n, 0, -1))
        steps = [
            f"Write out the definition: {n}! = {n} \u00d7 ({n}-1) \u00d7 ... \u00d7 1.",
            f"Expand every factor: {n}! = {expansion}.",
            f"Multiply left to right to get {n}! = {result}.",
        ]
    return {"n": n, "result": result, "steps": steps}


def permutation(n, r):
    if r > n or n < 0 or r < 0:
        raise CountingError("Require 0 <= r <= n")
    _check_n(n)
    result = math.factorial(n) // math.factorial(n - r)
    if r == 0:
        steps = [f"P({n},0) = 1 \u2014 there is exactly one way to arrange zero items (do nothing)."]
    else:
        chain = " \u00d7 ".join(str(n - i) for i in range(r))
        steps = [
            f"Formula (easy method \u2014 no need to expand full factorials): "
            f"P(n,r) = n \u00d7 (n-1) \u00d7 ... \u00d7 (n-r+1), using exactly r descending factors.",
            f"Here n={n}, r={r}, so start at {n} and multiply {r} descending numbers: {chain}.",
            f"Multiply them together: P({n},{r}) = {chain} = {result}.",
        ]
    return {"n": n, "r": r, "result": result,
            "formula": f"P({n},{r}) = {n}!/({n}-{r})! = {result}", "steps": steps}


def combination(n, r):
    if r > n or n < 0 or r < 0:
        raise CountingError("Require 0 <= r <= n")
    _check_n(n)
    result = math.comb(n, r)
    r_eff = min(r, n - r)  # smaller side keeps the "easy method" short
    if r_eff == 0:
        steps = [f"C({n},{r}) = 1 \u2014 there is exactly one way to choose all or none of the items."]
    else:
        top_chain = " \u00d7 ".join(str(n - i) for i in range(r_eff))
        bottom = " \u00d7 ".join(str(i) for i in range(r_eff, 0, -1))
        steps = [
            "Formula (easy method): C(n,r) = [n \u00d7 (n-1) \u00d7 ... \u00d7 (n-r+1)] / r!. "
            f"Choosing r={r} out of n={n} is the same as choosing the other {n - r}, "
            f"so use whichever of r or n-r is smaller \u2014 here that's {r_eff}.",
            f"Top (r_eff={r_eff} descending factors starting at n={n}): {top_chain}.",
            f"Bottom ({r_eff}!): {bottom}.",
            f"Divide: C({n},{r}) = ({top_chain}) / ({bottom}) = {result}.",
        ]
    return {"n": n, "r": r, "result": result,
            "formula": f"C({n},{r}) = {n}!/({r}!({n}-{r})!) = {result}", "steps": steps}


def addition_rule(task_sizes):
    """Mutually exclusive tasks: total ways = sum of each task's ways."""
    total = sum(task_sizes)
    return {"tasks": task_sizes, "total": total,
            "explanation": f"Sum rule: {' + '.join(str(t) for t in task_sizes)} = {total}"}


def product_rule(task_sizes):
    """Sequential independent tasks: total ways = product."""
    total = 1
    for t in task_sizes:
        total *= t
    return {"tasks": task_sizes, "total": total,
            "explanation": f"Product rule: {' \u00d7 '.join(str(t) for t in task_sizes)} = {total}"}


def pigeonhole(pigeons, holes):
    if holes <= 0:
        raise CountingError("Number of holes must be positive")
    min_in_one_hole = math.ceil(pigeons / holes)
    guaranteed = min_in_one_hole >= 2
    return {
        "pigeons": pigeons,
        "holes": holes,
        "min_guaranteed_in_some_hole": min_in_one_hole,
        "explanation": (
            f"By the Pigeonhole Principle, distributing {pigeons} pigeons into {holes} holes "
            f"guarantees at least one hole contains \u2308{pigeons}/{holes}\u2309 = {min_in_one_hole} pigeon(s)."
        )
    }
