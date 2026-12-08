"""Animated explainer: Gulmarg Gondola snag, 8 Dec 2026 (graphic illustration, not footage).
Usage: python3 explainers/gulmarg_gondola_2026_12_08.py out.mp4
Facts used (official): technical snag halted Gondola Phase-1 on Tue 8 Dec; cabins brought down with the
emergency recovery motor; women and children at Phase-1 brought down by cabin; 1,195 tourists walked down
the trekking route with Baramulla Police (police); LG ordered joint rescue teams; CM: no one left trapped.
"""
import math, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
from make_reel import font, wrap, ease, clamp, audio, HEAD, BOLD, REG, W, H, FPS, RED, BRIGHT, WHITE, GREY

DUR = 33.0
SKY = (16, 20, 32)
SNOW = (226, 232, 242)
SNOW2 = (196, 206, 222)
PINE = (24, 64, 48)
A = (170, 1215)   # base station (cable end)
B = (900, 560)    # Phase-1 station
TREK = [(880, 600), (760, 700), (860, 780), (650, 860), (760, 950), (520, 1010), (600, 1100), (330, 1150), (210, 1230)]
CAB_P = [0.12, 0.27, 0.42, 0.57, 0.72, 0.87]

def lerp(a, b, p): return (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p)

def along(path, p):
    seg = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    L = sum(seg); d = p * L
    for i, s in enumerate(seg):
        if d <= s: return lerp(path[i], path[i + 1], d / s if s else 0)
        d -= s
    return path[-1]

def pill(d, x, y, text, f, fg=WHITE):
    w = d.textlength(text, font=f)
    d.rounded_rectangle([x - 12, y - 8, x + w + 12, y + f.size + 10], 8, fill=(20, 20, 24))
    d.text((x, y), text, font=f, fill=fg)

def scene_bg(d, t):
    d.rectangle([0, 220, W, 1340], fill=SKY)
    for i in range(40):  # stars
        x = (i * 137) % W; y = 240 + (i * 89) % 300
        if (int(t * 2) + i) % 7: d.point((x, y), fill=(200, 200, 220))
    d.polygon([(0, 1340), (0, 1290), (120, 1240), (380, 1040), (560, 900), (760, 700), (900, 560), (980, 470),
               (1080, 400), (1080, 1340)], fill=SNOW)
    d.polygon([(560, 900), (760, 700), (900, 560), (980, 470), (1080, 400), (1080, 700), (820, 900)], fill=SNOW2)
    for x, y in [(260, 1235), (330, 1190), (430, 1120), (520, 1060), (300, 1290), (620, 980), (700, 920),
                 (450, 1230), (560, 1180), (680, 1060), (820, 860), (760, 1010)]:
        d.polygon([(x, y - 46), (x - 20, y), (x + 20, y)], fill=PINE)
    # stations
    d.rectangle([A[0] - 70, A[1] - 10, A[0] + 50, A[1] + 60], fill=(60, 60, 70)); d.rectangle([A[0] - 70, A[1] - 22, A[0] + 50, A[1] - 10], fill=RED)
    d.rectangle([B[0] - 40, B[1] - 20, B[0] + 80, B[1] + 50], fill=(60, 60, 70)); d.rectangle([B[0] - 40, B[1] - 32, B[0] + 80, B[1] - 20], fill=RED)
    lf = font(BOLD, 26)
    pill(d, 40, A[1] + 72, "BASE STATION, GULMARG", lf)
    pill(d, 610, B[1] - 92, "PHASE-1 (KONGDOORI)", lf)
    # cable
    d.line([A, B], fill=(30, 30, 36), width=5)

def cabin(d, p, sway=0.0, color=RED):
    cx, cy = lerp(A, B, p)
    hx = cx + 6 * math.sin(sway); hy = cy + 34
    d.line([(cx, cy), (hx, hy)], fill=(40, 40, 46), width=4)
    d.rounded_rectangle([hx - 26, hy, hx + 26, hy + 44], 8, fill=color)
    d.rectangle([hx - 18, hy + 8, hx + 18, hy + 22], fill=(190, 220, 240))

def warning(d, x, y, s, on):
    if not on: return
    d.polygon([(x, y - s), (x - s * 1.1, y + s * 0.8), (x + s * 1.1, y + s * 0.8)], fill=(255, 200, 0))
    d.text((x - 8, y - s * 0.45), "!", font=font(HEAD, int(s * 1.1)), fill=(20, 20, 20))

def gear(d, x, y, r, ang):
    for k in range(8):
        a = ang + k * math.pi / 4
        d.line([(x, y), (x + (r + 10) * math.cos(a), y + (r + 10) * math.sin(a))], fill=(255, 200, 0), width=8)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 200, 0)); d.ellipse([x - r / 2.5, y - r / 2.5, x + r / 2.5, y + r / 2.5], fill=SKY)

def caption(d, text, t0, t, big=False):
    k = ease((t - t0) / 0.4)
    f = font(HEAD, 76) if big else font(BOLD, 42)
    lh = 82 if big else 56
    lines = wrap(d, text.upper() if big else text, f, W - 120)
    y = 1370
    for l in lines[:3]:
        d.text((60 + (1 - k) * 60, y), l, font=f, fill=WHITE + (int(255 * k),)); y += lh

def chrome(d, t):
    d.rectangle([0, 0, W, 210], fill=RED + (255,))
    d.text((60, 52), "AWAMI REPORTER", font=font(HEAD, 78), fill=WHITE)
    d.text((62, 146), "Srinagar • Tuesday, 8 December 2026", font=font(REG, 30), fill=WHITE)
    d.rectangle([0, 210, int(W * clamp(t / DUR)), 218], fill=BRIGHT + (255,))
    lab = "EXPLAINER"; lf = font(BOLD, 38); lw = d.textlength(lab, font=lf)
    d.rounded_rectangle([60, 240, 60 + lw + 50, 306], 12, fill=RED + (255,)); d.text((85, 252), lab, font=lf, fill=WHITE)
    d.text((W - 60 - d.textlength("Graphic illustration, not actual footage", font=font(REG, 24)), 262),
           "Graphic illustration, not actual footage", font=font(REG, 24), fill=GREY + (255,))
    d.text((60, 1560), "theawamireporter.com  •  +91 70062 95507", font=font(BOLD, 30), fill=GREY + (255,))

def frame(t):
    im = Image.new("RGB", (W, H), (12, 12, 14)); d0 = ImageDraw.Draw(im); scene_bg(d0, t)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if t < 8:  # normal running (hook 0-3, context 3-8)
        for p0 in CAB_P: cabin(d, (p0 + 0.03 * t) % 0.92 + 0.04)
        if t < 3: caption(d, "How tourists got stuck mid-air in Gulmarg", 0, t, big=True)
        else: caption(d, "Tuesday, Dec 8: Tourists ride the Gulmarg Gondola up to Phase-1.", 3, t)
    elif t < 13:  # snag
        for i, p0 in enumerate(CAB_P):
            cabin(d, (p0 + 0.03 * 8) % 0.92 + 0.04, sway=0.5 * math.sin(t * 3 + i))
        warning(d, 150, 440, 60, int(t * 3) % 2 == 0)
        d.text((60, 520), "TECHNICAL SNAG", font=font(HEAD, 72), fill=(255, 200, 0))
        caption(d, "A technical snag stops the Gondola. Cabins halt mid-air; tourists are stuck at Phase-1.", 8, t)
    elif t < 19:  # emergency motor brings cabins down
        k = (t - 13) / 6
        for i, p0 in enumerate(CAB_P):
            p = ((p0 + 0.03 * 8) % 0.92 + 0.04) - k * 1.0
            if p > 0.02: cabin(d, p)
        gear(d, 110, 1110, 26, t * 3)
        d.text((60, 1020), "EMERGENCY MOTOR", font=font(BOLD, 34), fill=(255, 200, 0))
        caption(d, "The emergency recovery motor slowly brings the cabins down to the base station.", 13, t)
        if t > 16:
            d.text((60, 400), "Women & children at Phase-1", font=font(BOLD, 34), fill=WHITE)
            d.text((60, 446), "brought down by cabin", font=font(BOLD, 34), fill=WHITE)
    elif t < 25:  # trek
        k = clamp((t - 19) / 5)
        d.line(TREK, fill=(255, 200, 0), width=4, joint="curve")
        for j in range(26):
            p = ((j / 26) + (t - 19) * 0.08) % 1.0
            if p < k + 0.05:
                x, y = along(TREK, p); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 120, 60))
        n = int(1195 * ease(k))
        d.text((60, 360), f"{n:,}", font=font(HEAD, 150), fill=(255, 200, 0))
        d.text((64, 520), "TOURISTS WALKED DOWN", font=font(BOLD, 36), fill=WHITE)
        caption(d, "1,195 tourists walk down the trekking route from Phase-1 with Baramulla Police, police said.", 19, t)
    elif t < 29:  # all safe
        k = ease((t - 25) / 0.5)
        r = 90 * k; cx, cy = 540, 760
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 160, 80))
        if k > 0.6: d.line([(cx - 40, cy), (cx - 10, cy + 32), (cx + 46, cy - 34)], fill=WHITE, width=16)
        caption(d, "All cabins brought down. No injuries reported. LG ordered joint rescue teams; CM said no one was left trapped.", 25, t)
    else:  # CTA
        d.rectangle([0, 220, W, 1340], fill=(10, 10, 12, 200))
        k = ease((t - 29) / 0.4)
        f = font(HEAD, 96); y = 520
        for l in wrap(d, "Were you in Gulmarg on Tuesday? Tell us in the comments", f, W - 120):
            lw = d.textlength(l, font=f); d.text(((W - lw) / 2, y), l, font=f, fill=WHITE + (int(255 * k),)); y += 104
        bt = "COMMENT  •  SHARE  •  FOLLOW"; bf = font(BOLD, 44); bw = d.textlength(bt, font=bf); y += 60
        d.rounded_rectangle([(W - bw) / 2 - 36, y - 18, (W + bw) / 2 + 36, y + 70], 18, fill=RED + (255,))
        d.text(((W - bw) / 2, y), bt, font=bf, fill=WHITE)
    chrome(d, t)
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")

def make(out):
    tmp = tempfile.mkdtemp(); vid, aud = os.path.join(tmp, "v.mp4"), os.path.join(tmp, "a.m4a")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                          "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    audio(aud, DUR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", aud, "-c", "copy", "-shortest",
                    "-movflags", "+faststart", out], check=True)

if __name__ == "__main__":
    make(sys.argv[1])
