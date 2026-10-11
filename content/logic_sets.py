GUIDES = {}

GUIDES["propositional-logic"] = {
 "intro": [
  "Propositional logic studies statements that are either true or false, and the ways they can be combined. “7 is prime” is a proposition; a question or a command is not. Everything else in the subject is built from a handful of connectives: not, and, or, implies, and if-and-only-if.",
  "What makes it powerful is that questions about any formula can be settled mechanically. With n distinct variables there are exactly 2ⁿ possible assignments, so a truth table decides whether a formula is always true, never true, or sometimes true, and whether two formulas mean the same thing. The same ideas sit underneath program conditions, database filters, and digital hardware.",
 ],
 "concepts": [
  ("The connectives and when each is true", "`¬P` flips a value. `P ∧ Q` is true only when both parts are true. `P ∨ Q` is true when at least one part is true (an inclusive or). `P → Q` is false in exactly one case: P true and Q false. `P ↔ Q` is true when both sides have the same value. XOR (`P ⊕ Q`) is true when exactly one side is true."),
  ("Why implication feels strange", "In everyday speech “if P then Q” suggests a cause. In logic it only promises that you will never see P true while Q is false. When P is false the promise is never tested, so the implication counts as true (a vacuous truth). “If 2 > 3 then the moon is made of cheese” is a true statement for exactly this reason."),
  ("Equivalence laws you can use instead of a table", "De Morgan: `¬(P ∧ Q) ≡ ¬P ∨ ¬Q` and `¬(P ∨ Q) ≡ ¬P ∧ ¬Q`. Implication: `P → Q ≡ ¬P ∨ Q`. Double negation: `¬¬P ≡ P`. Absorption: `P ∨ (P ∧ Q) ≡ P`. Applying these step by step simplifies a formula, and each step is a justification you can write in a proof."),
  ("Converse, inverse, and contrapositive", "For `P → Q`, the converse is `Q → P`, the inverse is `¬P → ¬Q`, and the contrapositive is `¬Q → ¬P`. Only the contrapositive is equivalent to the original statement. The converse and inverse are equivalent to each other, but not to the original."),
 ],
 "examples": [
  {"title": "Verify De Morgan's law with a truth table",
   "problem": "Show that ¬(P ∧ Q) is equivalent to ¬P ∨ ¬Q.",
   "steps": ["List the four rows for (P, Q): TT, TF, FT, FF.",
             "Compute P ∧ Q: T, F, F, F. Negate it: F, T, T, T.",
             "Compute ¬P: F, F, T, T and ¬Q: F, T, F, T. Then ¬P ∨ ¬Q: F, T, T, T."],
   "answer": "Both columns read F, T, T, T, so the two formulas agree in every row and are equivalent."},
  {"title": "Classify a three-variable formula without writing 8 rows",
   "problem": "Is (P → Q) ∧ (Q → R) → (P → R) a tautology?",
   "steps": ["For the whole implication to be false, the left side must be true and P → R must be false.",
             "P → R is false only when P is true and R is false.",
             "With P true, (P → Q) forces Q true. Then Q → R has Q true and R false, so it is false, which contradicts the left side being true."],
   "answer": "No row can make the formula false, so it is a tautology. This is the rule called hypothetical syllogism."},
 ],
 "mistakes": [
  "Reading P → Q as “P causes Q”, or believing it is false whenever P is false.",
  "Treating the converse as equivalent to the original statement.",
  "Pushing a negation through without flipping the connective: `¬(P ∧ Q)` is not `¬P ∧ ¬Q`.",
  "Forgetting that logical “or” is inclusive. Use XOR when exactly one must hold.",
  "Dropping parentheses. `¬P ∨ Q` and `¬(P ∨ Q)` are different formulas; ¬ binds tightest, then ∧, ∨, →, ↔.",
 ],
 "applications": [
  "Digital hardware: every gate implements a connective, and simplifying a formula means fewer gates.",
  "Programming: rewriting `!(a && b)` as `!a || !b` is De Morgan's law, and short-circuit evaluation follows the truth conditions of ∧ and ∨.",
  "Satisfiability (SAT) solvers decide whether some assignment makes a formula true; they are used in hardware verification, planning, and package dependency resolution.",
 ],
 "practice": [
  ("How many rows does the truth table of a formula with 5 distinct variables have?", "2⁵ = 32."),
  ("Write the contrapositive of “If a number is divisible by 6, then it is divisible by 3.”", "If a number is not divisible by 3, then it is not divisible by 6."),
  ("Is ((P ∨ Q) ∧ ¬P) → Q a tautology?", "Yes. If ¬P is true then P is false, so P ∨ Q can only be true because Q is true (disjunctive syllogism)."),
 ],
}

GUIDES["predicate-logic"] = {
 "intro": [
  "Propositional logic cannot say “every student passed” or “some integer is a perfect square”, because it treats each statement as indivisible. Predicate logic adds variables, predicates (properties such as P(x): “x is even”), and quantifiers that say how many members of a domain satisfy a predicate.",
  "A predicate alone is neither true nor false. “x > 3” becomes a statement only once you fix a domain and bind the variable: “for all x in {4, 5, 6}, x > 3” is true. Choosing the domain and the quantifier order correctly is most of the skill.",
 ],
 "concepts": [
  ("Universal and existential quantifiers", "`∀x P(x)` is true when P holds for every element of the domain, and `∃x P(x)` when it holds for at least one. `∃!x P(x)` means exactly one. Over a finite domain, ∀ behaves like a long AND and ∃ like a long OR, which is a useful mental model and is exactly how a program can evaluate them."),
  ("Free and bound variables", "In `∀x (x + y > 0)` the variable x is bound by the quantifier and y is free, so the truth of the formula depends on y. A proposition has no free variables."),
  ("Negating quantifiers", "`¬∀x P(x) ≡ ∃x ¬P(x)` and `¬∃x P(x) ≡ ∀x ¬P(x)`. Negation flips the quantifier and negates the predicate. For nested quantifiers, work from the outside in: `¬∀x ∃y R(x,y) ≡ ∃x ∀y ¬R(x,y)`."),
  ("Order of nested quantifiers", "Over the integers, `∀x ∃y (x + y = 0)` is true (take y = −x), but `∃y ∀x (x + y = 0)` is false, since no single y works for every x. Swapping two quantifiers of different kinds changes the meaning; swapping two of the same kind does not."),
 ],
 "examples": [
  {"title": "Evaluating quantifiers over a finite domain",
   "problem": "Domain {1, 2, 3, 4, 5, 6}, P(x): “x is even”. Evaluate ∀x P(x), ∃x P(x), and ∃!x P(x).",
   "steps": ["The even elements are 2, 4 and 6.",
             "∀x P(x) fails because 1 is a counterexample.",
             "∃x P(x) holds because 2 works.",
             "∃!x P(x) fails because three elements satisfy P, not exactly one."],
   "answer": "∀ is false, ∃ is true, ∃! is false."},
  {"title": "Why quantifier order matters",
   "problem": "Domain {1, 2, 3}. Compare ∀x ∃y (x + y = 4) with ∃y ∀x (x + y = 4).",
   "steps": ["For the first, x = 1 pairs with y = 3, x = 2 with y = 2, and x = 3 with y = 1. Every x has a partner.",
             "For the second, y would have to be 3 for x = 1 and 2 for x = 2 at the same time, which is impossible."],
   "answer": "The first statement is true and the second is false."},
 ],
 "mistakes": [
  "Writing `∀x (Dog(x) ∧ Bark(x))` for “all dogs bark”. That says everything is a barking dog. The correct form is `∀x (Dog(x) → Bark(x))`.",
  "Writing `∃x (Cat(x) → Black(x))` for “some cat is black”. That is true whenever anything is not a cat. Use `∃x (Cat(x) ∧ Black(x))`.",
  "Negating the predicate but forgetting to flip the quantifier.",
  "Ignoring the domain: `∃x (x² = 2)` is true over the reals and false over the integers.",
 ],
 "applications": [
  "SQL's EXISTS and NOT EXISTS, and relational calculus, are quantifiers over table rows.",
  "Formal specifications state invariants and preconditions with ∀ and ∃.",
  "The ε–δ definition of a limit depends on the exact order of nested quantifiers.",
 ],
 "practice": [
  ("Negate ∀x ∃y (y > x).", "∃x ∀y (y ≤ x)."),
  ("Translate “Some student likes every course”, using Likes(s, c).", "∃s ∀c Likes(s, c)."),
  ("Over the domain {1, 2, 3}, is ∃!x (x² = 4) true?", "Yes. Only x = 2 gives 4, since 1² = 1 and 3² = 9."),
 ],
}

GUIDES["set-theory"] = {
 "intro": [
  "A set is a collection of distinct objects where order and repetition do not matter: {1, 2, 2, 3} is the same set as {3, 2, 1}. Sets are the common language of discrete mathematics. Relations, functions, probability events and database tables are all built from them.",
  "Set theory also teaches precision. A complement means nothing until a universal set is fixed, and “element of” and “subset of” are different relationships that are easy to confuse.",
 ],
 "concepts": [
  ("The basic operations", "Union `A ∪ B` collects everything in either set. Intersection `A ∩ B` keeps what is in both. Difference `A − B` keeps what is in A but not B. Symmetric difference `A ⊕ B` keeps what is in exactly one of them. The complement `A′` is everything in the universal set U that is not in A, and `A − B = A ∩ B′`."),
  ("Subsets and the power set", "`A ⊆ B` means every element of A is in B. The power set P(A) is the set of all subsets of A, including ∅ and A itself, and it has `2^|A|` members."),
  ("Cartesian products", "`A × B` is the set of ordered pairs (a, b) with a in A and b in B, so `|A × B| = |A|·|B|`. Order matters: (1, 2) ≠ (2, 1), and A × B is generally different from B × A."),
  ("Inclusion–exclusion", "`|A ∪ B| = |A| + |B| − |A ∩ B|`, because adding the sizes counts the overlap twice. For three sets: `|A ∪ B ∪ C| = |A| + |B| + |C| − |A ∩ B| − |A ∩ C| − |B ∩ C| + |A ∩ B ∩ C|`."),
 ],
 "examples": [
  {"title": "All the basic operations on two sets",
   "problem": "Let U = {1,…,8}, A = {1,2,3,4,5} and B = {4,5,6,7}. Find A ∪ B, A ∩ B, A − B, B − A, A ⊕ B and A′.",
   "steps": ["Union: everything in either set gives {1,2,3,4,5,6,7}.", "Intersection: the shared elements are {4,5}.",
             "A − B = {1,2,3} and B − A = {6,7}.", "Symmetric difference: A − B together with B − A gives {1,2,3,6,7}.",
             "Complement of A in U is {6,7,8}.", "Check: |A ∪ B| = 5 + 4 − 2 = 7."],
   "answer": "A ∪ B = {1,…,7}, A ∩ B = {4,5}, A − B = {1,2,3}, B − A = {6,7}, A ⊕ B = {1,2,3,6,7}, A′ = {6,7,8}."},
  {"title": "Listing a power set",
   "problem": "Find P({a, b, c}).",
   "steps": ["The set has 3 elements, so expect 2³ = 8 subsets.", "By size: one empty set; three singletons; three pairs; one full set (1 + 3 + 3 + 1 = 8)."],
   "answer": "∅, {a}, {b}, {c}, {a,b}, {a,c}, {b,c}, {a,b,c}."},
 ],
 "mistakes": [
  "Confusing ∈ with ⊆: 2 ∈ {1,2,3} and {2} ⊆ {1,2,3}, but {2} ∈ {1,2,3} is false.",
  "Leaving ∅ or the set itself out of the power set.",
  "Taking a complement without a universal set.",
  "Counting duplicates: {1, 1, 2} has two elements, not three.",
  "Assuming A × B = B × A.",
 ],
 "applications": [
  "SQL's UNION, INTERSECT and EXCEPT operate on result sets, and a cross join is a Cartesian product.",
  "In probability, events are subsets of a sample space, and P(A ∪ B) = P(A) + P(B) − P(A ∩ B) is inclusion–exclusion.",
  "Programming: Python's `set`, permission flags and de-duplication all rely on set operations.",
 ],
 "practice": [
  ("If |A| = 6, |B| = 4 and |A ∩ B| = 2, what is |A ∪ B|?", "6 + 4 − 2 = 8."),
  ("How many subsets, and how many proper subsets, does a 7-element set have?", "2⁷ = 128 subsets and 127 proper subsets (all except the set itself)."),
  ("Is {∅} equal to ∅?", "No. ∅ has no elements, while {∅} has exactly one element, namely the empty set."),
 ],
}

GUIDES["functions"] = {
 "intro": [
  "A function f: A → B assigns to every element of the domain A exactly one element of the codomain B. Three properties, injective, surjective and bijective, describe whether information is lost, whether everything in B is reachable, and whether an inverse exists.",
  "Many mistakes come from mixing up the codomain (where outputs are allowed to land) with the range (where they actually land).",
 ],
 "concepts": [
  ("Well-defined functions", "Every input needs exactly one output. A rule sending 1 to both a and b is a relation but not a function, and a rule that leaves some input without an output fails too."),
  ("Injective (one-to-one)", "Different inputs give different outputs: `f(x₁) = f(x₂)` implies `x₁ = x₂`. Between finite sets this needs `|A| ≤ |B|`."),
  ("Surjective (onto)", "Every element of the codomain is hit, so the range equals the codomain. Between finite sets this needs `|A| ≥ |B|`."),
  ("Bijections, inverses and composition", "A function that is both injective and surjective is a bijection and has an inverse f⁻¹. For finite sets of equal size, injective, surjective and bijective are all equivalent. Composition `(g ∘ f)(x) = g(f(x))` applies f first, and generally `g ∘ f ≠ f ∘ g`."),
 ],
 "examples": [
  {"title": "Classifying a function between finite sets",
   "problem": "f: {1,2,3,4} → {a,b,c} with f(1)=a, f(2)=b, f(3)=c, f(4)=a.",
   "steps": ["Each input has exactly one output, so f is a function.", "f(1) = f(4) = a, so it is not injective (and the pigeonhole principle forces this, since 4 > 3).",
             "a, b and c are all hit, so it is surjective.", "Not injective means not bijective, and there is no inverse: a would have to map back to both 1 and 4."],
   "answer": "A surjective function that is not injective, hence not bijective."},
  {"title": "Computing a composition",
   "problem": "f: {1,2,3} → {x,y,z} with f(1)=y, f(2)=z, f(3)=x, and g: {x,y,z} → {p,q} with g(x)=p, g(y)=q, g(z)=p. Describe g ∘ f.",
   "steps": ["(g ∘ f)(1) = g(y) = q.", "(g ∘ f)(2) = g(z) = p.", "(g ∘ f)(3) = g(x) = p.", "Both p and q are hit, but 2 and 3 share the output p."],
   "answer": "g ∘ f is surjective but not injective. f is a bijection, yet the composition is not injective because g is not."},
 ],
 "mistakes": [
  "Believing a function must hit every codomain element. That is only required for surjectivity.",
  "Calling f(x) = x² injective on the integers: f(2) = f(−2). It is injective on the non-negative integers.",
  "Reading g ∘ f left to right. f is applied first.",
  "Assuming any reversible-looking rule has an inverse. Only bijections do, on their whole codomain.",
 ],
 "applications": [
  "Hash functions map a huge domain to a small codomain, so by the pigeonhole principle collisions are unavoidable.",
  "A block cipher must be a bijection on fixed-size blocks so that decryption exists.",
  "In programming, a type signature is a domain and codomain, and pipelines are compositions.",
 ],
 "practice": [
  ("Is f(x) = 2x + 1 from ℤ to ℤ injective? Surjective?", "Injective: 2x₁ + 1 = 2x₂ + 1 gives x₁ = x₂. Not surjective: even integers are never produced."),
  ("How many functions go from a 3-element set to a 4-element set, and how many are injective?", "4³ = 64 functions; 4·3·2 = 24 are injective."),
  ("Is f(x) = x³ from ℝ to ℝ a bijection?", "Yes. Its inverse is the cube root."),
 ],
}

GUIDES["relations"] = {
 "intro": [
  "A relation from A to B is a subset of A × B; a relation on A is a subset of A × A. Equality, ≤, “divides”, friendship and “is a prerequisite of” are all relations, and the properties a relation has decide what kind of structure it describes.",
  "Four properties (reflexive, symmetric, antisymmetric, transitive) combine into two cornerstone structures: equivalence relations, which partition a set, and partial orders, which arrange it in a hierarchy.",
 ],
 "concepts": [
  ("The four properties", "Reflexive: (a, a) is in R for every a. Symmetric: (a, b) in R implies (b, a) in R. Antisymmetric: if both (a, b) and (b, a) are in R then a = b. Transitive: (a, b) and (b, c) in R imply (a, c) in R. Symmetric and antisymmetric are not opposites: equality is both, and `{(1,2),(2,1),(1,3)}` is neither."),
  ("Equivalence relations", "Reflexive, symmetric and transitive. They split the set into disjoint equivalence classes. Congruence modulo 3 on the integers produces exactly three classes."),
  ("Partial orders", "Reflexive, antisymmetric and transitive, like “divides” on the positive integers or ⊆ on sets. If every two elements are comparable, the order is total. Hasse diagrams draw a partial order without loops or implied edges."),
  ("Closures and composition", "A closure is the smallest relation containing R that has a property. The reflexive closure adds missing (a, a) pairs, the symmetric closure adds reverses, and the transitive closure adds every pair connected by a chain. The composition S ∘ R links R-steps followed by S-steps."),
 ],
 "examples": [
  {"title": "Recognising an equivalence relation",
   "problem": "On A = {1,2,3}, let R = {(1,1),(2,2),(3,3),(1,2),(2,1)}.",
   "steps": ["Reflexive: all three loops are present.", "Symmetric: (1,2) has its reverse (2,1).",
             "Transitive: every chain, such as (1,2),(2,1) giving (1,1), lands back inside R.", "The classes are the groups of related elements."],
   "answer": "R is an equivalence relation with classes {1,2} and {3}."},
  {"title": "Building a transitive closure",
   "problem": "A = {1,2,3,4}, R = {(1,2),(2,3),(3,4)}.",
   "steps": ["Chains of length two: 1→2→3 gives (1,3); 2→3→4 gives (2,4).",
             "Now 1→3→4 gives (1,4).", "No further new pairs appear."],
   "answer": "The transitive closure is R ∪ {(1,3),(2,4),(1,4)}, six pairs in total."},
 ],
 "mistakes": [
  "Checking transitivity only on pairs that look obviously connected. Every chain must be checked.",
  "Assuming “not symmetric” means “antisymmetric”.",
  "Overlooking one missing loop (a, a), which already breaks reflexivity.",
  "Forgetting that the empty relation on a non-empty set is symmetric and transitive but not reflexive.",
 ],
 "applications": [
  "The relational model of databases treats a table as a relation, and a join is a composition.",
  "Transitive closure answers “can A eventually reach B?”, which build systems and package managers rely on.",
  "Equivalence classes underlie grouping by key, union–find, and modular arithmetic.",
 ],
 "practice": [
  ("Is “divides” on {1,2,3,4,6,12} a partial order? A total order?", "A partial order (reflexive, antisymmetric, transitive) but not total, since 2 and 3 are incomparable."),
  ("How many equivalence classes does congruence modulo 5 have on the integers?", "Five."),
  ("What is the fewest pairs a reflexive relation on {1,2,3} can have?", "Three: the loops (1,1), (2,2), (3,3)."),
 ],
}
