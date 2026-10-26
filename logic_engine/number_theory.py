"""Number Theory module: primality, factorization, gcd/lcm, extended Euclid, modular arithmetic, CRT."""


class NumberTheoryError(Exception):
    pass


def is_prime(n):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


def prime_factorization(n):
    if n < 1:
        raise NumberTheoryError("Factorization defined for positive integers")
    if n == 1:
        return {"n": 1, "factors": [], "factorization_str": "1"}
    original = n
    factors = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    if n > 1:
        factors.append(n)
    # build exponent string
    from collections import Counter
    c = Counter(factors)
    parts = [f"{p}^{e}" if e > 1 else f"{p}" for p, e in sorted(c.items())]
    return {"n": original, "factors": factors, "factorization_str": " \u00d7 ".join(parts)}


def gcd_steps(a, b):
    """Euclidean algorithm with step-by-step trace."""
    steps = []
    x, y = a, b
    while y != 0:
        q = x // y
        r = x % y
        steps.append({"a": x, "b": y, "q": q, "r": r, "eq": f"{x} = {q}\u00d7{y} + {r}"})
        x, y = y, r
    return {"gcd": x, "steps": steps}


def lcm(a, b):
    g = gcd_steps(a, b)["gcd"]
    return abs(a * b) // g if g != 0 else 0


def extended_gcd(a, b):
    """Returns (gcd, x, y) such that a*x + b*y = gcd, with step trace."""
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    steps = []
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
        steps.append({"q": q, "r": old_r, "s": old_s, "t": old_t})
    return {"gcd": old_r, "x": old_s, "y": old_t, "steps": steps,
            "identity": f"{a}\u00d7({old_s}) + {b}\u00d7({old_t}) = {old_r}"}


def modular_inverse(a, m):
    eg = extended_gcd(a, m)
    if eg["gcd"] != 1:
        raise NumberTheoryError(f"No modular inverse: gcd({a},{m}) = {eg['gcd']} \u2260 1")
    inv = eg["x"] % m
    return {"a": a, "m": m, "inverse": inv, "check": f"{a} \u00d7 {inv} mod {m} = {(a*inv) % m}"}


def congruence_check(a, b, m):
    return {"a": a, "b": b, "m": m, "congruent": (a - b) % m == 0,
            "explanation": f"{a} mod {m} = {a % m}, {b} mod {m} = {b % m}"}


def chinese_remainder_theorem(remainders, moduli):
    """Solve x = r_i (mod m_i) for pairwise coprime moduli."""
    if len(remainders) != len(moduli):
        raise NumberTheoryError("Remainders and moduli lists must be the same length")
    M = 1
    for m in moduli:
        M *= m
    x = 0
    steps = []
    for r, m in zip(remainders, moduli):
        Mi = M // m
        try:
            inv = modular_inverse(Mi % m, m)["inverse"]
        except NumberTheoryError as e:
            raise NumberTheoryError(f"CRT requires pairwise coprime moduli: {e}")
        term = r * Mi * inv
        x += term
        steps.append({"r": r, "m": m, "Mi": Mi, "inverse": inv, "term": term})
    solution = x % M
    return {"solution": solution, "modulus": M, "steps": steps,
            "explanation": f"x \u2261 {solution} (mod {M})"}


def linear_combination(a, b):
    """Express gcd(a,b) as a linear combination ax+by=gcd(a,b)."""
    return extended_gcd(a, b)
