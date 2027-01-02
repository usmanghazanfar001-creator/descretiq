"""Step-by-step mode of the GCD calculator: every step is generated from the inputs and checked independently."""
import json
import math
import random
import re
import shutil
import subprocess

import pytest

import app as A
import database
import routes.main as rmain
from logic_engine import number_theory as nt

RNG = random.Random(48018)
BASE, H = "https://descretiq.online", {"X-Forwarded-Proto": "https"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.setitem(database._init_state, "done", False)
    monkeypatch.setitem(database._init_state, "running", False)
    monkeypatch.setitem(rmain._COUNTS, "value", None)
    A.app.config["WTF_CSRF_ENABLED"] = False
    yield A.app.test_client()
    A.app.config["WTF_CSRF_ENABLED"] = True


def post(c, body):
    return c.post("/api/numtheory/gcd", data=json.dumps(body), content_type="application/json", base_url=BASE, headers=H)


# ---------------------------------------------------------------- the six required cases
@pytest.mark.parametrize("a,b,g,lines", [
    (48, 18, 6, ["48 = 18 × 2 + 12", "18 = 12 × 1 + 6", "12 = 6 × 2 + 0"]),
    (18, 48, 6, ["48 = 18 × 2 + 12", "18 = 12 × 1 + 6", "12 = 6 × 2 + 0"]),
    (100, 25, 25, ["100 = 25 × 4 + 0"]),
    (17, 13, 1, ["17 = 13 × 1 + 4", "13 = 4 × 3 + 1", "4 = 1 × 4 + 0"]),
    (0, 12, 12, []),
    (12, 0, 12, []),
])
def test_required_cases(a, b, g, lines):
    e = nt.gcd_explained(a, b)
    assert e["gcd"] == g and [s["eq"] for s in e["steps"]] == lines
    assert [s["n"] for s in e["steps"]] == list(range(1, len(lines) + 1))


def test_swap_note_and_absolute_value_note():
    assert nt.gcd_explained(18, 48)["swapped"] and "swap" in nt.gcd_explained(18, 48)["notes"][0]
    assert not nt.gcd_explained(48, 18)["swapped"] and nt.gcd_explained(48, 18)["notes"] == []
    e = nt.gcd_explained(-48, -18)
    assert e["gcd"] == 6 and e["used_absolute"] and "absolute" in e["notes"][0]


def test_zero_cases_and_double_zero():
    for a, b in ((0, 12), (12, 0), (0, -7), (5, 0)):
        e = nt.gcd_explained(a, b)
        assert e["steps"] == [] and e["gcd"] == max(abs(a), abs(b)) and e["zero_case"] and not e["undefined"]
        assert any("not allowed" in n for n in e["notes"]) and e["explanation"]
    z = nt.gcd_explained(0, 0)
    assert z["undefined"] and z["gcd"] == 0 and "no greatest common divisor" in z["notes"][-1]


# ---------------------------------------------------------------- mathematical accuracy on many inputs
def _sample():
    vals = [0, 1, -1, 2, 12, 17, 48, 100, 144, 233, 377, 10 ** 12 + 39, -10 ** 15]
    pairs = [(x, y) for x in vals for y in vals]
    pairs += [(RNG.randint(-10 ** 9, 10 ** 9), RNG.randint(-10 ** 9, 10 ** 9)) for _ in range(3000)]
    pairs += [(233, 377), (377, 233), (832040, 514229)]                      # consecutive Fibonacci numbers: worst case
    return pairs


def test_every_step_is_true_and_result_matches_math_gcd():
    for a, b in _sample():
        e = nt.gcd_explained(a, b)
        assert e["gcd"] == math.gcd(a, b), (a, b)
        assert nt.gcd_steps(a, b)["gcd"] == e["gcd"] or (a == b == 0)
        steps = e["steps"]
        if steps:
            assert steps[0]["a"] == max(abs(a), abs(b)) and steps[0]["b"] == min(abs(a), abs(b))
            for s in steps:
                assert s["a"] == s["b"] * s["q"] + s["r"] and 0 <= s["r"] < s["b"], (a, b, s)
                assert s["eq"] == f"{s['a']} = {s['b']} × {s['q']} + {s['r']}"
            for prev, nxt in zip(steps, steps[1:]):                           # a' = b, b' = r
                assert (nxt["a"], nxt["b"]) == (prev["b"], prev["r"])
            assert steps[-1]["r"] == 0 and steps[-1]["b"] == e["gcd"]
            assert all(s["r"] != 0 for s in steps[:-1])                        # stops at the first zero remainder
            assert steps[-2]["r"] == e["gcd"] if len(steps) > 1 else True       # last non-zero remainder is the gcd


def test_explanation_is_built_from_the_inputs():
    text = " ".join(nt.gcd_explained(48, 18)["explanation"])
    for fragment in ("gcd(48, 18) = gcd(18, 12)", "gcd(12, 6) = gcd(6, 0)", "12 = 6 × 2 + 0", "18 = 12 × 1 + 6", "last non-zero remainder"):
        assert fragment in text, fragment
    other = " ".join(nt.gcd_explained(17, 13)["explanation"])
    assert "gcd(17, 13) = gcd(13, 4)" in other and "48" not in other                    # nothing hard-coded
    exact = " ".join(nt.gcd_explained(100, 25)["explanation"])
    assert "first division is exact" in exact and "100 = 25 × 4 + 0" in exact


def test_non_integer_and_too_large_inputs_are_rejected_by_the_engine():
    for bad in ((1.5, 2), ("4", 2), (True, 2), (None, 2)):
        with pytest.raises(nt.NumberTheoryError):
            nt.gcd_explained(*bad)
    with pytest.raises(nt.NumberTheoryError):
        nt.gcd_explained(10 ** 61, 3)
    assert nt.gcd_explained(10 ** 60, 10 ** 30)["gcd"] == 10 ** 30


# ---------------------------------------------------------------- API: existing output unchanged, new data added
def test_api_keeps_existing_fields_and_adds_explained(client):
    r = post(client, {"a": "48", "b": "18"}).get_json()["result"]
    assert r["gcd"] == 6 and r["steps"] == nt.gcd_steps(48, 18)["steps"]          # the original output, untouched
    assert r["steps"][0]["eq"] == "48 = 2×18 + 12"
    assert r["explained"]["gcd"] == 6 and len(r["explained"]["steps"]) == 3
    r = post(client, {"a": 18, "b": 48}).get_json()["result"]
    assert r["gcd"] == 6 and r["explained"]["swapped"]
    r = post(client, {"a": "-48", "b": " 18 "}).get_json()["result"]
    assert r["gcd"] == 6 and r["explained"]["used_absolute"]
    r = post(client, {"a": "0", "b": "12"}).get_json()["result"]
    assert r["gcd"] == 12 and r["explained"]["steps"] == []
    r = post(client, {"a": 10 ** 70, "b": 6}).get_json()["result"]
    assert r["gcd"] == math.gcd(10 ** 70, 6) and "too large" in r["explained"]["error"]


def test_api_validation_messages_are_helpful(client):
    cases = [({"a": "", "b": "5"}, "Enter the first number"), ({"a": "5", "b": "  "}, "Enter the second number"),
             ({"a": "5"}, "Enter the second number"), ({"a": "2.5", "b": "3"}, "first number must be a whole number"),
             ({"a": "7", "b": "abc"}, "second number must be a whole number"), ({"a": 2.5, "b": 3}, "whole number"),
             ({"a": "1e3", "b": "3"}, "whole number")]
    for body, expect in cases:
        resp = post(client, body)
        assert resp.status_code == 400 and expect in resp.get_json()["error"], (body, resp.get_json())
    assert post(client, {"a": 4.0, "b": 6.0}).get_json()["result"]["gcd"] == 2      # 4.0 is a whole number
    assert client.post("/api/numtheory/gcd", data="not json", content_type="application/json", base_url=BASE, headers=H).status_code == 400


# ---------------------------------------------------------------- page + front-end renderer
def test_page_has_toggle_and_scoped_styles(client):
    html = client.get("/number-theory", base_url=BASE, headers=H).get_data(as_text=True)
    assert "Show" in html and "Step-by-Step Solution" in html and 'id="gcdToggle"' in html and "renderGcdSteps" in html
    assert ".gcd-collapse" in html and "grid-template-rows" in html and "prefers-reduced-motion" in html
    assert "aria-expanded" in html and "aria-controls" in html
    assert 'value="252"' in html and 'id="gcdForm"' in html and "gcdResult" in html      # existing calculator still there


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_front_end_renderer_output(client, tmp_path):
    html = client.get("/number-theory", base_url=BASE, headers=H).get_data(as_text=True)
    start, end = html.index("let gcdStepsOpen"), html.index("document.getElementById('gcdResult')")
    js = html[start:end]
    runner = tmp_path / "r.js"
    runner.write_text(js + """
const out = {};
for (const [a, b] of [[48, 18], [18, 48], [100, 25], [17, 13], [0, 12], [12, 0], [0, 0]]) {
  const r = JSON.parse(process.argv[2])[a + ',' + b];
  out[a + ',' + b] = renderGcdSteps(r.explained);
}
gcdStepsOpen = true; out.open = renderGcdSteps(JSON.parse(process.argv[2])['48,18'].explained);
out.err = renderGcdSteps({error: '<b>x</b>'}); out.none = renderGcdSteps(undefined);
console.log(JSON.stringify(out));
""")
    payload = {f"{a},{b}": {"explained": nt.gcd_explained(a, b)} for a, b in [(48, 18), (18, 48), (100, 25), (17, 13), (0, 12), (12, 0), (0, 0)]}
    res = subprocess.run(["node", str(runner), json.dumps(payload)], capture_output=True, text=True, timeout=30)
    assert res.returncode == 0, res.stderr
    out = json.loads(res.stdout)
    h = out["48,18"]
    assert h.count('class="gcd-step"') == 3 and "Step 1:" in h and "Step 3:" in h
    assert "48 = 18 × 2 + 12" in h and "18 = 12 × 1 + 6" in h and "12 = 6 × 2 + 0" in h
    assert "GCD (48, 18) = 6" in h and "Show Step-by-Step Solution" in h and 'aria-expanded="false"' in h and "collapse open" not in h
    assert "GCD (18, 48) = 6" in out["18,48"] and "we swap them" in out["18,48"]
    assert "GCD (100, 25) = 25" in out["100,25"] and out["100,25"].count('class="gcd-step"') == 1
    assert "GCD (17, 13) = 1" in out["17,13"]
    for key in ("0,12", "12,0"):
        assert "No division steps are needed" in out[key] and "= 12</div>" in out[key] and 'class="gcd-step"' not in out[key]
    assert "gcd-warn" in out["0,0"]
    assert "Hide Step-by-Step Solution" in out["open"] and 'aria-expanded="true"' in out["open"] and "gcd-collapse open" in out["open"]
    assert "<b>x</b>" not in out["err"] and "&lt;b&gt;" in out["err"] and "not available" in out["none"]


# ---------------------------------------------------------------- Bezout identity inside the panel
def test_bezout_summary_is_true_for_many_inputs():
    for a, b in _sample():
        z = nt.gcd_bezout_summary(a, b)
        if a == 0 and b == 0:
            assert z is None
            continue
        assert z["gcd"] == math.gcd(a, b) and a * z["x"] + b * z["y"] == z["gcd"], (a, b, z)
        assert z["identity"].startswith(f"{z['gcd']} = ") and z["verification"].endswith(f"= {z['gcd']}")
        if z["gcd"] == 1 and a != 0 and abs(b) > 1:
            inv, m = z["inverse"], abs(b)
            assert 0 <= inv < m and (a * inv) % m == 1 and f"{a * inv}" in z["inverse_note"], (a, b, z)
        else:
            assert z["inverse_note"] is None


def test_bezout_known_values_and_limits():
    assert nt.gcd_bezout_summary(48, 18)["identity"] == "6 = (-1)(48) + (3)(18)"
    s = nt.gcd_bezout_summary(17, 13)
    assert (s["x"], s["y"], s["inverse"]) == (-3, 4, 10) and "inverse of 17 modulo 13" in s["inverse_note"]
    assert nt.gcd_bezout_summary(0, 12)["gcd"] == 12 and nt.gcd_bezout_summary(12, 0)["gcd"] == 12
    assert nt.gcd_bezout_summary(10 ** 61, 3) is None and nt.gcd_bezout_summary(1.5, 2) is None


def test_api_returns_bezout_only_when_meaningful(client):
    r = post(client, {"a": "48", "b": "18"}).get_json()["result"]
    assert r["explained"]["bezout"]["identity"] == "6 = (-1)(48) + (3)(18)"
    assert post(client, {"a": "0", "b": "0"}).get_json()["result"]["explained"]["bezout"] is None
    big = post(client, {"a": 10 ** 70, "b": 6}).get_json()["result"]["explained"]
    assert "error" in big and "bezout" not in big


def test_page_links_the_panel_to_the_extended_euclid_card(client):
    html = client.get("/number-theory", base_url=BASE, headers=H).get_data(as_text=True)
    assert "gcdExtGo" in html and "requestSubmit" in html and 'id="extForm"' in html and 'id="extA"' in html
    assert "scrollIntoView" in html and "prefers-reduced-motion: reduce" in html


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_front_end_bezout_section(client, tmp_path):
    html = client.get("/number-theory", base_url=BASE, headers=H).get_data(as_text=True)
    js = html[html.index("let gcdStepsOpen"):html.index("document.getElementById('gcdResult')")]
    runner = tmp_path / "b.js"
    runner.write_text(js + """
const d = JSON.parse(process.argv[2]);
console.log(JSON.stringify(Object.fromEntries(Object.entries(d).map(([k, v]) => [k, renderGcdSteps(v)]))));
""")
    def payload(a, b):
        e = nt.gcd_explained(a, b)
        e["bezout"] = nt.gcd_bezout_summary(a, b)
        return e
    data = {"48,18": payload(48, 18), "17,13": payload(17, 13), "0,0": payload(0, 0), "xss": {**payload(48, 18), "bezout": {**nt.gcd_bezout_summary(48, 18), "identity": "<img src=x onerror=1>"}}}
    res = subprocess.run(["node", str(runner), json.dumps(data)], capture_output=True, text=True, timeout=30)
    assert res.returncode == 0, res.stderr
    out = json.loads(res.stdout)
    assert "6 = (-1)(48) + (3)(18)" in out["48,18"] and 'id="gcdExtGo"' in out["48,18"] and 'data-a="48" data-b="18"' in out["48,18"]
    assert "inverse of 17 modulo 13" in out["17,13"] and "inverse" not in out["48,18"].split("Going further")[1]
    assert "gcdExtGo" not in out["0,0"] and "Going further" not in out["0,0"]
    assert "<img" not in out["xss"] and "&lt;img" in out["xss"]


# ---------------------------------------------------------------- the back-substitution blow-up (memory / time) is closed
def _fib_pair(limit):
    f = [1, 1]
    while f[-1] < limit:
        f.append(f[-1] + f[-2])
    return f[-2], f[-3]                       # consecutive Fibonacci numbers: the worst case for the number of steps


def test_worked_extended_euclid_is_capped_instead_of_exhausting_memory():
    import time
    a, b = _fib_pair(2 * 10 ** 18)
    t = time.perf_counter()
    with pytest.raises(nt.NumberTheoryError) as err:
        nt.extended_gcd(a, b)
    assert time.perf_counter() - t < 0.5 and "division steps" in str(err.value) and str(nt.MAX_BACKSUB_STEPS) in str(err.value)
    # the cap sits exactly on the step count, and ordinary textbook numbers are untouched
    assert nt.extended_gcd(240, 46)["identity"] and nt.extended_gcd(10 ** 6 + 3, 999983)["gcd"] == 1
    assert nt.extended_gcd(48, 18)["back_substitution_lines"]                       # worked text still produced


def test_unworked_mode_is_fast_exact_and_unlimited():
    import time
    a, b = _fib_pair(2 * 10 ** 18)
    t = time.perf_counter()
    e = nt.extended_gcd(a, b, worked=False)
    assert time.perf_counter() - t < 0.5 and e["back_substitution_lines"] == []
    assert a * e["x"] + b * e["y"] == e["gcd"] == 1 and len(e["division_steps"]) > nt.MAX_BACKSUB_STEPS


def test_bezout_summary_agrees_with_the_extended_euclid_calculator():
    pairs = [(x, y) for x in (0, 1, -1, 2, 12, -18, 48, 100) for y in (0, 1, -1, 3, 18, -48, 25)]
    pairs += [(RNG.randint(-10 ** 6, 10 ** 6), RNG.randint(-10 ** 6, 10 ** 6)) for _ in range(400)]
    for a, b in pairs:
        if a == 0 and b == 0:
            continue
        z, e = nt.gcd_bezout_summary(a, b), nt.extended_gcd(a, b)
        assert (z["gcd"], z["x"], z["y"]) == (e["gcd"], e["x"], e["y"]), (a, b)
        assert z["identity"] == e["identity"] and z["verification"] == e["verification"], (a, b)


def test_bezout_summary_is_instant_for_huge_many_step_inputs():
    import time
    f = [1, 1]
    while len(str(f[-1])) < 59:
        f.append(f[-1] + f[-2])
    t = time.perf_counter()
    z = nt.gcd_bezout_summary(f[-1], f[-2])
    assert time.perf_counter() - t < 0.2 and f[-1] * z["x"] + f[-2] * z["y"] == z["gcd"] == 1


def test_api_survives_the_worst_case_inputs(client):
    import time
    a, b = _fib_pair(2 * 10 ** 18)
    t = time.perf_counter()
    r = post(client, {"a": str(a), "b": str(b)})
    assert r.status_code == 200 and time.perf_counter() - t < 1.5
    res = r.get_json()["result"]
    assert res["gcd"] == 1 and res["explained"]["bezout"]["gcd"] == 1 and len(res["explained"]["steps"]) > 80
    ext = client.post("/api/numtheory/extended-euclidean", data=json.dumps({"a": str(a), "b": str(b)}), content_type="application/json",
                      base_url=BASE, headers=H)
    assert ext.status_code == 400 and "division steps" in ext.get_json()["error"]
    ok = client.post("/api/numtheory/extended-euclidean", data=json.dumps({"a": "240", "b": "46"}), content_type="application/json",
                     base_url=BASE, headers=H).get_json()
    assert ok["ok"] and ok["result"]["gcd"] == 2


def test_modular_inverse_solver_no_longer_builds_the_huge_text():
    import time
    from logic_engine import solver
    a, m = _fib_pair(2 * 10 ** 18)
    t = time.perf_counter()
    sol = solver.solve(f"inverse of {a} mod {m}")
    assert time.perf_counter() - t < 1.0 and sol["topic"]
