"""Counting module: factorial, permutation, combination, addition/product rule, pigeonhole."""
import math


class CountingError(Exception):
    pass


def factorial(n):
    if n < 0:
        raise CountingError("Factorial undefined for negative numbers")
    return math.factorial(n)


def permutation(n, r):
    if r > n or n < 0 or r < 0:
        raise CountingError("Require 0 <= r <= n")
    return math.factorial(n) // math.factorial(n - r)


def combination(n, r):
    if r > n or n < 0 or r < 0:
        raise CountingError("Require 0 <= r <= n")
    return math.comb(n, r)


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
