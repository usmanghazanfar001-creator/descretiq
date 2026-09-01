from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import tree_ops as tops
from logic_engine import graph_ops as gops
from routes.auth import enforce_daily_limit, resolve_history_username

trees_bp = Blueprint("trees", __name__)


@trees_bp.route("/trees")
def trees_page():
    return render_template("trees.html")


@trees_bp.route("/api/trees/is-tree", methods=["POST"])
@enforce_daily_limit
def api_is_tree():
    data = request.get_json() or {}
    try:
        graph = gops.build_graph(data.get("vertices", ""), data.get("edges", ""), directed=False)
        result = tops.is_tree(graph)
        db.log_history(resolve_history_username(data), "Trees", "Is Tree Check",
                        f"{result['vertex_count']}v/{result['edge_count']}e", str(result["is_tree"]))
        return jsonify({"ok": True, "result": result})
    except gops.GraphError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not check tree property: {e}"}), 400


@trees_bp.route("/api/trees/traverse", methods=["POST"])
@enforce_daily_limit
def api_traverse():
    data = request.get_json() or {}
    try:
        level_order = data.get("tree", "")
        root = tops.parse_level_order(level_order)
        trav = tops.traversals(root)
        stats = tops.tree_stats(root)
        result = {**trav, **stats}
        db.log_history(resolve_history_username(data), "Trees", "Traversal",
                        level_order, str(trav["preorder"]))
        return jsonify({"ok": True, "result": result})
    except tops.TreeError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not traverse tree: {e}"}), 400
