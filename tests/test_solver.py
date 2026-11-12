"""Universal problem solver: every answer is checked against an independent implementation on many inputs, the API and
page are exercised end to end, and hostile text must never produce a crash or a wrong answer."""
import itertools
import json
import math
import random
import re
from fractions import Fraction

import pytest

import app as A
import database
import routes.main as rmain
from logic_engine import propositional as pl
from logic_engine import solver as S

RNG = random.Random(20261108)
BASE = "https://descretiq.online"
H = {"X-Forwarded-Proto": "https"}


def steps_text(sol):
    return " ".join(st for sec in sol["sections"] for st in sec["steps"])


def matrices(sol):
    return [m for sec in sol["sections"] for m in sec.get("matrices", [])]


def tables(sol):
    return [sec["table"] for sec in sol["sections"] if sec.get("table")]


# ------------------------------------------------------------------ the headline example, section by section
def test_transitive_closure_example_has_every_step_the_brief_asks_for():
    sol = S.solve("Find the transitive closure of R = {(1,2), (2,3), (3,4)}.")
    headings = [s["heading"] for s in sol["sections"]]
    assert [h.split(". ", 1)[1] for h in headings] == ["Identify the relation", "Construct the adjacency matrix", "Boolean matrix operations",
                                                       "Intermediate calculations", "Final transitive closure", "Why this is correct"]
    assert sol["answer"] == "Transitive closure R⁺ = {(1,2), (1,3), (1,4), (2,3), (2,4), (3,4)}"
    m = matrices(sol)
    assert m[0]["rows"] == [[0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1], [0, 0, 0, 0]]                  # adjacency matrix
    assert m[-1]["rows"] == [[0, 1, 1, 1], [0, 0, 1, 1], [0, 0, 0, 1], [0, 0, 0, 0]]                  # closure matrix
    assert sol["alternatives"] and sol["verified"] is True and sol["url"] == "/relations"


def _random_relation(n):
    els = list(range(1, n + 1))
    return els, sorted({(a, b) for a in els for b in els if RNG.random() < 0.22})


def _reach(els, pairs):
    out = set()
    for s in els:
        seen, todo = set(), [b for a, b in pairs if a == s]
        while todo:
            v = todo.pop()
            if v not in seen:
                seen.add(v)
                todo += [b for a, b in pairs if a == v]
        out |= {(s, v) for v in seen}
    return out


def test_transitive_closure_matches_reachability_on_random_relations():
    done = 0
    while done < 150:
        n = RNG.randint(1, 7)
        els, pairs = _random_relation(n)
        if not pairs:
            continue
        text = f"transitive closure of R = {{{', '.join(f'({a},{b})' for a, b in pairs)}}} on {{{','.join(map(str, els))}}}"
        sol = S.solve(text)
        ms = matrices(sol)
        final = {(els[i], els[j]) for i in range(n) for j in range(n) if ms[-1]["rows"][i][j]}
        assert final == _reach(els, pairs), text
        # the stage matrices only ever gain ones, and the first stage matrix contains the original relation
        stages = ms[1:-1]
        for prev, nxt in zip(stages, stages[1:]):
            assert all(nxt["rows"][i][j] >= prev["rows"][i][j] for i in range(n) for j in range(n))
        assert ms[0]["rows"] == [[1 if (els[i], els[j]) in set(pairs) else 0 for j in range(n)] for i in range(n)]
        done += 1


def test_closure_handles_cycles_self_loops_and_string_elements():
    sol = S.solve("transitive closure of R = {(a,b), (b,a), (c,c)}")
    assert "(a,a)" in sol["answer"] and "(b,b)" in sol["answer"] and "(c,c)" in sol["answer"] and "(a,b)" in sol["answer"]
    assert "(a,c)" not in sol["answer"]
    already = S.solve("transitive closure of R = {(1,2), (2,3), (1,3)}")
    assert "already transitive" in steps_text(already)


def test_relation_properties_match_definitions():
    for _ in range(120):
        n = RNG.randint(1, 4)
        els, pairs = _random_relation(n)
        if not pairs:
            continue
        s = set(pairs)
        refl = all((e, e) in s for e in els)
        sym = all((b, a) in s for a, b in s)
        anti = all(not ((b, a) in s and a != b) for a, b in s)
        trans = all((a, d) in s for a, b in s for c, d in s if b == c)
        sol = S.solve(f"Is the relation R = {{{', '.join(f'({a},{b})' for a, b in pairs)}}} on {{{','.join(map(str, els))}}} reflexive, symmetric or transitive?")
        rows = dict(tables(sol)[0]["rows"])
        assert (rows["Reflexive"], rows["Symmetric"], rows["Antisymmetric"], rows["Transitive"]) == tuple("Yes" if x else "No" for x in (refl, sym, anti, trans))
        assert rows["Equivalence relation (reflexive, symmetric, transitive)"] == ("Yes" if refl and sym and trans else "No")


# ------------------------------------------------------------------ number theory
def test_gcd_lcm_match_math_in_many_phrasings():
    for _ in range(150):
        a, b = RNG.randint(-300, 300), RNG.randint(-300, 300)
        if a == 0 and b == 0:
            continue
        phrase = RNG.choice(["gcd of {a} and {b}", "gcd({a}, {b})", "What is the greatest common divisor of {a} and {b}?", "HCF of {a}, {b}"]).format(a=a, b=b)
        assert S.solve(phrase)["answer"] == f"gcd({a}, {b}) = {math.gcd(a, b)}", phrase
        if a and b:
            lcm = S.solve(f"lcm of {a} and {b}")
            assert f"lcm({a}, {b}) = {math.lcm(a, b)}" in lcm["answer"]


def test_gcd_edge_cases():
    assert S.solve("gcd of 0 and 5")["answer"] == "gcd(0, 5) = 5"
    assert S.solve("gcd of -48 and 18")["answer"] == "gcd(-48, 18) = 6"
    assert "absolute values" in steps_text(S.solve("gcd of -48 and 18"))
    with pytest.raises(S.SolveError, match="not defined"):
        S.solve("gcd of 0 and 0")
    assert S.solve("gcd of 252 and 105")["alternatives"][0]["title"] == "Prime factorization"


def test_extended_euclid_gives_a_valid_bezout_identity():
    for _ in range(100):
        a, b = RNG.randint(1, 500), RNG.randint(1, 500)
        sol = S.solve(f"extended euclidean algorithm for {a} and {b}")
        m = re.fullmatch(r"(\d+) = \((-?\d+)\)\((-?\d+)\) \+ \((-?\d+)\)\((-?\d+)\)", sol["answer"])
        g, x, aa, y, bb = map(int, m.groups())
        assert (g, aa, bb) == (math.gcd(a, b), a, b) and a * x + b * y == g


def test_modular_inverse_matches_pow_and_rejects_non_coprime():
    for _ in range(150):
        m, a = RNG.randint(2, 200), RNG.randint(1, 400)
        if math.gcd(a, m) == 1:
            sol = S.solve(f"inverse of {a} mod {m}")
            assert sol["answer"] == f"{a}⁻¹ ≡ {pow(a, -1, m)} (mod {m})"
        else:
            with pytest.raises(S.SolveError, match="no inverse"):
                S.solve(f"inverse of {a} mod {m}")


def test_primes_and_factorization_match_trial_division():
    def naive(n):
        out, d = [], 2
        while d * d <= n:
            while n % d == 0:
                out.append(d)
                n //= d
            d += 1
        return out + ([n] if n > 1 else [])
    for n in list(range(2, 120)) + [RNG.randint(1000, 10 ** 7) for _ in range(40)]:
        f = naive(n)
        assert S.solve(f"is {n} prime?")["answer"] == f"{n} is {'prime' if f == [n] else 'composite'}."
        ans = S.solve(f"prime factorization of {n}")["answer"].replace("×", "*").replace(" ", "")
        assert eval(ans.split("=", 1)[1].replace("^", "**")) == n
    assert S.solve("is 1 prime?")["answer"] == "1 is not prime."
    assert S.solve("is 2305843009213693951 prime?")["answer"].endswith("prime.")                  # 2^61 - 1


def test_totient_matches_direct_count():
    for n in range(1, 200, 7):
        assert S.solve(f"euler totient of {n}")["answer"] == f"φ({n}) = {sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1)}"


# ------------------------------------------------------------------ counting
@pytest.mark.parametrize("text,expected", [("C(10,3)", 120), ("10 choose 3", 120), ("10C3", 120), ("How many ways can you choose 3 people from 10?", 120),
                                           ("P(8,3)", 336), ("8P3", 336), ("permutations of 8 items taken 3", 336), ("5!", 120), ("factorial of 6", 720), ("0!", 1)])
def test_counting_phrasings(text, expected):
    assert S.solve(text)["answer"].split("= ")[-1] == str(expected)


def test_counting_matches_math_everywhere():
    for n in range(0, 25):
        for r in range(0, n + 1):
            assert S.solve(f"C({n},{r})")["answer"] == f"C({n}, {r}) = {math.comb(n, r)}"
            assert S.solve(f"P({n},{r})")["answer"] == f"P({n}, {r}) = {math.perm(n, r)}"
    with pytest.raises(S.SolveError, match="cannot choose"):
        S.solve("C(3,5)")


# ------------------------------------------------------------------ logic
def _formula(rng, vs, depth):
    if depth == 0 or rng.random() < 0.25:
        v = rng.choice(vs)
        return v, (lambda env, v=v: env[v])
    op = rng.choice(["~", "&", "|", "->", "<->"])
    if op == "~":
        t, f = _formula(rng, vs, depth - 1)
        return f"~({t})", (lambda env, f=f: not f(env))
    t1, f1 = _formula(rng, vs, depth - 1)
    t2, f2 = _formula(rng, vs, depth - 1)
    fn = {"&": lambda a, b: a and b, "|": lambda a, b: a or b, "->": lambda a, b: (not a) or b, "<->": lambda a, b: a == b}[op]
    return f"({t1}) {op} ({t2})", (lambda env, f1=f1, f2=f2, fn=fn: fn(f1(env), f2(env)))


def test_truth_table_solution_matches_brute_force_and_normal_forms_are_equivalent():
    for _ in range(120):
        vs = RNG.sample(list("PQRS"), RNG.randint(1, 3))
        text, fn = _formula(RNG, vs, 3)
        sol = S.solve(f"truth table for {text}")
        tbl = tables(sol)[0]
        variables = [h for h in tbl["headers"] if h in vs]
        for row in tbl["rows"]:
            env = {v: row[i] == "T" for i, v in enumerate(variables)}
            assert (row[-1] == "T") == fn(env), text
        # the printed DNF and CNF must each be logically identical to the original formula
        forms = re.findall(r"normal form[^:]*: (.+)$", " ".join(sol["sections"][-1]["steps"]) and "\n".join(sol["sections"][-1]["steps"]), re.M)
        for form in forms:
            if form.startswith("none") or "none" in form[:6]:
                continue
            node = pl.parse_expression(form.replace("∧", "&").replace("∨", "|").replace("¬", "~"))
            for combo in itertools.product([True, False], repeat=len(variables)):
                env = dict(zip(variables, combo))
                assert pl.evaluate(node, env) == fn(env), (text, form)


@pytest.mark.parametrize("text,word", [("Is P | ~P a tautology?", "tautology"), ("Is P & ~P a contradiction?", "contradiction"), ("Is P -> Q a tautology?", "contingency"),
                                       ("is (P & Q) -> P a tautology", "tautology"), ("Is ((P -> Q) & P) -> Q a tautology?", "tautology"),
                                       ("Is ((P -> Q) & Q) -> P a tautology?", "contingency")])
def test_classification(text, word):
    assert f"is a {word}" in S.solve(text)["answer"]


@pytest.mark.parametrize("text,eq", [("Are P -> Q and ~P | Q equivalent?", True), ("Are P -> Q and Q -> P equivalent?", False), ("~(P & Q) ≡ ~P | ~Q", True),
                                     ("Is P <-> Q equivalent to (P -> Q) & (Q -> P)?", True), ("show that P -> Q is equivalent to ~Q -> ~P", True),
                                     ("Are ~(P | Q) and ~P | ~Q equivalent?", False)])
def test_equivalence(text, eq):
    sol = S.solve(text)
    assert ("≡" in sol["answer"]) is eq and ("≢" in sol["answer"]) is (not eq)


def test_unicode_notation_is_understood():
    assert S.solve("truth table for P ∧ Q ∨ ¬R")["answer"] == S.solve("truth table for P & Q | ~R")["answer"]
    assert S.solve("Is P → Q equivalent to ¬P ∨ Q?")["answer"].count("≡") == 1


# ------------------------------------------------------------------ sets
def test_set_operations_match_python_sets():
    for _ in range(100):
        a, b = RNG.sample(range(1, 15), RNG.randint(1, 7)), RNG.sample(range(1, 15), RNG.randint(1, 7))
        A_, B_ = set(a), set(b)
        sol = S.solve(f"A = {{{','.join(map(str, a))}}}, B = {{{','.join(map(str, b))}}}: find the union, intersection and difference")
        ans = sol["answer"]
        def get(label):
            return {int(x) for x in re.search(re.escape(label) + r"[^=]*= \{([^}]*)\}", ans).group(1).split(",") if x.strip()}
        assert get("A ∪ B") == A_ | B_ and get("A ∩ B") == A_ & B_ and get("A − B") == A_ - B_ and get("B − A") == B_ - A_


def test_set_sizes_power_set_and_product():
    sol = S.solve("A = {1,2,3,4}, B = {3,4,5}. Find the power set of A and the Cartesian product A x B")
    assert "|P(A)| = 16" in sol["answer"] and "|A × B| = 12" in sol["answer"]
    comp = S.solve("A = {1,2,3}, B = {2,3,4}, U = {1,2,3,4,5}: find the complement of A")
    assert "{4, 5}" in comp["answer"]


# ------------------------------------------------------------------ matrices
def test_determinant_and_inverse_match_exact_arithmetic():
    def det(m):
        a = [[Fraction(x) for x in r] for r in m]
        d, n = Fraction(1), len(m)
        for c in range(n):
            p = next((r for r in range(c, n) if a[r][c] != 0), None)
            if p is None:
                return Fraction(0)
            if p != c:
                a[c], a[p] = a[p], a[c]
                d = -d
            d *= a[c][c]
            for r in range(c + 1, n):
                f = a[r][c] / a[c][c]
                a[r] = [x - f * y for x, y in zip(a[r], a[c])]
        return d
    for _ in range(80):
        n = RNG.randint(1, 4)
        m = [[RNG.randint(-6, 6) for _ in range(n)] for _ in range(n)]
        d = det(m)
        sol = S.solve(f"determinant of {json.dumps(m)}")
        assert sol["answer"] == f"det(M) = {d.numerator if d.denominator == 1 else d}"
        if d != 0:
            inv = S.solve(f"inverse of {json.dumps(m)}")
            M_ = [[Fraction(x) for x in r] for r in m]
            I_ = [[Fraction(x) if "/" not in x else Fraction(x) for x in r] for r in matrices(inv)[-1]["rows"]]
            prod = [[sum(M_[i][k] * I_[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
            assert prod == [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]
        else:
            with pytest.raises(S.SolveError, match="singular"):
                S.solve(f"inverse of {json.dumps(m)}")


def test_matrix_product_and_errors():
    sol = S.solve("multiply [[1,2],[3,4]] by [[5,6],[7,8]]")
    assert matrices(sol)[-1]["rows"] == [["19", "22"], ["43", "50"]]
    with pytest.raises(S.SolveError, match="square"):
        S.solve("determinant of [[1,2,3],[4,5,6]]")
    with pytest.raises(S.SolveError):
        S.solve("determinant of [[1,2],[3]]")


# ------------------------------------------------------------------ robustness
@pytest.mark.parametrize("text", ["", "   ", "hello world", "what is the meaning of life", "x" * 601, "gcd of", "gcd of a and b", "C(,)", "{(1,2", "transitive closure of R",
                                  "truth table for", "truth table for P &", "truth table for " + " | ".join("ABCDEFGHIJKL"), "is prime", "inverse of mod",
                                  "determinant of [[a,b],[c,d]]", "A = {1,2", "transitive closure of R = {" + ",".join(f"({i},{i + 1})" for i in range(100)) + "}",
                                  "<script>alert(1)</script>", "gcd of 99999999999999999999999 and 5", "C(100000,5)", "\x00\x01 gcd 3 4", "5!" * 40, "((((((((((P"])
def test_hostile_or_unsupported_text_never_crashes_and_never_returns_nonsense(text):
    try:
        sol = S.solve(text)
    except S.SolveError as e:
        assert str(e)
        return
    assert sol["verified"] is True and sol["answer"] and sol["sections"]          # if it answers at all, it is a full solution


def test_random_garbage_fuzz():
    alphabet = list("abcPQR(){},.=&|~-> 0123456789!?*[]ABCDU\u2227\u2228\u00ac\u2192")
    for _ in range(600):
        text = "".join(RNG.choice(alphabet) for _ in range(RNG.randint(1, 60)))
        try:
            S.solve(text)
        except S.SolveError:
            pass


def test_unrecognised_is_distinguished_from_unsolvable():
    with pytest.raises(S.NotRecognised):
        S.solve("tell me a joke")
    with pytest.raises(S.SolveError) as e:
        S.solve("gcd of 0 and 0")
    assert not isinstance(e.value, S.NotRecognised)


# ------------------------------------------------------------------ API and page
@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.setitem(database._init_state, "done", False)
    monkeypatch.setitem(database._init_state, "running", False)
    monkeypatch.setitem(rmain._COUNTS, "value", None)
    A.app.config["WTF_CSRF_ENABLED"] = False
    yield A.app.test_client()
    A.app.config["WTF_CSRF_ENABLED"] = True


def post(c, body, **kw):
    return c.post("/api/solve", data=json.dumps(body), content_type="application/json", base_url=BASE, headers=H, **kw)


def test_api_solves_for_anonymous_visitors(client):
    r = post(client, {"text": "gcd of 252 and 105"})
    d = r.get_json()
    assert r.status_code == 200 and d["ok"] and d["solution"]["answer"] == "gcd(252, 105) = 21"
    assert set(d["solution"]) >= {"topic", "sections", "answer", "formulas", "alternatives", "verified", "url", "title", "problem"}


@pytest.mark.parametrize("body,code", [({"text": "tell me a joke"}, 400), ({"text": ""}, 400), ({"text": "x" * 601}, 400), ({}, 400), ({"text": 5}, 400),
                                       ({"text": None}, 400), ({"text": ["gcd"]}, 400), ([], 400)])
def test_api_errors_are_clean_json(client, body, code):
    r = post(client, body)
    assert r.status_code == code and r.is_json and r.get_json()["ok"] is False and r.get_json()["error"]


def test_unrecognised_problem_returns_examples(client):
    d = post(client, {"text": "tell me a joke"}).get_json()
    assert d["unrecognised"] is True and len(d["examples"]) >= 10


def test_signed_in_students_get_solved_problems_in_their_history(client):
    client.post("/register", data={"username": "solver_user", "password": "correct-horse-1", "confirm": "correct-horse-1"}, base_url=BASE, headers=H)
    assert post(client, {"text": "Find the transitive closure of R = {(1,2), (2,3), (3,4)}"}).status_code == 200
    rows = [r for r in database.get_history(limit=20) if r["username"] == "solver_user"]
    assert rows and rows[0]["module"] == "Solver" and rows[0]["operation"] == "Transitive closure"
    assert "(1,4)" in rows[0]["result_summary"]
    anon = A.app.test_client()
    post(anon, {"text": "gcd of 12 and 18"})
    assert not [r for r in database.get_history(limit=50) if r["username"] == "guest" and r["module"] == "Solver"]   # anonymous: nothing stored


def test_page_renders_with_seo_and_is_linked(client):
    h = client.get("/solve", base_url=BASE, headers=H).get_data(as_text=True)
    assert h.count("<h1") == 1 and "Discrete math problem solver" in h
    assert f'<link rel="canonical" href="{BASE}/solve">' in h and "noindex" not in h
    assert 'id="solveInput"' in h and '<label for="solveInput"' in h and 'aria-live="polite"' in h
    assert 'href="/solve"' in client.get("/about", base_url=BASE, headers=H).get_data(as_text=True)          # in the navigation
    assert f"<loc>{BASE}/solve</loc>" in client.get("/sitemap.xml", base_url=BASE, headers=H).get_data(as_text=True)


def test_prefill_from_the_url_is_escaped(client):
    h = client.get("/solve?q=%3C/textarea%3E%3Cscript%3Ealert(1)%3C/script%3E", base_url=BASE, headers=H).get_data(as_text=True)
    assert "<script>alert(1)</script>" not in h and "&lt;/textarea&gt;" in h
    assert f'<link rel="canonical" href="{BASE}/solve">' in h                                   # query strings never create new URLs


def test_every_supported_example_on_the_page_actually_solves(client):
    for ex in S.SUPPORTED:
        d = post(client, {"text": ex}).get_json()
        assert d["ok"], ex


def test_home_hero_has_a_working_no_javascript_problem_form(client):
    h = client.get("/", base_url=BASE, headers=H).get_data(as_text=True)
    form = re.search(r'<form action="/solve" method="get"[^>]*>(.*?)</form>', h, re.S)
    assert form and 'name="q"' in form.group(1) and 'aria-label="Type a discrete mathematics problem to solve"' in form.group(1)
    assert client.get("/solve?q=gcd+of+12+and+18", base_url=BASE, headers=H).status_code == 200
    assert h.count("<h1") == 1 and "defer-render" not in h.split("</form>")[0].split("hero-panel")[1]       # hero stays above the fold, unchanged LCP element
