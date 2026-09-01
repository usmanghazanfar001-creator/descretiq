import io
from flask import Blueprint, request, send_file, jsonify
from routes.auth import premium_required

export_bp = Blueprint("export", __name__)


@export_bp.route("/api/export/pdf", methods=["POST"])
@premium_required
def export_pdf():
    """Exports a simple text/HTML result summary as a PDF using reportlab."""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    except ImportError:
        return jsonify({"ok": False, "error": "reportlab is not installed on the server."}), 500

    data = request.get_json()
    title = data.get("title", "Discrete Mathematics Calculator - Result")
    lines = data.get("lines", [])

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], fontSize=18, spaceAfter=16)
    body_style = ParagraphStyle("BodyStyle", parent=styles["Normal"], fontSize=11, spaceAfter=8, leading=16)

    story = [Paragraph(title, title_style), Spacer(1, 8)]
    for line in lines:
        safe = str(line).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        story.append(Paragraph(safe, body_style))

    doc.build(story)
    buf.seek(0)
    return send_file(buf, mimetype="application/pdf", as_attachment=True,
                      download_name="discrete_math_result.pdf")
