"""
Graph Theory operations engine.

Graphs are entered as an edge list, e.g.:
    A-B, B-C, C-D, D-A          (unweighted, undirected)
    A-B:4, B-C:2, C-A:5          (weighted — used by the algorithms module)
    A->B, B->C                   (directed, if directed=True)

Vertices are inferred from the edges unless an explicit vertex list is
given (useful for including isolated vertices with no edges).
"""
import itertools
import re

MAX_HAMILTONIAN_VERTICES = 10  # backtracking search is exponential; cap it
_VERTEX_NAME_RE = re.compile(r"^[A-Za-z0-9_]+$")


class GraphError(Exception):
    pass


def parse_vertices(text):
    text = (text or "").strip()
    if not text:
        return []
    if text.startswith("{") and text.endswith("}"):
        text = text[1:-1]
    vertices = [v.strip() for v in text.split(",") if v.strip() != ""]
    for v in vertices:
        if not _VERTEX_NAME_RE.match(v):
            raise GraphError(
                f"Invalid vertex name '{v}' — vertex names may only contain letters, "
                "numbers, and underscores."
            )
    return vertices


def parse_edges(text, directed=False):
    """Returns a list of dicts: {"u":, "v":, "weight":}. Weight defaults to
    1 if omitted. Accepts 'A-B', 'A-B:5' (undirected) or 'A->B', 'A->B:5'
    (directed)."""
    text = (text or "").strip()
    if text.startswith("{") and text.endswith("}"):
        text = text[1:-1]
    if not text:
        return []

    edges = []
    sep = "->" if directed else "-"
    for raw in text.split(","):
        raw = raw.strip()
        if not raw:
            continue
        weight = 1
        if ":" in raw:
            raw, w = raw.rsplit(":", 1)
            try:
                weight = float(w.strip())
                if weight == int(weight):
                    weight = int(weight)
            except ValueError:
                raise GraphError(f"Invalid weight in edge '{raw}:{w}' — weight must be a number.")
        if sep not in raw:
            expected = "A->B" if directed else "A-B"
            raise GraphError(f"Invalid edge '{raw}' — expected format like '{expected}'.")
        u, v = raw.split(sep, 1)
        u, v = u.strip(), v.strip()
        if not u or not v:
            raise GraphError(f"Invalid edge '{raw}' — both endpoints must be named.")
        if not _VERTEX_NAME_RE.match(u) or not _VERTEX_NAME_RE.match(v):
            raise GraphError(
                f"Invalid edge '{raw}' — vertex names may only contain letters, numbers, "
                "and underscores (check for a typo like a doubled '-')."
            )
        edges.append({"u": u, "v": v, "weight": weight})
    return edges


def build_graph(vertices_text, edges_text, directed=False):
    edges = parse_edges(edges_text, directed=directed)
    explicit_vertices = parse_vertices(vertices_text)

    vertices = list(explicit_vertices)
    for e in edges:
        for x in (e["u"], e["v"]):
            if x not in vertices:
                vertices.append(x)

    if not vertices:
        raise GraphError("Graph has no vertices. Enter at least one vertex or edge.")

    adjacency = {v: [] for v in vertices}
    for e in edges:
        adjacency[e["u"]].append((e["v"], e["weight"]))
        if not directed:
            adjacency[e["v"]].append((e["u"], e["weight"]))

    return {
        "vertices": vertices,
        "edges": edges,
        "directed": directed,
        "adjacency": adjacency,
    }


def degree_sequence(graph):
    """For undirected graphs: degree = number of incident edges (self-loops
    count twice). For directed graphs: returns (in_degree, out_degree) per
    vertex instead."""
    if graph["directed"]:
        in_deg = {v: 0 for v in graph["vertices"]}
        out_deg = {v: 0 for v in graph["vertices"]}
        for e in graph["edges"]:
            out_deg[e["u"]] += 1
            in_deg[e["v"]] += 1
        return {"in_degree": in_deg, "out_degree": out_deg}
    else:
        deg = {v: 0 for v in graph["vertices"]}
        for e in graph["edges"]:
            if e["u"] == e["v"]:
                deg[e["u"]] += 2  # self-loop counts twice
            else:
                deg[e["u"]] += 1
                deg[e["v"]] += 1
        return deg


def handshaking_check(graph):
    """Verifies the Handshaking Theorem: sum of degrees = 2 * |E| (undirected only)."""
    if graph["directed"]:
        return None
    deg = degree_sequence(graph)
    total = sum(deg.values())
    return {
        "degree_sequence": deg,
        "sum_of_degrees": total,
        "edge_count": len(graph["edges"]),
        "twice_edge_count": 2 * len(graph["edges"]),
        "verified": total == 2 * len(graph["edges"]),
    }


def is_simple_graph(graph):
    """No self-loops and no parallel (duplicate) edges."""
    seen = set()
    for e in graph["edges"]:
        if e["u"] == e["v"]:
            return False, f"Self-loop at {e['u']}."
        key = frozenset((e["u"], e["v"])) if not graph["directed"] else (e["u"], e["v"])
        if key in seen:
            return False, f"Parallel edge between {e['u']} and {e['v']}."
        seen.add(key)
    return True, None


def is_complete_graph(graph):
    n = len(graph["vertices"])
    if n <= 1:
        return True
    simple, _ = is_simple_graph(graph)
    if not simple:
        return False
    expected_edges = n * (n - 1) if graph["directed"] else n * (n - 1) // 2
    return len(graph["edges"]) == expected_edges


def is_connected(graph):
    """Connectivity check via BFS from an arbitrary vertex. For directed
    graphs this checks *weak* connectivity (ignoring edge direction)."""
    if not graph["vertices"]:
        return True
    start = graph["vertices"][0]
    # build an undirected adjacency view for the reachability check
    undirected_adj = {v: set() for v in graph["vertices"]}
    for e in graph["edges"]:
        undirected_adj[e["u"]].add(e["v"])
        undirected_adj[e["v"]].add(e["u"])

    visited = {start}
    queue = [start]
    while queue:
        cur = queue.pop(0)
        for nb in undirected_adj[cur]:
            if nb not in visited:
                visited.add(nb)
                queue.append(nb)
    return len(visited) == len(graph["vertices"])


def is_bipartite(graph):
    """2-colors the graph via BFS. Returns (is_bipartite, coloring_or_None,
    conflict_edge_or_None)."""
    undirected_adj = {v: set() for v in graph["vertices"]}
    for e in graph["edges"]:
        undirected_adj[e["u"]].add(e["v"])
        undirected_adj[e["v"]].add(e["u"])

    color = {}
    for start in graph["vertices"]:
        if start in color:
            continue
        color[start] = 0
        queue = [start]
        while queue:
            cur = queue.pop(0)
            for nb in undirected_adj[cur]:
                if nb not in color:
                    color[nb] = 1 - color[cur]
                    queue.append(nb)
                elif color[nb] == color[cur]:
                    return False, None, (cur, nb)
    return True, color, None


def euler_path_or_circuit(graph):
    """Determines existence of an Euler circuit/path (undirected graphs)
    using the standard degree-parity theorem, then constructs one via
    Hierholzer's algorithm if it exists, with a step trace."""
    if graph["directed"]:
        raise GraphError("Euler path/circuit check currently supports undirected graphs only.")
    if not is_connected(graph):
        return {"exists": False, "type": None, "reason": "Graph is not connected.", "path": None, "steps": []}

    deg = degree_sequence(graph)
    odd_vertices = [v for v, d in deg.items() if d % 2 == 1]

    if len(odd_vertices) == 0:
        kind = "circuit"
        start = graph["vertices"][0]
    elif len(odd_vertices) == 2:
        kind = "path"
        start = odd_vertices[0]
    else:
        return {
            "exists": False, "type": None,
            "reason": f"{len(odd_vertices)} vertices have odd degree ({odd_vertices}); "
                      "an Euler path/circuit needs exactly 0 (circuit) or 2 (path) odd-degree vertices.",
            "path": None, "steps": [],
        }

    # Hierholzer's algorithm
    adj = {v: list(neighbors) for v, neighbors in graph["adjacency"].items()}
    steps = []
    stack = [start]
    circuit = []
    while stack:
        v = stack[-1]
        if adj[v]:
            u, w = adj[v].pop()
            # remove the matching reverse edge (undirected, one copy)
            for i, (x, wt) in enumerate(adj[u]):
                if x == v:
                    adj[u].pop(i)
                    break
            steps.append(f"Traverse edge {v}-{u}, push {u}.")
            stack.append(u)
        else:
            circuit.append(stack.pop())
    circuit.reverse()

    return {
        "exists": True, "type": kind, "reason": None,
        "path": circuit, "steps": steps, "start_vertex": start,
        "odd_degree_vertices": odd_vertices,
    }


def hamiltonian_path_or_cycle(graph, find_cycle=True):
    """Backtracking search for a Hamiltonian path/cycle (visits every
    vertex exactly once). This is NP-hard in general — capped at
    MAX_HAMILTONIAN_VERTICES vertices, since a full search is exponential
    and would hang the server on larger graphs. Returns whether one was
    found by *this* search; a 'not found' result on a graph at the cap
    is not a formal proof of non-existence beyond what was searched."""
    n = len(graph["vertices"])
    if n == 0:
        return {"exists": False, "path": None, "capped": False,
                "reason": "Graph has no vertices."}
    if n > MAX_HAMILTONIAN_VERTICES:
        return {
            "exists": None, "path": None, "capped": True,
            "reason": f"Graph has {n} vertices, above the search cap of "
                      f"{MAX_HAMILTONIAN_VERTICES} (Hamiltonian search is NP-hard; "
                      "exhaustive search isn't practical beyond this size here)."
        }

    adj = {v: set(nb for nb, _ in neighbors) for v, neighbors in graph["adjacency"].items()}
    vertices = graph["vertices"]

    def backtrack(path, visited):
        if len(path) == n:
            if not find_cycle:
                return list(path)
            if path[0] in adj[path[-1]]:
                return list(path)
            return None
        for nxt in adj[path[-1]]:
            if nxt not in visited:
                visited.add(nxt)
                path.append(nxt)
                result = backtrack(path, visited)
                if result:
                    return result
                path.pop()
                visited.remove(nxt)
        return None

    for start in vertices:
        result = backtrack([start], {start})
        if result:
            return {"exists": True, "path": result, "capped": False, "reason": None}

    kind = "cycle" if find_cycle else "path"
    return {"exists": False, "path": None, "capped": False,
            "reason": f"No Hamiltonian {kind} was found by exhaustive search."}
