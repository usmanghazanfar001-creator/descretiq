"""One-off: subset DejaVu (free licence) to the glyph ranges the PDF export needs, so the fonts ship at a fraction
of their full size. Output is committed to static/fonts/pdf/. Needs `fonttools` and the DejaVu TTFs
(Debian/Ubuntu: apt install fonts-dejavu-core fonts-dejavu-extra)."""
import os
from fontTools import subset

SRC = "/usr/share/fonts/truetype/dejavu"
OUT = os.path.join(os.path.dirname(__file__), "..", "static", "fonts", "pdf")
FILES = {"DejaVuSans.ttf": "DejaVuSans.ttf", "DejaVuSans-Bold.ttf": "DejaVuSans-Bold.ttf",
         "DejaVuSans-Oblique.ttf": "DejaVuSans-Oblique.ttf", "DejaVuSansMono.ttf": "DejaVuSansMono.ttf"}
RANGES = ["U+0020-007E", "U+00A0-00FF", "U+0100-017F", "U+0300-036F", "U+0370-03FF", "U+1D2C-1D6A", "U+2000-206F",
          "U+2070-209F", "U+20AC", "U+2100-214F", "U+2150-218F", "U+2190-21FF", "U+2200-22FF", "U+2300-23FF",
          "U+25A0-25FF", "U+2713-2717", "U+27E6-27EF", "U+2980-29FF", "U+2A00-2AFF"]
unicodes = []
for r in RANGES:
    lo, _, hi = r[2:].partition("-")
    unicodes += range(int(lo, 16), int(hi or lo, 16) + 1)
for src, dst in FILES.items():
    opts = subset.Options()
    opts.layout_features = ["kern", "liga"]
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    font = subset.load_font(os.path.join(SRC, src), opts)
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=unicodes)
    sub.subset(font)
    subset.save_font(font, os.path.join(OUT, dst), opts)
    print(dst, os.path.getsize(os.path.join(OUT, dst)) // 1024, "KB")
