"""
Proofs module.
Provides worked examples for the four classic proof techniques, and a
lightweight "proof step checker" that verifies a user's submitted proof
outline against expected keywords/structure for a chosen technique.
This is a pedagogical aid, not a full formal verifier.
"""

EXAMPLES = {
    "direct": {
        "name": "Direct Proof",
        "statement": "If n is an even integer, then n\u00b2 is even.",
        "steps": [
            "Assume n is even. By definition, n = 2k for some integer k.",
            "Then n\u00b2 = (2k)\u00b2 = 4k\u00b2 = 2(2k\u00b2).",
            "Since 2k\u00b2 is an integer, n\u00b2 = 2m where m = 2k\u00b2 is an integer.",
            "Therefore n\u00b2 is even. \u25a0"
        ]
    },
    "contrapositive": {
        "name": "Proof by Contrapositive",
        "statement": "If n\u00b2 is even, then n is even.",
        "steps": [
            "The contrapositive is: If n is odd, then n\u00b2 is odd.",
            "Assume n is odd, so n = 2k+1 for some integer k.",
            "Then n\u00b2 = 4k\u00b2 + 4k + 1 = 2(2k\u00b2+2k) + 1, which is odd.",
            "Since the contrapositive holds, the original statement holds. \u25a0"
        ]
    },
    "contradiction": {
        "name": "Proof by Contradiction",
        "statement": "\u221a2 is irrational.",
        "steps": [
            "Assume, for contradiction, that \u221a2 is rational: \u221a2 = a/b in lowest terms.",
            "Then 2 = a\u00b2/b\u00b2, so a\u00b2 = 2b\u00b2, meaning a\u00b2 is even, so a is even: a = 2c.",
            "Substituting: 4c\u00b2 = 2b\u00b2 \u21d2 b\u00b2 = 2c\u00b2, so b is also even.",
            "But then a and b share a factor of 2, contradicting 'lowest terms'. \u25a0"
        ]
    },
    "induction": {
        "name": "Mathematical Induction",
        "statement": "1 + 2 + ... + n = n(n+1)/2 for all n \u2265 1.",
        "steps": [
            "Base case: n=1. LHS = 1, RHS = 1(2)/2 = 1. True.",
            "Inductive hypothesis: assume 1+2+...+k = k(k+1)/2 holds for some k \u2265 1.",
            "Inductive step: 1+2+...+k+(k+1) = k(k+1)/2 + (k+1) = (k+1)(k+2)/2.",
            "This matches the formula for n=k+1, so by induction the formula holds for all n \u2265 1. \u25a0"
        ]
    },
    "cases": {
        "name": "Proof by Cases",
        "statement": "For any integer n, n(n+1) is even.",
        "steps": [
            "Case 1: n is even. Then n = 2k for some integer k, so n(n+1) = 2k(n+1) = 2\u00b7[k(n+1)], which is even.",
            "Case 2: n is odd. Then n+1 is even, so n+1 = 2k for some integer k, so n(n+1) = n\u00b72k = 2\u00b7(nk), which is even.",
            "Every integer is either even or odd, and both cases give an even result.",
            "Therefore n(n+1) is even for every integer n. \u25a0"
        ]
    },
    "strong_induction": {
        "name": "Strong Induction",
        "statement": "Every integer n \u2265 2 can be written as a product of one or more primes.",
        "steps": [
            "Base case: n=2. 2 is itself prime, so it trivially is 'a product of one prime'.",
            "Strong inductive hypothesis: assume every integer k with 2 \u2264 k < n can be written as a product of primes.",
            "Inductive step: consider n. If n is prime, we're done. Otherwise n = a\u00b7b with 2 \u2264 a,b < n. "
            "By the strong hypothesis, both a and b can be written as products of primes, so n = a\u00b7b can too.",
            "By strong induction, every integer n \u2265 2 is a product of primes. \u25a0"
        ]
    },
    "structural_induction": {
        "name": "Structural Induction",
        "statement": "For every full binary tree T (every node has 0 or 2 children), "
                     "the number of leaves L(T) = the number of internal nodes I(T) + 1.",
        "steps": [
            "Base case: T is a single leaf node. Then L(T)=1, I(T)=0, and indeed 1 = 0+1.",
            "Inductive hypothesis: assume the claim L=I+1 holds for the (structurally smaller) "
            "left subtree T1 and right subtree T2.",
            "Inductive step: if T has a root with subtrees T1 and T2, then L(T) = L(T1)+L(T2), and "
            "I(T) = 1 + I(T1) + I(T2). By the hypothesis, L(T1)=I(T1)+1 and L(T2)=I(T2)+1, so "
            "L(T) = I(T1)+I(T2)+2 = (I(T)-1)+2 = I(T)+1.",
            "By structural induction, the claim holds for every full binary tree. \u25a0"
        ]
    },
    "counterexample": {
        "name": "Disproof by Counterexample",
        "statement": "Claim to disprove: For all integers n, n\u00b2 + n + 1 is prime.",
        "steps": [
            "To disprove a 'for all' statement, it suffices to find a single value of n where it fails.",
            "Try n = 4: n\u00b2+n+1 = 16+4+1 = 21.",
            "21 = 3 \u00d7 7, which is not prime.",
            "Since the statement fails for n=4, it is false in general \u2014 this single counterexample disproves it. \u25a0"
        ]
    }
}

REQUIRED_KEYWORDS = {
    "direct": ["assume", "definition"],
    "contrapositive": ["contrapositive", "assume"],
    "contradiction": ["assume", "contradiction"],
    "induction": ["base case", "inductive", "hypothesis"],
    "cases": ["case"],
    "strong_induction": ["base case", "strong induction", "hypothesis"],
    "structural_induction": ["base case", "structural induction", "hypothesis"],
    "counterexample": ["counterexample"],
}

HINTS = {
    "direct": "Start by assuming the hypothesis; use definitions to derive the conclusion directly.",
    "contrapositive": "Restate as 'if not Q then not P', then prove that directly.",
    "contradiction": "Assume the negation of the conclusion, and derive a logical contradiction.",
    "induction": "You need a Base Case, an Inductive Hypothesis, and an Inductive Step.",
    "cases": "Split into cases that cover every possibility (e.g. even/odd), and show the claim holds in each.",
    "strong_induction": "Like induction, but the hypothesis gets to assume the claim for ALL smaller values, not just k.",
    "structural_induction": "Base case on the simplest structure (e.g. a leaf); inductive step on how larger structures are built from smaller ones.",
    "counterexample": "To disprove a 'for all' claim, find one specific case where it fails.",
}


def check_proof(technique, user_steps_text):
    technique = technique.lower()
    if technique not in REQUIRED_KEYWORDS:
        return {"valid": False, "feedback": ["Unknown proof technique."]}

    text_lower = user_steps_text.lower()
    missing = [kw for kw in REQUIRED_KEYWORDS[technique] if kw not in text_lower]
    feedback = []
    if missing:
        feedback.append(f"Your proof seems to be missing these elements: {', '.join(missing)}.")
        feedback.append(HINTS[technique])
    else:
        feedback.append("Your proof includes the key structural elements expected for this technique.")

    step_count = len([s for s in user_steps_text.split("\n") if s.strip()])
    if step_count < 2:
        feedback.append("Consider breaking your proof into more explicit steps for clarity.")

    return {
        "technique": technique,
        "valid_structure": len(missing) == 0,
        "feedback": feedback,
        "reference_example": EXAMPLES[technique]
    }
