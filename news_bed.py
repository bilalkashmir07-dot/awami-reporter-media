"""Original news-style background music for Awami Reporter Reels.

Everything is synthesised here with numpy, so it is free and copyright-free.
Style: driving 120 BPM news beat in D minor (kick, clap, hi-hats, pulsing bass,
wide synth chords, a pluck melody), with a whoosh + hit on every scene change.

    render(path_wav, dur, hits=[2.8, 6.0, ...])
"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
BPM = 120
BEAT = 60 / BPM

def _t(n):
    return np.arange(n) / SR

def _note(m):
    return 440.0 * 2 ** ((m - 69) / 12)

def _lp(x, fc, order=2):
    return sosfilt(butter(order, fc, "low", fs=SR, output="sos"), x)

def _hp(x, fc, order=2):
    return sosfilt(butter(order, fc, "high", fs=SR, output="sos"), x)

def _place(buf, snd, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(snd))
    buf[i:j] += snd[: j - i]

def _kick():
    t = _t(int(0.45 * SR))
    f = 45 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7) + 0.3 * np.exp(-t * 300) * np.random.randn(len(t)) * 0.3

def _clap(rng):
    t = _t(int(0.25 * SR))
    n = _hp(rng.standard_normal(len(t)), 900)
    env = np.exp(-t * 22)
    for d in (0.0, 0.011, 0.022):
        env = env + 0.5 * np.exp(-np.clip(t - d, 0, None) * 180) * (t >= d)
    return _lp(n, 6000) * env * 0.35

def _hat(rng, open_=False):
    t = _t(int((0.18 if open_ else 0.05) * SR))
    n = _hp(rng.standard_normal(len(t)), 7000)
    return n * np.exp(-t * (18 if open_ else 90)) * 0.18

def _saw(f, t, detune=(0.0,)):
    out = np.zeros_like(t)
    for d in detune:
        ff = f * (1 + d)
        out += 2 * ((t * ff) % 1.0) - 1
    return out / len(detune)

def _whoosh(rng, length=0.9):
    t = _t(int(length * SR))
    n = rng.standard_normal(len(t))
    x = np.zeros_like(n)
    # sweeping band: rising low-pass
    steps = 24
    seg = len(t) // steps
    for k in range(steps):
        fc = 300 + 9000 * (k / steps) ** 2
        s = slice(k * seg, (k + 1) * seg if k < steps - 1 else len(t))
        x[s] = _lp(n[s], fc)
    env = (t / length) ** 2.2
    return _hp(x, 200) * env * 0.35

def _impact(rng):
    t = _t(int(1.2 * SR))
    boom = np.sin(2 * np.pi * (38 + 60 * np.exp(-t * 9)) * t) * np.exp(-t * 3.2)
    crack = _hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 30) * 0.4
    return (boom * 0.8 + crack)

def render(path, dur, hits=()):
    rng = np.random.default_rng(11)
    n = int(dur * SR) + SR
    drums = np.zeros(n); bass = np.zeros(n); pads = np.zeros(n)
    lead = np.zeros(n); fx = np.zeros(n)

    # D minor: Dm - Bb - F - C (one chord per bar of 4 beats)
    prog = [(50, [62, 65, 69]), (46, [58, 62, 65]), (53, [60, 65, 69]), (48, [60, 64, 67])]
    melody = [74, 72, 69, 72, 74, 77, 76, 72]   # simple hook, 8ths on the off-beats
    bar = 4 * BEAT
    nbars = int(np.ceil(dur / bar)) + 1
    intro = 1.0  # sparse first second so the hook text lands

    kick, hat_c, hat_o = _kick(), _hat(rng), _hat(rng, True)
    for b in range(nbars):
        root, chord = prog[b % 4]
        t0 = b * bar
        # pads: wide detuned saws, filtered
        L = int(bar * SR)
        tt = _t(L)
        p = sum(_saw(_note(m), tt, (-0.006, 0.0, 0.007)) for m in chord) / 3
        env = np.minimum(1, tt / 0.08) * (0.85 + 0.15 * np.cos(2 * np.pi * tt / bar))
        _place(pads, _lp(p, 1800) * env * 0.22, t0)
        for beat in range(4):
            tb = t0 + beat * BEAT
            if tb >= intro:
                _place(drums, kick * 0.9, tb)
                if beat in (1, 3):
                    _place(drums, _clap(rng), tb)
            # hats on every 8th, open hat on the "and" of 4
            for e in range(2):
                th = tb + e * BEAT / 2
                if th >= intro * 0.5:
                    _place(drums, hat_o if (beat == 3 and e == 1) else hat_c, th)
            # pulsing 8th-note bass
            for e in range(2):
                tq = tb + e * BEAT / 2
                Lb = int(BEAT / 2 * SR * 0.9)
                tq_t = _t(Lb)
                s = _saw(_note(root - 12), tq_t, (0.0, 0.004))
                s = _lp(s, 420) * np.exp(-tq_t * 6) * 0.55
                _place(bass, s, tq)
            # pluck melody (from bar 2)
            if b >= 1:
                m = melody[(b * 4 + beat) % len(melody)]
                Lm = int(0.35 * SR)
                tm = _t(Lm)
                pl = (np.sin(2 * np.pi * _note(m) * tm) + 0.4 * np.sin(2 * np.pi * _note(m + 12) * tm))
                _place(lead, pl * np.exp(-tm * 9) * 0.16, tb + BEAT / 2)

    # sidechain "pump" on pads and bass from the kick
    tt = _t(n)
    phase = (tt % BEAT) / BEAT
    duck = 0.45 + 0.55 * np.minimum(1, phase / 0.35)
    duck[: int(intro * SR)] = 1.0
    pads *= duck; bass *= duck

    # opening riser + hit, then whoosh into every scene change
    _place(fx, _impact(rng) * 0.7, 0.02)
    for h in hits:
        if 0.9 < h < dur - 0.3:
            _place(fx, _whoosh(rng), h - 0.9)
            _place(fx, _impact(rng) * 0.45, h)

    mix = drums * 0.9 + bass + pads + lead + fx
    mix = mix[: int(dur * SR)]
    # fades + soft limiter
    fi, fo = int(0.05 * SR), int(0.9 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = np.tanh(mix * 1.4) / np.tanh(1.4)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.85
    # light stereo width: delay pads/lead slightly on the right
    d = int(0.012 * SR)
    right = np.concatenate([np.zeros(d), mix[:-d]]) * 0.5 + mix * 0.5
    stereo = np.stack([mix, right], axis=1)
    wavfile.write(path, SR, (stereo * 32767).astype(np.int16))

if __name__ == "__main__":
    import sys
    render(sys.argv[1], float(sys.argv[2]), [2.8, 6.0, 7.9, 9.8, 11.7, 14.0])
