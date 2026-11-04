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
