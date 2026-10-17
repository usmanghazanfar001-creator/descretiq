"""Generate static/img/og-default.png (1200x630) used by Open Graph / Twitter cards."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

img = Image.new("RGB", (W, H), "#5146E5")
px = img.load()
for y in range(H):                      # soft vertical gradient, accent colour -> darker
    t = y / H
    for x in range(W):
        px[x, y] = (int(81 - 35 * t), int(70 - 30 * t), int(229 - 70 * t))
d = ImageDraw.Draw(img, "RGBA")
for cx, cy, r, a in [(1050, 120, 260, 40), (1150, 560, 180, 30), (80, 600, 140, 25)]:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, a))

d.text((80, 70), "∞  Discretiq", font=ImageFont.truetype(BOLD, 44), fill="white")
d.text((80, 210), "Discrete Mathematics", font=ImageFont.truetype(BOLD, 84), fill="white")
d.text((80, 310), "Calculators", font=ImageFont.truetype(BOLD, 84), fill="white")
d.text((80, 440), "Free, step-by-step solutions and study guides", font=ImageFont.truetype(REG, 36), fill=(255, 255, 255, 230))
d.text((80, 500), "Logic  ·  Sets  ·  Graphs  ·  Boolean Algebra  ·  Number Theory", font=ImageFont.truetype(MONO, 26), fill=(255, 255, 255, 200))
d.text((80, 560), "descretiq.online", font=ImageFont.truetype(BOLD, 28), fill="white")

out = os.path.join(os.path.dirname(__file__), "..", "static", "img", "og-default.png")
img.save(out, optimize=True)
print(out, os.path.getsize(out), "bytes")
