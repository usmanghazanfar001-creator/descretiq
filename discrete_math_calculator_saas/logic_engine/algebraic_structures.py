"""Algebraic Structures engine: analyzes a finite set with a binary
operation given as a Cayley (operation) table, checking closure,
associativity, identity, inverses, and commutativity, then classifies the
structure (semigroup / monoid / group / abelian group), and — when it is
a group — finds its cyclic generators and subgroups.

Note on scope: rings, integral domains, and fields require TWO binary
operations (addition and multiplication) satisfying distributivity, which
this single-Cayley-table input format doesn't support. That's a real gap
versus the full spec, not an oversight — flagged in the project README."""


class AlgebraError(Exception):
    pass


def parse_cayley_table(elements_text, table_text):
    elements = [e.strip() for e in elements_text.split(",") if e.strip() != ""]
    if not elements:
        raise AlgebraError("Provide at least one element.")
    if len(set(elements)) != len(elements):
        raise AlgebraError("Element names must be unique.")

    rows = [r.strip() for r in table_text.split(";") if r.strip() != ""]
    if len(rows) != len(elements):
        raise AlgebraError(f"Table has {len(rows)} rows but {len(elements)} elements were given "
                            f"— rows should match elements, in the same order.")

    table = {}
    for i, row in enumerate(rows):
        cells = [c.strip() for c in row.split(",") if c.strip() != ""]
        if len(cells) != len(elements):
            raise AlgebraError(f"Row {i+1} has {len(cells)} entries, expected {len(elements)}.")
        for j, cell in enumerate(cells):
            if cell not in elements:
                raise AlgebraError(f"Table entry '{cell}' (row {i+1}, col {j+1}) is not one of the "
                                    f"declared elements {elements}.")
            table[(elements[i], elements[j])] = cell
    return elements, table


def check_closure(elements, table):
    # By construction (every parsed entry must be a declared element),
    # closure always holds if parse_cayley_table succeeded. Verified
    # explicitly here anyway for a complete, honest report.
    for a in elements:
        for b in elements:
            if table.get((a, b)) not in elements:
                return False
    return True


def check_associativity(elements, table):
    for a in elements:
        for b in elements:
            for c in elements:
                left = table[(table[(a, b)], c)]
                right = table[(a, table[(b, c)])]
                if left != right:
                    return False, (a, b, c)
    return True, None


def find_identity(elements, table):
    for e in elements:
        if all(table[(e, a)] == a and table[(a, e)] == a for a in elements):
            return e
    return None


def find_inverses(elements, table, identity):
    if identity is None:
        return {}
    inverses = {}
    for a in elements:
        inv = None
        for b in elements:
            if table[(a, b)] == identity and table[(b, a)] == identity:
                inv = b
                break
        inverses[a] = inv
    return inverses


def check_commutativity(elements, table):
    for a in elements:
        for b in elements:
            if table[(a, b)] != table[(b, a)]:
                return False, (a, b)
    return True, None


def element_order(elements, table, identity, a):
    """Order of element a: smallest k>=1 such that a^k = identity."""
    if identity is None:
        return None
    power = a
    for k in range(1, len(elements) + 1):
        if power == identity:
            return k
        power = table[(power, a)]
    return None  # shouldn't happen in a genuine finite group


def find_generators(elements, table, identity):
    """An element g is a generator if its powers {g, g^2, g^3, ...} produce
    every element of the group (i.e. order(g) == |elements|). Returns the
    list of generators and each element's order — empty generator list
    means the group is not cyclic."""
    if identity is None:
        return {"generators": [], "orders": {}, "is_cyclic": False}
    orders = {}
    generators = []
    n = len(elements)
    for a in elements:
        seen = set()
        power = a
        for _ in range(n):
            seen.add(power)
            if power == identity:
                break
            power = table[(power, a)]
        orders[a] = len(seen)
        if len(seen) == n:
            generators.append(a)
    return {"generators": generators, "orders": orders, "is_cyclic": len(generators) > 0}


MAX_SUBGROUP_ELEMENTS = 8  # subset enumeration is 2^n; keep the demo responsive


def find_subgroups(elements, table, identity):
    """Enumerates every subset containing the identity and checks whether
    it's closed under the operation and closed under inverses (associativity
    is inherited automatically from the parent structure). Capped at
    MAX_SUBGROUP_ELEMENTS elements since this is an exponential brute-force
    search, not because larger groups don't have subgroups."""
    import itertools
    if identity is None:
        return {"subgroups": [], "capped": False,
                "reason": "No identity element, so no subgroups can be identified."}
    n = len(elements)
    if n > MAX_SUBGROUP_ELEMENTS:
        return {"subgroups": [], "capped": True,
                "reason": f"Subgroup search is exponential in the number of elements; "
                          f"this demo caps it at {MAX_SUBGROUP_ELEMENTS} elements (got {n})."}
    others = [e for e in elements if e != identity]
    subgroups = []
    for r in range(0, len(others) + 1):
        for combo in itertools.combinations(others, r):
            subset = frozenset(combo) | {identity}
            closed = all(table[(a, b)] in subset for a in subset for b in subset)
            if not closed:
                continue
            has_inverses = all(
                any(table[(a, b)] == identity and table[(b, a)] == identity for b in subset)
                for a in subset
            )
            if has_inverses:
                subgroups.append(sorted(subset))
    return {"subgroups": subgroups, "capped": False, "reason": None}


def analyze_structure(elements_text, table_text):
    elements, table = parse_cayley_table(elements_text, table_text)

    closure = check_closure(elements, table)
    associative, assoc_counterexample = check_associativity(elements, table)
    identity = find_identity(elements, table)
    inverses = find_inverses(elements, table, identity)
    all_have_inverses = identity is not None and all(v is not None for v in inverses.values())
    commutative, comm_counterexample = check_commutativity(elements, table)

    if closure and associative:
        if identity is not None:
            if all_have_inverses:
                classification = "Abelian Group" if commutative else "Group"
            else:
                classification = "Monoid (not every element has an inverse)"
        else:
            classification = "Semigroup (no identity element)"
    elif closure:
        classification = "Magma / Groupoid (closed, but not associative)"
    else:
        classification = "Not a valid algebraic structure under this table (not closed)"

    is_group = closure and associative and identity is not None and all_have_inverses
    cyclic_info = find_generators(elements, table, identity) if is_group else \
        {"generators": [], "orders": {}, "is_cyclic": False}
    subgroup_info = find_subgroups(elements, table, identity) if is_group else \
        {"subgroups": [], "capped": False, "reason": "Only defined for a group."}

    return {
        "elements": elements,
        "closure": closure,
        "associative": associative,
        "associativity_counterexample": assoc_counterexample,
        "identity": identity,
        "inverses": inverses,
        "all_elements_have_inverses": all_have_inverses,
        "commutative": commutative,
        "commutativity_counterexample": comm_counterexample,
        "classification": classification,
        "is_cyclic": cyclic_info["is_cyclic"],
        "generators": cyclic_info["generators"],
        "element_orders": cyclic_info["orders"],
        "subgroups": subgroup_info["subgroups"],
        "subgroup_search_capped": subgroup_info["capped"],
        "subgroup_search_note": subgroup_info["reason"],
    }
