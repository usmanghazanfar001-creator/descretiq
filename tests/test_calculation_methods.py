"""Checks the improved calculation methods: exact probability arithmetic, an exact minimum Boolean cover and the
Karnaugh map. Everything is compared with independent brute force."""
import itertools
import random
from fractions import Fraction

import json

import pytest

import app as A
import database
import routes.main as rmain
from logic_engine import boolean_algebra as ba, probability_ops as po

RNG = random.Random(20261229)
BASE = "https://descretiq.online"
H = {"X-Forwarded-Proto": "https"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Throw-away SQLite database, CSRF off for this client only (CSRF has its own tests)."""
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.setitem(database._init_state, "done", False)
    monkeypatch.setitem(database._init_state, "running", False)
    monkeypatch.setitem(rmain._COUNTS, "value", None)
    A.app.config["WTF_CSRF_ENABLED"] = False
    yield A.app.test_client()
    A.app.config["WTF_CSRF_ENABLED"] = True


def post(c, url, body):
    return c.post(url, data=json.dumps(body), content_type="application/json", base_url=BASE, headers=H)


# ------------------------------------------------------------------ probability
def test_probability_results_are_exact_not_float_noise():
    r = po.conditional_probability(0.1, 0.3)
    assert r["fraction"] == "1/3" and r["display"] == "1/3 \u2248 0.3333 (33.33%)"
    assert "0.3333333333" not in " ".join(r["steps"])
    assert r["probability"] == pytest.approx(1 / 3, abs=1e-15)
    assert po.event_probability(2, 6)["display"].startswith("1/3")
    b = po.bayes_theorem_partition(0.99, 0.01, 0.05)
    assert b["fraction"] == "1/6" and b["percent"] == "16.67%" and b["p_b"] == pytest.approx(0.0594)
    assert "0.16666666666666669" not in str(b)


def test_fractions_and_decimals_are_accepted_everywhere():
    assert po.bayes_theorem_partition("99/100", "1/100", "1/20")["fraction"] == "1/6"
    assert po.conditional_probability("1/6", "1/2")["fraction"] == "1/3"
    die = po.expected_value_variance([1, 2, 3, 4, 5, 6], ["1/6"] * 6)
    assert die["expected_value_exact"] == "3.5" and die["variance_exact"].startswith("35/12")
    assert die["std_dev"] == pytest.approx((35 / 12) ** 0.5)
    assert po.check_independence("1/2", "1/3", "1/6")["independent"] is True
    assert po.check_independence(0.5, 0.5, 0.3)["independent"] is False


def test_bayes_matches_independent_fraction_arithmetic_and_counts():
    for _ in range(300):
        a = Fraction(RNG.randint(1, 99), 100)
        ba_, bna = Fraction(RNG.randint(0, 100), 100), Fraction(RNG.randint(0, 100), 100)
        pb = ba_ * a + bna * (1 - a)
        if pb == 0:
            with pytest.raises(po.ProbabilityError):
                po.bayes_theorem_partition(ba_, a, bna)
            continue
        want = ba_ * a / pb
        r = po.bayes_theorem_partition(ba_, a, bna)
        assert Fraction(r["fraction"]) == want
        assert r["probability"] == float(want)
        freq = r["natural_frequencies"]                        # 100 cases is always enough for two-decimal inputs
        n = int(freq[0].split()[1].replace(",", ""))
        with_a, both = int(round(n * a)), int(round(n * a * ba_))
        without_b = int(round(n * (1 - a) * bna))
        assert Fraction(both, both + without_b) == want
        assert f"{both:,} + {without_b:,} = {both + without_b:,}" in freq[-1]


def test_probability_validation():
    bad = [lambda: po.bayes_theorem_partition(1.2, 0.1, 0.1), lambda: po.bayes_theorem_partition(0.5, -0.1, 0.1),
           lambda: po.bayes_theorem_partition(0, 0.1, 0), lambda: po.bayes_theorem(0.9, 0.9, 0.5),
           lambda: po.conditional_probability(0.5, 0.2), lambda: po.conditional_probability(0.1, 0),
           lambda: po.event_probability(5, 4), lambda: po.event_probability(1, 0),
           lambda: po.check_independence(0.2, 0.2, 0.5), lambda: po.expected_value_variance([1, 2], [0.5, 0.6]),
           lambda: po.expected_value_variance([1, 2], [1.5, -0.5]), lambda: po.event_probability("abc", 3),
           lambda: po.event_probability("1/0", 3), lambda: po.bayes_theorem_partition(0.5, 0.3, 0.2, 0.5)]
    for call in bad:
        with pytest.raises(po.ProbabilityError):
            call()


def test_probability_api_accepts_fractions(client):
    c = client
    r = post(c, "/api/probability/compute", {"operation": "bayes", "p_a": "1/100", "p_b_given_a": "0.99", "p_b_given_not_a": "1/20"}).get_json()
    assert r["ok"] and r["result"]["fraction"] == "1/6" and r["result"]["natural_frequencies"]
    r = post(c, "/api/probability/compute", {"operation": "expectation", "values": "1,2,3,4,5,6", "probabilities": "1/6,1/6,1/6,1/6,1/6,1/6"}).get_json()
    assert r["ok"] and r["result"]["expected_value"] == 3.5
    r = post(c, "/api/probability/compute", {"operation": "event", "favorable": "<b>", "total": "3"})
    assert r.status_code == 400 and "<b>" not in r.get_json()["error"]


# ------------------------------------------------------------------ boolean: exact minimum + Karnaugh map
def _all_prime_implicants(minterms, n):
    on = set(minterms)
    cubes = []
    for pat in itertools.product("01-", repeat=n):
        cov = {m for m in range(2 ** n) if all(p == "-" or p == format(m, f"0{n}b")[i] for i, p in enumerate(pat))}
        if cov <= on:
            cubes.append(("".join(pat), frozenset(cov)))
    return [(p, c) for p, c in cubes if not any(c < d for _, d in cubes)]


def _brute_force_minimum(minterms, n):
    pis = _all_prime_implicants(minterms, n)
    best = None
    for size in range(1, len(pis) + 1):
        for combo in itertools.combinations(pis, size):
            if set().union(*(c for _, c in combo)) == set(minterms):
                cost = (size, sum(sum(ch in "01" for ch in p) for p, _ in combo))
                best = cost if best is None or cost < best else best
    return best


def test_cover_is_a_true_minimum_not_greedy():
    names = list("ABCD")
    checked = 0
    for _ in range(250):
        n = RNG.randint(2, 4)
        minterms = sorted(RNG.sample(range(2 ** n), RNG.randint(1, 2 ** n - 1)))
        _sop, terms, _steps = ba.quine_mccluskey(minterms, n, names[:n])
        lits = sum(len(t.split(".")) for t in terms)
        assert (len(terms), lits) == _brute_force_minimum(minterms, n), (minterms, terms)
        checked += 1
    assert checked == 250


def test_known_minimisations():
    v = list("ABCD")
    assert ba.quine_mccluskey([0, 2, 5, 7, 8, 10, 13, 15], 4, v)[0] == "B'.D' + B.D"
    assert ba.quine_mccluskey([1, 3, 4, 5, 7], 3, v[:3])[0] == "C + A.B'"
    assert ba.quine_mccluskey(list(range(8)), 3, v[:3])[0] == "1" and ba.quine_mccluskey([], 3, v[:3])[0] == "0"
    # a cyclic function where one greedy path needs 4 terms but the minimum is 3
    cyc = [0, 1, 2, 5, 6, 7]
    assert len(ba.quine_mccluskey(cyc, 3, v[:3])[1]) == 3


def test_karnaugh_map_layout_and_groups():
    names = list("ABCD")
    for _ in range(150):
        n = RNG.randint(2, 4)
        minterms = sorted(RNG.sample(range(2 ** n), RNG.randint(1, 2 ** n)))
        k = ba.karnaugh_map(minterms, n, names[:n])
        R, C = len(k["row_labels"]), len(k["col_labels"])
        assert R * C == 2 ** n
        cell = {c["m"]: (r, ci) for r, line in enumerate(k["cells"]) for ci, c in enumerate(line)}
        assert sorted(cell) == list(range(2 ** n))
        assert all(c["v"] == (1 if c["m"] in minterms else 0) for line in k["cells"] for c in line)
        # Gray-code property: horizontal and vertical neighbours (with wrap-around) differ in exactly one bit
        for m, (r, c) in cell.items():
            for dr, dc in ((0, 1), (1, 0)):
                m2 = k["cells"][(r + dr) % R][(c + dc) % C]["m"]
                assert bin(m ^ m2).count("1") == 1, (m, m2)
        covered = set()
        for g in k["groups"]:
            assert len(g["minterms"]) in (1, 2, 4, 8, 16)
            assert set(g["minterms"]) <= set(minterms)                     # a group never covers a 0
            assert sorted(map(tuple, g["cells"])) == sorted(cell[m] for m in g["minterms"])
            covered |= set(g["minterms"])
        assert covered == set(minterms)


def test_karnaugh_map_edge_wrapping_example():
    # the four corners of a 4-variable map form one group: B'.D'
    k = ba.karnaugh_map([0, 2, 8, 10], 4, list("ABCD"))
    assert [g["term"] for g in k["groups"]] == ["B'.D'"] and sorted(map(tuple, k["groups"][0]["cells"])) == [(0, 0), (0, 3), (3, 0), (3, 3)]
    assert k["row_labels"] == ["00", "01", "11", "10"] and k["col_labels"] == ["00", "01", "11", "10"]


def test_boolean_api_returns_map_only_for_two_to_four_variables(client):
    c = client
    r = post(c, "/api/boolean/truth-table", {"expression": "(A AND NOT B) OR C"}).get_json()["result"]
    assert r["kmap"] and r["minimal_sop"] and {g["term"] for g in r["kmap"]["groups"]} == {"C", "A.B'"}
    r5 = post(c, "/api/boolean/truth-table", {"expression": "A AND B AND C AND D AND E"}).get_json()["result"]
    assert r5["kmap"] is None
    r1 = post(c, "/api/boolean/truth-table", {"expression": "A"}).get_json()["result"]
    assert r1["kmap"] is None
