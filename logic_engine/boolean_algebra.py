"""
Boolean Algebra engine.

Supports AND, OR, NOT, XOR, NAND, NOR, XNOR over boolean variables, plus:
  - truth table generation
  - canonical SOP (sum of minterms) / POS (product of maxterms)
  - minimal SOP via the Quine-McCluskey algorithm, with a full step trace
"""
import re
import itertools

TOKEN_REGEX = re.compile(r"""
    (?P<XNOR>XNOR)|
    (?P<NAND>NAND)|
    (?P<NOR>NOR)|
    (?P<XOR>XOR|\^)|
    (?P<AND>AND|&|\*|\.)|
    (?P<OR>OR|\||\+)|
    (?P<NOT>NOT|~|!|')|
    (?P<LPAREN>\()|
    (?P<RPAREN>\))|
    (?P<CONST>[01])|
    (?P<VAR>[A-Za-z][A-Za-z0-9_]*)|
    (?P<SKIP>\s+)
""", re.VERBOSE | re.IGNORECASE)

RESERVED = {"AND", "OR", "NOT", "XOR", "NAND", "NOR", "XNOR"}


class BooleanError(Exception):
    pass


def tokenize(expr):
    tokens = []
    pos = 0
    while pos < len(expr):
        m = TOKEN_REGEX.match(expr, pos)
        if not m:
            raise BooleanError(f"Unexpected character '{expr[pos]}' at position {pos}.")
        kind = m.lastgroup
        text = m.group()
        pos = m.end()
        if kind == "SKIP":
            continue
        if kind == "VAR" and text.upper() in RESERVED:
            kind = text.upper()
        tokens.append((kind, text))
    return tokens


class Node:
    def __init__(self, kind, left=None, right=None, name=None):
        self.kind, self.left, self.right, self.name = kind, left, right, name


class _Parser:
    """Precedence (low to high): OR/NOR/XOR/XNOR < AND/NAND < NOT."""
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else (None, None)

    def eat(self, kind=None):
        tok = self.peek()
        if kind and tok[0] != kind:
            raise BooleanError(f"Expected {kind} but got {tok[0] or 'end of input'}.")
        self.pos += 1
        return tok

    def parse(self):
        node = self.parse_or()
        if self.pos != len(self.tokens):
            raise BooleanError(f"Unexpected token '{self.peek()[1]}'.")
        return node

    def parse_or(self):
        node = self.parse_and()
        while self.peek()[0] in ("OR", "NOR", "XOR", "XNOR"):
            op = self.eat()[0]
            right = self.parse_and()
            node = Node(op, node, right)
        return node

    def parse_and(self):
        node = self.parse_not()
        while self.peek()[0] in ("AND", "NAND") or self.peek()[0] in ("VAR", "CONST", "LPAREN", "NOT"):
            if self.peek()[0] in ("AND", "NAND"):
                op = self.eat()[0]
            else:
                op = "AND"  # implicit AND, e.g. "AB" or "A(B+C)"
            right = self.parse_not()
            node = Node(op, node, right)
        return node

    def parse_not(self):
        if self.peek()[0] == "NOT":
            self.eat()
            operand = self.parse_not()
            return Node("NOT", operand)
        node = self.parse_atom()
        # postfix ' for NOT, e.g. A'
        while self.peek()[0] == "NOT" and self.peek()[1] == "'":
            self.eat()
            node = Node("NOT", node)
        return node

    def parse_atom(self):
        kind, text = self.peek()
        if kind == "CONST":
            self.eat()
            return Node("CONST", name=text)
        if kind == "VAR":
            self.eat()
            return Node("VAR", name=text)
        if kind == "LPAREN":
            self.eat()
            node = self.parse_or()
            self.eat("RPAREN")
            return node
        raise BooleanError(f"Unexpected token '{text}' — expected a variable or '('.")


def parse(expr):
    tokens = tokenize(expr)
    if not tokens:
        raise BooleanError("Expression is empty.")
    return _Parser(tokens).parse()


def extract_variables(node, seen=None):
    if seen is None:
        seen = []
    if node.kind == "VAR":
        if node.name not in seen:
            seen.append(node.name)
    elif node.kind == "CONST":
        pass
    else:
        if node.left:
            extract_variables(node.left, seen)
        if node.right:
            extract_variables(node.right, seen)
    return seen


def evaluate(node, values):
    k = node.kind
    if k == "CONST":
        return node.name == "1"
    if k == "VAR":
        return values[node.name]
    if k == "NOT":
        return not evaluate(node.left, values)
    l = evaluate(node.left, values)
    r = evaluate(node.right, values)
    if k == "AND":
        return l and r
    if k == "OR":
        return l or r
    if k == "XOR":
        return l != r
    if k == "NAND":
        return not (l and r)
    if k == "NOR":
        return not (l or r)
    if k == "XNOR":
        return l == r
    raise BooleanError(f"Unknown operator '{k}'.")


def truth_table(expr):
    node = parse(expr)
    variables = sorted(extract_variables(node))
    if not variables:
        raise BooleanError("Expression has no variables.")
    if len(variables) > 6:
        raise BooleanError("Truth table limited to 6 variables (64 rows) for readability.")

    rows = []
    minterms, maxterms = [], []
    # Enumerate with False before True per variable, so a row's index i,
    # written in binary (MSB = first variable), directly equals the
    # standard minterm/maxterm number (bit '1' = True). This must match
    # the convention assumed by minterm_to_term/maxterm_to_term and
    # quine_mccluskey below, or generated SOP/POS/K-map results silently
    # correspond to the wrong rows.
    for i, combo in enumerate(itertools.product([False, True], repeat=len(variables))):
        values = dict(zip(variables, combo))
        result = evaluate(node, values)
        rows.append({"assignment": values, "result": result})
        if result:
            minterms.append(i)
        else:
            maxterms.append(i)

    return {"variables": variables, "rows": rows, "minterms": minterms, "maxterms": maxterms}


def minterm_to_term(minterm_index, num_vars, variables):
    """Converts a minterm index into its product term, e.g. index 5 with
    3 vars A,B,C -> binary 101 -> A.B'.C

    Literals are joined with an explicit '.' (rather than bare
    concatenation like "BC'") because the tokenizer parses multi-letter
    runs as a single variable name — "BC" would be read back as one
    2-character identifier, not "B AND C". The '.' AND operator makes the
    generated term unambiguous to re-parse."""
    bits = format(minterm_index, f"0{num_vars}b")
    parts = []
    for v, b in zip(variables, bits):
        parts.append(v if b == "1" else f"{v}'")
    return ".".join(parts)


def maxterm_to_term(maxterm_index, num_vars, variables):
    bits = format(maxterm_index, f"0{num_vars}b")
    parts = []
    for v, b in zip(variables, bits):
        parts.append(f"{v}'" if b == "1" else v)
    return "(" + "+".join(parts) + ")"


def canonical_sop(minterms, num_vars, variables):
    if not minterms:
        return "0 (contradiction — always False)"
    return " + ".join(minterm_to_term(m, num_vars, variables) for m in minterms)


def canonical_pos(maxterms, num_vars, variables):
    if not maxterms:
        return "1 (tautology — always True)"
    return "".join(maxterm_to_term(m, num_vars, variables) for m in maxterms)


# ---------------------------------------------------------------------------
# Quine-McCluskey minimization
# ---------------------------------------------------------------------------

def _combine_terms(t1, t2):
    """Combines two binary strings that differ in exactly one bit position,
    replacing that bit with '-'. Returns None if they differ in more than
    one bit."""
    diff = 0
    combined = []
    for a, b in zip(t1, t2):
        if a != b:
            diff += 1
            combined.append("-")
        else:
            combined.append(a)
        if diff > 1:
            return None
    return "".join(combined) if diff == 1 else None


def quine_mccluskey(minterms, num_vars, variables):
    """Returns (minimal_sop_string, list_of_prime_implicant_terms, steps)."""
    if not minterms:
        return "0", [], ["No minterms — expression is always False."]

    steps = []
    terms = {format(m, f"0{num_vars}b"): {m} for m in minterms}
    prime_implicants = {}
    round_num = 1

    current = dict(terms)  # binary_str -> set of covered minterms
    while current:
        used = set()
        next_round = {}
        keys = list(current.keys())
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                combined = _combine_terms(keys[i], keys[j])
                if combined is not None:
                    used.add(keys[i])
                    used.add(keys[j])
                    next_round[combined] = current[keys[i]] | current[keys[j]]
        unused = [k for k in keys if k not in used]
        for k in unused:
            prime_implicants[k] = current[k]
        if unused:
            steps.append(f"Round {round_num}: {len(unused)} term(s) could not combine further "
                          f"\u2014 marked prime implicant(s): {', '.join(unused)}.")
        if next_round:
            steps.append(f"Round {round_num}: combined into {len(next_round)} term(s) for the next round.")
        current = next_round
        round_num += 1
        if round_num > num_vars + 2:  # safety valve
            break

    # Prime implicant chart: select a minimal cover via a simple greedy
    # essential-PI + greedy-remaining approach (not guaranteed globally
    # minimal in rare cases, but correct — always covers every minterm).
    remaining = set(minterms)
    chosen = []
    pi_items = list(prime_implicants.items())

    # essential prime implicants: those uniquely covering some minterm
    for m in list(remaining):
        covering = [k for k, covered in pi_items if m in covered]
        if len(covering) == 1 and covering[0] not in chosen:
            chosen.append(covering[0])

    for k in chosen:
        remaining -= prime_implicants[k]

    while remaining:
        best = max(pi_items, key=lambda kv: len(kv[1] & remaining))
        if best[0] not in chosen:
            chosen.append(best[0])
        remaining -= best[1]
        if not any(m in remaining for m in best[1]):
            continue

    def term_str(binary_str):
        parts = []
        for v, b in zip(variables, binary_str):
            if b == "1":
                parts.append(v)
            elif b == "0":
                parts.append(f"{v}'")
        return ".".join(parts) if parts else "1"

    minimal_terms = [term_str(k) for k in chosen]
    minimal_sop = " + ".join(minimal_terms) if minimal_terms else "0"
    steps.append(f"Selected minimal cover: {minimal_sop}")
    return minimal_sop, minimal_terms, steps
