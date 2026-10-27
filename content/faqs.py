"""
FAQ question/answer pairs per page: plain text (no HTML entities).

This is the single source of truth. templates/_faq.html renders the visible
FAQ and content/schema.py renders the FAQPage JSON-LD from the same list, so the
structured data can never drift from what visitors read. Google requires
FAQPage markup to match the visible content.
"""
FAQS = {'algebraic-structures': [("What's the difference between a group and a monoid?",
                           'Both require an associative operation with an identity element. A group additionally '
                           'requires every element to have an inverse; a monoid does not.'),
                          ('Do the integers under multiplication form a group?',
                           'No. While multiplication is associative and 1 is the identity, most integers (e.g. 5) have '
                           'no integer multiplicative inverse, so the inverse requirement fails.'),
                          ('What makes a group abelian?',
                           'A group is abelian if its operation is commutative — a · b = b · a for every pair of '
                           'elements. The integers under addition are abelian; matrix multiplication generally is '
                           'not.')],
 'algorithms-complexity': [('What does O(n log n) mean in practice?',
                            'It describes runtime that grows faster than linear but much slower than quadratic — '
                            'typical of efficient sorting algorithms like merge sort. Doubling the input roughly '
                            'doubles the work plus a small log factor, not quadruples it.'),
                           ('Why does Big-O ignore constants?',
                            'Big-O describes growth trend at scale, not exact runtime. An algorithm that takes 100n '
                            'steps and one that takes 2n steps are both O(n), because what matters long-term is that '
                            'both scale linearly, not the specific multiplier.'),
                           ("What's the difference between best-case, average-case, and worst-case complexity?",
                            'Best-case is the fewest operations possible (e.g. searching finds the target '
                            'immediately). Worst-case is the most operations possible. Average-case estimates typical '
                            'performance across all possible inputs. Big-O usually refers to worst-case unless stated '
                            'otherwise.')],
 'automata': [("What's the difference between a DFA and an NFA?",
               'A DFA (Deterministic Finite Automaton) has exactly one transition per state per input symbol. An NFA '
               '(Nondeterministic) can have multiple, or zero, transitions for the same symbol. Every NFA has an '
               'equivalent DFA, just potentially with more states.'),
              ('What is a regular language?',
               'A regular language is any language (set of strings) that a finite automaton can recognize — '
               'equivalently, any language describable by a regular expression.'),
              ("Why can't a finite automaton count arbitrarily high?",
               "A finite automaton has a fixed, finite number of states, so it can't remember an unbounded count. "
               'Languages requiring unlimited counting (like "equal numbers of a\'s and b\'s") need a more powerful '
               'model, like a pushdown automaton.')],
 'boolean-algebra': [('What is a Sum of Products (SOP) expression?',
                      "SOP writes a boolean function as OR'd-together AND terms, one term per row of the truth table "
                      'where the output is 1. It can be read directly off any truth table without additional '
                      'simplification.'),
                     ("What do De Morgan's laws say?",
                      "De Morgan's laws state (A·B)̄ = Ā+B̄ and (A+B)̄ = Ā·B̄ — the complement of an AND becomes an "
                      "OR of complements, and vice versa. They're essential for simplifying and converting boolean "
                      'expressions.'),
                     ('Why is NAND called "functionally complete"?',
                      'Any boolean function — AND, OR, NOT, anything — can be built using only NAND gates. This '
                      'matters in circuit manufacturing, where using a single gate type simplifies production.')],
 'coding-theory': [('What is Hamming distance?',
                    "Hamming distance is the number of positions where two equal-length strings differ. It's the basic "
                    'measure of how "far apart" two codewords are, and directly determines how many errors a code can '
                    'detect or correct.'),
                   ('How many errors can a code correct?',
                    'A code with minimum Hamming distance d between any two codewords can correct up to ⌊(d-1)/2⌋ '
                    'errors and detect up to d-1 errors.'),
                   ('What does Hamming(7,4) mean?',
                    'Hamming(7,4) encodes 4 data bits into a 7-bit codeword by adding 3 parity bits at specific '
                    'positions, allowing any single-bit error to be both detected and automatically corrected.')],
 'counting': [('When should I use a permutation instead of a combination?',
               'Use a permutation, P(n,r), when the order of selection matters (like ranking 1st/2nd/3rd place). Use a '
               'combination, C(n,r), when only the selection itself matters, not the order (like picking a '
               'committee).'),
              ('What is the pigeonhole principle in simple terms?',
               'If you place more than n items into n boxes, at least one box must contain more than one item. It '
               'sounds obvious but proves surprisingly powerful results, like guaranteeing two people in a room of 367 '
               'share a birthday.'),
              ('How is C(n,r) related to P(n,r)?',
               'C(n,r) = P(n,r) / r!. A combination is a permutation with the ordering "divided out", since every '
               'group of r items can be arranged in r! different orders that a combination treats as identical.')],
 'functions': [('What does it mean for a function to be bijective?',
                'A bijective function is both injective (no two inputs share an output) and surjective (every codomain '
                'element is used). Bijective functions always have a well-defined inverse.'),
               ('Can a function be surjective but not injective?',
                'Yes. For example, f(x) = x² from all integers to non-negative integers is surjective (every '
                'non-negative integer is hit) but not injective (f(2) = f(-2) = 4).'),
               ('How do you find the inverse of a function?',
                "A function only has an inverse if it's bijective. To find it, simply reverse every input-output pair: "
                'if f maps a to b, then f⁻¹ maps b back to a.')],
 'graph-algorithms': [("What's the difference between BFS and DFS?",
                       'BFS (Breadth-First Search) explores level by level, finding the shortest path in unweighted '
                       'graphs. DFS (Depth-First Search) explores as deep as possible along one branch before '
                       'backtracking, useful for detecting cycles and exploring structure.'),
                      ("When does Dijkstra's algorithm not work?",
                       "Dijkstra's algorithm requires all edge weights to be non-negative. If a graph has negative "
                       'edge weights, use the Bellman-Ford algorithm instead.'),
                      ("What's the difference between Prim's and Kruskal's algorithm?",
                       "Both find a Minimum Spanning Tree. Prim's grows one connected tree by always adding the "
                       "cheapest edge from the current tree. Kruskal's instead considers all edges globally, sorted by "
                       "weight, adding any edge that doesn't create a cycle.")],
 'graph-theory': [("What's the difference between a path and a cycle?",
                   'A path is a sequence of edges connecting distinct vertices with no repeats. A cycle is like a path '
                   'but returns to its starting vertex, forming a closed loop.'),
                  ('What does it mean for a graph to be connected?',
                   "A graph is connected if there's a path between every pair of vertices — no vertex or group of "
                   'vertices is isolated from the rest of the graph.'),
                  ("What's a bipartite graph?",
                   "A bipartite graph's vertices split into two groups where every edge connects a vertex in one group "
                   'to a vertex in the other — never within the same group. Bipartite graphs are common in matching '
                   'problems (e.g. job assignments).')],
 'logic-circuits': [("What's the difference between a half adder and a full adder?",
                     "A half adder adds two single bits, producing a sum and carry, but can't accept an incoming "
                     'carry. A full adder adds three bits (two inputs plus a carry-in), making it possible to chain '
                     'adders together for multi-bit addition.'),
                    ('What does a multiplexer (MUX) do?',
                     'A multiplexer selects one of several input signals to pass through to a single output, based on '
                     'a select line. A 2-to-1 MUX picks between 2 inputs using 1 select bit.'),
                    ('How are logic circuits related to boolean algebra?',
                     'Every logic circuit is a physical implementation of a boolean expression. Simplifying the '
                     'boolean algebra before building the circuit directly reduces the number of gates needed.')],
 'matrices': [('Can you multiply any two matrices together?',
               'No. Matrix multiplication A × B requires the number of columns in A to equal the number of rows in B. '
               "The result has A's row count and B's column count."),
              ("What does it mean if a matrix's determinant is zero?",
               'A zero determinant means the matrix is singular — it has no inverse, and the linear system it '
               'represents either has no solution or infinitely many.'),
              ("What's the difference between a matrix and its transpose?",
               'The transpose flips a matrix over its main diagonal, turning rows into columns and columns into rows. '
               'A matrix that equals its own transpose is called symmetric.')],
 'number-theory': [('What is the Euclidean algorithm used for?',
                    'It efficiently finds the greatest common divisor (GCD) of two integers by repeated division, '
                    'without needing to factor either number — much faster than listing all divisors, especially for '
                    'large numbers.'),
                   ('What does it mean for two numbers to be coprime?',
                    'Two integers are coprime (relatively prime) if their GCD is 1 — they share no common factors '
                    'other than 1, even if neither number is prime itself (e.g. 8 and 9 are coprime).'),
                   ('What is the Chinese Remainder Theorem used for?',
                    'It solves systems of simultaneous congruences with pairwise coprime moduli, guaranteeing a unique '
                    "solution modulo the product of the moduli. It's used in cryptography, calendar calculations, and "
                    'error-correcting codes.')],
 'predicate-logic': [("What's the difference between ∀ and ∃?",
                      '∀x P(x) means P(x) is true for every x in the domain ("for all"). ∃x P(x) means P(x) is true '
                      'for at least one x ("there exists"). Negating one gives the other with the predicate negated.'),
                     ('How do you negate a quantified statement?',
                      '¬(∀x, P(x)) is equivalent to ∃x, ¬P(x), and ¬(∃x, P(x)) is equivalent to ∀x, ¬P(x). In words: '
                      '"not all" becomes "there exists one that isn\'t", and vice versa.'),
                     ('Does the order of nested quantifiers matter?',
                      'Yes. ∀x∃y P(x,y) generally means something different from ∃y∀x P(x,y). The first says "for '
                      'every x, some y works" (y can depend on x); the second says "some single y works for every '
                      'x".')],
 'probability': [("What's the difference between independent and mutually exclusive events?",
                  "Independent events don't affect each other's probability (P(A∩B) = P(A)·P(B)). Mutually exclusive "
                  "events can never both happen (P(A∩B) = 0). Two events with non-zero probability can't be both "
                  'independent and mutually exclusive at once.'),
                 ("What does Bayes' theorem actually do?",
                  'Bayes\' theorem lets you "flip" a conditional probability: given P(B|A), it computes P(A|B). It\'s '
                  'the mathematical basis for updating beliefs as new evidence arrives, used heavily in spam filters '
                  'and medical testing.'),
                 ('How do you calculate expected value?',
                  'Multiply each possible outcome by its probability, then sum the results. It represents the long-run '
                  "average value you'd expect if you repeated the experiment many times.")],
 'proofs': [('When should I use proof by contrapositive instead of direct proof?',
             'Use contrapositive when the direct implication is awkward to work with but its logical opposite (¬Q → '
             "¬P) simplifies nicely — common when the hypothesis involves a property that's hard to use directly, like "
             'evenness derived from a squared term.'),
            ("What's the difference between proof by contradiction and contrapositive?",
             'Contrapositive proves P → Q by proving ¬Q → ¬P directly. Contradiction assumes the entire statement '
             '(including P) is false and derives an impossibility, which is a more general technique that works even '
             'for statements without a clean if-then structure.'),
            ('Why does mathematical induction work?',
             'Induction proves a base case holds, then proves that truth at step n guarantees truth at step n+1. Since '
             'the base case is true, step 2 follows, which makes step 3 true, and so on for every natural number — '
             'like an infinite row of dominoes.')],
 'propositional-logic': [("What's the difference between a tautology and a contradiction?",
                          "A tautology is a formula that's true in every row of its truth table (e.g. P ∨ ¬P). A "
                          'contradiction is false in every row (e.g. P ∧ ¬P). Everything in between, true in some rows '
                          'and false in others, is called a contingency.'),
                         ('How many rows does a truth table have?',
                          'A truth table has 2ⁿ rows, where n is the number of distinct variables. Two variables give '
                          '4 rows, three variables give 8 rows, and so on.'),
                         ('Is P → Q the same as Q → P?',
                          'No. P → Q (if P then Q) is not logically equivalent to its converse Q → P. It IS equivalent '
                          'to its contrapositive, ¬Q → ¬P, which always has the same truth value.')],
 'recurrence-relations': [('What is a closed-form solution?',
                           'A closed-form solution computes any term of a sequence directly from its index n, without '
                           'needing to calculate every earlier term first — much faster than repeatedly applying the '
                           'recurrence.'),
                          ('What is a characteristic equation?',
                           'For a linear recurrence, substituting aₙ = rⁿ turns the recurrence into a polynomial '
                           'equation in r. The roots of this equation determine the structure of the closed-form '
                           'solution.'),
                          ('Why does algorithm analysis use recurrence relations?',
                           'Recursive algorithms naturally define their own runtime as a recurrence (e.g. merge sort: '
                           "T(n) = 2T(n/2) + n). Solving that recurrence gives the algorithm's actual time "
                           'complexity.')],
 'relations': [('What makes a relation an equivalence relation?',
                "A relation is an equivalence relation if it's simultaneously reflexive (every element relates to "
                'itself), symmetric (if a relates to b, b relates to a), and transitive (if a relates to b and b '
                'relates to c, a relates to c).'),
               ("What's the difference between a relation and a function?",
                'Every function is a relation, but not every relation is a function. A relation just pairs elements; a '
                'function additionally requires each input to map to exactly one output.'),
               ('What is the transitive closure of a relation?',
                'The transitive closure is the smallest relation that contains the original relation and is also '
                'transitive — found by repeatedly adding (a,c) whenever (a,b) and (b,c) are present, until nothing new '
                'can be added.')],
 'set-theory': [("What's the difference between A - B and B - A?",
                 'A - B keeps elements that are in A but not in B. B - A keeps elements that are in B but not in A. '
                 'These are generally different sets unless A and B are identical.'),
                ("What's the difference between union and intersection?",
                 'Union (A ∪ B) combines every element from both sets, no duplicates. Intersection (A ∩ B) keeps only '
                 'elements present in both sets simultaneously. Union is always at least as large as either individual '
                 'set; intersection is never larger than the smaller set.'),
                ('How many elements does a power set have?',
                 'The power set of a set with n elements has exactly 2ⁿ elements (subsets), including the empty set '
                 'and the set itself.')],
 'trees': [('How do I know if a graph is a tree?',
            "A graph is a tree if and only if it's connected and has exactly one fewer edge than vertices (|E| = |V| - "
            "1). Both conditions must hold; either alone isn't sufficient."),
           ("What's the difference between preorder and postorder traversal?",
            'Preorder visits the node itself first, then its left and right subtrees. Postorder visits both subtrees '
            'first and records the node last. Inorder sits in between, visiting left subtree, then node, then right '
            'subtree.'),
           ('What is a leaf node?',
            'A leaf is a node with no children — it sits at the "end" of a branch in the tree, with nothing beneath '
            'it.')]}

# --- Extra questions for pages that target specific search queries ---------
FAQS["propositional-logic"] += [
    ("What is a logic calculator?",
     "A logic calculator evaluates logical expressions built from AND, OR, NOT, implication and biconditional. This one builds a "
     "truth table for every combination of inputs, classifies a formula as a tautology, contradiction or contingency, checks whether "
     "two expressions are equivalent, and simplifies expressions."),
    ("What is the difference between propositional logic and predicate logic?",
     "Propositional logic combines whole statements with connectives such as AND and OR. Predicate logic adds variables and the "
     "quantifiers ∀ (for all) and ∃ (there exists) so you can talk about members of a domain. Use this page for truth tables and "
     "the predicate logic calculator for quantified statements."),
]
FAQS["predicate-logic"] += [
    ("How do I translate a sentence into predicate logic?",
     "Choose the domain, name the predicates, pick ∀ for words like “every” or “all” and ∃ for “some” or “there is”, then connect "
     "predicates with → under ∀ and with ∧ under ∃. The translation guide on this page walks through five examples."),
    ("How is a predicate logic calculator different from a logic calculator?",
     "A logic calculator works with propositions that are simply true or false and produces truth tables. A predicate logic "
     "calculator evaluates statements with quantifiers over a domain, such as ∀x P(x), which truth tables alone cannot express."),
]
FAQS["relations"] += [
    ("How do you find the transitive closure of a relation?",
     "Repeatedly add a pair (a, c) whenever (a, b) and (b, c) are already present, until no new pairs appear. Warshall's algorithm "
     "does this systematically by allowing one more intermediate element at a time. The guide on this page shows a full example."),
    ("What is the difference between a transitive relation and a transitive closure?",
     "A relation is transitive if it already contains every shortcut pair (a, c). The transitive closure is the smallest transitive "
     "relation that contains a given relation, found by adding the missing shortcut pairs."),
]
FAQS["boolean-algebra"] += [
    ("Which operators does this boolean expression calculator accept?",
     "AND, OR, NOT, XOR, NAND, NOR and XNOR written as words, or the symbols & | ! ^ and a trailing apostrophe for complement. "
     "Use parentheses to control the order of evaluation."),
    ("How does the calculator simplify a boolean expression?",
     "It evaluates the expression for every input combination, collects the minterms (rows where the output is 1), and minimises "
     "the sum of products with the Quine–McCluskey method, showing the grouping steps."),
]
FAQS["recurrence-relations"] += [
    ("How do I find a recurrence relation from a problem or sequence?",
     "Define a_n precisely, work out the first few terms by hand, then ask how the n-th case can be built from smaller cases by "
     "looking at the last step. Write that as an equation, add initial conditions, and check it against your hand-computed terms."),
    ("What is the difference between a recurrence relation and its closed form?",
     "A recurrence defines each term from earlier terms and needs initial conditions. A closed form gives a_n directly as a "
     "formula in n, so you can compute any term without calculating all the earlier ones."),
]

FAQS["predicate-logic-translator"] = [
    ("How do you translate an English sentence into predicate logic?",
     "Fix the domain, name a predicate for each group or property, choose ∀ for words like “all” and “every” or ∃ for “some” and "
     "“there is”, then join the predicates with → under ∀ and with ∧ under ∃. The translator applies these rules to the sentence you type."),
    ("Why does “all” use → but “some” use ∧?",
     "“All dogs are mammals” means if something is a dog then it is a mammal, so ∀x (Dog(x) → Mammal(x)). Using ∧ would claim "
     "everything is a dog. “Some cats are black” needs one thing that is both, so ∃x (Cat(x) ∧ Black(x)). Using → would be true "
     "whenever anything is not a cat."),
    ("Which sentences can the translator handle?",
     "Statements of the forms “All A are B”, “Some A are B”, “No A are B”, “Not all A are B”, “Exactly one A is B”, “There is an A that "
     "is B”, two-quantifier sentences such as “Every student has a mentor”, and simple verb statements such as “Every dog barks”. "
     "Anything else is reported as unsupported instead of being guessed."),
    ("Is the translation unique?",
     "No. Predicate names are conventions, and many formulas are logically equivalent. For example, “No A are B” can be written "
     "∀x (A(x) → ¬B(x)) or ¬∃x (A(x) ∧ B(x)). The translator shows the common equivalent form alongside its answer."),
]

FAQS["transitive-closure-calculator"] = [
    ("What is the transitive closure of a relation?",
     "It is the smallest transitive relation that contains the original: you keep every pair of R and add (a, c) whenever there is a chain "
     "from a to c. In a graph it is the “can reach” relation."),
    ("How do you find the transitive closure?",
     "Repeatedly add (a, c) whenever (a, b) and (b, c) are already present, until nothing new appears. Warshall's algorithm does this "
     "systematically by letting each element act in turn as the intermediate stop, which guarantees every chain is found."),
    ("What is the difference between the transitive closure and the reflexive-transitive closure?",
     "The reflexive-transitive closure is the transitive closure plus (a, a) for every element of the set. It means reachable in zero or more "
     "steps, while the transitive closure alone means reachable in one or more steps."),
    ("How is the transitive closure related to graphs?",
     "A relation on a set is a directed graph, with an arrow from a to b for each pair (a, b). Its transitive closure has an arrow from a to c "
     "exactly when there is a path from a to c, so it records reachability."),
]
