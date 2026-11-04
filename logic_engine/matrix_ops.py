"""Matrix operations engine: add, subtract, multiply, transpose, determinant, inverse."""


class MatrixError(Exception):
    pass


MAX_DIM = 8   # cofactor expansion is O(n!); 8x8 is instant, 80x80 would never finish


def parse_matrix(text):
    """Parses '1,2;3,4' (rows separated by ';', entries by ',') into a
    list of lists of floats/ints."""
    text = (text or "").strip()
    if not text:
        raise MatrixError("Matrix input is empty.")
    rows = [r.strip() for r in text.split(";") if r.strip() != ""]
    matrix = []
    width = None
    for r in rows:
        entries = [e.strip() for e in r.split(",") if e.strip() != ""]
        if not entries:
            raise MatrixError("A row is empty — check for a stray ';'.")
        parsed_row = []
        for e in entries:
            try:
                v = float(e)
                if v == int(v):
                    v = int(v)
                parsed_row.append(v)
            except ValueError:
                raise MatrixError(f"'{e}' is not a valid number.")
        if width is None:
            width = len(parsed_row)
        elif len(parsed_row) != width:
            raise MatrixError("All rows must have the same number of columns.")
        matrix.append(parsed_row)
        if len(matrix) > MAX_DIM or len(parsed_row) > MAX_DIM:
            raise MatrixError(f"Matrices are limited to {MAX_DIM}x{MAX_DIM} here.")
    return matrix


def dims(m):
    return len(m), (len(m[0]) if m else 0)


def fmt(m):
    return "; ".join(", ".join(str(x) for x in row) for row in m)


def add(a, b):
    ra, ca = dims(a)
    rb, cb = dims(b)
    if (ra, ca) != (rb, cb):
        raise MatrixError(f"Cannot add a {ra}x{ca} matrix to a {rb}x{cb} matrix — dimensions must match.")
    return [[a[i][j] + b[i][j] for j in range(ca)] for i in range(ra)]


def subtract(a, b):
    ra, ca = dims(a)
    rb, cb = dims(b)
    if (ra, ca) != (rb, cb):
        raise MatrixError(f"Cannot subtract a {rb}x{cb} matrix from a {ra}x{ca} matrix — dimensions must match.")
    return [[a[i][j] - b[i][j] for j in range(ca)] for i in range(ra)]


def multiply(a, b):
    ra, ca = dims(a)
    rb, cb = dims(b)
    if ca != rb:
        raise MatrixError(f"Cannot multiply a {ra}x{ca} matrix by a {rb}x{cb} matrix — "
                           f"inner dimensions must match ({ca} != {rb}).")
    result = [[0] * cb for _ in range(ra)]
    steps = []
    for i in range(ra):
        for j in range(cb):
            terms = [a[i][k] * b[k][j] for k in range(ca)]
            result[i][j] = sum(terms)
            steps.append(f"C[{i+1}][{j+1}] = " + " + ".join(
                f"({a[i][k]}\u00d7{b[k][j]})" for k in range(ca)) + f" = {result[i][j]}")
    return result, steps


def transpose(a):
    ra, ca = dims(a)
    return [[a[i][j] for i in range(ra)] for j in range(ca)]


def _minor(m, i, j):
    return [row[:j] + row[j+1:] for row_idx, row in enumerate(m) if row_idx != i]


def determinant(m, _steps=None):
    """Cofactor expansion along the first row. Returns (value, steps)."""
    r, c = dims(m)
    if r != c:
        raise MatrixError(f"Determinant is only defined for square matrices; got {r}x{c}.")
    if _steps is None:
        _steps = []

    if r == 1:
        return m[0][0], _steps
    if r == 2:
        val = m[0][0] * m[1][1] - m[0][1] * m[1][0]
        _steps.append(f"det = ({m[0][0]}\u00d7{m[1][1]}) - ({m[0][1]}\u00d7{m[1][0]}) = {val}")
        return val, _steps

    total = 0
    terms = []
    for j in range(c):
        sign = 1 if j % 2 == 0 else -1
        minor = _minor(m, 0, j)
        minor_det, _ = determinant(minor, [])
        term = sign * m[0][j] * minor_det
        total += term
        terms.append(f"{'+' if sign > 0 else '-'}({m[0][j]}\u00d7det(minor_{1}{j+1}))={term}")
    _steps.append(f"Cofactor expansion along row 1: " + " ".join(terms) + f" = {total}")
    return total, _steps


def inverse(m):
    r, c = dims(m)
    if r != c:
        raise MatrixError(f"Inverse is only defined for square matrices; got {r}x{c}.")
    det, det_steps = determinant(m)
    if det == 0:
        raise MatrixError("Matrix is singular (determinant = 0) — it has no inverse.")

    n = r
    if n == 1:
        return [[1 / m[0][0]]], det, det_steps

    # Matrix of cofactors -> adjugate (transpose of cofactor matrix)
    cof = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            sign = 1 if (i + j) % 2 == 0 else -1
            minor = _minor(m, i, j)
            minor_det, _ = determinant(minor, [])
            cof[i][j] = sign * minor_det
    adj = transpose(cof)
    inv = [[adj[i][j] / det for j in range(n)] for i in range(n)]
    # clean up -0.0 and near-integer float noise for display
    inv = [[round(x, 10) for x in row] for row in inv]
    inv = [[int(x) if x == int(x) else x for x in row] for row in inv]
    return inv, det, det_steps


def adjacency_matrix(vertices, edges, directed=False):
    """Builds the adjacency matrix for a graph — used to bridge the Graph
    Theory module into the Matrices module, per the syllabus's overlap
    between the two topics."""
    idx = {v: i for i, v in enumerate(vertices)}
    n = len(vertices)
    m = [[0] * n for _ in range(n)]
    for e in edges:
        i, j = idx[e["u"]], idx[e["v"]]
        m[i][j] += 1
        if not directed:
            m[j][i] += 1
    return m


def incidence_matrix(vertices, edges, directed=False):
    idx = {v: i for i, v in enumerate(vertices)}
    n = len(vertices)
    m = [[0] * len(edges) for _ in range(n)]
    for k, e in enumerate(edges):
        i, j = idx[e["u"]], idx[e["v"]]
        if directed:
            m[i][k] = -1
            m[j][k] = 1
        else:
            m[i][k] = 1
            m[j][k] = 1
    return m
