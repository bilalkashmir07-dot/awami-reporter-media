"""Awami Reporter branded news card (1080x1350).
Usage: python3 make_card.py card.json out.png
card.json: {"label": "BREAKING", "date": "Thursday, 3 December 2026",
            "headline": "...", "sub": "...", "facts": ["...", "..."]}
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
RED, BRIGHT, BG, WHITE, GREY = "#B5121B", "#ff3b45", "#0f0f10", "#ffffff", "#c9c9cc"
F = "/usr/share/fonts/truetype/"
def font(name, size): return ImageFont.truetype(F + name, size)
HEAD = "liberation/LiberationSansNarrow-Bold.ttf"
BOLD = "dejavu/DejaVuSans-Bold.ttf"
REG = "dejavu/DejaVuSans.ttf"

def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def make(c, out):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    # header
    d.rectangle([0, 0, W, 150], fill=RED)
    d.text((60, 28), "AWAMI REPORTER", font=font(HEAD, 64), fill=WHITE)
    d.text((62, 100), "Srinagar • " + c["date"], font=font(REG, 26), fill=WHITE)
    lab = "● " + c.get("label", "BREAKING")
    lf = font(BOLD, 30); lw = d.textlength(lab, font=lf)
    d.rounded_rectangle([W - 60 - lw - 30, 45, W - 60, 105], 8, fill=WHITE)
    d.text((W - 60 - lw - 15, 56), lab, font=lf, fill=RED)
    y = 210; x = 60; tw = W - 120
    # headline: shrink to fit in max 5 lines
    for size in (84, 76, 68, 60):
        hf = font(HEAD, size); hl = wrap(d, c["headline"].upper(), hf, tw)
        if len(hl) <= 5: break
    for l in hl:
        d.text((x, y), l, font=hf, fill=WHITE); y += int(size * 1.08)
    y += 20
    if c.get("sub"):
        sf = font(BOLD, 34)
        for l in wrap(d, c["sub"], sf, tw):
            d.text((x, y), l, font=sf, fill=BRIGHT); y += 46
        y += 20
    d.rectangle([x, y, x + 120, y + 6], fill=RED); y += 40
    ff = font(REG, 32)
    for fact in c.get("facts", [])[:4]:
        fl = wrap(d, fact, ff, tw - 40)
        if y + len(fl) * 44 > H - 170: break
        d.ellipse([x, y + 12, x + 16, y + 28], fill=BRIGHT)
        for l in fl:
            d.text((x + 40, y), l, font=ff, fill=GREY); y += 44
        y += 18
    # footer
    d.rectangle([0, H - 110, W, H], fill=RED)
    ft = font(BOLD, 28)
    d.text((60, H - 72), "theawamireporter.com", font=ft, fill=WHITE)
    s = "📞 +91 70062 95507".replace("📞 ", ""); d.text((W - 60 - d.textlength(s, font=ft), H - 72), s, font=ft, fill=WHITE)
    im.save(out, optimize=True)

if __name__ == "__main__":
    make(json.load(open(sys.argv[1])), sys.argv[2])
