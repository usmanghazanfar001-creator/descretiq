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

    # Easy step-by-step method: check each property directly against the
    # pairs in R, one property at a time, showing which pair (if any) fails.
    steps = [f"Set A = {{{', '.join(str(a) for a in A)}}}, relation R = "
             f"{{{', '.join(f'({a},{b})' for a, b in R)}}}."]

    missing_refl = [a for a in A if (a, a) not in Rset]
    steps.append(
        f"Reflexive? Need (a,a) in R for every a in A. "
        + (f"All {len(A)} pairs (a,a) are present \u2192 TRUE."
           if reflexive else
           f"Missing pair(s): {', '.join(f'({a},{a})' for a in missing_refl)} \u2192 FALSE.")
    )
    bad_sym = next(((a, b) for (a, b) in R if (b, a) not in Rset), None)
    steps.append(
        f"Symmetric? For every (a,b) in R, (b,a) must also be in R. "
        + ("Checked every pair \u2014 all reverse pairs are present \u2192 TRUE."
           if symmetric else
           f"({bad_sym[0]},{bad_sym[1]}) is in R but "
           f"({bad_sym[1]},{bad_sym[0]}) is not \u2192 FALSE.")
    )
    bad_trans = None
    for (a, b) in R:
        for (c, d) in R:
            if b == c and (a, d) not in Rset:
                bad_trans = (a, b, d)
                break
        if bad_trans:
            break
    steps.append(
        f"Transitive? Whenever (a,b) and (b,c) are in R, (a,c) must be too. "
        + ("Checked every chain of pairs \u2014 all required links are present \u2192 TRUE."
           if transitive else
           f"({bad_trans[0]},{bad_trans[1]}) and ({bad_trans[1]},{bad_trans[2]}) are in R "
           f"but ({bad_trans[0]},{bad_trans[2]}) is not \u2192 FALSE.")
    )
    steps.append(
        f"Reflexive + Symmetric + Transitive = "
        f"{'TRUE, TRUE, TRUE' if is_equivalence else 'not all TRUE'} "
        f"\u2192 {'this IS an equivalence relation.' if is_equivalence else 'this is NOT an equivalence relation.'}"
    )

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
        "steps": steps,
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
    steps = [f"Start with R = {{{', '.join(f'({a},{b})' for a, b in sorted(R, key=str))}}}."]

    if closure_type in ("reflexive", "reflexive-transitive"):
        added = sorted([(a, a) for a in A if (a, a) not in result], key=str)
        for a in A:
            result.add((a, a))
        steps.append(
            "Reflexive step \u2014 easy method: for every element a in A, add (a,a) if it's "
            "missing. " + (f"Added: {', '.join(f'({a},{a})' for a, _ in added)}."
                            if added else "Nothing to add, already reflexive.")
        )
    if closure_type in ("symmetric",):
        before = set(result)
        for (a, b) in list(result):
            result.add((b, a))
        added = sorted(result - before, key=str)
        steps.append(
            "Symmetric step \u2014 easy method: for every pair (a,b) already in R, add its "
            "reverse (b,a) if missing. " + (f"Added: {', '.join(f'({a},{b})' for a, b in added)}."
                                             if added else "Nothing to add, already symmetric.")
        )
    if closure_type in ("transitive", "reflexive-transitive"):
        steps.append(
            "Transitive step \u2014 easy method: repeatedly scan for a pair (a,b) and (b,c) "
            "both in R and add (a,c) if it's missing; keep repeating until nothing new is added."
        )
        changed = True
        round_num = 0
        while changed:
            changed = False
            round_num += 1
            newly_added = []
            for (a, b) in list(result):
                for (c, d) in list(result):
                    if b == c and (a, d) not in result:
                        result.add((a, d))
                        newly_added.append((a, d))
                        changed = True
            if newly_added:
                steps.append(f"Pass {round_num}: added {', '.join(f'({a},{b})' for a, b in newly_added)}.")
        steps.append("No more new pairs can be added \u2014 the closure is complete.")

    closure_sorted = sorted([list(p) for p in result], key=lambda p: (str(p[0]), str(p[1])))
    steps.append(f"Final {closure_type} closure = "
                 f"{{{', '.join(f'({p[0]},{p[1]})' for p in closure_sorted)}}}.")
    return {
        "original": [list(p) for p in R],
        "closure_type": closure_type,
        "closure": closure_sorted,
        "steps": steps,
    }


def compose_relations(pairs1_text, pairs2_text):
    """S o R: (a,c) such that exists b with (a,b) in R and (b,c) in S"""
    R = parse_pairs(pairs1_text)
    S = parse_pairs(pairs2_text)
    composition = set()
    steps = [
        f"R = {{{', '.join(f'({a},{b})' for a, b in R)}}}, "
        f"S = {{{', '.join(f'({a},{b})' for a, b in S)}}}.",
        "Easy method: for each pair (a,b) in R, look for a pair (b,d) in S that starts "
        "with that same b \u2014 if found, (a,d) belongs to S \u2218 R.",
    ]
    for (a, b) in R:
        matches = [d for (c, d) in S if c == b]
        if matches:
            for d in matches:
                composition.add((a, d))
            steps.append(f"(a,b)=({a},{b}): b={b} matches S-pair(s) starting with {b} \u2192 "
                         f"add {', '.join(f'({a},{d})' for d in matches)}.")
        else:
            steps.append(f"(a,b)=({a},{b}): no pair in S starts with {b} \u2192 nothing added.")
    result_sorted = sorted([list(p) for p in composition], key=lambda p: (str(p[0]), str(p[1])))
    steps.append(f"Final S \u2218 R = {{{', '.join(f'({p[0]},{p[1]})' for p in result_sorted)}}}.")
    return {
        "R": [list(p) for p in R],
        "S": [list(p) for p in S],
        "S_composed_R": result_sorted,
        "steps": steps,
    }
