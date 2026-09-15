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
        conn = db.get_connection()
        row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        conn.close()
        if row and row["password_hash"] == db.hash_password(password) and row["is_admin"]:
            session["is_admin"] = True
            session["admin_username"] = username
            session["admin_user_id"] = row["id"]
            return redirect(url_for("admin.admin_dashboard"))
        flash("Invalid credentials.")
    return render_template("admin_login.html")


@admin_bp.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    session.pop("admin_username", None)
    session.pop("admin_user_id", None)
    return redirect(url_for("admin.admin_login"))


@admin_bp.route("/admin/change-credentials", methods=["POST"])
def admin_change_credentials():
    if not is_logged_in():
        return redirect(url_for("admin.admin_login"))

    current_password = request.form.get("current_password", "")
    new_username = request.form.get("new_username", "").strip()
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    user_id = session.get("admin_user_id")
    conn = db.get_connection()
    row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()

    # Re-checking the current password here (not just trusting the active
    # session) means a browser left logged in on a shared computer still
    # can't have its credentials silently changed by someone else walking
    # up to it.
    if not row or row["password_hash"] != db.hash_password(current_password):
        flash("Current password is incorrect. No changes were made.")
        return redirect(url_for("admin.admin_dashboard"))

    if new_password and new_password != confirm_password:
        flash("New password and confirmation don't match. No changes were made.")
        return redirect(url_for("admin.admin_dashboard"))

    if new_password and len(new_password) < 6:
        flash("New password must be at least 6 characters. No changes were made.")
        return redirect(url_for("admin.admin_dashboard"))

    ok, error = db.update_admin_credentials(
        user_id,
        new_username=new_username or None,
        new_password=new_password or None,
    )
    if not ok:
        flash(error)
        return redirect(url_for("admin.admin_dashboard"))

    if new_username:
        session["admin_username"] = new_username
    flash("Admin credentials updated. Use the new login next time.")
    return redirect(url_for("admin.admin_dashboard"))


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
                            users=users, scores=scores,
                            admin_username=session.get("admin_username"))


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
