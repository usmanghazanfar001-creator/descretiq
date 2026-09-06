"""
Stripe billing: a single one-time payment that unlocks lifetime access to
the premium modules (Quiz, Practice, PDF Export).

Setup (see README/STRIPE_SETUP.md for the full walkthrough):
    STRIPE_SECRET_KEY       sk_test_... or sk_live_...
    STRIPE_PUBLISHABLE_KEY  pk_test_... or pk_live_...   (only needed if you
                             later add Stripe.js on the client; not required
                             for the hosted Checkout redirect flow used here)
    STRIPE_PRICE_ID         price_...  (recommended: created once in the
                             Stripe Dashboard so the price is consistent)
                             If unset, falls back to STRIPE_PRICE_AMOUNT_CENTS
                             and creates the price inline on every checkout.
    STRIPE_PRICE_AMOUNT_CENTS  fallback amount in cents, default 999 ($9.99)
    STRIPE_WEBHOOK_SECRET   whsec_...  (from `stripe listen` locally, or the
                             webhook endpoint's signing secret in production)
    APP_BASE_URL            e.g. https://yourapp.com  (used to build the
                             success/cancel redirect URLs Stripe needs)
"""
import os
from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify, session
import database as db
from routes.auth import login_required, current_user

billing_bp = Blueprint("billing", __name__)

PLAN_CATALOG = [
    {
        "key": "free", "name": "Free", "price_display": "$0", "interval": "forever",
        "tagline": "Get started",
        "features": [
            f"{os.environ.get('FREE_DAILY_CALCULATION_LIMIT', '15')} calculations per day",
            "Truth tables & basic Set operations",
            "Basic Boolean operations",
            "Basic Number Theory",
            "Limited solution history",
        ],
    },
    {
        "key": "student", "name": "Student", "price_display": "$4.99", "interval": "/month",
        "tagline": "Best for Students", "highlight": True,
        "features": [
            "Unlimited calculations",
            "All core Discrete Math modules",
            "Full step-by-step solutions",
            "Relations, Functions, Number Theory, Combinatorics",
            "Saved history, no daily limits",
            "No advertisements",
        ],
    },
    {
        "key": "annual", "name": "Annual", "price_display": "$39.99", "interval": "/year",
        "tagline": "Best Value — save 33%",
        "features": [
            "Everything in Student",
            "Billed once a year",
            "Equivalent to $3.33/month",
        ],
    },
    {
        "key": "pro_ai", "name": "Pro AI", "price_display": "$7.99", "interval": "/month",
        "tagline": "AI-Powered Learning",
        "features": [
            "Everything in Student",
            "AI Discrete Math Tutor",
            "AI explanations & hints",
            "Practice question generation",
            "PDF solution export",
        ],
    },
]


def _stripe():
    """Lazily imports and configures the stripe SDK so the app can still
    start (and the free modules keep working) even if STRIPE_SECRET_KEY
    hasn't been set yet."""
    import stripe
    stripe.api_key = os.environ.get("STRIPE_SECRET_KEY", "")
    return stripe


def _price_amount_cents():
    return int(os.environ.get("STRIPE_PRICE_AMOUNT_CENTS", "999"))


def _base_url():
    return os.environ.get("APP_BASE_URL", request.url_root.rstrip("/"))


@billing_bp.route("/pricing")
def pricing():
    from routes.billing_paddle import price_plan_map, _paddle_configured
    stripe_configured = bool(os.environ.get("STRIPE_SECRET_KEY"))
    paddle_configured = _paddle_configured()

    # plan_key -> paddle price id, e.g. {"student": "pri_...", "annual": "pri_...", "pro_ai": "pri_..."}
    plan_to_price_id = {v: k for k, v in price_plan_map().items() if k}

    user = current_user()
    return render_template(
        "pricing.html",
        plans=PLAN_CATALOG,
        stripe_configured=stripe_configured,
        paddle_configured=paddle_configured,
        paddle_client_token=os.environ.get("PADDLE_CLIENT_TOKEN", ""),
        paddle_env=os.environ.get("PADDLE_ENV", "sandbox"),
        plan_to_price_id=plan_to_price_id,
        current_plan=db.get_effective_plan(user) if user else "free",
    )


@billing_bp.route("/billing/checkout", methods=["POST"])
@login_required
def create_checkout_session():
    if not os.environ.get("STRIPE_SECRET_KEY"):
        flash("Payments aren't configured on this server yet (missing STRIPE_SECRET_KEY).")
        return redirect(url_for("billing.pricing"))

    user = current_user()
    if db.get_effective_plan(user) != "free":
        flash("You already have an active plan!")
        return redirect(url_for("main.home"))

    stripe = _stripe()
    price_id = os.environ.get("STRIPE_PRICE_ID")

    line_item = {"price": price_id, "quantity": 1} if price_id else {
        "price_data": {
            "currency": "usd",
            "product_data": {
                "name": "Discrete Math Calculator — Premium (Lifetime)",
                "description": "Unlocks Quiz, Practice, and PDF export, forever.",
            },
            "unit_amount": _price_amount_cents(),
        },
        "quantity": 1,
    }

    try:
        checkout_session = stripe.checkout.Session.create(
            mode="payment",
            line_items=[line_item],
            success_url=_base_url() + url_for("billing.success") + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=_base_url() + url_for("billing.cancel"),
            client_reference_id=str(user["id"]),
            customer_email=user.get("email") or None,
            metadata={"user_id": str(user["id"]), "username": user["username"]},
        )
    except Exception as e:
        flash(f"Could not start checkout: {e}")
        return redirect(url_for("billing.pricing"))

    return redirect(checkout_session.url, code=303)


@billing_bp.route("/billing/success")
@login_required
def success():
    """Stripe redirects the shopper here after a successful payment. The
    webhook (below) is the real source of truth for unlocking premium, but
    we also confirm here so the user sees it unlocked immediately even if
    the webhook hasn't arrived yet (e.g. slower local dev setups)."""
    session_id = request.args.get("session_id")
    user = current_user()

    if session_id and os.environ.get("STRIPE_SECRET_KEY"):
        try:
            stripe = _stripe()
            checkout_session = stripe.checkout.Session.retrieve(session_id)
            if (checkout_session.get("payment_status") == "paid"
                    and str(checkout_session.get("client_reference_id")) == str(user["id"])):
                db.set_user_premium(
                    user["id"],
                    stripe_customer_id=checkout_session.get("customer"),
                    stripe_checkout_session_id=checkout_session.get("id"),
                    provider="stripe",
                )
                flash("Payment successful! Premium features are now unlocked.")
            else:
                flash("We couldn't confirm that payment yet. It may still be processing.")
        except Exception:
            flash("Payment received — finalizing your account. If premium doesn't unlock in a "
                  "minute, contact support.")
    return render_template("billing_success.html")


@billing_bp.route("/billing/cancel")
@login_required
def cancel():
    flash("Checkout canceled — no charge was made.")
    return redirect(url_for("billing.pricing"))


@billing_bp.route("/billing/webhook", methods=["POST"])
def webhook():
    """The authoritative way premium gets unlocked in production. Configure
    this URL (https://yourapp.com/billing/webhook) in the Stripe Dashboard
    under Developers > Webhooks, subscribed to 'checkout.session.completed'."""
    stripe = _stripe()
    payload = request.get_data()
    sig_header = request.headers.get("Stripe-Signature", "")
    webhook_secret = os.environ.get("STRIPE_WEBHOOK_SECRET")

    if not webhook_secret:
        return jsonify({"ok": False, "error": "Webhook secret not configured on server."}), 500

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except Exception as e:
        return jsonify({"ok": False, "error": f"Invalid webhook signature: {e}"}), 400

    event_id = event["id"]
    if db.payment_event_already_processed(event_id):
        return jsonify({"ok": True, "duplicate": True})

    if event["type"] == "checkout.session.completed":
        session_obj = event["data"]["object"]
        user_id = session_obj.get("client_reference_id") or session_obj.get("metadata", {}).get("user_id")
        if user_id:
            db.set_user_premium(
                int(user_id),
                stripe_customer_id=session_obj.get("customer"),
                stripe_checkout_session_id=session_obj.get("id"),
                provider="stripe",
            )

    db.mark_payment_event_processed(event_id, event["type"])
    return jsonify({"ok": True})
