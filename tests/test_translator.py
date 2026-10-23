"""The English -> predicate logic translator: exact outputs, refusals, and model-checked semantics."""
import itertools
import pytest
from logic_engine.predicate_translator import (translate, TranslateError, public, evaluate, predicates_of, all_models, render, PATTERNS)

CASES = [
    ("All dogs are mammals", "∀x (Dog(x) → Mammal(x))", "forall x (Dog(x) -> Mammal(x))"),
    ("Every dog is a mammal.", "∀x (Dog(x) → Mammal(x))", None),
    ("Some cats are black", "∃x (Cat(x) ∧ Black(x))", "exists x (Cat(x) & Black(x))"),
    ("At least one student is happy", "∃x (Student(x) ∧ Happy(x))", None),
    ("No student is lazy", "∀x (Student(x) → ¬Lazy(x))", "forall x (Student(x) -> ~Lazy(x))"),
    ("No students are lazy", "∀x (Student(x) → ¬Lazy(x))", None),
    ("Not all birds can fly", "¬∀x (Bird(x) → CanFly(x))", None),
    ("Exactly one prime is even", "∃!x (Prime(x) ∧ Even(x))", "exists! x (Prime(x) & Even(x))"),
    ("There exists a student who is not lazy", "∃x (Student(x) ∧ ¬Lazy(x))", None),
    ("There is a cat that is black", "∃x (Cat(x) ∧ Black(x))", None),
    ("Every student has a mentor", "∀x (Student(x) → ∃y (Mentor(y) ∧ Have(x, y)))", "forall x (Student(x) -> exists y (Mentor(y) & Have(x, y)))"),
    ("Some student likes every course", "∃x (Student(x) ∧ ∀y (Course(y) → Like(x, y)))", None),
    ("All students like every course", "∀x (Student(x) → ∀y (Course(y) → Like(x, y)))", None),
    ("Some student likes some course", "∃x (Student(x) ∧ ∃y (Course(y) ∧ Like(x, y)))", None),
    ("Every dog barks", "∀x (Dog(x) → Bark(x))", None),
    ("All birds can fly", "∀x (Bird(x) → CanFly(x))", None),
    ("No fish can walk", "∀x (Fish(x) → ¬CanWalk(x))", None),
    ("Some students do not study", "∃x (Student(x) ∧ ¬Study(x))", None),
    ("Every integer is even or odd", "∀x (Integer(x) → (Even(x) ∨ Odd(x)))", None),
    ("All red cars are fast", "∀x (RedCar(x) → Fast(x))", None),
    ("All children are people", "∀x (Child(x) → Person(x))", None),
    ("Each box is a container", "∀x (Box(x) → Container(x))", None),
    ("Every class has a teacher", "∀x (Class(x) → ∃y (Teacher(y) ∧ Have(x, y)))", None),
]


@pytest.mark.parametrize("sentence,unicode_,ascii_", CASES)
def test_exact_translation(sentence, unicode_, ascii_):
    r = translate(sentence)
    assert r["formula"] == unicode_
    if ascii_:
        assert r["ascii"] == ascii_
    assert r["steps"] and r["reading"].endswith(".") and r["predicates"]


@pytest.mark.parametrize("bad", [
    "", "   ", "The sky is blue", "Hello world", "x" * 300,
    "No student likes every course",            # two quantifiers in an unsupported combination
    "Every dog is taller than every cat",       # nested quantifier inside a property
    "Every student reads books quickly on weekends",   # verb phrase too long to translate reliably
    "All dogs are big and small or tiny",       # 'and' and 'or' mixed
])
def test_unsupported_sentences_are_refused_not_guessed(bad):
    with pytest.raises(TranslateError):
        translate(bad)


def test_listed_pattern_examples_all_translate():
    for name, example, _ in PATTERNS:
        assert translate(example)["formula"], name


def test_public_result_is_json_safe():
    import json
    out = public(translate("Every student has a mentor"))
    json.dumps(out)
    assert "ast" not in out and "equivalent_asts" not in out


# ------------------------------------------------------------------ meaning: model-check against independent ground truth
def models(preds, n=3):
    return all_models(n, preds)


def truth(kind, dom, I):
    A, B = {a for (a,) in I["A"]}, {b for (b,) in I["B"]}
    return {
        "all": all(a in B for a in A), "some": any(a in B for a in A), "no": not any(a in B for a in A),
        "notall": not all(a in B for a in A), "one": len(A & B) == 1,
    }[kind]


@pytest.mark.parametrize("sentence,kind", [
    ("All aa are bb", "all"), ("Some aa are bb", "some"), ("No aa are bb", "no"),
    ("Not all aa are bb", "notall"), ("Exactly one aa is bb", "one"),
])
def test_translation_means_what_the_sentence_means(sentence, kind):
    r = translate(sentence)
    ast = r["ast"]
    names = list(predicates_of(ast))                      # e.g. ['Aa', 'Bb']
    rename = {names[0]: "A", names[1]: "B"}
    count = 0
    for dom, interp in all_models(3, {n: 1 for n in names}):
        I = {rename[k]: v for k, v in interp.items()}
        assert evaluate(ast, dom, interp) == truth(kind, dom, I)
        count += 1
    assert count == 64


@pytest.mark.parametrize("sentence", ["All aa are bb", "Some aa are bb", "No aa are bb", "Not all aa are bb", "Exactly one aa is bb"])
def test_every_displayed_equivalent_form_really_is_equivalent(sentence):
    r = translate(sentence)
    preds = predicates_of(r["ast"])
    for eq in r["equivalent_asts"]:
        eq_preds = predicates_of(eq)
        for dom, interp in all_models(3, {k: v for k, v in preds.items()}):
            full = dict(interp)
            if "Eq" in eq_preds:
                full["Eq"] = {(d, d) for d in dom}
            assert evaluate(r["ast"], dom, interp) == evaluate(eq, dom, full)


def test_two_quantifier_sentences_mean_what_they_say():
    cases = {
        "Every student has a mentor": lambda S, M, R, d: all(any(m in M and (s, m) in R for m in d) for s in d if s in S),
        "Some student likes every course": lambda S, C, R, d: any(s in S and all((s, c) in R for c in d if c in C) for s in d),
        "Every student likes every course": lambda S, C, R, d: all((s, c) in R for s in d if s in S for c in d if c in C),
        "Some student likes some course": lambda S, C, R, d: any(s in S and c in C and (s, c) in R for s in d for c in d),
    }
    for sentence, truth_fn in cases.items():
        r = translate(sentence)
        ast = r["ast"]; preds = predicates_of(ast)
        unary = [n for n, a in preds.items() if a == 1]; binary = [n for n, a in preds.items() if a == 2][0]
        n = 0
        for dom, interp in all_models(3, preds):
            S = {a for (a,) in interp[unary[0]]}; C = {a for (a,) in interp[unary[1]]}
            assert evaluate(ast, dom, interp) == truth_fn(S, C, interp[binary], dom), sentence
            n += 1
        assert n == 2 ** (3 + 3 + 9)


def test_render_parenthesisation():
    a, b = ("pred", "A", ("x",)), ("pred", "B", ("x",))
    assert render(("not", ("and", a, b))) == "¬(A(x) ∧ B(x))"
    assert render(("forall", "x", ("imp", a, ("or", a, b)))) == "∀x (A(x) → (A(x) ∨ B(x)))"
    assert render(("imp", ("exists", "x", a), b)) == "(∃x A(x)) → B(x)"
    assert render(("forall", "x", a), unicode=False) == "forall x A(x)"
