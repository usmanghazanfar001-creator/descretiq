"""
Independent recomputation of every numeric claim in the worked examples of
content/*.py, plus a structural check of the guide schema.

Run:  python tests/verify_guides.py
Exit code is non-zero if any check fails, so this can run in CI.
"""
import itertools, heapq, sys, os
from math import comb, perm, factorial, gcd, log2
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from content import GUIDES

FAILS = []
def check(cond, msg):
    if not cond:
        FAILS.append(msg); print("FAIL", msg)

T = [True, False]; imp = lambda a, b: (not a) or b

# --- propositional / predicate / sets / functions / relations
check(all(imp(imp(p, q) and imp(q, r), imp(p, r)) for p in T for q in T for r in T), "hypothetical syllogism")
check(all(imp((p or q) and not p, q) for p in T for q in T), "disjunctive syllogism")
check(all((not (p and q)) == ((not p) or (not q)) for p in T for q in T), "De Morgan")
D = range(1, 4)
check(all(any(x + y == 4 for y in D) for x in D) and not any(all(x + y == 4 for x in D) for y in D), "quantifier order")
A, B, U = {1,2,3,4,5}, {4,5,6,7}, set(range(1, 9))
check((A|B, A&B, A-B, B-A, A^B, U-A) == ({1,2,3,4,5,6,7}, {4,5}, {1,2,3}, {6,7}, {1,2,3,6,7}, {6,7,8}), "set ops")
check(4**3 == 64 and perm(4, 3) == 24, "function counts")
def tc(R):
    R = set(R)
    while True:
        n = {(a, d) for (a, b) in R for (c, d) in R if b == c} | R
        if n == R: return R
        R = n
check(tc({(1,2),(2,3),(3,4)}) == {(1,2),(2,3),(3,4),(1,3),(2,4),(1,4)}, "transitive closure")

# --- counting / number theory / proofs / probability / recurrences
check(comb(8,3) == 56 and perm(8,3) == 336 == 56*6 and factorial(5)//4 == 30, "counting examples")
check(factorial(11)//(factorial(4)**2*factorial(2)) == 34650 and -(-25//12) == 3, "MISSISSIPPI / pigeonhole")
check(comb(52,5) == 2598960 and comb(10,3) == 120 and factorial(5) == 120 and 62**8 == 218340105584896, "counting practice")
def eg(a, b):
    if b == 0: return a, 1, 0
    g, x, y = eg(b, a % b); return g, y, x - (a // b) * y
check(eg(252, 198) == (18, 4, -5) and 252*198//18 == 2772 and 4*252 - 5*198 == 18, "Bezout")
check(all(x % m == r for x, m, r in [(23,3,2),(23,5,3),(23,7,2)]) and 8 % 3 == 2 and 8 % 5 == 3, "CRT")
check(7*23 % 40 == 1 and pow(3, 100, 7) == 4 and sum(gcd(k, 36) == 1 for k in range(1, 37)) == 12, "inverse/Fermat/phi")
check(40**2 + 40 + 41 == 41**2 and 2*3 % 6 == 2*0 % 6 and 3 % 6 != 0, "proof pitfalls")
check(all(sum(range(1, n+1)) == n*(n+1)//2 for n in range(1, 300)), "sum formula")
check(sum(a + b == 8 for a in range(1,7) for b in range(1,7)) == 5, "dice")
check(abs(.95*.01/(.95*.01 + .05*.99) - 0.161) < .001, "Bayes")
E = sum(F(k, 6) for k in range(1, 7)) * 0 + sum(F(1, 6)*k for k in range(1, 7))
check(E == F(7,2) and sum(F(1,6)*k*k for k in range(1,7)) - E**2 == F(35,12), "die E/Var")
a = [1]
for n in range(1, 12): a.append(2*a[-1] + 3)
check(all(a[n] == 2**(n+2) - 3 for n in range(12)), "a_n=2a+3")
b = [1, 4]
for n in range(2, 12): b.append(5*b[-1] - 6*b[-2])
check(all(b[n] == 2*3**n - 2**n for n in range(12)), "5a-6a")
h = [0]
for n in range(1, 12): h.append(2*h[-1] + 1)
check(all(h[n] == 2**n - 1 for n in range(12)), "hanoi")

# --- graphs / trees / matrices
edges = ["AB","BC","CD","DA","AC"]; deg = {v: sum(v in e for e in edges) for v in "ABCD"}
check(deg == {"A":3,"B":2,"C":3,"D":2} and {frozenset(w) for w in ["AB","BC","CD","DA","AC"]} == {frozenset("ABCDAC"[i:i+2]) for i in range(5)}, "graph example")
check(comb(7,2) == 21 and 3+3+3+5 == 14, "K7 / Konigsberg")
g = {"A":{"B":4,"C":2},"C":{"A":2,"B":1,"D":8},"B":{"A":4,"C":1,"D":5},"D":{"B":5,"C":8,"E":3},"E":{"D":3}}
dist = {v: 1e9 for v in g}; dist["A"] = 0; pq = [(0, "A")]
while pq:
    d, u = heapq.heappop(pq)
    if d > dist[u]: continue
    for v, w in g[u].items():
        if d + w < dist[v]: dist[v] = d + w; heapq.heappush(pq, (dist[v], v))
check(dist == {"A":0,"B":3,"C":2,"D":8,"E":11}, "Dijkstra")
dag = {"A":["B","C"],"B":["D"],"C":["D"],"D":[]}
check(sorted(p for p in itertools.permutations("ABCD") if all(p.index(u) < p.index(v) for u in dag for v in dag[u])) == [tuple("ABCD"), tuple("ACBD")], "topological orders")
pre = lambda n: [] if n is None else [n[0]] + pre(n[1]) + pre(n[2])
ino = lambda n: [] if n is None else ino(n[1]) + [n[0]] + ino(n[2])
post = lambda n: [] if n is None else post(n[1]) + post(n[2]) + [n[0]]
t = ("A", ("B", ("D",None,None), ("E",None,None)), ("C", None, ("F",None,None)))
check("".join(pre(t)) == "ABDECF" and "".join(ino(t)) == "DBEACF" and "".join(post(t)) == "DEBFCA", "traversals")
try:
    import numpy as np
    Am, Bm = np.array([[1,2],[3,4]]), np.array([[0,1],[1,0]])
    check((Am@Bm == [[2,1],[4,3]]).all() and (Bm@Am == [[3,4],[1,2]]).all() and round(np.linalg.det(Am)) == -2
          and np.allclose(np.linalg.inv(Am), [[-2,1],[1.5,-.5]]), "matrix example")
    M = np.array([[0,1,0],[1,0,1],[0,1,0]]); check((M@M == [[1,0,1],[0,2,0],[1,0,1]]).all(), "adjacency power")
except ImportError:
    print("numpy not installed: skipped matrix checks")

# --- boolean / circuits / algebra / complexity / automata / coding
Z = [0, 1]
check(all(((x&y)|(x&(1-y))|((1-x)&y)) == (x|y) and (x|((1-x)&y)) == (x|y) for x in Z for y in Z), "boolean simplification")
check(all(((a_, b_, c_) in [(0,0,1),(0,1,1),(1,0,1),(1,1,1)]) == (c_ == 1) for a_ in Z for b_ in Z for c_ in Z) and 2**(2**3) == 256 and int("011", 2) == 3, "minterms")
fa = lambda a, b, c: (a ^ b ^ c, (a & b) | (c & (a ^ b)))
def ripple(x, y, n=4):
    c = out = 0
    for i in range(n):
        s, c = fa((x >> i) & 1, (y >> i) & 1, c); out |= s << i
    return out | (c << n)
check(fa(1,1,1) == (1,1) and ripple(6,7) == 13 and all(ripple(x,y) == x+y for x in range(16) for y in range(16)), "adders")
check([x for x in range(4) if 2*x % 4 == 1] == [] and all(any(a_*b_ % 5 == 1 for b_ in range(1,5)) for a_ in range(1,5)) and (5-3)-1 == 1 and 5-(3-1) == 3, "algebraic structures")
check(sum(gcd(k, 6) == 1 for k in range(1, 6)) == 2, "Z6 generators")
arr = [3,8,12,17,23,31,45,52]; lo, hi, mids = 0, 7, []
while lo <= hi:
    m = (lo + hi)//2; mids.append(m)
    if arr[m] == 23: break
    lo, hi = (m+1, hi) if arr[m] < 23 else (lo, m-1)
check(mids == [3,5,4] and int(log2(8)) + 1 == 4 and int(log2(1_000_000)) + 1 == 20, "binary search")
x = [5,1,4,2]; orig = x[:]; sw = 0
for p_ in range(3):
    for i in range(3 - p_):
        if x[i] > x[i+1]: x[i], x[i+1] = x[i+1], x[i]; sw += 1
check(x == [1,2,4,5] and sw == 4 == sum(orig[i] > orig[j] for i in range(4) for j in range(i+1, 4)), "bubble sort")
check(2**4 == 4**2 and all(2**n > n*n for n in range(5, 60)) and factorial(20) == 2432902008176640000 and 2**20 == 1048576, "growth")
def run(delta, start, acc, s):
    q = start
    for ch in s: q = delta[(q, ch)]
    return q in acc
par = {("E","0"):"E",("E","1"):"O",("O","0"):"O",("O","1"):"E"}
end01 = {("q0","0"):"q1",("q0","1"):"q0",("q1","0"):"q1",("q1","1"):"q2",("q2","0"):"q1",("q2","1"):"q0"}
check(not run(par,"E",{"E"},"1011") and run(par,"E",{"E"},"1001"), "parity DFA")
check(all(run(end01,"q0",{"q2"},"".join(s)) == "".join(s).endswith("01") for n in range(9) for s in itertools.product("01", repeat=n)), "ends-in-01 DFA")
check(sum(a != b for a, b in zip("10110", "11100")) == 2 and "1101001".count("1") == 4, "Hamming distance / parity")
def enc(d1, d2, d3, d4): return [(d1+d2+d4)%2, (d1+d3+d4)%2, d1, (d2+d3+d4)%2, d2, d3, d4]
def syn(w): return 4*((w[3]+w[4]+w[5]+w[6])%2) + 2*((w[1]+w[2]+w[5]+w[6])%2) + ((w[0]+w[2]+w[4]+w[6])%2)
cw = enc(1,0,1,1); r = cw[:]; r[5] ^= 1
check("".join(map(str, cw)) == "0110011" and "".join(map(str, r)) == "0110001" and syn(r) == 6, "Hamming(7,4) example")
check(all(syn([bit ^ (i == e) for i, bit in enumerate(enc(*d))]) == e+1 for d in itertools.product([0,1], repeat=4) for e in range(7)) and 2**4*8 == 2**7, "Hamming(7,4) exhaustive")

# --- SEO guide sections (content/seo.py): checked by brute force AND against the site's own engines
# How to find a recurrence relation: Hanoi, no two consecutive 0s, regions made by n lines
hn = [0]
for n in range(1, 12): hn.append(2*hn[-1] + 1)
check(hn[1:5] == [1, 3, 7, 15] and all(hn[n] == 2**n - 1 for n in range(12)), "Hanoi recurrence")
def no00(n): return sum("00" not in "".join(t) for t in itertools.product("01", repeat=n))
check([no00(n) for n in range(1, 9)] == [2, 3, 5, 8, 13, 21, 34, 55], "binary strings with no 00 (Fibonacci-type)")
def regions(n):                      # brute-force regions by Euler's formula is overkill; use the incremental argument + known values
    r = 1
    for k in range(1, n+1): r += k
    return r
check([regions(n) for n in range(0, 5)] == [1, 2, 4, 7, 11] and all(regions(n) == 1 + n*(n+1)//2 for n in range(30)), "regions by n lines")
from logic_engine import recurrence_ops as rc_ops, relations_ops as rel_ops, boolean_algebra as bo_eng
check(list(rc_ops.first_order_terms(0, 2, 1, 5)) == [0, 1, 3, 7, 15], "engine: Hanoi terms")
# transitive closure example, via brute force and via the site's engine
R = {(1,2),(2,3),(3,4),(4,2)}
expect = {(a, b) for a in range(1,5) for b in range(1,5) if (a, b) in tc(R)}
check(len(expect) == 12 and expect == {(1,2),(1,3),(1,4),(2,2),(2,3),(2,4),(3,2),(3,3),(3,4),(4,2),(4,3),(4,4)}, "closure example (brute force)")
eng = rel_ops.relation_closure("1,2,3,4", "(1,2),(2,3),(3,4),(4,2)", "transitive")
check({tuple(p) for p in eng["closure"]} == expect, "closure example matches the site's engine")
# boolean example
tt = bo_eng.truth_table("(A AND B) OR (NOT A AND NOT B)")
check(tt["minterms"] == [0, 3] and bo_eng.quine_mccluskey(tt["minterms"], 2, tt["variables"])[0] == "A'.B' + A.B", "boolean example matches the site's engine")
check(all(((a_ == b_) == (a_*2 + b_ in (0, 3))) for a_ in Z for b_ in Z), "XNOR minterms")

# --- Long-form guides (content/articles.py): every table cell and number is recomputed
from content.articles import ARTICLES
TF = lambda b: "T" if b else "F"
def table(slug, sec_id):
    sec = next(x for x in ARTICLES[slug]["sections"] if x["id"] == sec_id)
    return next(b for b in sec["blocks"] if b[0] == "table")
# truth tables
rows = [(p_, q_) for p_ in (True, False) for q_ in (True, False)]
check(table("how-to-make-a-truth-table", "connectives")[2] == [[TF(p_), TF(q_), TF(p_ and q_), TF(p_ or q_), TF((not p_) or q_), TF(p_ == q_), TF(p_ != q_)] for p_, q_ in rows], "article: connective table")
check(table("how-to-make-a-truth-table", "example-1")[2] == [[TF(p_), TF(q_), TF(p_ or q_), TF(p_ and q_), TF(not (p_ and q_)), TF((p_ or q_) and not (p_ and q_))] for p_, q_ in rows], "article: example 1 table")
rows3 = [(a_, b_, c_) for a_ in (True, False) for b_ in (True, False) for c_ in (True, False)]
check(table("how-to-make-a-truth-table", "example-2")[2] == [[TF(a_), TF(b_), TF(c_), TF(b_ or c_), TF((not a_) or (b_ or c_))] for a_, b_, c_ in rows3], "article: example 2 table")
check([r_[-1] for r_ in table("how-to-make-a-truth-table", "example-1")[2]] == [TF(p_ != q_) for p_, q_ in rows], "article: example 1 is XOR")
check([i for i, (a_, b_, c_) in enumerate(rows3) if not ((not a_) or (b_ or c_))] == [3], "article: only the row T,F,F is false")
check(all(((not p_) or q_) == ((not (p_ and (not q_)))) and ((not p_) or q_) == ((not p_) or q_) for p_, q_ in rows), "article: P->Q == not P or Q")
# Boolean simplification
B2 = [(a_, b_) for a_ in (0, 1) for b_ in (0, 1)]
check(all(((a_ & b_) | (a_ & (1-b_)) | ((1-a_) & b_)) == (a_ | b_) for a_, b_ in B2), "article: AB+AB'+A'B = A+B")
B3 = list(itertools.product((0, 1), repeat=3))
check(all(((a_ & b_) | ((1-a_) & c_) | (b_ & c_)) == ((a_ & b_) | ((1-a_) & c_)) for a_, b_, c_ in B3), "article: consensus theorem")
check(all((a_ | (b_ & c_)) == ((a_ | b_) & (a_ | c_)) for a_, b_, c_ in B3), "article: OR distributive law")
mins = {0, 1, 3, 7}
check(all(((a_ * 4 + b_ * 2 + c_) in mins) == bool(((1-a_) & (1-b_)) | (b_ & c_)) for a_, b_, c_ in B3), "article: K-map answer A'B' + BC")
kmap = table("how-to-simplify-boolean-expressions", "kmap")
gray = [(0, 0), (0, 1), (1, 1), (1, 0)]
check(kmap[2] == [[str(a_)] + [str(int((a_ * 4 + b_ * 2 + c_) in mins)) for b_, c_ in gray] for a_ in (0, 1)], "article: K-map cells")
check(kmap[1] == ["A \\ BC", "00", "01", "11", "10"], "article: K-map header (Gray code)")
# recurrences
def count_no00(n): return sum("00" not in "".join(t) for t in itertools.product("012", repeat=n))
check([count_no00(n) for n in range(1, 6)] == [3, 8, 22, 60, 164], "article: ternary strings without 00")
tern = [1, 3]
for n in range(2, 6): tern.append(2*tern[-1] + 2*tern[-2])
check(tern == [1, 3, 8, 22, 60, 164], "article: a(n) = 2a(n-1) + 2a(n-2)")
def subsets_no_consec(n): return sum(all(not (m_ >> i & 1 and m_ >> (i+1) & 1) for i in range(n-1)) for m_ in range(2**n))
check([subsets_no_consec(n) for n in range(0, 7)] == [1, 2, 3, 5, 8, 13, 21], "article: subsets with no consecutive integers")
st = [1, 1, 2]
for n in range(3, 8): st.append(st[-1] + st[-2] + st[-3])
def stairs(n, memo={}):
    if n < 0: return 0
    if n == 0: return 1
    return sum(stairs(n - k) for k in (1, 2, 3))
check(st[:7] == [1, 1, 2, 4, 7, 13, 24] and all(stairs(n) == st[n] for n in range(8)), "article: stair recurrence")
bal = 1000.0; bals = []
for n in range(2): bal = bal * 1.01 + 100; bals.append(round(bal, 2))
check(bals == [1110.00, 1221.10], "article: interest recurrence")
T = {1: 0}
for n in (2, 4, 8): T[n] = 2*T[n//2] + n
check(T == {1: 0, 2: 2, 4: 8, 8: 24} and all(T[n] == n * int(log2(n)) for n in (2, 4, 8)), "article: merge sort recurrence")
# induction claims
check(all(sum(2*i - 1 for i in range(1, n+1)) == n*n for n in range(1, 200)), "article: sum of odd numbers")
check(all(2**n >= n*n for n in range(4, 300)) and 2**3 < 3**2 and 2**4 == 4**2, "article: 2^n >= n^2 from 4 (fails at 3)")
check(all(k*k - 2*k - 1 >= 7 for k in range(4, 300)) and all(2*k*k - (k+1)**2 == k*k - 2*k - 1 for k in range(1, 50)), "article: inequality step")
check(all((n**3 - n) % 6 == 0 for n in range(1, 500)), "article: 6 | n^3 - n")
check(all((k+1)**3 - (k+1) == (k**3 - k) + 3*k*(k+1) for k in range(1, 100)), "article: divisibility step identity")
fibs = [None, 1, 1]
for n in range(3, 101): fibs.append(fibs[-1] + fibs[-2])
check(all(fibs[n] < 2**n for n in range(1, 101)), "article: F(n) < 2^n")

# --- Transitive closure page (content/seo.py): the Warshall table is recomputed step by step
def warshall_log(R, V):
    cur = set(R); log = [("start", "none (R itself)", len(cur))]
    for k in V:
        new = sorted((i, j) for i in V for j in V if (i, k) in cur and (k, j) in cur and (i, j) not in cur)
        cur |= set(new); log.append((str(k), new, len(cur)))
    return log
from content.seo import EXTRA_TOOLS
sec = next(x for x in EXTRA_TOOLS["transitive-closure-calculator"]["sections"] if x["id"] == "warshall")
tbl = next(b for b in sec["blocks"] if b[0] == "table")
log = warshall_log({(1,2),(2,3),(3,4),(4,2)}, [1, 2, 3, 4])
check(len(tbl[2]) == len(log), "closure page: one row per step")
for row, (k, new, total) in zip(tbl[2], log):
    if k == "start":
        ok = row[1].startswith("none")
    elif not new:
        ok = row[1].startswith("none")                        # e.g. "none (nothing points to 1)"
    else:
        ok = row[1] == ", ".join(f"({a},{b})" for a, b in new)
    check(row[0] == k and ok and row[2] == str(total), f"closure page: Warshall row {k}")
check(log[-1][2] == 12, "closure page: 12 pairs in the final closure")

# --- schema
from routes.main import MODULES
calculators = {m["slug"] for m in MODULES if not m.get("gated")}
check(set(GUIDES) == calculators, f"guide keys must equal calculator slugs; diff={set(GUIDES) ^ calculators}")
for slug, gd in GUIDES.items():
    check(len(gd["intro"]) >= 1 and len(gd["concepts"]) == 4 and len(gd["examples"]) == 2 and len(gd["mistakes"]) >= 4
          and len(gd["applications"]) == 3 and len(gd["practice"]) == 3, f"{slug}: unexpected shape")

print("\nALL CHECKS PASSED" if not FAILS else f"\n{len(FAILS)} FAILED")
sys.exit(1 if FAILS else 0)
