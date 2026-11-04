from flask import Blueprint, request, Response, jsonify
from routes.auth import premium_required

export_bp = Blueprint("export", __name__)


@export_bp.route("/api/export/pdf", methods=["POST"])
@premium_required
def export_pdf():
    """Render a calculator result as a branded PDF (see logic_engine/pdf_report.py for the payload format).

    The browser sends the *structure* of the on-screen result (tables, headings, lists, the entered inputs). The older
    payload {"title", "lines"} is still accepted so a cached copy of the old JavaScript keeps working."""
    try:
        from logic_engine import pdf_report
    except ImportError:
        return jsonify({"ok": False, "error": "PDF export is not available on this server."}), 500
    try:
        payload = pdf_report.clean_payload(request.get_json(silent=True))
    except ValueError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    try:
        pdf = pdf_report.render_pdf(payload)
    except Exception:                                    # a layout failure must never look like a bad request
        from flask import current_app
        current_app.logger.exception("PDF export failed")
        return jsonify({"ok": False, "error": "Sorry, the PDF could not be created. Please try again."}), 500
    name = pdf_report.filename_for(payload["title"])
    return Response(pdf, mimetype="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store"})
