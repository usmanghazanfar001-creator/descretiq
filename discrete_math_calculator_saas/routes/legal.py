"""
Legal pages — Terms of Service, Privacy Policy, Refund Policy.

These exist mainly so the site has a real, linkable ToS/Privacy/Refund
page for third-party approval flows (Google AdSense, Paddle as Merchant
of Record, etc.), which require these to be reachable from every page —
see the footer links in base.html.

IMPORTANT: the copy in these templates is a reasonable generic starting
point, not legal advice. Replace the placeholder contact email and
company/entity name with the real ones before relying on this for actual
compliance.
"""
from flask import Blueprint, render_template

legal_bp = Blueprint("legal", __name__)


@legal_bp.route("/terms")
def terms():
    return render_template("terms.html")


@legal_bp.route("/privacy")
def privacy():
    return render_template("privacy.html")


@legal_bp.route("/refund-policy")
def refund_policy():
    return render_template("refund_policy.html")
