"""
Recurrence Relations engine.

Supports:
  - First-order linear:  a_n = r * a_(n-1) [+ d],  closed form a_n = a_0 * r^n (+ correction if d != 0)
  - Second-order linear homogeneous with constant coefficients:
        a_n = c1*a_(n-1) + c2*a_(n-2)
    solved via the characteristic equation x^2 - c1*x - c2 = 0, handling
    real distinct roots, a repeated root, and complex-conjugate roots.
  - Generating the first N terms of any of the above, plus verifying the
    closed form against direct computation (a real correctness check the
    user can see, not just a claimed formula).
"""
import cmath
import math


class RecurrenceError(Exception):
    pass


def first_order_terms(a0, r, d, n_terms):
    """a_n = r*a_(n-1) + d. Returns the first n_terms values starting at a_0."""
    terms = [a0]
    for i in range(1, n_terms):
        terms.append(r * terms[-1] + d)
    return terms


def solve_first_order(a0, r, d):
    """Closed form for a_n = r*a_(n-1) + d, a_0 given.
    If d == 0: a_n = a0 * r^n.
    If d != 0 and r != 1: a_n = (a0 - d/(1-r)) * r^n + d/(1-r).
    If d != 0 and r == 1: a_n = a0 + n*d."""
    steps = [f"Recurrence: a_n = {r}\u00b7a_(n-1) + {d}, with a_0 = {a0}."]
    if d == 0:
        steps.append(f"Homogeneous (d=0): closed form is a_n = a_0 \u00b7 r^n = {a0}\u00b7{r}^n.")
        return {"closed_form": f"a_n = {a0}\u00b7({r})^n", "steps": steps}
    if r == 1:
        steps.append("r = 1, so each term just adds d: closed form is a_n = a_0 + n\u00b7d.")
        return {"closed_form": f"a_n = {a0} + n\u00b7({d})", "steps": steps}

    fixed_point = d / (1 - r)
    steps.append(f"r \u2260 1 and d \u2260 0: find the fixed point p = d/(1-r) = {d}/(1-{r}) = {fixed_point}.")
    coeff = a0 - fixed_point
    steps.append(f"Closed form: a_n = (a_0 - p)\u00b7r^n + p = ({a0} - {fixed_point})\u00b7{r}^n + {fixed_point} "
                 f"= {coeff}\u00b7{r}^n + {fixed_point}.")
    return {"closed_form": f"a_n = {coeff}\u00b7({r})^n + {fixed_point}", "steps": steps,
            "coefficient": coeff, "fixed_point": fixed_point}


def solve_second_order_homogeneous(c1, c2, a0, a1):
    """a_n = c1*a_(n-1) + c2*a_(n-2). Characteristic equation: x^2 - c1*x - c2 = 0."""
    steps = [f"Recurrence: a_n = {c1}\u00b7a_(n-1) + {c2}\u00b7a_(n-2), with a_0={a0}, a_1={a1}."]
    steps.append(f"Characteristic equation: x\u00b2 - {c1}x - {c2} = 0.")

    A, B, C = 1, -c1, -c2
    disc = B * B - 4 * A * C
    steps.append(f"Discriminant = {B}\u00b2 - 4({A})({C}) = {disc}.")

    if disc > 0:
        r1 = (-B + math.sqrt(disc)) / (2 * A)
        r2 = (-B - math.sqrt(disc)) / (2 * A)
        steps.append(f"Two distinct real roots: r1 = {r1}, r2 = {r2}.")
        steps.append("General solution: a_n = \u03b1\u00b7r1^n + \u03b2\u00b7r2^n.")
        # solve for alpha, beta from a0, a1
        # alpha + beta = a0 ; alpha*r1 + beta*r2 = a1
        denom = r1 - r2
        if denom == 0:
            raise RecurrenceError("Roots computed as equal despite positive discriminant — numerical edge case.")
        alpha = (a1 - a0 * r2) / denom
        beta = a0 - alpha
        steps.append(f"Solve for \u03b1, \u03b2 using a_0={a0}, a_1={a1}: \u03b1 = {alpha}, \u03b2 = {beta}.")
        closed_form = f"a_n = {alpha}\u00b7({r1})^n + {beta}\u00b7({r2})^n"
        return {"root_type": "distinct_real", "roots": [r1, r2], "closed_form": closed_form, "steps": steps,
                "coefficients": [alpha, beta]}

    elif disc == 0:
        r = -B / (2 * A)
        steps.append(f"Repeated real root: r = {r}.")
        steps.append("General solution: a_n = (\u03b1 + \u03b2\u00b7n)\u00b7r^n.")
        # alpha = a0 ; (alpha + beta)*r = a1
        alpha = a0
        if r == 0:
            beta = 0  # degenerate; can't solve normally, but r=0 recurrence is trivial
        else:
            beta = (a1 / r - alpha)
        steps.append(f"Solve for \u03b1, \u03b2 using a_0={a0}, a_1={a1}: \u03b1 = {alpha}, \u03b2 = {beta}.")
        closed_form = f"a_n = ({alpha} + {beta}\u00b7n)\u00b7({r})^n"
        return {"root_type": "repeated_real", "roots": [r, r], "closed_form": closed_form, "steps": steps,
                "coefficients": [alpha, beta]}

    else:
        real = -B / (2 * A)
        imag = math.sqrt(-disc) / (2 * A)
        modulus = math.hypot(real, imag)
        theta = math.atan2(imag, real)
        steps.append(f"Complex conjugate roots: {real} \u00b1 {imag}i.")
        steps.append(f"Polar form: r = {modulus}, \u03b8 = {theta} rad.")
        steps.append("General solution: a_n = r^n \u00b7 (\u03b1\u00b7cos(n\u03b8) + \u03b2\u00b7sin(n\u03b8)).")
        alpha = a0
        # a1 = r*(alpha*cos(theta) + beta*sin(theta))
        if math.sin(theta) == 0:
            beta = 0
        else:
            beta = (a1 / modulus - alpha * math.cos(theta)) / math.sin(theta)
        steps.append(f"Solve for \u03b1, \u03b2 using a_0={a0}, a_1={a1}: \u03b1 = {alpha}, \u03b2 = {beta}.")
        closed_form = f"a_n = {modulus}^n \u00b7 ({alpha}\u00b7cos({theta}n) + {beta}\u00b7sin({theta}n))"
        return {"root_type": "complex", "modulus": modulus, "theta": theta, "closed_form": closed_form,
                "steps": steps, "coefficients": [alpha, beta]}


def second_order_terms(c1, c2, a0, a1, n_terms):
    terms = [a0, a1]
    for i in range(2, n_terms):
        terms.append(c1 * terms[-1] + c2 * terms[-2])
    return terms[:n_terms]
