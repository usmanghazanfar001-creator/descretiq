"""
Long-form guides. Each one answers a question students actually search for, with worked examples that
tests/verify_guides.py recomputes independently, and links to the matching calculator.

Block types (rendered by templates/_seo_sections.html): ("p", text) ("h3", text) ("ol", [..]) ("ul", [..]) ("table", header, rows)
"""
PUBLISHED = "2026-10-21"
UPDATED = "2026-10-21"

ARTICLES = {}

ARTICLES["how-to-make-a-truth-table"] = dict(
  kind="article", published=PUBLISHED, updated=UPDATED,
  title="How to Make a Truth Table – Step-by-Step with Examples",
  h1="How to Make a Truth Table (Step-by-Step with Examples)",
  desc="Learn how to make a truth table in five steps, with worked examples for AND, OR, implication and three-variable formulas, then check it with our calculator.",
  crumb="How to Make a Truth Table",
  intro=[
    "A truth table lists every combination of true and false values for the variables in a logical formula and shows the formula's value for each one. It is the most reliable way to decide whether a statement is always true, never true or sometimes true, and whether two statements say the same thing.",
    "The method is the same for every formula: set up the rows, add a column for each part of the formula working from the inside out, then read the last column.",
  ],
  cta=("propositional-logic", "Check your table with the free logic calculator"),
  related=[("propositional-logic", "Logic calculator", "builds the truth table for you and classifies the formula"),
           ("boolean-algebra", "Boolean algebra calculator", "turns a truth table into minterms and a simplified expression"),
           ("predicate-logic", "Predicate logic calculator", "for statements with ∀ and ∃, which truth tables alone cannot express"),
           ("proofs", "Proof techniques guide", "uses these equivalences in contrapositive and contradiction proofs")],
  sections=[
    dict(id="steps", heading="The five steps", blocks=[
      ("ol", ["**List the variables.** Collect each distinct letter, such as P, Q and R.",
              "**Count the rows.** With n variables there are 2ⁿ rows: 4 for two variables, 8 for three, 16 for four.",
              "**Fill the variable columns in a fixed pattern.** The last variable alternates T, F, T, F…; the one before it alternates in pairs (T, T, F, F…); the one before that in fours. Starting with all T and ending with all F means no row is missed or repeated.",
              "**Add one column per sub-formula,** working from the innermost brackets outward: negations first, then ∧, then ∨, then → and ↔. Use brackets to show the order you intend.",
              "**Read the last column.** It gives the value of the whole formula in every row."]),
    ]),
    dict(id="connectives", heading="The connective rules you need", blocks=[
      ("table", ["P", "Q", "P ∧ Q", "P ∨ Q", "P → Q", "P ↔ Q", "P ⊕ Q"], [
        ["T", "T", "T", "T", "T", "T", "F"],
        ["T", "F", "F", "T", "F", "F", "T"],
        ["F", "T", "F", "T", "T", "F", "T"],
        ["F", "F", "F", "F", "T", "T", "F"]]),
      ("p", "P → Q is false in exactly one case: P true and Q false. That is the row students most often get wrong. When P is false the implication is true whatever Q is (a vacuous truth)."),
    ]),
    dict(id="example-1", heading="Example 1: (P ∨ Q) ∧ ¬(P ∧ Q)", blocks=[
      ("table", ["P", "Q", "P ∨ Q", "P ∧ Q", "¬(P ∧ Q)", "(P ∨ Q) ∧ ¬(P ∧ Q)"], [
        ["T", "T", "T", "T", "F", "F"],
        ["T", "F", "T", "F", "T", "T"],
        ["F", "T", "T", "F", "T", "T"],
        ["F", "F", "F", "F", "T", "F"]]),
      ("p", "The last column reads F, T, T, F: the formula is true exactly when P and Q differ. That is the exclusive or, so the formula is equivalent to P ⊕ Q."),
    ]),
    dict(id="example-2", heading="Example 2: three variables, P → (Q ∨ R)", blocks=[
      ("p", "Three variables give 2³ = 8 rows. Work out Q ∨ R first, then the implication."),
      ("table", ["P", "Q", "R", "Q ∨ R", "P → (Q ∨ R)"], [
        ["T", "T", "T", "T", "T"], ["T", "T", "F", "T", "T"], ["T", "F", "T", "T", "T"], ["T", "F", "F", "F", "F"],
        ["F", "T", "T", "T", "T"], ["F", "T", "F", "T", "T"], ["F", "F", "T", "T", "T"], ["F", "F", "F", "F", "T"]]),
      ("p", "Only one row is false: P true with Q and R both false. Whenever P is false, the implication is true."),
    ]),
    dict(id="classify", heading="What the last column tells you", blocks=[
      ("ul", ["**All T:** a tautology, such as P ∨ ¬P.",
              "**All F:** a contradiction, such as P ∧ ¬P.",
              "**A mixture:** a contingency, true for some inputs and false for others.",
              "**Two formulas with identical last columns are equivalent.** For example P → Q and ¬P ∨ Q are both false only in the row P = T, Q = F."]),
    ]),
    dict(id="mistakes", heading="Common mistakes", blocks=[
      ("ul", ["Writing the wrong number of rows. Always check that you have 2ⁿ.",
              "Filling the variable columns in an inconsistent order, which makes it easy to skip or repeat a row.",
              "Skipping the intermediate columns and trying to evaluate a long formula in one step.",
              "Treating P → Q as false when P is false.",
              "Dropping brackets: ¬P ∨ Q means (¬P) ∨ Q, which is not the same as ¬(P ∨ Q)."]),
    ]),
    dict(id="big-tables", heading="When the table gets large", blocks=[
      ("p", "A four-variable table has 16 rows and a five-variable table has 32. To show a formula is not a tautology you only need one row that makes it false, so you can search for a counterexample instead of building the whole table. For larger formulas, build the table with the calculator and use your hand method to understand each column."),
    ]),
  ])

ARTICLES["how-to-simplify-boolean-expressions"] = dict(
  kind="article", published=PUBLISHED, updated=UPDATED,
  title="How to Simplify Boolean Expressions – Laws & Examples",
  h1="How to Simplify Boolean Expressions (Laws, K-Maps and Examples)",
  desc="Learn how to simplify Boolean expressions with the algebra laws, Karnaugh maps and Quine–McCluskey, with worked examples you can check in our free calculator.",
  crumb="Simplify Boolean Expressions",
  intro=[
    "Simplifying a Boolean expression means finding an equivalent expression with fewer terms and fewer variables. In digital design that means fewer gates, lower cost and a faster circuit; in programming it means a clearer condition.",
    "There are three practical ways to do it: apply the algebra laws, draw a Karnaugh map, or run the Quine–McCluskey procedure. Whatever you use, always confirm the result with a truth table.",
  ],
  cta=("boolean-algebra", "Check your answer with the free Boolean algebra calculator"),
  related=[("boolean-algebra", "Boolean algebra calculator", "finds the minimal sum of products and shows the steps"),
           ("logic-circuits", "Logic circuit calculator", "implements a simplified expression as gates"),
           ("propositional-logic", "Logic calculator", "verifies that two expressions are equivalent"),
           ("automata", "DFA and NFA simulator", "state machines are built from Boolean functions")],
  sections=[
    dict(id="laws", heading="The laws you will use most", blocks=[
      ("table", ["Law", "AND form", "OR form"], [
        ["Identity", "A·1 = A", "A + 0 = A"],
        ["Null", "A·0 = 0", "A + 1 = 1"],
        ["Idempotent", "A·A = A", "A + A = A"],
        ["Complement", "A·A′ = 0", "A + A′ = 1"],
        ["Absorption", "A·(A + B) = A", "A + A·B = A"],
        ["Distributive", "A·(B + C) = A·B + A·C", "A + B·C = (A + B)·(A + C)"],
        ["De Morgan", "(A·B)′ = A′ + B′", "(A + B)′ = A′·B′"]]),
      ("p", "Unlike ordinary algebra, the OR form of the distributive law also holds: A + B·C = (A + B)·(A + C). Another useful identity is the consensus rule: AB + A′C + BC = AB + A′C."),
    ]),
    dict(id="method", heading="A reliable method", blocks=[
      ("ol", ["Write the expression as a sum of products (OR of AND terms).",
              "Look for terms that differ in exactly one variable and factor them: AB + AB′ = A(B + B′) = A.",
              "Apply absorption and the complement law to remove redundant terms and variables.",
              "Check the result with a truth table. If the last columns match row for row, the two expressions are equivalent."]),
    ]),
    dict(id="example-1", heading="Example 1: AB + AB′ + A′B", blocks=[
      ("ol", ["AB + AB′ = A(B + B′) = A·1 = A.",
              "So the expression becomes A + A′B.",
              "Use the OR distributive law: A + A′B = (A + A′)(A + B) = 1·(A + B) = A + B."]),
      ("p", "Answer: A + B. A truth table confirms it: both expressions are 1 for the inputs 11, 10 and 01 and 0 for 00."),
    ]),
    dict(id="example-2", heading="Example 2: the consensus term", blocks=[
      ("p", "Simplify AB + A′C + BC."),
      ("ol", ["Multiply BC by (A + A′), which equals 1: BC = ABC + A′BC.",
              "ABC is absorbed by AB (AB + ABC = AB), and A′BC is absorbed by A′C (A′C + A′BC = A′C)."]),
      ("p", "Answer: AB + A′C. The term BC was redundant."),
    ]),
    dict(id="kmap", heading="Example 3: a Karnaugh map", blocks=[
      ("p", "Simplify F(A, B, C) = Σm(0, 1, 3, 7), the function that is 1 for the inputs 000, 001, 011 and 111. Arrange the cells with the columns in Gray-code order (00, 01, 11, 10) so neighbouring cells differ in one variable:"),
      ("table", ["A \\ BC", "00", "01", "11", "10"], [["0", "1", "1", "1", "0"], ["1", "0", "0", "1", "0"]]),
      ("ol", ["Group the two 1s in the top row, columns 00 and 01. They share A = 0 and B = 0, giving A′B′.",
              "Group the two 1s in the column 11. They share B = 1 and C = 1, giving BC.",
              "Every 1 is covered, and both groups are needed (m0 only appears in the first, m7 only in the second)."]),
      ("p", "Answer: F = A′B′ + BC. Groups must be rectangles of size 1, 2, 4 or 8, and the edges of the map wrap around."),
    ]),
    dict(id="qm", heading="When there are more variables: Quine–McCluskey", blocks=[
      ("p", "Karnaugh maps are practical up to about four variables. For more, the Quine–McCluskey method does the same job systematically: list the minterms in binary, repeatedly combine pairs that differ in one bit, then choose the fewest prime implicants that cover every minterm. The Boolean algebra calculator shows each grouping step."),
    ]),
    dict(id="mistakes", heading="Common mistakes", blocks=[
      ("ul", ["Applying De Morgan's law without swapping AND and OR.",
              "Treating A + A as 2A. In Boolean algebra A + A = A.",
              "Drawing K-map groups whose size is not a power of two, or forgetting that the edges wrap around.",
              "Stopping too early: after simplifying, look again for terms that can be factored or absorbed.",
              "Never checking the final answer against a truth table."]),
    ]),
  ])

ARTICLES["how-to-find-a-recurrence-relation"] = dict(
  kind="article", published=PUBLISHED, updated=UPDATED,
  title="How to Find a Recurrence Relation – 5 Methods & Examples",
  h1="How to Find a Recurrence Relation: 5 Methods with Examples",
  desc="Learn how to find a recurrence relation from a counting problem, algorithm or rule. Five methods with worked examples, plus how to check and solve the result.",
  crumb="Find a Recurrence Relation",
  intro=[
    "A recurrence relation describes each term of a sequence using earlier terms. Finding one is a modelling skill: you ask how the problem of size n is built from smaller versions of itself, and write that down as an equation with starting values.",
    "This guide shows five ways to find one, each with a worked example whose terms you can check by hand. For a short summary of the steps and a solver, see the recurrence relation calculator.",
  ],
  cta=("recurrence-relations", "Solve your recurrence with the free calculator"),
  related=[("recurrence-relations", "Recurrence relation calculator", "solves first and second order recurrences and shows the closed form"),
           ("counting", "Permutations and combinations calculator", "many counting problems produce recurrences"),
           ("algorithms-complexity", "Big-O calculator", "recursive algorithms are analysed with recurrences"),
           ("proofs", "Proof techniques guide", "closed forms are proved by induction")],
  sections=[
    dict(id="before", heading="Before you start", blocks=[
      ("ol", ["Define a_n precisely, for example “the number of valid strings of length n”.",
              "Work out the first few values by hand. They reveal the pattern and give you something to check against.",
              "Decide what “one step smaller” means: remove the last symbol, the last item, or half of the input."]),
    ]),
    dict(id="method-1", heading="Method 1: look at the last symbol", blocks=[
      ("p", "Count ternary strings (using 0, 1, 2) of length n that never contain two 0s in a row. Look at the last symbol of a valid string."),
      ("ul", ["If it is 1 or 2 (two choices), the first n − 1 symbols can be any valid string: 2·a(n−1) strings.",
              "If it is 0, the symbol before it must be 1 or 2 (two choices), and the first n − 2 symbols can be any valid string: 2·a(n−2) strings."]),
      ("p", "So a(n) = 2·a(n−1) + 2·a(n−2), with a(0) = 1 (the empty string) and a(1) = 3. The next terms are a(2) = 8, a(3) = 22, a(4) = 60. Listing the 22 valid strings of length 3 by hand confirms a(3)."),
    ]),
    dict(id="method-2", heading="Method 2: decide about the n-th item", blocks=[
      ("p", "Count the subsets of {1, 2, …, n} that contain no two consecutive numbers. Either n is not in the subset, leaving any valid subset of {1, …, n−1}, or n is in the subset, so n − 1 is not, leaving any valid subset of {1, …, n−2}."),
      ("p", "So a(n) = a(n−1) + a(n−2), with a(0) = 1 (the empty set) and a(1) = 2. The terms are 1, 2, 3, 5, 8, 13: a Fibonacci-type sequence. For n = 3 the valid subsets are ∅, {1}, {2}, {3} and {1, 3}, which is 5."),
    ]),
    dict(id="method-3", heading="Method 3: split by the first or last step", blocks=[
      ("p", "How many ways can you climb n stairs taking 1, 2 or 3 stairs at a time? Look at the last step. It was a 1-step from stair n − 1, a 2-step from stair n − 2, or a 3-step from stair n − 3."),
      ("p", "So a(n) = a(n−1) + a(n−2) + a(n−3), with a(0) = 1, a(1) = 1, a(2) = 2. The terms continue 4, 7, 13, 24."),
    ]),
    dict(id="method-4", heading="Method 4: translate a rule directly", blocks=[
      ("p", "Sometimes the problem states the rule and you only have to write it down. A savings account earns 1% interest each month and you add 100 at the end of each month, starting from 1000. If b(n) is the balance after n months, then b(n) = 1.01·b(n−1) + 100 with b(0) = 1000."),
      ("p", "The first two balances are b(1) = 1110.00 and b(2) = 1221.10. This is a first-order linear recurrence of the form a(n) = r·a(n−1) + d, which the calculator solves in closed form."),
    ]),
    dict(id="method-5", heading="Method 5: divide and conquer", blocks=[
      ("p", "Recursive algorithms give recurrences for their running time. Merge sort splits a list of n items into two halves, sorts each, then merges in about n steps, so T(n) = 2·T(n/2) + n. Binary search discards half the list with one comparison, so T(n) = T(n/2) + 1."),
      ("p", "Taking T(1) = 0 and n a power of 2, merge sort gives T(2) = 2, T(4) = 8, T(8) = 24, which matches n·log₂ n. Recurrences of this shape are solved with the Master theorem or by unrolling."),
    ]),
    dict(id="check", heading="How to check your recurrence", blocks=[
      ("ul", ["Compute the first five or six terms from the recurrence and compare them with values you counted by hand.",
              "Make sure the starting values really cannot be produced by the recurrence itself. They are the base cases.",
              "Check that the recurrence only refers to smaller indices, so it can actually be computed.",
              "If you find a closed form, prove it by induction or test it against the computed terms."]),
    ]),
    dict(id="mistakes", heading="Common mistakes", blocks=[
      ("ul", ["Forgetting the initial conditions, or giving too few of them. A recurrence that reaches back two terms needs two starting values.",
              "Counting some objects twice because two cases overlap.",
              "Using a different meaning for a(n) halfway through. Define it once and keep it.",
              "Mixing up the index, for example using a(n−1) where the problem really removes two items."]),
    ]),
  ])

ARTICLES["mathematical-induction-examples"] = dict(
  kind="article", published=PUBLISHED, updated=UPDATED,
  title="Mathematical Induction – How to Prove It, With Examples",
  h1="Mathematical Induction: How to Prove by Induction (with Examples)",
  desc="Learn how mathematical induction works in three steps, with worked examples for sums, inequalities and divisibility, a write-up template and common mistakes.",
  crumb="Mathematical Induction",
  intro=[
    "Mathematical induction proves that a statement P(n) is true for every integer n from some starting value onward. You prove it for the first case, then show that whenever it holds for one case it must hold for the next. Like a row of dominoes, the first falling and each one knocking over the next means they all fall.",
    "It is the standard tool for formulas involving sums, inequalities, divisibility, recursive definitions and the correctness of loops and recursive programs.",
  ],
  cta=("proofs", "Read more about proof techniques"),
  related=[("proofs", "Proof techniques guide", "covers direct proof, contrapositive, contradiction and induction side by side"),
           ("recurrence-relations", "Recurrence relation calculator", "closed forms of recurrences are proved by induction"),
           ("number-theory", "Number theory calculator", "a rich source of divisibility proofs by induction"),
           ("propositional-logic", "Logic calculator", "the logic behind proving P(k) → P(k+1)")],
  sections=[
    dict(id="steps", heading="The three steps", blocks=[
      ("ol", ["**Base case.** Prove P(n₀) for the first value n₀, usually 0 or 1.",
              "**Inductive hypothesis.** Assume P(k) is true for some arbitrary k ≥ n₀.",
              "**Inductive step.** Using the hypothesis, prove P(k + 1)."]),
      ("p", "Then conclude: by the principle of mathematical induction, P(n) is true for all n ≥ n₀."),
    ]),
    dict(id="example-1", heading="Example 1: the sum of the first n odd numbers", blocks=[
      ("p", "Claim: 1 + 3 + 5 + … + (2n − 1) = n² for all n ≥ 1."),
      ("ol", ["Base case: for n = 1 the left side is 1 and the right side is 1² = 1.",
              "Hypothesis: assume 1 + 3 + … + (2k − 1) = k².",
              "Step: 1 + 3 + … + (2k − 1) + (2k + 1) = k² + (2k + 1) = (k + 1)²."]),
      ("p", "The statement holds for k + 1, so it holds for every n ≥ 1."),
    ]),
    dict(id="example-2", heading="Example 2: an inequality that starts later", blocks=[
      ("p", "Claim: 2ⁿ ≥ n² for all n ≥ 4. (It fails at n = 3, since 8 < 9, which is why the base case is 4. Induction can start at any value.)"),
      ("ol", ["Base case: for n = 4, 2⁴ = 16 and 4² = 16, so 16 ≥ 16.",
              "Hypothesis: assume 2ᵏ ≥ k² for some k ≥ 4.",
              "Step: 2ᵏ⁺¹ = 2·2ᵏ ≥ 2k². It is enough to show 2k² ≥ (k + 1)². Now 2k² − (k + 1)² = k² − 2k − 1, which is at least 7 for k ≥ 4, so it is positive."]),
      ("p", "Therefore 2ᵏ⁺¹ ≥ (k + 1)², and the claim holds for all n ≥ 4."),
    ]),
    dict(id="example-3", heading="Example 3: divisibility", blocks=[
      ("p", "Claim: 6 divides n³ − n for every integer n ≥ 1."),
      ("ol", ["Base case: for n = 1, n³ − n = 0, which 6 divides.",
              "Hypothesis: assume 6 divides k³ − k.",
              "Step: (k + 1)³ − (k + 1) = (k³ − k) + 3k(k + 1). The first part is divisible by 6 by the hypothesis. In the second, k(k + 1) is a product of consecutive integers, hence even, so 3k(k + 1) is divisible by 6."]),
      ("p", "Both parts are divisible by 6, so the sum is, and the claim holds for all n ≥ 1."),
    ]),
    dict(id="strong", heading="Strong induction", blocks=[
      ("p", "In strong induction the hypothesis is that P(j) is true for every j from the starting value up to k. It is useful when the next case depends on more than the previous one, as with the Fibonacci numbers."),
      ("p", "Claim: Fₙ < 2ⁿ for all n ≥ 1, where F₁ = F₂ = 1 and Fₙ = Fₙ₋₁ + Fₙ₋₂. Base cases: F₁ = 1 < 2 and F₂ = 1 < 4. Step: for k ≥ 2, Fₖ₊₁ = Fₖ + Fₖ₋₁ < 2ᵏ + 2ᵏ⁻¹ < 2ᵏ + 2ᵏ = 2ᵏ⁺¹. Two base cases are needed because the step uses the two previous values."),
    ]),
    dict(id="template", heading="A write-up template", blocks=[
      ("p", "Claim: P(n) for all n ≥ n₀. Proof by induction on n. Base case: show P(n₀). Inductive step: let k ≥ n₀ and assume P(k). Show P(k + 1), stating clearly where the hypothesis is used. By the principle of mathematical induction, P(n) holds for all n ≥ n₀."),
    ]),
    dict(id="mistakes", heading="Common mistakes", blocks=[
      ("ul", ["Leaving out the base case, or checking one that is not the first case of the claim.",
              "Assuming what you want to prove: the hypothesis is P(k), never P(k + 1).",
              "Never using the hypothesis in the step. If it is not used, the argument is not induction.",
              "Starting at the wrong value, such as proving 2ⁿ ≥ n² from n = 1 or n = 3.",
              "Using ordinary induction when the step needs more than the previous case (use strong induction and enough base cases)."]),
    ]),
  ])

from .articles_more import register as _register_more, register_part2 as _register_part2   # noqa: E402
_register_more(ARTICLES, "2026-11-05")
_register_part2(ARTICLES, "2026-11-05")

from .articles_extra import register as _register_extra, register_more as _register_extra_more   # noqa: E402
_register_extra(ARTICLES, "2026-12-29")
_register_extra_more(ARTICLES, "2026-12-29")
