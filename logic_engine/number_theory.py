"""Number Theory module: primality, factorization, gcd/lcm, extended Euclid, modular arithmetic, CRT."""


class NumberTheoryError(Exception):
    pass


MAX_NT_INPUT = 10 ** 19   # keeps every number-theory request fast on a shared server (and results readable)
_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)   # deterministic for every n < 3.3 * 10**24


def _check_size(n):
    if abs(n) > MAX_NT_INPUT:
        raise NumberTheoryError(f"Please use numbers up to {MAX_NT_INPUT:,} (10^19); larger inputs are not supported.")


def is_prime(n):
    """Deterministic Miller-Rabin (exact for all n < 3.3e24, so exact for everything we accept)."""
    _check_size(n)
    if n < 2:
        return False
    for p in _MR_BASES:
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in _MR_BASES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _pollard_rho(n):
    """Return a non-trivial factor of the composite n (Brent-style cycle finding)."""
    from math import gcd
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        x = y = 2
        d = 1
        f = lambda v: (v * v + c) % n
        while d == 1:
            x = f(x)
            y = f(f(y))
            d = gcd(abs(x - y), n)
        if d != n:
            return d
        c += 1


def prime_factorization(n):
    if n < 1:
        raise NumberTheoryError("Factorization defined for positive integers")
    _check_size(n)
    if n == 1:
        return {"n": 1, "factors": [], "factorization_str": "1"}
    original = n
    factors = []
    for d in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):      # strip small primes quickly
        while n % d == 0:
            factors.append(d)
            n //= d
    stack = [n] if n > 1 else []
    while stack:                                               # split the rest with Miller-Rabin + Pollard's rho
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            factors.append(m)
            continue
        f = _pollard_rho(m)
        stack.extend((f, m // f))
    factors.sort()
    # build exponent string
    from collections import Counter
    c = Counter(factors)
    parts = [f"{p}^{e}" if e > 1 else f"{p}" for p, e in sorted(c.items())]
    return {"n": original, "factors": factors, "factorization_str": " \u00d7 ".join(parts)}


def gcd_steps(a, b):
    """Euclidean algorithm with step-by-step trace."""
    steps = []
    # gcd(a, b) = gcd(|a|, |b|) and is never negative. Running the algorithm on signed values (floor division)
    # produced negative results such as gcd(410, -108) = -2.
    x, y = abs(a), abs(b)
    while y != 0:
        q = x // y
        r = x % y
        steps.append({"a": x, "b": y, "q": q, "r": r, "eq": f"{x} = {q}\u00d7{y} + {r}"})
        x, y = y, r
    return {"gcd": x, "steps": steps}


# Largest |input| for which the step-by-step explanation is produced. Euclid needs at most about 5 steps per digit, so
# this keeps the numbered list to a few hundred lines; the plain GCD result above it is not limited.
EXPLAIN_LIMIT = 10 ** 60


def gcd_explained(a, b):
    """Teaching version of the Euclidean algorithm, built entirely from the inputs.

    Every step is written a = b \u00d7 q + r with 0 <= r < b. Think of the chain of remainders r0, r1, r2, ... where r0 is
    the larger number, r1 the smaller, and each later term is the remainder of the two before it. The chain stops at 0 and
    the GCD is the last non-zero term. (If the very first division is exact, that term is the smaller input itself.)
    Negative inputs use their absolute values, a smaller first number is swapped, and a zero input needs no division.
    """
    for v in (a, b):
        if isinstance(v, bool) or not isinstance(v, int):
            raise NumberTheoryError("a and b must be whole numbers.")
    x, y = abs(a), abs(b)
    if max(x, y) > EXPLAIN_LIMIT:
        raise NumberTheoryError("These numbers are too large to explain step by step (limit: 60 digits). The GCD above is still exact.")

    notes = []
    if a < 0 or b < 0:
        notes.append(f"GCD ignores signs, so we use the absolute values: gcd({a}, {b}) = gcd({x}, {y}).")
    swapped = x < y
    if swapped:
        notes.append(f"{x} is smaller than {y}, so we swap them: the larger number is always divided first "
                     f"(gcd({x}, {y}) = gcd({y}, {x})).")
        x, y = y, x
    big, small = x, y                                  # big >= small >= 0

    out = {"a": a, "b": b, "dividend": big, "divisor": small, "used_absolute": a < 0 or b < 0, "swapped": swapped,
           "notes": notes, "steps": [], "chain": [], "undefined": False}

    if big == 0:                                       # gcd(0, 0)
        out.update(gcd=0, undefined=True, zero_case=True)
        out["notes"].append("Every integer divides 0, so two zeros have no greatest common divisor. Calculators conventionally "
                            "report gcd(0, 0) = 0. Enter at least one non-zero number for a meaningful GCD.")
        out["explanation"] = []
        return out

    if small == 0:                                     # gcd(n, 0) = n: dividing by zero is not allowed, so nothing to divide
        out.update(gcd=big, zero_case=True, chain=[f"gcd({big}, 0) = {big}"])
        out["notes"].append(f"One of the numbers is 0. Division by 0 is not allowed, so the algorithm stops immediately.")
        out["explanation"] = [
            f"Every integer divides 0 (0 = {big} \u00d7 0), so the common divisors of {big} and 0 are exactly the divisors of {big}.",
            f"The greatest divisor of {big} is {big} itself, so gcd({big}, 0) = {big}."]
        return out

    n, u, v = 0, big, small
    chain = []
    while v != 0:
        n += 1
        q, r = divmod(u, v)
        out["steps"].append({"n": n, "a": u, "b": v, "q": q, "r": r, "eq": f"{u} = {v} \u00d7 {q} + {r}",
                             "check": f"{v} \u00d7 {q} + {r} = {v * q + r}"})
        chain.append(f"gcd({u}, {v}) = gcd({v}, {r})")
        u, v = v, r
    out.update(gcd=u, zero_case=False, chain=chain)

    last = out["steps"][-1]
    first_exact = len(out["steps"]) == 1
    why = [
        f"Key fact: if a = b \u00d7 q + r, then a and b have exactly the same common divisors as b and r. Any number that divides "
        f"a and b also divides r = a \u2212 b \u00d7 q, and any number that divides b and r also divides a = b \u00d7 q + r. "
        f"So gcd(a, b) = gcd(b, r).",
        "Applying this at every step keeps the GCD unchanged while the numbers get smaller: " + " ; ".join(chain) + ".",
        f"Each remainder is smaller than the divisor (0 \u2264 r < b), so the remainders keep shrinking and must reach 0.",
    ]
    if first_exact:
        why.append(f"Here the first division is exact ({last['eq']}): {last['b']} divides {last['a']} with nothing left over, "
                   f"so {last['b']} is the greatest number dividing both. The GCD is {u}.")
    else:
        prev = out["steps"][-2]
        why.append(f"In the last step {last['eq']}, the remainder is 0, so {last['b']} divides {last['a']} exactly and "
                   f"gcd({last['a']}, {last['b']}) = {last['b']}. That {last['b']} is the last non-zero remainder "
                   f"(it came from step {prev['n']}: {prev['eq']}), which is why the last non-zero remainder is the GCD.")
    out["explanation"] = why
    return out


def gcd_bezout_summary(a, b):
    """Bezout's identity for the GCD panel: gcd = x*a + y*b. Uses the same iteration as extended_gcd() (so both calculators
    give the same x and y) but none of its worked-text tree, whose size grows ~1.6x per division step.
    Returns None when there is nothing meaningful to show (gcd(0, 0), or numbers beyond the explanation limit)."""
    if isinstance(a, bool) or isinstance(b, bool) or not isinstance(a, int) or not isinstance(b, int):
        return None
    if (a == 0 and b == 0) or max(abs(a), abs(b)) > EXPLAIN_LIMIT:
        return None
    g, x, y = _egcd_raw(abs(a), abs(b))                 # O(steps) and tiny, for any input size
    x, y = x * (-1 if a < 0 else 1), y * (-1 if b < 0 else 1)
    assert a * x + b * y == g
    out = {"gcd": g, "x": x, "y": y, "identity": f"{g} = ({x})({a}) + ({y})({b})",
           "verification": f"{a}\u00d7({x}) + {b}\u00d7({y}) = {g}", "inverse_note": None}
    m = abs(b)
    if g == 1 and a != 0 and m > 1:
        inv = x % m
        out["inverse"] = inv
        out["inverse_note"] = (f"Because the GCD is 1, {inv} is the inverse of {a} modulo {m}: "
                               f"{a} \u00d7 {inv} = {a * inv} leaves remainder 1 when divided by {m}.")
    return out


def lcm(a, b):
    g = gcd_steps(a, b)["gcd"]
    return abs(a * b) // g if g != 0 else 0


def _egcd_raw(a, b):
    """Plain extended Euclid on two (possibly signed) integers, no step trace.
    Returns (gcd, x, y) such that a*x + b*y = gcd. Internal helper used by
    modular_inverse-style computations and by the CRT solver."""
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    return old_r, old_s, old_t


class _Leaf:
    __slots__ = ("idx", "value")

    def __init__(self, idx, value):
        self.idx = idx
        self.value = value


class _Sub:
    """Represents left - q*(right)."""
    __slots__ = ("q", "left", "right")

    def __init__(self, q, left, right):
        self.q = q
        self.left = left
        self.right = right


def _render_node(node):
    if isinstance(node, _Leaf):
        return str(node.value)
    return f"{_render_node(node.left)} - {node.q}\u00d7({_render_node(node.right)})"


def _collect_leaves(node, out):
    if isinstance(node, _Leaf):
        out.append(node)
    else:
        _collect_leaves(node.left, out)
        _collect_leaves(node.right, out)


# The worked back-substitution in extended_gcd() repeats earlier lines inside later ones, so its text grows about 1.6x per
# division step (65 KB at 16 steps, 26 MB at 28, out of memory soon after). 20 steps is ~0.5 MB and covers every
# textbook-sized pair; plain x, y for bigger numbers is still available through gcd_bezout_summary / modular_inverse.
MAX_BACKSUB_STEPS = 20


def extended_gcd(a, b, worked=True):
    """Extended Euclidean Algorithm.

    Computes gcd(a, b) together with Bezout coefficients x, y such that
    a*x + b*y = gcd(a, b), the full forward Euclidean-division trace, and a
    fully worked back-substitution (each remainder rewritten in terms of the
    two remainders before it, substituted back up to the original a and b).

    Handles a == 0, b == 0 (but not both), a < b, equal a and b, and
    negative inputs. gcd(0, 0) is undefined and raises NumberTheoryError.

    worked=False skips the back-substitution text (which is what grows with the number of steps) and its step limit; the
    division steps, x, y and the identity are still returned. Use it when only the numbers are needed.
    """
    if not isinstance(a, int) or not isinstance(b, int):
        raise NumberTheoryError("a and b must be integers")
    if a == 0 and b == 0:
        raise NumberTheoryError("gcd(0, 0) is undefined")
    u, v, n_steps = abs(a), abs(b), 0
    while v:
        u, v = v, u % v
        n_steps += 1
    if worked and n_steps > MAX_BACKSUB_STEPS:
        raise NumberTheoryError(f"These numbers need {n_steps} division steps. The worked back-substitution is limited to "
                                f"{MAX_BACKSUB_STEPS} steps so the page stays readable; try smaller numbers.")

    sign_a = -1 if a < 0 else 1
    sign_b = -1 if b < 0 else 1
    aa, bb = abs(a), abs(b)

    swapped = False
    if aa < bb:
        aa, bb = bb, aa
        swapped = True

    # Run the classic (non-negative) extended Euclidean algorithm on aa >= bb,
    # recording every division step for display.
    old_r, r = aa, bb
    old_s, s = 1, 0
    old_t, t = 0, 1
    division_steps = []
    r_values = {0: aa, 1: bb}
    while r != 0:
        q = old_r // r
        rem = old_r - q * r
        division_steps.append({
            "dividend": old_r, "divisor": r, "quotient": q, "remainder": rem,
            "eq": f"{old_r} = {q} \u00d7 {r} + {rem}",
        })
        r_values[len(division_steps) + 1] = rem
        old_r, r = r, rem
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t

    gcd = old_r
    X, Y = old_s, old_t  # aa*X + bb*Y = gcd
    if swapped:
        X, Y = Y, X  # now aa(original bb)*Y ... -> corresponds back to a,b order
    x = X * sign_a
    y = Y * sign_b

    L = len(division_steps)
    trivial = L <= 1
    trivial_note = None
    back_substitution_lines = []

    if L == 0:
        # bb was 0 to begin with: gcd(a, 0) = |a| (or symmetric case), trivially.
        trivial_note = (
            f"One of the numbers is 0, so gcd({aa}, {bb}) = {gcd} directly "
            f"\u2014 no division steps are needed."
        )
    elif L == 1:
        trivial_note = (
            f"{division_steps[0]['divisor']} divides {division_steps[0]['dividend']} "
            f"evenly, so gcd = {gcd} is reached in a single step; no back-substitution "
            f"is needed."
        )
    elif worked:
        # Build the nested back-substitution tree, starting from the relation
        # that produced the gcd itself: r_L = r_{L-2} - q_{L-2} * r_{L-1}.
        root = _Sub(
            q=division_steps[L - 2]["quotient"],
            left=_Leaf(L - 2, r_values[L - 2]),
            right=_Leaf(L - 1, r_values[L - 1]),
        )
        back_substitution_lines.append(f"{gcd} = {_render_node(root)}")

        while True:
            leaves = []
            _collect_leaves(root, leaves)
            expandable = [lf for lf in leaves if lf.idx >= 2]
            if not expandable:
                break
            max_idx = max(lf.idx for lf in expandable)

            def _expand(node):
                if isinstance(node, _Leaf):
                    if node.idx == max_idx:
                        step = division_steps[max_idx - 2]
                        return _Sub(
                            q=step["quotient"],
                            left=_Leaf(max_idx - 2, r_values[max_idx - 2]),
                            right=_Leaf(max_idx - 1, r_values[max_idx - 1]),
                        )
                    return node
                return _Sub(node.q, _expand(node.left), _expand(node.right))

            root = _expand(root)
            back_substitution_lines.append(f"{gcd} = {_render_node(root)}")

    linear_combination = f"{gcd} = ({x})({a}) + ({y})({b})"
    verification = f"{a}\u00d7({x}) + {b}\u00d7({y}) = {a * x + b * y}"
    used_absolute_values = (sign_a == -1) or (sign_b == -1)

    return {
        "a": a, "b": b, "gcd": gcd, "x": x, "y": y,
        "division_steps": division_steps,
        "trivial": trivial,
        "trivial_note": trivial_note,
        "back_substitution_lines": back_substitution_lines,
        "linear_combination": linear_combination,
        "identity": linear_combination,
        "verification": verification,
        "used_absolute_values": used_absolute_values,
    }


def modular_inverse(a, m):
    if m <= 0:
        raise NumberTheoryError("Modulus must be greater than 0")
    g, x, _ = _egcd_raw(a, m)
    if g != 1:
        raise NumberTheoryError(f"No modular inverse: gcd({a},{m}) = {g} \u2260 1")
    inv = x % m
    return {"a": a, "m": m, "inverse": inv, "check": f"{a} \u00d7 {inv} mod {m} = {(a*inv) % m}"}


def congruence_check(a, b, m):
    return {"a": a, "b": b, "m": m, "congruent": (a - b) % m == 0,
            "explanation": f"{a} mod {m} = {a % m}, {b} mod {m} = {b % m}"}


def _gcd_plain(a, b):
    while b:
        a, b = b, a % b
    return a


def chinese_remainder_theorem(remainders, moduli):
    """Generalized Chinese Remainder Theorem solver.

    Accepts any number (>=1) of congruences x \u2261 a_i (mod m_i). Validates
    that every modulus is positive, normalizes negative/oversized remainders
    into [0, m_i), and determines whether a solution exists.

    - When the moduli are pairwise coprime, uses the classic construction
      (M = product of moduli, M_i = M / m_i, modular inverses y_i, and
      x = sum(a_i * M_i * y_i) mod M), with the full step trace.
    - When the moduli are NOT pairwise coprime, uses the generalized
      pairwise-merge algorithm (via the Extended Euclidean Algorithm),
      checking gcd(m_i, m_j) | (a_i - a_j) at every merge, and reports a
      clear "no solution" explanation if any pair is incompatible.

    Always uses exact integer arithmetic (no floating point).
    """
    if len(remainders) != len(moduli):
        raise NumberTheoryError("Remainders and moduli lists must be the same length")
    if len(moduli) == 0:
        raise NumberTheoryError("At least one congruence is required")
    for m in moduli:
        if not isinstance(m, int) or m <= 0:
            raise NumberTheoryError(f"Every modulus must be a positive integer (got {m})")

    # Normalize remainders into [0, m) using exact integer modulo.
    normalized = []
    for r, m in zip(remainders, moduli):
        a_norm = r % m
        normalized.append({"original_a": r, "a": a_norm, "m": m,
                            "was_normalized": a_norm != r})

    n = len(normalized)

    if n == 1:
        a0, m0 = normalized[0]["a"], normalized[0]["m"]
        return {
            "solvable": True, "method": "single", "solution": a0, "modulus": m0,
            "normalized": normalized, "steps": [f"Only one congruence: x \u2261 {a0} (mod {m0})."],
            "explanation": f"x \u2261 {a0} (mod {m0})",
            "general_solution": f"x = {a0} + {m0}k, k \u2208 \u2124",
        }

    pairwise_coprime = all(
        _gcd_plain(normalized[i]["m"], normalized[j]["m"]) == 1
        for i in range(n) for j in range(i + 1, n)
    )

    if pairwise_coprime:
        M = 1
        for entry in normalized:
            M *= entry["m"]

        steps = [f"Step 1: Calculate M\n\nM = " +
                 " \u00d7 ".join(str(e["m"]) for e in normalized) + f"\nM = {M}"]

        partials = []
        mi_lines = []
        inv_lines = []
        for entry in normalized:
            m = entry["m"]
            Mi = M // m
            g, inv_raw, _ = _egcd_raw(Mi % m, m)
            # pairwise coprimality guarantees g == 1 here.
            yi = inv_raw % m
            term = entry["a"] * Mi * yi
            partials.append({"a": entry["a"], "m": m, "Mi": Mi, "yi": yi, "term": term})
            mi_lines.append(f"M/{m} = {M} / {m} = {Mi}")
            inv_lines.append(f"{Mi}\u00b7y \u2261 1 (mod {m})  \u2192  y = {yi}")

        steps.append("Step 2: Calculate partial products\n\n" + "\n".join(mi_lines))
        steps.append("Step 3: Calculate modular inverses\n\n" + "\n".join(inv_lines))

        sum_terms = " + ".join(f"({p['a']})({p['Mi']})({p['yi']})" for p in partials)
        total = sum(p["term"] for p in partials)
        solution = total % M
        steps.append(
            "Step 4: Calculate x\n\n"
            f"x \u2261 {sum_terms}\n"
            f"x \u2261 " + " + ".join(str(p["term"]) for p in partials) + f"\n"
            f"x \u2261 {total} (mod {M})"
        )
        steps.append(f"Step 5: Reduce the answer\n\n{total} mod {M} = {solution}")

        return {
            "solvable": True, "method": "classic (pairwise coprime moduli)",
            "solution": solution, "modulus": M,
            "normalized": normalized, "partials": partials, "steps": steps,
            "explanation": f"x \u2261 {solution} (mod {M})",
            "general_solution": f"x = {solution} + {M}k, k \u2208 \u2124",
        }

    # Non-coprime moduli: generalized pairwise merge using the Extended
    # Euclidean Algorithm, verifying compatibility at every step.
    cur_a, cur_m = normalized[0]["a"], normalized[0]["m"]
    steps = [f"Start with x \u2261 {cur_a} (mod {cur_m})."]
    merge_steps = []
    for i in range(1, n):
        a2, m2 = normalized[i]["a"], normalized[i]["m"]
        g, p, _q = _egcd_raw(cur_m, m2)
        diff = a2 - cur_a
        compatible = diff % g == 0
        merge_entry = {
            "a1": cur_a, "m1": cur_m, "a2": a2, "m2": m2,
            "gcd": g, "diff": diff, "compatible": compatible,
        }
        if not compatible:
            merge_entry["lcm"] = None
            merge_entry["combined_a"] = None
            merge_steps.append(merge_entry)
            reason = (
                f"gcd({cur_m}, {m2}) = {g} does not divide (a\u1d62 - a\u2c7c) = "
                f"({a2} - {cur_a}) = {diff}.\n\n"
                f"The congruences x \u2261 {cur_a} (mod {cur_m}) and "
                f"x \u2261 {a2} (mod {m2}) are inconsistent."
            )
            steps.append(
                f"Merging x \u2261 {cur_a} (mod {cur_m}) with x \u2261 {a2} (mod {m2}):\n"
                f"gcd({cur_m}, {m2}) = {g}; checking if {g} divides ({a2} - {cur_a}) = {diff} \u2192 No."
            )
            return {
                "solvable": False, "method": "generalized (non-coprime moduli)",
                "solution": None, "modulus": None,
                "normalized": normalized, "merge_steps": merge_steps, "steps": steps,
                "reason": reason, "explanation": "No solution exists.",
            }

        lcm_ = cur_m // g * m2
        tmp = (diff // g * p) % (m2 // g)
        new_a = (cur_a + cur_m * tmp) % lcm_
        merge_entry["lcm"] = lcm_
        merge_entry["combined_a"] = new_a
        merge_steps.append(merge_entry)
        steps.append(
            f"Merging x \u2261 {cur_a} (mod {cur_m}) with x \u2261 {a2} (mod {m2}):\n"
            f"gcd({cur_m}, {m2}) = {g}; {g} divides ({a2} - {cur_a}) = {diff} \u2192 compatible.\n"
            f"Combined: x \u2261 {new_a} (mod {lcm_})"
        )
        cur_a, cur_m = new_a, lcm_

    return {
        "solvable": True, "method": "generalized (non-coprime moduli)",
        "solution": cur_a, "modulus": cur_m,
        "normalized": normalized, "merge_steps": merge_steps, "steps": steps,
        "explanation": f"x \u2261 {cur_a} (mod {cur_m})",
        "general_solution": f"x = {cur_a} + {cur_m}k, k \u2208 \u2124",
    }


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
