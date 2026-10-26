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
    steps = [f"Domain = {{{', '.join(str(d) for d in domain)}}}, "
             f"Codomain = {{{', '.join(str(c) for c in codomain)}}}, "
             f"mapping: {', '.join(f'{k}\u2192{v}' for k, v in pairs)}."]

    if not is_valid:
        steps.append("Not a valid function \u2014 " + " ".join(errors))
    else:
        steps.append("Validity check \u2014 easy method: every domain element has exactly one "
                      "output, and every output lies in the codomain \u2192 valid function.")
        outputs = [mapping[d] for d in domain]

        injective = len(set(outputs)) == len(outputs)
        if injective:
            steps.append("Injective (one-to-one)? Easy method: list all outputs "
                         f"[{', '.join(str(o) for o in outputs)}] and check for repeats \u2014 "
                         "no two domain elements share an output \u2192 TRUE.")
        else:
            seen = {}
            clash = None
            for d, o in zip(domain, outputs):
                if o in seen:
                    clash = (seen[o], d, o)
                    break
                seen[o] = d
            steps.append(f"Injective (one-to-one)? Easy method: list all outputs "
                         f"[{', '.join(str(o) for o in outputs)}] and check for repeats \u2014 "
                         f"both {clash[0]} and {clash[1]} map to {clash[2]} \u2192 FALSE.")

        surjective = set(codomain).issubset(set(outputs))
        if surjective:
            steps.append("Surjective (onto)? Easy method: check every codomain element appears "
                         "at least once among the outputs \u2014 all of them do \u2192 TRUE.")
        else:
            uncovered = [c for c in codomain if c not in set(outputs)]
            steps.append(f"Surjective (onto)? Easy method: check every codomain element appears "
                         f"among the outputs \u2014 {uncovered} never appear as an output \u2192 FALSE.")

        bijective = injective and surjective
        steps.append(f"Bijective = Injective AND Surjective \u2192 "
                     f"{'TRUE, so an inverse function exists.' if bijective else 'FALSE, no inverse function exists.'}")

    inverse = None
    if bijective:
        inverse = {v: k for k, v in mapping.items()}
        steps.append("Inverse \u2014 easy method: simply swap each pair, so a\u2192b becomes b\u2192a: "
                     + ", ".join(f"{v}\u2192{k}" for k, v in mapping.items()) + ".")

    return {
        "domain": domain,
        "codomain": codomain,
        "mapping": [{"from": k, "to": v} for k, v in pairs],
        "is_valid_function": is_valid,
        "errors": errors,
        "steps": steps,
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
    steps = ["Easy method for (f \u2218 g)(x) = f(g(x)): for each x, first look up g(x), "
             "then feed that result into f."]
    for x, gx in g_pairs.items():
        if gx in f_pairs:
            fgx = f_pairs[gx]
            composition.append({"from": x, "to": fgx, "via": gx})
            steps.append(f"x={x}: g({x})={gx}, then f({gx})={fgx} \u2192 (f\u2218g)({x})={fgx}.")
        else:
            errors.append(f"g({x}) = {gx}, but f is not defined at {gx}")
            steps.append(f"x={x}: g({x})={gx}, but f is not defined at {gx} \u2192 undefined.")
    return {
        "f": [{"from": k, "to": v} for k, v in f_pairs.items()],
        "g": [{"from": k, "to": v} for k, v in g_pairs.items()],
        "composition_f_of_g": composition,
        "errors": errors,
        "steps": steps,
    }
