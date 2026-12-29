"""
Five more long-form guides. Every number in a worked example is recomputed independently by
tests/test_extra_articles_math.py (brute force or the calculators' own engines). Same block types as
content/articles.py; `faqs` and `references` are rendered by templates/article.html.
"""

REF_ROSEN = "Rosen, K. H. Discrete Mathematics and Its Applications. McGraw-Hill (standard undergraduate text)."
REF_CLRS = "Cormen, T., Leiserson, C., Rivest, R., Stein, C. Introduction to Algorithms. MIT Press."
REF_CONCRETE = "Graham, R., Knuth, D., Patashnik, O. Concrete Mathematics. Addison-Wesley."
REF_BIGGS = "Biggs, N. L. Discrete Mathematics. Oxford University Press."


def register(ARTICLES, date):
    base = dict(kind="article", published=date, updated=date)

    # ------------------------------------------------------------------ Pigeonhole principle
    ARTICLES["pigeonhole-principle-examples"] = dict(base,
      title="Pigeonhole Principle – Statement, Proofs and Worked Examples",
      h1="The Pigeonhole Principle: Statement, Generalisation and Worked Examples",
      desc="Understand the pigeonhole principle and its generalised form with worked examples: shared birthdays, socks, remainders, sums and the six-person friends problem.",
      crumb="Pigeonhole Principle",
      intro=[
        "The pigeonhole principle says that if you put more objects into boxes than there are boxes, some box must hold at least two objects. It sounds too obvious to be useful, yet it proves surprising facts: that two people in a large city have the same number of hairs, or that among any six people some three are mutual friends or mutual strangers.",
        "The skill is not the principle itself but spotting the **pigeons** (the objects you are placing) and the **holes** (the categories they fall into). This guide shows how to choose them, how the generalised version counts more precisely, and where students usually go wrong.",
      ],
      cta=("counting", "Check the counting steps with the free counting calculator"),
      related=[("counting", "Counting calculator", "permutations, combinations and the multiplication rule used in many pigeonhole arguments"),
               ("proofs", "Proof techniques guide", "contradiction and construction, the two methods behind pigeonhole proofs"),
               ("inclusion-exclusion-principle-explained", "Inclusion–exclusion explained", "the other main tool for counting with overlaps"),
               ("permutations-vs-combinations", "Permutations vs combinations", "decide which counting formula a problem needs")],
      sections=[
        dict(id="statement", heading="The statement and why it is true", blocks=[
          ("p", "**Pigeonhole principle.** If n + 1 or more objects are placed into n boxes, at least one box contains two or more objects."),
          ("p", "The proof is by contradiction. Suppose every box held at most one object. Then the total number of objects would be at most n, which contradicts the fact that there are n + 1 of them. So some box must hold two or more."),
          ("p", "The principle only promises that a crowded box exists. It does not tell you which box it is, which is why it is called an **existence** argument."),
        ]),
        dict(id="generalised", heading="The generalised pigeonhole principle", blocks=[
          ("p", "If N objects are placed into k boxes, then some box contains at least **⌈N / k⌉** objects, where ⌈x⌉ means x rounded up to the next whole number."),
          ("p", "Rounding up is what makes the statement exact. Even if you share the objects as evenly as possible, the fullest box still reaches the rounded-up average."),
          ("table", ["Situation", "Pigeons N", "Holes k", "Guaranteed in one hole"], [
            ["People and birth months", "100", "12", "⌈100 / 12⌉ = 9"],
            ["Students and weekdays of birth", "50", "7", "⌈50 / 7⌉ = 8"],
            ["Cards and suits", "13", "4", "⌈13 / 4⌉ = 4"],
            ["Integers and remainders mod 4", "5", "4", "⌈5 / 4⌉ = 2"]]),
          ("p", "A useful reverse question is: how many objects do I need to be sure of m in one box? The answer is **k(m − 1) + 1**. With 12 months and m = 9, you need 12 × 8 + 1 = 97 people to be certain that 9 share a month."),
        ]),
        dict(id="example-1", heading="Example 1: birthdays and socks", blocks=[
          ("p", "**Birthdays.** A year has at most 366 days, so among any 367 people two must share a birthday. Here the people are the pigeons and the calendar days are the holes. Note that 367 is the exact threshold: with 366 people it is possible for all birthdays to differ."),
          ("p", "**Socks.** A drawer holds 10 black, 10 white and 10 blue socks, and you pick in the dark. Three colours are the holes, so 4 socks guarantee a matching pair. To guarantee **two blue** socks the worst case is that you first draw all 10 black and all 10 white, so you need 10 + 10 + 2 = **22** socks."),
        ]),
        dict(id="example-2", heading="Example 2: sums and remainders", blocks=[
          ("p", "**Claim:** if you choose any 11 numbers from 1 to 20, two of them add up to 21."),
          ("p", "Make 10 holes by pairing numbers that sum to 21: {1, 20}, {2, 19}, {3, 18}, …, {10, 11}. Every number from 1 to 20 is in exactly one pair. Eleven chosen numbers are placed into 10 pairs, so some pair contains two chosen numbers, and those add to 21."),
          ("p", "**Claim:** among any 6 integers, two differ by a multiple of 5."),
          ("p", "Every integer has one of five remainders on division by 5. With six integers and five remainders, two integers share a remainder. Their difference is then divisible by 5. This is the standard way to connect the principle with modular arithmetic."),
        ]),
        dict(id="example-3", heading="Example 3: six people, friends or strangers", blocks=[
          ("p", "**Claim:** among any 6 people, there are 3 who all know each other or 3 who are all strangers to each other (assume \"knowing\" is mutual)."),
          ("ol", ["Pick one person, P. The other 5 people each either know P or do not, so there are 2 holes for 5 pigeons.",
                  "By the generalised principle, at least ⌈5 / 2⌉ = 3 of them fall in the same hole. Say these three people all know P (the other case is symmetric).",
                  "Look at those 3 people. If any two of them know each other, those two plus P are 3 mutual friends. If none of them know each other, the three are mutual strangers.",
                  "Either way the claim holds."]),
          ("p", "Five people are not enough: you can arrange 5 people in a pentagon where each knows only their two neighbours and avoid both patterns. This result is the first case of Ramsey theory, written R(3, 3) = 6."),
        ]),
        dict(id="how-to", heading="How to set up a pigeonhole proof", blocks=[
          ("ol", ["State exactly what you want to prove (\"two items share a property\").",
                  "Decide what the **holes** are: the categories, remainders, pairs or intervals that the property is defined by.",
                  "Count the holes, and check that every pigeon lands in exactly one.",
                  "Count the pigeons and compare. If pigeons > holes, apply the principle; if you need m in one hole, use ⌈N / k⌉.",
                  "Write the conclusion in terms of the original problem."]),
          ("p", "Most of the difficulty is step 2. If a direct choice of holes does not work, try pairs that sum to a constant, remainders modulo a number, or intervals of equal length."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Using N / k without rounding up. The guarantee is ⌈N / k⌉, not N / k.",
                  "Applying the principle with pigeons ≤ holes. With 12 people and 12 months nothing is guaranteed.",
                  "Choosing holes that overlap, so an object belongs to two holes and the count is wrong.",
                  "Claiming to know **which** box is crowded. The principle only proves that one exists.",
                  "Forgetting leap years when the question concerns birthdays (366 days, not 365)."]),
        ]),
      ],
      faqs=[
        ("Is the pigeonhole principle the same as the Dirichlet box principle?", "Yes. Dirichlet used it in number theory in the 1830s, and the two names refer to the same idea."),
        ("Can the principle prove that something exists without finding it?", "Yes. It is a non-constructive argument: it shows that a crowded box exists without saying which one."),
        ("How is the generalised version different?", "It gives a precise lower bound, ⌈N / k⌉, for the fullest box instead of just \"at least two\"."),
      ],
      references=[REF_ROSEN, REF_BIGGS])

    # ------------------------------------------------------------------ Inclusion-exclusion
    ARTICLES["inclusion-exclusion-principle-explained"] = dict(base,
      title="Inclusion–Exclusion Principle Explained – Formula, Examples",
      h1="The Inclusion–Exclusion Principle: Formula, Examples and Common Mistakes",
      desc="Learn inclusion–exclusion for two and three sets, then count divisible numbers, derangements, onto functions and Euler's totient with checked answers.",
      crumb="Inclusion–Exclusion",
      intro=[
        "When you count items that can belong to several groups at once, simply adding the group sizes counts the overlaps more than once. The inclusion–exclusion principle fixes this by adding, then subtracting the overlaps, then adding back what you subtracted too often, and so on.",
        "It is the main counting tool for questions such as \"how many numbers up to 100 are divisible by 2, 3 or 5?\" and \"how many ways can letters be placed so that none lands in the correct envelope?\". This guide builds up from two sets to the general rule and then to four classic applications.",
      ],
      cta=("set-theory", "Check set sizes and overlaps with the free set theory calculator"),
      related=[("set-theory", "Set theory calculator", "unions, intersections and cardinalities for your own sets"),
               ("counting", "Counting calculator", "factorials, permutations and combinations used in the derangement formula"),
               ("set-theory-operations-explained", "Set theory operations explained", "union, intersection and complement with one running example"),
               ("pigeonhole-principle-examples", "Pigeonhole principle examples", "a different counting argument for existence rather than size")],
      sections=[
        dict(id="two-sets", heading="Two sets", blocks=[
          ("p", "For any two finite sets, **|A ∪ B| = |A| + |B| − |A ∩ B|**. Elements in both sets are counted once in |A| and once in |B|, so the overlap is subtracted once."),
          ("p", "Example: how many integers from 1 to 60 are divisible by 4 or by 6? Let A be the multiples of 4 and B the multiples of 6. Then |A| = 15 and |B| = 10. A number is in both exactly when it is a multiple of lcm(4, 6) = 12, so |A ∩ B| = 5. The answer is 15 + 10 − 5 = **20**."),
        ]),
        dict(id="three-sets", heading="Three sets", blocks=[
          ("p", "**|A ∪ B ∪ C| = |A| + |B| + |C| − |A ∩ B| − |A ∩ C| − |B ∩ C| + |A ∩ B ∩ C|**"),
          ("p", "Adding the three sizes over-counts every pairwise overlap, so those are subtracted. Subtracting the three pairs removes elements in all three sets once too often (three times added, three times removed), so the triple overlap is added back."),
          ("p", "In general, for n sets you add the sizes of all single sets, subtract all pairwise intersections, add all triple intersections, and keep alternating signs up to the intersection of all n sets."),
        ]),
        dict(id="example-divisible", heading="Example 1: numbers up to 100 divisible by 2, 3 or 5", blocks=[
          ("table", ["Set", "Meaning", "Size"], [
            ["A", "multiples of 2", "50"], ["B", "multiples of 3", "33"], ["C", "multiples of 5", "20"],
            ["A ∩ B", "multiples of 6", "16"], ["A ∩ C", "multiples of 10", "10"], ["B ∩ C", "multiples of 15", "6"],
            ["A ∩ B ∩ C", "multiples of 30", "3"]]),
          ("p", "Each size is ⌊100 / m⌋ for the relevant m. Then |A ∪ B ∪ C| = 50 + 33 + 20 − 16 − 10 − 6 + 3 = **74**."),
          ("p", "The numbers from 1 to 100 divisible by none of 2, 3, 5 are the complement: 100 − 74 = **26**."),
        ]),
        dict(id="derangements", heading="Example 2: derangements", blocks=[
          ("p", "A **derangement** is a rearrangement of n items in which no item is in its original position. Counting them with inclusion–exclusion gives"),
          ("p", "**D(n) = n! − C(n, 1)(n − 1)! + C(n, 2)(n − 2)! − … + (−1)ⁿ C(n, n) 0!**"),
          ("p", "Each term counts the arrangements where a chosen set of k items is fixed in place. For n = 4: D(4) = 24 − 4 × 6 + 6 × 2 − 4 × 1 + 1 = **9**. For n = 5: D(5) = 120 − 120 + 60 − 20 + 5 − 1 = **44**."),
          ("p", "So if 4 people each hand in a coat and receive a random one back, there are 9 ways out of 24 for nobody to get their own coat."),
        ]),
        dict(id="surjections", heading="Example 3: onto functions", blocks=[
          ("p", "How many functions from a 4-element set onto a 3-element set exist? Start with all 3⁴ = 81 functions, subtract those that miss at least one value, and correct for over-subtraction:"),
          ("p", "3⁴ − C(3, 1) × 2⁴ + C(3, 2) × 1⁴ = 81 − 48 + 3 = **36**."),
          ("p", "Here 2⁴ counts functions that avoid one chosen value, and 1⁴ counts functions that avoid two chosen values (everything maps to the remaining one)."),
        ]),
        dict(id="totient", heading="Example 4: Euler's totient", blocks=[
          ("p", "φ(n) counts the integers from 1 to n that share no prime factor with n. For n = 30 = 2 × 3 × 5, remove the multiples of 2, 3 and 5 using the same calculation as Example 1: 30 − 15 − 10 − 6 + 5 + 3 + 2 − 1 = **8**."),
          ("p", "The eight numbers are 1, 7, 11, 13, 17, 19, 23 and 29. The shortcut formula φ(n) = n(1 − 1/2)(1 − 1/3)(1 − 1/5) = 8 is inclusion–exclusion in disguise."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Stopping after subtracting the pairs and forgetting to add back the triple overlap.",
                  "Using the wrong overlap size. The multiples of both 4 and 6 are the multiples of lcm = 12, not of 4 × 6 = 24.",
                  "Applying the formula to sets that are not finite or whose sizes you cannot count.",
                  "Mixing up \"at least one\" (the union) and \"none\" (the complement). Subtract the union from the total to get \"none\".",
                  "Skipping the sign pattern in four or more sets. Signs alternate +, −, +, − with the size of the intersection."]),
        ]),
      ],
      faqs=[
        ("When should I use inclusion–exclusion instead of simple addition?", "Whenever groups can overlap. If you are sure the groups are disjoint, plain addition (the sum rule) is enough."),
        ("Does the formula work for infinitely many sets?", "The version here is for finitely many finite sets. Infinite cases need measure theory or probability."),
        ("Is it the same rule for probabilities?", "Yes. Replace sizes with probabilities: P(A ∪ B) = P(A) + P(B) − P(A ∩ B), and so on."),
      ],
      references=[REF_ROSEN, REF_CONCRETE])

    # ------------------------------------------------------------------ Modular arithmetic
    ARTICLES["modular-arithmetic-explained"] = dict(base,
      title="Modular Arithmetic Explained – Congruences and Examples",
      h1="Modular Arithmetic Explained: Congruences, Inverses and Worked Examples",
      desc="A clear introduction to modular arithmetic: remainders, congruence rules, last digits of powers, inverses, linear congruences and the Caesar cipher.",
      crumb="Modular Arithmetic",
      intro=[
        "Modular arithmetic is arithmetic on remainders. It is the mathematics of clocks, calendars, check digits and encryption, and it turns many hard-looking questions (\"what is the last digit of 7²²²?\") into short calculations.",
        "This guide explains what a congruence means, which rules let you simplify before calculating, and how to solve equations such as 5x ≡ 3 (mod 7) using modular inverses.",
      ],
      cta=("number-theory", "Check remainders, inverses and congruences with the free number theory calculator"),
      related=[("number-theory", "Number theory calculator", "modular inverses, the Chinese remainder theorem and Fermat checks"),
               ("euclidean-algorithm-explained", "Euclidean algorithm explained", "the method that finds modular inverses"),
               ("pigeonhole-principle-examples", "Pigeonhole principle examples", "uses remainders as the holes"),
               ("proofs", "Proof techniques guide", "writing divisibility arguments cleanly")],
      sections=[
        dict(id="meaning", heading="What \"a ≡ b (mod m)\" means", blocks=[
          ("p", "Two integers are **congruent modulo m** when they leave the same remainder on division by m, equivalently when m divides their difference. So 17 ≡ 2 (mod 5) because 17 − 2 = 15 is a multiple of 5."),
          ("p", "The expression a mod m denotes the remainder itself, taken in the range 0 to m − 1. For example 47 mod 5 = 2. For negative numbers use the same range: −7 = (−2) × 5 + 3, so −7 mod 5 = **3**, not −2."),
          ("p", "Think of a clock with m positions. Moving forward by m positions returns you to where you started, so numbers that differ by multiples of m are the same position."),
        ]),
        dict(id="rules", heading="The rules that let you simplify", blocks=[
          ("p", "If a ≡ b and c ≡ d (mod m), then:"),
          ("ul", ["**Addition:** a + c ≡ b + d (mod m)",
                  "**Subtraction:** a − c ≡ b − d (mod m)",
                  "**Multiplication:** ac ≡ bd (mod m)",
                  "**Powers:** aᵏ ≡ bᵏ (mod m) for every k ≥ 0"]),
          ("p", "These rules say you may replace numbers by their remainders at any stage. **Division is not on the list**: you cannot cancel a common factor freely, as the section on inverses explains."),
          ("p", "Example: (38 + 27) mod 12. Adding first gives 65 mod 12 = 5. Reducing first gives 2 + 3 = 5. If it is 10 o'clock and 5 hours pass, the clock shows (10 + 5) mod 12 = 3."),
        ]),
        dict(id="example-product", heading="Example 1: a large product", blocks=[
          ("p", "Find 123 × 456 mod 7. Reduce first: 123 = 17 × 7 + 4 so 123 ≡ 4, and 456 = 65 × 7 + 1 so 456 ≡ 1. The product is ≡ 4 × 1 = **4**."),
          ("p", "Check: 123 × 456 = 56,088, and 56,088 = 8,012 × 7 + 4."),
        ]),
        dict(id="example-last-digit", heading="Example 2: the last digit of 7²²²", blocks=[
          ("p", "The last digit of a number is its remainder mod 10. Powers of 7 mod 10 repeat in a cycle:"),
          ("table", ["Power", "7¹", "7²", "7³", "7⁴", "7⁵"], [["Value mod 10", "7", "9", "3", "1", "7"]]),
          ("p", "The cycle has length 4. Since 222 = 55 × 4 + 2, the exponent 222 behaves like 2, so 7²²² mod 10 = **9**."),
        ]),
        dict(id="fermat", heading="Example 3: Fermat's little theorem", blocks=[
          ("p", "If p is prime and p does not divide a, then **aᵖ⁻¹ ≡ 1 (mod p)**. To find 3¹⁰⁰ mod 7, note p − 1 = 6. Since 100 = 16 × 6 + 4, we have 3¹⁰⁰ ≡ 3⁴ = 81 ≡ **4** (mod 7), because 81 = 11 × 7 + 4."),
        ]),
        dict(id="inverses", heading="Modular inverses and linear congruences", blocks=[
          ("p", "A number a has an inverse modulo m, written a⁻¹, when a × a⁻¹ ≡ 1 (mod m). This happens exactly when **gcd(a, m) = 1**, and the inverse is found with the extended Euclidean algorithm."),
          ("p", "Example: the inverse of 7 modulo 26 is **15**, because 7 × 15 = 105 = 4 × 26 + 1."),
          ("p", "To solve 5x ≡ 3 (mod 7): the inverse of 5 modulo 7 is 3 because 5 × 3 = 15 ≡ 1. Multiply both sides by 3: x ≡ 9 ≡ **2** (mod 7). Check: 5 × 2 = 10 ≡ 3."),
          ("p", "When gcd(a, m) = g > 1, the equation ax ≡ b (mod m) has solutions only if g divides b. For 4x ≡ 2 (mod 6), g = 2 divides 2, and the solutions are x ≡ 2 and x ≡ 5 (mod 6). For 4x ≡ 1 (mod 6) there is no solution because 2 does not divide 1."),
        ]),
        dict(id="applications", heading="Where it is used", blocks=[
          ("ul", ["**Caesar cipher:** with letters A to Z numbered 0 to 25, shifting by 3 means x → (x + 3) mod 26. HELLO becomes KHOOR, and decrypting subtracts 3 modulo 26.",
                  "**Divisibility tests:** a number is divisible by 9 exactly when its digit sum is, because 10 ≡ 1 (mod 9). The digit sum of 4,725 is 18, so 9 divides it (4,725 = 9 × 525).",
                  "**Hash tables and check digits:** reduce a large value to a table position or verify an identifier using a remainder.",
                  "**Public-key cryptography:** RSA relies on modular exponentiation and inverses with very large moduli."]),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Cancelling a factor. 6 × 2 ≡ 6 × 5 (mod 9) does not allow 2 ≡ 5 because 6 has no inverse modulo 9.",
                  "Leaving negative remainders. Add m until the result is between 0 and m − 1.",
                  "Reducing the **exponent** modulo m. For aᵏ mod m, reduce the base mod m, and the exponent modulo the cycle length (or φ(m)), not modulo m.",
                  "Forgetting that an inverse needs gcd(a, m) = 1.",
                  "Mixing the congruence symbol ≡ with the operation mod: a ≡ b (mod m) is a statement; a mod m is a number."]),
        ]),
      ],
      faqs=[
        ("What is the difference between mod as an operator and as a relation?", "As an operator, a mod m is the remainder (a single number). As a relation, a ≡ b (mod m) is a true or false statement about two numbers."),
        ("Why is the clock example useful?", "A 12-hour clock is arithmetic modulo 12: after 12 hours you return to the same position, so only the remainder matters."),
        ("How do I find an inverse quickly?", "For small moduli, test multiples until one gives remainder 1. For large ones, use the extended Euclidean algorithm."),
      ],
      references=[REF_ROSEN, "Niven, I., Zuckerman, H., Montgomery, H. An Introduction to the Theory of Numbers. Wiley."])

    # ------------------------------------------------------------------ BFS vs DFS
    ARTICLES["bfs-vs-dfs-explained"] = dict(base,
      title="BFS vs DFS Explained – Graph Traversal with Worked Example",
      h1="BFS vs DFS: Graph Traversal Explained with a Worked Example",
      desc="Compare breadth-first and depth-first search on the same graph: visit orders, queue versus stack, shortest paths, running time, and when to choose each.",
      crumb="BFS vs DFS",
      intro=[
        "Breadth-first search (BFS) and depth-first search (DFS) are the two basic ways to visit every vertex of a graph. They differ in one decision, which waiting vertex to explore next, and that single change gives them very different strengths.",
        "This guide runs both on the same six-vertex graph so you can see exactly how the visit orders differ, then explains the data structures, the running time and a practical rule for choosing between them.",
      ],
      cta=("graph-algorithms", "Trace BFS and DFS on your own graph with the free graph algorithms calculator"),
      related=[("graph-algorithms", "Graph algorithms calculator", "BFS, DFS, Dijkstra, Kruskal, Prim and topological sort with step-by-step traces"),
               ("graph-theory-for-beginners", "Graph theory for beginners", "vertices, edges, paths and connectivity"),
               ("dijkstras-algorithm-explained", "Dijkstra's algorithm explained", "shortest paths when edges have weights"),
               ("kruskal-vs-prim-minimum-spanning-tree", "Kruskal vs Prim", "two other classic graph algorithms compared")],
      sections=[
        dict(id="graph", heading="The example graph", blocks=[
          ("p", "Use an undirected graph with vertices A to F and edges A–B, A–C, B–D, B–E, C–F and E–F. When a vertex has several unvisited neighbours, both algorithms below take them in alphabetical order, so the results are reproducible."),
          ("table", ["Vertex", "Neighbours"], [["A", "B, C"], ["B", "A, D, E"], ["C", "A, F"], ["D", "B"], ["E", "B, F"], ["F", "C, E"]]),
        ]),
        dict(id="bfs", heading="Breadth-first search: explore level by level", blocks=[
          ("p", "BFS keeps a **queue** (first in, first out). It visits the start vertex, then all of its neighbours, then all of their unvisited neighbours, and so on, so vertices are visited in order of their distance from the start."),
          ("table", ["Step", "Remove from queue", "Add to queue", "Queue afterwards"], [
            ["1", "A", "B, C", "B, C"], ["2", "B", "D, E", "C, D, E"], ["3", "C", "F", "D, E, F"],
            ["4", "D", "none", "E, F"], ["5", "E", "none (F already seen)", "F"], ["6", "F", "none", "empty"]]),
          ("p", "The BFS visit order is **A, B, C, D, E, F**. The levels are A at distance 0, B and C at distance 1, and D, E and F at distance 2."),
        ]),
        dict(id="dfs", heading="Depth-first search: go as deep as possible", blocks=[
          ("p", "DFS keeps a **stack** (last in, first out), or equivalently uses recursion. It follows one path until it reaches a dead end, then backtracks to the most recent vertex with an unvisited neighbour."),
          ("ol", ["Visit A, then go to its first neighbour B.", "From B go to D. D has no unvisited neighbours, so backtrack to B.", "From B go to E, then from E to F.", "From F go to C. C's neighbour A is already visited, so the search ends."]),
          ("p", "The DFS visit order is **A, B, D, E, F, C**. Compare it with BFS: the same graph, the same start, a different order."),
        ]),
        dict(id="shortest", heading="Why BFS finds shortest paths and DFS does not", blocks=[
          ("p", "In an unweighted graph, BFS reaches each vertex by a path with the fewest edges, because it finishes every level before starting the next. The BFS path to F is A → C → F, with **2 edges**."),
          ("p", "DFS reached F through A → B → E → F, a path of **3 edges**. It is a valid path but not the shortest one. This is the main reason to prefer BFS whenever the question is about fewest steps, such as minimum moves in a puzzle or minimum hops in a network."),
          ("p", "If edges have different weights, neither algorithm is enough, and you would use Dijkstra's algorithm instead."),
        ]),
        dict(id="code", heading="The two algorithms differ by one line", blocks=[
          ("p", "Written as pseudocode, BFS and DFS are almost identical. Only the data structure that holds the waiting vertices changes."),
          ("ol", ["Put the start vertex in a container (a queue for BFS, a stack for DFS) and mark it visited.",
                  "While the container is not empty, take one vertex out: the **oldest** for BFS, the **newest** for DFS.",
                  "For each neighbour that is not yet visited, mark it visited and put it in the container.",
                  "Repeat until the container is empty. Every vertex reachable from the start has now been visited exactly once."]),
          ("p", "If you swap the queue for a stack in a BFS program, you obtain a depth-first style search. (A stack-based version that marks vertices when pushed can visit vertices in a slightly different order from the recursive version, but it still explores deeply before widely and still visits every reachable vertex once.)"),
        ]),
        dict(id="applications", heading="Typical applications", blocks=[
          ("ul", ["**Social networks:** BFS gives \"degrees of separation\", the fewest introductions between two people.",
                  "**Mazes and grids:** BFS finds the fewest moves; DFS with backtracking finds some route or enumerates all routes.",
                  "**Web crawlers:** a crawler treats pages as vertices and links as edges, and uses BFS to cover nearby pages first.",
                  "**Dependency resolution:** DFS finishing times give a topological order of tasks that must run in sequence.",
                  "**Connected components:** run either search from an unvisited vertex, count one component, and repeat until every vertex is visited."]),
        ]),
        dict(id="complexity", heading="Running time and memory", blocks=[
          ("ul", ["Both algorithms run in **O(V + E)** time with an adjacency list: each vertex is processed once and each edge is examined a constant number of times.",
                  "BFS may hold a whole level in the queue, so its extra memory can be large on wide graphs.",
                  "DFS stores the current path, so its memory can be large on long, thin graphs (and a recursive version can overflow the call stack)."]),
        ]),
        dict(id="choose", heading="Which should I use?", blocks=[
          ("table", ["Task", "Better choice", "Reason"], [
            ["Fewest edges between two vertices", "BFS", "visits vertices in distance order"],
            ["Is the graph connected? Count components", "Either", "both reach every reachable vertex"],
            ["Detect a cycle", "DFS", "a back edge to an ancestor signals a cycle"],
            ["Topological ordering of a DAG", "DFS", "reverse finishing order gives a valid order"],
            ["Solve a maze or explore all possibilities", "DFS", "natural with backtracking"]]),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Marking a vertex as visited only when it is removed from the queue, which lets it be added several times. Mark it when it is added.",
                  "Believing that DFS finds shortest paths. It finds **a** path.",
                  "Forgetting to restart the search from unvisited vertices when the graph is disconnected.",
                  "Assuming the visit order is unique. It depends on how neighbours are ordered."]),
        ]),
      ],
      faqs=[
        ("Do BFS and DFS always give different orders?", "No. On a path graph, or a star traversed from its centre in a suitable order, they can coincide. In general the orders differ."),
        ("Can BFS and DFS be used on directed graphs?", "Yes. Follow edge directions only; the same ideas and O(V + E) running time apply."),
        ("Which uses a stack and which a queue?", "DFS uses a stack (or recursion); BFS uses a queue."),
      ],
      references=[REF_CLRS, REF_ROSEN])

    # ------------------------------------------------------------------ Kruskal vs Prim
    ARTICLES["kruskal-vs-prim-minimum-spanning-tree"] = dict(base,
      title="Kruskal vs Prim – Minimum Spanning Tree Algorithms Compared",
      h1="Kruskal vs Prim: Finding a Minimum Spanning Tree Step by Step",
      desc="Compare Kruskal's and Prim's algorithms on one weighted graph: step-by-step traces, why both reach the same total weight, running times and when to prefer each.",
      crumb="Kruskal vs Prim",
      intro=[
        "A **spanning tree** connects every vertex of a graph using the fewest possible edges (V − 1 of them) and no cycles. A **minimum spanning tree (MST)** is the spanning tree of smallest total edge weight. It answers questions such as \"what is the cheapest way to connect these offices with cable?\".",
        "Kruskal's and Prim's algorithms both find an MST using a greedy rule, but they grow it differently. This guide traces both on the same graph and explains why each one is correct.",
      ],
      cta=("graph-algorithms", "Run Kruskal and Prim on your own graph with the free graph algorithms calculator"),
      related=[("graph-algorithms", "Graph algorithms calculator", "step-by-step Kruskal and Prim traces with the edges chosen"),
               ("bfs-vs-dfs-explained", "BFS vs DFS explained", "the two basic traversals compared on one graph"),
               ("graph-theory-for-beginners", "Graph theory for beginners", "trees, cycles and connectivity"),
               ("dijkstras-algorithm-explained", "Dijkstra's algorithm explained", "shortest paths, which are not the same as spanning trees")],
      sections=[
        dict(id="graph", heading="The example graph", blocks=[
          ("p", "The graph has vertices A to F and nine weighted edges: A–B 4, A–C 2, B–C 1, B–D 5, C–D 8, C–E 10, D–E 2, D–F 6 and E–F 3. Any spanning tree has 6 − 1 = **5** edges."),
        ]),
        dict(id="kruskal", heading="Kruskal's algorithm: add the cheapest safe edge", blocks=[
          ("p", "Sort all edges by weight. Go through them from smallest to largest and keep an edge only if it does not create a cycle with the edges already kept. Stop when you have V − 1 edges."),
          ("table", ["Order", "Edge", "Weight", "Decision"], [
            ["1", "B–C", "1", "keep"], ["2", "A–C", "2", "keep"], ["3", "D–E", "2", "keep"], ["4", "E–F", "3", "keep"],
            ["5", "A–B", "4", "skip: A and B are already connected through C"], ["6", "B–D", "5", "keep: joins {A, B, C} to {D, E, F}"]]),
          ("p", "Five edges have been kept, so the algorithm stops. The total weight is 1 + 2 + 2 + 3 + 5 = **13**."),
          ("p", "To test for cycles quickly, implementations use a **union–find** structure that records which vertices are already in the same component."),
        ]),
        dict(id="prim", heading="Prim's algorithm: grow one tree outward", blocks=[
          ("p", "Start from any vertex (here A). At each step, add the cheapest edge that connects a vertex inside the tree to a vertex outside it."),
          ("table", ["Step", "Tree so far", "Edge added", "Weight"], [
            ["1", "{A}", "A–C", "2"], ["2", "{A, C}", "C–B", "1"], ["3", "{A, B, C}", "B–D", "5"],
            ["4", "{A, B, C, D}", "D–E", "2"], ["5", "{A, B, C, D, E}", "E–F", "3"]]),
          ("p", "The total weight is 2 + 1 + 5 + 2 + 3 = **13**, the same as Kruskal's result. In step 3 the candidate edges are A–B (4, but both ends are inside the tree, so it is not allowed), B–D (5), C–D (8) and C–E (10); the cheapest crossing edge is B–D."),
        ]),
        dict(id="why", heading="Why the greedy choice is correct", blocks=[
          ("p", "Both algorithms rely on the **cut property**: for any way of splitting the vertices into two groups, the cheapest edge crossing between the groups belongs to some minimum spanning tree. Kruskal's chosen edge is the cheapest crossing edge between two components; Prim's is the cheapest crossing edge between the tree and the rest."),
          ("p", "If all edge weights are distinct, the MST is unique. With ties, as in this example where two edges have weight 2, different tie-breaking may give a different tree, but every minimum spanning tree has the same total weight."),
        ]),
        dict(id="check", heading="How to check your answer", blocks=[
          ("ol", ["Count the edges. A spanning tree on 6 vertices has exactly 5, so 4 edges means the graph is not yet connected and 6 means a cycle slipped in.",
                  "Check connectivity: you must be able to walk from any vertex to any other using only chosen edges.",
                  "Apply the **cycle property**: if you add any unchosen edge to your tree, it forms a cycle, and it must be the heaviest edge on that cycle. Add A–B (weight 4) to the tree above and you get the cycle A–B–C with weights 4, 1 and 2; 4 is the largest, so A–B correctly stays out.",
                  "Compare totals. Two correct runs, such as Kruskal's and Prim's from different start vertices, must give the same total weight."]),
        ]),
        dict(id="applications", heading="Where minimum spanning trees are used", blocks=[
          ("ul", ["**Network design:** connecting offices, towns or data centres with the least total cable, pipe or road.",
                  "**Clustering:** removing the heaviest edges of an MST splits the data into groups of similar points.",
                  "**Approximation algorithms:** an MST gives a quick upper bound for hard problems such as the travelling salesman problem.",
                  "**Circuit layout:** connecting pins with the least total wire length."]),
        ]),
        dict(id="compare", heading="Comparison", blocks=[
          ("table", ["", "Kruskal", "Prim"], [
            ["Strategy", "sort edges, add cheapest that avoids a cycle", "grow one tree from a start vertex"],
            ["Intermediate result", "a forest of several trees", "always a single tree"],
            ["Key data structure", "union–find", "priority queue"],
            ["Typical running time", "O(E log E)", "O(E log V) with a binary heap"],
            ["Often preferred for", "sparse graphs, or when edges are already sorted", "dense graphs"]]),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Confusing an MST with a shortest-path tree. An MST minimises total weight, not distances from a start vertex.",
                  "Adding an edge whose ends are already in the same component (this creates a cycle).",
                  "In Prim's algorithm, choosing the cheapest edge anywhere instead of the cheapest edge that leaves the current tree.",
                  "Stopping too early or too late. A spanning tree of V vertices has exactly V − 1 edges.",
                  "Running the algorithms on a disconnected graph and expecting a single tree. You get a minimum spanning forest."]),
        ]),
      ],
      faqs=[
        ("Do Kruskal and Prim always give the same tree?", "They always give the same total weight. They give the same tree when all weights are distinct; with ties the trees can differ."),
        ("Does an MST work for directed graphs?", "The standard algorithms apply to undirected graphs. Directed versions use different methods (minimum arborescences)."),
        ("What if some weights are negative?", "Both algorithms still work, because they compare weights and never add them against a distance bound."),
      ],
      references=[REF_CLRS, REF_ROSEN])
