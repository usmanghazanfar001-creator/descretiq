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
