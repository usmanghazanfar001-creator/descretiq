from flask import Blueprint, render_template, request, jsonify
import database as db
from logic_engine import automata_ops as aut
from routes.auth import enforce_daily_limit, resolve_history_username

automata_bp = Blueprint("automata", __name__)


@automata_bp.route("/automata")
def automata_page():
    return render_template("automata.html")


@automata_bp.route("/api/automata/simulate", methods=["POST"])
@enforce_daily_limit
def api_automata_simulate():
    data = request.get_json() or {}
    try:
        mode = data.get("mode", "dfa")
        states = [s.strip() for s in data.get("states", "").split(",") if s.strip()]
        alphabet = [s.strip() for s in data.get("alphabet", "").split(",") if s.strip()]
        transitions = aut.parse_transitions(data.get("transitions", ""))
        start = data.get("start", "").strip()
        accepting = [s.strip() for s in data.get("accepting", "").split(",") if s.strip()]
        input_string = data.get("input", "")

        if not states:
            return jsonify({"ok": False, "error": "Provide at least one state."}), 400

        if mode == "nfa":
            result = aut.simulate_nfa(states, alphabet, transitions, start, accepting, input_string)
        else:
            result = aut.simulate_dfa(states, alphabet, transitions, start, accepting, input_string)

        db.log_history(resolve_history_username(data), "Automata", mode.upper(),
                        input_string, str(result["accepted"]))
        return jsonify({"ok": True, "result": result})
    except aut.AutomatonError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not simulate automaton: {e}"}), 400
