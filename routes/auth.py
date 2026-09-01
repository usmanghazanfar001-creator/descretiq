"""
Regular user accounts (separate from the /admin panel login).

A logged-in user is tracked via session["user_id"]. Access level is
governed by users.plan ("free" / "student" / "annual" / "pro_ai"), kept in
sync from Paddle subscription webhooks (see routes/billing_paddle.py). The
legacy one-time-payment users.is_premium flag still grants "student"-level
access for anyone who paid before the subscription system existed.

This module exposes the decorators/helpers used by any route that should be
gated behind login and/or a plan:

    @login_required          -> must be logged in
    @requires_plan("student") -> must be logged in AND at or above that plan
    @premium_required          -> alias for requires_plan("student"), kept for
                                   backward compatibility with existing routes
    can_use_ai(user)           -> True only for Pro AI
    can_export_pdf(user)       -> True for student tier and above
    enforce_daily_limit(user)  -> for FREE users, blocks once the daily
                                   calculation cap is hit; a no-op for paid
                                   plans

Both gating decorators are "content aware": for page routes they redirect
(with a flash message) to the login page or the pricing page; for JSON API
routes (any path starting with /api/) they return a JSON error instead of a
redirect, since the frontend JS expects JSON back from fetch() calls.
"""
import os
from functools import wraps
from flask import (
    Blueprint, render_template, request, redirect, url_for, session, flash, jsonify, g
)
import database as db

auth_bp = Blueprint("auth", __name__)

# Free tier's daily cap on calculator submissions (any module). Configurable
# via env so it can be tuned without a redeploy of code.
FREE_DAILY_CALCULATION_LIMIT = int(os.environ.get("FREE_DAILY_CALCULATION_LIMIT", "15"))
PRO_AI_DAILY_REQUEST_LIMIT = int(os.environ.get("PRO_AI_DAILY_REQUEST_LIMIT", "50"))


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
    return data.get("username", "guest")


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


def requires_plan(min_plan):
    """Gate for anything that needs at least `min_plan` tier ('student' or
    'pro_ai'). Server-side only — this is the actual enforcement point;
    anything the frontend shows/hides is just UX, never the source of
    truth."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = current_user()
            if not user:
                if _is_api_request():
                    return jsonify({"ok": False, "error": "Please log in to continue.",
                                     "login_url": url_for("auth.login")}), 401
                flash("Please log in to continue.")
                return redirect(url_for("auth.login", next=request.path))
            if not db.user_has_plan(user, min_plan):
                if _is_api_request():
                    return jsonify({
                        "ok": False,
                        "error": f"This feature requires the {min_plan.replace('_', ' ').title()} plan or higher.",
                        "upgrade_url": url_for("billing.pricing")
                    }), 402  # 402 Payment Required
                flash(f"That feature needs the {min_plan.replace('_', ' ').title()} plan. Upgrade to unlock it.")
                return redirect(url_for("billing.pricing"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


# Backward-compatible alias — existing routes (quiz, practice, export) were
# written against @premium_required before plan tiers existed. "premium"
# now means "student tier or above".
premium_required = requires_plan("student")


def can_use_ai(user):
    return bool(user) and db.user_has_plan(user, "pro_ai")


def can_export_pdf(user):
    return bool(user) and db.user_has_plan(user, "student")


def enforce_daily_limit(view):
    """For FREE users only: blocks calculator submissions once they've hit
    FREE_DAILY_CALCULATION_LIMIT for the day. Paid plans pass straight
    through uncounted. Apply this to calculator POST endpoints (not page
    loads) — it increments usage on every successful call, so wrap the
    actual computation route, not a page-render route."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if user and db.get_effective_plan(user) == "free":
            usage = db.get_usage_today(user["id"])
            if usage["calculation_count"] >= FREE_DAILY_CALCULATION_LIMIT:
                msg = (f"You've used all {FREE_DAILY_CALCULATION_LIMIT} free calculations for today. "
                       "Upgrade for unlimited access, or come back tomorrow.")
                if _is_api_request():
                    return jsonify({"ok": False, "error": msg,
                                     "upgrade_url": url_for("billing.pricing")}), 429
                flash(msg)
                return redirect(url_for("billing.pricing"))
        response = view(*args, **kwargs)
        if user:
            db.increment_usage(user["id"], calculations=1)
        return response
    return wrapped


def enforce_ai_limit(view):
    """Gate for AI Tutor endpoints: Pro AI users still have a configurable
    daily cap on AI requests (PRO_AI_DAILY_REQUEST_LIMIT) to keep the
    Anthropic API bill bounded. Must be applied *after* @requires_plan
    ("pro_ai") on the route (decorators apply bottom-up), since it assumes
    the caller is already known to be logged in with a pro_ai plan."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        usage = db.get_usage_today(user["id"])
        if usage["ai_request_count"] >= PRO_AI_DAILY_REQUEST_LIMIT:
            msg = (f"You've used all {PRO_AI_DAILY_REQUEST_LIMIT} AI tutor requests "
                   "for today. It resets tomorrow.")
            if _is_api_request():
                return jsonify({"ok": False, "error": msg}), 429
            flash(msg)
            return redirect(url_for("main.home"))
        response = view(*args, **kwargs)
        db.increment_usage(user["id"], ai_requests=1)
        return response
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
        if password != confirm:
            flash("Passwords do not match.")
            return render_template("register.html")
        if len(password) < 6:
            flash("Password must be at least 6 characters.")
            return render_template("register.html")

        user_id = db.create_user(username, password, email)
        if user_id is None:
            flash("That username is already taken.")
            return render_template("register.html")

        session["user_id"] = user_id
        session["username"] = username
        flash("Account created! You're on the free plan — upgrade any time for premium modules.")
        return redirect(request.form.get("next") or url_for("main.home"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(url_for("main.home"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = db.verify_login(username, password)
        if not user:
            flash("Invalid username or password.")
            return render_template("login.html")
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return redirect(request.form.get("next") or request.args.get("next") or url_for("main.home"))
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
    sub = db.get_active_subscription_for_user(user["id"])
    usage = db.get_usage_today(user["id"])
    return render_template("account.html", user=user, subscription=sub, usage=usage,
                            effective_plan=db.get_effective_plan(user),
                            free_daily_limit=FREE_DAILY_CALCULATION_LIMIT,
                            pro_ai_daily_limit=PRO_AI_DAILY_REQUEST_LIMIT)



