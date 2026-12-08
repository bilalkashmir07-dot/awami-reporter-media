"""Awami Reporter free news Reel (1080x1920, 30 fps, ~15 s, MP4 with an original synth bed).
Usage: python3 make_reel.py card.json out.mp4
Uses the same card.json as make_card.py plus optional keys:
  "hook":        short scroll-stopper, max ~7 words  (e.g. "Power cut in your area on Dec 10?")
  "question":    comment prompt shown at the end   (e.g. "Is your area on the list?")
  "photo":       optional path to a photo in photos/ used as a slow-zoom background
Everything is drawn locally with PIL + ffmpeg: no paid tools, no stock media.
"""
import json, math, os, random, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
RED, BRIGHT, BG, WHITE, GREY = (181, 18, 27), (255, 59, 69), (15, 15, 16), (255, 255, 255), (215, 215, 220)
HERE = os.path.dirname(os.path.abspath(__file__))
F = "/usr/share/fonts/truetype/"
HEAD = F + "liberation/LiberationSansNarrow-Bold.ttf"
BOLD = F + "dejavu/DejaVuSans-Bold.ttf"
REG = F + "dejavu/DejaVuSans.ttf"
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]

def wrap(d, text, f, width, **kw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f, **kw) <= width: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def clamp(t): return max(0.0, min(1.0, t))

def fit(d, text, path, sizes, width, max_lines, upper=False):
    text = text.upper() if upper else text
    for s in sizes:
        f = font(path, s); ls = wrap(d, text, f, width)
        if len(ls) <= max_lines: return f, s, ls
    return f, s, ls

class Reel:
    def __init__(self, c):
        self.c = c
        self.label = c.get("label", "BREAKING")
        self.weather = "WEATHER" in self.label.upper()
        self.facts = c.get("facts", [])[:4]
        # timeline (seconds)
        self.t_hook, self.t_head = 0.0, 2.8
        self.t_facts = 6.0
        self.per_fact = 1.9
        self.t_cta = self.t_facts + self.per_fact * max(1, len(self.facts)) + 0.4
        self.dur = self.t_cta + 3.6
        random.seed(7)
        self.snow = [(random.random() * W, random.random() * H, random.uniform(2, 6), random.uniform(60, 160)) for _ in range(140)]
        self.photo = None
        p = c.get("photo")
        if p:
            p = p if os.path.isabs(p) else os.path.join(HERE, p)
            if os.path.exists(p):
                im = Image.open(p).convert("RGB")
                s = max(W / im.width, H / im.height) * 1.15
                self.photo = im.resize((int(im.width * s), int(im.height * s)))

    def background(self, t):
        if self.photo is not None:
            z = 1 + 0.06 * t / self.dur
            pw, ph = int(W * z * 1.0), int(H * z)
            ph_im = self.photo.resize((int(self.photo.width * z / 1.0), int(self.photo.height * z / 1.0)))
            x = (ph_im.width - W) // 2; y = (ph_im.height - H) // 2
            im = ph_im.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(2))
            dark = Image.new("RGB", (W, H), (0, 0, 0))
            im = Image.blend(im, dark, 0.55)
        else:
            im = Image.new("RGB", (W, H), BG)
            d = ImageDraw.Draw(im)
            # slow moving diagonal red glow bands
            off = (t * 60) % 240
            for i in range(-4, 14):
                x0 = i * 240 + off
                d.polygon([(x0, 0), (x0 + 60, 0), (x0 - 640, H), (x0 - 700, H)], fill=(24, 12, 14))
        im = im.convert("RGBA")
        if self.weather:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            for x, y, r, v in self.snow:
                yy = (y + v * t) % H; xx = (x + 25 * math.sin(t + y)) % W
                od.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 170))
            im = Image.alpha_composite(im, ov)
        return im

    def chrome(self, d, t):
        d.rectangle([0, 0, W, 210], fill=RED + (255,))
        d.text((60, 52), "AWAMI REPORTER", font=font(HEAD, 78), fill=WHITE)
        d.text((62, 146), "Srinagar • " + self.c["date"], font=font(REG, 30), fill=WHITE)
        # pulsing label pill, its own row under the header
        lab = self.label; lf = font(BOLD, 40); lw = d.textlength(lab, font=lf)
        x0, y0 = 60, 262
        d.rounded_rectangle([x0, y0, x0 + lw + 90, y0 + 74], 12, fill=RED + (255,))
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        r = 10 + 4 * pulse
        d.ellipse([x0 + 36 - r, y0 + 37 - r, x0 + 36 + r, y0 + 37 + r], fill=WHITE + (int(150 + 105 * pulse),))
        d.text((x0 + 64, y0 + 13), lab, font=lf, fill=WHITE)
        # progress bar + footer brand line (kept above Reels UI area)
        p = clamp(t / self.dur)
        d.rectangle([0, 210, int(W * p), 218], fill=BRIGHT + (255,))
        d.text((60, 1560), "theawamireporter.com  •  +91 70062 95507", font=font(BOLD, 30), fill=GREY + (255,))

    def frame(self, t):
        im = self.background(t)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        c = self.c; x, tw = 60, W - 120
        if t < self.t_head:
            # HOOK scene: big pop-in text
            k = ease((t - self.t_hook) / 0.45)
            hook = c.get("hook") or c["headline"]
            f, s, ls = fit(d, hook, HEAD, (150, 136, 122, 110, 98), tw, 4, upper=True)
            y = 820 - (len(ls) * s * 1.05) / 2 + (1 - k) * 80
            for l in ls:
                lw = d.textlength(l, font=f)
                d.text(((W - lw) / 2, y), l, font=f, fill=WHITE + (int(255 * k),))
                y += int(s * 1.05)
            # flashing underline
            if int(t * 4) % 2 == 0:
                d.rectangle([W / 2 - 160, y + 40, W / 2 + 160, y + 52], fill=BRIGHT + (255,))
        elif t < self.t_facts:
            k = ease((t - self.t_head) / 0.4)
            f, s, ls = fit(d, c["headline"], HEAD, (110, 100, 90, 80), tw, 5, upper=True)
            y = 440 + (1 - k) * 60
            for l in ls:
                d.text((x - (1 - k) * 200, y), l, font=f, fill=WHITE + (int(255 * k),)); y += int(s * 1.06)
            y += 30
            if c.get("sub"):
                sf = font(BOLD, 40)
                for l in wrap(d, c["sub"], sf, tw):
                    d.text((x, y), l, font=sf, fill=BRIGHT + (int(255 * clamp((t - self.t_head - 0.4) / 0.4)),)); y += 54
        elif t < self.t_cta:
            # FACTS scene: headline small on top, facts slide in one by one
            f, s, ls = fit(d, c["headline"], HEAD, (66, 60, 54), tw, 3, upper=True)
            y = 420
            for l in ls: d.text((x, y), l, font=f, fill=WHITE); y += int(s * 1.06)
            y += 20; d.rectangle([x, y, x + 140, y + 8], fill=RED + (255,)); y += 50
            ff = font(REG, 44)
            for i, fact in enumerate(self.facts):
                st = self.t_facts + i * self.per_fact
                if t < st: break
                k = ease((t - st) / 0.35)
                fl = wrap(d, fact, ff, tw - 60)
                d.ellipse([x + (1 - k) * 300, y + 16, x + 24 + (1 - k) * 300, y + 40], fill=BRIGHT + (255,))
                for l in fl:
                    d.text((x + 56 + (1 - k) * 300, y), l, font=ff, fill=GREY + (int(255 * k),)); y += 60
                y += 34
        else:
            # CTA scene
            k = ease((t - self.t_cta) / 0.4)
            q = c.get("question") or "What do you think? Tell us in the comments"
            f, s, ls = fit(d, q, HEAD, (104, 94, 84, 76), tw, 4)
            y = 480
            for l in ls:
                lw = d.textlength(l, font=f)
                d.text(((W - lw) / 2, y + (1 - k) * 60), l, font=f, fill=WHITE + (int(255 * k),)); y += int(s * 1.08)
            y += 70
            bt = "COMMENT  •  SHARE  •  FOLLOW"
            bf = font(BOLD, 44); bw = d.textlength(bt, font=bf)
            sc = 1 + 0.04 * math.sin(t * 7)
            pad = 36 * sc
            d.rounded_rectangle([(W - bw) / 2 - pad, y - 18 * sc, (W + bw) / 2 + pad, y + 70 * sc], 18, fill=RED + (255,))
            d.text(((W - bw) / 2, y), bt, font=bf, fill=WHITE)
            y += 150
            sub = "Follow Awami Reporter for verified Kashmir news"
            sf = font(BOLD, 36)
            for l in wrap(d, sub, sf, tw):
                lw = d.textlength(l, font=sf); d.text(((W - lw) / 2, y), l, font=sf, fill=GREY + (255,)); y += 50
        self.chrome(d, t)
        return Image.alpha_composite(im, ov).convert("RGB")

def audio(path, dur):
    # Original synth bed: soft low pad + ticking "news clock" + rising swell. Generated, so no copyright issues.
    expr = ("0.10*sin(2*PI*110*t)*(0.6+0.4*sin(2*PI*0.25*t))"
            "+0.06*sin(2*PI*164.8*t)*(0.6+0.4*sin(2*PI*0.2*t+1))"
            "+0.05*sin(2*PI*220*t)*(0.5+0.5*sin(2*PI*0.5*t))"
            "+0.22*sin(2*PI*1760*t)*exp(-60*mod(t,0.5))"
            "+0.12*sin(2*PI*880*t)*exp(-40*mod(t+0.25,0.5))")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"aevalsrc='{expr}':s=44100:d={dur:.2f}",
                    "-af", f"afade=t=in:d=0.4,afade=t=out:st={dur-0.8:.2f}:d=0.8,volume=0.9",
                    "-c:a", "aac", "-b:a", "128k", path], check=True)

def make(c, out):
    r = Reel(c)
    n = int(r.dur * FPS)
    tmp = tempfile.mkdtemp()
    vid, aud = os.path.join(tmp, "v.mp4"), os.path.join(tmp, "a.m4a")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "21", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(r.frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    audio(aud, r.dur)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", aud, "-c:v", "copy", "-c:a", "copy",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    # cover frame (headline scene) for checking
    r.frame(r.t_head + 1.5).save(os.path.splitext(out)[0] + "-cover.jpg", quality=88)

if __name__ == "__main__":
    make(json.load(open(sys.argv[1])), sys.argv[2])
