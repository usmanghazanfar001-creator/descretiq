"""Recomputes the numbers printed in the newer articles (content/articles_more.py) with independent code."""
import heapq
import math

from content.articles import ARTICLES
from logic_engine import graph_algorithms as ga, graph_ops as go, number_theory as nt, propositional as pl


def page_text(slug):
    a = ARTICLES[slug]
    parts = list(a["intro"])
    for s in a["sections"]:
        for b in s["blocks"]:
            parts.append(" ".join(map(str, b[1:])))
    return " ".join(parts)


def test_euclid_examples():
    t = page_text("euclidean-algorithm-explained")
    assert math.gcd(252, 105) == 21 and 252 * 105 // 21 == 1260
    assert [s["eq"] for s in nt.gcd_steps(252, 105)["steps"]] == ["252 = 2×105 + 42", "105 = 2×42 + 21", "42 = 2×21 + 0"]
    assert len(nt.gcd_steps(89, 55)["steps"]) == 9 and math.gcd(89, 55) == 1       # the article's nine-line table
    e = nt.extended_gcd(240, 46)
    assert (e["gcd"], e["x"], e["y"]) == (2, -9, 47) and 240 * -9 + 46 * 47 == 2
    assert 3 * 4 % 11 == 1 and pow(3, -1, 11) == 4
    assert math.gcd(-48, 18) == 6
    for claim in ("gcd(252, 105) = 21", "= **1260**", "240 × (−9) + 46 × 47 = 2"):
        assert claim in t


def test_counting_examples():
    assert math.perm(10, 3) == 720 and math.comb(10, 3) == 120 and 720 // 6 == 120
    assert math.perm(8, 3) == 336 and math.comb(8, 3) == 56 and 336 // 6 == 56
    assert (math.perm(3, 2), 3 ** 2, math.comb(3, 2), math.comb(4, 2)) == (6, 9, 3, 6)
    assert math.factorial(11) // (math.factorial(4) ** 2 * math.factorial(2)) == 34650
    assert math.comb(49, 6) == 13_983_816 and math.comb(52, 5) == 2_598_960
    t = page_text("permutations-vs-combinations")
    for claim in ("**720**", "**120**", "**34,650**", "**13,983,816**", "**2,598,960**", "= 336", "= 56"):
        assert claim in t, claim


def test_dijkstra_table_matches_an_independent_implementation_and_the_engine():
    edges = {("A", "B"): 4, ("A", "C"): 2, ("B", "C"): 1, ("B", "D"): 5, ("C", "D"): 8, ("C", "E"): 10,
             ("D", "E"): 2, ("D", "F"): 6, ("E", "F"): 3}
    adj = {v: [] for v in "ABCDEF"}
    for (u, v), w in edges.items():
        adj[u].append((v, w))
        adj[v].append((u, w))
    inf = float("inf")
    dist = {v: inf for v in adj}
    dist["A"] = 0
    done, rows = set(), []
    heap = [(0, "A")]
    while heap:
        d, u = heapq.heappop(heap)
        if u in done:
            continue
        done.add(u)
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
        rows.append([u] + ["∞" if dist[v] == inf else str(dist[v]) for v in "ABCDEF"])
    article_rows = [b for s in ARTICLES["dijkstras-algorithm-explained"]["sections"] for b in s["blocks"]
                    if b[0] == "table" and b[1][0] == "Finalised"][0][2]
    assert rows == article_rows                      # every cell of the printed table, in order
    g = go.build_graph("A,B,C,D,E,F", ",".join(f"{u}-{v}:{w}" for (u, v), w in edges.items()), False)
    res = ga.dijkstra(g, "A")
    assert res["distances"]["F"] == 13 and "".join(res["paths"]["F"]) == "ACBDEF"
    assert 2 + 1 + 5 + 2 + 3 == 13
    # negative-weight counterexample: greedy settles B at 2, true shortest A->C->B is 1
    assert 3 + (-2) == 1 < 2


def test_big_o_numbers():
    assert all(3 * n * n + 5 * n + 2 <= 10 * n * n for n in range(1, 5000))
    assert 3 * 0 + 5 * 0 + 2 > 10 * 0                 # n0 = 0 genuinely fails
    rows = {10: (3.3, 33, 100, "1,024"), 100: (6.6, 664, 10_000, None), 1000: (10.0, 9966, 1_000_000, None)}
    for n, (lg, nlg, sq, _) in rows.items():
        assert round(math.log2(n), 1) == lg and round(n * math.log2(n)) == nlg and n * n == sq
    assert 2 ** 10 == 1024 and f"{2 ** 100:.2e}" == "1.27e+30" and f"{2 ** 1000:.2e}" == "1.07e+301"
    assert 1000 * 999 // 2 == 499_500 and math.ceil(math.log2(10 ** 6 + 1)) == 20


def test_logic_claims():
    assert pl.classify("((P -> Q) & P) -> Q")["classification"] == "Tautology"
    assert pl.classify("((P -> Q) & ~Q) -> ~P")["classification"] == "Tautology"
    assert pl.classify("((P -> Q) & Q) -> P")["classification"] == "Contingency"
    assert pl.are_equivalent("P -> Q", "~Q -> ~P")[0] and pl.are_equivalent("Q -> P", "~P -> ~Q")[0]
    assert not pl.are_equivalent("P -> Q", "Q -> P")[0] and not pl.are_equivalent("P -> Q", "~P -> ~Q")[0]
    table = [b for s in ARTICLES["propositional-logic-explained"]["sections"] for b in s["blocks"]
             if b[0] == "table" and b[1][:2] == ["P", "Q"]][0][2]
    imp = lambda a, b: (not a) or b
    for p_, q_, *cols in table:
        p_, q_ = p_ == "T", q_ == "T"
        expect = [imp(p_, q_), imp(q_, p_), imp(not p_, not q_), imp(not q_, not p_)]
        assert [c == "T" for c in cols] == expect, (p_, q_)


def test_formula_sheet_numbers():
    assert 100 * 101 // 2 == 5050 and sum(2 ** i for i in range(10)) == 1023
    assert 30 + 20 - 8 == 42 and 2 ** 5 == 32 and 3 * 4 == 12 and 6 * 5 // 2 == 15
    assert nt.euler_totient(49)["phi"] == 42 and pow(3, 6, 7) == 1
    assert 252 * 105 == 21 * 1260 and 2 ** 9 == 512 and 3 ** 4 == 81 and math.perm(5, 3) == 60
    assert sum(math.comb(5, k) for k in range(6)) == 32


# ------------------------------------------------------------------ second batch of articles
import itertools as _it
import random as _random

from logic_engine import boolean_algebra as _ba, relations_ops as _rel, sets_ops as _so


def _table(slug, first_header):
    return [b for s in ARTICLES[slug]["sections"] for b in s["blocks"] if b[0] == "table" and b[1][0] == first_header][0]


def test_boolean_laws_and_examples_by_exhaustive_check():
    N = lambda x: 1 - x
    def same(f, g, n):
        return all(f(*v) == g(*v) for v in _it.product([0, 1], repeat=n))
    laws = [(lambda a, b, c: a | (b & c), lambda a, b, c: (a | b) & (a | c)),                  # OR distributes over AND
            (lambda a, b, c: a & (b | c), lambda a, b, c: (a & b) | (a & c)),
            (lambda a, b, c: a | (a & b), lambda a, b, c: a), (lambda a, b, c: a & (a | b), lambda a, b, c: a),
            (lambda a, b, c: N(a & b), lambda a, b, c: N(a) | N(b)), (lambda a, b, c: N(a | b), lambda a, b, c: N(a) & N(b)),
            (lambda a, b, c: a | N(a), lambda a, b, c: 1), (lambda a, b, c: a & N(a), lambda a, b, c: 0),
            (lambda a, b, c: a | a, lambda a, b, c: a), (lambda a, b, c: N(N(a)), lambda a, b, c: a),
            (lambda a, b, c: a | N(a) & b, lambda a, b, c: a | b),                                  # Example 1
            (lambda a, b, c: N(a) & b | a & b | a & N(b), lambda a, b, c: a | b),                   # Example 2
            (lambda a, b, c: a & b | N(a) & c | b & c, lambda a, b, c: a & b | N(a) & c)]           # consensus
    assert all(same(f, g, 3) for f, g in laws)
    assert not same(lambda a, b, c: N(a | b), lambda a, b, c: N(a) | N(b), 3)                       # the "common mistake"
    # the article's De Morgan truth table, cell by cell
    for A_, B_, lhs, rhs in _table("boolean-algebra-laws-explained", "A")[2]:
        a, b = int(A_), int(B_)
        assert (int(lhs), int(rhs)) == (N(a & b), N(a) | N(b))
    assert sorted(str(_ba.quine_mccluskey([1, 2, 3], 2, ["A", "B"])[0]).replace(" ", "").split("+")) == ["A", "B"]   # minterms 1,2,3 = A + B


def test_graph_theory_examples():
    g = go.build_graph("A,B,C,D,E", "A-B,A-C,B-C,B-D,C-D,D-E", False)
    deg = go.degree_sequence(g)
    assert deg == {"A": 2, "B": 3, "C": 3, "D": 3, "E": 1} and sum(deg.values()) == 12 == 2 * 6
    odd = [v for v, d in deg.items() if d % 2]
    assert odd == ["B", "C", "D", "E"] and len(odd) % 2 == 0
    assert go.euler_path_or_circuit(g)["exists"] is False
    edges = {frozenset(e) for e in ("AB", "AC", "BC", "BD", "CD", "DE")}
    assert all(frozenset(p) in edges for p in ("AB", "BC", "CD", "DE"))                           # A-B-C-D-E is a Hamiltonian path
    assert go.hamiltonian_path_or_cycle(g)["exists"] is False                                      # no Hamiltonian cycle: E has degree 1
    sq = go.build_graph("A,B,C,D", "A-B,B-C,C-D,D-A", False)
    ec = go.euler_path_or_circuit(sq)
    assert ec["exists"] and ec["type"] == "circuit" and go.is_bipartite(sq)[0] is True
    assert 5 * 4 // 2 == 10 and 7 - 1 == 6
    assert sorted(deg.values(), reverse=True) == [3, 3, 3, 2, 1]


def test_relations_and_functions_examples():
    els = [1, 2, 3]
    R = {(1, 2), (2, 3)}
    refl = all((a, a) in R for a in els)
    sym = all((b, a) in R for a, b in R)
    anti = all(not ((b, a) in R and a != b) for a, b in R)
    trans = all((a, d) in R for a, b in R for c, d in R if b == c)
    assert (refl, sym, anti, trans) == (False, False, True, False)
    res = _rel.analyze_relation("1,2,3", "(1,1),(2,2),(3,3),(1,2),(2,1)")
    assert res["is_equivalence_relation"] and [sorted(c) for c in res["equivalence_classes"]] == [[1, 2], [3]]
    mod3 = [(x, y) for x in range(1, 7) for y in range(1, 7) if (x - y) % 3 == 0]
    r3 = _rel.analyze_relation("1,2,3,4,5,6", ",".join(f"({x},{y})" for x, y in mod3))
    assert len(mod3) == 12 == 3 * 2 * 2 and r3["is_equivalence_relation"]
    assert sorted(sorted(c) for c in r3["equivalence_classes"]) == [[1, 4], [2, 5], [3, 6]]
    div = [(x, y) for x in (1, 2, 3, 4, 6) for y in (1, 2, 3, 4, 6) if y % x == 0]
    assert _rel.analyze_relation("1,2,3,4,6", ",".join(f"({x},{y})" for x, y in div))["is_partial_order"]
    assert 2 ** 9 == 512
    funcs = list(_it.product([0, 1], repeat=3))                       # all functions {a,b,c} -> {0,1}
    assert len(funcs) == 8 and sum(1 for f in funcs if len(set(f)) == 2) == 6               # onto = 2^3 - 2
    assert sum(1 for f in _it.product(range(3), repeat=2) if len(set(f)) == 2) == 6 == math.perm(3, 2)   # injections {a,b} -> {0,1,2}
    xs = range(-50, 51)
    assert len({2 * x for x in xs}) == len(xs) and 3 not in {2 * x for x in xs}              # 2x: one-to-one, misses odd numbers
    assert {x + 1 for x in xs} >= set(range(-49, 51))                                         # x+1 hits everything in range
    assert 2 ** 2 == (-2) ** 2 and 2 != -2                                                    # x^2 is not one-to-one


def test_set_examples():
    A, B, U = {1, 2, 3, 4}, {3, 4, 5}, {1, 2, 3, 4, 5, 6}
    assert (A | B, A & B, A - B, B - A, A ^ B) == ({1, 2, 3, 4, 5}, {3, 4}, {1, 2}, {5}, {1, 2, 5})
    assert U - A == {5, 6} and 2 ** len(A) == 16 and len(list(_it.product(A, B))) == 12
    r = _so.all_operations("1,2,3,4", "3,4,5")
    assert (set(r["union"]), set(r["intersection"]), r["power_set_A_size"], len(r["cartesian_product"])) == ({1, 2, 3, 4, 5}, {3, 4}, 16, 12)
    assert 60 + 45 - 20 == 85 and 100 - 85 == 15 and 60 - 20 == 40 and 45 - 20 == 25
    nums = range(1, 31)
    a, b, c = ({n for n in nums if n % k == 0} for k in (2, 3, 5))
    assert (len(a), len(b), len(c), len(a & b), len(a & c), len(b & c), len(a & b & c)) == (15, 10, 6, 5, 3, 2, 1)
    assert len(a | b | c) == 22 == 15 + 10 + 6 - 5 - 3 - 2 + 1
    rng = _random.Random(5)
    for _ in range(200):                                              # the stated identities, on random sets
        X, Y, Z = (set(rng.sample(range(10), rng.randint(0, 10))) for _ in range(3))
        full = set(range(10))
        assert full - (X | Y) == (full - X) & (full - Y) and full - (X & Y) == (full - X) | (full - Y)
        assert X & (Y | Z) == (X & Y) | (X & Z) and X | (Y & Z) == (X | Y) & (X | Z)
        assert X - Y == X & (full - Y) and (X <= Y) == ((X & Y) == X)
        assert len(X | Y | Z) == len(X) + len(Y) + len(Z) - len(X & Y) - len(X & Z) - len(Y & Z) + len(X & Y & Z)
