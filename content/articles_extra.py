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


def register_more(ARTICLES, date):
    base = dict(kind="article", published=date, updated=date)

    # ------------------------------------------------------------------ Bayes' theorem
    ARTICLES["bayes-theorem-explained"] = dict(base,
      title="Bayes' Theorem Explained – Formula and Worked Examples",
      h1="Bayes' Theorem Explained: Formula, Worked Examples and the Base-Rate Trap",
      desc="Learn Bayes' theorem with step-by-step examples: a medical test, defective factory parts and repeated evidence, shown both as a formula and as plain counts.",
      crumb="Bayes' Theorem",
      intro=[
        "Bayes' theorem tells you how to update a probability when you receive new evidence. It answers questions such as “the test came back positive, so how likely is it that I really have the condition?”, and the answer is often very different from what intuition suggests.",
        "This guide shows the formula, then works three examples two ways: with the formula and with ordinary counts of people, which many learners find far easier to trust. It ends with the mistakes that cause most wrong answers.",
      ],
      cta=("probability", "Check your own numbers with the free probability calculator"),
      related=[("probability", "Probability calculator", "Bayes' theorem with the law of total probability, shown step by step and as counts"),
               ("counting", "Counting calculator", "the counting methods behind sample spaces"),
               ("permutations-vs-combinations", "Permutations vs combinations", "counting outcomes before assigning probabilities"),
               ("inclusion-exclusion-principle-explained", "Inclusion–exclusion explained", "the probability version of the union rule")],
      sections=[
        dict(id="formula", heading="The formula and what each part means", blocks=[
          ("p", "For events A and B with P(B) > 0:  **P(A|B) = P(B|A) · P(A) / P(B)**"),
          ("table", ["Name", "Symbol", "Meaning"], [
            ["Prior", "P(A)", "how likely A is before seeing the evidence"],
            ["Likelihood", "P(B|A)", "how likely the evidence B is if A is true"],
            ["Evidence", "P(B)", "how likely the evidence is overall"],
            ["Posterior", "P(A|B)", "how likely A is after seeing the evidence"]]),
          ("p", "The denominator is usually found with the **law of total probability**. If A and its complement A′ split all outcomes, then P(B) = P(B|A)·P(A) + P(B|A′)·P(A′). Together these give the form used in most exercises:"),
          ("p", "**P(A|B) = P(B|A)·P(A) / [P(B|A)·P(A) + P(B|A′)·P(A′)]**"),
          ("p", "The formula follows directly from the definition of conditional probability, since P(A ∩ B) = P(A|B)·P(B) = P(B|A)·P(A). Divide both sides by P(B) and you have Bayes' theorem."),
        ]),
        dict(id="medical", heading="Example 1: a medical test", blocks=[
          ("p", "A condition affects 1% of people. A test detects it in 99% of people who have it, but also gives a false positive for 5% of people who do not. If someone tests positive, what is the probability they have the condition?"),
          ("p", "Let A = “has the condition” and B = “tests positive”. Then P(A) = 0.01, P(B|A) = 0.99 and P(B|A′) = 0.05."),
          ("ol", ["P(B) = 0.99 × 0.01 + 0.05 × 0.99 = 0.0099 + 0.0495 = 0.0594.",
                  "P(A|B) = 0.0099 / 0.0594 = **1/6 ≈ 0.1667**, about 16.7%."]),
          ("p", "The same answer with counts. Imagine 10,000 people:"),
          ("table", ["Group", "People", "Tests positive"], [
            ["Have the condition (1%)", "100", "99"],
            ["Do not have it (99%)", "9,900", "495 (5% false positives)"],
            ["Total", "10,000", "594"]]),
          ("p", "Of the 594 positive results only 99 are genuine, and 99 / 594 = 1/6. Even with a test that is right 99% of the time for sick people, most positives are false alarms because the healthy group is so much larger. This is called the **base-rate effect**."),
        ]),
        dict(id="factory", heading="Example 2: defective parts", blocks=[
          ("p", "Machine A makes 60% of a factory's parts and machine B makes 40%. Machine A's parts are defective 2% of the time and machine B's 5% of the time. A part is picked at random and is defective. What is the probability it came from machine B?"),
          ("ol", ["Defective and from A: 0.6 × 0.02 = 0.012.",
                  "Defective and from B: 0.4 × 0.05 = 0.020.",
                  "P(defective) = 0.012 + 0.020 = 0.032.",
                  "P(B | defective) = 0.020 / 0.032 = **5/8 = 0.625**."]),
          ("p", "Machine B makes only 40% of the parts, yet 62.5% of the defective ones, and machine A accounts for the other 3/8. The prior favoured A, but the evidence shifted the answer towards B."),
        ]),
        dict(id="update", heading="Example 3: updating with a second positive test", blocks=[
          ("p", "Bayes' theorem can be applied repeatedly: today's posterior becomes tomorrow's prior. Suppose the person from Example 1 takes a second, independent test of the same kind and it is also positive."),
          ("p", "The new prior is 1/6, so P(A) = 1/6 and P(A′) = 5/6. Then P(A|second positive) = (0.99 × 1/6) / (0.99 × 1/6 + 0.05 × 5/6) = **99/124 ≈ 0.798**."),
          ("p", "Two positives raise the probability from 16.7% to about 79.8%. This only works when the two results are independent given the person's true state. If both tests share the same flaw, the second adds less information."),
        ]),
        dict(id="odds", heading="A shortcut: the odds form", blocks=[
          ("p", "Bayes' theorem has a neat equivalent: **posterior odds = prior odds × likelihood ratio**, where the likelihood ratio is P(B|A) / P(B|A′). It is often the fastest way to update, especially with several pieces of evidence in a row."),
          ("p", "In Example 1 the prior odds are 1 : 99 (1% against 99%) and the likelihood ratio is 0.99 / 0.05 = 19.8. The posterior odds are 19.8 / 99 = 0.2, which is 1 : 5. Odds of 1 : 5 mean a probability of 1 / (1 + 5) = **1/6**, matching the earlier answer."),
        ]),
        dict(id="method", heading="A reliable method for any Bayes problem", blocks=[
          ("ol", ["Name the events clearly: what is A (the thing you want) and what is B (the evidence).",
                  "Write down the prior P(A) and both likelihoods, P(B|A) and P(B|A′).",
                  "Compute P(B) with the law of total probability, or build a table of counts out of a convenient total such as 10,000.",
                  "Divide: the part of the evidence that comes from A, over all the evidence.",
                  "Sanity check: the answer must lie between 0 and 1, and a rarer prior should give a smaller posterior."]),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Confusing P(A|B) with P(B|A). “99% of sick people test positive” is P(B|A); it is not the chance that a positive person is sick.",
                  "Ignoring the prior, also called the base-rate fallacy. A rare condition stays unlikely after one positive test.",
                  "Forgetting the false-positive term P(B|A′) in the denominator.",
                  "Using P(A′) = P(A) by accident. The complement is 1 − P(A).",
                  "Treating two tests as independent when they depend on the same cause, such as the same lab error."]),
        ]),
      ],
      faqs=[
        ("Is Bayes' theorem only for medical tests?", "No. It applies whenever you update a belief using evidence: spam filters, quality control, fault diagnosis and many machine-learning methods."),
        ("What is the difference between P(A|B) and P(B|A)?", "They are different quantities. P(A|B) is the chance of A given B; P(B|A) is the chance of B given A. Bayes' theorem converts one into the other using the prior."),
        ("Do I need the law of total probability?", "Usually, yes, because P(B) is rarely given directly. You compute it by adding the ways B can happen."),
      ],
      references=[REF_ROSEN, "Gigerenzer, G., Hoffrage, U. “How to improve Bayesian reasoning without instruction: frequency formats.” Psychological Review 102 (1995)."])

    # ------------------------------------------------------------------ Karnaugh maps
    ARTICLES["karnaugh-map-simplification-guide"] = dict(base,
      title="Karnaugh Map (K-Map) Guide – Simplify Boolean Functions",
      h1="Karnaugh Maps: How to Simplify Boolean Functions Step by Step",
      desc="Learn Karnaugh maps: Gray-code layout, the grouping rules, wrap-around groups and four worked examples that simplify 3- and 4-variable Boolean functions.",
      crumb="Karnaugh Maps",
      intro=[
        "A Karnaugh map (K-map) is a grid that lays out a truth table so that cells next to each other differ in exactly one variable. Because of that layout, you can spot simplifications by eye: a group of adjacent 1s becomes a single, shorter product term.",
        "K-maps are practical for two to four variables. This guide shows how to draw one, the rules for grouping, and four worked examples, including groups that wrap around the edges and a function with more than one correct answer.",
      ],
      cta=("boolean-algebra", "Draw the Karnaugh map of your own expression with the free Boolean algebra calculator"),
      related=[("boolean-algebra", "Boolean algebra calculator", "truth table, minimal SOP and a colour-coded Karnaugh map for 2 to 4 variables"),
               ("how-to-simplify-boolean-expressions", "How to simplify Boolean expressions", "the algebra-law method that a K-map shortcuts"),
               ("boolean-algebra-laws-explained", "Boolean algebra laws explained", "why adjacent cells can be merged"),
               ("logic-circuits", "Logic circuits calculator", "turn the simplified expression into gates")],
      sections=[
        dict(id="layout", heading="How the map is laid out", blocks=[
          ("p", "Each cell stands for one row of the truth table, numbered by its minterm index. The rows and columns are labelled in **Gray code** (00, 01, 11, 10), where only one bit changes between neighbours, rather than ordinary binary (00, 01, 10, 11). That ordering is what makes adjacent cells differ in one variable."),
          ("p", "For three variables A, B, C, the rows are A and the columns are BC:"),
          ("table", ["A \\ BC", "00", "01", "11", "10"], [["0", "m0", "m1", "m3", "m2"], ["1", "m4", "m5", "m7", "m6"]]),
          ("p", "For four variables, the rows are AB and the columns CD, with minterms m0 to m15 laid out the same way. The first and last columns are neighbours, and so are the top and bottom rows, as if the map were drawn on a doughnut."),
        ]),
        dict(id="rules", heading="The grouping rules", blocks=[
          ("ol", ["Fill each cell with the function's value, 1 or 0.",
                  "Circle groups of adjacent 1s. A group must be a rectangle containing **1, 2, 4, 8 or 16** cells (a power of two).",
                  "Make each group as large as possible, because a bigger group means fewer literals in its term.",
                  "Groups may overlap, and may wrap around the edges of the map.",
                  "Every 1 must be in at least one group, using as few groups as possible.",
                  "Read each group: keep the variables that stay the same across the group and drop the ones that change. A variable that is always 1 appears as itself; always 0 as its complement.",
                  "Add the terms together (sum of products)."]),
        ]),
        dict(id="example-1", heading="Example 1: three variables, f = Σm(1, 3, 4, 5, 7)", blocks=[
          ("table", ["A \\ BC", "00", "01", "11", "10"], [["0", "0", "1", "1", "0"], ["1", "1", "1", "1", "0"]]),
          ("p", "The four 1s in the columns 01 and 11 (cells m1, m3, m5, m7) form a group of four. Across it, A and B both change but C is always 1, so the term is **C**. The remaining 1 is m4, which can be grouped with m5 (the pair in row A = 1, columns 00 and 01). Across that pair A = 1 and B = 0 stay fixed while C changes, giving **A·B′**."),
          ("p", "The minimal function is **f = C + A·B′**."),
        ]),
        dict(id="example-2", heading="Example 2: the four corners, f = Σm(0, 2, 8, 10)", blocks=[
          ("p", "In a four-variable map, cells m0, m2, m8 and m10 sit in the four corners. They look far apart, yet each pair of corners is adjacent through the wrap-around edge, so together they form one group of four."),
          ("p", "Across the group, A and C take both values, while B = 0 and D = 0 never change. The term is **B′·D′**, and f = B′D′ with only two literals."),
        ]),
        dict(id="example-3", heading="Example 3: four variables with overlapping groups, f = Σm(0, 1, 2, 5, 8, 9, 10)", blocks=[
          ("ul", ["m0, m1, m8, m9 form a group of four in which B = 0 and C = 0 are fixed, giving **B′C′**.",
                  "m0, m2, m8, m10 are the four corners again, giving **B′D′**.",
                  "m5 is left. It pairs with m1 (A = 0, C = 0, D = 1 stay fixed) to give **A′C′D**."]),
          ("p", "The minimal function is **f = B′D′ + A′C′D + B′C′**. Notice that m0, m1, m8 and others are used by more than one group. Overlap is allowed and is often needed to make the groups large."),
        ]),
        dict(id="example-4", heading="Example 4: a checkerboard, and a function with two answers", blocks=[
          ("p", "The function f = Σm(0, 2, 5, 7, 8, 10, 13, 15) has 1s in a checkerboard pattern. No two 1s are adjacent in a row or column, but the corners-style groups {0, 2, 8, 10} and {5, 7, 13, 15} each work, giving **f = B′D′ + BD**. This is the XNOR of B and D, which a K-map reveals at a glance."),
          ("p", "Some functions have more than one minimal answer. The three-variable function f = Σm(0, 1, 2, 5, 6, 7) forms a ring of six 1s. You can choose three pairs in two different ways, for example B′C + A′C′ + AB or A′B′ + BC′ + AC. Both have three terms and six literals, so both are correct minimal forms."),
        ]),
        dict(id="limits", heading="When a K-map stops being practical", blocks=[
          ("p", "Maps become hard to read beyond four variables (five and six are possible with several stacked maps, but error-prone). For larger functions use the **Quine–McCluskey** method, which finds all prime implicants systematically and then picks a cover. The Boolean algebra calculator on this site runs it for you and draws the K-map when there are two to four variables, so you can compare your hand grouping with the result."),
          ("p", "Many textbooks also allow **don't-care** cells, inputs that never occur. Treat an X as 1 when it lets you form a bigger group, and ignore it otherwise."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Using ordinary binary order (00, 01, 10, 11) on the axes instead of Gray code.",
                  "Grouping 3, 5 or 6 cells. Group sizes must be powers of two.",
                  "Drawing diagonal groups. Only rectangles of adjacent cells count.",
                  "Forgetting wrap-around adjacency at the edges and corners.",
                  "Stopping with small groups when a larger overlapping group exists.",
                  "Reading a group wrongly: keep the variables that do not change, and drop the ones that do."]),
        ]),
      ],
      faqs=[
        ("Why Gray code and not binary?", "In Gray code only one bit changes between neighbouring labels, so neighbouring cells differ in exactly one variable and can be merged using the law AB + AB′ = A."),
        ("Does a K-map always give the minimal answer?", "If you choose the largest possible groups and cover every 1 with as few groups as possible, yes. Some functions have several equally minimal answers."),
        ("Can I use a K-map for product-of-sums?", "Yes. Group the 0s instead of the 1s, read each group as a sum, and multiply the sums."),
      ],
      references=[REF_ROSEN, "Mano, M. M., Ciletti, M. D. Digital Design. Pearson."])

    # ------------------------------------------------------------------ DFA examples
    ARTICLES["dfa-examples-finite-automata"] = dict(base,
      title="DFA Examples – Design Finite Automata Step by Step",
      h1="DFA Examples: How to Design a Deterministic Finite Automaton Step by Step",
      desc="Learn to design a DFA with three worked examples: an even number of 1s, strings ending in 01, and binary numbers divisible by 3, with tables and traces.",
      crumb="DFA Examples",
      intro=[
        "A deterministic finite automaton (DFA) is a tiny machine that reads a string one symbol at a time and ends up either accepting or rejecting it. DFAs describe the patterns that regular expressions can match, and they sit behind lexers, input validation and protocol checkers.",
        "The hard part of a DFA question is deciding what each state should remember. This guide gives the formal definition, then designs three machines by asking exactly that question. Every machine below has been run against all binary strings up to length 8 to confirm it accepts the right language.",
      ],
      cta=("automata", "Simulate these DFAs on your own strings with the free automata calculator"),
      related=[("automata", "Automata calculator", "simulate a DFA or NFA and see every state change"),
               ("modular-arithmetic-explained", "Modular arithmetic explained", "the remainders that the divisible-by-3 machine tracks"),
               ("propositional-logic-explained", "Propositional logic explained", "another foundation for formal reasoning"),
               ("mathematical-induction-examples", "Mathematical induction examples", "the standard way to prove a DFA accepts exactly its language")],
      sections=[
        dict(id="definition", heading="The formal definition", blocks=[
          ("p", "A DFA is a 5-tuple (Q, Σ, δ, q₀, F):"),
          ("ul", ["**Q** is a finite set of states.", "**Σ** is the alphabet of input symbols, here {0, 1}.", "**δ: Q × Σ → Q** is the transition function. In a DFA there is exactly one next state for each state and symbol.",
                  "**q₀ ∈ Q** is the start state.", "**F ⊆ Q** is the set of accepting states."]),
          ("p", "The machine starts in q₀, follows one transition per symbol, and **accepts** if it stops in a state of F. The set of strings it accepts is its **language**."),
        ]),
        dict(id="method", heading="How to design one", blocks=[
          ("ol", ["Decide what the machine must remember about the part of the string already read. Each distinct thing to remember becomes a state.",
                  "Pick the start state, which represents the empty string.",
                  "For every state and symbol, decide what is remembered after reading it. That is the transition.",
                  "Mark as accepting the states where the remembered information means the string is in the language.",
                  "Test with short strings, including the empty string."]),
        ]),
        dict(id="even-ones", heading="Example 1: an even number of 1s", blocks=[
          ("p", "Remember only whether the count of 1s so far is even or odd. That needs two states: q0 (even, start and accepting) and q1 (odd)."),
          ("table", ["State", "on 0", "on 1"], [["q0 (start, accepting)", "q0", "q1"], ["q1", "q1", "q0"]]),
          ("p", "Reading a 0 changes nothing, and reading a 1 flips the parity. Trace for 1101: q0 → q1 → q0 → q0 → q1. It ends in q1, so **1101 is rejected**, which is right because it contains three 1s."),
        ]),
        dict(id="ends-01", heading="Example 2: strings that end in 01", blocks=[
          ("p", "The machine only needs the last two symbols. Use three states: s0 (no useful progress), s1 (the last symbol was 0), and s2 (the string ends in 01, accepting)."),
          ("table", ["State", "on 0", "on 1"], [["s0 (start)", "s1", "s0"], ["s1", "s1", "s2"], ["s2 (accepting)", "s1", "s0"]]),
          ("p", "From s1 a 1 completes 01. From s2 a further 0 restarts a possible 01 (so go to s1), and a further 1 breaks it (so go back to s0). Notice that reading 0 always leads to s1, because a 0 is always the start of a new possible “01”."),
        ]),
        dict(id="div-3", heading="Example 3: binary numbers divisible by 3", blocks=[
          ("p", "Read the number from its most significant bit. If the bits so far represent the value v, reading one more bit b changes the value to 2v + b. So we only need to remember **v mod 3**, which can be 0, 1 or 2."),
          ("table", ["State (v mod 3)", "on 0: (2v) mod 3", "on 1: (2v + 1) mod 3"], [["r0 (start, accepting)", "r0", "r1"], ["r1", "r2", "r0"], ["r2", "r1", "r2"]]),
          ("p", "Trace for 1100, which is 12: r0 → r1 → r0 → r0 → r0. It ends in r0, so **1100 is accepted**, and 12 is divisible by 3. Trace for 1101, which is 13: r0 → r1 → r0 → r0 → r1. It ends in r1, so it is rejected, and 13 leaves remainder 1."),
          ("p", "The empty string is accepted by this machine because the start state r0 is accepting. Whether that matches your intended language depends on whether you count the empty string as the number 0, so state your convention."),
        ]),
        dict(id="complement", heading="Complements, dead states and NFAs", blocks=[
          ("ul", ["**Complement.** Swap accepting and non-accepting states of a complete DFA to accept exactly the strings it used to reject.",
                  "**Dead (trap) state.** If a transition is missing, add a non-accepting state that loops to itself on every symbol. The machine then has a transition for every state and symbol, as a DFA requires.",
                  "**NFAs.** A non-deterministic automaton may have several choices, or none, for a symbol. NFAs are often easier to design, but every NFA can be converted to an equivalent DFA by the subset construction."]),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Leaving some state and symbol pairs without a transition. A DFA needs all of them.",
                  "Marking the wrong state as accepting, for example forgetting that the start state is accepting when the empty string is in the language.",
                  "Adding more states than the problem needs. If two states behave identically, merge them.",
                  "Forgetting that the machine does not look back: all memory must be encoded in the current state.",
                  "Reading the number least-significant bit first in the divisibility example. The rule 2v + b assumes the most significant bit comes first."]),
        ]),
      ],
      faqs=[
        ("What is the difference between a DFA and an NFA?", "A DFA has exactly one transition for each state and symbol. An NFA can have several, or none, and accepts if some path leads to an accepting state. Both recognise exactly the regular languages."),
        ("How many states does a DFA need?", "As few as the number of distinct things it must remember. For some languages, a minimum number of states can be proved with the Myhill–Nerode theorem."),
        ("Can a DFA count?", "Only up to a fixed limit. A DFA cannot check that a string has equally many 0s and 1s, because that needs unbounded memory."),
      ],
      references=["Sipser, M. Introduction to the Theory of Computation. Cengage.", REF_ROSEN])

    # ------------------------------------------------------------------ Topological sort
    ARTICLES["topological-sort-explained"] = dict(base,
      title="Topological Sort Explained – Kahn's Algorithm Example",
      h1="Topological Sort Explained: Kahn's Algorithm, Cycles and Counting Orders",
      desc="Learn topological sorting with a worked example: in-degrees, Kahn's algorithm step by step, how many valid orders exist, and how cycles block sorting.",
      crumb="Topological Sort",
      intro=[
        "A topological sort puts the vertices of a directed graph in a line so that every edge points forward. If an edge goes from A to D, then A must appear somewhere before D. It is the standard way to order tasks that depend on one another: courses with prerequisites, build steps in software, or recipe stages.",
        "Only graphs with **no directed cycle** can be sorted this way. Such a graph is called a directed acyclic graph, or DAG. This guide shows Kahn's algorithm on a small DAG, counts all its valid orders, and explains how the algorithm also detects cycles.",
      ],
      cta=("graph-algorithms", "Run topological sort on your own directed graph with the free graph algorithms calculator"),
      related=[("graph-algorithms", "Graph algorithms calculator", "topological sort, BFS, DFS, shortest paths and spanning trees with step traces"),
               ("bfs-vs-dfs-explained", "BFS vs DFS explained", "the DFS-based method for topological ordering builds on depth-first search"),
               ("graph-theory-for-beginners", "Graph theory for beginners", "directed graphs, degrees and paths"),
               ("kruskal-vs-prim-minimum-spanning-tree", "Kruskal vs Prim", "another pair of classic graph algorithms")],
      sections=[
        dict(id="example", heading="The example graph", blocks=[
          ("p", "Use six tasks A to F with directed edges A → D, B → D, B → E, C → E, D → F and E → F. Read an edge X → Y as “X must come before Y”."),
          ("table", ["Vertex", "Must come first (incoming edges)", "In-degree"], [["A", "none", "0"], ["B", "none", "0"], ["C", "none", "0"], ["D", "A, B", "2"], ["E", "B, C", "2"], ["F", "D, E", "2"]]),
        ]),
        dict(id="kahn", heading="Kahn's algorithm", blocks=[
          ("ol", ["Compute the in-degree (number of incoming edges) of every vertex.",
                  "Put every vertex with in-degree 0 in a waiting list. These have no unfinished prerequisites.",
                  "Remove one vertex from the list and append it to the output.",
                  "For each edge leaving that vertex, reduce the target's in-degree by 1. If a target reaches 0, add it to the waiting list.",
                  "Repeat until the list is empty. If the output contains every vertex, it is a valid order; if not, the graph has a cycle."]),
          ("p", "Taking the alphabetically first available vertex each time gives a reproducible answer:"),
          ("table", ["Step", "Output so far", "In-degrees changed", "Available next"], [
            ["start", "(empty)", "none", "A, B, C"],
            ["1", "A", "D: 2 → 1", "B, C"],
            ["2", "A, B", "D: 1 → 0, E: 2 → 1", "C, D"],
            ["3", "A, B, C", "E: 1 → 0", "D, E"],
            ["4", "A, B, C, D", "F: 2 → 1", "E"],
            ["5", "A, B, C, D, E", "F: 1 → 0", "F"],
            ["6", "A, B, C, D, E, F", "none", "empty"]]),
          ("p", "The topological order is **A, B, C, D, E, F**. All six vertices were output, so the graph is a DAG."),
        ]),
        dict(id="many", heading="There is usually more than one valid order", blocks=[
          ("p", "Whenever the waiting list holds several vertices, any of them may go next, so different choices give different valid orders. For example, **B, A, C, E, D, F** is also valid: D comes after both A and B, E after both B and C, and F after both D and E."),
          ("p", "For this graph, checking all 6! = 720 arrangements shows that exactly **16** of them respect every edge. A graph has a **unique** topological order only when the waiting list never holds more than one vertex, which happens when a single path passes through all of the vertices."),
        ]),
        dict(id="cycle", heading="Detecting a cycle", blocks=[
          ("p", "Suppose the edges were A → B, B → C and C → A. Every vertex has in-degree 1, so the waiting list is empty from the start and nothing can be output. Kahn's algorithm stops with fewer than 3 vertices in the output, which proves that a cycle exists. No topological order is possible because each vertex would have to come before itself."),
          ("p", "In general, if the algorithm finishes with fewer vertices than the graph has, the vertices left over include at least one directed cycle."),
        ]),
        dict(id="dfs", heading="The depth-first method", blocks=[
          ("p", "A second standard method runs DFS and records each vertex when it is **finished** (after all vertices reachable from it have been explored). Listing the vertices in **reverse finishing order** gives a topological order. This version also detects a cycle: finding an edge back to a vertex that is still being explored means a cycle exists."),
          ("p", "On the example graph, start DFS at A, then B, then C (visiting neighbours alphabetically). A leads to D, and D leads to F. F has no outgoing edges so it finishes first, then D, then A. Next B explores E (F is already finished), so E finishes, then B. Finally C finishes. The finishing order is F, D, A, E, B, C, and reversing it gives **C, B, E, A, D, F**."),
          ("p", "This is a different valid order from Kahn's, which is fine: every edge still points forward (C before E, B before D and E, A before D, and D and E before F). Both methods run in O(V + E) time."),
        ]),
        dict(id="uses", heading="Where topological sorting is used", blocks=[
          ("ul", ["**Course planning:** order courses so every prerequisite comes first.",
                  "**Build systems:** compile files after the files they depend on.",
                  "**Spreadsheets:** recalculate a cell only after the cells it refers to.",
                  "**Project scheduling:** the first step in finding the critical path."]),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Applying it to an undirected graph. Edges need a direction.",
                  "Reversing the edge direction. X → Y means X comes first.",
                  "Forgetting to update in-degrees after removing a vertex.",
                  "Believing the answer is unique. Without extra rules, there are usually many.",
                  "Ignoring cycles. If the output is shorter than the vertex list, the sort has failed."]),
        ]),
      ],
      faqs=[
        ("Is a topological order the same as sorting by number?", "No. It orders vertices by dependency, not by value. A valid order only has to respect the edges."),
        ("Can an undirected graph be topologically sorted?", "No. The idea of “before” needs directed edges. An undirected edge cannot say which end comes first."),
        ("What is the running time?", "O(V + E), because each vertex and each edge is processed once."),
      ],
      references=[REF_CLRS, REF_ROSEN])

    # ------------------------------------------------------------------ Proof by contradiction
    ARTICLES["proof-by-contradiction-examples"] = dict(base,
      title="Proof by Contradiction – Method and Classic Examples",
      h1="Proof by Contradiction: The Method and Four Classic Examples",
      desc="Learn proof by contradiction: the template, why it works, and worked proofs that the square root of 2 is irrational and that there are infinitely many primes.",
      crumb="Proof by Contradiction",
      intro=[
        "To prove a statement by contradiction, you assume the statement is false and show that this assumption leads to something impossible. Because a correct argument cannot lead to an impossibility, the assumption must have been wrong, so the original statement is true.",
        "This technique proves some of the most famous results in mathematics. This guide gives a template, then works through four classic examples, and explains how contradiction differs from the closely related contrapositive method.",
      ],
      cta=("proofs", "Practise outlining your own proofs with the free proof techniques tool"),
      related=[("proofs", "Proof techniques guide", "direct proof, contradiction, contrapositive and induction outlines with a step checker"),
               ("mathematical-induction-examples", "Mathematical induction examples", "the technique to use when a statement is about every n"),
               ("pigeonhole-principle-examples", "Pigeonhole principle examples", "a principle that is itself proved by contradiction"),
               ("euclidean-algorithm-explained", "Euclidean algorithm explained", "uses the same divisibility reasoning")],
      sections=[
        dict(id="template", heading="The template", blocks=[
          ("ol", ["State clearly what you want to prove, P.",
                  "Write “Assume, for contradiction, that P is false” and state the negation of P exactly.",
                  "Reason carefully from the assumption, using definitions and known facts, until you reach a statement that is plainly false or contradicts something already known.",
                  "Conclude: the assumption was false, so P is true."]),
          ("p", "The delicate step is the negation in step 2. The negation of “every x has property Q” is “some x does not have property Q”, and the negation of “√2 is irrational” is “√2 is rational”."),
        ]),
        dict(id="even-squares", heading="Warm-up: if n² is even, then n is even", blocks=[
          ("p", "Assume n² is even but n is odd. Write n = 2k + 1. Then n² = 4k² + 4k + 1 = 2(2k² + 2k) + 1, which is odd. That contradicts n² being even, so n must be even."),
          ("p", "We will use this fact in the next proof."),
        ]),
        dict(id="sqrt2", heading="Example 1: √2 is irrational", blocks=[
          ("ol", ["Assume, for contradiction, that √2 is rational. Then √2 = a/b for integers a and b with no common factor (the fraction is in lowest terms), and b ≠ 0.",
                  "Squaring gives 2 = a²/b², so a² = 2b². Hence a² is even.",
                  "By the warm-up, a is even, so a = 2c for some integer c.",
                  "Substituting gives 4c² = 2b², so b² = 2c². Hence b² is even, and so b is even.",
                  "Now a and b are both even, so they share the factor 2. This contradicts the assumption that a/b was in lowest terms.",
                  "Therefore √2 is not rational."]),
        ]),
        dict(id="primes", heading="Example 2: there are infinitely many primes", blocks=[
          ("ol", ["Assume, for contradiction, that there are only finitely many primes, p₁, p₂, …, pₙ.",
                  "Form N = p₁ × p₂ × … × pₙ + 1.",
                  "N is larger than 1, so it has at least one prime factor q.",
                  "If q were one of the listed primes, it would divide the product p₁ × … × pₙ and also N, so it would divide the difference N − p₁ × … × pₙ = 1. No prime divides 1.",
                  "So q is a prime that is not on the list, contradicting the assumption that the list contained all primes."]),
          ("p", "A common misunderstanding is that N itself must be prime. It need not be. Take the first six primes: 2 × 3 × 5 × 7 × 11 × 13 + 1 = 30,031 = 59 × 509. N is composite, but its prime factors 59 and 509 are not on the list, exactly as the proof predicts."),
        ]),
        dict(id="sum", heading="Example 3: a rational plus an irrational is irrational", blocks=[
          ("p", "Let r be rational and s irrational. Assume r + s is rational, say r + s = t. Then s = t − r. A difference of two rational numbers is rational, so s is rational. That contradicts s being irrational. Hence r + s is irrational."),
        ]),
        dict(id="why", heading="Why the method is valid", blocks=[
          ("p", "In classical logic, every statement P is either true or false. If assuming “not P” lets you derive a contradiction, then “not P” cannot be true, so P is true. In symbols, if (¬P → False) holds, then P holds. This is the logical backbone of every proof in this guide."),
          ("p", "A practical tip: if you are stuck finding a contradiction, write down everything the assumption gives you, including definitions that you have not used yet. The contradiction usually comes from the combination of the assumption with a basic fact such as “a fraction in lowest terms has no common factor” or “no prime divides 1”."),
        ]),
        dict(id="contrapositive", heading="Contradiction versus contrapositive", blocks=[
          ("p", "To prove “if P then Q” you can use two related methods that are easy to confuse."),
          ("ul", ["**Contrapositive:** prove “if not Q then not P” directly. The two statements are logically equivalent. The proof ends when you have shown not P.",
                  "**Contradiction:** assume P is true **and** Q is false, then derive any contradiction at all, not necessarily with P or Q themselves."]),
          ("p", "The warm-up above is naturally a contrapositive (“if n is odd then n² is odd”). The proofs of √2 and of infinitely many primes are genuine contradictions, because they end with a statement that has nothing to do with the opening assumption."),
        ]),
        dict(id="mistakes", heading="Common mistakes", blocks=[
          ("ul", ["Negating the statement incorrectly. Write the negation out carefully before you start.",
                  "Assuming what you want to prove, instead of assuming its opposite.",
                  "Ending without naming the contradiction. Say exactly which statement is false or conflicting.",
                  "Calling a proof a contradiction when no contradiction is reached, for example when you only checked a few examples.",
                  "Using contradiction when a direct proof is simpler. If the direct argument is short, prefer it."]),
        ]),
      ],
      faqs=[
        ("Why is proof by contradiction valid?", "In classical logic, every statement is either true or false. If assuming a statement is false leads to an impossibility, the only remaining possibility is that it is true."),
        ("When should I use contradiction?", "Use it when the statement says something does not exist, is irrational, or is infinite, because the negation then gives you a concrete object to work with."),
        ("Is proof by contradiction accepted by everyone?", "It is standard in mainstream mathematics. A small school of thought, constructive mathematics, restricts it, but it is not an issue in a discrete mathematics course."),
      ],
      references=[REF_ROSEN, "Hardy, G. H. A Mathematician's Apology. Cambridge University Press."])
