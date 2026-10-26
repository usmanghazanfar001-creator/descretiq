"""
Predicate Logic Engine
------------------------
Since full first-order predicate evaluation requires a defined domain,
this engine evaluates simple predicates of the form:
    P(x): <boolean python-safe expression in x>
over a user-supplied finite domain, and evaluates quantifiers:
    forall x in D, P(x)
    exists x in D, P(x)
    exists! x in D, P(x)   (unique existential)
Also supports nested quantifiers over two variables, and negation
of quantified statements (via De Morgan equivalences for quantifiers).
"""
import ast
import operator as op

ALLOWED_BINOPS = {
    ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul,
    ast.Div: op.truediv, ast.Mod: op.mod, ast.Pow: op.pow,
    ast.FloorDiv: op.floordiv,
}
ALLOWED_CMPOPS = {
    ast.Lt: op.lt, ast.LtE: op.le, ast.Gt: op.gt, ast.GtE: op.ge,
    ast.Eq: op.eq, ast.NotEq: op.ne,
}
ALLOWED_BOOLOPS = {ast.And: all, ast.Or: any}


class PredicateError(Exception):
    pass


def _safe_eval(node, variables):
    if isinstance(node, ast.Expression):
        return _safe_eval(node.body, variables)
    if isinstance(node, ast.BoolOp):
        values = [_safe_eval(v, variables) for v in node.values]
        return ALLOWED_BOOLOPS[type(node.op)](values)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not _safe_eval(node.operand, variables)
    if isinstance(node, ast.BinOp):
        l = _safe_eval(node.left, variables)
        r = _safe_eval(node.right, variables)
        return ALLOWED_BINOPS[type(node.op)](l, r)
    if isinstance(node, ast.Compare):
        left = _safe_eval(node.left, variables)
        result = True
        for cmp_op, comparator in zip(node.ops, node.comparators):
            right = _safe_eval(comparator, variables)
            try:
                comparison = ALLOWED_CMPOPS[type(cmp_op)](left, right)
            except TypeError:
                raise PredicateError(
                    f"Cannot compare {left!r} and {right!r} — check that your domain "
                    "contains only numbers if the predicate uses numeric comparisons "
                    "like > or <."
                )
            result = result and comparison
            left = right
        return result
    if isinstance(node, ast.Name):
        if node.id not in variables:
            raise PredicateError(f"Unknown identifier '{node.id}'")
        return variables[node.id]
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Call):
        fname = node.func.id if isinstance(node.func, ast.Name) else None
        args = [_safe_eval(a, variables) for a in node.args]
        if fname == "abs":
            return abs(*args)
        if fname == "isprime":
            return _isprime(args[0])
        raise PredicateError(f"Function '{fname}' not allowed")
    raise PredicateError(f"Disallowed expression: {ast.dump(node)}")


def _isprime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def evaluate_predicate(predicate_expr, variables):
    """predicate_expr: python-boolean-like string e.g. 'x % 2 == 0'"""
    try:
        tree = ast.parse(predicate_expr, mode="eval")
    except SyntaxError as e:
        raise PredicateError(f"Syntax error in predicate: {e}")
    return bool(_safe_eval(tree, variables))


def parse_domain(domain_str):
    """Parses domain like '1,2,3,4,5' or '1..10' into a list of ints/values.
    Tolerates a domain pasted with surrounding set braces, e.g. '{1,2,3}',
    since users are used to that notation from the Set Theory module."""
    domain_str = domain_str.strip()
    if domain_str.startswith("{") and domain_str.endswith("}"):
        domain_str = domain_str[1:-1].strip()
    if ".." in domain_str:
        lo, hi = domain_str.split("..")
        return list(range(int(lo.strip()), int(hi.strip()) + 1))
    items = [x.strip() for x in domain_str.split(",") if x.strip() != ""]
    parsed = []
    for it in items:
        try:
            parsed.append(int(it))
        except ValueError:
            try:
                parsed.append(float(it))
            except ValueError:
                parsed.append(it)
    return parsed


def quantifier_eval(quantifier, var_name, domain, predicate_expr):
    domain_vals = parse_domain(domain)
    satisfying = []
    for val in domain_vals:
        try:
            result = evaluate_predicate(predicate_expr, {var_name: val})
        except PredicateError as e:
            raise
        if result:
            satisfying.append(val)

    if quantifier == "forall":
        truth = len(satisfying) == len(domain_vals)
        witness = None if truth else next((v for v in domain_vals if v not in satisfying), None)
    elif quantifier == "exists":
        truth = len(satisfying) > 0
        witness = satisfying[0] if satisfying else None
    elif quantifier == "exists!":
        truth = len(satisfying) == 1
        witness = satisfying[0] if satisfying else None
    else:
        raise PredicateError(f"Unknown quantifier '{quantifier}'")

    return {
        "quantifier": quantifier,
        "variable": var_name,
        "domain": domain_vals,
        "predicate": predicate_expr,
        "satisfying_values": satisfying,
        "truth_value": truth,
        "witness": witness
    }


def negate_quantifier_statement(quantifier, var_name, predicate_expr):
    """Applies quantifier negation (De Morgan for quantifiers) symbolically."""
    if quantifier == "forall":
        return f"\u2203{var_name}, \u00ac({predicate_expr})"
    if quantifier == "exists":
        return f"\u2200{var_name}, \u00ac({predicate_expr})"
    if quantifier == "exists!":
        return f"\u00ac\u2203!{var_name}, ({predicate_expr})  \u2261  (\u2200{var_name}, \u00ac({predicate_expr})) \u2228 (\u2203x\u2260y, P(x)\u2227P(y))"
    raise PredicateError("Unknown quantifier")


def nested_quantifier_eval(outer_q, outer_var, outer_domain, inner_q, inner_var, inner_domain, predicate_expr):
    outer_vals = parse_domain(outer_domain)
    inner_vals = parse_domain(inner_domain)
    detail_rows = []
    outer_results = []

    for ov in outer_vals:
        satisfying_inner = []
        for iv in inner_vals:
            env = {outer_var: ov, inner_var: iv}
            try:
                tree = ast.parse(predicate_expr, mode="eval")
                res = bool(_safe_eval(tree, env))
            except Exception as e:
                raise PredicateError(str(e))
            if res:
                satisfying_inner.append(iv)
        if inner_q == "forall":
            inner_truth = len(satisfying_inner) == len(inner_vals)
        elif inner_q == "exists":
            inner_truth = len(satisfying_inner) > 0
        else:  # exists!
            inner_truth = len(satisfying_inner) == 1
        detail_rows.append({outer_var: ov, "satisfying_inner": satisfying_inner, "inner_truth": inner_truth})
        outer_results.append(inner_truth)

    if outer_q == "forall":
        final = all(outer_results)
    elif outer_q == "exists":
        final = any(outer_results)
    else:
        final = sum(outer_results) == 1

    return {
        "statement": f"{outer_q} {outer_var}\u2208D1 {inner_q} {inner_var}\u2208D2, {predicate_expr}",
        "detail": detail_rows,
        "truth_value": final
    }


TRANSLATION_EXAMPLES = [
    {"english": "Every student has taken a math course.",
     "formal": "\u2200x (Student(x) \u2192 \u2203y (MathCourse(y) \u2227 Taken(x, y)))"},
    {"english": "Some student has taken every math course.",
     "formal": "\u2203x (Student(x) \u2227 \u2200y (MathCourse(y) \u2192 Taken(x, y)))"},
    {"english": "There is exactly one student who has failed the course.",
     "formal": "\u2203!x (Student(x) \u2227 Failed(x))"},
    {"english": "No student has failed every course.",
     "formal": "\u00ac\u2203x (Student(x) \u2227 \u2200y (Course(y) \u2192 Failed(x, y)))"},
    {"english": "If a number is even, then it is not odd.",
     "formal": "\u2200x (Even(x) \u2192 \u00acOdd(x))"},
]
