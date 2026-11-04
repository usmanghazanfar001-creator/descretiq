"""Set Theory operations engine."""
import itertools


class SetError(Exception):
    pass


MAX_SET_ELEMENTS = 100      # Cartesian product of two 100-element sets is 10,000 pairs
MAX_POWER_SET_LISTING = 12  # 2**12 = 4,096 subsets; larger power sets are reported by size only


def parse_set(text):
    """Parses '{1,2,3}' or '1,2,3' into a Python set of ints/strings."""
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        text = text[1:-1]
    items = [x.strip() for x in text.split(",") if x.strip() != ""]
    if len(items) > MAX_SET_ELEMENTS:
        raise SetError(f"Please enter at most {MAX_SET_ELEMENTS} elements per set.")
    parsed = []
    for it in items:
        try:
            parsed.append(int(it))
        except ValueError:
            try:
                parsed.append(float(it))
            except ValueError:
                parsed.append(it)
    # de-duplicate preserving type; use a real set for math, list for display order
    seen = []
    for p in parsed:
        if p not in seen:
            seen.append(p)
    return seen


def fmt(s):
    if not s:
        return "\u2205"
    return "{" + ", ".join(str(x) for x in s) + "}"


def universal_set(a, b, universal=None):
    if universal:
        return parse_set(universal)
    return sorted(set(a) | set(b), key=lambda x: str(x))


def all_operations(a_text, b_text, universal_text=None):
    A = parse_set(a_text)
    B = parse_set(b_text)
    setA, setB = set(A), set(B)
    U = universal_set(A, B, universal_text)
    setU = set(U)

    union = sorted(setA | setB, key=lambda x: str(x))
    intersection = sorted(setA & setB, key=lambda x: str(x))
    diff_ab = sorted(setA - setB, key=lambda x: str(x))
    diff_ba = sorted(setB - setA, key=lambda x: str(x))
    sym_diff = sorted(setA ^ setB, key=lambda x: str(x))
    complement_a = sorted(setU - setA, key=lambda x: str(x))
    complement_b = sorted(setU - setB, key=lambda x: str(x))
    cartesian = [(x, y) for x in A for y in B]
    is_subset = setA.issubset(setB)
    is_proper_subset = is_subset and setA != setB
    is_superset = setA.issuperset(setB)

    steps = [
        f"List the elements: A = {fmt(A)}, B = {fmt(B)}, universal set U = {fmt(U)}.",
        f"Union (A \u222a B) \u2014 easy method: write down every element that appears in A OR in B, "
        f"listing each one only once \u2192 {fmt(union)}.",
        f"Intersection (A \u2229 B) \u2014 easy method: go through A's elements and keep only the ones "
        f"that also appear in B \u2192 {fmt(intersection)}.",
        f"Difference (A - B): keep elements of A that are NOT in B \u2192 {fmt(diff_ab)}. "
        f"Difference (B - A): keep elements of B that are NOT in A \u2192 {fmt(diff_ba)}.",
        f"Symmetric difference (A \u2295 B) = (A - B) \u222a (B - A) \u2014 elements in exactly one of the "
        f"two sets \u2192 {fmt(diff_ab)} \u222a {fmt(diff_ba)} = {fmt(sym_diff)}.",
        f"Complement of A (wrt U): every element of U that is not in A \u2192 {fmt(complement_a)}. "
        f"Complement of B: every element of U not in B \u2192 {fmt(complement_b)}.",
        f"Cartesian product A \u00d7 B: pair every element of A with every element of B, in order "
        f"\u2192 {len(A)} \u00d7 {len(B)} = {len(A) * len(B)} ordered pairs.",
        f"Subset check: A \u2286 B is {'TRUE' if is_subset else 'FALSE'} because "
        f"{'every element of A is also in B' if is_subset else 'at least one element of A is missing from B'}.",
    ]

    return {
        "A": A, "B": B, "U": U,
        "steps": steps,
        "A_str": fmt(A), "B_str": fmt(B), "U_str": fmt(U),
        "union": union, "union_str": fmt(union),
        "intersection": intersection, "intersection_str": fmt(intersection),
        "difference_AB": diff_ab, "difference_AB_str": fmt(diff_ab),
        "difference_BA": diff_ba, "difference_BA_str": fmt(diff_ba),
        "symmetric_difference": sym_diff, "symmetric_difference_str": fmt(sym_diff),
        "complement_A": complement_a, "complement_A_str": fmt(complement_a),
        "complement_B": complement_b, "complement_B_str": fmt(complement_b),
        "cartesian_product": [list(t) for t in cartesian],
        "cartesian_product_str": "{" + ", ".join(f"({x}, {y})" for x, y in cartesian) + "}" if cartesian else "\u2205",
        "is_subset_A_in_B": is_subset,
        "is_proper_subset_A_in_B": is_proper_subset,
        "is_superset_A_over_B": is_superset,
        "cardinality_A": len(setA),
        "cardinality_B": len(setB),
        "power_set_A": power_set(A),
        "power_set_A_size": 2 ** len(A),
        "power_set_B": power_set(B),
        "power_set_B_size": 2 ** len(B),
    }


def power_set(elements):
    if len(elements) > MAX_POWER_SET_LISTING:
        return [f"(too many subsets to list: 2^{len(elements)} = {2 ** len(elements):,}; "
                f"only sets of {MAX_POWER_SET_LISTING} or fewer elements are listed)"]
    result = []
    for r in range(len(elements) + 1):
        for combo in itertools.combinations(elements, r):
            result.append(list(combo))
    return [fmt(c) for c in result]
