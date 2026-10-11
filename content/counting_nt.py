GUIDES = {}

GUIDES["counting"] = {
 "intro": [
  "Counting, or combinatorics, answers “how many?” without listing every case. Two rules, the sum rule and the product rule, cover a surprising amount, and permutations and combinations handle the rest.",
  "The real skill is deciding two things: does order matter, and is repetition allowed? Once those are settled the formula follows.",
 ],
 "concepts": [
  ("Sum and product rules", "If you can do task A in m ways or task B in n ways, and they cannot both happen, there are m + n ways in total. If you do one task and then another, there are m · n ways. When cases overlap, use inclusion–exclusion to avoid counting twice."),
  ("Permutations", "Ordered arrangements of r items from n: `P(n, r) = n! / (n − r)!`. Arranging all n gives n!. With repeated items divide by the repeats: the letters of MISSISSIPPI can be arranged in `11! / (4!·4!·2!) = 34,650` ways."),
  ("Combinations", "Unordered selections: `C(n, r) = n! / (r!(n − r)!) = P(n, r) / r!`. Useful facts: `C(n, r) = C(n, n − r)`, Pascal's rule `C(n, r) = C(n−1, r−1) + C(n−1, r)`, and each row of Pascal's triangle sums to 2ⁿ. Choosing r items with repetition from n types gives `C(n + r − 1, r)` (stars and bars)."),
  ("The pigeonhole principle", "If more than k items are placed in k boxes, some box holds at least ⌈items / k⌉ of them. It proves that something must exist without saying which item or box it is."),
 ],
 "examples": [
  {"title": "Order matters or it does not",
   "problem": "From 8 people, choose a 3-person committee. Then count the ways to pick a president, vice-president and treasurer from the 8.",
   "steps": ["A committee is unordered: C(8, 3) = 56.", "Officers are ordered, so swapping two people gives a different outcome: P(8, 3) = 8·7·6 = 336.", "Consistency check: 56 committees × 3! orderings = 336."],
   "answer": "56 committees and 336 ways to assign the three offices."},
  {"title": "Repeated letters and the pigeonhole principle",
   "problem": "(a) Arrangements of the letters in LEVEL. (b) The least number of people among 25 who must share a birth month.",
   "steps": ["(a) LEVEL has 5 letters with L twice and E twice: 5! / (2!·2!) = 120 / 4 = 30.", "(b) 25 people in 12 month-boxes: ⌈25 / 12⌉ = 3."],
   "answer": "(a) 30 arrangements. (b) At least 3 people share a month."},
 ],
 "mistakes": [
  "Using permutations when order does not matter, or the reverse. Ask whether swapping two chosen items gives a different outcome.",
  "Adding when you should multiply. “Then” usually means multiply; “or” means add.",
  "Counting overlapping cases twice without subtracting the overlap.",
  "Forgetting that 0! = 1 and C(n, 0) = C(n, n) = 1.",
 ],
 "applications": [
  "Password strength: 8 characters from 62 symbols allow 62⁸ ≈ 2.18 × 10¹⁴ possibilities.",
  "Classical probability is favorable outcomes over total outcomes, and both are counted combinatorially.",
  "Counting subsets (2ⁿ) or orderings (n!) shows why brute-force search explodes as inputs grow.",
 ],
 "practice": [
  ("How many 5-card hands can be dealt from a 52-card deck?", "C(52, 5) = 2,598,960."),
  ("In how many ways can 6 people sit in a row? Around a circular table?", "6! = 720 in a row; (6 − 1)! = 120 around a circle, since rotations are the same seating."),
  ("How many binary strings of length 10 contain exactly three 1s?", "C(10, 3) = 120."),
 ],
}

GUIDES["number-theory"] = {
 "intro": [
  "Number theory studies the integers: divisibility, primes, greatest common divisors and congruences. It looks old-fashioned, yet it powers RSA encryption, hash tables, checksums and pseudo-random generators.",
  "Almost everything rests on the division algorithm: for integers a and b > 0 there are unique q and r with a = bq + r and 0 ≤ r < b. The Euclidean algorithm is just that statement applied repeatedly.",
 ],
 "concepts": [
  ("Divisibility and primes", "a divides b when b = ak for some integer k. A prime has exactly two positive divisors. Every integer greater than 1 factors into primes in exactly one way (the Fundamental Theorem of Arithmetic), and to test whether n is prime you only need to try divisors up to √n."),
  ("GCD, LCM and the Euclidean algorithm", "`gcd(a, b) = gcd(b, a mod b)`; stop when the remainder is 0. The number of steps grows only logarithmically. Also `lcm(a, b) = ab / gcd(a, b)`. Bézout's identity says gcd(a, b) = ax + by for some integers x and y, and the extended Euclidean algorithm finds them."),
  ("Modular arithmetic", "`a ≡ b (mod m)` means m divides a − b. You can add, subtract and multiply congruences freely. Division is only possible when the divisor has an inverse: a has an inverse modulo m exactly when gcd(a, m) = 1, and the extended Euclidean algorithm computes it."),
  ("CRT, Fermat and Euler", "Chinese Remainder Theorem: if the moduli are pairwise coprime, the system x ≡ aᵢ (mod mᵢ) has a unique solution modulo their product. Fermat: if p is prime and p does not divide a, then `a^(p−1) ≡ 1 (mod p)`. Euler generalises this: if gcd(a, n) = 1 then `a^φ(n) ≡ 1 (mod n)`, where φ(n) counts the integers from 1 to n that are coprime to n."),
 ],
 "examples": [
  {"title": "GCD, LCM and a Bézout combination",
   "problem": "Find gcd(252, 198), lcm(252, 198), and integers x, y with 252x + 198y = gcd.",
   "steps": ["252 = 1·198 + 54", "198 = 3·54 + 36", "54 = 1·36 + 18", "36 = 2·18 + 0, so the gcd is 18.",
             "lcm = 252·198 / 18 = 2772.", "Back-substitute: 18 = 54 − 36 = 54 − (198 − 3·54) = 4·54 − 198 = 4(252 − 198) − 198 = 4·252 − 5·198.", "Check: 1008 − 990 = 18."],
   "answer": "gcd = 18, lcm = 2772, and 18 = 4·252 + (−5)·198."},
  {"title": "A Chinese Remainder system",
   "problem": "Solve x ≡ 2 (mod 3), x ≡ 3 (mod 5), x ≡ 2 (mod 7).",
   "steps": ["From the first two: 8 satisfies both (8 mod 3 = 2, 8 mod 5 = 3), so x ≡ 8 (mod 15).",
             "Write x = 8 + 15t. Modulo 7 this is 1 + t, and we need 2, so t ≡ 1.", "Then x = 23, unique modulo 3·5·7 = 105."],
   "answer": "x ≡ 23 (mod 105)."},
 ],
 "mistakes": [
  "Treating 1 as prime. Excluding it is what makes prime factorization unique.",
  "Cancelling a factor from both sides of a congruence when it shares a factor with the modulus: 2·3 ≡ 2·0 (mod 6), yet 3 ≢ 0 (mod 6).",
  "Using Fermat's little theorem when the modulus is composite or when p divides a.",
  "Mixing up gcd and lcm. The gcd never exceeds the smaller number, and gcd × lcm = ab.",
 ],
 "applications": [
  "RSA: encryption is modular exponentiation, and the private exponent is a modular inverse modulo φ(n).",
  "Check digits (ISBN, credit-card Luhn check) and hash-table indexing use modular arithmetic.",
  "Finding when two repeating events coincide is a least-common-multiple problem.",
 ],
 "practice": [
  ("Find the inverse of 7 modulo 40.", "23, because 7·23 = 161 = 4·40 + 1."),
  ("Compute 3¹⁰⁰ mod 7.", "By Fermat 3⁶ ≡ 1, and 100 = 6·16 + 4, so 3¹⁰⁰ ≡ 3⁴ = 81 ≡ 4 (mod 7)."),
  ("What is φ(36)?", "36·(1 − 1/2)·(1 − 1/3) = 12."),
 ],
}

GUIDES["proofs"] = {
 "intro": [
  "A proof is a logical argument that a statement is true in every case. Checking examples can never prove a universal claim, but a single counterexample can disprove one. Learning to prove is largely learning to choose a technique and then justify each step.",
 ],
 "concepts": [
  ("Direct proof", "Assume the hypothesis and deduce the conclusion from definitions and known facts. A typical opening is “Let n be even, so n = 2k for some integer k.”"),
  ("Contrapositive", "To prove P → Q, prove the equivalent statement ¬Q → ¬P. It works well when the negated conclusion gives you something concrete to compute with."),
  ("Contradiction", "Assume the statement is false and derive something impossible. Classic examples are the irrationality of √2 and the infinitude of primes."),
  ("Induction", "Prove a base case, assume the claim for k (the inductive hypothesis), and prove it for k + 1. Strong induction assumes all earlier cases. Induction works because every natural number is reached by repeatedly adding one, like toppling dominoes."),
 ],
 "examples": [
  {"title": "Induction: the sum of the first n integers",
   "problem": "Prove 1 + 2 + … + n = n(n + 1)/2 for all n ≥ 1.",
   "steps": ["Base case n = 1: the left side is 1 and the right side is 1·2/2 = 1.",
             "Hypothesis: assume 1 + … + k = k(k + 1)/2.",
             "Step: 1 + … + k + (k + 1) = k(k + 1)/2 + (k + 1) = (k + 1)(k/2 + 1) = (k + 1)(k + 2)/2."],
   "answer": "The formula holds for n = k + 1 whenever it holds for k, so it holds for all n ≥ 1."},
  {"title": "Contrapositive: squares and parity",
   "problem": "Prove that if n² is even then n is even.",
   "steps": ["The contrapositive is: if n is odd then n² is odd.", "Let n = 2k + 1. Then n² = 4k² + 4k + 1 = 2(2k² + 2k) + 1, which is odd."],
   "answer": "The contrapositive is proved, so the original statement is true."},
 ],
 "mistakes": [
  "Proof by example. n² + n + 41 is prime for n = 0,…,39, yet for n = 40 it equals 41².",
  "Circular reasoning, such as assuming the statement for n + 1 inside an induction step.",
  "Forgetting the base case, or checking one that does not match the claim.",
  "Never using the inductive hypothesis, which usually means the argument is not really induction.",
  "Confusing the converse with the contrapositive.",
 ],
 "applications": [
  "Loop invariants and the correctness of recursive functions are inductive arguments.",
  "Proofs of runtime and optimality, such as greedy exchange arguments, support algorithm design.",
  "Security reductions prove that breaking a system would solve a problem believed to be hard.",
 ],
 "practice": [
  ("Prove or disprove: for every integer n, n² + n is even.", "True. n² + n = n(n + 1) is a product of consecutive integers, and one of them is even."),
  ("What are the three parts of an induction proof?", "The base case, the inductive hypothesis, and the inductive step."),
  ("Give a counterexample to “every prime is odd”.", "n = 2."),
 ],
}

GUIDES["probability"] = {
 "intro": [
  "Discrete probability deals with a finite or countable set of outcomes. When outcomes are equally likely, the probability of an event is the number of favorable outcomes divided by the total, so counting is the main tool.",
  "Conditional probability, independence, Bayes' theorem and expectation extend this to reasoning when you have partial information.",
 ],
 "concepts": [
  ("Sample spaces and the basic rules", "The sample space S is the set of all outcomes and an event is a subset. Probabilities satisfy 0 ≤ P(E) ≤ 1, P(S) = 1, `P(E′) = 1 − P(E)` and `P(A ∪ B) = P(A) + P(B) − P(A ∩ B)`."),
  ("Conditional probability and independence", "`P(A | B) = P(A ∩ B) / P(B)`. Events are independent when `P(A ∩ B) = P(A)·P(B)`, equivalently P(A | B) = P(A). Independent is not the same as mutually exclusive: two mutually exclusive events with positive probability are always dependent."),
  ("Bayes' theorem", "`P(A | B) = P(B | A)·P(A) / P(B)`, where `P(B) = P(B | A)·P(A) + P(B | A′)·P(A′)`. It reverses the direction of conditioning, and it shows why the base rate of A matters."),
  ("Expectation and variance", "`E[X] = Σ x·P(x)`. Expectation is linear: E[X + Y] = E[X] + E[Y] even when X and Y are dependent. `Var(X) = E[X²] − (E[X])²`. A fair die has E = 3.5 and Var = 35/12."),
 ],
 "examples": [
  {"title": "Counting outcomes with two dice",
   "problem": "Find P(sum = 8) for two fair dice, and P(sum = 8 | first die is 3).",
   "steps": ["There are 36 equally likely outcomes.", "Sum 8 occurs for (2,6), (3,5), (4,4), (5,3), (6,2): five outcomes.",
             "If the first die is 3, the second must be 5, which is one of the six equally likely values."],
   "answer": "P(sum = 8) = 5/36 and P(sum = 8 | first = 3) = 1/6."},
  {"title": "Bayes' theorem and the base rate",
   "problem": "A condition affects 1% of people. A test is positive for 95% of those who have it and for 5% of those who do not. What is P(condition | positive)?",
   "steps": ["Numerator: 0.95 × 0.01 = 0.0095.", "P(positive) = 0.95 × 0.01 + 0.05 × 0.99 = 0.0095 + 0.0495 = 0.059.", "Divide: 0.0095 / 0.059 ≈ 0.161."],
   "answer": "About 16.1%. Most positive results are false alarms because the condition is rare."},
 ],
 "mistakes": [
  "Base-rate neglect: treating P(positive | condition) as if it were P(condition | positive).",
  "Multiplying probabilities of events that are not independent.",
  "The gambler's fallacy: past independent outcomes do not change the next one.",
  "Equating “mutually exclusive” with “independent”.",
  "Adding probabilities of overlapping events without subtracting the intersection.",
 ],
 "applications": [
  "Naive Bayes classifiers, used in spam filtering, apply Bayes' theorem to word frequencies.",
  "Randomized algorithms and hashing are analysed with expected values, for example the expected number of collisions.",
  "Reliability engineering and A/B testing depend on independence and conditional probability.",
 ],
 "practice": [
  ("What is the probability of at least one head in 3 fair coin flips?", "1 − (1/2)³ = 7/8."),
  ("What is the expected value of a fair six-sided die?", "3.5."),
  ("If P(A) = 0.4, P(B) = 0.5 and A, B are independent, what is P(A ∪ B)?", "0.4 + 0.5 − 0.4·0.5 = 0.7."),
 ],
}

GUIDES["recurrence-relations"] = {
 "intro": [
  "A recurrence relation defines each term of a sequence from earlier terms, together with initial conditions. Recurrences arise when analysing recursive algorithms (merge sort satisfies T(n) = 2T(n/2) + n), in counting problems, and in finance.",
  "Solving a recurrence means finding a closed form, so you can compute any term directly and see how fast the sequence grows.",
 ],
 "concepts": [
  ("Recurrences and initial conditions", "The recurrence `aₙ = 2aₙ₋₁ + 1` with `a₀ = 0` produces 0, 1, 3, 7, 15, …, which is 2ⁿ − 1. Without the initial condition there is a whole family of solutions."),
  ("First-order linear recurrences", "For `aₙ = r·aₙ₋₁ + d` with r ≠ 1, the closed form is `aₙ = rⁿ(a₀ + d/(r − 1)) − d/(r − 1)`. For r = 1 it is simply `a₀ + n·d`. The constant −d/(r − 1) is the fixed point of the recurrence."),
  ("Second-order linear homogeneous recurrences", "For `aₙ = c₁aₙ₋₁ + c₂aₙ₋₂`, solve the characteristic equation `x² − c₁x − c₂ = 0`. Distinct roots r₁, r₂ give `aₙ = α·r₁ⁿ + β·r₂ⁿ`; a repeated root r gives `aₙ = (α + βn)·rⁿ`. The constants come from the two initial conditions."),
  ("Fibonacci and growth rates", "The Fibonacci recurrence has roots φ = (1 + √5)/2 ≈ 1.618 and ψ = (1 − √5)/2, so `Fₙ = (φⁿ − ψⁿ)/√5`. The dominant root controls the long-run growth, which is exponential."),
 ],
 "examples": [
  {"title": "A first-order recurrence",
   "problem": "Solve aₙ = 2aₙ₋₁ + 3 with a₀ = 1.",
   "steps": ["Here r = 2 and d = 3, so the fixed point is −d/(r − 1) = −3.", "aₙ = 2ⁿ(1 + 3) − 3 = 4·2ⁿ − 3 = 2ⁿ⁺² − 3.",
             "Check: a₁ = 2·1 + 3 = 5 and 2³ − 3 = 5; a₂ = 13 and 2⁴ − 3 = 13."],
   "answer": "aₙ = 2ⁿ⁺² − 3."},
  {"title": "A second-order recurrence",
   "problem": "Solve aₙ = 5aₙ₋₁ − 6aₙ₋₂ with a₀ = 1 and a₁ = 4.",
   "steps": ["Characteristic equation: x² − 5x + 6 = 0, so the roots are 2 and 3.", "aₙ = α·2ⁿ + β·3ⁿ.",
             "n = 0 gives α + β = 1; n = 1 gives 2α + 3β = 4. So β = 2 and α = −1.", "Check: a₂ = 5·4 − 6·1 = 14 and 2·9 − 4 = 14."],
   "answer": "aₙ = 2·3ⁿ − 2ⁿ."},
 ],
 "mistakes": [
  "Forgetting the initial conditions, or applying them to the wrong index.",
  "Sign error in the characteristic equation: aₙ = c₁aₙ₋₁ + c₂aₙ₋₂ gives x² − c₁x − c₂ = 0.",
  "Using the distinct-roots form when the root is repeated.",
  "Not checking the closed form against the first few terms.",
 ],
 "applications": [
  "Divide-and-conquer runtimes such as T(n) = 2T(n/2) + n lead to Θ(n log n).",
  "Compound interest with regular deposits satisfies balanceₙ = (1 + i)·balanceₙ₋₁ + d.",
  "The Tower of Hanoi needs hₙ = 2hₙ₋₁ + 1 moves, which solves to 2ⁿ − 1.",
 ],
 "practice": [
  ("Solve hₙ = 2hₙ₋₁ + 1 with h₁ = 1 (Tower of Hanoi).", "hₙ = 2ⁿ − 1."),
  ("What is the characteristic equation of aₙ = aₙ₋₁ + aₙ₋₂?", "x² − x − 1 = 0, with roots (1 ± √5)/2."),
  ("Find the closed form of aₙ = aₙ₋₁ + 4 with a₀ = 7.", "aₙ = 7 + 4n."),
 ],
}
