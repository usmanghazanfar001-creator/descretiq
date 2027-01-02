"""Recomputes the numbers printed in content/articles_extra.py with brute force and the calculators' engines."""
import itertools
import math

from content.articles import ARTICLES
from logic_engine import graph_algorithms as ga, graph_ops as go

SLUGS = ("pigeonhole-principle-examples", "inclusion-exclusion-principle-explained", "modular-arithmetic-explained",
         "bfs-vs-dfs-explained", "kruskal-vs-prim-minimum-spanning-tree")


def _flat(x):
    if isinstance(x, (list, tuple)):
        return [t for i in x for t in _flat(i)]
    return [str(x)]


def page_text(slug):
    a = ARTICLES[slug]
    parts = list(a["intro"])
    for s in a["sections"]:
        for b in s["blocks"]:
            parts.append(" ".join(_flat(b[1:])))
    return " ".join(parts)


def test_articles_are_registered_and_substantial():
    for slug in SLUGS:
        a = ARTICLES[slug]
        assert a["faqs"] and a["references"] and a["related"] and a["cta"]
        assert len(page_text(slug).split()) > 700, slug


def test_pigeonhole():
    assert math.ceil(100 / 12) == 9 and math.ceil(50 / 7) == 8 and math.ceil(13 / 4) == 4 and math.ceil(5 / 4) == 2
    assert 12 * 8 + 1 == 97 and 10 + 10 + 2 == 22
    pairs = [(i, 21 - i) for i in range(1, 11)]
    assert sorted(x for p in pairs for x in p) == list(range(1, 21))
    # every 11-subset of 1..20 contains two numbers summing to 21 (exhaustive)
    assert all(any(a + b == 21 for a, b in itertools.combinations(c, 2)) for c in itertools.combinations(range(1, 21), 11))
    # five people in a pentagon avoid both a triangle of friends and of strangers
    edge = lambda i, j: (i - j) % 5 in (1, 4)
    assert not any(all(edge(a, b) for a, b in itertools.combinations(t, 2)) or not any(edge(a, b) for a, b in itertools.combinations(t, 2))
                   for t in itertools.combinations(range(5), 3))
    # R(3,3) = 6: every 2-colouring of K6 has a monochromatic triangle
    pairs6 = list(itertools.combinations(range(6), 2))
    for mask in range(1 << len(pairs6)):
        col = {p: (mask >> i) & 1 for i, p in enumerate(pairs6)}
        assert any(col[(a, b)] == col[(a, c)] == col[(b, c)] for a, b, c in itertools.combinations(range(6), 3))


def test_inclusion_exclusion():
    assert sum(1 for n in range(1, 61) if n % 4 == 0 or n % 6 == 0) == 20 == 15 + 10 - 5
    assert (100 // 2, 100 // 3, 100 // 5, 100 // 6, 100 // 10, 100 // 15, 100 // 30) == (50, 33, 20, 16, 10, 6, 3)
    assert 50 + 33 + 20 - 16 - 10 - 6 + 3 == 74 == sum(1 for n in range(1, 101) if n % 2 == 0 or n % 3 == 0 or n % 5 == 0)
    assert 100 - 74 == 26 == sum(1 for n in range(1, 101) if all(n % p for p in (2, 3, 5)))
    der = lambda n: sum((-1) ** k * math.comb(n, k) * math.factorial(n - k) for k in range(n + 1))
    brute = lambda n: sum(1 for p in itertools.permutations(range(n)) if all(p[i] != i for i in range(n)))
    assert (der(4), der(5), brute(4), brute(5)) == (9, 44, 9, 44)
    assert 24 - 4 * 6 + 6 * 2 - 4 * 1 + 1 == 9 and 120 - 120 + 60 - 20 + 5 - 1 == 44
    onto = sum(1 for f in itertools.product(range(3), repeat=4) if set(f) == {0, 1, 2})
    assert onto == 36 == 3 ** 4 - 3 * 2 ** 4 + 3
    coprime = [n for n in range(1, 31) if math.gcd(n, 30) == 1]
    assert coprime == [1, 7, 11, 13, 17, 19, 23, 29] and 30 - 15 - 10 - 6 + 5 + 3 + 2 - 1 == 8


def test_modular_arithmetic():
    assert 47 % 5 == 2 and (-7) % 5 == 3 and (17 - 2) % 5 == 0
    assert (38 + 27) % 12 == 5 == (2 + 3) and (10 + 5) % 12 == 3
    assert (123 % 7, 456 % 7, 123 * 456 % 7, 123 * 456) == (4, 1, 4, 56088) and 8012 * 7 + 4 == 56088
    assert [pow(7, k, 10) for k in range(1, 6)] == [7, 9, 3, 1, 7] and pow(7, 222, 10) == 9 and 222 == 55 * 4 + 2
    assert pow(3, 100, 7) == 4 and 81 == 11 * 7 + 4 and 100 == 16 * 6 + 4
    assert 7 * 15 % 26 == 1 and pow(7, -1, 26) == 15 and 105 == 4 * 26 + 1
    assert pow(5, -1, 7) == 3 and [x for x in range(7) if 5 * x % 7 == 3] == [2]
    assert [x for x in range(6) if 4 * x % 6 == 2] == [2, 5] and not [x for x in range(6) if 4 * x % 6 == 1]
    assert (6 * 2) % 9 == (6 * 5) % 9
    enc = lambda s, k: "".join(chr((ord(c) - 65 + k) % 26 + 65) for c in s)
    assert enc("HELLO", 3) == "KHOOR" and enc("KHOOR", -3) == "HELLO"
    assert sum(map(int, "4725")) == 18 and 4725 == 9 * 525


def test_bfs_dfs_example():
    g = go.build_graph("A,B,C,D,E,F", "A-B, A-C, B-D, B-E, C-F, E-F", False)
    assert ga.bfs(g, "A")["visit_order"] == list("ABCDEF")
    assert ga.dfs(g, "A")["visit_order"] == list("ABDEFC")
    adj = {"A": "BC", "B": "ADE", "C": "AF", "D": "B", "E": "BF", "F": "CE"}
    dist = {"A": 0}
    queue = ["A"]
    while queue:
        v = queue.pop(0)
        for n in sorted(adj[v]):
            if n not in dist:
                dist[n] = dist[v] + 1
                queue.append(n)
    assert dist == {"A": 0, "B": 1, "C": 1, "D": 2, "E": 2, "F": 2}


def test_kruskal_prim_example():
    edges = [("A", "B", 4), ("A", "C", 2), ("B", "C", 1), ("B", "D", 5), ("C", "D", 8),
             ("C", "E", 10), ("D", "E", 2), ("D", "F", 6), ("E", "F", 3)]
    best = None
    for combo in itertools.combinations(edges, 5):                   # exhaustive: every 5-edge subset
        parent = {v: v for v in "ABCDEF"}

        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        ok = True
        for u, v, _ in combo:
            ru, rv = find(u), find(v)
            if ru == rv:
                ok = False
                break
            parent[ru] = rv
        if ok:
            w = sum(e[2] for e in combo)
            best = w if best is None else min(best, w)
    assert best == 13
    g = go.build_graph("A,B,C,D,E,F", "A-B:4, A-C:2, B-C:1, B-D:5, C-D:8, C-E:10, D-E:2, D-F:6, E-F:3", False)
    k, p = ga.kruskal_mst(g), ga.prim_mst(g, "A")
    assert k["total_weight"] == p["total_weight"] == 13
    assert [(e["u"], e["v"], e["weight"]) for e in k["mst_edges"]] == [("B", "C", 1), ("A", "C", 2), ("D", "E", 2), ("E", "F", 3), ("B", "D", 5)]
    assert [(e["u"], e["v"], e["weight"]) for e in p["mst_edges"]] == [("A", "C", 2), ("C", "B", 1), ("B", "D", 5), ("D", "E", 2), ("E", "F", 3)]
    assert 1 + 2 + 2 + 3 + 5 == 2 + 1 + 5 + 2 + 3 == 13


# ------------------------------------------------------------------ second batch
import random
from fractions import Fraction

from logic_engine import automata_ops as ao, boolean_algebra as ba_, probability_ops as po

SLUGS2 = ("bayes-theorem-explained", "karnaugh-map-simplification-guide", "dfa-examples-finite-automata",
          "topological-sort-explained", "proof-by-contradiction-examples")


def test_second_batch_registered_and_substantial():
    for slug in SLUGS2:
        a = ARTICLES[slug]
        assert a["faqs"] and a["references"] and a["related"] and a["cta"]
        assert len(page_text(slug).split()) > 750, slug
        assert 50 <= len(a["title"]) <= 60 and 140 <= len(a["desc"]) <= 160, slug


def test_bayes_examples():
    r = po.bayes_theorem_partition("0.99", "0.01", "0.05")
    assert (r["fraction"], r["p_b"]) == ("1/6", pytest_approx := r["p_b"]) and abs(r["p_b"] - 0.0594) < 1e-12
    assert 0.99 * 0.01 + 0.05 * 0.99 == 0.0594 or abs(0.99 * 0.01 + 0.05 * 0.99 - 0.0594) < 1e-12
    assert Fraction(99, 594) == Fraction(1, 6) and 100 * 99 // 100 == 99 and 9900 * 5 // 100 == 495 and 99 + 495 == 594
    fac = po.bayes_theorem_partition("0.05", "0.4", "0.02")           # A = machine B, B = defective
    assert fac["fraction"] == "5/8" and abs(fac["p_b"] - 0.032) < 1e-12
    assert Fraction(6, 10) * Fraction(2, 100) == Fraction(12, 1000) and Fraction(4, 10) * Fraction(5, 100) == Fraction(20, 1000)
    second = po.bayes_theorem_partition("0.99", "1/6", "0.05")
    assert second["fraction"] == "99/124" and abs(second["probability"] - 0.7984) < 1e-4
    odds = Fraction(1, 99) * (Fraction(99, 100) / Fraction(5, 100))
    assert odds == Fraction(1, 5) and 1 / (1 + 5) == 1 / 6 and Fraction(99, 5) / 99 == Fraction(1, 5)
    t = page_text("bayes-theorem-explained")
    for claim in ("**1/6 ≈ 0.1667**", "**5/8 = 0.625**", "**99/124 ≈ 0.798**", "0.0099 + 0.0495 = 0.0594"):
        assert claim in t, claim


def test_karnaugh_examples():
    v = list("ABCD")
    assert ba_.quine_mccluskey([1, 3, 4, 5, 7], 3, v[:3])[0] == "C + A.B'"
    assert ba_.quine_mccluskey([0, 2, 8, 10], 4, v)[0] == "B'.D'"
    assert sorted(ba_.quine_mccluskey([0, 1, 2, 5, 8, 9, 10], 4, v)[1]) == sorted(["B'.D'", "A'.C'.D", "B'.C'"])
    assert ba_.quine_mccluskey([0, 2, 5, 7, 8, 10, 13, 15], 4, v)[0] == "B'.D' + B.D"
    # the ring function has exactly two minimal covers, both with 3 terms and 6 literals (as the article says)
    ring = _brute_minimal_covers([0, 1, 2, 5, 6, 7], 3)
    assert len(ring) == 2 and {c for c in ring} == {frozenset({"B'.C", "A'.C'", "A.B"}), frozenset({"A'.B'", "B.C'", "A.C"})}
    km = ba_.karnaugh_map(list(range(16)), 4, v)
    assert [[c["m"] for c in line] for line in km["cells"]] == [[0, 1, 3, 2], [4, 5, 7, 6], [12, 13, 15, 14], [8, 9, 11, 10]]
    km3 = ba_.karnaugh_map([1], 3, v[:3])
    assert [[c["m"] for c in line] for line in km3["cells"]] == [[0, 1, 3, 2], [4, 5, 7, 6]]


def _brute_minimal_covers(minterms, n):
    import itertools
    names = list("ABCD")[:n]
    on = set(minterms)
    cubes = []
    for pat in itertools.product("01-", repeat=n):
        cov = frozenset(m for m in range(2 ** n) if all(p == "-" or p == format(m, f"0{n}b")[i] for i, p in enumerate(pat)))
        if cov <= on:
            cubes.append((pat, cov))
    pis = [(p, c) for p, c in cubes if not any(c < d for _, d in cubes)]
    term = lambda pat: ".".join(nm if b == "1" else nm + "'" for nm, b in zip(names, pat) if b != "-")
    best, out = None, []
    for size in range(1, len(pis) + 1):
        for combo in itertools.combinations(pis, size):
            if set().union(*(c for _, c in combo)) == on:
                cost = (size, sum(sum(b != "-" for b in p) for p, _ in combo))
                if best is None or cost < best:
                    best, out = cost, [frozenset(term(p) for p, _ in combo)]
                elif cost == best:
                    out.append(frozenset(term(p) for p, _ in combo))
        if best:
            break
    return out


def test_dfa_examples_accept_exactly_their_languages():
    even = ao.parse_transitions("q0,0->q0; q0,1->q1; q1,0->q1; q1,1->q0")
    ends = ao.parse_transitions("s0,0->s1; s0,1->s0; s1,0->s1; s1,1->s2; s2,0->s1; s2,1->s0")
    div3 = ao.parse_transitions("r0,0->r0; r0,1->r1; r1,0->r2; r1,1->r0; r2,0->r1; r2,1->r2")
    machines = [(["q0", "q1"], even, "q0", ["q0"], lambda s: s.count("1") % 2 == 0),
                (["s0", "s1", "s2"], ends, "s0", ["s2"], lambda s: s.endswith("01")),
                (["r0", "r1", "r2"], div3, "r0", ["r0"], lambda s: (int(s, 2) % 3 == 0) if s else True)]
    for states, tr, start, acc, lang in machines:
        for n in range(0, 9):
            for s in map("".join, itertools.product("01", repeat=n)):
                assert ao.simulate_dfa(states, ["0", "1"], tr, start, acc, s)["accepted"] == lang(s), s
    path = lambda tr, start, s: [start] + [None] * 0 + [ao.simulate_dfa(["q0", "q1", "r0", "r1", "r2"], ["0", "1"], tr, start, [], s[:i])["final_state"] for i in range(1, len(s) + 1)]
    assert path(even, "q0", "1101") == ["q0", "q1", "q0", "q0", "q1"]
    assert path(div3, "r0", "1100") == ["r0", "r1", "r0", "r0", "r0"] and int("1100", 2) == 12
    assert path(div3, "r0", "1101") == ["r0", "r1", "r0", "r0", "r1"] and int("1101", 2) % 3 == 1
    assert all((2 * v + b) % 3 == {(0, 0): 0, (0, 1): 1, (1, 0): 2, (1, 1): 0, (2, 0): 1, (2, 1): 2}[(v, b)] for v in range(3) for b in (0, 1))


def test_topological_sort_example():
    E = [("A", "D"), ("B", "D"), ("B", "E"), ("C", "E"), ("D", "F"), ("E", "F")]
    ok = lambda order: all(order.index(u) < order.index(v) for u, v in E)
    g = go.build_graph("A,B,C,D,E,F", "A->D, B->D, B->E, C->E, D->F, E->F", True)
    assert ga.topological_sort(g)["order"] == list("ABCDEF")
    assert ok(list("BACEDF")) and ok(list("CBEADF"))
    assert sum(ok(list(p)) for p in itertools.permutations("ABCDEF")) == 16 and math.factorial(6) == 720
    adj = {"A": "D", "B": "DE", "C": "E", "D": "F", "E": "F", "F": ""}
    seen, fin = set(), []

    def dfs(v):
        seen.add(v)
        for n in sorted(adj[v]):
            if n not in seen:
                dfs(n)
        fin.append(v)
    for v in "ABCDEF":
        if v not in seen:
            dfs(v)
    assert fin == list("FDAEBC") and list(reversed(fin)) == list("CBEADF") and ok(list(reversed(fin)))
    indeg = {v: sum(1 for _, t in E if t == v) for v in "ABCDEF"}
    assert indeg == {"A": 0, "B": 0, "C": 0, "D": 2, "E": 2, "F": 2}
    cyc = go.build_graph("A,B,C", "A->B, B->C, C->A", True)
    try:
        ga.topological_sort(cyc)
        raise AssertionError("cycle must be rejected")
    except ga.GraphError:
        pass


def test_proof_by_contradiction_facts():
    assert 2 * 3 * 5 * 7 * 11 * 13 + 1 == 30031 == 59 * 509
    prime = lambda n: n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))
    assert prime(59) and prime(509) and not prime(30031)
    assert all(n % 2 == 0 for n in range(200) if (n * n) % 2 == 0)
    assert all((2 * k + 1) ** 2 == 2 * (2 * k * k + 2 * k) + 1 for k in range(50))
    assert all(1 + 4 * k * k + 4 * k - 4 * k * k - 4 * k == 1 for k in range(5))
    assert all(a * a != 2 * b * b for a in range(1, 300) for b in range(1, 300))        # no small counterexample to irrationality
