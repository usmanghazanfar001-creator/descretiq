"""
Paddle Billing integration — subscriptions.

Paddle is used because Paddle pays out directly to sellers in Pakistan,
while Stripe does not support Pakistani accounts and Lemon Squeezy's
payouts route through Stripe Connect under the hood (which also excludes
Pakistan). Paddle is a Merchant of Record — Paddle is the legal seller on
the receipt and handles global sales tax/VAT.

This app sells three recurring prices, each mapped to a plan tier:
    PADDLE_STUDENT_MONTHLY_PRICE_ID  -> plan "student"
    PADDLE_STUDENT_ANNUAL_PRICE_ID   -> plan "annual"  (same access as student)
    PADDLE_PRO_AI_MONTHLY_PRICE_ID   -> plan "pro_ai"

Flow:
  1. /pricing renders with PADDLE_CLIENT_TOKEN + the three price ids
     embedded (all safe to expose in HTML — publishable, not secret).
  2. The browser opens Paddle's Checkout overlay directly via Paddle.js for
     whichever price the user picked, passing customData: {user_id}.
  3. On completion, the client calls POST /billing/paddle/confirm with the
     transaction id, purely for instant UI feedback. The server re-checks
     that transaction against Paddle's API before doing anything.
  4. Paddle's webhook (POST /billing/paddle/webhook) is the authoritative,
     guaranteed-delivery source of truth for subscription state — this is
     what actually keeps users.plan in sync going forward (renewals,
     cancellations, payment failures, upgrades/downgrades all arrive here).
     Access is NEVER granted purely from step 3.

Environment variables:
    PADDLE_API_KEY                    secret API key (server-side only)
    PADDLE_CLIENT_TOKEN                publishable client-side token
    PADDLE_WEBHOOK_SECRET              webhook signing secret
    PADDLE_ENV                         "sandbox" (default) or "production"
    PADDLE_STUDENT_MONTHLY_PRICE_ID    price id for the $4.99/mo plan
    PADDLE_STUDENT_ANNUAL_PRICE_ID     price id for the $39.99/yr plan
    PADDLE_PRO_AI_MONTHLY_PRICE_ID     price id for the $7.99/mo plan
"""
import os
import hmac
import hashlib
import time
import requests
from flask import Blueprint, request, jsonify

import database as db
from routes.auth import login_required, current_user

paddle_bp = Blueprint("paddle", __name__)


def _paddle_api_base():
    env = os.environ.get("PADDLE_ENV", "sandbox")
    return "https://api.paddle.com" if env == "production" else "https://sandbox-api.paddle.com"


def price_plan_map():
    """Maps Paddle price ids -> plan name. Built from env vars so the app
    never hardcodes fake/guessed price ids."""
    return {
        os.environ.get("PADDLE_STUDENT_MONTHLY_PRICE_ID", ""): "student",
        os.environ.get("PADDLE_STUDENT_ANNUAL_PRICE_ID", ""): "annual",
        os.environ.get("PADDLE_PRO_AI_MONTHLY_PRICE_ID", ""): "pro_ai",
    }


def _paddle_configured():
    return bool(os.environ.get("PADDLE_API_KEY") and os.environ.get("PADDLE_CLIENT_TOKEN"))


def _plan_for_price_id(price_id):
    return price_plan_map().get(price_id)


def _sync_subscription_from_paddle_object(sub_obj):
    """sub_obj is a Paddle 'subscription' resource (from the API or a
    webhook payload's data field). Figures out the plan from its price
    id(s), and upserts our subscriptions table + users.plan. Returns
    (ok, error_message)."""
    user_id = (sub_obj.get("custom_data") or {}).get("user_id")
    if not user_id:
        return False, "Subscription has no associated user_id in custom_data."

    items = sub_obj.get("items") or []
    plan = None
    price_id = None
    for item in items:
        pid = (item.get("price") or {}).get("id")
        if pid and _plan_for_price_id(pid):
            plan = _plan_for_price_id(pid)
            price_id = pid
            break
    if not plan:
        return False, "Subscription price id doesn't match any configured plan."

    period = sub_obj.get("current_billing_period") or {}
    db.upsert_subscription(
        user_id=int(user_id),
        paddle_subscription_id=sub_obj.get("id"),
        plan=plan,
        status=sub_obj.get("status", "unknown"),
        price_id=price_id,
        paddle_customer_id=sub_obj.get("customer_id"),
        current_period_start=period.get("starts_at"),
        current_period_end=period.get("ends_at"),
        cancel_at_period_end=bool(sub_obj.get("scheduled_change")),
    )
    return True, None


@paddle_bp.route("/billing/paddle/confirm", methods=["POST"])
@login_required
def confirm_transaction():
    """Called by the client right after the Paddle Checkout overlay reports
    success, purely for instant UI feedback (e.g. "redirect to dashboard
    now" instead of waiting on the webhook). Re-verifies server-side
    against Paddle's API — never trusts the client's word alone — and if
    the transaction is tied to a subscription, syncs that subscription
    immediately too."""
    if not _paddle_configured():
        return jsonify({"ok": False, "error": "Paddle is not configured on this server."}), 500

    data = request.get_json(silent=True) or {}
    transaction_id = data.get("transaction_id")
    if not transaction_id:
        return jsonify({"ok": False, "error": "Missing transaction_id."}), 400

    try:
        resp = requests.get(
            f"{_paddle_api_base()}/transactions/{transaction_id}",
            headers={"Authorization": f"Bearer {os.environ['PADDLE_API_KEY']}"},
            timeout=10,
        )
        resp.raise_for_status()
        txn = resp.json()["data"]
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not verify transaction with Paddle: {e}"}), 502

    user = current_user()
    if str((txn.get("custom_data") or {}).get("user_id")) != str(user["id"]):
        return jsonify({"ok": False, "error": "Transaction does not belong to this account."}), 403

    if txn.get("status") not in ("completed", "paid"):
        return jsonify({"ok": False, "error": "Transaction is not completed yet."}), 400

    subscription_id = txn.get("subscription_id")
    if not subscription_id:
        return jsonify({"ok": False, "error": "No subscription associated with this transaction."}), 400

    try:
        sub_resp = requests.get(
            f"{_paddle_api_base()}/subscriptions/{subscription_id}",
            headers={"Authorization": f"Bearer {os.environ['PADDLE_API_KEY']}"},
            timeout=10,
        )
        sub_resp.raise_for_status()
        sub_obj = sub_resp.json()["data"]
    except Exception as e:
        return jsonify({"ok": False, "error": f"Could not verify subscription with Paddle: {e}"}), 502

    ok, err = _sync_subscription_from_paddle_object(sub_obj)
    if not ok:
        return jsonify({"ok": False, "error": err}), 400
    return jsonify({"ok": True, "plan": db.get_effective_plan(db.get_user_by_id(user["id"]))})


@paddle_bp.route("/billing/paddle/webhook", methods=["POST"])
def paddle_webhook():
    """Authoritative confirmation path. Configure this URL in the Paddle
    Dashboard under Developer Tools > Notifications, subscribed to at
    least: transaction.completed, subscription.created,
    subscription.updated, subscription.canceled."""
    webhook_secret = os.environ.get("PADDLE_WEBHOOK_SECRET")
    if not webhook_secret:
        return jsonify({"ok": False, "error": "Webhook secret not configured on server."}), 500

    raw_body = request.get_data()
    signature_header = request.headers.get("Paddle-Signature", "")

    # Paddle-Signature looks like: "ts=1671552777;h1=eb4d0dc8853be92b..."
    parts = dict(p.split("=", 1) for p in signature_header.split(";") if "=" in p)
    ts = parts.get("ts")
    h1 = parts.get("h1")
    if not ts or not h1:
        return jsonify({"ok": False, "error": "Malformed Paddle-Signature header."}), 400

    # Reject stale signatures (replay protection) — 5 minute window.
    try:
        if abs(time.time() - int(ts)) > 300:
            return jsonify({"ok": False, "error": "Signature timestamp too old."}), 400
    except ValueError:
        return jsonify({"ok": False, "error": "Invalid timestamp."}), 400

    signed_payload = f"{ts}:{raw_body.decode('utf-8')}"
    expected = hmac.new(webhook_secret.encode("utf-8"), signed_payload.encode("utf-8"),
                         hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, h1):
        return jsonify({"ok": False, "error": "Invalid webhook signature."}), 400

    event = request.get_json(silent=True) or {}
    event_id = event.get("event_id") or event.get("notification_id") or ""
    if event_id and db.payment_event_already_processed(event_id):
        return jsonify({"ok": True, "duplicate": True})

    event_type = event.get("event_type", "")
    data = event.get("data", {})

    if event_type in ("subscription.created", "subscription.updated",
                       "subscription.activated", "subscription.canceled",
                       "subscription.paused", "subscription.resumed"):
        _sync_subscription_from_paddle_object(data)

    elif event_type == "transaction.completed":
        # A completed transaction for an existing subscription (e.g. the
        # very first payment, or a renewal) — refresh that subscription's
        # state directly from Paddle rather than trusting fields on the
        # transaction payload, since the subscription resource is the
        # source of truth for status/period dates.
        subscription_id = data.get("subscription_id")
        if subscription_id and os.environ.get("PADDLE_API_KEY"):
            try:
                sub_resp = requests.get(
                    f"{_paddle_api_base()}/subscriptions/{subscription_id}",
                    headers={"Authorization": f"Bearer {os.environ['PADDLE_API_KEY']}"},
                    timeout=10,
                )
                sub_resp.raise_for_status()
                _sync_subscription_from_paddle_object(sub_resp.json()["data"])
            except Exception:
                pass  # webhook still gets marked processed; subscription.updated will follow anyway

    if event_id:
        db.mark_payment_event_processed(event_id, event_type or "unknown")

    return jsonify({"ok": True})
