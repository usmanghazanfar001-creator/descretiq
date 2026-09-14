from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
import database as db

admin_bp = Blueprint("admin", __name__)


def is_logged_in():
    return session.get("is_admin", False)


@admin_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        result = db.authenticate(username, password)

        if result["locked"]:
            minutes = max(1, -(-result["retry_after"] // 60))  # ceil to whole minutes
            flash(f"Too many failed attempts. Try again in about {minutes} minute(s).")
            return render_template("admin_login.html")

        user = result["user"]
        if user and user["is_admin"]:
            session["is_admin"] = True
            session["admin_username"] = username
            return redirect(url_for("admin.admin_dashboard"))
        flash("Invalid credentials. (Default demo login: admin / admin123)")
    return render_template("admin_login.html")


@admin_bp.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    session.pop("admin_username", None)
    return redirect(url_for("admin.admin_login"))


@admin_bp.route("/admin")
def admin_dashboard():
    if not is_logged_in():
        return redirect(url_for("admin.admin_login"))
    conn = db.get_connection()
    questions = conn.execute("SELECT * FROM quiz_questions ORDER BY id DESC").fetchall()
    problems = conn.execute("SELECT * FROM practice_problems ORDER BY id DESC").fetchall()
    users = conn.execute("SELECT id, username, is_admin, created_at FROM users").fetchall()
    scores = conn.execute("SELECT * FROM scores ORDER BY id DESC LIMIT 50").fetchall()
    conn.close()
    return render_template("admin_dashboard.html", questions=questions, problems=problems,
                            users=users, scores=scores)


@admin_bp.route("/admin/question/add", methods=["POST"])
def admin_add_question():
    if not is_logged_in():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    data = request.get_json()
    conn = db.get_connection()
    conn.execute(
        "INSERT INTO quiz_questions (topic, difficulty, question, option_a, option_b, option_c, option_d, correct_option, explanation) "
        "VALUES (?,?,?,?,?,?,?,?,?)",
        (data["topic"], data["difficulty"], data["question"], data["option_a"], data["option_b"],
         data["option_c"], data["option_d"], data["correct_option"], data.get("explanation", ""))
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@admin_bp.route("/admin/question/delete/<int:qid>", methods=["POST"])
def admin_delete_question(qid):
    if not is_logged_in():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    conn = db.get_connection()
    conn.execute("DELETE FROM quiz_questions WHERE id=?", (qid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@admin_bp.route("/admin/problem/add", methods=["POST"])
def admin_add_problem():
    if not is_logged_in():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    data = request.get_json()
    conn = db.get_connection()
    conn.execute(
        "INSERT INTO practice_problems (topic, difficulty, problem, hint, solution) VALUES (?,?,?,?,?)",
        (data["topic"], data["difficulty"], data["problem"], data.get("hint", ""), data["solution"])
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@admin_bp.route("/admin/problem/delete/<int:pid>", methods=["POST"])
def admin_delete_problem(pid):
    if not is_logged_in():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    conn = db.get_connection()
    conn.execute("DELETE FROM practice_problems WHERE id=?", (pid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


@admin_bp.route("/admin/user/delete/<int:uid>", methods=["POST"])
def admin_delete_user(uid):
    if not is_logged_in():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    conn = db.get_connection()
    conn.execute("DELETE FROM users WHERE id=? AND is_admin=0", (uid,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})
