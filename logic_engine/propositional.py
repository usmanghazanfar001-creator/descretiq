"""
Propositional Logic Engine
---------------------------
Tokenizes, parses, and evaluates propositional logic expressions.
Supports: NOT (~ or !), AND (& or ^^ no - use *), OR (+ or |), XOR (xor),
IMPLIES (->), IFF (<->), parentheses, and variables (single uppercase or
multi-char identifiers).

Accepted textual operators (case-insensitive), in addition to symbols:
    NOT, AND, OR, XOR, IMPLIES / ->, IFF / <->
"""
import re
import itertools

TOKEN_REGEX = re.compile(r"""
    (?P<IFF><->|IFF)|
    (?P<IMPLIES>->|IMPLIES)|
    (?P<XOR>XOR|\^)|
    (?P<AND>AND|&|\*)|
    (?P<OR>OR|\||\+)|
    (?P<NOT>NOT|~|!)|
    (?P<LPAREN>\()|
    (?P<RPAREN>\))|
    (?P<VAR>[A-Za-z][A-Za-z0-9_]*)|
    (?P<SKIP>\s+)
""", re.VERBOSE | re.IGNORECASE)

RESERVED = {"AND", "OR", "NOT", "XOR", "IMPLIES", "IFF"}


class LogicSyntaxError(Exception):
    pass


def tokenize(expr):
    tokens = []
    pos = 0
    while pos < len(expr):
        m = TOKEN_REGEX.match(expr, pos)
        if not m:
            raise LogicSyntaxError(f"Unexpected character '{expr[pos]}' at position {pos}")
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
    """AST node. kind is one of VAR, NOT, AND, OR, XOR, IMPLIES, IFF."""

    def __init__(self, kind, left=None, right=None, name=None):
        self.kind = kind
        self.left = left
        self.right = right
        self.name = name

    def __repr__(self):
        if self.kind == "VAR":
            return self.name
        if self.kind == "NOT":
            return f"NOT({self.left})"
        return f"({self.left} {self.kind} {self.right})"


class Parser:
    """
    Recursive-descent parser implementing standard precedence
    (low to high): IFF, IMPLIES, XOR, OR, AND, NOT, ATOM
    """

    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else (None, None)

    def advance(self):
        tok = self.peek()
        self.i += 1
        return tok

    def expect(self, kind):
        tok = self.advance()
        if tok[0] != kind:
            raise LogicSyntaxError(f"Expected {kind} but found {tok[0]}")
        return tok

    def parse(self):
        node = self.parse_iff()
        if self.peek()[0] is not None:
            raise LogicSyntaxError(f"Unexpected token '{self.peek()[1]}'")
        return node

    def parse_iff(self):
        left = self.parse_implies()
        while self.peek()[0] == "IFF":
            self.advance()
            right = self.parse_implies()
            left = Node("IFF", left, right)
        return left

    def parse_implies(self):
        left = self.parse_xor()
        if self.peek()[0] == "IMPLIES":
            self.advance()
            right = self.parse_implies()  # right-associative
            left = Node("IMPLIES", left, right)
        return left

    def parse_xor(self):
        left = self.parse_or()
        while self.peek()[0] == "XOR":
            self.advance()
            right = self.parse_or()
            left = Node("XOR", left, right)
        return left

    def parse_or(self):
        left = self.parse_and()
        while self.peek()[0] == "OR":
            self.advance()
            right = self.parse_and()
            left = Node("OR", left, right)
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.peek()[0] == "AND":
            self.advance()
            right = self.parse_not()
            left = Node("AND", left, right)
        return left

    def parse_not(self):
        if self.peek()[0] == "NOT":
            self.advance()
            operand = self.parse_not()
            return Node("NOT", operand)
        return self.parse_atom()

    def parse_atom(self):
        kind, text = self.peek()
        if kind == "LPAREN":
            self.advance()
            node = self.parse_iff()
            self.expect("RPAREN")
            return node
        if kind == "VAR":
            self.advance()
            return Node("VAR", name=text)
        raise LogicSyntaxError(f"Unexpected token '{text}'")


def parse_expression(expr):
    tokens = tokenize(expr)
    if not tokens:
        raise LogicSyntaxError("Empty expression")
    return Parser(tokens).parse()


def get_variables(node, seen=None):
    if seen is None:
        seen = []
    if node.kind == "VAR":
        if node.name not in seen:
            seen.append(node.name)
    else:
        get_variables(node.left, seen)
        if node.right is not None:
            get_variables(node.right, seen)
    return seen


def evaluate(node, env):
    if node.kind == "VAR":
        return bool(env[node.name])
    if node.kind == "NOT":
        return not evaluate(node.left, env)
    l = evaluate(node.left, env)
    r = evaluate(node.right, env)
    if node.kind == "AND":
        return l and r
    if node.kind == "OR":
        return l or r
    if node.kind == "XOR":
        return l != r
    if node.kind == "IMPLIES":
        return (not l) or r
    if node.kind == "IFF":
        return l == r
    raise LogicSyntaxError(f"Unknown node kind {node.kind}")


def node_to_string(node):
    if node.kind == "VAR":
        return node.name
    if node.kind == "NOT":
        inner = node_to_string(node.left)
        return f"\u00ac{inner}" if node.left.kind == "VAR" else f"\u00ac({inner})"
    sym = {"AND": "\u2227", "OR": "\u2228", "XOR": "\u2295",
           "IMPLIES": "\u2192", "IFF": "\u2194"}[node.kind]
    return f"({node_to_string(node.left)} {sym} {node_to_string(node.right)})"


def sub_expressions(node):
    """Return list of sub-expression nodes in evaluation (post) order for step display."""
    result = []
    def visit(n):
        if n.kind == "VAR":
            return
        visit(n.left)
        if n.right is not None:
            visit(n.right)
        result.append(n)
    visit(node)
    return result


def truth_table(expr):
    node = parse_expression(expr)
    variables = get_variables(node)
    variables.sort()
    subs = sub_expressions(node)
    rows = []
    n = len(variables)
    for combo in itertools.product([True, False], repeat=n):
        env = dict(zip(variables, combo))
        row_subs = []
        for s in subs:
            row_subs.append({"expr": node_to_string(s), "value": evaluate(s, env)})
        final = evaluate(node, env)
        rows.append({
            "assignment": {v: env[v] for v in variables},
            "sub_results": row_subs,
            "result": final
        })
    return {
        "variables": variables,
        "normalized": node_to_string(node),
        "sub_expr_labels": [node_to_string(s) for s in subs],
        "rows": rows
    }


def classify(expr):
    tt = truth_table(expr)
    results = [r["result"] for r in tt["rows"]]
    if all(results):
        cls = "Tautology"
    elif not any(results):
        cls = "Contradiction"
    else:
        cls = "Contingency"
    return {"classification": cls, "table": tt}


def are_equivalent(expr1, expr2):
    node1 = parse_expression(expr1)
    node2 = parse_expression(expr2)
    vars1 = get_variables(node1)
    vars2 = get_variables(node2)
    all_vars = sorted(set(vars1) | set(vars2))
    for combo in itertools.product([True, False], repeat=len(all_vars)):
        env = dict(zip(all_vars, combo))
        if evaluate(node1, env) != evaluate(node2, env):
            return False, env
    return True, None


LAWS = [
    "Double Negation: NOT(NOT P) = P",
    "De Morgan's: NOT(P AND Q) = NOT P OR NOT Q",
    "De Morgan's: NOT(P OR Q) = NOT P AND NOT Q",
    "Identity: P AND TRUE = P,  P OR FALSE = P",
    "Domination: P OR TRUE = TRUE,  P AND FALSE = FALSE",
    "Idempotent: P AND P = P,  P OR P = P",
    "Implication: P -> Q = NOT P OR Q",
    "Biconditional: P <-> Q = (P -> Q) AND (Q -> P)",
    "Distributive: P AND (Q OR R) = (P AND Q) OR (P AND R)",
    "Absorption: P AND (P OR Q) = P",
]


def simplify_expression(expr):
    """
    Rule-based simplification (best-effort, not a full CAS).
    Applies a fixed set of rewrite rules repeatedly until no change,
    then falls back to a minimal Sum-of-Products form derived from the
    truth table if further reduction is desired.
    """
    node = parse_expression(expr)

    def rewrite(n):
        if n.kind == "VAR":
            return n
        if n.kind == "NOT":
            inner = rewrite(n.left)
            if inner.kind == "NOT":  # double negation
                return inner.left
            return Node("NOT", inner)
        left = rewrite(n.left)
        right = rewrite(n.right) if n.right else None
        if n.kind == "IMPLIES":
            return rewrite(Node("OR", Node("NOT", left), right))
        if n.kind == "IFF":
            return Node("AND", Node("IMPLIES", left, right), Node("IMPLIES", right, left))
        if n.kind == "AND" and left.kind == "VAR" and right.kind == "VAR" and left.name == right.name:
            return left  # idempotent
        if n.kind == "OR" and left.kind == "VAR" and right.kind == "VAR" and left.name == right.name:
            return left
        return Node(n.kind, left, right)

    simplified = rewrite(node)
    original_str = node_to_string(node)
    simplified_str = node_to_string(simplified)

    # Derive minimal-ish Sum of Products from truth table (canonical, not minimized)
    variables = get_variables(node)
    variables.sort()
    minterms = []
    for combo in itertools.product([True, False], repeat=len(variables)):
        env = dict(zip(variables, combo))
        if evaluate(node, env):
            term = " \u2227 ".join(v if env[v] else f"\u00ac{v}" for v in variables)
            minterms.append(f"({term})")
    sop = " \u2228 ".join(minterms) if minterms else "FALSE (contradiction)"
    if len(minterms) == 2 ** len(variables):
        sop = "TRUE (tautology)"

    return {
        "original": original_str,
        "rule_simplified": simplified_str,
        "sum_of_products": sop,
        "applicable_laws": LAWS
    }
