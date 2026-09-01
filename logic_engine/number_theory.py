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


def euler_totient(n):
    """Euler's totient \u03c6(n): count of integers in [1,n] coprime to n.
    Computed from the prime factorization: \u03c6(n) = n * \u220f(1 - 1/p) over
    each distinct prime p dividing n, with the multiplication trace shown."""
    if n < 1:
        raise NumberTheoryError("Euler's totient is defined for positive integers")
    if n == 1:
        return {"n": 1, "phi": 1, "distinct_primes": [], "steps": ["\u03c6(1) = 1 by definition."]}
    fact = prime_factorization(n)
    distinct_primes = sorted(set(fact["factors"]))
    result = n
    steps = [f"n = {n} = {fact['factorization_str']}", f"Distinct prime factors: {distinct_primes}"]
    for p in distinct_primes:
        before = result
        result = result * (p - 1) // p
        steps.append(f"\u00d7 (1 - 1/{p}): {before} \u00d7 ({p}-1)/{p} = {result}")
    return {"n": n, "phi": result, "distinct_primes": distinct_primes, "steps": steps}


def _modexp_steps(base, exp, mod):
    """Fast modular exponentiation (repeated squaring) with a full step
    trace, rather than just returning pow(base, exp, mod)."""
    steps = []
    result = 1
    b = base % mod
    e = exp
    bit_pos = 0
    while e > 0:
        bit = e & 1
        if bit:
            new_result = (result * b) % mod
            steps.append(f"Bit {bit_pos} of exponent is 1: result = {result} \u00d7 {b} mod {mod} = {new_result}")
            result = new_result
        new_b = (b * b) % mod
        if e > 1:
            steps.append(f"Square base: {b}\u00b2 mod {mod} = {new_b}")
        b = new_b
        e >>= 1
        bit_pos += 1
    return result, steps


def fermats_little_theorem_check(a, p):
    """Verifies a^(p-1) \u2261 1 (mod p) for prime p with gcd(a,p)=1, via
    fast modular exponentiation with a full step trace. Requires p to
    actually be prime, since the theorem doesn't apply otherwise."""
    if not is_prime(p):
        raise NumberTheoryError(f"Fermat's Little Theorem requires p to be prime; {p} is not prime.")
    if a % p == 0:
        raise NumberTheoryError(f"Fermat's Little Theorem requires gcd(a,p)=1; "
                                 f"{a} is a multiple of {p}.")
    result, steps = _modexp_steps(a, p - 1, p)
    return {
        "a": a, "p": p, "exponent": p - 1,
        "result": result, "holds": result == 1,
        "steps": steps,
        "statement": f"{a}^{p - 1} mod {p} = {result}",
    }


def eulers_theorem_check(a, n):
    """Verifies a^\u03c6(n) \u2261 1 (mod n) for gcd(a,n)=1 (Euler's generalization
    of Fermat's Little Theorem to any modulus, not just primes)."""
    if n < 1:
        raise NumberTheoryError("Euler's theorem requires a positive modulus n")
    g = gcd_steps(a, n)["gcd"]
    if g != 1:
        raise NumberTheoryError(f"Euler's theorem requires gcd(a,n)=1; gcd({a},{n}) = {g}.")
    phi = euler_totient(n)
    result, steps = _modexp_steps(a, phi["phi"], n)
    return {
        "a": a, "n": n, "phi_n": phi["phi"], "phi_steps": phi["steps"],
        "result": result, "holds": result == 1,
        "steps": steps,
        "statement": f"{a}^\u03c6({n}) = {a}^{phi['phi']} mod {n} = {result}",
    }
