"""
Additional long-form guides. Every number in a worked example is recomputed independently by
tests/test_new_articles_math.py. Same block types as content/articles.py, plus optional
`faqs` [(question, answer)] and `references` [text] which templates/article.html renders.
"""

REF_ROSEN = "Rosen, K. H. Discrete Mathematics and Its Applications. McGraw-Hill (standard undergraduate text)."
REF_CLRS = "Cormen, T., Leiserson, C., Rivest, R., Stein, C. Introduction to Algorithms. MIT Press."
REF_CONCRETE = "Graham, R., Knuth, D., Patashnik, O. Concrete Mathematics. Addison-Wesley."


def register(ARTICLES, date):
    base = dict(kind="article", published=date, updated=date)

    # ------------------------------------------------------------------ Euclidean algorithm
    ARTICLES["euclidean-algorithm-explained"] = dict(base,
      title="Euclidean Algorithm Explained – Find the GCD Step by Step",
      h1="The Euclidean Algorithm Explained (Find the GCD Step by Step)",
      desc="Learn the Euclidean algorithm with worked examples: find a GCD in a few divisions, get the LCM, and use the extended version to write gcd(a, b) = ax + by.",
      crumb="Euclidean Algorithm",
      intro=[
        "The Euclidean algorithm finds the greatest common divisor (GCD) of two integers using nothing but division with remainder. It is over two thousand years old, appears in Euclid's *Elements*, and is still the method computers use because it stays fast even for numbers with hundreds of digits.",
        "The whole method rests on one fact: **gcd(a, b) = gcd(b, a mod b)**. You keep replacing the pair with a smaller pair until the remainder is zero. The last non-zero remainder is the answer.",
      ],
      cta=("number-theory", "Check your GCD and LCM with the free number theory calculator"),
      related=[("number-theory", "Number theory calculator", "shows every division step, the extended Euclidean algorithm and modular inverses"),
               ("counting", "Counting calculator", "uses the same divisibility ideas when simplifying factorial quotients"),
               ("proofs", "Proof techniques guide", "includes the induction used to prove the algorithm correct"),
               ("permutations-vs-combinations", "Permutations vs combinations", "another core discrete maths topic with worked examples")],
      sections=[
        dict(id="why", heading="Why gcd(a, b) = gcd(b, a mod b)", blocks=[
          ("p", "Write a = qb + r, where r = a mod b. Any number that divides both a and b also divides a − qb, which is r. So every common divisor of a and b is a common divisor of b and r. The argument also runs backwards: a common divisor of b and r divides qb + r = a. The two pairs therefore have exactly the same common divisors, and so the same greatest one."),
          ("p", "Each step makes the remainder strictly smaller than the divisor, so the process must reach 0 after finitely many steps. At that point gcd(x, 0) = x."),
        ]),
        dict(id="steps", heading="The steps", blocks=[
          ("ol", ["Divide the larger number by the smaller and write a = q·b + r.",
                  "If r = 0, stop: the GCD is b.",
                  "Otherwise replace (a, b) with (b, r) and repeat.",
                  "The GCD is the last non-zero remainder, which is the divisor in the final line."]),
        ]),
        dict(id="example-1", heading="Example 1: gcd(252, 105)", blocks=[
          ("table", ["Step", "Division", "Remainder"], [
            ["1", "252 = 2 × 105 + 42", "42"],
            ["2", "105 = 2 × 42 + 21", "21"],
            ["3", "42 = 2 × 21 + 0", "0"]]),
          ("p", "The remainder reaches 0 on step 3, and the divisor on that line is 21, so **gcd(252, 105) = 21**."),
          ("p", "The least common multiple follows from gcd(a, b) × lcm(a, b) = |a × b|. Here lcm(252, 105) = 252 × 105 ÷ 21 = **1260**."),
        ]),
        dict(id="worst-case", heading="Example 2: the slowest case, gcd(89, 55)", blocks=[
          ("p", "Consecutive Fibonacci numbers are the worst case, because every quotient is 1 and the remainder shrinks as slowly as it can."),
          ("table", ["Step", "Division"], [
            ["1", "89 = 1 × 55 + 34"], ["2", "55 = 1 × 34 + 21"], ["3", "34 = 1 × 21 + 13"],
            ["4", "21 = 1 × 13 + 8"], ["5", "13 = 1 × 8 + 5"], ["6", "8 = 1 × 5 + 3"],
            ["7", "5 = 1 × 3 + 2"], ["8", "3 = 1 × 2 + 1"], ["9", "2 = 2 × 1 + 0"]]),
          ("p", "Nine divisions give **gcd(89, 55) = 1**, so the numbers are coprime. Lamé's theorem (1844) states that the number of division steps never exceeds five times the number of decimal digits of the smaller number, so the method needs only about log n steps."),
        ]),
        dict(id="extended", heading="The extended Euclidean algorithm", blocks=[
          ("p", "Bézout's identity says that for any integers a and b there are integers x and y with **ax + by = gcd(a, b)**. The extended algorithm finds them by working backwards through the division steps."),
          ("p", "Take a = 240 and b = 46. Forward:"),
          ("ol", ["240 = 5 × 46 + 10", "46 = 4 × 10 + 6", "10 = 1 × 6 + 4", "6 = 1 × 4 + 2", "4 = 2 × 2 + 0, so gcd = 2"]),
          ("p", "Now solve each line for its remainder and substitute upward:"),
          ("ol", ["2 = 6 − 1 × 4",
                  "4 = 10 − 1 × 6, so 2 = 6 − (10 − 6) = 2 × 6 − 10",
                  "6 = 46 − 4 × 10, so 2 = 2 × (46 − 4 × 10) − 10 = 2 × 46 − 9 × 10",
                  "10 = 240 − 5 × 46, so 2 = 2 × 46 − 9 × (240 − 5 × 46) = 47 × 46 − 9 × 240"]),
          ("p", "So **240 × (−9) + 46 × 47 = 2**. When gcd(a, m) = 1 this gives a modular inverse: since 3 × 4 = 12 ≡ 1 (mod 11), the inverse of 3 modulo 11 is 4."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Giving the final remainder (0) as the answer. The GCD is the last **non-zero** remainder.",
                  "Dividing the smaller number by the larger on the first step. It works, but wastes a line because the quotient is 0.",
                  "Forgetting the special cases: gcd(0, n) = n, and gcd(0, 0) is usually left undefined or taken as 0.",
                  "Mishandling negatives. gcd(−48, 18) = 6 because the GCD is always non-negative; run the algorithm on absolute values.",
                  "Factoring both numbers when they are large. Factoring is far slower than Euclid's method for big inputs."]),
        ]),
      ],
      faqs=[
        ("Is the Euclidean algorithm the same as finding the HCF?", "Yes. HCF (highest common factor) and GCD (greatest common divisor) are two names for the same number."),
        ("How do I find the LCM from the GCD?", "Use lcm(a, b) = |a × b| ÷ gcd(a, b). Divide first to keep the intermediate numbers small."),
        ("What if the GCD is 1?", "Then the numbers are coprime (relatively prime). In modular arithmetic this means a has an inverse modulo b."),
      ],
      references=["Euclid. Elements, Book VII, Propositions 1 and 2.", "Lamé, G. (1844). Note sur la limite du nombre des divisions dans la recherche du plus grand commun diviseur entre deux nombres entiers.", REF_ROSEN, REF_CONCRETE])

    # ------------------------------------------------------------------ permutations vs combinations
    ARTICLES["permutations-vs-combinations"] = dict(base,
      title="Permutations vs Combinations – Formulas and Examples",
      h1="Permutations vs Combinations: Formulas and Worked Examples",
      desc="Know when to use permutations and when to use combinations. Clear formulas, a one-question test, repetition cases and worked examples you can verify.",
      crumb="Permutations vs Combinations",
      intro=[
        "Permutations and combinations both count the ways to choose items from a set. The difference is a single question: **does the order of the chosen items matter?** If it does, count permutations. If it does not, count combinations.",
        "Most mistakes come from using the wrong one, so this guide starts with a quick test, then gives the formulas, the four variations involving repetition, and examples you can check yourself.",
      ],
      cta=("counting", "Check your answers with the free permutation and combination calculator"),
      related=[("counting", "Counting calculator", "computes n!, P(n, r) and C(n, r) with the working shown"),
               ("probability", "Probability calculator", "turns counts into probabilities such as lottery odds"),
               ("euclidean-algorithm-explained", "Euclidean algorithm guide", "another worked-example guide in discrete mathematics"),
               ("discrete-math-formulas", "Discrete maths formulas", "a cheat sheet that includes these counting formulas")],
      sections=[
        dict(id="test", heading="The one-question test", blocks=[
          ("p", "Imagine you have chosen items A, B and C. Now swap two of them. If the result counts as a **different** outcome, order matters (permutation). If it is the **same** outcome, order does not matter (combination)."),
          ("ul", ["Choosing a president, vice-president and treasurer: swapping roles changes the outcome, so permutation.",
                  "Choosing a committee of three: the same three people, so combination.",
                  "A three-digit PIN: 123 and 321 are different PINs, so permutation (with repetition allowed).",
                  "Dealing a five-card hand: the cards in your hand are a set, so combination."]),
        ]),
        dict(id="formulas", heading="The formulas", blocks=[
          ("p", "For choosing r items from n distinct items, without repetition:"),
          ("ul", ["**Permutations:** P(n, r) = n! ÷ (n − r)!",
                  "**Combinations:** C(n, r) = n! ÷ (r! × (n − r)!)",
                  "**Link between them:** P(n, r) = C(n, r) × r!. Each combination can be arranged in r! orders."]),
          ("p", "Remember 0! = 1, so C(n, 0) = C(n, n) = 1, and C(n, r) = C(n, n − r)."),
        ]),
        dict(id="example-1", heading="Example 1: P(10, 3) and C(10, 3)", blocks=[
          ("p", "P(10, 3) = 10 × 9 × 8 = **720**. Dividing by the 3! = 6 orderings of each group of three gives C(10, 3) = 720 ÷ 6 = **120**."),
        ]),
        dict(id="example-2", heading="Example 2: officers versus a committee", blocks=[
          ("p", "A club has 8 members."),
          ("table", ["Question", "Order matters?", "Count"], [
            ["Choose a president, vice-president and treasurer", "Yes", "P(8, 3) = 8 × 7 × 6 = 336"],
            ["Choose a committee of 3", "No", "C(8, 3) = 336 ÷ 6 = 56"]]),
          ("p", "The committee count is smaller by exactly the factor 3! = 6, because 6 different officer line-ups correspond to every committee."),
        ]),
        dict(id="repetition", heading="The four cases with and without repetition", blocks=[
          ("p", "Choose r = 2 items from n = 3 types (A, B, C):"),
          ("table", ["Order matters?", "Repeats allowed?", "Formula", "Count for n = 3, r = 2"], [
            ["Yes", "No", "P(n, r) = n!/(n − r)!", "6 (AB, AC, BA, BC, CA, CB)"],
            ["Yes", "Yes", "nʳ", "9"],
            ["No", "No", "C(n, r)", "3 (AB, AC, BC)"],
            ["No", "Yes", "C(n + r − 1, r)", "6 (AA, AB, AC, BB, BC, CC)"]]),
          ("p", "The last row is the 'ice-cream scoops' case: 2 scoops from 3 flavours, repeats allowed, order irrelevant, gives C(4, 2) = 6."),
        ]),
        dict(id="repeated-letters", heading="Arranging items that repeat: MISSISSIPPI", blocks=[
          ("p", "When some of the items are identical, divide out the orderings you cannot tell apart. MISSISSIPPI has 11 letters: M once, I four times, S four times, P twice. The number of distinct arrangements is 11! ÷ (1! × 4! × 4! × 2!) = **34,650**."),
        ]),
        dict(id="large", heading="Large counts in real life", blocks=[
          ("ul", ["A 6-from-49 lottery draw, where order does not matter: C(49, 6) = **13,983,816**.",
                  "A five-card poker hand from 52 cards: C(52, 5) = **2,598,960**."]),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Using P(n, r) when the order does not matter, which over-counts by a factor of r!.",
                  "Forgetting to divide by (n − r)! in the permutation formula, or by r! in the combination formula.",
                  "Treating 'at least' problems as a single combination. Split into cases or count the complement.",
                  "Ignoring repeated items, as in MISSISSIPPI.",
                  "Assuming repeats are impossible. Passwords and PINs usually allow them, so the count is nʳ."]),
        ]),
      ],
      faqs=[
        ("What is the easiest way to remember the difference?", "A permutation is an arrangement and a combination is a selection. Locks are really permutation locks; fruit salads are combinations."),
        ("Why is C(n, r) always smaller than or equal to P(n, r)?", "Because P(n, r) = C(n, r) × r! and r! ≥ 1."),
        ("What are nCr and nPr?", "They are other notations for C(n, r) and P(n, r), also written with n above r in brackets for combinations."),
      ],
      references=[REF_ROSEN, REF_CONCRETE])

    # ------------------------------------------------------------------ Dijkstra
    ARTICLES["dijkstras-algorithm-explained"] = dict(base,
      title="Dijkstra's Algorithm Explained – Step-by-Step Example",
      h1="Dijkstra's Algorithm Explained with a Step-by-Step Example",
      desc="See how Dijkstra's algorithm finds shortest paths: the idea, a full worked table, why negative weights break it, and its running time. Try your own graph.",
      crumb="Dijkstra's Algorithm",
      intro=[
        "Dijkstra's algorithm finds the shortest path from one starting vertex to every other vertex in a weighted graph, as long as no edge has a negative weight. It is the method behind many route planners and network routing protocols.",
        "The idea is greedy: always finalise the closest vertex you have not finished yet, then use it to look for shortcuts to its neighbours.",
      ],
      cta=("graph-algorithms", "Run Dijkstra's algorithm on your own graph"),
      related=[("graph-algorithms", "Graph algorithms calculator", "runs Dijkstra, Bellman–Ford, BFS, DFS, MST and more with a full trace"),
               ("graph-theory", "Graph theory calculator", "checks degrees, connectivity, Euler and Hamiltonian paths"),
               ("trees", "Trees calculator", "covers the spanning trees that Prim and Kruskal build"),
               ("big-o-notation-explained", "Big O notation guide", "explains the running-time language used below")],
      sections=[
        dict(id="idea", heading="How it works", blocks=[
          ("ol", ["Give the start vertex distance 0 and every other vertex distance ∞.",
                  "Pick the unfinished vertex with the smallest distance and mark it **finalised**.",
                  "For each edge from it to a neighbour, **relax** the edge: if (its distance + the weight) is smaller than the neighbour's current distance, update the neighbour.",
                  "Repeat steps 2 and 3 until every reachable vertex is finalised."]),
        ]),
        dict(id="example", heading="Worked example", blocks=[
          ("p", "Undirected graph with edges A–B 4, A–C 2, B–C 1, B–D 5, C–D 8, C–E 10, D–E 2, D–F 6, E–F 3. Start at A. Each row shows the distances after finalising the named vertex."),
          ("table", ["Finalised", "A", "B", "C", "D", "E", "F"], [
            ["A", "0", "4", "2", "∞", "∞", "∞"],
            ["C", "0", "3", "2", "10", "12", "∞"],
            ["B", "0", "3", "2", "8", "12", "∞"],
            ["D", "0", "3", "2", "8", "10", "14"],
            ["E", "0", "3", "2", "8", "10", "13"],
            ["F", "0", "3", "2", "8", "10", "13"]]),
          ("p", "Notice what happened. The direct edge A–B has weight 4, but after finalising C the route A → C → B costs 2 + 1 = 3, so B improves. Later F is first reached at 14 through D, and then improves to 13 through E."),
          ("p", "Following the parent links backwards gives the shortest route to F: **A → C → B → D → E → F, total 2 + 1 + 5 + 2 + 3 = 13**."),
        ]),
        dict(id="correct", heading="Why it is correct", blocks=[
          ("p", "When a vertex is finalised, its distance is the smallest of all unfinished vertices. Any other route to it must pass through some unfinished vertex that is already at least as far away, and adding more non-negative edges can only make the route longer. So no later discovery can improve it."),
        ]),
        dict(id="negative", heading="Why negative weights break it", blocks=[
          ("p", "That argument fails when an edge can reduce the total. Take directed edges A → B (2), A → C (3) and C → B (−2). Dijkstra finalises B at distance 2 before it ever examines C. But A → C → B costs 3 − 2 = 1, which is shorter. For graphs with negative weights use the Bellman–Ford algorithm instead."),
        ]),
        dict(id="cost", heading="Running time", blocks=[
          ("p", "With a binary heap as the priority queue, Dijkstra's algorithm runs in O((V + E) log V) time for V vertices and E edges. A plain array scan costs O(V²), which is fine for small dense graphs."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Finalising a vertex because it was discovered first, rather than because its distance is currently smallest.",
                  "Forgetting to update a neighbour whose distance improves later (as B and F did above).",
                  "Using the algorithm on a graph with a negative edge.",
                  "Reading the distance table but not recording parent vertices, so the actual path is lost.",
                  "Treating an undirected edge as one-way. Relax it from both ends."]),
        ]),
      ],
      faqs=[
        ("Does Dijkstra's algorithm work on directed graphs?", "Yes. Relax each edge only in its own direction."),
        ("What if some vertices are unreachable?", "They keep distance ∞ and are reported as unreachable."),
        ("Is Dijkstra the same as BFS?", "BFS finds shortest paths when every edge counts as 1. Dijkstra generalises that to different non-negative weights."),
      ],
      references=["Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. Numerische Mathematik 1, 269–271.", REF_CLRS, REF_ROSEN])

    # ------------------------------------------------------------------ Big O
    ARTICLES["big-o-notation-explained"] = dict(base,
      title="Big O Notation Explained – Simple Rules and Examples",
      h1="Big O Notation Explained: Simple Rules and Worked Examples",
      desc="Understand Big O notation with the formal definition, a short proof, five simple rules, a growth table and loop examples for finding an algorithm's complexity.",
      crumb="Big O Notation",
      intro=[
        "Big O notation describes how the running time or memory use of an algorithm grows as the input size n grows. It ignores machine speed and small details and keeps only the shape of the growth, so we can compare algorithms fairly.",
        "Saying an algorithm is O(n²) means that, for large enough inputs, its cost is at most a constant multiple of n².",
      ],
      cta=("algorithms-complexity", "Compare growth rates with the free algorithm complexity tool"),
      related=[("algorithms-complexity", "Algorithms and complexity calculator", "compares growth rates and traces sorting algorithms"),
               ("recurrence-relations", "Recurrence relations calculator", "solves the recurrences that describe divide-and-conquer algorithms"),
               ("dijkstras-algorithm-explained", "Dijkstra's algorithm guide", "an algorithm whose running time is stated in Big O"),
               ("proofs", "Proof techniques guide", "shows how to prove inequalities like the one below")],
      sections=[
        dict(id="definition", heading="The formal definition", blocks=[
          ("p", "f(n) = O(g(n)) means there are constants c > 0 and n₀ such that **f(n) ≤ c · g(n) for every n ≥ n₀**."),
          ("p", "Example: show 3n² + 5n + 2 = O(n²). For n ≥ 1 we have 5n ≤ 5n² and 2 ≤ 2n², so 3n² + 5n + 2 ≤ 3n² + 5n² + 2n² = 10n². Choosing c = 10 and n₀ = 1 satisfies the definition. (n₀ = 0 would not work, because at n = 0 the left side is 2 and the right side is 0. That is why n₀ matters.)"),
        ]),
        dict(id="rules", heading="Five simple rules", blocks=[
          ("ol", ["**Drop constants:** 5n and n are both O(n).",
                  "**Keep the fastest-growing term:** n² + 100n + 7 is O(n²).",
                  "**Add for steps done one after another:** an O(n) loop followed by an O(n²) loop is O(n²).",
                  "**Multiply for nested steps:** an O(n) loop inside an O(n) loop is O(n²).",
                  "**Halving the problem each step gives log n:** repeatedly dividing by 2 takes about log₂ n steps."]),
        ]),
        dict(id="growth", heading="How fast do they grow?", blocks=[
          ("table", ["n", "log₂ n", "n log₂ n", "n²", "2ⁿ"], [
            ["10", "3.3", "33", "100", "1,024"],
            ["100", "6.6", "664", "10,000", "≈ 1.27 × 10³⁰"],
            ["1,000", "10.0", "9,966", "1,000,000", "≈ 1.07 × 10³⁰¹"]]),
          ("p", "Going from n = 100 to n = 1,000 makes log n barely change, multiplies n² by 100, and makes 2ⁿ unusable. That is why the class of an algorithm matters more than the speed of the computer."),
        ]),
        dict(id="examples", heading="Reading complexity from code", blocks=[
          ("ul", ["**Single loop** over n items: O(n).",
                  "**Checking every pair** with the inner loop starting after the outer one: n(n − 1) ÷ 2 pairs. For n = 1,000 that is 499,500 pairs, which is O(n²).",
                  "**Binary search** halves the range each time. For 1,000,000 sorted items it needs at most ⌈log₂(1,000,001)⌉ = 20 comparisons, so O(log n).",
                  "**Merge sort** splits in half (log n levels) and does O(n) work per level, so O(n log n)."]),
        ]),
        dict(id="relatives", heading="Big O, Big Omega and Big Theta", blocks=[
          ("p", "O gives an **upper** bound, Ω (Omega) a **lower** bound, and Θ (Theta) a **tight** bound that is both. Saying binary search is O(n²) is technically true but useless. When people say 'Big O' informally they usually mean the tightest bound they can prove."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Thinking O(n) means exactly n steps. It means 'at most a constant times n, eventually'.",
                  "Assuming two nested loops are always O(n²). If the inner loop runs a fixed 10 times, the total is O(n).",
                  "Dropping a term that is not smaller, such as writing n + m as O(n) when m can be larger than n.",
                  "Comparing algorithms only at tiny inputs, where constants dominate."]),
        ]),
      ],
      faqs=[
        ("What is the Big O of an empty loop that runs n times?", "O(n): the loop control still runs n times."),
        ("Is O(2n) different from O(n)?", "No. Constant factors are dropped, so both are O(n)."),
        ("Does Big O describe worst case only?", "No. It is an upper bound on a function, which can be the worst case, average case or any other cost function. State which case you mean."),
      ],
      references=[REF_CLRS, REF_ROSEN, "Knuth, D. E. (1976). Big Omicron and big Omega and big Theta. ACM SIGACT News 8(2), 18–24."])

    # ------------------------------------------------------------------ Propositional logic
    ARTICLES["propositional-logic-explained"] = dict(base,
      title="Propositional Logic Explained – Connectives and Rules",
      h1="Propositional Logic Explained: Connectives, Equivalences and Inference",
      desc="A clear introduction to propositional logic: the five connectives, converse and contrapositive, De Morgan's laws, and valid versus invalid arguments.",
      crumb="Propositional Logic",
      intro=[
        "Propositional logic studies statements that are either true or false and the ways of combining them. It is the foundation of mathematical proof, digital circuits and programming conditions.",
        "This guide covers the vocabulary, the connectives, the equivalences you will use most, and how to tell a valid argument from a fallacy.",
      ],
      cta=("propositional-logic", "Test your own formulas with the free propositional logic calculator"),
      related=[("propositional-logic", "Propositional logic calculator", "builds truth tables and classifies formulas"),
               ("how-to-make-a-truth-table", "How to make a truth table", "the step-by-step method used throughout this guide"),
               ("predicate-logic", "Predicate logic calculator", "extends these ideas with ∀ and ∃"),
               ("how-to-simplify-boolean-expressions", "Simplifying Boolean expressions", "applies the same laws to circuits")],
      sections=[
        dict(id="statements", heading="Statements and connectives", blocks=[
          ("p", "A **proposition** is a sentence that is definitely true or definitely false, such as '7 is prime'. Questions and commands are not propositions. Letters such as P and Q stand for propositions, and **connectives** build new ones."),
          ("table", ["Connective", "Symbol", "Read as", "True when"], [
            ["Negation", "¬P", "not P", "P is false"],
            ["Conjunction", "P ∧ Q", "P and Q", "both are true"],
            ["Disjunction", "P ∨ Q", "P or Q", "at least one is true"],
            ["Implication", "P → Q", "if P then Q", "not (P true and Q false)"],
            ["Biconditional", "P ↔ Q", "P if and only if Q", "P and Q have the same value"]]),
          ("p", "The implication is the one that surprises people: P → Q is true whenever P is false. 'If the moon is cheese, then 2 + 2 = 5' is a true implication in logic, because its condition is false."),
        ]),
        dict(id="variants", heading="Converse, inverse and contrapositive", blocks=[
          ("p", "Start from 'If it rains, the ground is wet' (P → Q). Its relatives are:"),
          ("ul", ["**Converse:** Q → P, 'if the ground is wet, it rained'.",
                  "**Inverse:** ¬P → ¬Q, 'if it does not rain, the ground is not wet'.",
                  "**Contrapositive:** ¬Q → ¬P, 'if the ground is not wet, it did not rain'."]),
          ("table", ["P", "Q", "P → Q", "Q → P", "¬P → ¬Q", "¬Q → ¬P"], [
            ["T", "T", "T", "T", "T", "T"],
            ["T", "F", "F", "T", "T", "F"],
            ["F", "T", "T", "F", "F", "T"],
            ["F", "F", "T", "T", "T", "T"]]),
          ("p", "The columns for P → Q and ¬Q → ¬P match, so **an implication is equivalent to its contrapositive**. The converse and inverse match each other, but not the original. A wet ground does not prove it rained: a sprinkler could have been running."),
        ]),
        dict(id="laws", heading="Equivalences worth memorising", blocks=[
          ("ul", ["**De Morgan:** ¬(P ∧ Q) ≡ ¬P ∨ ¬Q and ¬(P ∨ Q) ≡ ¬P ∧ ¬Q.",
                  "**Implication as disjunction:** P → Q ≡ ¬P ∨ Q.",
                  "**Double negation:** ¬¬P ≡ P.",
                  "**Biconditional:** P ↔ Q ≡ (P → Q) ∧ (Q → P).",
                  "**Absorption:** P ∧ (P ∨ Q) ≡ P."]),
          ("p", "Two formulas are logically equivalent when their truth tables have identical final columns."),
        ]),
        dict(id="types", heading="Tautologies, contradictions and contingencies", blocks=[
          ("ul", ["A **tautology** is true in every row, such as P ∨ ¬P.",
                  "A **contradiction** is false in every row, such as P ∧ ¬P.",
                  "A **contingency** is true in some rows and false in others, such as P → Q."]),
        ]),
        dict(id="inference", heading="Valid arguments and common fallacies", blocks=[
          ("p", "An argument form is valid when its premises together imply the conclusion in every row. Checking this means testing whether the combined implication is a tautology."),
          ("table", ["Argument form", "Formula", "Result"], [
            ["Modus ponens: P → Q, P, therefore Q", "((P → Q) ∧ P) → Q", "Tautology (valid)"],
            ["Modus tollens: P → Q, ¬Q, therefore ¬P", "((P → Q) ∧ ¬Q) → ¬P", "Tautology (valid)"],
            ["Affirming the consequent: P → Q, Q, therefore P", "((P → Q) ∧ Q) → P", "Not a tautology (fallacy)"]]),
          ("p", "Affirming the consequent fails in the row where P is false and Q is true: both premises are true but the conclusion is false."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Reading 'or' as exclusive. In logic P ∨ Q is true when both are true.",
                  "Treating P → Q as meaning the same as Q → P.",
                  "Thinking an implication with a false condition is false. It is vacuously true.",
                  "Distributing a negation without flipping ∧ and ∨ (De Morgan).",
                  "Dropping brackets. In P ∨ Q ∧ R, ∧ binds tighter, so brackets are safer."]),
        ]),
      ],
      faqs=[
        ("What is the difference between propositional and predicate logic?", "Propositional logic treats whole statements as atoms. Predicate logic looks inside statements and adds variables and the quantifiers ∀ (for all) and ∃ (there exists)."),
        ("How many rows does a truth table have?", "2ⁿ rows for n variables, so 8 rows for three variables."),
        ("Is P → Q the same as ¬P ∨ Q?", "Yes. They have identical truth tables, which is a standard way to remove implications from a formula."),
      ],
      references=[REF_ROSEN, "Enderton, H. B. A Mathematical Introduction to Logic. Academic Press."])

    # ------------------------------------------------------------------ formulas
    ARTICLES["discrete-math-formulas"] = dict(base,
      title="Discrete Math Formulas – Cheat Sheet with Examples",
      h1="Discrete Mathematics Formulas: A Cheat Sheet with Examples",
      desc="A practical cheat sheet of discrete mathematics formulas for logic, sets, counting, sums, number theory, graphs and functions, each with a numeric example.",
      crumb="Discrete Math Formulas",
      intro=[
        "This page collects the formulas students need most in a first discrete mathematics course, grouped by topic, each with a small numeric example so you can see it work. Memorising a formula helps less than knowing when it applies, so each group notes the condition to check.",
      ],
      cta=("learning-path", "Follow the learning path through every topic in order"),
      related=[("counting", "Counting calculator", "evaluates factorials, permutations and combinations"),
               ("number-theory", "Number theory calculator", "gcd, lcm, modular inverses and totients"),
               ("graph-theory", "Graph theory calculator", "degree sequences, connectivity and Euler paths"),
               ("permutations-vs-combinations", "Permutations vs combinations", "when to use each counting formula")],
      sections=[
        dict(id="logic", heading="Logic", blocks=[
          ("table", ["Law", "Formula"], [
            ["De Morgan", "¬(P ∧ Q) ≡ ¬P ∨ ¬Q;  ¬(P ∨ Q) ≡ ¬P ∧ ¬Q"],
            ["Implication", "P → Q ≡ ¬P ∨ Q ≡ ¬Q → ¬P (contrapositive)"],
            ["Biconditional", "P ↔ Q ≡ (P → Q) ∧ (Q → P)"],
            ["Rows in a truth table", "2ⁿ for n variables"]]),
        ]),
        dict(id="sets", heading="Sets", blocks=[
          ("table", ["Idea", "Formula", "Example"], [
            ["Inclusion–exclusion", "|A ∪ B| = |A| + |B| − |A ∩ B|", "30 + 20 − 8 = 42"],
            ["Subsets of an n-set", "2ⁿ", "5 elements: 32 subsets"],
            ["Cartesian product size", "|A × B| = |A| · |B|", "3 · 4 = 12"],
            ["De Morgan for sets", "(A ∪ B)ᶜ = Aᶜ ∩ Bᶜ", ""]]),
        ]),
        dict(id="counting", heading="Counting", blocks=[
          ("table", ["Idea", "Formula", "Example"], [
            ["Permutations", "P(n, r) = n!/(n − r)!", "P(10, 3) = 720"],
            ["Combinations", "C(n, r) = n!/(r!(n − r)!)", "C(10, 3) = 120"],
            ["With repetition, order matters", "nʳ", "3² = 9"],
            ["With repetition, order ignored", "C(n + r − 1, r)", "C(4, 2) = 6"],
            ["Symmetry", "C(n, r) = C(n, n − r)", ""],
            ["Row sum of Pascal's triangle", "Σ C(n, k) = 2ⁿ", "n = 5: 32"]]),
        ]),
        dict(id="sums", heading="Sums and sequences", blocks=[
          ("table", ["Idea", "Formula", "Example"], [
            ["Sum of 1 to n", "n(n + 1)/2", "n = 100: 5,050"],
            ["Geometric sum", "Σ rⁱ (i = 0..n) = (rⁿ⁺¹ − 1)/(r − 1)", "r = 2, n = 9: 1,023"],
            ["Sum of first n odd numbers", "n²", ""]]),
        ]),
        dict(id="number-theory", heading="Number theory", blocks=[
          ("table", ["Idea", "Formula", "Example"], [
            ["GCD and LCM", "gcd(a, b) · lcm(a, b) = |ab|", "gcd(252, 105) = 21, lcm = 1,260"],
            ["Euclid", "gcd(a, b) = gcd(b, a mod b)", ""],
            ["Totient of a prime power", "φ(pᵏ) = pᵏ − pᵏ⁻¹", "φ(49) = 42"],
            ["Fermat's little theorem", "aᵖ⁻¹ ≡ 1 (mod p), p prime, p ∤ a", "3⁶ ≡ 1 (mod 7)"]]),
        ]),
        dict(id="graphs", heading="Graphs and trees", blocks=[
          ("table", ["Idea", "Formula", "Example"], [
            ["Handshaking lemma", "Σ deg(v) = 2|E|", ""],
            ["Edges in complete graph Kₙ", "n(n − 1)/2", "K₆: 15"],
            ["Edges in a tree", "|V| − 1", ""],
            ["Euler's formula (connected planar graph)", "V − E + F = 2", ""]]),
        ]),
        dict(id="relations", heading="Relations and functions", blocks=[
          ("table", ["Idea", "Formula", "Example"], [
            ["Relations on an n-set", "2^(n²)", "n = 3: 2⁹ = 512"],
            ["Functions from m to n elements", "nᵐ", "4 → 3: 81"],
            ["One-to-one functions from m to n elements", "P(n, m)", "3 → 5: 60"]]),
        ]),
        dict(id="use", heading="Using the formulas safely", blocks=[
          ("ul", ["Check the conditions first: Fermat's theorem needs a prime modulus, Euler's formula needs a connected planar graph.",
                  "Substitute a tiny case to test your formula before trusting it with big numbers.",
                  "Use a calculator to check the final value, but write the working yourself."]),
        ]),
      ],
      faqs=[
        ("Which formulas matter most for exams?", "Counting formulas, logical equivalences, the gcd and Euclid facts, the handshaking lemma and sum formulas appear most often in introductory courses."),
        ("Are these formulas the same in every textbook?", "The mathematics is, but notation varies, for example nCr versus C(n, r)."),
      ],
      references=[REF_ROSEN, REF_CONCRETE])


def register_part2(ARTICLES, date):
    base = dict(kind="article", published=date, updated=date)

    # ------------------------------------------------------------------ Boolean algebra laws
    ARTICLES["boolean-algebra-laws-explained"] = dict(base,
      title="Boolean Algebra Laws Explained – Rules and Examples",
      h1="Boolean Algebra Laws Explained: Every Rule with Worked Examples",
      desc="Learn the Boolean algebra laws: identity, complement, distributive, absorption and De Morgan, with step-by-step simplifications you can check on a calculator.",
      crumb="Boolean Algebra Laws",
      intro=[
        "Boolean algebra is the algebra of two values, 0 and 1 (false and true). Its laws let you rewrite a logic expression into a simpler one that behaves identically, which means fewer gates in a circuit and fewer conditions in a program.",
        "Here + means OR, a dot or plain juxtaposition means AND, and a prime (A') means NOT. Every law below can be checked by building a truth table, and every simplification in this guide has been verified that way.",
      ],
      cta=("boolean-algebra", "Simplify your own expression with the free Boolean algebra calculator"),
      related=[("boolean-algebra", "Boolean algebra calculator", "simplifies expressions and builds Karnaugh maps"),
               ("how-to-simplify-boolean-expressions", "How to simplify Boolean expressions", "a step-by-step method that uses these laws"),
               ("logic-circuits", "Logic circuits calculator", "turns simplified expressions into gate diagrams"),
               ("propositional-logic-explained", "Propositional logic explained", "the same laws written with ∧, ∨ and ¬")],
      sections=[
        dict(id="laws", heading="The laws at a glance", blocks=[
          ("p", "Each law comes in two forms. Swapping + with ·, and 0 with 1, turns one form into the other. This is the **duality principle**: if an identity is true, its dual is also true."),
          ("table", ["Law", "OR form", "AND form"], [
            ["Identity", "A + 0 = A", "A · 1 = A"],
            ["Null (domination)", "A + 1 = 1", "A · 0 = 0"],
            ["Idempotent", "A + A = A", "A · A = A"],
            ["Complement", "A + A' = 1", "A · A' = 0"],
            ["Commutative", "A + B = B + A", "A · B = B · A"],
            ["Associative", "(A + B) + C = A + (B + C)", "(A · B) · C = A · (B · C)"],
            ["Distributive", "A + (B · C) = (A + B) · (A + C)", "A · (B + C) = A · B + A · C"],
            ["Absorption", "A + A · B = A", "A · (A + B) = A"],
            ["De Morgan", "(A · B)' = A' + B'", "(A + B)' = A' · B'"]]),
          ("p", "Double negation, (A')' = A, completes the set. Notice that the OR-form distributive law, A + BC = (A + B)(A + C), has no counterpart in ordinary arithmetic. It is a common source of mistakes."),
        ]),
        dict(id="proof", heading="Proving a law with a truth table", blocks=[
          ("p", "With two variables there are only four rows, so any claimed identity can be tested exhaustively. To check De Morgan's law (A · B)' = A' + B', evaluate both sides for every combination:"),
          ("table", ["A", "B", "(A · B)'", "A' + B'"], [
            ["0", "0", "1", "1"], ["0", "1", "1", "1"], ["1", "0", "1", "1"], ["1", "1", "0", "0"]]),
          ("p", "The last two columns match in every row, so the law holds. The same method disproves a wrong rule in seconds."),
        ]),
        dict(id="example-1", heading="Example 1: A + A'B = A + B", blocks=[
          ("ol", ["A + A'B = (A + A') · (A + B)   (distributive law)",
                  "= 1 · (A + B)   (complement law)",
                  "= A + B   (identity law)"]),
          ("p", "This is one of the most useful shortcuts: if a term is ORed with a variable's own complement attached to something else, the complement can be dropped."),
        ]),
        dict(id="example-2", heading="Example 2: A'B + AB + AB' = A + B", blocks=[
          ("ol", ["A'B + AB = B(A' + A)   (factor out B)",
                  "= B · 1 = B   (complement and identity laws)",
                  "So the expression becomes B + AB'.",
                  "B + AB' = B + A   (Example 1 with the roles of A and B swapped)"]),
          ("p", "The result A + B uses a single OR gate instead of three AND terms, and its truth table matches the original in all four rows."),
        ]),
        dict(id="consensus", heading="The consensus theorem", blocks=[
          ("p", "AB + A'C + BC = AB + A'C. The term BC is redundant: whenever it would be 1, either AB or A'C is already 1, because A is either 1 or 0. Spotting a consensus term can remove a whole gate from a circuit."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Distributing a NOT without flipping the operator: (A + B)' is A'B', not A' + B'.",
                  "Treating A + A = 2A. In Boolean algebra A + A = A, because there is no value larger than 1.",
                  "Forgetting that AND binds tighter than OR, so A + BC means A + (BC), not (A + B)C.",
                  "Cancelling like in arithmetic: AB = AC does not imply B = C.",
                  "Stopping too early. Check whether the result still contains a term that absorption or consensus can remove."]),
        ]),
      ],
      faqs=[
        ("What is the duality principle?", "Swap every OR with AND and every 0 with 1 in a true identity and the result is also a true identity. It halves the number of laws you need to memorise."),
        ("How do I know an expression is fully simplified?", "No law can reduce it further. For up to four variables a Karnaugh map or the Quine–McCluskey method gives a guaranteed minimal sum of products."),
        ("Are Boolean algebra laws the same as logic equivalences?", "Yes. De Morgan's laws, absorption and distribution are identical in propositional logic, where the symbols are ∨, ∧ and ¬."),
      ],
      references=["Boole, G. (1854). An Investigation of the Laws of Thought.", "Mano, M. M. and Ciletti, M. D. Digital Design. Pearson.", REF_ROSEN])

    # ------------------------------------------------------------------ Graph theory for beginners
    ARTICLES["graph-theory-for-beginners"] = dict(base,
      title="Graph Theory for Beginners – Core Concepts Explained",
      h1="Graph Theory for Beginners: Core Concepts with Worked Examples",
      desc="Start graph theory with clear definitions: vertices, edges, degree, the handshaking lemma, paths, trees, and Euler and Hamiltonian paths, with checked examples.",
      crumb="Graph Theory for Beginners",
      intro=[
        "A graph is a set of points called vertices joined by lines called edges. That simple structure models road maps, computer networks, friendships, scheduling conflicts and the links between web pages.",
        "This guide builds the vocabulary in order, then uses one small graph to show how the main results are applied.",
      ],
      cta=("graph-theory", "Analyse your own graph with the free graph theory calculator"),
      related=[("graph-theory", "Graph theory calculator", "degrees, connectivity, bipartite checks and Euler paths"),
               ("graph-algorithms", "Graph algorithms calculator", "BFS, DFS, Dijkstra and minimum spanning trees"),
               ("dijkstras-algorithm-explained", "Dijkstra's algorithm explained", "shortest paths in a weighted graph"),
               ("trees", "Trees calculator", "spanning trees and tree properties")],
      sections=[
        dict(id="basics", heading="Vertices, edges and degree", blocks=[
          ("ul", ["A graph G = (V, E) has a vertex set V and an edge set E. In a simple graph there are no loops and no repeated edges.",
                  "Two vertices joined by an edge are **adjacent**.",
                  "The **degree** of a vertex is the number of edges that touch it.",
                  "In a **directed** graph each edge has a direction, and a vertex has separate in-degree and out-degree.",
                  "In a **weighted** graph each edge carries a number, such as a distance or a cost."]),
        ]),
        dict(id="handshake", heading="The handshaking lemma", blocks=[
          ("p", "Adding up all the degrees counts every edge twice, once at each end. So **the sum of the degrees equals 2 × the number of edges**. A consequence: the number of odd-degree vertices is always even."),
          ("p", "Take the graph with vertices A, B, C, D, E and edges AB, AC, BC, BD, CD, DE. The degrees are A = 2, B = 3, C = 3, D = 3, E = 1. Their sum is 12, and the graph has 6 edges, so 12 = 2 × 6. The four odd-degree vertices (B, C, D, E) are an even number, as the lemma requires."),
        ]),
        dict(id="paths", heading="Walks, paths, cycles and connectivity", blocks=[
          ("ul", ["A **walk** is a sequence of vertices where consecutive ones are adjacent.",
                  "A **path** is a walk that never repeats a vertex.",
                  "A **cycle** is a path that returns to its starting vertex.",
                  "A graph is **connected** if there is a path between every pair of vertices."]),
        ]),
        dict(id="special", heading="Special graphs and counting formulas", blocks=[
          ("table", ["Graph", "Meaning", "Edges"], [
            ["Complete graph Kₙ", "every pair of vertices is adjacent", "n(n − 1)/2, so K₅ has 10"],
            ["Tree", "connected, no cycles", "n − 1, so a tree on 7 vertices has 6"],
            ["Cycle Cₙ", "a single closed loop of n vertices", "n"],
            ["Bipartite graph", "vertices split into two groups, every edge joins different groups", "at most (n/2)² when balanced"]]),
          ("p", "A graph is bipartite exactly when it has no odd cycle. The square A–B–C–D–A is bipartite: put A and C in one group, B and D in the other."),
        ]),
        dict(id="euler", heading="Euler paths and circuits", blocks=[
          ("p", "An **Euler circuit** uses every edge exactly once and returns to the start. An **Euler path** uses every edge exactly once but may end elsewhere. The test is about degrees:"),
          ("ul", ["A connected graph has an Euler circuit if and only if **every** vertex has even degree.",
                  "It has an Euler path (but no circuit) if and only if **exactly two** vertices have odd degree."]),
          ("p", "The square A–B–C–D–A has all degrees equal to 2, so it has an Euler circuit, for example A → D → C → B → A. Our five-vertex graph above has four odd-degree vertices, so it has **no** Euler path at all. This is the same reasoning Euler used in 1736 to show that the Königsberg bridges cannot be crossed once each."),
        ]),
        dict(id="hamilton", heading="Hamiltonian paths", blocks=[
          ("p", "A **Hamiltonian path** visits every vertex exactly once. Unlike the Euler case there is no simple degree test, and finding one is computationally hard in general. In our five-vertex graph, A → B → C → D → E is a Hamiltonian path (each consecutive pair is an edge). There is no Hamiltonian **cycle**, because E has degree 1: a cycle would need to enter and leave E through two different edges."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Confusing Euler (edges once) with Hamiltonian (vertices once).",
                  "Forgetting that the Euler degree test also requires the graph to be connected.",
                  "Counting a loop as degree 1. A loop adds 2 to a vertex's degree.",
                  "Assuming a graph with n − 1 edges is a tree. It must also be connected.",
                  "Mixing up a walk and a path. Walks may repeat vertices."]),
        ]),
      ],
      faqs=[
        ("What is the difference between a graph and a tree?", "A tree is a connected graph with no cycles. Every tree on n vertices has exactly n − 1 edges."),
        ("Can a graph have an odd number of odd-degree vertices?", "No. By the handshaking lemma the number of odd-degree vertices is always even."),
        ("Where is graph theory used?", "Routing and navigation, network design, scheduling, social network analysis, circuit layout and recommendation systems."),
      ],
      references=["Euler, L. (1736). Solutio problematis ad geometriam situs pertinentis (the Königsberg bridges).", "Diestel, R. Graph Theory. Springer.", REF_ROSEN])

    # ------------------------------------------------------------------ Relations and functions
    ARTICLES["relations-and-functions-explained"] = dict(base,
      title="Relations and Functions Explained – Properties, Examples",
      h1="Relations and Functions Explained: Properties, Types and Examples",
      desc="Understand relations and functions: reflexive, symmetric and transitive tests, equivalence classes, partial orders, and one-to-one, onto and bijective maps.",
      crumb="Relations and Functions",
      intro=[
        "A relation describes how elements of sets are connected, such as 'is less than', 'divides' or 'is a friend of'. A function is a special relation in which every input is connected to exactly one output.",
        "Most exam questions ask you to decide which properties a given relation or function has. This guide gives a clear test for each property and checks it on small examples.",
      ],
      cta=("relations", "Test the properties of your own relation with the free relations calculator"),
      related=[("relations", "Relations calculator", "checks every property and builds equivalence classes"),
               ("functions", "Functions calculator", "tests one-to-one, onto and composition"),
               ("transitive-closure-calculator", "Transitive closure calculator", "adds the pairs needed to make a relation transitive"),
               ("counting", "Counting calculator", "counts functions and injections")],
      sections=[
        dict(id="relations", heading="What a relation is", blocks=[
          ("p", "A relation R from a set A to a set B is a set of ordered pairs (a, b) with a in A and b in B. A relation on A is a subset of A × A. If A has n elements there are n² possible pairs, so there are **2^(n²)** different relations on A. For n = 3 that is 2⁹ = 512."),
        ]),
        dict(id="properties", heading="The four properties and how to test them", blocks=[
          ("table", ["Property", "Test", "Fails when"], [
            ["Reflexive", "(a, a) is in R for every a", "some (a, a) is missing"],
            ["Symmetric", "if (a, b) is in R then (b, a) is in R", "(a, b) is there but (b, a) is not"],
            ["Antisymmetric", "if (a, b) and (b, a) are in R then a = b", "two different elements point at each other"],
            ["Transitive", "if (a, b) and (b, c) are in R then (a, c) is in R", "a chain a → b → c has no shortcut a → c"]]),
          ("p", "Antisymmetric is not the opposite of symmetric. A relation can be both (the equality relation) or neither."),
        ]),
        dict(id="example-1", heading="Example 1: a relation that fails most tests", blocks=[
          ("p", "On {1, 2, 3} let R = {(1, 2), (2, 3)}."),
          ("ul", ["Not reflexive: (1, 1) is missing.",
                  "Not symmetric: (1, 2) is present but (2, 1) is not.",
                  "Antisymmetric: no pair of different elements point at each other.",
                  "Not transitive: (1, 2) and (2, 3) are present, but (1, 3) is not."]),
          ("p", "Adding (1, 3) produces the **transitive closure**, the smallest transitive relation that contains R."),
        ]),
        dict(id="equivalence", heading="Equivalence relations and classes", blocks=[
          ("p", "A relation that is reflexive, symmetric and transitive is an **equivalence relation**. It splits the set into **equivalence classes**: groups of elements that are all related to each other."),
          ("p", "Example: on {1, 2, 3} let R = {(1,1), (2,2), (3,3), (1,2), (2,1)}. It is reflexive, symmetric and transitive, so it is an equivalence relation with classes {1, 2} and {3}."),
          ("p", "A larger example is congruence modulo 3 on {1, 2, 3, 4, 5, 6}, where a ~ b means 3 divides a − b. The classes are {1, 4}, {2, 5} and {3, 6}. There are three classes of two elements, so the relation has 3 × 2 × 2 = 12 pairs."),
        ]),
        dict(id="order", heading="Partial orders", blocks=[
          ("p", "A relation that is reflexive, **antisymmetric** and transitive is a **partial order**. 'Divides' on {1, 2, 3, 4, 6} is one: every number divides itself, a | b and b | a force a = b, and a | b with b | c gives a | c. It is 'partial' because some pairs, such as 2 and 3, are not comparable."),
        ]),
        dict(id="functions", heading="Functions and their types", blocks=[
          ("p", "A function f from A to B assigns each element of A exactly one element of B. There are n^m functions from an m-element set to an n-element set, so 2³ = 8 functions from a 3-element set to a 2-element set."),
          ("table", ["Type", "Meaning", "Example"], [
            ["One-to-one (injective)", "different inputs give different outputs", "f(x) = 2x on the integers"],
            ["Onto (surjective)", "every element of the codomain is hit", "f(x) = x + 1 on the integers"],
            ["Bijective", "both one-to-one and onto", "f(x) = x + 1 on the integers"],
            ["Neither", "repeats an output and misses another", "f(x) = x² on the integers"]]),
          ("p", "f(x) = 2x is one-to-one but not onto, because odd integers are never produced. f(x) = x² is not one-to-one, since f(2) = f(−2) = 4."),
          ("p", "Counting: the number of one-to-one functions from an m-element set to an n-element set is P(n, m). From a 2-element set to a 3-element set that is 3 × 2 = 6. The number of onto functions from a 3-element set to a 2-element set is 2³ − 2 = 6, because we remove the 2 constant functions."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Treating antisymmetric as 'not symmetric'. They are different conditions.",
                  "Forgetting reflexivity needs **every** (a, a), not just some.",
                  "Calling a relation a function when one input has two outputs.",
                  "Deciding injective or surjective without naming the domain and codomain. f(x) = x² is onto the non-negative reals but not onto all reals.",
                  "Checking transitivity only for obvious chains and missing one."]),
        ]),
      ],
      faqs=[
        ("Is every function a relation?", "Yes. A function is a relation in which each input appears in exactly one pair."),
        ("What makes a relation an equivalence relation?", "It must be reflexive, symmetric and transitive. Then it partitions the set into equivalence classes."),
        ("What is the inverse of a function?", "A function has an inverse exactly when it is bijective; the inverse swaps inputs and outputs."),
      ],
      references=[REF_ROSEN, "Halmos, P. R. Naive Set Theory. Springer."])

    # ------------------------------------------------------------------ Set theory operations
    ARTICLES["set-theory-operations-explained"] = dict(base,
      title="Set Theory Operations Explained – Formulas and Examples",
      h1="Set Theory Operations Explained: Union, Intersection and More",
      desc="Learn the set operations: union, intersection, difference, complement, power sets and Cartesian products, with inclusion–exclusion formulas and worked examples.",
      crumb="Set Theory Operations",
      intro=[
        "A set is an unordered collection of distinct objects. Set theory gives a precise language for grouping things and counting how groups overlap, and it underlies functions, relations, probability and databases.",
        "This guide covers every standard operation with one running example, then shows the counting formulas that answer overlap questions.",
      ],
      cta=("set-theory", "Compute set operations with the free set theory calculator"),
      related=[("set-theory", "Set theory calculator", "union, intersection, power set and Cartesian product with steps"),
               ("permutations-vs-combinations", "Permutations vs combinations", "counting subsets of a given size"),
               ("discrete-math-formulas", "Discrete maths formulas", "set identities on a single cheat sheet"),
               ("relations-and-functions-explained", "Relations and functions explained", "built on Cartesian products of sets")],
      sections=[
        dict(id="operations", heading="The main operations", blocks=[
          ("p", "Let A = {1, 2, 3, 4} and B = {3, 4, 5}."),
          ("table", ["Operation", "Symbol", "Meaning", "Result"], [
            ["Union", "A ∪ B", "in A or B (or both)", "{1, 2, 3, 4, 5}"],
            ["Intersection", "A ∩ B", "in both A and B", "{3, 4}"],
            ["Difference", "A − B", "in A but not in B", "{1, 2}"],
            ["Difference", "B − A", "in B but not in A", "{5}"],
            ["Symmetric difference", "A △ B", "in exactly one of A, B", "{1, 2, 5}"]]),
          ("p", "The complement of A, written Aᶜ, needs a universal set U. If U = {1, 2, 3, 4, 5, 6} then Aᶜ = {5, 6}."),
        ]),
        dict(id="size", heading="Power sets and Cartesian products", blocks=[
          ("ul", ["The **power set** P(A) is the set of all subsets of A, including the empty set and A itself. A set with n elements has **2ⁿ** subsets, so P(A) has 2⁴ = 16 elements.",
                  "The **Cartesian product** A × B is the set of all ordered pairs (a, b). Its size is |A| × |B| = 4 × 3 = **12**."]),
          ("p", "Order matters in a pair: (3, 4) and (4, 3) are different elements of the product, even though {3, 4} and {4, 3} are the same set."),
        ]),
        dict(id="laws", heading="Set identities", blocks=[
          ("ul", ["**De Morgan:** (A ∪ B)ᶜ = Aᶜ ∩ Bᶜ and (A ∩ B)ᶜ = Aᶜ ∪ Bᶜ.",
                  "**Distributive:** A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C), and A ∪ (B ∩ C) = (A ∪ B) ∩ (A ∪ C).",
                  "**Difference as intersection:** A − B = A ∩ Bᶜ.",
                  "**Subset test:** A ⊆ B exactly when A ∩ B = A."]),
          ("p", "These mirror the laws of propositional logic and Boolean algebra, with union as OR, intersection as AND and complement as NOT."),
        ]),
        dict(id="inclusion", heading="Counting overlaps: inclusion–exclusion", blocks=[
          ("p", "For two sets, **|A ∪ B| = |A| + |B| − |A ∩ B|**. Adding |A| and |B| counts the overlap twice, so subtract it once."),
          ("p", "Example: of 100 students, 60 take mathematics, 45 take computer science and 20 take both. At least one subject: 60 + 45 − 20 = **85**. Neither subject: 100 − 85 = **15**. Only mathematics: 60 − 20 = 40, and only computer science: 45 − 20 = 25."),
          ("p", "For three sets: |A ∪ B ∪ C| = |A| + |B| + |C| − |A ∩ B| − |A ∩ C| − |B ∩ C| + |A ∩ B ∩ C|. Among the integers 1 to 30, let A be the multiples of 2, B of 3 and C of 5. Then |A| = 15, |B| = 10, |C| = 6, |A ∩ B| = 5, |A ∩ C| = 3, |B ∩ C| = 2 and |A ∩ B ∩ C| = 1. So 15 + 10 + 6 − 5 − 3 − 2 + 1 = **22** numbers are divisible by at least one of 2, 3 or 5."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Confusing ∈ with ⊆. 3 ∈ A says 3 is an element; {3} ⊆ A says the set containing 3 is a subset.",
                  "Forgetting the empty set and the set itself when listing subsets.",
                  "Listing a repeated element: {1, 1, 2} is the same set as {1, 2}.",
                  "Using complement without stating the universal set.",
                  "Skipping the final + |A ∩ B ∩ C| term in three-set inclusion–exclusion."]),
        ]),
      ],
      faqs=[
        ("What is the difference between a subset and a proper subset?", "A ⊆ B allows A = B. A proper subset, A ⊂ B, requires A to be strictly smaller than B."),
        ("How many subsets of size k does an n-element set have?", "C(n, k), the number of combinations. Summing over every k gives 2ⁿ."),
        ("Is the empty set a subset of every set?", "Yes. Every element of the empty set (there are none) is in any set, so the condition holds vacuously."),
      ],
      references=[REF_ROSEN, "Halmos, P. R. Naive Set Theory. Springer."])
