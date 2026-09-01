"""
Graph Algorithms engine: BFS, DFS, Dijkstra's shortest path, Bellman-Ford
(handles negative weights, detects negative cycles), Floyd-Warshall
(all-pairs shortest paths), topological sort (Kahn's algorithm), and
Prim's/Kruskal's minimum spanning tree — each returning a full
step-by-step trace, not just the final answer.
"""
import heapq
from logic_engine.graph_ops import GraphError

MAX_FLOYD_WARSHALL_VERTICES = 15  # O(V^3); keep the server responsive


def bfs(graph, start):
    if start not in graph["adjacency"]:
        raise GraphError(f"Start vertex '{start}' is not in the graph.")

    visited = {start}
    order = [start]
    queue = [start]
    parent = {start: None}
    steps = [{"action": f"Start BFS at {start}.", "queue": list(queue), "visited": list(visited)}]

    while queue:
        cur = queue.pop(0)
        neighbors = sorted(n for n, _ in graph["adjacency"][cur])
        for nb in neighbors:
            if nb not in visited:
                visited.add(nb)
                parent[nb] = cur
                order.append(nb)
                queue.append(nb)
                steps.append({
                    "action": f"Visit {nb} from {cur}, enqueue {nb}.",
                    "queue": list(queue), "visited": list(visited),
                })

    return {
        "algorithm": "BFS", "start": start, "visit_order": order,
        "parent": parent, "steps": steps,
        "reached_all": len(visited) == len(graph["vertices"]),
    }


def dfs(graph, start):
    if start not in graph["adjacency"]:
        raise GraphError(f"Start vertex '{start}' is not in the graph.")

    visited = set()
    order = []
    parent = {start: None}
    steps = []

    def visit(v, came_from):
        visited.add(v)
        order.append(v)
        steps.append({"action": f"Visit {v}" + (f" from {came_from}." if came_from else " (start)."),
                       "visited": list(visited)})
        for nb in sorted(n for n, _ in graph["adjacency"][v]):
            if nb not in visited:
                parent[nb] = v
                visit(nb, v)

    visit(start, None)

    return {
        "algorithm": "DFS", "start": start, "visit_order": order,
        "parent": parent, "steps": steps,
        "reached_all": len(visited) == len(graph["vertices"]),
    }


def dijkstra(graph, start):
    """Requires non-negative edge weights. Returns shortest distances from
    start to every reachable vertex, plus a full relaxation trace."""
    if start not in graph["adjacency"]:
        raise GraphError(f"Start vertex '{start}' is not in the graph.")
    for e in graph["edges"]:
        if e["weight"] < 0:
            raise GraphError(f"Dijkstra's algorithm requires non-negative weights; "
                              f"edge {e['u']}-{e['v']} has weight {e['weight']}.")

    dist = {v: float("inf") for v in graph["vertices"]}
    dist[start] = 0
    parent = {start: None}
    visited = set()
    pq = [(0, start)]
    steps = []

    while pq:
        d, u = heapq.heappop(pq)
        if u in visited:
            continue
        visited.add(u)
        steps.append({"action": f"Finalize {u} with distance {d}.", "vertex": u, "distance": d})

        for v, w in graph["adjacency"][u]:
            if v in visited:
                continue
            new_dist = d + w
            if new_dist < dist[v]:
                old = dist[v]
                dist[v] = new_dist
                parent[v] = u
                old_str = "\u221e" if old == float("inf") else str(old)
                steps.append({
                    "action": f"Relax edge {u}->{v} (weight {w}): dist[{v}] = min({old_str}, {d}+{w}) = {new_dist}.",
                    "vertex": v, "distance": new_dist,
                })
                heapq.heappush(pq, (new_dist, v))

    unreachable = [v for v, d in dist.items() if d == float("inf")]
    paths = {}
    for v in graph["vertices"]:
        if dist[v] == float("inf"):
            paths[v] = None
            continue
        path = []
        cur = v
        while cur is not None:
            path.append(cur)
            cur = parent.get(cur)
        paths[v] = list(reversed(path))

    return {
        "algorithm": "Dijkstra", "start": start,
        "distances": {v: (None if d == float("inf") else d) for v, d in dist.items()},
        "parent": parent, "paths": paths,
        "unreachable": unreachable, "steps": steps,
    }


def bellman_ford(graph, start):
    """Single-source shortest paths, allowing negative edge weights.
    Runs |V|-1 relaxation rounds then does one extra pass to detect a
    negative-weight cycle reachable from start (in which case shortest
    paths through it are undefined, and this is reported rather than a
    made-up number)."""
    if start not in graph["adjacency"]:
        raise GraphError(f"Start vertex '{start}' is not in the graph.")

    vertices = graph["vertices"]
    # For an undirected graph, every edge relaxes in both directions —
    # a single negative undirected edge is itself a negative cycle
    # (walk back and forth along it), which the detection pass below
    # will correctly flag.
    directed_edges = []
    for e in graph["edges"]:
        directed_edges.append((e["u"], e["v"], e["weight"]))
        if not graph["directed"]:
            directed_edges.append((e["v"], e["u"], e["weight"]))

    dist = {v: float("inf") for v in vertices}
    dist[start] = 0
    parent = {start: None}
    steps = [{"action": f"Initialize dist[{start}] = 0, all others = \u221e."}]

    n = len(vertices)
    for i in range(n - 1):
        updated = False
        for u, v, w in directed_edges:
            if dist[u] != float("inf") and dist[u] + w < dist[v]:
                old = "\u221e" if dist[v] == float("inf") else dist[v]
                dist[v] = dist[u] + w
                parent[v] = u
                updated = True
                steps.append({
                    "action": f"Pass {i + 1}: relax {u}->{v} (weight {w}): "
                              f"dist[{v}] = min({old}, {dist[u]}+{w}) = {dist[v]}.",
                    "vertex": v, "distance": dist[v],
                })
        if not updated:
            steps.append({"action": f"Pass {i + 1}: no distance changed — converged early."})
            break

    negative_cycle_vertices = []
    for u, v, w in directed_edges:
        if dist[u] != float("inf") and dist[u] + w < dist[v]:
            negative_cycle_vertices.append(v)
    has_negative_cycle = len(negative_cycle_vertices) > 0
    if has_negative_cycle:
        steps.append({
            "action": f"Extra pass still relaxes edges into {sorted(set(negative_cycle_vertices))} "
                      "\u2014 a negative-weight cycle is reachable from the source, so shortest "
                      "paths through it are undefined."
        })

    unreachable = [v for v in vertices if dist[v] == float("inf")]
    paths = {}
    for v in vertices:
        if dist[v] == float("inf") or has_negative_cycle:
            paths[v] = None
            continue
        path, cur, guard = [], v, 0
        while cur is not None and guard <= n:
            path.append(cur)
            cur = parent.get(cur)
            guard += 1
        paths[v] = list(reversed(path))

    return {
        "algorithm": "Bellman-Ford", "start": start,
        "distances": {v: (None if (has_negative_cycle or d == float("inf")) else d)
                      for v, d in dist.items()},
        "parent": parent, "paths": paths,
        "unreachable": unreachable, "steps": steps,
        "has_negative_cycle": has_negative_cycle,
    }


def floyd_warshall(graph):
    """All-pairs shortest paths. Handles negative edge weights (unlike
    Dijkstra) but not negative cycles, which are detected and reported
    rather than silently producing a wrong 'shortest' distance."""
    vertices = graph["vertices"]
    n = len(vertices)
    if n == 0:
        raise GraphError("Graph has no vertices.")
    if n > MAX_FLOYD_WARSHALL_VERTICES:
        raise GraphError(
            f"Floyd-Warshall is O(V\u00b3); this demo caps it at "
            f"{MAX_FLOYD_WARSHALL_VERTICES} vertices (graph has {n})."
        )
    idx = {v: i for i, v in enumerate(vertices)}
    INF = float("inf")
    dist = [[INF] * n for _ in range(n)]
    nxt = [[None] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
        nxt[i][i] = i
    for e in graph["edges"]:
        i, j, w = idx[e["u"]], idx[e["v"]], e["weight"]
        if w < dist[i][j]:
            dist[i][j] = w
            nxt[i][j] = j
        if not graph["directed"] and w < dist[j][i]:
            dist[j][i] = w
            nxt[j][i] = i

    steps = []
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    old = "\u221e" if dist[i][j] == INF else dist[i][j]
                    dist[i][j] = dist[i][k] + dist[k][j]
                    nxt[i][j] = nxt[i][k]
                    if len(steps) < 200:  # cap trace length for large graphs
                        steps.append({
                            "action": f"Via {vertices[k]}: dist[{vertices[i]}][{vertices[j]}] "
                                      f"improved from {old} to {dist[i][j]}."
                        })
    if len(steps) == 200:
        steps.append({"action": "(further improvement steps omitted for brevity)"})

    negative_cycle = any(dist[i][i] < 0 for i in range(n))

    def reconstruct(i, j):
        if nxt[i][j] is None:
            return None
        path = [vertices[i]]
        guard = 0
        while i != j and guard <= n:
            i = nxt[i][j]
            path.append(vertices[i])
            guard += 1
        return path

    distance_matrix = {
        vertices[i]: {
            vertices[j]: (None if (dist[i][j] == INF or negative_cycle) else dist[i][j])
            for j in range(n)
        } for i in range(n)
    }
    paths = {
        vertices[i]: {vertices[j]: (None if negative_cycle else reconstruct(i, j)) for j in range(n)}
        for i in range(n)
    }

    return {
        "algorithm": "Floyd-Warshall", "vertices": vertices,
        "distance_matrix": distance_matrix, "paths": paths,
        "steps": steps, "has_negative_cycle": negative_cycle,
    }


def topological_sort(graph):
    """Kahn's algorithm. Only defined for directed graphs; raises if the
    graph has a cycle (no valid topological order exists). Ties are
    broken lexicographically for a deterministic, reproducible order."""
    if not graph["directed"]:
        raise GraphError("Topological sort is defined for directed graphs only.")
    vertices = graph["vertices"]
    if not vertices:
        raise GraphError("Graph has no vertices.")

    in_degree = {v: 0 for v in vertices}
    for e in graph["edges"]:
        in_degree[e["v"]] += 1
    adj = {v: sorted(n for n, _ in graph["adjacency"][v]) for v in vertices}

    heap = sorted(v for v in vertices if in_degree[v] == 0)
    heapq.heapify(heap)
    order = []
    steps = [{"action": f"Vertices with in-degree 0: {heap}."}]

    while heap:
        v = heapq.heappop(heap)
        order.append(v)
        steps.append({"action": f"Remove {v} (in-degree 0) \u2014 add to order.", "vertex": v})
        for nb in adj[v]:
            in_degree[nb] -= 1
            if in_degree[nb] == 0:
                heapq.heappush(heap, nb)
                steps.append({"action": f"In-degree of {nb} drops to 0 \u2014 add to the ready queue."})

    if len(order) != len(vertices):
        remaining = [v for v in vertices if v not in order]
        raise GraphError(
            f"No topological order exists \u2014 the graph has a cycle involving {remaining}. "
            "Topological sort is only defined for a DAG (Directed Acyclic Graph)."
        )

    return {"algorithm": "Topological Sort", "order": order, "steps": steps}


class _UnionFind:
    def __init__(self, items):
        self.parent = {x: x for x in items}
        self.rank = {x: 0 for x in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def kruskal_mst(graph):
    if graph["directed"]:
        raise GraphError("Minimum Spanning Tree is defined for undirected graphs.")
    if not graph["vertices"]:
        raise GraphError("Graph has no vertices.")

    uf = _UnionFind(graph["vertices"])
    sorted_edges = sorted(graph["edges"], key=lambda e: e["weight"])
    mst_edges = []
    steps = []
    total_weight = 0

    for e in sorted_edges:
        if uf.find(e["u"]) != uf.find(e["v"]):
            uf.union(e["u"], e["v"])
            mst_edges.append(e)
            total_weight += e["weight"]
            steps.append({"action": f"Add edge {e['u']}-{e['v']} (weight {e['weight']}) — connects two different components.",
                           "included": True, "edge": e})
        else:
            steps.append({"action": f"Skip edge {e['u']}-{e['v']} (weight {e['weight']}) — would form a cycle.",
                           "included": False, "edge": e})

    connected = len(mst_edges) == len(graph["vertices"]) - 1
    return {
        "algorithm": "Kruskal", "mst_edges": mst_edges, "total_weight": total_weight,
        "steps": steps, "is_spanning": connected,
        "reason": None if connected else "Graph is disconnected — no single spanning tree covers all vertices; "
                                          "this is a minimum spanning FOREST.",
    }


def prim_mst(graph, start=None):
    if graph["directed"]:
        raise GraphError("Minimum Spanning Tree is defined for undirected graphs.")
    if not graph["vertices"]:
        raise GraphError("Graph has no vertices.")
    start = start or graph["vertices"][0]
    if start not in graph["adjacency"]:
        raise GraphError(f"Start vertex '{start}' is not in the graph.")

    visited = {start}
    mst_edges = []
    steps = [{"action": f"Start at {start}.", "included": None, "edge": None}]
    total_weight = 0
    pq = []
    for v, w in graph["adjacency"][start]:
        heapq.heappush(pq, (w, start, v))

    while pq and len(visited) < len(graph["vertices"]):
        w, u, v = heapq.heappop(pq)
        if v in visited:
            continue
        visited.add(v)
        edge = {"u": u, "v": v, "weight": w}
        mst_edges.append(edge)
        total_weight += w
        steps.append({"action": f"Add edge {u}-{v} (weight {w}) — cheapest edge leaving the tree.",
                       "included": True, "edge": edge})
        for nb, nw in graph["adjacency"][v]:
            if nb not in visited:
                heapq.heappush(pq, (nw, v, nb))

    connected = len(visited) == len(graph["vertices"])
    return {
        "algorithm": "Prim", "mst_edges": mst_edges, "total_weight": total_weight,
        "steps": steps, "is_spanning": connected, "start": start,
        "reason": None if connected else "Graph is disconnected — Prim's algorithm from this start "
                                          "vertex could not reach every vertex.",
    }
