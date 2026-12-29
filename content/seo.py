"""
Per-page SEO data: the single source of truth for <title>, meta description,
H1, breadcrumb label, related-tool links and long-form guide sections.

Titles are 50-60 characters and start with the page's main keyword;
descriptions are 140-160 characters. tests/test_seo.py enforces both.
"""

SITE_NAME = "Discretiq"

# ---- Tool pages -------------------------------------------------------------
# related: (slug, descriptive anchor text, one-line reason)
TOOLS = {
 "propositional-logic": dict(
   title="Logic Calculator – Truth Tables & Propositional Logic",
   h1="Logic Calculator: Truth Tables & Propositional Logic",
   desc="Free logic calculator for propositional logic. Build truth tables, test tautologies and equivalence, and simplify expressions. Step-by-step, instant results.",
   crumb="Logic Calculator",
   related=[("predicate-logic", "Predicate logic calculator", "adds the quantifiers ∀ and ∃ to the connectives you practise here"),
            ("boolean-algebra", "Boolean algebra calculator", "writes the same expressions as sums of products and minimises them"),
            ("how-to-make-a-truth-table", "How to make a truth table", "a step-by-step guide with worked examples"),
            ("proofs", "Proof techniques guide", "uses these equivalences inside direct, contrapositive and contradiction proofs"),
            ("logic-circuits", "Logic circuit calculator", "turns logical connectives into adders and gates")],
   sections=[dict(id="logic-vs-predicate", heading="Logic calculator or predicate logic calculator?", blocks=[
     ("p", "This page is a **logic calculator** for propositional logic: every variable is simply true or false, and formulas are built with AND, OR, NOT, implication and biconditional. With *n* variables there are 2ⁿ rows, so a truth table settles tautologies, contradictions and equivalence completely."),
     ("p", "If a statement talks about “every” or “some” members of a set, you need quantifiers instead, which is the job of the [predicate logic calculator](/predicate-logic). If you only want to minimise an expression for hardware, use the [boolean algebra calculator](/boolean-algebra)."),
   ])]),
 "predicate-logic": dict(
   title="Predicate Logic Calculator – Quantifiers & Translation",
   h1="Predicate Logic Calculator: Quantifiers & Translation",
   desc="Free predicate logic calculator: evaluate ∀ and ∃ statements over a domain, test nested quantifiers, negate formulas and study English-to-logic translations.",
   crumb="Predicate Logic Calculator",
   related=[("predicate-logic-translator", "English to predicate logic translator", "turns a sentence into a quantified formula"),
            ("propositional-logic", "Logic calculator with truth tables", "covers the connectives without quantifiers"),
            ("relations", "Relations calculator", "a predicate with two variables defines a relation"),
            ("set-theory", "Set theory calculator", "quantifier domains are sets"),
            ("proofs", "Proof techniques guide", "quantified statements are what proofs establish")],
   sections=[dict(id="translate-english", heading="How to translate English into predicate logic", blocks=[
     ("p", "A translation is easiest if you follow the same five steps every time."),
     ("ol", ["**Fix the domain.** Decide what the variable ranges over: people, integers, students in a class.",
             "**Name the predicates.** Turn each property into a predicate such as `Dog(x)` or `Mentors(m, s)`.",
             "**Pick the quantifier from the wording.** “Every” and “all” suggest ∀; “some”, “there is” and “at least one” suggest ∃; “no” means ¬∃, or equivalently ∀ with a negated predicate.",
             "**Choose the connective.** ∀ normally pairs with → and ∃ normally pairs with ∧.",
             "**Test it.** Negate the formula, or try it on a small domain, and see whether it says what the sentence says."]),
     ("table", ["English", "Predicate logic"], [
        ["Every dog barks", "∀x (Dog(x) → Barks(x))"],
        ["Some cat is black", "∃x (Cat(x) ∧ Black(x))"],
        ["No student failed", "∀x (Student(x) → ¬Failed(x))"],
        ["Every student has a mentor", "∀s ∃m Mentors(m, s)"],
        ["Exactly one prime is even", "∃!x (Prime(x) ∧ Even(x))"]]),
     ("p", "Open the **Translation Examples** tab for more, then check a formula of your own in the **Quantifier Evaluator**. For example, with domain `1..10` and predicate `x % 2 == 0`, ∃ is true and ∀ is false."),
     ("p", "To translate your own sentence automatically, try the [predicate logic translator](/predicate-logic-translator). This page is the **predicate logic calculator**; for truth tables of statements without quantifiers, use the [logic calculator](/propositional-logic)."),
   ])]),
 "set-theory": dict(
   title="Set Theory Calculator – Union, Intersection & Venn Ops",
   h1="Set Theory Calculator: Union, Intersection & Power Sets",
   desc="Free set theory calculator for union, intersection, difference, complement, power sets and Cartesian products. See each step and get instant results online.",
   crumb="Set Theory Calculator",
   related=[("relations", "Relations calculator", "a relation is a set of ordered pairs"),
            ("functions", "Functions calculator", "a function is a special kind of relation between sets"),
            ("counting", "Permutations and combinations calculator", "counts the elements of sets without listing them"),
            ("probability", "Discrete probability calculator", "events are subsets of a sample space")]),
 "functions": dict(
   title="Function Calculator – Injective, Surjective, Bijective",
   h1="Function Calculator: Injective, Surjective & Bijective",
   desc="Free calculator to test whether a function is injective, surjective or bijective, compose functions and find inverses. Step-by-step, instant results.",
   crumb="Function Calculator",
   related=[("relations", "Relations calculator", "functions are relations where each input has exactly one output"),
            ("set-theory", "Set theory calculator", "domains and codomains are sets"),
            ("counting", "Counting and pigeonhole calculator", "the pigeonhole principle explains why some functions cannot be injective")]),
 "relations": dict(
   title="Relations Calculator – Properties, Closures & Composition",
   h1="Relations Calculator: Properties, Closures & Composition",
   desc="Free relations calculator: test reflexive, symmetric, antisymmetric and transitive properties, find equivalence classes and compose relations step by step.",
   crumb="Relations Calculator",
   related=[("transitive-closure-calculator", "Transitive closure calculator", "a dedicated tool with the Warshall walk-through"),
            ("functions", "Functions calculator", "functions are relations with exactly one output per input"),
            ("graph-theory", "Graph theory calculator", "a relation on a set is a directed graph"),
            ("matrices", "Matrix calculator", "relations can be stored and composed as Boolean matrices"),
            ("set-theory", "Set theory calculator", "a relation is a subset of a Cartesian product")],
   sections=[dict(id="closures", heading="Closures: making a relation reflexive, symmetric or transitive", blocks=[
     ("p", "The **Closure** tab adds the fewest pairs needed to give a relation a property: the reflexive closure adds every missing (a, a), the symmetric closure adds every missing reverse pair, and the transitive closure adds every pair joined by a chain of existing pairs."),
     ("p", "For the transitive closure, with a full worked example and Warshall's algorithm, use the dedicated [transitive closure calculator](/transitive-closure-calculator)."),
   ])]),
 "counting": dict(
   title="Permutations & Combinations Calculator – Counting Steps",
   h1="Permutations & Combinations Calculator",
   desc="Free permutations and combinations calculator with factorials and the pigeonhole principle. See every counting formula substituted step by step, instantly.",
   crumb="Permutations & Combinations Calculator",
   related=[("probability", "Discrete probability calculator", "turns counts into probabilities"),
            ("set-theory", "Set theory calculator", "inclusion–exclusion counts overlapping sets"),
            ("recurrence-relations", "Recurrence relation solver", "many counting problems lead to recurrences"),
            ("algorithms-complexity", "Big-O calculator", "n! and 2ⁿ growth explain why brute force fails")]),
 "number-theory": dict(
   title="GCD Calculator & CRT Solver – Number Theory Step-by-Step",
   h1="GCD Calculator & Chinese Remainder Theorem Solver",
   desc="Free number theory calculator: find the GCD with the Euclidean algorithm and solve Chinese Remainder Theorem systems with full step-by-step working shown.",
   crumb="GCD & CRT Calculator",
   related=[("algebraic-structures", "Group theory calculator", "modular arithmetic forms the groups used in cryptography"),
            ("proofs", "Proof techniques guide", "divisibility results are proved by induction and contradiction"),
            ("coding-theory", "Hamming code calculator", "error-correcting codes also rely on modular arithmetic"),
            ("counting", "Permutations and combinations calculator", "counts arrangements with factorials")]),
 "proofs": dict(
   title="Proof Techniques Guide – Induction & Contradiction",
   h1="Proof Techniques: Induction, Contradiction & Contrapositive",
   desc="Free guide to proof techniques with worked examples: direct proof, contrapositive, contradiction and mathematical induction. Learn the method step by step.",
   crumb="Proof Techniques",
   related=[("mathematical-induction-examples", "Mathematical induction examples", "worked proofs for sums, inequalities and divisibility"),
            ("propositional-logic", "Logic calculator", "checks the equivalences used in contrapositive proofs"),
            ("number-theory", "Number theory calculator", "a rich source of induction and contradiction proofs"),
            ("recurrence-relations", "Recurrence relation solver", "closed forms are verified by induction"),
            ("algorithms-complexity", "Big-O calculator", "algorithm correctness is proved by induction")]),
 "graph-theory": dict(
   title="Graph Theory Calculator – Degrees, Cycles & Bipartite",
   h1="Graph Theory Calculator: Degrees, Cycles & Connectivity",
   desc="Free graph theory calculator: build a graph and instantly see vertex degrees, connectivity, cycles and bipartite structure with a visualization. Try it now.",
   crumb="Graph Theory Calculator",
   related=[("graph-algorithms", "Graph algorithms calculator (BFS, DFS, Dijkstra)", "runs search and shortest-path algorithms on your graph"),
            ("trees", "Binary tree calculator", "a tree is a connected graph with no cycles"),
            ("matrices", "Matrix calculator", "adjacency matrices count walks between vertices"),
            ("relations", "Relations calculator", "every relation on a set is a directed graph"),
            ("transitive-closure-calculator", "Transitive closure calculator", "computes which vertices can reach which")]),
 "graph-algorithms": dict(
   title="Graph Algorithms Calculator – BFS, DFS & Dijkstra Steps",
   h1="Graph Algorithms Calculator: BFS, DFS & Dijkstra",
   desc="Free graph algorithms calculator for BFS, DFS, Dijkstra's shortest path and Prim's or Kruskal's MST, with a step-by-step trace of every move. Try it free.",
   crumb="Graph Algorithms Calculator",
   related=[("graph-theory", "Graph theory calculator", "check degrees, cycles and connectivity first"),
            ("trees", "Binary tree calculator", "spanning trees and search trees"),
            ("algorithms-complexity", "Big-O calculator", "compare the running times of these algorithms"),
            ("matrices", "Matrix calculator", "adjacency matrices represent the graph")]),
 "trees": dict(
   title="Binary Tree Calculator – Traversals & Tree Checker",
   h1="Binary Tree Calculator: Traversals & Tree Checker",
   desc="Free binary tree calculator: check whether a graph is a tree and walk through preorder, inorder and postorder traversals step by step. Instant results online.",
   crumb="Binary Tree Calculator",
   related=[("graph-theory", "Graph theory calculator", "trees are special connected graphs"),
            ("graph-algorithms", "Graph algorithms calculator", "BFS and DFS are the basis of tree traversals"),
            ("algorithms-complexity", "Big-O calculator", "search tree height decides running time")]),
 "matrices": dict(
   title="Matrix Calculator – Multiply, Invert & Determinant",
   h1="Matrix Calculator: Multiply, Invert & Find Determinants",
   desc="Free matrix calculator for addition, multiplication, transpose, determinant and inverse, showing each linear algebra step. Enter your matrices and solve now.",
   crumb="Matrix Calculator",
   related=[("graph-theory", "Graph theory calculator", "adjacency matrix powers count walks"),
            ("relations", "Relations calculator", "Boolean matrices represent and compose relations"),
            ("algebraic-structures", "Group theory calculator", "invertible matrices form a group")]),
 "boolean-algebra": dict(
   title="Boolean Algebra Calculator – Simplify & Truth Tables",
   h1="Boolean Algebra Calculator: Simplify Expressions & Truth Tables",
   desc="Free boolean algebra calculator and expression simplifier: get truth tables, minterms, canonical SOP/POS and minimal form. Step-by-step, instant results.",
   crumb="Boolean Algebra Calculator",
   related=[("how-to-simplify-boolean-expressions", "How to simplify Boolean expressions", "laws, K-maps and worked examples"),
            ("logic-circuits", "Logic circuit calculator (adders and multiplexers)", "implements simplified expressions as gates"),
            ("propositional-logic", "Logic calculator for propositional logic", "checks tautologies and equivalence of statements"),
            ("automata", "DFA and NFA simulator", "state machines are built from Boolean logic"),
            ("coding-theory", "Hamming code calculator", "parity bits are XOR operations")],
   sections=[dict(id="boolean-calculator-guide", heading="Boolean calculator, boolean logic calculator and expression calculator", blocks=[
     ("p", "A **boolean calculator**, a **boolean logic calculator** and a **boolean expression calculator** all do the same job: you type an expression, and the tool works out its value for every combination of inputs. This page does that for expressions written with AND, OR, NOT, XOR, NAND, NOR and XNOR, or the symbols `&`, `|`, `!`, `^` and `'`."),
     ("h3", "What you get back"),
     ("ul", ["A **truth table** with a row for every input combination.",
             "The **minterms** (rows where the output is 1) and **maxterms** (rows where it is 0).",
             "The **canonical sum of products** (SOP) and **product of sums** (POS).",
             "A **minimal SOP** found with the Quine–McCluskey method, including the grouping steps."]),
     ("h3", "How to enter an expression"),
     ("ol", ["Use single letters for variables, such as `A`, `B` and `C`.",
             "Join them with operators, for example `(A OR B) AND NOT C`. Use parentheses whenever the order of evaluation matters.",
             "Press **Evaluate** and read the truth table first, then the canonical and minimal forms."]),
     ("h3", "Worked example"),
     ("p", "Take `(A AND B) OR (NOT A AND NOT B)`. The output is 1 when A and B are both 0 (row 0) or both 1 (row 3), and 0 otherwise. The minterms are therefore 0 and 3, the canonical SOP is ¬A·¬B + A·B, and this cannot be reduced further. It is the XNOR function: true exactly when the two inputs are equal."),
     ("p", "To test whether two statements are logically equivalent, or to classify one as a tautology, use the [logic calculator](/propositional-logic). To see an expression as gates, continue to the [logic circuit calculator](/logic-circuits)."),
   ])]),
 "logic-circuits": dict(
   title="Logic Circuit Calculator – Adders, Gates & Multiplexers",
   h1="Logic Circuit Calculator: Adders, Subtractors & Multiplexers",
   desc="Free digital logic circuit calculator to simulate half and full adders, subtractors, multiplexers and demultiplexers with live truth tables. Try it free.",
   crumb="Logic Circuit Calculator",
   related=[("boolean-algebra", "Boolean algebra calculator", "simplify the expressions behind each gate"),
            ("coding-theory", "Hamming code calculator", "parity checkers are built from XOR gates"),
            ("automata", "DFA and NFA simulator", "sequential circuits implement state machines")]),
 "recurrence-relations": dict(
   title="Recurrence Relation Calculator – Solve & Find Closed Form",
   h1="Recurrence Relation Calculator: Solve & Find the Closed Form",
   desc="Free recurrence relation calculator: solve first and second order recurrences with characteristic equations, plus a guide on how to find a recurrence relation.",
   crumb="Recurrence Relation Calculator",
   related=[("how-to-find-a-recurrence-relation", "How to find a recurrence relation (5 methods)", "the full guide with five worked methods"),
            ("counting", "Permutations and combinations calculator", "many counting problems produce recurrences"),
            ("algorithms-complexity", "Big-O calculator", "recursive algorithms are analysed with recurrences"),
            ("proofs", "Proof techniques guide", "closed forms are verified by induction")],
   sections=[dict(id="how-to-find-recurrence", heading="How to find a recurrence relation", blocks=[
     ("p", "A recurrence relation describes each term of a sequence using earlier terms. Finding one is a modelling skill: you look at how the problem for size *n* is built out of smaller versions of the same problem."),
     ("ol", ["**Define a_n precisely.** For example, “the number of moves needed for n discs” or “the number of valid strings of length n”.",
             "**Compute the first few terms by hand.** Small cases reveal the pattern and give you something to check against later.",
             "**Look at the last step.** Ask what the final move, the last symbol or the last item must be, and how many ways the rest can be completed.",
             "**Write the equation** that expresses a_n using a_(n−1), a_(n−2) and so on, adding any extra amount that the last step contributes.",
             "**State the initial conditions** that the equation cannot produce by itself, usually a_0 or a_1 and a_2.",
             "**Check** the equation against the terms from step 2. If it matches, solve it for a closed form."]),
     ("h3", "Example 1: Tower of Hanoi"),
     ("p", "To move n discs, move the top n − 1 discs aside, move the largest disc, then move the n − 1 discs back on top. That gives `h(n) = 2·h(n−1) + 1` with `h(1) = 1`, so the sequence is 1, 3, 7, 15, and the closed form is 2ⁿ − 1."),
     ("h3", "Example 2: binary strings with no two consecutive 0s"),
     ("p", "Let a_n count such strings of length n. A valid string ends in 1 (the first n − 1 symbols can be any valid string) or ends in 10 (the first n − 2 symbols can be any valid string). So `a(n) = a(n−1) + a(n−2)` with `a(1) = 2` and `a(2) = 3`. The next terms are 5 and 8: a Fibonacci-type sequence."),
     ("h3", "Example 3: regions made by n lines"),
     ("p", "When n lines are drawn in general position, the n-th line crosses the previous n − 1 lines and so cuts n of the existing regions in two. That gives `r(n) = r(n−1) + n` with `r(0) = 1`, so the regions number 1, 2, 4, 7, 11, and the closed form is 1 + n(n + 1)/2."),
     ("h3", "Solving what you found"),
     ("p", "For five different ways to find a recurrence, with more worked examples, read the [full guide to finding a recurrence relation](/how-to-find-a-recurrence-relation)."),
     ("p", "If your recurrence has the form a_n = r·a_(n−1) + d, or a_n = c₁·a_(n−1) + c₂·a_(n−2), enter the coefficients and starting values in the calculator above to get the closed form with the algebra shown."),
   ])]),
 "probability": dict(
   title="Discrete Probability Calculator – Bayes & Expected Value",
   h1="Discrete Probability Calculator: Bayes' Theorem & Expectation",
   desc="Free discrete probability calculator for conditional probability, Bayes' theorem and expected value with fully worked examples. Enter your values and solve now.",
   crumb="Probability Calculator",
   related=[("counting", "Permutations and combinations calculator", "counts the outcomes behind each probability"),
            ("set-theory", "Set theory calculator", "events are subsets of a sample space"),
            ("algorithms-complexity", "Big-O calculator", "randomized algorithms are analysed with expected values")]),
 "algebraic-structures": dict(
   title="Group Theory Calculator – Cayley Table & Group Checker",
   h1="Group Theory Calculator: Cayley Table & Group Checker",
   desc="Free abstract algebra calculator: use a Cayley table to check whether a set and operation form a group, monoid or semigroup. Step-by-step, instant results.",
   crumb="Group Theory Calculator",
   related=[("number-theory", "Number theory calculator", "modular arithmetic supplies many finite groups"),
            ("functions", "Functions calculator", "bijections and composition are the language of groups"),
            ("coding-theory", "Hamming code calculator", "error-correcting codes use finite algebraic structure"),
            ("matrices", "Matrix calculator", "invertible matrices form a group")]),
 "algorithms-complexity": dict(
   title="Big O Calculator – Algorithm Complexity & Sorting Traces",
   h1="Big O Calculator: Algorithm Complexity Analysis",
   desc="Free Big O calculator: compare algorithm growth rates and trace sorting and searching algorithms step by step to analyse time complexity. Try it free.",
   crumb="Big O Calculator",
   related=[("recurrence-relations", "Recurrence relation calculator", "solves the recurrences behind recursive running times"),
            ("graph-algorithms", "Graph algorithms calculator", "BFS, DFS and Dijkstra with their complexities"),
            ("counting", "Counting calculator", "n! and 2ⁿ growth in action"),
            ("trees", "Binary tree calculator", "search tree height determines O(log n) behaviour")]),
 "automata": dict(
   title="DFA & NFA Simulator – Finite Automata Calculator Online",
   h1="DFA & NFA Simulator: Finite Automata Calculator",
   desc="Free DFA and NFA simulator for finite automata: watch every state transition as your input string is processed step by step. Test your automaton online now.",
   crumb="DFA & NFA Simulator",
   related=[("boolean-algebra", "Boolean algebra calculator", "state transitions are Boolean functions"),
            ("logic-circuits", "Logic circuit calculator", "automata are implemented as sequential circuits"),
            ("graph-theory", "Graph theory calculator", "a state diagram is a labelled directed graph"),
            ("algorithms-complexity", "Big-O calculator", "regular-expression matching runs in linear time")]),
 "coding-theory": dict(
   title="Hamming Code Calculator – Error Detection & Correction",
   h1="Hamming Code Calculator: Error Detection & Correction",
   desc="Free coding theory calculator for Hamming distance, parity bits and Hamming(7,4) error-correcting codes with step-by-step working. Encode and decode now.",
   crumb="Hamming Code Calculator",
   related=[("logic-circuits", "Logic circuit calculator", "parity bits are computed with XOR gates"),
            ("number-theory", "Number theory calculator", "modular arithmetic underlies many codes"),
            ("algebraic-structures", "Group theory calculator", "linear codes are algebraic structures"),
            ("boolean-algebra", "Boolean algebra calculator", "parity is an XOR expression")]),
}

# ---- Tool pages that are not numbered modules in the sidebar ----------------------------------------------
EXTRA_TOOLS = {
 "transitive-closure-calculator": dict(
   icon="bi-diagram-3",
   title="Transitive Closure Calculator – Step-by-Step Warshall",
   h1="Transitive Closure Calculator: Step-by-Step with Warshall's Algorithm",
   desc="Free transitive closure calculator: enter a set and a relation to get the transitive, reflexive or symmetric closure with every step explained. Try it now.",
   crumb="Transitive Closure Calculator",
   related=[("relations", "Relations calculator", "tests reflexive, symmetric, antisymmetric and transitive properties"),
            ("graph-theory", "Graph theory calculator", "the closure answers reachability questions on a directed graph"),
            ("matrices", "Matrix calculator", "Warshall's algorithm works on a Boolean adjacency matrix"),
            ("graph-algorithms", "Graph algorithms calculator (BFS, DFS, Dijkstra)", "other ways to find which vertices can reach which")],
   sections=[
     dict(id="what-is", heading="What is the transitive closure of a relation?", blocks=[
       ("p", "A relation R is **transitive** if whenever it contains (a, b) and (b, c) it also contains (a, c). The **transitive closure** of R is the smallest transitive relation that contains R: you keep R's pairs and add only the shortcut pairs that transitivity forces."),
       ("p", "Think of R as arrows between elements. The transitive closure has an arrow from a to c exactly when you can get from a to c by following one or more arrows. That is why it answers “can A eventually reach B?” in graphs, ancestry trees and dependency lists."),
     ]),
     dict(id="warshall", heading="How to find it: Warshall's algorithm", blocks=[
       ("ol", ["List the pairs of R. These are all kept in the answer.",
               "Take the elements one at a time as an intermediate stop k. For every pair (i, k) and (k, j) already present, add (i, j) if it is missing.",
               "After every element has been used as a stop, no further pairs can be added. The list is the transitive closure."]),
       ("p", "Worked example. Let A = {1, 2, 3, 4} and R = {(1,2), (2,3), (3,4), (4,2)}. Using each element as the intermediate stop in turn:"),
       ("table", ["Stop k", "Pairs added", "Pairs in total"], [
         ["start", "none (R itself)", "4"],
         ["1", "none (nothing points to 1)", "4"],
         ["2", "(1,3), (4,3)", "6"],
         ["3", "(1,4), (2,4), (4,4)", "9"],
         ["4", "(2,2), (3,2), (3,3)", "12"]]),
       ("p", "The transitive closure has 12 pairs. The elements 2, 3 and 4 form a loop (2 → 3 → 4 → 2), so each of them reaches all of 2, 3 and 4, including itself, while 1 reaches everything but is reached by nothing. The calculator above is set to this example."),
     ]),
     dict(id="other-closures", heading="The other closures it computes", blocks=[
       ("ul", ["**Reflexive closure:** adds (a, a) for every element a of the set.",
               "**Symmetric closure:** adds the reverse (b, a) of every pair (a, b).",
               "**Reflexive + transitive closure:** the transitive closure with every (a, a) added. It means “reachable in zero or more steps”."]),
       ("p", "The set A matters: it decides which elements exist, and so which (a, a) pairs the reflexive closure must add."),
     ]),
     dict(id="vs-transitive", heading="Transitive closure versus a transitive relation", blocks=[
       ("p", "A relation either is transitive or is not; the closure is a new relation built from it. If R is already transitive, its transitive closure is R itself. If not, the closure is R plus the missing shortcut pairs. Taking the closure twice changes nothing."),
     ]),
     dict(id="uses", heading="Where the transitive closure is used", blocks=[
       ("ul", ["**Reachability in graphs:** which vertices can be reached from which, in networks and state machines.",
               "**Databases:** recursive queries such as “all managers above this employee” are transitive closures of a manager-of relation.",
               "**Dependency resolution:** build systems and package managers need every direct and indirect dependency of an item.",
               "**Permissions and inheritance:** a group of a group of a group inherits access, which is a closure over “member of”."]),
     ]),
     dict(id="mistakes", heading="Common mistakes", blocks=[
       ("ul", ["Stopping after one pass. New shortcut pairs can create further shortcuts, so repeat until nothing new appears (Warshall's algorithm handles this by its ordering).",
               "Forgetting loops. In a cycle every element reaches itself, so pairs such as (2,2) belong in the closure.",
               "Adding pairs that are not forced by a chain. The closure is the smallest transitive relation, nothing more.",
               "Mixing up transitive and reflexive-transitive closure: only the second adds (a, a) for elements that are not on a cycle."]),
     ]),
   ]),
 "predicate-logic-translator": dict(
   icon="bi-translate",
   title="Predicate Logic Translator – English to Logic Converter",
   h1="Predicate Logic Translator: English to Logic Converter",
   desc="Free predicate logic translator: type an English sentence and get its ∀ and ∃ formula, the predicates, a plain-English reading and the steps. Try it now.",
   crumb="Predicate Logic Translator",
   related=[("predicate-logic", "Predicate logic calculator", "evaluates quantified statements over a finite domain"),
            ("propositional-logic", "Logic calculator with truth tables", "for statements without quantifiers"),
            ("how-to-make-a-truth-table", "How to make a truth table", "the step-by-step method behind propositional logic"),
            ("set-theory", "Set theory calculator", "quantifier domains are sets")]),
}

# ---- Other indexable pages ---------------------------------------------------
PAGES = {
 "guides": dict(
   title="Discrete Math Guides – Truth Tables, Induction & More",
   h1="Discrete mathematics guides",
   desc="Step-by-step discrete mathematics guides with worked examples: truth tables, Boolean simplification, recurrence relations and induction, plus a free translator.",
   crumb="Guides"),
 "home": dict(
   title="Discrete Mathematics Calculators – Free, Step-by-Step",
   h1="Free Discrete Mathematics Calculators with Step-by-Step Solutions",
   desc="Free discrete mathematics calculators with step-by-step solutions: logic, sets, graphs, boolean algebra, number theory and automata. Start solving instantly.",
   crumb="Home"),
 "about": dict(
   title="About Discretiq – Free Discrete Math Tools & Guides",
   h1="About Discretiq",
   desc="About Discretiq: a free educational site with step-by-step discrete mathematics calculators, study guides and a glossary. See how it works and how it is funded.",
   crumb="About"),
 "contact": dict(
   title="Contact Discretiq – Report an Error or Ask a Question",
   h1="Contact us",
   desc="Contact Discretiq to report a calculation error, suggest a discrete mathematics topic, ask a privacy question or request deletion of your account data.",
   crumb="Contact"),
 "editorial-policy": dict(
   title="Editorial & Accuracy Policy – How Discretiq Is Checked",
   h1="Editorial and accuracy policy",
   desc="How Discretiq's discrete mathematics calculators and study guides are produced and checked, how we handle corrections, and the limits of an educational tool.",
   crumb="Editorial Policy"),
 "glossary": dict(
   title="Discrete Mathematics Glossary – 60 Key Terms Defined",
   h1="Discrete mathematics glossary",
   desc="A plain-language glossary of 60 discrete mathematics terms, from adjacency matrix to Venn diagram, each linked to a free calculator and study guide.",
   crumb="Glossary"),
 "solve": dict(
   title="Discrete Math Problem Solver – Step-by-Step Answers",
   h1="Discrete math problem solver with step-by-step solutions",
   desc="Type a discrete mathematics problem and get a verified step-by-step solution: transitive closure, gcd, truth tables, sets, counting, matrices and more.",
   crumb="Problem Solver"),
 "learning-path": dict(
   title="How to Learn Discrete Mathematics – A Step-by-Step Order",
   h1="How to learn discrete mathematics",
   desc="A suggested order for learning discrete mathematics in five stages, from logic and proofs to graphs and coding theory, with a free calculator for each topic.",
   crumb="Learning Path"),
 "privacy-policy": dict(
   title="Privacy Policy – How Discretiq Handles Data & Cookies",
   h1="Privacy Policy",
   desc="How Discretiq collects and uses data, which cookies and third-party advertising it uses, and how to opt out, access or delete your information.",
   crumb="Privacy Policy"),
 "terms-of-service": dict(
   title="Terms of Service – Using Discretiq's Free Math Tools",
   h1="Terms of Service",
   desc="The terms for using Discretiq's free discrete mathematics calculators, study guides and optional accounts, including acceptable use and disclaimers.",
   crumb="Terms of Service"),
}

from .articles import ARTICLES   # noqa: E402  (long-form guides)
for _k, _v in ARTICLES.items():
    _v.setdefault("parent", ("Guides", "/guides"))


# Calculator pages link to the guide that teaches the same topic (and vice versa), so readers and crawlers can move
# between "how do I do this?" and "do it for me" without leaving the topic.
_GUIDE_LINKS = {
    "number-theory": [("euclidean-algorithm-explained", "Euclidean algorithm explained", "the method behind the GCD steps, with worked examples"),
                      ("modular-arithmetic-explained", "Modular arithmetic explained", "congruences, inverses and last-digit tricks with examples")],
    "counting": [("permutations-vs-combinations", "Permutations vs combinations", "how to decide which formula a problem needs"),
                 ("pigeonhole-principle-examples", "Pigeonhole principle examples", "proving that some group must be crowded"),
                 ("inclusion-exclusion-principle-explained", "Inclusion–exclusion explained", "counting with overlaps, derangements and onto functions")],
    "graph-algorithms": [("dijkstras-algorithm-explained", "Dijkstra's algorithm explained", "a full worked table for the shortest-path trace"),
                         ("bfs-vs-dfs-explained", "BFS vs DFS explained", "both traversals traced on one graph"),
                         ("kruskal-vs-prim-minimum-spanning-tree", "Kruskal vs Prim", "two minimum spanning tree algorithms compared")],
    "algorithms-complexity": [("big-o-notation-explained", "Big O notation explained", "the definition, the simple rules and growth tables")],
    "propositional-logic": [("propositional-logic-explained", "Propositional logic explained", "connectives, equivalences and valid arguments")],
    "predicate-logic": [("propositional-logic-explained", "Propositional logic explained", "the foundation that predicate logic builds on")],
    "set-theory": [("inclusion-exclusion-principle-explained", "Inclusion–exclusion explained", "counting the size of a union of overlapping sets"),
                   ("set-theory-operations-explained", "Set theory operations explained", "every operation with one running example"),
                   ("discrete-math-formulas", "Discrete maths formulas", "set identities and counting formulas on one page")],
    "boolean-algebra": [("boolean-algebra-laws-explained", "Boolean algebra laws explained", "every law with worked simplifications")],
    "logic-circuits": [("boolean-algebra-laws-explained", "Boolean algebra laws explained", "the laws used to reduce a circuit's gates")],
    "graph-theory": [("graph-theory-for-beginners", "Graph theory for beginners", "degrees, trees, Euler and Hamiltonian paths explained")],
    "trees": [("graph-theory-for-beginners", "Graph theory for beginners", "where trees fit among graphs")],
    "relations": [("relations-and-functions-explained", "Relations and functions explained", "tests for every property with examples")],
    "functions": [("relations-and-functions-explained", "Relations and functions explained", "one-to-one, onto and bijective functions explained")],
}
for _tool, _links in _GUIDE_LINKS.items():
    _page = TOOLS.get(_tool) or EXTRA_TOOLS.get(_tool)
    for _link in _links:
        if _page and _link[0] not in [r[0] for r in _page["related"]]:
            _page["related"] = list(_page["related"]) + [_link]


def page_for(path):
    """Return (key, data, is_tool) for a request path, or (None, None, False).
    is_tool is True for pages that carry a calculator (WebApplication schema + FAQ)."""
    key = path.strip("/") or "home"
    if key in TOOLS:
        return key, TOOLS[key], True
    if key in EXTRA_TOOLS:
        return key, EXTRA_TOOLS[key], True
    if key in ARTICLES:
        return key, ARTICLES[key], False
    if key in PAGES:
        return key, PAGES[key], False
    return None, None, False
