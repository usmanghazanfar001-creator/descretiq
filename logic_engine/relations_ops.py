"""Relations module: properties, closures, equivalence classes, composition, matrix/graph data."""
import itertools


class RelationError(Exception):
    pass


def parse_set(text):
    items = [x.strip() for x in text.replace("{", "").replace("}", "").split(",") if x.strip() != ""]
    parsed = []
    for it in items:
        try:
            parsed.append(int(it))
        except ValueError:
            parsed.append(it)
    seen = []
    for p in parsed:
        if p not in seen:
            seen.append(p)
    return seen


def parse_pairs(text):
    """Parses '(1,2),(2,3),(3,1)' into a list of tuples."""
    text = text.strip()
    pairs = []
    depth = 0
    current = ""
    chunks = []
    for ch in text:
        if ch == "(":
            depth += 1
            current += ch
        elif ch == ")":
            depth -= 1
            current += ch
            if depth == 0:
                chunks.append(current)
                current = ""
        elif depth > 0:
            current += ch
    for chunk in chunks:
        inner = chunk.strip("()")
        a, b = [p.strip() for p in inner.split(",")]
        def cast(v):
            try:
                return int(v)
            except ValueError:
                return v
        pairs.append((cast(a), cast(b)))
    return pairs


def analyze_relation(set_text, pairs_text):
    A = parse_set(set_text)
    R = parse_pairs(pairs_text)
    Rset = set(R)

    reflexive = all((a, a) in Rset for a in A)
    irreflexive = all((a, a) not in Rset for a in A)
    symmetric = all((b, a) in Rset for (a, b) in R)
    antisymmetric = all((a == b) or (b, a) not in Rset for (a, b) in R)
    asymmetric = all((b, a) not in Rset for (a, b) in R)
    transitive = True
    for (a, b) in R:
        for (c, d) in R:
            if b == c and (a, d) not in Rset:
                transitive = False
                break
        if not transitive:
            break

    is_equivalence = reflexive and symmetric and transitive
    is_partial_order = reflexive and antisymmetric and transitive

    equivalence_classes = None
    if is_equivalence:
        equivalence_classes = []
        assigned = set()
        for a in A:
            if a in assigned:
                continue
            cls = sorted({b for (x, b) in R if x == a}, key=str)
            equivalence_classes.append(cls)
            assigned.update(cls)

    # matrix
    n = len(A)
    index = {a: i for i, a in enumerate(A)}
    matrix = [[1 if (A[i], A[j]) in Rset else 0 for j in range(n)] for i in range(n)]

    return {
        "A": A, "R": [list(p) for p in R],
        "matrix": matrix,
        "properties": {
            "Reflexive": reflexive,
            "Irreflexive": irreflexive,
            "Symmetric": symmetric,
            "Antisymmetric": antisymmetric,
            "Asymmetric": asymmetric,
            "Transitive": transitive,
        },
        "is_equivalence_relation": is_equivalence,
        "is_partial_order": is_partial_order,
        "equivalence_classes": equivalence_classes,
    }


def relation_closure(set_text, pairs_text, closure_type):
    A = parse_set(set_text)
    R = set(parse_pairs(pairs_text))
    result = set(R)

    if closure_type in ("reflexive", "reflexive-transitive"):
        for a in A:
            result.add((a, a))
    if closure_type in ("symmetric",):
        for (a, b) in list(result):
            result.add((b, a))
    if closure_type in ("transitive", "reflexive-transitive"):
        changed = True
        while changed:
            changed = False
            for (a, b) in list(result):
                for (c, d) in list(result):
                    if b == c and (a, d) not in result:
                        result.add((a, d))
                        changed = True
    return {
        "original": [list(p) for p in R],
        "closure_type": closure_type,
        "closure": sorted([list(p) for p in result], key=lambda p: (str(p[0]), str(p[1])))
    }


def compose_relations(pairs1_text, pairs2_text):
    """S o R: (a,c) such that exists b with (a,b) in R and (b,c) in S"""
    R = parse_pairs(pairs1_text)
    S = parse_pairs(pairs2_text)
    composition = set()
    for (a, b) in R:
        for (c, d) in S:
            if b == c:
                composition.add((a, d))
    return {
        "R": [list(p) for p in R],
        "S": [list(p) for p in S],
        "S_composed_R": sorted([list(p) for p in composition], key=lambda p: (str(p[0]), str(p[1])))
    }
