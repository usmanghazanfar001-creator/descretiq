from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import graph_ops as gops
from logic_engine import graph_algorithms as galgo
from routes.auth import enforce_daily_limit, resolve_history_username

graphs_bp = Blueprint("graphs", __name__)


def _parse_graph_request(data):
    directed = bool(data.get("directed", False))
    graph = gops.build_graph(data.get("vertices", ""), data.get("edges", ""), directed=directed)
    return graph


# ---------------------------------------------------------------------------
# Graph Theory (terminology & structural properties)
# ---------------------------------------------------------------------------

@graphs_bp.route("/graph-theory")
def graph_theory_page():
    return render_template("graph_theory.html")


@graphs_bp.route("/api/graph-theory/analyze", methods=["POST"])
@enforce_daily_limit
def api_graph_analyze():
    data = request.get_json() or {}
    try:
        graph = _parse_graph_request(data)

        simple, simple_reason = gops.is_simple_graph(graph)
        connected = gops.is_connected(graph)
        bipartite, coloring, conflict = gops.is_bipartite(graph)
        result = {
            "vertices": graph["vertices"],
            "edge_count": len(graph["edges"]),
            "directed": graph["directed"],
            "handshaking": gops.handshaking_check(graph),
            "is_simple": simple,
            "simple_reason": simple_reason,
            "is_complete": gops.is_complete_graph(graph),
            "is_connected": connected,
            "is_bipartite": bipartite,
            "bipartite_coloring": coloring,
            "bipartite_conflict": conflict,
        }
        db.log_history(resolve_history_username(data), "Graph Theory", "Analyze",
                        f"{len(graph['vertices'])}v/{len(graph['edges'])}e",
                        f"connected={connected}, bipartite={bipartite}")
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not analyze graph: {e}"}), 400


@graphs_bp.route("/api/graph-theory/euler", methods=["POST"])
@enforce_daily_limit
def api_graph_euler():
    data = request.get_json() or {}
    try:
        graph = _parse_graph_request(data)
        result = gops.euler_path_or_circuit(graph)
        db.log_history(resolve_history_username(data), "Graph Theory", "Euler Path/Circuit",
                        f"{len(graph['vertices'])}v/{len(graph['edges'])}e",
                        f"exists={result['exists']}, type={result.get('type')}")
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not evaluate Euler path/circuit: {e}"}), 400


@graphs_bp.route("/api/graph-theory/hamiltonian", methods=["POST"])
@enforce_daily_limit
def api_graph_hamiltonian():
    data = request.get_json() or {}
    try:
        graph = _parse_graph_request(data)
        find_cycle = data.get("mode", "cycle") != "path"
        result = gops.hamiltonian_path_or_cycle(graph, find_cycle=find_cycle)
        db.log_history(resolve_history_username(data), "Graph Theory", "Hamiltonian",
                        f"{len(graph['vertices'])}v/{len(graph['edges'])}e",
                        f"exists={result['exists']}")
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not search for a Hamiltonian path/cycle: {e}"}), 400


# ---------------------------------------------------------------------------
# Graph Algorithms (BFS, DFS, Dijkstra, Prim, Kruskal)
# ---------------------------------------------------------------------------

@graphs_bp.route("/graph-algorithms")
def graph_algorithms_page():
    return render_template("graph_algorithms.html")


@graphs_bp.route("/api/graph-algorithms/bfs", methods=["POST"])
@enforce_daily_limit
def api_bfs():
    data = request.get_json() or {}
    try:
        graph = _parse_graph_request(data)
        start = data.get("start", "").strip()
        result = galgo.bfs(graph, start)
        db.log_history(resolve_history_username(data), "Graph Algorithms", "BFS",
                        f"start={start}", " -> ".join(result["visit_order"]))
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not run BFS: {e}"}), 400


@graphs_bp.route("/api/graph-algorithms/dfs", methods=["POST"])
@enforce_daily_limit
def api_dfs():
    data = request.get_json() or {}
    try:
        graph = _parse_graph_request(data)
        start = data.get("start", "").strip()
        result = galgo.dfs(graph, start)
        db.log_history(resolve_history_username(data), "Graph Algorithms", "DFS",
                        f"start={start}", " -> ".join(result["visit_order"]))
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not run DFS: {e}"}), 400


@graphs_bp.route("/api/graph-algorithms/dijkstra", methods=["POST"])
@enforce_daily_limit
def api_dijkstra():
    data = request.get_json() or {}
    try:
        graph = _parse_graph_request(data)
        start = data.get("start", "").strip()
        result = galgo.dijkstra(graph, start)
        db.log_history(resolve_history_username(data), "Graph Algorithms", "Dijkstra",
                        f"start={start}", str(result["distances"]))
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not run Dijkstra's algorithm: {e}"}), 400


@graphs_bp.route("/api/graph-algorithms/mst", methods=["POST"])
@enforce_daily_limit
def api_mst():
    data = request.get_json() or {}
    try:
        graph = _parse_graph_request(data)
        algo = data.get("algorithm", "kruskal")
        if algo == "prim":
            start = data.get("start", "").strip() or None
            result = galgo.prim_mst(graph, start=start)
        else:
            result = galgo.kruskal_mst(graph)
        db.log_history(resolve_history_username(data), "Graph Algorithms", f"MST ({algo})",
                        f"{len(graph['vertices'])}v/{len(graph['edges'])}e",
                        f"weight={result['total_weight']}")
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not compute the minimum spanning tree: {e}"}), 400


@graphs_bp.route("/api/graph-algorithms/bellman-ford", methods=["POST"])
@enforce_daily_limit
def api_bellman_ford():
    data = request.get_json() or {}
    try:
        graph = _parse_graph_request(data)
        start = data.get("start", "").strip()
        result = galgo.bellman_ford(graph, start)
        db.log_history(resolve_history_username(data), "Graph Algorithms", "Bellman-Ford",
                        f"start={start}", f"neg_cycle={result['has_negative_cycle']}")
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not run Bellman-Ford: {e}"}), 400


@graphs_bp.route("/api/graph-algorithms/floyd-warshall", methods=["POST"])
@enforce_daily_limit
def api_floyd_warshall():
    data = request.get_json() or {}
    try:
        graph = _parse_graph_request(data)
        result = galgo.floyd_warshall(graph)
        db.log_history(resolve_history_username(data), "Graph Algorithms", "Floyd-Warshall",
                        f"{len(graph['vertices'])}v/{len(graph['edges'])}e",
                        f"neg_cycle={result['has_negative_cycle']}")
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not run Floyd-Warshall: {e}"}), 400


@graphs_bp.route("/api/graph-algorithms/topological-sort", methods=["POST"])
@enforce_daily_limit
def api_topological_sort():
    data = request.get_json() or {}
    try:
        graph = _parse_graph_request(data)
        result = galgo.topological_sort(graph)
        db.log_history(resolve_history_username(data), "Graph Algorithms", "Topological Sort",
                        f"{len(graph['vertices'])}v/{len(graph['edges'])}e",
                        " -> ".join(result["order"]))
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not compute a topological order: {e}"}), 400
