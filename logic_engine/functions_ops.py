"""Functions module: validity, injective/surjective/bijective, inverse, composition."""


class FunctionError(Exception):
    pass


def parse_elements(text):
    items = [x.strip() for x in text.replace("{", "").replace("}", "").split(",") if x.strip() != ""]
    parsed = []
    for it in items:
        try:
            parsed.append(int(it))
        except ValueError:
            parsed.append(it)
    return parsed


def parse_mapping(text):
    """
    Parses mapping text like:
        1->a, 2->b, 3->c
    into a dict preserving insertion order, and a list of pairs.
    """
    pairs = []
    for chunk in text.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "->" not in chunk:
            raise FunctionError(f"Invalid mapping entry '{chunk}', expected form a->b")
        left, right = chunk.split("->")
        left, right = left.strip(), right.strip()
        def cast(v):
            try:
                return int(v)
            except ValueError:
                return v
        pairs.append((cast(left), cast(right)))
    return pairs


def analyze_function(domain_text, codomain_text, mapping_text):
    domain = parse_elements(domain_text)
    codomain = parse_elements(codomain_text)
    pairs = parse_mapping(mapping_text)
    mapping = dict(pairs)

    errors = []
    # validity: every domain element must map to exactly one codomain element
    domain_covered = set(m[0] for m in pairs)
    missing = [d for d in domain if d not in domain_covered]
    if missing:
        errors.append(f"Not a valid function: missing mapping for {missing}")
    outside_codomain = [v for (_, v) in pairs if v not in codomain]
    if outside_codomain:
        errors.append(f"Not a valid function: outputs {outside_codomain} are outside the codomain")
    seen_inputs = {}
    dup = []
    for k, v in pairs:
        if k in seen_inputs and seen_inputs[k] != v:
            dup.append(k)
        seen_inputs[k] = v
    if dup:
        errors.append(f"Not a valid function: input(s) {dup} map to multiple outputs")

    is_valid = len(errors) == 0

    injective = surjective = bijective = False
    if is_valid:
        outputs = [mapping[d] for d in domain]
        injective = len(set(outputs)) == len(outputs)
        surjective = set(codomain).issubset(set(outputs))
        bijective = injective and surjective

    inverse = None
    if bijective:
        inverse = {v: k for k, v in mapping.items()}

    return {
        "domain": domain,
        "codomain": codomain,
        "mapping": [{"from": k, "to": v} for k, v in pairs],
        "is_valid_function": is_valid,
        "errors": errors,
        "is_injective": injective,
        "is_surjective": surjective,
        "is_bijective": bijective,
        "inverse_mapping": [{"from": k, "to": v} for k, v in inverse.items()] if inverse else None,
    }


def compose_functions(f_text, g_text):
    """Computes (f o g)(x) = f(g(x)) given two mapping texts 'x->y, ...'"""
    f_pairs = dict(parse_mapping(f_text))
    g_pairs = dict(parse_mapping(g_text))
    composition = []
    errors = []
    for x, gx in g_pairs.items():
        if gx in f_pairs:
            composition.append({"from": x, "to": f_pairs[gx], "via": gx})
        else:
            errors.append(f"g({x}) = {gx}, but f is not defined at {gx}")
    return {
        "f": [{"from": k, "to": v} for k, v in f_pairs.items()],
        "g": [{"from": k, "to": v} for k, v in g_pairs.items()],
        "composition_f_of_g": composition,
        "errors": errors
    }
