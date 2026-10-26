"""Set Theory operations engine."""
import itertools


class SetError(Exception):
    pass


def parse_set(text):
    """Parses '{1,2,3}' or '1,2,3' into a Python set of ints/strings."""
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        text = text[1:-1]
    items = [x.strip() for x in text.split(",") if x.strip() != ""]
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

    return {
        "A": A, "B": B, "U": U,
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
    result = []
    for r in range(len(elements) + 1):
        for combo in itertools.combinations(elements, r):
            result.append(list(combo))
    return [fmt(c) for c in result]
