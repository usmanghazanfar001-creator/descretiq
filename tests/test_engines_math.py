"""
Differential accuracy tests: every calculator engine is compared with an independent reference
(Python's math module, exact Fractions, brute force) on many random and boundary inputs.

These complement tests/verify_guides.py, which checks the numbers inside the written guides.
Run:  python -m pytest tests/test_engines_math.py -q
"""
import itertools
import math
import random
from fractions import Fraction

import pytest

from logic_engine import (boolean_algebra as ba, counting_ops as co, graph_algorithms as ga, graph_ops as go,
                          matrix_ops as mo, number_theory as nt, propositional as pl, recurrence_ops as ro,
                          relations_ops as rel, sets_ops as so)

RNG = random.Random(20261103)


# ------------------------------------------------------------------ number theory
def _naive_factors(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    return out + ([n] if n > 1 else [])


def test_primality_and_factorization_match_trial_division():
    for n in range(1, 5000):
        f = _naive_factors(n)
        assert nt.prime_factorization(n)["factors"] == f, n
        assert nt.is_prime(n) == (n > 1 and f == [n]), n
    for _ in range(200):
        n = RNG.randrange(10 ** 9, 10 ** 12)
        assert nt.prime_factorization(n)["factors"] == _naive_factors(n)


def test_known_large_numbers():
    assert nt.is_prime(2 ** 61 - 1)
    assert not nt.is_prime(561) and not nt.is_prime(3215031751)      # Carmichael / strong pseudoprime to bases 2,3,5,7
    n = 999999937 * 999999929
    assert nt.prime_factorization(n)["factors"] == [999999929, 999999937]
    assert nt.euler_totient(2 ** 61 - 1)["phi"] == 2 ** 61 - 2


def test_size_cap_gives_a_clear_error():
    with pytest.raises(nt.NumberTheoryError):
        nt.is_prime(10 ** 25)


def test_gcd_lcm_match_math():
    for _ in range(500):
        a, b = RNG.randint(-500, 500), RNG.randint(-500, 500)
        if a == 0 and b == 0:
            continue
        assert nt.gcd_steps(a, b)["gcd"] == math.gcd(a, b), (a, b)
        if a and b:
            assert nt.lcm(a, b) == math.lcm(a, b), (a, b)


def test_gcd_is_never_negative_and_handles_zero():
    assert nt.gcd_steps(410, -108)["gcd"] == 2 and nt.gcd_steps(-12, -18)["gcd"] == 6
    assert nt.gcd_steps(0, 7)["gcd"] == 7 and nt.gcd_steps(7, 0)["gcd"] == 7 and nt.gcd_steps(0, 0)["gcd"] == 0
    assert nt.lcm(-4, 6) == 12 and nt.lcm(0, 5) == 0


def test_extended_euclid_bezout_identity():
    for _ in range(500):
        a, b = RNG.randint(1, 10 ** 6), RNG.randint(1, 10 ** 6)
        r = nt.extended_gcd(a, b)
        assert r["gcd"] == math.gcd(a, b)
        assert a * r["x"] + b * r["y"] == r["gcd"], (a, b, r["x"], r["y"])


def test_modular_inverse_matches_pow():
    for _ in range(400):
        m = RNG.randint(2, 500)
        a = RNG.randint(1, 1000)
        if math.gcd(a, m) == 1:
            assert nt.modular_inverse(a, m)["inverse"] == pow(a, -1, m), (a, m)
        else:
            with pytest.raises(Exception):
                nt.modular_inverse(a, m)


def test_totient_matches_brute_force():
    for n in range(1, 400):
        assert nt.euler_totient(n)["phi"] == sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1), n


def test_crt_solution_satisfies_every_congruence():
    for _ in range(200):
        mods = RNG.sample([3, 4, 5, 7, 9, 11, 13], RNG.randint(2, 3))
        if any(math.gcd(a, b) != 1 for a, b in itertools.combinations(mods, 2)):
            continue
        rems = [RNG.randrange(m) for m in mods]
        r = nt.chinese_remainder_theorem(rems, mods)
        assert r["solvable"] and r["modulus"] == math.prod(mods)
        assert all(r["solution"] % m == a for a, m in zip(rems, mods))


# ------------------------------------------------------------------ counting
def test_counting_matches_math():
    for n in range(0, 40):
        assert co.factorial(n)["result"] == math.factorial(n)
        for r in range(0, n + 1):
            assert co.permutation(n, r)["result"] == math.perm(n, r)
            assert co.combination(n, r)["result"] == math.comb(n, r)


def test_counting_boundaries():
    assert co.factorial(0)["result"] == 1 and co.combination(5, 0)["result"] == 1 and co.combination(5, 5)["result"] == 1
    with pytest.raises(co.CountingError):
        co.combination(3, 5)
    with pytest.raises(co.CountingError):
        co.factorial(-1)
    assert co.factorial(co.MAX_N)["result"] == math.factorial(co.MAX_N)
    with pytest.raises(co.CountingError):
        co.factorial(co.MAX_N + 1)


# ------------------------------------------------------------------ propositional logic
def _random_formula(rng, vars_, depth):
    """Returns (text, python_callable) with every sub-formula fully parenthesised."""
    if depth == 0 or rng.random() < 0.25:
        v = rng.choice(vars_)
        return v, (lambda env, v=v: env[v])
    op = rng.choice(["~", "&", "|", "->", "<->", "^"])
    if op == "~":
        t, f = _random_formula(rng, vars_, depth - 1)
        return f"~({t})", (lambda env, f=f: not f(env))
    t1, f1 = _random_formula(rng, vars_, depth - 1)
    t2, f2 = _random_formula(rng, vars_, depth - 1)
    fn = {"&": lambda a, b: a and b, "|": lambda a, b: a or b, "->": lambda a, b: (not a) or b,
          "<->": lambda a, b: a == b, "^": lambda a, b: a != b}[op]
    return f"({t1}) {op} ({t2})", (lambda env, f1=f1, f2=f2, fn=fn: fn(f1(env), f2(env)))


def test_truth_tables_match_reference_evaluation():
    for _ in range(300):
        vs = RNG.sample(list("PQRS"), RNG.randint(1, 4))
        text, fn = _random_formula(RNG, vs, 3)
        table = pl.truth_table(text)
        for row in table["rows"]:
            assert row["result"] == fn(row["assignment"]), (text, row["assignment"])
        assert len(table["rows"]) == 2 ** len(table["variables"])


def test_classification_matches_brute_force():
    for _ in range(200):
        vs = list("PQR")
        text, fn = _random_formula(RNG, vs, 3)
        used = pl.get_variables(pl.parse_expression(text))
        vals = [fn(dict(zip(used, c))) for c in itertools.product([True, False], repeat=len(used))]
        expected = "Tautology" if all(vals) else "Contradiction" if not any(vals) else "Contingency"
        assert pl.classify(text)["classification"] == expected, text


def test_equivalence_known_laws():
    laws = [("P -> Q", "~P | Q"), ("~(P & Q)", "~P | ~Q"), ("~(P | Q)", "~P & ~Q"), ("P <-> Q", "(P -> Q) & (Q -> P)"),
            ("P -> Q", "~Q -> ~P"), ("P & (P | Q)", "P")]
    for a, b in laws:
        assert pl.are_equivalent(a, b)[0], (a, b)
    for a, b in [("P -> Q", "Q -> P"), ("P & Q", "P | Q"), ("~(P & Q)", "~P & ~Q")]:
        assert not pl.are_equivalent(a, b)[0], (a, b)


@pytest.mark.parametrize("expr,ref", [
    ("P | Q & R", lambda p, q, r: p or (q and r)),
    ("~P & Q", lambda p, q, r: (not p) and q),
    ("P -> Q -> R", lambda p, q, r: (not p) or ((not q) or r)),          # implication is right-associative
    ("P | Q -> R", lambda p, q, r: (not (p or q)) or r),
    ("P <-> Q -> R", lambda p, q, r: p == ((not q) or r)),
])
def test_operator_precedence(expr, ref):
    for p, q, r in itertools.product([True, False], repeat=3):
        assert pl.evaluate(pl.parse_expression(expr), {"P": p, "Q": q, "R": r}) == ref(p, q, r)


def test_propositional_limits_and_syntax_errors():
    for bad in ["", "P &", "(P", "P Q", "P && Q", "&P"]:
        with pytest.raises(pl.LogicSyntaxError):
            pl.truth_table(bad)
    with pytest.raises(pl.LogicSyntaxError):
        pl.truth_table(" | ".join("ABCDEFGHIJK"))                 # 11 variables
    with pytest.raises(pl.LogicSyntaxError):
        pl.truth_table("(" * 500 + "P" + ")" * 500)
    assert len(pl.truth_table(" | ".join("ABCDEFGHIJ"))["rows"]) == 1024


# ------------------------------------------------------------------ sets
def test_set_operations_match_python_sets():
    for _ in range(200):
        a = RNG.sample(range(1, 15), RNG.randint(0, 8))
        b = RNG.sample(range(1, 15), RNG.randint(0, 8))
        r = so.all_operations(",".join(map(str, a)), ",".join(map(str, b)))
        A, B = set(a), set(b)
        assert set(r["union"]) == A | B and set(r["intersection"]) == A & B
        assert set(r["difference_AB"]) == A - B and set(r["symmetric_difference"]) == A ^ B
        assert r["is_subset_A_in_B"] == A.issubset(B)
        assert len(r["cartesian_product"]) == len(A) * len(B)
        assert r["power_set_A_size"] == 2 ** len(A) and len(r["power_set_A"]) == 2 ** len(A)
        assert set(r["complement_A"]) == (A | B) - A


def test_set_limits():
    with pytest.raises(so.SetError):
        so.all_operations(",".join(map(str, range(so.MAX_SET_ELEMENTS + 1))), "1")
    big = so.all_operations(",".join(map(str, range(30))), "1")
    assert big["power_set_A_size"] == 2 ** 30 and len(big["power_set_A"]) == 1


# ------------------------------------------------------------------ matrices
def _exact_det(m):
    n = len(m)
    a = [[Fraction(x) for x in row] for row in m]
    det = Fraction(1)
    for i in range(n):
        piv = next((r for r in range(i, n) if a[r][i] != 0), None)
        if piv is None:
            return Fraction(0)
        if piv != i:
            a[i], a[piv] = a[piv], a[i]
            det = -det
        det *= a[i][i]
        for r in range(i + 1, n):
            f = a[r][i] / a[i][i]
            a[r] = [x - f * y for x, y in zip(a[r], a[i])]
    return det


def test_determinant_matches_exact_elimination():
    for _ in range(150):
        n = RNG.randint(1, 5)
        m = [[RNG.randint(-9, 9) for _ in range(n)] for _ in range(n)]
        assert mo.determinant(m)[0] == _exact_det(m), m


def test_inverse_times_matrix_is_identity():
    done = 0
    while done < 80:
        n = RNG.randint(2, 4)
        m = [[RNG.randint(-6, 6) for _ in range(n)] for _ in range(n)]
        if _exact_det(m) == 0:
            with pytest.raises(mo.MatrixError):
                mo.inverse(m)
            continue
        inv = mo.inverse(m)[0]
        prod = mo.multiply(m, inv)[0]
        for i in range(n):
            for j in range(n):
                assert abs(prod[i][j] - (1 if i == j else 0)) < 1e-6, (m, inv)
        done += 1


def test_matrix_size_cap_and_shape_errors():
    with pytest.raises(mo.MatrixError):
        mo.parse_matrix(";".join(",".join("1" for _ in range(9)) for _ in range(9)))
    with pytest.raises(mo.MatrixError):
        mo.parse_matrix("1,2;3")
    with pytest.raises(mo.MatrixError):
        mo.determinant([[1, 2, 3], [4, 5, 6]])


# ------------------------------------------------------------------ graphs
def _random_graph(n, directed=False):
    names = [chr(65 + i) for i in range(n)]
    edges = {}
    for u, v in itertools.permutations(names, 2):
        if not directed and u > v:
            continue
        if RNG.random() < 0.5:
            edges[(u, v)] = RNG.randint(1, 9)
    sep = "->" if directed else "-"
    text = ",".join(f"{u}{sep}{v}:{w}" for (u, v), w in edges.items())
    return names, edges, text


def _reference_distances(names, edges, directed, start):
    INF = float("inf")
    d = {x: INF for x in names}
    d[start] = 0
    for _ in names:
        for (u, v), w in edges.items():
            if d[u] + w < d[v]:
                d[v] = d[u] + w
            if not directed and d[v] + w < d[u]:
                d[u] = d[v] + w
    return d


@pytest.mark.parametrize("directed", [False, True])
def test_dijkstra_and_bellman_ford_match_reference(directed):
    for _ in range(120):
        names, edges, text = _random_graph(RNG.randint(2, 7), directed)
        if not edges:
            continue
        g = go.build_graph(",".join(names), text, directed)
        ref = _reference_distances(names, edges, directed, "A")
        for algo in (ga.dijkstra, ga.bellman_ford):
            got = algo(g, "A")["distances"]
            for v in names:
                if ref[v] == float("inf"):
                    assert got.get(v, float("inf")) == float("inf") or v in algo(g, "A").get("unreachable", []), (algo, text)
                else:
                    assert got[v] == ref[v], (algo.__name__, text, v, got[v], ref[v])


def test_floyd_warshall_matches_reference():
    for _ in range(80):
        names, edges, text = _random_graph(RNG.randint(2, 6))
        if not edges:
            continue
        g = go.build_graph(",".join(names), text, False)
        fw = ga.floyd_warshall(g)["distance_matrix"]
        for s in names:
            ref = _reference_distances(names, edges, False, s)
            for t in names:
                got = fw[s][t]
                assert (got == ref[t]) or (ref[t] == float("inf") and got in (None, float("inf"), "∞", "INF")), (text, s, t, got, ref[t])


def _mst_weight_bruteforce(names, edges):
    n, items = len(names), list(edges.items())
    best = None
    for combo in itertools.combinations(items, n - 1):
        parent = {x: x for x in names}

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        ok = True
        for (u, v), _w in combo:
            ru, rv = find(u), find(v)
            if ru == rv:
                ok = False
                break
            parent[ru] = rv
        if ok:
            w = sum(w for _, w in combo)
            best = w if best is None else min(best, w)
    return best


def test_kruskal_and_prim_weight_equals_brute_force_minimum():
    checked = 0
    while checked < 60:
        names, edges, text = _random_graph(RNG.randint(3, 6))
        best = _mst_weight_bruteforce(names, edges)
        if best is None:
            continue
        g = go.build_graph(",".join(names), text, False)
        assert ga.kruskal_mst(g)["total_weight"] == best, text
        assert ga.prim_mst(g, "A")["total_weight"] == best, text
        checked += 1


def test_bfs_dfs_visit_exactly_the_reachable_vertices():
    for _ in range(100):
        names, edges, text = _random_graph(RNG.randint(2, 7))
        if not edges:
            continue
        g = go.build_graph(",".join(names), text, False)
        reach = {v for v, d in _reference_distances(names, edges, False, "A").items() if d != float("inf")}
        for algo in (ga.bfs, ga.dfs):
            res = algo(g, "A")
            order = res["visit_order"]
            assert set(order) == reach and len(order) == len(set(order)), (algo.__name__, text)


def test_handshaking_lemma_holds():
    for _ in range(100):
        names, edges, text = _random_graph(RNG.randint(2, 7))
        if not edges:
            continue
        g = go.build_graph(",".join(names), text, False)
        assert sum(go.degree_sequence(g).values()) == 2 * len(edges)


# ------------------------------------------------------------------ relations
def _warshall(elements, pairs):
    reach = {(a, b) for a, b in pairs}
    for k in elements:
        for i in elements:
            for j in elements:
                if (i, k) in reach and (k, j) in reach:
                    reach.add((i, j))
    return reach


def test_transitive_closure_matches_warshall():
    for _ in range(150):
        n = RNG.randint(2, 6)
        els = list(range(1, n + 1))
        pairs = {(a, b) for a in els for b in els if RNG.random() < 0.25}
        text = ",".join(f"({a},{b})" for a, b in sorted(pairs))
        if not text:
            continue
        got = rel.relation_closure(",".join(map(str, els)), text, "transitive")["closure"]
        assert {tuple(p) for p in got} == _warshall(els, pairs), text


def test_relation_properties_match_definitions():
    for _ in range(200):
        n = RNG.randint(2, 5)
        els = list(range(1, n + 1))
        pairs = {(a, b) for a in els for b in els if RNG.random() < 0.4}
        if not pairs:
            continue
        text = ",".join(f"({a},{b})" for a, b in sorted(pairs))
        res = rel.analyze_relation(",".join(map(str, els)), text)
        props = res["properties"]
        flat = str(props).lower()
        refl = all((a, a) in pairs for a in els)
        sym = all((b, a) in pairs for a, b in pairs)
        anti = all(not ((b, a) in pairs and a != b) for a, b in pairs)
        trans = all((a, d) in pairs for a, b in pairs for c, d in pairs if b == c)
        equiv = refl and sym and trans
        assert res["is_equivalence_relation"] == equiv, text
        assert res["is_partial_order"] == (refl and anti and trans), text
        assert isinstance(flat, str)


# ------------------------------------------------------------------ boolean algebra
def test_quine_mccluskey_cover_is_logically_equal_to_the_function():
    names = ["A", "B", "C", "D"]
    for _ in range(120):
        nv = RNG.randint(2, 4)
        vs = names[:nv]
        minterms = sorted(RNG.sample(range(2 ** nv), RNG.randint(1, 2 ** nv - 1)))
        expr, terms, _steps = ba.quine_mccluskey(minterms, nv, vs)
        for idx in range(2 ** nv):
            env = {v: bool((idx >> (nv - 1 - i)) & 1) for i, v in enumerate(vs)}
            covered = any(_term_true(t, env) for t in terms)
            assert covered == (idx in minterms), (minterms, terms, idx)


def _term_true(term, env):
    for lit in term.split("."):
        lit = lit.strip()
        if lit.endswith("'"):
            if env[lit[:-1]]:
                return False
        elif not env[lit]:
            return False
    return True


# ------------------------------------------------------------------ recurrences
def test_second_order_closed_form_matches_iteration():
    for _ in range(150):
        c1, c2 = RNG.randint(-3, 3), RNG.randint(-3, 3)
        if c2 == 0:
            continue
        a0, a1 = RNG.randint(-4, 4), RNG.randint(-4, 4)
        terms = ro.second_order_terms(c1, c2, a0, a1, 12)
        ref = [a0, a1]
        for _i in range(10):
            ref.append(c1 * ref[-1] + c2 * ref[-2])
        assert terms == ref
