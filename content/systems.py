GUIDES = {}

GUIDES["boolean-algebra"] = {
 "intro": [
  "Boolean algebra works with variables that take the values 0 or 1 and the operations AND (written as a product), OR (a sum) and NOT (a prime or overbar). It is the same mathematics as propositional logic, written in the notation used for circuit design.",
  "Its practical purpose is minimisation: rewrite a function with fewer terms and literals, and the circuit that implements it is smaller, cheaper and faster.",
 ],
 "concepts": [
  ("The laws", "Identity: x + 0 = x and x·1 = x. Null: x + 1 = 1 and x·0 = 0. Idempotent: x + x = x. Complement: x + x′ = 1 and x·x′ = 0. Absorption: x + xy = x. De Morgan: (xy)′ = x′ + y′. Unlike ordinary algebra, both distributive laws hold, including `x + yz = (x + y)(x + z)`."),
  ("Canonical forms", "A minterm is a product containing every variable (complemented or not) that equals 1 for exactly one row of the truth table. The sum of products (SOP) ORs the minterms where the function is 1; the product of sums (POS) ANDs the maxterms where it is 0. They are written Σm(…) and ΠM(…)."),
  ("Minimisation", "A Karnaugh map (practical up to about four variables) arranges rows in Gray-code order so adjacent cells differ in one variable. Group adjacent 1s in rectangles of size 1, 2, 4 or 8; each group drops the variables that change inside it. The Quine–McCluskey method does the same systematically and handles more variables."),
  ("Duality and universal gates", "The dual of an expression swaps + with · and 0 with 1. NAND alone, or NOR alone, can build every Boolean function, which is why they are called universal gates."),
 ],
 "examples": [
  {"title": "Simplifying with the laws",
   "problem": "Simplify F = xy + xy′ + x′y.",
   "steps": ["Factor the first two terms: xy + xy′ = x(y + y′) = x.", "So F = x + x′y.", "Use the identity x + x′y = x + y (when x = 1 the first term already covers it; when x = 0 the term reduces to y)."],
   "answer": "F = x + y. A truth table confirms F is 1 for 11, 10 and 01."},
  {"title": "Reading a function from its minterms",
   "problem": "Simplify F(A, B, C) = Σm(1, 3, 5, 7).",
   "steps": ["The minterms are 001, 011, 101 and 111.", "In every one of them C = 1, and A and B take all four combinations.", "On a K-map these four cells form one group of four, which eliminates A and B."],
   "answer": "F = C."},
 ],
 "mistakes": [
  "Applying ordinary algebra: x + yz is not equal to (x + y)z, although x + yz = (x + y)(x + z) is valid.",
  "Mis-writing a minterm. For three variables, minterm 5 is 101, which is AB′C.",
  "Grouping K-map cells in sizes that are not powers of two, or forgetting that the edges wrap around.",
  "Treating don't-care cells as ones that must be covered.",
  "Applying De Morgan's law without swapping AND and OR.",
 ],
 "applications": [
  "Digital design: a minimised expression means fewer gates, lower cost and shorter delay.",
  "Programming: simplifying complicated conditions and reasoning about bitwise operations.",
  "FPGA and chip synthesis tools automatically minimise Boolean logic before layout.",
 ],
 "practice": [
  ("Simplify x + x′y.", "x + y."),
  ("How many different Boolean functions of 3 variables are there?", "2^(2³) = 256."),
  ("Which minterm number is A′BC, with A as the most significant bit?", "011 in binary, which is minterm 3."),
 ],
}

GUIDES["logic-circuits"] = {
 "intro": [
  "Logic gates build Boolean functions in hardware. In a combinational circuit the output depends only on the current inputs, and a handful of such blocks (adders, subtractors, multiplexers) are the foundation of every processor's arithmetic unit.",
 ],
 "concepts": [
  ("Gates", "AND, OR and NOT are the basic gates; NAND, NOR, XOR and XNOR are common combinations. NAND and NOR are universal: any circuit can be built from only one of them."),
  ("The half adder and the full adder", "A half adder adds two bits: Sum = A ⊕ B and Carry = A·B. A full adder adds A, B and a carry-in: `Sum = A ⊕ B ⊕ Cin` and `Cout = AB + Cin(A ⊕ B)`. It can be built from two half adders and an OR gate."),
  ("Subtractors", "A half subtractor computes A − B: Difference = A ⊕ B and Borrow = A′B. A full subtractor adds a borrow-in: `Diff = A ⊕ B ⊕ Bin` and `Bout = A′B + (A ⊕ B)′·Bin`."),
  ("Multiplexers and ripple-carry adders", "A 2ᵏ-to-1 multiplexer uses k select lines to route one of 2ᵏ inputs to the output. Chaining n full adders makes an n-bit ripple-carry adder; the carry must travel through every stage, so delay grows with n, which carry-lookahead logic reduces."),
 ],
 "examples": [
  {"title": "One full adder",
   "problem": "Add A = 1, B = 1 and Cin = 1.",
   "steps": ["Sum = 1 ⊕ 1 ⊕ 1 = 1.", "Cout = AB + Cin(A ⊕ B) = 1 + 1·0 = 1."],
   "answer": "Sum 1 and carry 1, which is binary 11 = 3."},
  {"title": "A 4-bit ripple-carry addition",
   "problem": "Add 0110 (6) and 0111 (7).",
   "steps": ["Bit 0: 0 + 1 + 0 gives sum 1, carry 0.", "Bit 1: 1 + 1 + 0 gives sum 0, carry 1.", "Bit 2: 1 + 1 + 1 gives sum 1, carry 1.", "Bit 3: 0 + 0 + 1 gives sum 1, carry 0."],
   "answer": "1101, which is 13."},
 ],
 "mistakes": [
  "Confusing sum and carry. The half-adder carry is AND, not OR.",
  "Forgetting that a full adder has three inputs.",
  "Writing the borrow as AB′ instead of A′B.",
  "Ignoring propagation delay when judging how fast a ripple adder is.",
  "Mixing up the order of select lines when wiring a multiplexer.",
 ],
 "applications": [
  "Processor arithmetic units are built from adders, and subtraction is done by adding the two's complement.",
  "Decoders select memory rows, and multiplexers route data buses.",
  "FPGA lookup tables are small multiplexer trees that realise any truth table of a few inputs.",
 ],
 "practice": [
  ("What are the half-adder outputs for A = 1 and B = 1?", "Sum 0 and carry 1."),
  ("How many full adders does an 8-bit ripple-carry adder need?", "8."),
  ("How many select lines does an 8-to-1 multiplexer need?", "3."),
 ],
}

GUIDES["algebraic-structures"] = {
 "intro": [
  "An algebraic structure is a set together with operations that obey stated rules. Adding more rules gives stronger structures: semigroups, monoids and groups. Groups capture symmetry and underlie modern cryptography.",
 ],
 "concepts": [
  ("Closure, associativity, identity, inverses", "A semigroup has a closed, associative operation. A monoid also has an identity element. A group also has an inverse for every element. If the operation is commutative as well, the group is abelian."),
  ("Reading a Cayley table", "A Cayley table lists a ∘ b for all pairs. Closure holds when every entry is in the set. The identity is the element whose row and column repeat the headers. In a group each element appears exactly once in every row and column, so the table is a Latin square."),
  ("Subgroups, order and Lagrange's theorem", "A subgroup is a subset that is itself a group. Lagrange's theorem says the size of a subgroup divides the size of the group, and so does the order of any element. A cyclic group is generated by a single element."),
  ("Common examples", "(ℤ, +) is a group; (ℤ, ·) is only a monoid; (ℤₙ, +) is a cyclic group; the non-zero residues modulo a prime p form a group under multiplication; strings under concatenation form a monoid; permutations of n ≥ 3 objects form a non-abelian group."),
 ],
 "examples": [
  {"title": "Addition modulo 4",
   "problem": "Analyse ({0,1,2,3}, + mod 4).",
   "steps": ["The identity is 0. Inverses: 0 ↔ 0, 1 ↔ 3, 2 ↔ 2.", "It is commutative, so the group is abelian.", "Starting from 1 we get 1, 2, 3, 0, so 1 generates the group (and so does 3).", "The subset {0, 2} is a subgroup of order 2, which divides 4."],
   "answer": "A cyclic abelian group of order 4."},
  {"title": "Multiplication modulo 4 versus modulo 5",
   "problem": "Is ({0,1,2,3}, × mod 4) a group? What about ({1,2,3,4}, × mod 5)?",
   "steps": ["Modulo 4 the identity is 1, but 0 has no inverse, and 2·x gives only 0 or 2, never 1, so 2 has no inverse either.", "Modulo 5 every element has an inverse: 1 ↔ 1, 2 ↔ 3, 4 ↔ 4."],
   "answer": "The first is only a monoid. The second is a group."},
 ],
 "mistakes": [
  "Assuming closure without checking every pair. The odd integers are not closed under addition.",
  "Assuming commutativity.",
  "Confusing the identity with 0. It is 0 for addition and 1 for multiplication.",
  "Forgetting that 0 has no multiplicative inverse, which is why the multiplicative group uses non-zero residues.",
  "Testing associativity on a few examples. For a finite structure, a complete check needs every triple.",
 ],
 "applications": [
  "Diffie–Hellman key exchange and elliptic-curve cryptography work in finite groups, and RSA works in the units modulo n.",
  "Error-correcting codes use finite fields built from the same ideas.",
  "Symmetry groups describe molecules, crystals and puzzles such as the Rubik's cube.",
 ],
 "practice": [
  ("Is (ℤ, −) a group?", "No. Subtraction is not associative: (5 − 3) − 1 = 1, but 5 − (3 − 1) = 3."),
  ("How many generators does (ℤ₆, +) have?", "Two: 1 and 5, the residues coprime to 6 (φ(6) = 2)."),
  ("Can a group of order 12 have a subgroup of order 5?", "No. By Lagrange's theorem 5 does not divide 12."),
 ],
}

GUIDES["algorithms-complexity"] = {
 "intro": [
  "Big-O notation describes how running time or memory grows with input size while ignoring constant factors. It lets you compare algorithms before running them and explains why some approaches stop working as data grows.",
 ],
 "concepts": [
  ("Big-O, Ω and Θ", "f(n) = O(g(n)) means f(n) ≤ c·g(n) for some constant c and all large n. Ω gives a lower bound and Θ a tight bound. Drop constants and lower-order terms: 3n² + 10n + 7 = Θ(n²)."),
  ("The growth hierarchy", "From slow to fast: 1, log n, √n, n, n log n, n², n³, 2ⁿ, n!. At n = 20 these are about 4.3 for log₂ n, 400 for n², roughly 1.05 million for 2ⁿ, and about 2.4 × 10¹⁸ for n!."),
  ("Analysing loops and recursion", "A single loop is O(n), nested loops O(n²), and a loop that halves its range O(log n). The recurrence T(n) = 2T(n/2) + n gives O(n log n), and T(n) = T(n/2) + 1 gives O(log n). Best, worst and average cases can differ."),
  ("Searching and sorting", "Binary search needs sorted data and takes O(log n). Bubble sort is O(n²) in the worst case. Any comparison-based sort needs Ω(n log n) comparisons in the worst case, which merge sort achieves."),
 ],
 "examples": [
  {"title": "Tracing binary search",
   "problem": "Find 23 in [3, 8, 12, 17, 23, 31, 45, 52] (indices 0–7).",
   "steps": ["lo = 0, hi = 7, mid = 3: 17 < 23, so lo = 4.", "mid = 5: 31 > 23, so hi = 4.", "mid = 4: 23 found."],
   "answer": "Found at index 4 after 3 comparisons. The worst case for 8 items is ⌊log₂ 8⌋ + 1 = 4."},
  {"title": "Tracing bubble sort",
   "problem": "Sort [5, 1, 4, 2].",
   "steps": ["Pass 1: 5 bubbles to the end, giving [1, 4, 2, 5] after 3 swaps.", "Pass 2: 4 and 2 swap, giving [1, 2, 4, 5].", "Pass 3 makes no swaps, so the list is sorted.",
             "Total swaps = 4, equal to the number of inversions (5>1, 5>4, 5>2, 4>2)."],
   "answer": "[1, 2, 4, 5], using exactly one swap per inversion."},
 ],
 "mistakes": [
  "Treating Big-O as an exact running time, or as meaning “worst case” only. It is an upper bound that can describe any case.",
  "Leaving constants or lower-order terms in the final answer.",
  "Using binary search on unsorted data.",
  "Assuming a smaller Big-O is always faster. For small inputs, constants can dominate.",
 ],
 "applications": [
  "Choosing data structures: a hash map offers O(1) average lookups, a balanced tree O(log n).",
  "Capacity planning: whether a feature that works on 1,000 rows will work on 10 million.",
  "Cryptography relies on problems whose best-known attacks take exponential time.",
 ],
 "practice": [
  ("What is the Big-O of 5n³ + 2n² + 100?", "O(n³)."),
  ("What is the most comparisons binary search needs on 1,000,000 sorted items?", "⌊log₂ 1,000,000⌋ + 1 = 19 + 1 = 20."),
  ("Which grows faster, n² or 2ⁿ?", "2ⁿ. They are equal at n = 4 (both 16), and 2ⁿ is larger for every n ≥ 5."),
 ],
}

GUIDES["automata"] = {
 "intro": [
  "Finite automata are the simplest model of computation: a machine with finitely many states that reads a string one symbol at a time and finally accepts or rejects. The languages they recognise are the regular languages, the same ones described by regular expressions.",
 ],
 "concepts": [
  ("Deterministic finite automata", "A DFA is a 5-tuple (Q, Σ, δ, q₀, F): states, alphabet, transition function, start state and accepting states. From every state there is exactly one transition for every symbol, and the machine accepts if it ends in a state of F. Missing transitions are usually sent to a dead state."),
  ("Nondeterministic automata", "An NFA may have several, zero or ε-transitions from a state, and accepts if some path leads to an accepting state. Every NFA can be converted to a DFA by the subset construction (possibly with up to 2ⁿ states), so NFAs are not more powerful, only sometimes more compact."),
  ("What regular languages can and cannot do", "Regular languages are closed under union, concatenation, star, complement and intersection. The pumping lemma shows that {aⁿbⁿ} is not regular: a machine with finite memory cannot count without bound. That is why regular expressions cannot match balanced parentheses."),
  ("Designing a DFA", "Decide what the machine must remember. Parity of 1s needs 2 states. “Ends with 01” needs 3, tracking how much of 01 has just been seen. “Divisible by k” needs k states, one for each remainder."),
 ],
 "examples": [
  {"title": "Even number of 1s",
   "problem": "Design a DFA over {0, 1} accepting strings with an even number of 1s, and run 1011 and 1001.",
   "steps": ["States E (start, accepting) and O. A 0 keeps the state; a 1 switches it.", "1011: E → O → O → E → O, which ends in O (three 1s) and is rejected.", "1001: E → O → O → O → E, which ends in E (two 1s) and is accepted."],
   "answer": "1011 is rejected and 1001 is accepted."},
  {"title": "Strings ending in 01",
   "problem": "Design a DFA for binary strings ending in 01.",
   "steps": ["q0: no progress; q1: last symbol was 0; q2 (accepting): last two symbols were 01.", "Transitions: q0 –0→ q1, q0 –1→ q0; q1 –0→ q1, q1 –1→ q2; q2 –0→ q1, q2 –1→ q0.", "Input 1101 ends in q2 (accepted); input 0100 ends in q1 (rejected)."],
   "answer": "The three-state DFA above accepts exactly the strings that end in 01."},
 ],
 "mistakes": [
  "Leaving out a transition for some symbol in a DFA.",
  "Marking the wrong states as accepting. If the start state is accepting, the empty string is accepted.",
  "Believing NFAs recognise more languages than DFAs.",
  "Forgetting to consider the empty string.",
  "Expecting a finite automaton to recognise balanced parentheses or aⁿbⁿ.",
 ],
 "applications": [
  "Lexical analysis in compilers and regular-expression engines are based on finite automata.",
  "Protocols and user interfaces are specified as state machines, for example TCP connection states.",
  "Hardware sequence detectors and control units are finite-state machines.",
 ],
 "practice": [
  ("What language does a one-state automaton that is both start and accepting, with self-loops on every symbol, accept?", "All strings over the alphabet (Σ*)."),
  ("How many states does a DFA for “contains the substring 11” need?", "Three: no progress, seen one 1, and seen 11 (accepting, with loops on both symbols)."),
  ("What is the fewest states of a DFA over {a} accepting strings whose length is divisible by 3?", "Three."),
 ],
}

GUIDES["coding-theory"] = {
 "intro": [
  "Coding theory is about sending data reliably over noisy channels. The idea is to add structured redundancy so that errors can be detected or even corrected. Hamming distance measures how different two codewords are, and it determines how many errors a code can handle.",
 ],
 "concepts": [
  ("Hamming distance", "The Hamming distance between two equal-length strings is the number of positions where they differ. A code with minimum distance d can detect up to d − 1 errors and correct up to ⌊(d − 1)/2⌋ errors."),
  ("Parity bits", "An even-parity bit is chosen so the total number of 1s is even. It detects any odd number of flipped bits but cannot correct, and it misses an even number of flips. It gives minimum distance 2."),
  ("The Hamming(7,4) code", "Four data bits plus three parity bits form a 7-bit codeword with minimum distance 3, so any single-bit error can be corrected. In the standard layout the parity bits sit at positions 1, 2 and 4, and each covers the positions whose binary index includes that bit. The syndrome, read as a binary number, is the position of the error."),
  ("Efficiency and perfect codes", "More redundancy means more protection but a lower rate; Hamming(7,4) has rate 4/7. It is a perfect code: 2⁴ codewords × (1 + 7) single-error patterns fill all 2⁷ words. Real systems use stronger codes such as CRC, Reed–Solomon and LDPC."),
 ],
 "examples": [
  {"title": "A Hamming distance",
   "problem": "Find the distance between 10110 and 11100.",
   "steps": ["Compare position by position: 1/1 same, 0/1 differ, 1/1 same, 1/0 differ, 0/0 same."],
   "answer": "Distance 2."},
  {"title": "Encoding and correcting with Hamming(7,4)",
   "problem": "Encode data bits d₁d₂d₃d₄ = 1011 using the layout p₁ p₂ d₁ p₄ d₂ d₃ d₄, then correct a received word with position 6 flipped.",
   "steps": ["p₁ covers positions 1, 3, 5, 7: d₁ + d₂ + d₄ = 2, so p₁ = 0.", "p₂ covers 2, 3, 6, 7: d₁ + d₃ + d₄ = 3, so p₂ = 1.", "p₄ covers 4, 5, 6, 7: d₂ + d₃ + d₄ = 2, so p₄ = 0. Codeword: 0110011.",
             "Received 0110001: check 1 (positions 1,3,5,7) is even → 0; check 2 (2,3,6,7) is odd → 1; check 4 (4,5,6,7) is odd → 1.", "Syndrome 110 in binary is 6, so flip bit 6 to restore 0110011."],
   "answer": "Codeword 0110011; the syndrome 6 identifies and fixes the error."},
 ],
 "mistakes": [
  "Thinking a parity bit can correct errors. It only detects an odd number of them.",
  "Misplacing parity bits. In Hamming codes they sit at positions 1, 2, 4, 8, and so on.",
  "Confusing detection (d − 1) with correction (⌊(d − 1)/2⌋).",
  "Expecting Hamming(7,4) to handle two errors. It may silently “correct” to the wrong codeword.",
  "Comparing strings of different lengths. Hamming distance is undefined for them.",
 ],
 "applications": [
  "ECC memory and storage systems use Hamming-style and Reed–Solomon codes to survive bit flips.",
  "Networking uses CRC checks to detect corrupted frames.",
  "QR codes and optical discs include error-correcting codes so damaged areas can still be read.",
 ],
 "practice": [
  ("A code has minimum distance 5. How many errors can it detect and correct?", "Detect 4 and correct 2."),
  ("Add an even-parity bit to 1101001.", "It has four 1s, so append 0: 11010010."),
  ("What is the rate of Hamming(7,4)?", "4/7 ≈ 0.571."),
 ],
}
