"""Generate one 1200x630 social-preview card per public page into static/img/og/<slug>.png.
Run after adding a page or changing its H1:   python scripts/build_og_images.py"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
os.environ.pop("DATABASE_URL", None)

W, H = 1200, 630
OUT = os.path.join(ROOT, "static", "img", "og")
FONT_B = os.path.join(ROOT, "static", "fonts", "pdf", "DejaVuSans-Bold.ttf")
FONT_R = os.path.join(ROOT, "static", "fonts", "pdf", "DejaVuSans.ttf")
TOP, BOTTOM = (80, 70, 229), (45, 38, 160)       # sampled from static/img/og-default.png


def gradient():
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        row = tuple(round(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = row
    return img


def wrap(draw, text, font, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur] if cur else lines


def card(slug, title, kicker):
    img = gradient().convert("RGBA")
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for cx, cy, r, a in ((1050, 120, 260, 38), (1150, 560, 180, 30), (0, 600, 130, 26)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, a))
    img = Image.alpha_composite(img, over).convert("RGB")
    d = ImageDraw.Draw(img)
    d.text((80, 70), "\u221e  Discretiq", font=ImageFont.truetype(FONT_B, 44), fill="white")
    size = 78
    while True:                                           # largest size that fits in at most 3 lines
        font = ImageFont.truetype(FONT_B, size)
        lines = wrap(d, title, font, 1040)
        if len(lines) <= 3 or size <= 50:
            break
        size -= 4
    y = 190
    for line in lines[:3]:
        d.text((80, y), line, font=font, fill="white")
        y += int(size * 1.2)
    d.text((80, 480), kicker, font=ImageFont.truetype(FONT_R, 32), fill=(224, 222, 252))
    d.text((80, 548), f"descretiq.online/{slug}", font=ImageFont.truetype(FONT_B, 30), fill="white")
    img.quantize(colors=128, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(os.path.join(OUT, slug + ".png"), optimize=True)


def main():
    from content.articles import ARTICLES
    from content.seo import EXTRA_TOOLS, PAGES, TOOLS
    n = 0
    for src, kicker in ((TOOLS, "Free calculator with step-by-step solutions"), (EXTRA_TOOLS, "Free calculator with step-by-step solutions"),
                        (ARTICLES, "Study guide with worked examples")):
        for slug, data in src.items():
            card(slug, data["h1"], kicker)
            n += 1
    for slug, data in PAGES.items():
        if slug != "home":
            card(slug, data["h1"], "Free discrete mathematics calculators and guides")
            n += 1
    print(n, "cards written to static/img/og/")


if __name__ == "__main__":
    main()
