"""
Regular user accounts (separate from the /admin panel login).

A logged-in user is tracked via session["user_id"]. This app is entirely
free — every module (Quiz, Practice, PDF export) is available to any
logged-in user; the site earns via Google AdSense instead of paid plans.
There is no payment/plan system here anymore.

This module exposes the decorators/helpers used by any route that should be
gated behind login:

    @login_required     -> must be logged in
    @premium_required    -> alias for login_required, kept so existing
                             routes (quiz, practice, export) don't need to
                             change their imports
    enforce_daily_limit  -> no longer enforces any cap; kept as a decorator
                             so every calculator route can still log usage
                             stats without editing ~20 files

Gating decorators are "content aware": for page routes they redirect (with
a flash message) to the login page; for JSON API routes (any path starting
with /api/) they return a JSON error instead of a redirect, since the
frontend JS expects JSON back from fetch() calls.
"""
from functools import wraps
from flask import (
    Blueprint, render_template, request, redirect, url_for, session, flash, jsonify, g
)
import re
from urllib.parse import urlsplit
import database as db

auth_bp = Blueprint("auth", __name__)

USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


def safe_next(target, default=None):
    """Only ever redirect to a path on this site. A `next` value such as https://evil.example or //evil.example
    (or one using a backslash, which browsers treat as a slash) is an open redirect: a crafted login link could
    send a freshly logged-in user to a phishing page."""
    if not target or not isinstance(target, str):
        return default
    if "\\" in target or any(ord(ch) < 32 for ch in target):
        return default
    parts = urlsplit(target)
    if parts.scheme or parts.netloc or not target.startswith("/") or target.startswith("//"):
        return default
    return target


def current_user():
    """Returns the logged-in user's DB row (as a dict), or None."""
    if "user_id" not in session:
        return None
    if not hasattr(g, "_current_user"):
        g._current_user = db.get_user_by_id(session["user_id"])
    return g._current_user


def resolve_history_username(data):
    """Returns the correct username to attribute a calculation to.

    Calculator pages send a 'username' field from client-side JS
    (getUsername() in main.js), which reads a purely local, unauthenticated
    display name from localStorage -- it has no idea whether the visitor
    is actually logged in server-side, and defaults to the literal string
    'guest' for anyone who never set one. That silently mislabeled every
    logged-in user's saved history. A real server-side login always takes
    priority; the client-supplied name is only used as a fallback for
    genuinely anonymous visitors."""
    user = current_user()
    if user:
        return user["username"]
    # Anonymous visitors are always "guest". The client-supplied name used to be trusted here, which let anyone write
    # rows into another user's saved history just by posting that user's name.
    return "guest"


def _is_api_request():
    return request.path.startswith("/api/")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            if _is_api_request():
                return jsonify({"ok": False, "error": "Please log in to continue.",
                                 "login_url": url_for("auth.login")}), 401
            flash("Please log in to continue.")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


# Backward-compatible alias — existing routes (quiz, practice, export) were
# written against @premium_required back when those modules needed a paid
# plan. The whole app is free now, so this just means "must be logged in".
premium_required = login_required


def enforce_daily_limit(view):
    """No usage cap anymore — every module is free and unlimited for all
    users. Kept as a pass-through decorator (still logs usage stats) so the
    ~20 calculator route files that already import and apply this don't
    need to be touched."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        response = view(*args, **kwargs)
        if user:
            db.increment_usage(user["id"], calculations=1)
        return response
    return wrapped


def ai_daily_limit():
    import os
    try:
        return max(1, int(os.environ.get("AI_DAILY_LIMIT", "20")))
    except ValueError:
        return 20


def enforce_ai_limit(view):
    """Per-user daily cap on AI-tutor requests (AI_DAILY_LIMIT, default 20). Runs after @login_required, so a
    user id always exists. Calculators are unaffected; only the paid-per-call AI endpoints use this."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        limit = ai_daily_limit()
        allowed, _used = db.consume_ai_request(user["id"], limit)
        if not allowed:
            return jsonify({"ok": False, "error": f"You have used today's {limit} AI tutor requests. "
                                                  "The calculators are unlimited; the tutor resets tomorrow (UTC)."}), 429
        return view(*args, **kwargs)
    return wrapped


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user():
        return redirect(url_for("main.home"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip() or None
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        if not username or not password:
            flash("Username and password are required.")
            return render_template("register.html")
        if not USERNAME_RE.match(username):
            flash("Usernames are 3-32 characters: letters, numbers, dot, dash or underscore.")
            return render_template("register.html")
        if password != confirm:
            flash("Passwords do not match.")
            return render_template("register.html")
        if not (MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH):
            flash(f"Password must be {MIN_PASSWORD_LENGTH}-{MAX_PASSWORD_LENGTH} characters.")
            return render_template("register.html")
        if email and (len(email) > 254 or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email)):
            flash("That email address does not look valid (or leave it blank).")
            return render_template("register.html")

        user_id = db.create_user(username, password, email)
        if user_id is None:
            flash("That username is already taken.")
            return render_template("register.html")

        session["user_id"] = user_id
        session["username"] = username
        flash("Account created! All modules are free to use.")
        return redirect(safe_next(request.form.get("next"), url_for("main.home")))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(url_for("main.home"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        result = db.authenticate(username, password)

        if result["locked"]:
            minutes = max(1, -(-result["retry_after"] // 60))  # ceil to whole minutes
            flash(f"Too many failed attempts. Try again in about {minutes} minute(s).")
            return render_template("login.html")

        user = result["user"]
        if not user:
            flash("Invalid username or password.")
            return render_template("login.html")

        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return redirect(safe_next(request.form.get("next") or request.args.get("next"), url_for("main.home")))
    return render_template("login.html", next=request.args.get("next", ""))


@auth_bp.route("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("username", None)
    flash("Logged out.")
    return redirect(url_for("main.home"))


@auth_bp.route("/account")
@login_required
def account():
    user = current_user()
    return render_template("account.html", user=user)



