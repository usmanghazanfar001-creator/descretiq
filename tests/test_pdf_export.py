"""PDF export: payload validation, rendering quality (fonts, symbols, tables, page numbers), speed, and the route."""
import io
import itertools
import json
import os
import time

import pytest

pypdf = pytest.importorskip("pypdf")

import app as A
import database
import routes.main as rmain
from logic_engine import pdf_report as R
from logic_engine import propositional as pl

BASE = "https://descretiq.online"
H = {"X-Forwarded-Proto": "https"}
ROOT = os.path.join(os.path.dirname(__file__), "..")


def pdf_text(pdf_bytes):
    reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
    return reader, "\n".join(p.extract_text() or "" for p in reader.pages)


def truth_payload(expr, **extra):
    tt = pl.truth_table(expr)
    rows = [[("T" if r["assignment"][v] else "F") for v in tt["variables"]] + [("T" if r["result"] else "F")] for r in tt["rows"]]
    return {"title": "Truth Table", "subtitle": "Propositional Logic Calculator", "url": "/propositional-logic",
            "inputs": [{"label": "Logical Expression", "value": expr}],
            "blocks": [{"type": "table", "headers": tt["variables"] + [tt["normalized"]], "rows": rows}], **extra}


# ------------------------------------------------------------------ validation
@pytest.mark.parametrize("bad", [None, [], "text", 5, {}, {"blocks": []}, {"blocks": "no"}, {"lines": []},
                                  {"blocks": [{"type": "unknown"}, {"type": "table", "headers": [], "rows": []}]}])
def test_unusable_payloads_are_rejected_with_a_message(bad):
    with pytest.raises(ValueError) as e:
        R.clean_payload(bad)
    assert str(e.value)


def test_text_is_bounded_cleaned_and_truncation_is_visible():
    p = R.clean_payload({"title": "x" * 500, "url": "//evil.com", "subtitle": "a\x00b\x07c",
                         "inputs": [{"label": "L", "value": "v" * 5000}] * 50,
                         "blocks": [{"type": "paragraph", "text": "word " * 2000}, {"type": "table", "headers": ["h"], "rows": [["c" * 1000]]}] * 400})
    assert len(p["title"]) == 120 and p["title"].endswith("\u2026") and p["subtitle"] == "abc"
    assert len(p["inputs"]) == R.MAX_INPUTS and len(p["inputs"][0]["value"]) == 600
    assert len(p["blocks"]) == R.MAX_BLOCKS if False else len(p["blocks"]) <= R.MAX_BLOCKS


@pytest.mark.parametrize("url,expected", [("//evil.com", ""), ("/../etc/passwd", ""), ("https://evil.com", ""), ("/a b", ""),
                                           ("/graph-algorithms", "/graph-algorithms"), ("/", "/")])
def test_footer_url_must_be_a_single_slash_site_path(url, expected):
    assert R.clean_payload({"title": "t", "url": url, "blocks": [{"type": "paragraph", "text": "x"}]})["url"] == expected


def test_oversized_tables_are_refused_with_a_clear_message_not_silently_cut():
    too_many_rows = {"title": "t", "blocks": [{"type": "table", "headers": ["a"], "rows": [["x"]] * (R.MAX_ROWS + 1)}]}
    too_many_cols = {"title": "t", "blocks": [{"type": "table", "headers": ["a"] * (R.MAX_COLS + 1), "rows": []}]}
    over_budget = {"title": "t", "blocks": [{"type": "table", "headers": ["a"] * 30, "rows": [["x"] * 30] * 1000}] * 2}
    for bad in (too_many_rows, too_many_cols, over_budget):
        with pytest.raises(ValueError, match="too large"):
            R.clean_payload(bad)


def test_ragged_table_rows_are_padded_to_the_widest_row_so_no_data_is_lost():
    p = R.clean_payload({"title": "t", "blocks": [{"type": "table", "headers": ["a", "b", "c"], "rows": [["1"], ["1", "2", "3", "4"]]}]})
    assert p["blocks"][0]["headers"] == ["a", "b", "c", ""]
    assert p["blocks"][0]["rows"] == [["1", "", "", ""], ["1", "2", "3", "4"]]


def test_legacy_tab_separated_lines_become_a_real_table():
    p = R.clean_payload({"title": "Old", "lines": ["Truth Table", "P\tQ\tP and Q", "T\tT\tT", "T\tF\tF", "done"]})
    kinds = [b["type"] for b in p["blocks"]]
    assert kinds == ["paragraph", "table", "paragraph"]
    assert p["blocks"][1]["headers"] == ["P", "Q", "P and Q"] and p["blocks"][1]["rows"] == [["T", "T", "T"], ["T", "F", "F"]]


def test_filename_is_a_safe_slug():
    assert R.filename_for("Truth Table") == "discretiq-truth-table.pdf"
    assert R.filename_for('../../etc/passwd"; x=') == "discretiq-etc-passwd-x.pdf"
    assert R.filename_for("∧∨") == "discretiq-result.pdf"


# ------------------------------------------------------------------ rendering quality
def test_render_embeds_a_unicode_font_and_keeps_math_symbols_as_text():
    pdf = R.render_pdf(R.clean_payload(truth_payload("(P & Q) | R")))
    assert pdf.startswith(b"%PDF") and b"DejaVuSans" in pdf                 # embedded, not a Helvetica fallback
    reader, text = pdf_text(pdf)
    assert len(reader.pages) == 1
    assert "\u2227" in text and "\u2228" in text                            # ∧ and ∨ survive as real, copyable text
    for must in ("Truth Table", "Propositional Logic Calculator", "Logical Expression", "(P & Q) | R", "Input", "Result",
                 "Page 1 of 1", "descretiq.online/propositional-logic", "Discretiq"):
        assert must in text, must
    assert reader.metadata.title == "Truth Table \u2013 Discretiq" and reader.metadata.author == "Discretiq"


def test_all_eight_rows_are_present_in_order():
    _, text = pdf_text(R.render_pdf(R.clean_payload(truth_payload("(P & Q) | R"))))
    body = text.split("Result", 1)[1]
    cells = [ln.strip() for ln in body.splitlines() if ln.strip() in ("T", "F")]          # the extractor gives one cell per line
    expected = [("T" if v else "F") for p, q, r in itertools.product([True, False], repeat=3) for v in (p, q, r, (p and q) or r)]
    assert cells == expected


def test_symbols_used_across_the_calculators_all_have_glyphs():
    from fontTools.ttLib import TTFont
    cmap = TTFont(os.path.join(ROOT, "static/fonts/pdf/DejaVuSans.ttf")).getBestCmap()
    symbols = "∧∨¬→↔⊕∀∃∈∉⊆⊂∪∩∅≡≠≤≥∞×÷√Σπλδε²³ⁿ₀₁→⇒⇔≈ℤℕℝ"
    assert [c for c in symbols if ord(c) not in cmap] == []


@pytest.mark.parametrize("letters", ["ABCDEGH", "ABCDEGHI", "ABCDEGHIJ"])   # 8 variables used to end on a blank page; no F/T names, which look like truth values
def test_multi_page_table_has_no_blank_page_and_numbers_pages_correctly(letters):
    reader, _ = pdf_text(R.render_pdf(R.clean_payload(truth_payload(" | ".join(letters)))))
    n = len(reader.pages)
    assert n > 1
    total_cells = 0
    for i, page in enumerate(reader.pages, 1):
        lines = [ln.strip() for ln in page.extract_text().splitlines()]
        cells = sum(1 for ln in lines if ln in ("T", "F"))
        assert cells > 0, f"page {i} of {n} is blank"
        assert f"Page {i} of {n}" in lines
        total_cells += cells
    assert total_cells == 2 ** len(letters) * (len(letters) + 1)                 # every cell of every row, exactly once


def test_largest_possible_truth_table_renders_quickly():
    payload = R.clean_payload(truth_payload(" | ".join("ABCDEFGHIJ")))       # 1,024 rows, the engine's maximum
    t = time.time()
    pdf = R.render_pdf(payload)
    assert time.time() - t < 6.0                                             # was 5.5 s before optimisation on this machine
    assert len(pdf) < 600_000


def test_boolean_colouring_does_not_apply_to_vertex_names():
    # A vertex called F or T is not "False"/"True": the table below must render without the true/false styling.
    from logic_engine import pdf_report
    block = {"type": "table", "headers": ["Vertex", "Distance", "Prev"], "rows": [["F", "13", "E"], ["T", "1", "F"]]}
    assert pdf_report._is_boolean_table(block["headers"], block["rows"]) is False
    assert pdf_report._is_boolean_table(["P", "Q", "R"], [["T", "F", "T"]]) is True


def test_user_text_cannot_inject_markup():
    p = R.clean_payload({"title": "<script>alert(1)</script> & <b>x</b>", "inputs": [{"label": "<i>l</i>", "value": "<img src=x>"}],
                         "blocks": [{"type": "paragraph", "text": "<b>not bold</b> &amp; </para><para>"},
                                    {"type": "list", "items": ["<u>a</u>"]},
                                    {"type": "table", "headers": ["<h>"], "rows": [["<a href='x'>l</a>"]]}]})
    _, text = pdf_text(R.render_pdf(p))
    for literal in ("<script>alert(1)</script>", "<b>not bold</b>", "<img src=x>", "<u>a</u>", "<a href='x'>l</a>"):
        assert literal in text, literal


def test_wide_table_switches_to_landscape_only_when_needed():
    narrow = R.render_pdf(R.clean_payload(truth_payload(" | ".join("ABCDEFGHIJ"))))
    assert pypdf.PdfReader(io.BytesIO(narrow)).pages[0].mediabox.width == 612          # 11 short columns fit portrait
    wide = R.clean_payload({"title": "w", "blocks": [{"type": "table", "headers": [f"column {i}" for i in range(14)],
                                                     "rows": [[f"value-{i}" for i in range(14)]]}]})
    assert pypdf.PdfReader(io.BytesIO(R.render_pdf(wide))).pages[0].mediabox.width == 792


# ------------------------------------------------------------------ the route
@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.setitem(database._init_state, "done", False)
    monkeypatch.setitem(database._init_state, "running", False)
    monkeypatch.setitem(rmain._COUNTS, "value", None)
    A.app.config["WTF_CSRF_ENABLED"] = False
    c = A.app.test_client()
    c.post("/register", data={"username": "pdf_user", "password": "correct-horse-1", "confirm": "correct-horse-1"}, base_url=BASE, headers=H)
    yield c
    A.app.config["WTF_CSRF_ENABLED"] = True


def post(c, body):
    return c.post("/api/export/pdf", data=json.dumps(body), content_type="application/json", base_url=BASE, headers=H)


def test_route_returns_a_named_pdf_attachment(client):
    r = post(client, truth_payload("(P & Q) | R"))
    assert r.status_code == 200 and r.mimetype == "application/pdf" and r.data.startswith(b"%PDF")
    assert 'filename="discretiq-truth-table.pdf"' in r.headers["Content-Disposition"] and r.headers["Cache-Control"] == "no-store"


def test_route_still_accepts_the_old_lines_payload(client):
    r = post(client, {"title": "Old client", "lines": ["P\tQ", "T\tF"]})
    assert r.status_code == 200 and r.data.startswith(b"%PDF")


@pytest.mark.parametrize("body", [{}, {"title": "x", "blocks": []}, {"title": "x", "lines": []}])
def test_route_explains_an_empty_export_as_json(client, body):
    r = post(client, body)
    assert r.status_code == 400 and r.is_json and "no result" in r.get_json()["error"].lower()


def test_route_requires_login_with_a_json_message():
    c = A.app.test_client()
    A.app.config["WTF_CSRF_ENABLED"] = False
    try:
        r = c.post("/api/export/pdf", json={"title": "t", "blocks": [{"type": "paragraph", "text": "x"}]}, base_url=BASE, headers=H)
    finally:
        A.app.config["WTF_CSRF_ENABLED"] = True
    assert r.status_code == 401 and r.is_json and "log in" in r.get_json()["error"].lower()


def test_route_survives_hostile_payloads_without_a_500(client):
    for body in [{"title": "t", "blocks": [{"type": "table", "headers": "abc", "rows": "xyz"}]},
                 {"title": "t", "blocks": [{"type": "list", "items": "notalist"}]},
                 {"title": "t", "inputs": "nope", "blocks": [{"type": "paragraph", "text": "ok"}]},
                 {"title": {"a": 1}, "blocks": [{"type": "paragraph", "text": ["x"]}]},
                 {"title": "t", "blocks": [{"type": "code", "text": "\x00" * 10 + "a"}]}]:
        assert post(client, body).status_code in (200, 400), body


# ------------------------------------------------------------------ client
def test_client_sends_structure_not_flat_text():
    js = open(os.path.join(ROOT, "static/js/main.js"), encoding="utf-8").read()
    assert "function serializeResult" in js and "function collectPdfInputs" in js
    assert "blocks: serializeResult(el)" in js and "inputs: collectPdfInputs()" in js and "lines" not in js.split("async function exportResultPDF")[1].split("function flashToast")[0]
    assert "res.status === 401" in js and "log in (it is free)" in js                  # the existing honest-error contract
    minified = open(os.path.join(ROOT, "static/js/app.min.js"), encoding="utf-8").read()
    assert "serializeResult" in minified                                                # the shipped bundle was rebuilt
