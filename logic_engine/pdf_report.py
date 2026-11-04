"""
Renders a calculator result as a clean, branded PDF with ReportLab.

Input is a plain dict (validated by `clean_payload`), so the renderer can be unit-tested without Flask:

    {"title": "Truth Table", "subtitle": "Propositional Logic Calculator", "url": "/propositional-logic",
     "inputs": [{"label": "Expression", "value": "(P & Q) | R"}],
     "blocks": [{"type": "table", "headers": [...], "rows": [[...]]},
                {"type": "heading", "text": "...", "level": 2}, {"type": "paragraph", "text": "..."},
                {"type": "list", "ordered": true, "items": ["..."]}, {"type": "code", "text": "..."},
                {"type": "callout", "text": "Tautology", "tone": "ok|bad|neutral"}]}

The older payload {"title", "lines": [...]} is still accepted (tab-separated lines become tables).
"""
import io
import os
import re
from datetime import datetime, timezone
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, KeepTogether, PageTemplate, Paragraph, Spacer, Table,
                                TableStyle)

FONT_DIR = os.path.join(os.path.dirname(__file__), "..", "static", "fonts", "pdf")
SITE = "https://descretiq.online"

# Brand palette (matches static/css/style.css)
INK = colors.HexColor("#14152B")
INK_SOFT = colors.HexColor("#5B5D78")
ACCENT = colors.HexColor("#5146E5")
ACCENT_DARK = colors.HexColor("#3B31C4")
ACCENT_SOFT = colors.HexColor("#EDECFD")
LINE = colors.HexColor("#D9DAEE")
ZEBRA = colors.HexColor("#F6F6FD")
OK = colors.HexColor("#0B7F6C")          # darker than the site's mint so it passes contrast on white
OK_SOFT = colors.HexColor("#DEF5F0")
BAD = colors.HexColor("#C23439")
BAD_SOFT = colors.HexColor("#FCE4E4")

# Limits: the endpoint accepts arbitrary JSON from a browser, so every dimension is bounded.
MAX_BLOCKS = 300
MAX_ROWS = 1100            # a 10-variable truth table has 1,024 rows
MAX_COLS = 30
MAX_TOTAL_CELLS = 30_000   # ~3.5 s to render; the 256 KB request cap keeps real requests far below this
MAX_CELL = 300
MAX_TEXT = 4000
MAX_INPUTS = 12
MAX_LIST_ITEMS = 300

_fonts_ready = False


def _register_fonts():
    global _fonts_ready
    if _fonts_ready:
        return
    for name, fn in (("Sans", "DejaVuSans.ttf"), ("Sans-Bold", "DejaVuSans-Bold.ttf"),
                     ("Sans-Italic", "DejaVuSans-Oblique.ttf"), ("Mono", "DejaVuSansMono.ttf")):
        pdfmetrics.registerFont(TTFont(name, os.path.join(FONT_DIR, fn)))
    pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-Italic", boldItalic="Sans-Bold")
    _fonts_ready = True


# ------------------------------------------------------------------ validation
def _text(value, limit):
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", s)          # control characters (keep \t and \n)
    return s if len(s) <= limit else s[:limit - 1] + "\u2026"      # the ellipsis shows that text was cut


def _is_tab_line(line):
    return "\t" in line


def _blocks_from_lines(lines):
    """Backward compatibility: group consecutive tab-separated lines into a table, everything else is a paragraph."""
    blocks, pending = [], []

    def flush():
        if pending:
            rows = [[c.strip() for c in ln.split("\t")] for ln in pending]
            blocks.append({"type": "table", "headers": rows[0], "rows": rows[1:]})
            pending.clear()
    for ln in lines[:2000]:
        ln = _text(ln, MAX_TEXT)
        if _is_tab_line(ln):
            pending.append(ln)
        else:
            flush()
            if ln.strip():
                blocks.append({"type": "paragraph", "text": ln.strip()})
    flush()
    return blocks


def clean_payload(data):
    """Return a safe, bounded copy of the client payload. Raises ValueError with a user-facing message if unusable."""
    if not isinstance(data, dict):
        raise ValueError("The export request was not understood.")
    out = {"title": _text(data.get("title"), 120).strip() or "Result",
           "subtitle": _text(data.get("subtitle"), 160).strip(),
           "inputs": [], "blocks": []}
    url = data.get("url")
    out["url"] = url if isinstance(url, str) and re.fullmatch(r"/(?!/)[A-Za-z0-9._~/-]{0,120}", url) and ".." not in url else ""

    for item in (data.get("inputs") or [])[:MAX_INPUTS]:
        if isinstance(item, dict) and str(item.get("value", "")).strip():
            out["inputs"].append({"label": _text(item.get("label"), 60).strip() or "Input",
                                  "value": _text(item.get("value"), 600).strip()})

    raw_blocks = data.get("blocks")
    total_cells = 0
    if isinstance(raw_blocks, list):
        for b in raw_blocks[:MAX_BLOCKS]:
            if not isinstance(b, dict):
                continue
            kind = b.get("type")
            if kind in ("heading", "paragraph", "code", "callout"):
                text = _text(b.get("text"), MAX_TEXT).strip("\n")
                if not text.strip():
                    continue
                blk = {"type": kind, "text": text}
                if kind == "heading":
                    blk["level"] = 3 if b.get("level") in (3, 4, 5, 6) else 2
                if kind == "callout":
                    blk["tone"] = b.get("tone") if b.get("tone") in ("ok", "bad") else "neutral"
                out["blocks"].append(blk)
            elif kind == "list":
                items = [_text(i, MAX_TEXT).strip() for i in (b.get("items") or [])[:MAX_LIST_ITEMS]]
                items = [i for i in items if i]
                if items:
                    out["blocks"].append({"type": "list", "ordered": bool(b.get("ordered")), "items": items})
            elif kind == "table":
                raw_headers, raw_rows = b.get("headers") or [], b.get("rows") or []
                if not isinstance(raw_headers, list) or not isinstance(raw_rows, list):
                    continue
                if len(raw_rows) > MAX_ROWS or len(raw_headers) > MAX_COLS or any(isinstance(r, list) and len(r) > MAX_COLS for r in raw_rows):
                    raise ValueError(f"That table is too large to export as a PDF (limit {MAX_ROWS:,} rows and {MAX_COLS} columns).")
                headers = [_text(h, MAX_CELL).strip() for h in raw_headers]
                rows = [[_text(c, MAX_CELL).strip() for c in r] for r in raw_rows if isinstance(r, list)]
                width = max([len(headers)] + [len(r) for r in rows])
                if width == 0:
                    continue
                total_cells += width * (len(rows) + 1)
                if total_cells > MAX_TOTAL_CELLS:
                    raise ValueError(f"This result is too large to export as a PDF (limit about {MAX_TOTAL_CELLS:,} table cells).")
                headers = (headers + [""] * (width - len(headers))) if headers else []
                rows = [r + [""] * (width - len(r)) for r in rows]
                out["blocks"].append({"type": "table", "headers": headers, "rows": rows})
    elif isinstance(data.get("lines"), list):
        out["blocks"] = _blocks_from_lines(data["lines"])

    if not out["blocks"]:
        raise ValueError("There is no result to export yet. Run the calculation first.")
    return out


def filename_for(title):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60] or "result"
    return f"discretiq-{slug}.pdf"


# ------------------------------------------------------------------ styles
def _styles(scale=1.0):
    base = ParagraphStyle("base", fontName="Sans", fontSize=10 * scale, leading=14.5 * scale, textColor=INK)
    return {
        "title": ParagraphStyle("title", parent=base, fontName="Sans-Bold", fontSize=21, leading=26, spaceAfter=3),
        "subtitle": ParagraphStyle("subtitle", parent=base, fontSize=10.5, leading=14, textColor=INK_SOFT),
        "meta": ParagraphStyle("meta", parent=base, fontSize=8.5, leading=12, textColor=INK_SOFT),
        "h2": ParagraphStyle("h2", parent=base, fontName="Sans-Bold", fontSize=13, leading=17, textColor=ACCENT_DARK,
                             spaceBefore=14, spaceAfter=6),
        "h3": ParagraphStyle("h3", parent=base, fontName="Sans-Bold", fontSize=11, leading=15, spaceBefore=10,
                             spaceAfter=4),
        "body": ParagraphStyle("body", parent=base, spaceAfter=6),
        "li": ParagraphStyle("li", parent=base, leftIndent=16, bulletIndent=2, spaceAfter=3),
        "code": ParagraphStyle("code", parent=base, fontName="Mono", fontSize=8.8, leading=12.6, textColor=INK),
        "label": ParagraphStyle("label", parent=base, fontName="Sans-Bold", fontSize=8.5, leading=12, textColor=INK_SOFT),
        "value": ParagraphStyle("value", parent=base, fontName="Mono", fontSize=9.5, leading=13.5),
        "callout": ParagraphStyle("callout", parent=base, fontName="Sans-Bold", fontSize=12, leading=16),
    }


def _heading(text, style):
    """A heading plus a guard: start a new page if less than ~1.3 inches remain, so it is never stranded at the
    bottom of a page. (Platypus' 'keep with next' is deliberately not used: a table longer than one page can never
    be kept together, which pushed the whole table, and left page 1 blank.)"""
    return [CondPageBreak(1.3 * inch), _p(text, style)]


def _p(text, style):
    """Escape user text for ReportLab's mini-markup. Newlines become line breaks."""
    return Paragraph(escape(text).replace("\n", "<br/>"), style)


def _code_html(text):
    out = []
    for line in text.split("\n"):
        stripped = line.lstrip(" ")
        out.append("&nbsp;" * (len(line) - len(stripped)) + escape(stripped))
    return "<br/>".join(out)


# ------------------------------------------------------------------ table
_TF = {"T": OK, "True": OK, "F": BAD, "False": BAD}                 # coloured only inside true/false tables
_WORDS = {"TRUE": OK, "True": OK, "true": OK, "FALSE": BAD, "False": BAD, "false": BAD}   # whole words: colour anywhere


def _is_boolean_table(headers, rows):
    cells = [c for r in rows for c in r]
    return len(headers) >= 3 and bool(cells) and all(c in ("T", "F", "True", "False") for c in cells)


def _natural_widths(block):
    """Width each column wants (points), from its longest cell, bounded so one column cannot swallow the page."""
    headers, rows = block["headers"], block["rows"]
    ncols = max([len(headers)] + [len(r) for r in rows])
    scale = 1.0 if ncols <= 7 else 0.9 if ncols <= 10 else 0.8
    char_w = 9.5 * scale * 0.62
    def longest(c):                      # header text wraps, so it only counts up to ~16 characters of width
        body = max((len(r[c]) for r in rows if c < len(r)), default=1)
        head = min(len(headers[c]), 16) if c < len(headers) else 1
        return max(body, head)
    return [min(max(longest(c) * char_w + 16, 34), 260) for c in range(ncols)], scale


def _table(block, avail_width, styles):
    headers, rows = block["headers"], block["rows"]
    ncols = max([len(headers)] + [len(r) for r in rows])
    want, scale = _natural_widths(block)
    cell_font = 9.5 * scale
    all_rows = ([headers] if headers else []) + rows
    boolean = _is_boolean_table(headers, rows) if headers else False
    total = sum(want)
    if total > avail_width:                                   # shrink proportionally, never below a readable minimum
        want = [max(w * avail_width / total, 28) for w in want]
        total = sum(want)
    elif total < avail_width * 0.45 and ncols <= 6:           # tiny tables: give a little air but keep them compact
        k = min(1.35, avail_width * 0.45 / total)
        want = [w * k for w in want]

    def style_for(c, header=False):
        short = all(len(r[c]) <= 8 for r in all_rows if c < len(r))
        name = f"cell{c}{'h' if header else ''}{cell_font}"
        return ParagraphStyle(name, fontName="Sans-Bold" if header else "Sans", fontSize=cell_font,
                              leading=cell_font * 1.35, alignment=TA_CENTER if short else TA_LEFT,
                              textColor=colors.white if header else INK)

    styles_by_col = [style_for(c) for c in range(ncols)]
    tf_styles = {}
    cache = {}                                                # identical cells (every "T" in a column) share one object

    def cell_para(c, cell):
        key = (c, cell)
        para = cache.get(key)
        if para is None:
            st = styles_by_col[c]
            colour = _WORDS.get(cell) or (_TF.get(cell) if boolean else None)   # a lone "F" is a vertex unless the whole table is true/false
            if colour is not None:
                st = tf_styles.get((c, cell)) or ParagraphStyle(st.name + "tf" + cell, parent=st, fontName="Sans-Bold",
                                                                textColor=colour, alignment=TA_CENTER)
                tf_styles[(c, cell)] = st
            para = cache[key] = Paragraph(escape(cell) or "&nbsp;", st)
        return para

    data = []
    if headers:
        data.append([Paragraph(escape(h) or "&nbsp;", style_for(c, True)) for c, h in enumerate(headers)])
    for r in rows:
        data.append([cell_para(c, cell) for c, cell in enumerate(r)])
    pad = 5 if len(rows) <= 60 else 2.5                       # long tables: tighter rows, fewer pages

    t = Table(data, colWidths=want, repeatRows=1 if headers else 0, hAlign="CENTER" if total < avail_width - 1 else "LEFT")
    cmds = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
            ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("BOX", (0, 0), (-1, -1), 0.8, LINE)]
    start = 0
    if headers:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), ACCENT), ("LINEBELOW", (0, 0), (-1, 0), 1.2, ACCENT_DARK)]
        start = 1
    for i in range(start, len(data)):
        if (i - start) % 2 == 1:
            cmds.append(("BACKGROUND", (0, i), (-1, i), ZEBRA))
    if boolean:                                               # the result column of a truth table stands out
        last = ncols - 1
        cmds += [("BACKGROUND", (last, start), (last, -1), ACCENT_SOFT), ("LINEBEFORE", (last, 0), (last, -1), 1.2, ACCENT)]
        if headers:
            cmds.append(("BACKGROUND", (last, 0), (last, 0), ACCENT_DARK))
    t.setStyle(TableStyle(cmds))
    return t


# ------------------------------------------------------------------ page furniture
class _NumberedCanvas(canvas.Canvas):
    """Defers drawing so each page can say 'Page X of N' without building the document twice."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_pages = []

    def showPage(self):
        self._saved_pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_pages)
        for state in self._saved_pages:
            self.__dict__.update(state)
            self.setFont("Sans", 8)
            self.setFillColor(INK_SOFT)
            self.drawRightString(self._pagesize[0] - 0.75 * inch, 0.4 * inch, f"Page {self._pageNumber} of {total}")
            super().showPage()
        super().save()


class _Doc(BaseDocTemplate):
    footer_left = ""

    def draw_furniture(self, canv, doc):
        w, h = canv._pagesize
        lm, rm = self.leftMargin, self.rightMargin
        canv.saveState()
        canv.setFillColor(ACCENT)
        canv.rect(0, h - 6, w, 6, stroke=0, fill=1)                       # brand bar
        canv.setFont("Sans-Bold", 12)
        canv.setFillColor(ACCENT_DARK)
        canv.drawString(lm, h - 0.5 * inch, "\u221e Discretiq")
        canv.setFont("Sans", 8.5)
        canv.setFillColor(INK_SOFT)
        canv.drawRightString(w - rm, h - 0.5 * inch, "Discrete mathematics calculators")
        canv.setStrokeColor(LINE)
        canv.setLineWidth(0.6)
        canv.line(lm, h - 0.58 * inch, w - rm, h - 0.58 * inch)
        canv.line(lm, 0.58 * inch, w - rm, 0.58 * inch)
        canv.setFont("Sans", 8)
        canv.drawString(lm, 0.4 * inch, self.footer_left)
        canv.restoreState()


def _build(payload):
    _register_fonts()
    portrait_width = letter[0] - 1.5 * inch
    wide = any(b["type"] == "table" and sum(_natural_widths(b)[0]) > portrait_width * 1.05 for b in payload["blocks"])
    page = landscape(letter) if wide else letter          # landscape only when a table really cannot fit portrait
    buf = io.BytesIO()
    lm = rm = 0.75 * inch
    footer = SITE.replace("https://", "") + payload["url"]
    doc = _Doc(buf, pagesize=page, leftMargin=lm, rightMargin=rm, topMargin=0.85 * inch, bottomMargin=0.8 * inch,
               title=f"{payload['title']} \u2013 Discretiq", author="Discretiq",
               subject=payload["subtitle"] or "Discrete mathematics calculator result", creator="Discretiq (descretiq.online)")
    doc.footer_left = footer
    frame = Frame(lm, doc.bottomMargin, page[0] - lm - rm, page[1] - doc.topMargin - doc.bottomMargin, id="f",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=doc.draw_furniture)])
    avail = page[0] - lm - rm
    S = _styles()

    story = [_p(payload["title"], S["title"])]
    if payload["subtitle"]:
        story.append(_p(payload["subtitle"], S["subtitle"]))
    stamp = datetime.now(timezone.utc).strftime("%d %B %Y, %H:%M UTC").lstrip("0")
    story += [_p(f"Generated {stamp}", S["meta"]), Spacer(1, 10)]

    if payload["inputs"]:
        rows = [[_p(i["label"].replace("/", "/\u200b"), S["label"]), Paragraph(_code_html(i["value"]), S["value"])]   # allow a break after "/"
                for i in payload["inputs"]]
        box = Table(rows, colWidths=[1.7 * inch, avail - 1.7 * inch])
        box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ACCENT_SOFT), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                                 ("LINEBEFORE", (0, 0), (0, -1), 3, ACCENT), ("ROUNDEDCORNERS", [4, 4, 4, 4])]))
        story += _heading("Input", S["h2"]) + [box, Spacer(1, 6)]
        story += _heading("Result", S["h2"])
    else:
        story.append(Spacer(1, 2))

    for b in payload["blocks"]:
        kind = b["type"]
        if kind == "heading":
            story += _heading(b["text"], S["h2" if b["level"] == 2 else "h3"])
        elif kind == "paragraph":
            story.append(_p(b["text"], S["body"]))
        elif kind == "list":
            for n, item in enumerate(b["items"], 1):
                bullet = f"{n}." if b["ordered"] else "\u2022"
                story.append(Paragraph(escape(item).replace("\n", "<br/>"), S["li"], bulletText=bullet))
            story.append(Spacer(1, 4))
        elif kind == "code":
            box = Table([[Paragraph(_code_html(b["text"]), S["code"])]], colWidths=[avail])
            box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ZEBRA), ("BOX", (0, 0), (-1, -1), 0.6, LINE),
                                     ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                                     ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
            story += [box, Spacer(1, 8)]
        elif kind == "callout":
            fg, bg = {"ok": (OK, OK_SOFT), "bad": (BAD, BAD_SOFT)}.get(b["tone"], (ACCENT_DARK, ACCENT_SOFT))
            st = ParagraphStyle("c" + b["tone"], parent=S["callout"], textColor=fg)
            box = Table([[_p(b["text"], st)]], colWidths=[avail])
            box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 4, fg),
                                     ("LEFTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8),
                                     ("BOTTOMPADDING", (0, 0), (-1, -1), 8), ("ROUNDEDCORNERS", [4, 4, 4, 4])]))
            story += [KeepTogether([box]), Spacer(1, 8)]
        elif kind == "table":
            story += [_table(b, avail, S), Spacer(1, 10)]

    while story and isinstance(story[-1], Spacer):          # a trailing spacer that misses the page makes a blank page
        story.pop()
    doc.build(story, canvasmaker=_NumberedCanvas)
    return buf.getvalue()


def render_pdf(payload):
    """payload must come from clean_payload(). Returns PDF bytes."""
    return _build(payload)
