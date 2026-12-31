"""The voices of the Chthon, made from nothing, and the sound banks the game reads.

    python chthon_sounds.py <folder for ChthonHive.xwb and ChthonHive.xsb> [folder for the .wav files]

No recordings: every sound is a model of a throat, of chitin, of bubbles or of something breaking.
"""
import os
import struct
import sys
import wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

SR = 32000
R = np.random.default_rng(1)
pi = np.pi


# -- pieces --------------------------------------------------------------------------

def t_(d): return np.arange(int(d * SR)) / SR
def noise(n): return R.standard_normal(n)


def band(x, lo=None, hi=None, order=2):
    if lo and hi:
        s = butter(order, [lo, min(hi, SR * .48)], 'band', fs=SR, output='sos')
    elif lo:
        s = butter(order, lo, 'high', fs=SR, output='sos')
    else:
        s = butter(order, min(hi, SR * .48), 'low', fs=SR, output='sos')
    return sosfilt(s, x)


def curve(n, *pts):
    """A smooth line through (when 0-1, value)."""
    x, y = zip(*pts)
    c = np.interp(np.linspace(0, 1, n), x, y)
    w = max(3, n // 60) | 1
    return np.convolve(np.pad(c, w // 2, 'edge'), np.ones(w) / w, 'valid')


def env(n, a=.02, r=.3, hold=1.0):
    """Quick start, held, and a fall over the last `r` of it."""
    x = np.linspace(0, 1, n)
    return np.clip(x / max(a, 1e-4), 0, 1) ** .7 * np.where(x < 1 - r, 1, np.clip((1 - x) / r, 0, 1) ** 1.6) * hold


def norm(x, k=1.0):
    return x / (np.max(np.abs(x)) + 1e-9) * k


def mix(*parts):
    """(sound, when in seconds, level) laid on top of each other."""
    n = max(int(at * SR) + len(s) for s, at, _ in parts)
    out = np.zeros(n)
    for s, at, k in parts:
        i = int(at * SR)
        out[i:i + len(s)] += s * k
    return out


def throat(src, formants, tilt=-3.0, size=512):
    """Filters a source through resonances that move: (freq curve, width, level)."""
    hop = size // 4
    w = np.hanning(size)
    x = np.pad(src, size)
    f = np.fft.rfftfreq(size, 1 / SR)
    out = np.zeros(len(x) + size)
    k = max(1, (len(x) - size) // hop)
    for i in range(k + 1):
        a = i * hop
        seg = x[a:a + size]
        if len(seg) < size:
            break
        u = min(1, max(0, (a - size / 2) / max(1, len(src))))
        g = np.full(len(f), .015)
        for fr, bw, lv in formants:
            c = np.interp(u, np.linspace(0, 1, len(fr)), fr) if np.ndim(fr) else fr
            g = g + lv / np.sqrt(1 + ((f - c) / (bw / 2)) ** 2) ** 1.6
        g = g * (np.maximum(f, 80) / 400.) ** (tilt / 6.02)
        out[a:a + size] += np.fft.irfft(np.fft.rfft(seg * w) * g, size) * w
    return out[size:size + len(src)]


def cords(f0, rough=.4, breath=.2, sub=.4, wild=.03):
    """Vocal folds of something big or angry: they beat unevenly, double their period and leak air."""
    n = len(f0)
    slow = band(noise(n), hi=30)
    fast = band(noise(n), 40, 160)
    thin = min(1.0, 170 / np.mean(f0)) ** .6                 # small throats scream cleaner than big ones roar
    f = f0 * (1 + wild * norm(slow) + rough * .10 * thin * norm(fast))
    ph = np.cumsum(f) / SR
    p = ph % 1
    pulse = np.where(p < .62, np.sin(pi * p / .62) ** 2, 0)
    pulse = np.diff(pulse, prepend=0) * SR / np.maximum(f, 30) * .12
    beat = np.floor(ph).astype(int)
    pulse *= 1 - sub * (beat % 2) * .8                      # every other beat weaker
    pulse *= 1 + rough * .8 * thin * np.clip(R.standard_normal(beat.max() + 2), -1.2, 1.2)[beat]
    air = noise(n) * (.35 + .65 * (p < .5)) * breath * (.30 + .5 * thin)
    return pulse + air


def cry(d, f0, formants, rough=.4, breath=.2, sub=.4, wild=.03, drive=2.0, a=.03, r=.35, tilt=-3.0):
    n = int(d * SR)
    x = cords(curve(n, *f0), rough, breath, sub, wild)
    fs = [(np.array([v for _, v in curve_pts(fr)]) if isinstance(fr, list) else fr, bw, lv) for fr, bw, lv in formants]
    y = norm(throat(x, fs, tilt)) * env(n, a, r)
    return norm(np.tanh(y * drive))


def curve_pts(pts):
    x = np.linspace(0, 1, 32)
    return list(zip(x, np.interp(x, [p[0] for p in pts], [p[1] for p in pts])))


def chitter(d, rate, tone=(2600, 4200), decay=.004, jitter=.25, a=.05, r=.2):
    """Plates and mandibles rattling: clicks that ring."""
    n = int(d * SR)
    out = np.zeros(n + SR // 3)
    rt = curve(n, *rate) if isinstance(rate, (list, tuple)) else np.full(n, float(rate))
    t = 0.0
    while t < d:
        i = int(t * SR)
        m = int(decay * 8 * SR)
        q = np.arange(m) / SR
        s = np.zeros(m)
        for f in tone:
            s += np.sin(2 * pi * f * R.uniform(.9, 1.1) * q + R.uniform(0, 6)) * np.exp(-q / (decay * R.uniform(.7, 1.3)))
        s[:12] += noise(12) * .8
        out[i:i + m] += s * R.uniform(.45, 1)
        t += (1 + jitter * R.uniform(-1, 1)) / rt[min(i, n - 1)]
    return norm(out[:n] * env(n, a, r))


def bubbles(d, many=40, lo=250, hi=1100, a=.02, r=.4):
    """Something wet: each bubble rises in pitch as it closes."""
    n = int(d * SR)
    out = np.zeros(n + SR // 4)
    for _ in range(int(many * d)):
        i = int(R.uniform(0, d) * SR)
        f = np.exp(R.uniform(np.log(lo), np.log(hi)))
        m = int(min(.16, 14 / f) * SR)
        q = np.arange(m) / SR
        s = np.sin(2 * pi * (f * q + f * 2.2 * q * q)) * np.exp(-q * f * .13)
        out[i:i + m] += s * R.uniform(.3, 1) * (400 / f) ** .3
    return norm(out[:n] * env(n, a, r))


def crunch(d, many=60, lo=300, hi=2600, a=.005, r=.6):
    """Shell or metal giving way: many small breaks."""
    n = int(d * SR)
    out = np.zeros(n + SR // 8)
    for _ in range(int(many * d) + 3):
        i = int(R.beta(1.1, 2.0) * d * SR)
        m = int(R.uniform(.004, .03) * SR)
        c = np.exp(R.uniform(np.log(lo), np.log(hi)))
        s = band(noise(m + 64), c * .7, c * 1.5)[:m] * np.exp(-np.arange(m) / m * 4)
        out[i:i + m] += norm(s) * R.uniform(.2, 1)
    return norm(np.tanh(norm(out[:n]) * 2.2) * env(n, a, r))


def whoosh(d, pts, q=.5, a=.3, r=.5):
    n = int(d * SR)
    x = noise(n)
    return norm(throat(x, [(np.array([v for _, v in curve_pts(pts)]), 900 * q, 1), (np.array([v * 1.9 for _, v in curve_pts(pts)]), 1400 * q, .4)], -1) * env(n, a, r))


def thump(d, f1, f2, k=9, click=.3):
    q = t_(d)
    f = f2 + (f1 - f2) * np.exp(-q * 22)
    x = np.sin(2 * pi * np.cumsum(f) / SR) * np.exp(-q * k)
    x[:300] += noise(300) * np.linspace(click, 0, 300)
    return norm(np.tanh(x * 2))


def sizzle(d, lo=1800, hi=9000, a=.02, r=.7):
    n = int(d * SR)
    g = np.abs(band(noise(n), hi=45)) * 9 + .25
    return norm(band(noise(n), lo, hi) * g * env(n, a, r))


def cave(x, wet=.16, d=.55, dark=2600):
    n = int(d * SR)
    ir = band(noise(n), 120, dark) * np.exp(-np.arange(n) / SR * 6.9 / d)
    ir[:int(.012 * SR)] = 0
    y = np.concatenate([x, np.zeros(n)])
    w = fftconvolve(y, ir)[:len(y)]
    return y + norm(w) * wet * np.max(np.abs(x))


def slower(x, k):
    """The same thing from a body k times bigger."""
    return resample_poly(x, int(round(k * 100)), 100)


# -- the cast ------------------------------------------------------------------------

def v(a, b=None):
    """A little of everything different on every take."""
    return R.uniform(a * .9, a * 1.1) if b is None else R.uniform(a, b)


def skitter_bite():
    return mix((chitter(.10, 90, (3100, 5200), .003), 0, .5), (crunch(.13, 130, 900, 5200), .05, .9), (cry(.16, [(0, v(720)), (1, 430)], [(1900, 500, 1), (3400, 700, .8)], .8, .5, .5, .06, 3), .02, .45))


def skitter_call():
    p = v(900)
    return mix((chitter(.42, [(0, 26), (.6, 60), (1, 38)], (2900, 4700), .004), 0, .7), (cry(.34, [(0, p), (.35, p * 1.75), (1, p * .9)], [([(0, 1700), (.4, 2600), (1, 1500)], 420, 1), (4100, 800, .7)], .7, .35, .5, .07, 3), .06, .75))


def skitter_death():
    p = v(1150)
    return mix((cry(.62, [(0, p * .8), (.12, p * 1.5), (.45, p), (1, p * .35)], [([(0, 2400), (.2, 3000), (1, 1100)], 420, 1), ([(0, 4500), (1, 2600)], 700, .7)], .8, .4, .6, .10, 4, .01, .5), 0, .9),
               (crunch(.35, 90, 500, 4200), .05, .6), (bubbles(.5, 60, 350, 1500), .12, .35))


def slagtail_spit():
    return mix((cry(.20, [(0, 260), (.5, v(620)), (1, 300)], [([(0, 700), (1, 1800)], 380, 1), (2900, 700, .5)], .7, .6, .5, .05, 3, .05, .5), 0, .55), (thump(.24, v(420), 110, 14, .5), .10, .85),
               (whoosh(.34, [(0, 2600), (1, 700)], .7, .05, .7), .10, .5), (bubbles(.28, 90, 300, 1200), .10, .45))


def slag_hit():
    return mix((thump(.35, v(300), 60, 11, .5), 0, .9), (bubbles(.6, 110, 220, 1300, .01, .6), .02, .6), (sizzle(.75, 1500, 8000), .02, .45))


def borer_devour():
    d = .95
    g = cry(d, [(0, 120), (.5, v(150)), (1, 105)], [([(0, 420), (.3, 700), (.6, 420), (1, 650)], 200, 1), (1500, 500, .5)], 1, .5, .7, .05, 4, .05, .25)
    return mix((g, 0, .6), (crunch(d, 75, 250, 3000, .01, .3), 0, 1), (chitter(d, 34, (1500, 2700), .006), 0, .35), (bubbles(d, 40, 200, 800), .05, .3))


def hatch():
    p = v(800)
    return mix((bubbles(.55, 120, 180, 1000, .01, .4), 0, .8), (crunch(.4, 60, 300, 2200), .04, .55), (thump(.3, 240, 70, 12, .2), .05, .5),
               (cry(.45, [(0, p * .6), (.4, p * 1.8), (1, p)], [([(0, 1200), (.5, 2700), (1, 1800)], 420, 1), (4200, 800, .6)], .8, .4, .5, .08, 3), .34, .75))


def borer_death():
    p = v(300)
    return mix((cry(.95, [(0, p), (.2, p * 1.8), (1, p * .4)], [([(0, 900), (.2, 1500), (1, 500)], 300, 1), (2600, 700, .6)], .9, .4, .7, .07, 4, .02, .5), 0, .9), (crunch(.6, 70, 300, 2600), .08, .55), (bubbles(.8, 80, 200, 900), .15, .45))


def lurcher_snarl(d=.55, k=1.0):
    p = v(170) * k
    return mix((cry(d, [(0, p * .8), (.25, p * 1.9), (.6, p * 1.4), (1, p * .8)], [([(0, 600), (.3, 1250), (1, 700)], 260, 1), ([(0, 1700), (.3, 2500), (1, 1700)], 420, .8), (3700, 800, .5)], 1.0, .45, .7, .06, 4.5, .03, .35), 0, 1),
               (chitter(d, 48, (2200, 3600), .004), 0, .18))


def lurcher_bite():
    return mix((lurcher_snarl(.30, 1.25), 0, .8), (crunch(.14, 150, 700, 4200), .10, .9), (thump(.12, 260, 90, 24, .5), .11, .5))


def lurcher_quill():
    return mix((whoosh(.16, [(0, v(5200)), (1, 2400)], .5, .03, .6), 0, .8), (chitter(.05, 200, (3900, 5600), .003, .3, .01, .3), 0, .7), (thump(.08, 520, 200, 40, .3), 0, .35))


def lurcher_death():
    p = v(330)
    return mix((cry(.85, [(0, p), (.10, p * 2.5), (.35, p * 1.8), (1, p * .55)], [([(0, 900), (.15, 1700), (1, 700)], 260, 1), ([(0, 2700), (1, 1900)], 420, .8)], .8, .35, .6, .07, 4, .01, .5), 0, 1), (crunch(.35, 60, 300, 2600), .22, .4))


def ramback_bellow(d=1.15, k=1.0):
    p = v(62) * k
    lo = cry(d, [(0, p * .8), (.3, p * 1.6), (.7, p * 1.4), (1, p * .8)], [([(0, 260), (.35, 520), (1, 300)], 150, 1), ([(0, 800), (.35, 1200), (1, 800)], 260, .8), (2300, 600, .4)], 1, .35, .8, .05, 5, .08, .35)
    return mix((lo, 0, 1), (cry(d * .9, [(0, p * 2), (.35, p * 3.4), (1, p * 1.9)], [([(0, 600), (.4, 1000), (1, 600)], 240, 1)], 1, .5, .6, .06, 4, .1, .4), .04, .4))


def ramback_gore():
    return mix((thump(.42, v(180), 42, 9, .6), 0, 1), (crunch(.45, 90, 180, 2400), .01, .85), (ramback_bellow(.5, 1.5), .0, .45))


def ramback_vent():
    return mix((thump(.26, v(340), 80, 15, .7), 0, 1), (whoosh(.30, [(0, 1500), (1, 420)], .6, .03, .7), .01, .55), (sizzle(.3, 1200, 6000), .02, .2))


def ramback_death():
    return mix((slower(ramback_bellow(1.25, 1.25), 1.12), 0, .95), (thump(.6, 120, 34, 7, .3), .85, .9), (crunch(.8, 55, 160, 1800), .8, .6), (bubbles(.7, 60, 160, 700), .9, .3))


def tick_croak():
    p = v(75)
    c = lambda q: cry(.24, [(0, p * q), (.5, p * 1.5 * q), (1, p * q)], [([(0, 380), (.5, 760), (1, 420)], 170, 1), (1700, 420, .6)], .7, .25, .9, .03, 4, .08, .35)
    return mix((c(1), 0, 1), (c(1.12), .26, .9), (bubbles(.6, 40, 160, 600), 0, .35))


def tick_fuse():
    n = .62
    return mix((sizzle(n, 1400, 9000, .5, .08), 0, .7), (cry(n, [(0, 130), (1, v(520))], [([(0, 500), (1, 1700)], 260, 1), (2800, 600, .6)], .9, .5, .8, .05, 4, .2, .06), 0, .8), (bubbles(n, 110, 220, 1200, .4, .05), 0, .5))


def tick_burst():
    boom = np.tanh(band(noise(int(1.3 * SR)), hi=520) * np.exp(-t_(1.3) * 4.6) * 9)
    return mix((thump(.9, v(150), 30, 5.0, .9), 0, 1), (norm(boom), 0, .8), (bubbles(.9, 130, 160, 1100, .01, .6), .06, .55), (sizzle(1.2, 1300, 8000, .01, .8), .03, .4), (crunch(.5, 70, 250, 2800), .02, .4))


def shepherd_song(d=1.5, up=1.0):
    n = int(d * SR)
    out = np.zeros(n)
    for f, k in ((v(196), 1), (294, .7), (392 * 1.004, .5), (588, .25)):
        g = curve(n, (0, f * up * .82), (.35, f * up), (.75, f * up * 1.06), (1, f * up * .9))
        out += np.sin(2 * pi * np.cumsum(g * (1 + .006 * np.sin(2 * pi * 5.2 * np.arange(n) / SR))) / SR) * k * (1 + .35 * np.sin(2 * pi * v(6.5) * np.arange(n) / SR + f))
    a = norm(np.tanh(out * .7) * env(n, .25, .5))
    return mix((a, 0, .85), (throat(cords(curve(n, (0, 98), (.4, 124), (1, 92)) * up, .3, .5, .5), [(620, 160, 1), (1450, 260, .7), (2700, 420, .5)], -2) * 0 + norm(whoosh(d, [(0, 900), (.4, 1700), (1, 800)], .35, .3, .5)), 0, .22))


def shepherd_mend():
    return mix((shepherd_song(.9, 1.5), 0, .8), (bubbles(.7, 50, 700, 2400, .1, .5), .08, .45))


def shepherd_death():
    n = int(1.1 * SR)
    f = curve(n, (0, 520), (.2, 760), (1, 90))
    x = np.sin(2 * pi * np.cumsum(f) / SR + 2.2 * np.sin(2 * pi * np.cumsum(f * 1.41) / SR)) * env(n, .01, .5)
    return mix((norm(np.tanh(x * 1.6)), 0, .8), (bubbles(1.0, 80, 220, 1300), .1, .55), (crunch(.4, 50, 700, 4200), .15, .4))


def veilcap_moan():
    p = v(84)
    return mix((cry(1.2, [(0, p), (.4, p * 1.35), (1, p * .82)], [([(0, 300), (.45, 480), (1, 280)], 120, 1), ([(0, 820), (.45, 1050), (1, 760)], 200, .5)], .35, .5, .5, .03, 2.2, .2, .5, -5), 0, 1), (whoosh(1.1, [(0, 700), (.5, 1500), (1, 600)], .5, .35, .5), .1, .28))


def veilcap_puff():
    return mix((whoosh(.75, [(0, 1900), (1, 500)], .9, .04, .8), 0, .9), (thump(.2, 210, 80, 16, .1), 0, .55), (bubbles(.4, 40, 400, 1500), .04, .25))


def veilcap_death():
    return mix((slower(veilcap_moan(), 1.0) , 0, .8), (veilcap_puff(), .55, .8), (crunch(.5, 50, 220, 1700), .5, .5))


def mantle_shriek(d=.95, k=1.0):
    p = v(430) * k
    return mix((cry(d, [(0, p * .7), (.15, p * 2.2), (.55, p * 1.9), (1, p * .8)], [([(0, 1100), (.2, 2100), (1, 1200)], 300, 1), ([(0, 2800), (.2, 3700), (1, 2600)], 480, .9), (5200, 900, .5)], 1, .45, .7, .09, 5, .02, .4), 0, .9),
               (cry(d, [(0, p * .22), (.2, p * .4), (1, p * .2)], [(700, 240, 1), (1500, 380, .7)], 1, .3, .8, .05, 4, .03, .4), 0, .5), (chitter(d * .8, [(0, 60), (1, 24)], (2300, 3900), .004), .1, .25))


def mantle_slash():
    return mix((whoosh(.24, [(0, 900), (.5, v(4200)), (1, 1500)], .45, .3, .4), 0, .8), (whoosh(.22, [(0, 1100), (.5, 4800), (1, 1700)], .45, .3, .4), .10, .7), (crunch(.22, 120, 500, 4600), .16, .85), (thump(.18, 230, 70, 18, .4), .16, .55))


def burrow():
    n = int(1.0 * SR)
    r = band(noise(n), 50, 380) * (.4 + np.abs(band(noise(n), hi=22)) * 8)
    return mix((norm(np.tanh(norm(r) * 2) * env(n, .1, .4)), 0, .9), (crunch(.9, 70, 160, 1500, .05, .3), 0, .7), (chitter(.7, 40, (1900, 3000), .005), .1, .2))


def emerge():
    return mix((burrow()[:int(.55 * SR)] * env(int(.55 * SR), .02, .4), 0, .8), (thump(.4, 190, 46, 9, .7), .06, .8), (mantle_shriek(.8, 1.15), .12, .9))


def kiln_rattle():
    p = v(54)
    return mix((chitter(1.0, [(0, 12), (.5, 30), (1, 14)], (900, 1700, 2700), .010), 0, .8), (cry(.95, [(0, p), (.5, p * 1.4), (1, p)], [(260, 110, 1), (720, 180, .6)], .9, .25, .9, .04, 4, .15, .4, -4), 0, .7))


def kiln_launch():
    return mix((thump(.55, v(210), 38, 7.5, .8), 0, 1), (whoosh(.6, [(0, 600), (.25, 1700), (1, 350)], .7, .04, .7), .01, .55), (sizzle(.5, 900, 5000), .03, .22))


def kiln_hit():
    boom = np.tanh(band(noise(int(1.5 * SR)), hi=420) * np.exp(-t_(1.5) * 4.0) * 9)
    return mix((thump(1.0, v(120), 28, 4.6, .8), 0, 1), (norm(boom), 0, .8), (crunch(.7, 60, 200, 2400), .02, .5), (bubbles(.8, 60, 180, 900), .1, .35))


def kiln_death():
    return mix((slower(kiln_rattle(), .9), 0, .8), (cry(1.2, [(0, 180), (.2, 320), (1, 48)], [([(0, 700), (1, 300)], 220, 1), (1700, 420, .6)], .9, .4, .8, .06, 4.5, .02, .5), .05, .8), (thump(.8, 110, 30, 5, .4), .9, .9), (crunch(.8, 60, 160, 2200), .85, .6))


def basilisk_hiss(d=1.35, k=1.0):
    p = v(96) * k
    return mix((throat(noise(int(d * SR)), [([(0, 1800), (.4, 3300), (1, 2000)][0][1], 900, .5), (4600, 1500, 1)], 0) * 0 + sizzle(d, 2200, 9500, .12, .5), 0, .5),
               (cry(d, [(0, p * .8), (.3, p * 2.0), (.65, p * 1.6), (1, p * .7)], [([(0, 420), (.35, 900), (1, 480)], 190, 1), ([(0, 1300), (.35, 2000), (1, 1300)], 330, .8), (3100, 700, .5)], 1, .55, .8, .06, 5, .06, .4), .02, .95))


def basilisk_spit():
    return mix((cry(.30, [(0, 110), (.4, v(330)), (1, 130)], [([(0, 500), (.5, 1500), (1, 700)], 260, 1), (2600, 600, .6)], .9, .7, .7, .06, 4, .04, .5), 0, .75), (whoosh(.42, [(0, 3300), (1, 800)], .8, .03, .7), .06, .6), (bubbles(.4, 120, 240, 1300), .05, .6), (thump(.25, 260, 70, 13, .3), .05, .6))


def acid_hit():
    return mix((sizzle(1.3, 1700, 10000, .01, .8), 0, .75), (bubbles(1.1, 130, 260, 1700, .01, .6), 0, .75), (thump(.25, v(240), 70, 14, .3), 0, .6))


def basilisk_death():
    return mix((slower(basilisk_hiss(1.4, 1.1), 1.08), 0, .95), (thump(.7, 110, 32, 6, .3), 1.05, .9), (crunch(.7, 55, 170, 2000), 1.0, .55), (bubbles(1.0, 70, 180, 900), .9, .4))


def warden_roar(d=2.6):
    p = v(38)
    a = cry(d, [(0, p * .7), (.2, p * 2.1), (.6, p * 1.8), (1, p * .7)], [([(0, 190), (.3, 430), (1, 210)], 120, 1), ([(0, 620), (.3, 1050), (1, 640)], 220, .9), (2100, 500, .5)], 1.1, .4, .9, .06, 6, .05, .35)
    b = cry(d * .92, [(0, p * 3), (.25, p * 7.5), (.6, p * 6.6), (1, p * 2.6)], [([(0, 800), (.3, 1500), (1, 800)], 260, 1), ([(0, 2200), (.3, 3100), (1, 2100)], 420, .7)], 1.1, .5, .7, .08, 5, .06, .4)
    return mix((a, 0, 1), (b, .05, .5), (thump(1.2, 70, 24, 2.6, .1), .1, .5), (chitter(d * .7, [(0, 10), (1, 28)], (900, 1600), .010), .5, .16))


def warden_strike():
    n = int(.55 * SR)
    f = curve(n, (0, 60), (.5, 150), (1, 90))
    drill = np.tanh(np.sin(2 * pi * np.cumsum(f) / SR) * 3 + band(noise(n), 500, 4200) * 1.2) * env(n, .1, .4)
    return mix((norm(drill), 0, .6), (crunch(.7, 90, 160, 2600), .16, .9), (thump(.7, v(130), 30, 6, .8), .16, 1))


def warden_step():
    return mix((thump(.5, v(95), 32, 9, .4), 0, 1), (crunch(.25, 60, 150, 1300), .01, .45))


def warden_beam():
    return mix((cry(.7, [(0, 70), (.3, v(210)), (1, 80)], [([(0, 500), (.4, 1100), (1, 500)], 260, 1), (2400, 600, .6)], 1, .5, .8, .06, 5, .05, .4), 0, .6), (thump(.7, 170, 34, 6, .8), .03, 1), (sizzle(.8, 900, 7000, .02, .6), .03, .45))


def warden_death():
    return mix((slower(warden_roar(2.6), 1.15), 0, .95), (kiln_hit(), 1.9, .8), (kiln_hit(), 2.6, .9), (crunch(1.4, 60, 120, 2200), 2.2, .6))


def spine_heavy():
    """The great thorn: a bow the size of a tree."""
    return mix((thump(.42, v(210), 46, 9, .8), 0, 1.0), (thump(.10, v(900), 260, 30, .9), 0, .7), (whoosh(.34, [(0, v(3000)), (.3, 1500), (1, 500)], .45, .01, .8), .01, .8), (crunch(.14, 110, 400, 3200), 0, .65), (cry(.22, [(0, 95), (1, 60)], [([(0, 420), (1, 240)], 160, 1), (1100, 300, .4)], .8, .4, .7, .05, 3.4, .01, .7), .02, .45))


def lance_hit():
    return mix((thump(.34, v(170), 42, 11, .9), 0, 1.0), (crunch(.26, 170, 350, 3600), 0, .9), (crunch(.40, 60, 180, 1200), .05, .6), (sizzle(.25, 900, 4200), .02, .25))


def broodmother_call(d=2.1):
    p = v(41)
    return mix((cry(d, [(0, p * .9), (.35, p * 1.9), (.7, p * 1.5), (1, p * .8)], [([(0, 240), (.4, 620), (1, 260)], 150, 1), ([(0, 900), (.4, 1500), (1, 800)], 300, .5)], .9, .6, .9, .06, 3.8, .10, .4, -5), 0, 1.0), (bubbles(d * .8, 160, 120, 700, .1, .5), .15, .55), (chitter(d * .6, 26), .5, .30))


def broodmother_death():
    return mix((broodmother_call(2.8), 0, .9), (bubbles(2.4, 420, 90, 900, .05, .8), .5, .8), (thump(1.0, 110, 26, 4, .2), 1.5, 1.0), (crunch(1.4, 260, 150, 1800), 1.4, .7))


def droner_call(d=1.1):
    p = v(74)
    return mix((cry(d, [(0, p), (.3, p * 1.25), (1, p * .75)], [(420, 170, 1), (980, 260, .5)], .6, .5, .6, .03, 3.0, .08, .4, -4), 0, 1.0), (drone(d), 0, .5))


def drone(d):
    """Hundreds of wings."""
    t = t_(d)
    x = sum(np.sign(np.sin(2 * np.pi * (f * t + .6 * np.sin(2 * np.pi * w * t + q)))) for f, w, q in ((R.uniform(170, 330), R.uniform(1.5, 6), R.uniform(0, 6)) for _ in range(14)))
    return norm(band(x, 260, 5200) * (.7 + .3 * np.sin(2 * np.pi * 3.1 * t)))


def droner_swarm():
    x = drone(.85)
    return mix((x * env(len(x), .04, .6), 0, 1.0), (whoosh(.5, [(0, 700), (.4, 2600), (1, 900)], .5, .1, .6), 0, .6), (thump(.12, 240, 90, 20, .3), 0, .4))


def droner_death():
    x = drone(1.0)
    return mix((droner_call(.8), 0, .9), (x * env(len(x), .02, .9), .15, .7), (crunch(.4, 90, 260, 2000), .45, .8))


def drone_loop():
    x = drone(2.0)
    k = int(.25 * SR)
    f = np.linspace(0, 1, k)
    x[:k] = x[:k] * f + x[-k:] * (1 - f)
    return x[:-k]


def plague_shot():
    return mix((thump(.24, v(260), 60, 13, .5), 0, .9), (whoosh(.32, [(0, 500), (.2, v(1800)), (1, 600)], .5, .02, .7), 0, .8), (bubbles(.35, 60, 220, 1300, .01, .7), .03, .7))


def cocoon():
    return mix((bubbles(1.6, 240, 110, 800, .2, .4), 0, .8), (cry(1.4, [(0, 60), (.5, 105), (1, 48)], [([(0, 700), (1, 240)], 170, 1), (1300, 300, .4)], .8, .6, .7, .05, 3.2, .1, .5, -5), 0, .8), (crunch(.9, 160, 260, 2400), .5, .55), (thump(.5, 120, 34, 7, .2), 1.05, .9))


def swatter_lash():
    return mix((whoosh(.28, [(0, 600), (.5, v(3400)), (1, 1200)], .4, .15, .4), 0, 1.0), (crunch(.10, 120, 900, 5200), .17, .9), (thump(.12, v(420), 140, 24, .7), .17, .7))


def swarm_loop():
    """Feet and plates of one that walks; it loops."""
    d = 1.6
    x = mix((chitter(d, 21, (2100, 3500), .005, .35, .001, .001), 0, .8), (chitter(d, 9, (900, 1500), .008, .4, .001, .001), 0, .5), (crunch(d, 9, 500, 2200, .001, .001), 0, .35))
    return seam(x[:int(d * SR)])


def heavy_loop():
    d = 1.6
    x = mix((chitter(d, 7, (420, 800), .016, .3, .001, .001), 0, .7), (crunch(d, 10, 160, 1300, .001, .001), 0, .5))
    for k in range(5):
        x = mix((x, 0, 1), (thump(.25, 100, 40, 16, .2), k * d / 5, .5))
    return seam(x[:int(d * SR)])


def float_loop():
    n = int(2.0 * SR)
    q = np.arange(n) / SR
    x = sum(np.sin(2 * pi * f * q + k) * a * (1 + .4 * np.sin(2 * pi * m * q)) for k, (f, a, m) in enumerate(((98, 1, 1.5), (147, .6, 2), (196.5, .45, .5), (294, .2, 2.5))))
    return seam(norm(x) * .8 + norm(whoosh(2.0, [(0, 700), (.5, 1000), (1, 700)], .4, .001, .001)) * .25)


def seam(x, k=.12):
    """Folds the end over the start, so that a loop has no click."""
    m = int(k * SR)
    w = np.linspace(0, 1, m)
    y = x[:-m].copy()
    y[:m] = y[:m] * np.sqrt(w) + x[-m:] * np.sqrt(1 - w)
    return y


def hive_warning():
    """The whole hive at once: for the alarms."""
    parts = [(skitter_call(), R.uniform(.1, 1.7), .35) for _ in range(12)] + [(mantle_shriek(1.1, .8), .9, .4), (ramback_bellow(1.8, .8), .2, .7), (warden_roar(2.4), .3, .6)]
    return mix(*parts)


# -- the playable faction -------------------------------------------------------------

def regent_cry(d=1.5, k=1.0):
    """Two throats at once: an old one below, and one that sings above it."""
    p = v(118) * k
    low = cry(d, [(0, p * .7), (.2, p * 1.6), (.65, p * 1.5), (1, p * .7)], [([(0, 380), (.3, 820), (1, 420)], 190, 1), ([(0, 1200), (.3, 1900), (1, 1200)], 320, .8), (3000, 700, .4)], .9, .4, .8, .05, 4, .05, .4)
    high = cry(d * .9, [(0, p * 3.2), (.25, p * 6.2), (.6, p * 5.6), (.8, p * 6.4), (1, p * 3)], [([(0, 1300), (.3, 2300), (1, 1400)], 260, 1), ([(0, 2900), (.3, 3900), (1, 2800)], 420, .7)], .45, .3, .35, .05, 3, .08, .45)
    return mix((low, 0, .85), (high, .06, .6), (chitter(d * .7, [(0, 14), (.5, 44), (1, 18)], (1900, 3100), .005), .2, .18))


def regent_call():
    return regent_cry(.75, v(1.05))


def regent_death():
    return mix((slower(regent_cry(1.7, 1.1), 1.12), 0, .95), (crunch(.9, 60, 200, 2600), .9, .6), (thump(.9, 100, 28, 4.5, .4), 1.2, .9), (bubbles(1.4, 80, 180, 900), 1.0, .45))


def regent_slash():
    return mix((whoosh(.30, [(0, 700), (.5, v(3400)), (1, 1200)], .5, .3, .4), 0, .9), (whoosh(.26, [(0, 900), (.5, 4100), (1, 1500)], .45, .3, .4), .14, .75), (crunch(.24, 110, 450, 4200), .18, .8), (thump(.22, 190, 60, 15, .4), .18, .65))


def mote_call():
    p = v(1500)
    a = cry(.13, [(0, p), (.5, p * 1.6), (1, p * 1.2)], [(2600, 500, 1), (4600, 900, .6)], .25, .25, .1, .05, 2, .05, .4)
    return mix((a, 0, .7), (slower(a, .92), .16, .6), (chitter(.3, 50, (3600, 5400), .003), .02, .3))


def mote_death():
    p = v(1700)
    return mix((cry(.34, [(0, p), (.15, p * 1.5), (1, p * .4)], [([(0, 2800), (1, 1400)], 500, 1), (4800, 900, .5)], .7, .4, .4, .09, 3, .01, .5), 0, .8), (bubbles(.3, 90, 500, 1900), .05, .5), (crunch(.18, 90, 900, 5000), .02, .4))


def mote_drop():
    return mix((bubbles(.16, 160, 500, 1600, .01, .5), 0, .8), (thump(.07, 620, 260, 40, .2), 0, .4))


def vaulter_call():
    p = v(520)
    return mix((crunch(.10, 140, 700, 4200), 0, .5), (cry(.34, [(0, p * .8), (.3, p * 1.7), (1, p * .7)], [([(0, 1200), (.3, 2200), (1, 1100)], 360, 1), (3600, 800, .6)], .9, .4, .6, .07, 3.6), .05, .8), (crunch(.10, 150, 700, 4400), .36, .55))


def vaulter_leap():
    return mix((thump(.20, v(300), 70, 16, .5), 0, .8), (whoosh(.42, [(0, 700), (.35, 3000), (1, 900)], .7, .08, .6), .01, .75), (cry(.26, [(0, 420), (.5, v(980)), (1, 700)], [(1900, 500, 1), (3600, 800, .6)], .8, .5, .5, .07, 3), .03, .5))


def vaulter_bite():
    return mix((thump(.10, 420, 120, 26, .7), 0, .7), (crunch(.22, 170, 900, 6000), 0, 1), (chitter(.18, 80, (3100, 5200), .004), .05, .4))


def vaulter_death():
    p = v(640)
    return mix((cry(.62, [(0, p), (.15, p * 1.7), (1, p * .35)], [([(0, 1700), (.2, 2500), (1, 800)], 380, 1), (3900, 800, .6)], .9, .4, .7, .09, 4, .01, .5), 0, .9), (crunch(.4, 80, 400, 3600), .08, .6), (bubbles(.5, 70, 300, 1300), .12, .4))


def plant():
    """A seed pushed into the ground."""
    return mix((crunch(.45, 60, 180, 1400, .05, .5), 0, .6), (bubbles(.4, 90, 200, 900), .10, .7), (thump(.28, v(210), 60, 13, .3), .22, .8))


def rooted():
    """A building that is ready: roots that hold, and a breath."""
    p = v(70)
    return mix((burrow()[:int(.8 * SR)] * env(int(.8 * SR), .1, .4), 0, .55), (cry(1.0, [(0, p), (.5, p * 1.5), (1, p)], [([(0, 300), (.5, 620), (1, 340)], 180, 1), (1300, 420, .4)], .5, .7, .5, .04, 2.4, .25, .45, -4), .15, .8), (bubbles(.7, 60, 200, 900), .2, .35))


def grow():
    p = v(150)
    return mix((crunch(.8, 45, 160, 1500, .1, .4), 0, .7), (cry(.8, [(0, p * .7), (1, p * 1.9)], [([(0, 420), (1, 1500)], 260, 1), (2400, 600, .4)], .7, .5, .6, .05, 3, .15, .35), .05, .75))


def building_call():
    p = v(62)
    return mix((cry(.7, [(0, p), (.45, p * 1.3), (1, p)], [([(0, 280), (.5, 520), (1, 300)], 170, 1), (1100, 380, .4)], .5, .7, .6, .04, 2.2, .2, .45, -4), 0, .85), (bubbles(.5, 40, 200, 800), .1, .4))


def building_death():
    return mix((thump(.8, v(130), 34, 6, .7), 0, .9), (crunch(.9, 80, 180, 2600), .02, .8), (bubbles(1.2, 110, 160, 900, .01, .6), .08, .6), (sizzle(.9, 1400, 7000), .1, .25))


def pit_call():
    return mix((building_call(), 0, .8), (skitter_call(), .12, .3), (skitter_call(), .32, .25))


def pit_birth():
    p = v(58)
    return mix((cry(.9, [(0, p), (.4, p * 1.8), (1, p)], [([(0, 300), (.4, 760), (1, 320)], 190, 1), (1500, 420, .5)], .8, .5, .8, .05, 3.6, .1, .4, -4), 0, .8), (bubbles(.8, 110, 160, 900, .05, .4), .1, .75), (hatch(), .35, .55))


def drink():
    p = v(48)
    return mix((bubbles(.8, 45, 130, 520, .05, .3), 0, .9), (cry(.7, [(0, p), (1, p * 1.2)], [(330, 160, 1), (900, 300, .3)], .5, .5, .8, .04, 2.6, .2, .4, -4), 0, .5))


def ember_call():
    return mix((sizzle(.7, 700, 4200, .1, .5), 0, .5), (building_call(), 0, .8), (crunch(.5, 16, 900, 4200, .02, .4), .05, .35))


def spine_call():
    return mix((crunch(.35, 34, 260, 1900, .05, .4), 0, .8), (building_call()[:int(.5 * SR)] * env(int(.5 * SR), .05, .4), .05, .6))


def spine_shot():
    return mix((thump(.14, v(360), 110, 22, .6), 0, .8), (whoosh(.20, [(0, v(4200)), (1, 1500)], .5, .02, .7), 0, .75), (crunch(.08, 160, 900, 5000), 0, .5))


def barb_shot():
    return mix((whoosh(.15, [(0, v(5600)), (1, 2600)], .45, .02, .7), 0, .8), (chitter(.05, 210, (3600, 5200), .003, .3, .01, .3), 0, .6), (thump(.07, 620, 240, 42, .3), 0, .35))


def thorn_hit():
    return mix((crunch(.13, 150, 700, 4600), 0, .9), (thump(.10, v(320), 110, 26, .4), 0, .6))


# -- v3 -------------------------------------------------------------------------------

def bristle_call():
    return mix((cry(.42, [(0, v(330)), (.4, 420), (1, 250)], [(900, 300, 1), (1900, 500, .5)], .5, .5, .5, .05, 2.4, .05, .4), 0, .8), (chitter(.40, [(0, 40), (1, 90)], (1700, 2900), .006), 0, .7))


def bristle_burst():
    return mix((chitter(.34, [(0, 180), (1, 60)], (2100, 3600), .005, .3, .01, .5), 0, .9), (whoosh(.34, [(0, v(5200)), (1, 1700)], .5, .03, .7), 0, .8), (thump(.16, 240, 90, 18, .4), 0, .6))


def brazier_call():
    return mix((cry(.95, [(0, v(70)), (.5, 92), (1, 58)], [(260, 120, 1), (620, 220, .5)], .5, .4, .7, .04, 2.6, .10, .4, -4), 0, 1), (sizzle(.7, 700, 4200, .15, .6), .05, .4))


def brazier_shot():
    return mix((thump(.24, v(210), 55, 13, .6), 0, 1), (sizzle(.30, 900, 6500, .01, .8), .01, .5), (crunch(.08, 120, 500, 3000), 0, .4))


def stinger_call():
    return mix((drone(.8), 0, .7), (chitter(.6, [(0, 22), (1, 40)], (1500, 2600), .006), .05, .7))


def hornet_launch():
    return mix((drone(.55) * env(int(.55 * SR), .05, .7), 0, .9), (whoosh(.40, [(0, 700), (1, v(3400))], .5, .10, .6), 0, .7), (thump(.10, 330, 140, 26, .3), 0, .5))


def hornet_hit():
    return mix((crunch(.14, 130, 900, 5200), 0, .8), (drone(.30) * env(int(.30 * SR), .02, .8), .02, .7))


def impaler_call():
    return slower(ramback_bellow(1.0, 1.0), 1.16)


def impaler_shot():
    return mix((thump(.30, v(300), 70, 12, .9), 0, 1), (whoosh(.32, [(0, v(3800)), (1, 900)], .5, .01, .75), .01, .8), (chitter(.18, 60, (420, 760), .018, .2, .01, .5), 0, .7))


def lancet_call():
    return mix((cry(.7, [(0, v(620)), (.3, 840), (1, 560)], [(1500, 400, 1), (2900, 700, .5)], .3, .5, .3, .03, 1.8, .08, .5), 0, .7), (chitter(.5, 30, (3000, 4700), .004), .1, .5))


def lancet_shot():
    return mix((crunch(.05, 260, 1500, 8000, .001, .6), 0, 1), (whoosh(.42, [(0, v(7200)), (.3, 3200), (1, 900)], .4, .004, .85), 0, .9), (thump(.22, 420, 80, 20, .8), 0, .8))


def storm_call():
    return mix((electric(.75, 38), 0, .7), (cry(.8, [(0, v(120)), (.6, 160), (1, 100)], [(420, 160, 1), (1300, 400, .4)], .6, .3, .6, .05, 2.4, .08, .4), 0, .7))


def electric(d, rate):
    """Sparks: bursts of noise at a rough 100 Hz, that come and go."""
    n = int(d * SR)
    x = band(noise(n), 1200, 11000) * (np.sin(2 * pi * 100 * t_(d)[:n] + R.uniform(0, 6)) > .55)
    gate = np.repeat(R.random(int(d * rate) + 2) > .35, SR // rate)[:n]
    return norm(x * gate * env(n, .01, .4))


def storm_bolt():
    return mix((electric(.26, 90), 0, .9), (crunch(.10, 260, 1500, 10000, .001, .8), 0, 1), (thump(.20, v(260), 60, 16, .5), 0, .6))


def siege_call():
    return slower(warden_roar(1.6), 1.12)


def siege_plant():
    return mix((chitter(1.2, [(0, 9), (1, 16)], (230, 410), .03, .3, .05, .3), 0, .8), (crunch(1.3, 40, 160, 1100, .1, .4), 0, .7), (thump(.7, 90, 34, 6, .6), .75, 1.2), (whoosh(1.0, [(0, 300), (1, 900)], .5, .4, .4), .4, .4))


def siege_shot():
    return mix((thump(.85, v(120), 26, 5, .8), 0, 1.2), (warden_beam()[:int(.6 * SR)] * env(int(.6 * SR), .01, .8), 0, .5), (crunch(.35, 90, 180, 1900, .002, .8), 0, .7), (whoosh(.8, [(0, 1600), (1, 260)], .5, .02, .8), .03, .6))


def siege_hit():
    return mix((kiln_hit(), 0, .8), (thump(1.0, v(95), 24, 4.5, .7), 0, 1.2), (crunch(.7, 70, 140, 1500, .01, .8), .04, .8))


def bladder_shot():
    return mix((bubbles(.5, 60, 90, 420, .02, .4), 0, .8), (thump(.45, v(170), 48, 9, .4), .08, 1), (cry(.5, [(0, 90), (.4, 170), (1, 70)], [(300, 140, 1), (760, 260, .5)], .3, .8, .4, .04, 2, .05, .5), .05, .6))


def bladder_hit():
    return mix((acid_hit(), 0, .9), (bubbles(1.0, 60, 120, 700, .02, .6), .05, .7), (thump(.45, v(130), 40, 9, .5), 0, .9))


def worm_dive():
    return mix((crunch(.9, 90, 130, 1300, .03, .5), 0, 1), (cry(.8, [(0, v(80)), (.4, 130), (1, 52)], [(240, 110, 1), (640, 240, .5)], .6, .4, .8, .05, 3, .05, .5, -4), 0, .8), (thump(.6, 100, 32, 7, .5), .05, .9))


def worm_dig():
    return mix((crunch(1.0, 60, 70, 620, .25, .4), 0, 1), (thump(.5, v(66), 34, 6, .2), .1, .6), (thump(.5, v(70), 34, 6, .2), .55, .6))


def worm_burst():
    return mix((tick_burst(), 0, .8), (siege_hit(), 0, .8))


def sower_shot():
    return mix((slower(siege_shot(), 1.25), 0, 1), (bubbles(.6, 50, 90, 420, .05, .5), .05, .5))


def sower_split():
    return mix((crunch(.5, 120, 300, 3000, .005, .7), 0, .9), (whoosh(1.1, [(0, 500), (.2, v(2600)), (1, 700)], .5, .05, .7), .02, .8), (thump(.4, 150, 50, 10, .4), 0, .7))


def gullet_chew():
    return mix((borer_devour(), 0, .7), (crunch(.5, 120, 170, 1500, .02, .5), 0, .9), (bubbles(.5, 50, 100, 500), .03, .7))


def slinger_throw():
    return mix((chitter(.10, 110, (300, 620), .02, .2, .005, .5), 0, .8), (whoosh(.55, [(0, 500), (.25, v(3600)), (1, 1200)], .5, .08, .6), .02, 1), (cry(.6, [(0, v(420)), (.3, 760), (1, 520)], [(1000, 340, 1), (2300, 600, .5)], .6, .3, .4, .05, 2.6, .05, .5), .12, .8))


def biter_bite():
    return mix((vaulter_bite(), 0, .8), (tick_burst(), .04, .9), (cry(.7, [(0, v(500)), (.3, 700), (1, 260)], [(900, 300, 1), (2100, 600, .5)], .7, .3, .5, .06, 3, .02, .6), 0, .6))


def spore_launch():
    return mix((slower(broodmother_call(1.8), 1.15), 0, .8), (bubbles(2.4, 60, 70, 380, .2, .4), 0, .6), (thump(1.4, 80, 24, 3.4, .5), 1.4, 1.1), (whoosh(2.4, [(0, 160), (.5, 500), (1, 1500)], .6, .5, .4), .8, .8))


def spore_hit():
    return mix((thump(3.0, 62, 18, 1.5, .6), 0, 1.3), (crunch(1.8, 90, 90, 1100, .01, .8), .02, .8), (whoosh(4.0, [(0, 1500), (.2, 420), (1, 130)], .7, .02, .85), .02, 1), (slower(broodmother_call(2.2), 1.3), 1.0, .5), (bubbles(3.0, 50, 80, 500, .3, .5), .8, .5))


def hurl_shot():
    return mix((slower(siege_shot(), 1.3), 0, 1.1), (pit_birth(), .04, .6), (whoosh(1.6, [(0, 300), (.2, 1200), (1, 220)], .6, .08, .7), .02, .8))


def hurl_hit():
    return mix((siege_hit(), 0, 1), (hatch(), .15, .8), (bubbles(.7, 50, 110, 600, .02, .5), .1, .5))


def usurper_call():
    a = cry(2.0, [(0, v(105)), (.3, 150), (.7, 132), (1, 90)], [([(0, 300), (.5, 620), (1, 340)], 150, 1), (1050, 260, .6), (2500, 500, .25)], .15, .5, .2, .02, 1.6, .15, .4)
    b = cry(2.0, [(0, 158), (.3, 226), (.7, 197), (1, 136)], [([(0, 420), (.5, 800), (1, 480)], 180, 1), (1400, 300, .5)], .1, .6, .1, .02, 1.4, .25, .45)
    return mix((a, 0, .9), (b, .06, .6), (veilcap_moan(), .1, .4))


def usurper_take():
    return mix((hatch(), 0, .7), (bubbles(.9, 60, 110, 620, .02, .5), 0, .7), (slower(usurper_call(), .72)[:int(.9 * SR)] * env(int(.9 * SR), .02, .6), .05, .8))


# -- v4: what flies, and what swims ----------------------------------------------------

def flaps(d, rate, low=90, high=520, soft=.5):
    """Wings of skin: each beat pushes air."""
    n = int(d * SR)
    out = np.zeros(n + SR)
    t, k = 0.0, 0
    while t < d:
        m = int(min(.9 / rate, .30) * SR)
        x = band(noise(m), low, high * R.uniform(.8, 1.2)) * np.sin(np.linspace(0, pi, m)) ** 1.5
        out[int(t * SR):int(t * SR) + m] += x * (1 if k % 2 == 0 else soft)
        t += .5 / rate * R.uniform(.96, 1.04)
        k += 1
    return norm(out[:n])


def buzz(d, f0, wob=5, many=5):
    """Hard little wings, a few of them."""
    t = t_(d)
    x = sum(np.sign(np.sin(2 * pi * (f0 * R.uniform(.94, 1.06) * t + .5 * np.sin(2 * pi * wob * t + q)))) for q in R.uniform(0, 6, many))
    return norm(band(x, f0 * 1.2, 6500))


def wing_loop():
    return seam(mix((flaps(2.1, 6), 0, 1.0), (buzz(2.1, 118, 3, 4), 0, .16))[:int(2.1 * SR)])


def nest_loop():
    d = 2.6
    x = drone(d)
    n = len(x)
    q = np.arange(n) / SR
    hum = sum(np.sin(2 * pi * f * q + k) * a for k, (f, a) in enumerate(((54, 1), (81, .6), (108.5, .4))))
    return seam(norm(x) * .7 + norm(hum * (1 + .3 * np.sin(2 * pi * .8 * q))) * .6)


def sea_loop():
    d = 2.6
    return seam(mix((bubbles(d, 34, 90, 620, .001, .001), 0, .8), (norm(band(noise(int(d * SR)), 120, 900) * (1.1 + np.sin(2 * pi * np.arange(int(d * SR)) / SR / d * 2))), 0, .35))[:int(d * SR)])


def flit_call():
    return mix((chitter(.35, [(0, 40), (1, 90)], (3200, 5200), .003, .2, .05, .4), 0, .7), (cry(.32, [(0, v(720)), (.4, 1100), (1, 860)], [(2300, 500, 1), (4100, 700, .5)], .2, .3, .1, .03, 1.6, .05, .5, -2), .04, .5))


def spitfly_call():
    x = buzz(.55, v(205), 9, 4)
    return mix((x * env(len(x), .05, .4), 0, .8), (cry(.35, [(0, 300), (.3, v(520)), (1, 260)], [(900, 260, 1), (2400, 500, .6)], .6, .3, .3, .05, 3, .04, .5, -3), .08, .8), (chitter(.2, 60, (2200, 3600)), .34, .4))


def spitfly_spit():
    return mix((whoosh(.14, [(0, 900), (.3, v(3600)), (1, 1400)], .5, .05, .6), 0, .9), (bubbles(.12, 120, 700, 2600, .01, .5), 0, .6), (thump(.07, v(420), 160, 32, .4), 0, .5))


def smear_call():
    return mix((flaps(.9, 5, 70, 420), 0, .8), (cry(.8, [(0, v(96)), (.4, 128), (1, 84)], [(480, 180, 1), (1250, 300, .5)], .6, .5, .5, .04, 2.6, .1, .4, -4), .05, .9), (bubbles(.5, 60, 240, 1100), .3, .4))


def bearer_call():
    p = v(62)
    return mix((cry(1.2, [(0, p), (.45, p * 1.6), (1, p * .9)], [([(0, 260), (.45, 520), (1, 260)], 130, 1), ([(0, 760), (.45, 1100), (1, 700)], 240, .5)], .3, .5, .4, .03, 2, .18, .5, -4), 0, 1), (flaps(1.0, 3.4, 60, 300), .05, .5))


def razor_call():
    return mix((cry(.55, [(0, v(560)), (.18, 1050), (.5, 900), (1, 420)], [([(0, 1700), (.3, 2900), (1, 1500)], 420, 1), (4300, 900, .5)], .7, .35, .4, .05, 3.2, .02, .5, -2), 0, 1), (whoosh(.4, [(0, 1200), (.5, 4200), (1, 1600)], .4, .2, .5), .06, .4))


def drench_call():
    return mix((bubbles(.9, 220, 160, 900, .05, .4), 0, .9), (cry(.8, [(0, v(120)), (.4, 190), (1, 100)], [([(0, 380), (.5, 700), (1, 340)], 160, 1), (1500, 300, .4)], .7, .5, .6, .06, 3, .08, .5, -4), .05, .8))


def drench_pour():
    return mix((whoosh(.36, [(0, 500), (.3, v(1700)), (1, 700)], .7, .06, .7), 0, .8), (bubbles(.4, 260, 260, 1700, .02, .6), 0, .9))


def gannet_call():
    return mix((cry(.45, [(0, 380), (.2, v(690)), (.6, 610), (1, 340)], [(1250, 300, 1), (2800, 500, .6)], .5, .4, .5, .05, 2.8, .03, .4, -3), 0, .9), (cry(.35, [(0, 340), (.3, v(600)), (1, 320)], [(1150, 300, 1), (2600, 500, .5)], .5, .4, .5, .05, 2.8, .03, .5, -3), .42, .7))


def puffer_call():
    n = int(.7 * SR)
    f = curve(n, (0, v(300)), (.7, 760), (1, 820))
    x = np.sin(2 * pi * np.cumsum(f * (1 + .02 * norm(band(noise(n), hi=40)))) / SR) + .5 * np.sin(4 * pi * np.cumsum(f) / SR)
    return mix((norm(np.tanh(x * 1.5)) * env(n, .2, .2), 0, .6), (whoosh(.7, [(0, 600), (.8, 2600), (1, 900)], .5, .4, .2), 0, .7), (chitter(.25, 50, (1800, 3000)), .5, .4))


def urchin_call():
    out = [(chitter(1.0, [(0, 8), (.5, 22), (1, 7)], (560, 980), .014, .2, .05, .3), 0, .9)]
    for k in range(4): out.append((thump(.3, v(190) * 1.26 ** k, 120 * 1.2 ** k, 10, .1), .08 + .2 * k, .5))
    return mix(*out, (whoosh(1.0, [(0, 400), (.5, 900), (1, 380)], .4, .4, .5), 0, .3))


def harrow_call():
    p = v(70)
    return mix((cry(1.5, [(0, p * 1.8), (.25, p * 3.1), (.6, p * 2.2), (1, p)], [([(0, 700), (.3, 1300), (1, 480)], 220, 1), ([(0, 1900), (.3, 2700), (1, 1300)], 360, .6)], .8, .4, .7, .05, 3.6, .06, .5, -3), 0, 1), (flaps(1.3, 3, 50, 260), 0, .6), (whoosh(1.2, [(0, 600), (.5, 1500), (1, 500)], .4, .3, .5), .1, .3))


def snatcher_call():
    p = v(88)
    return mix((cry(1.0, [(0, p), (.25, p * 2.2), (1, p * .9)], [([(0, 420), (.3, 980), (1, 400)], 180, 1), ([(0, 1400), (.3, 2200), (1, 1200)], 320, .6)], .9, .5, .8, .05, 3.8, .04, .45, -4), 0, 1), (chitter(.6, 34, (1100, 2100), .007), .3, .45), (buzz(.8, 96, 4, 4) * env(int(.8 * SR), .1, .5), 0, .25))


def kamikaze_dive():
    p = v(420)
    return mix((cry(.75, [(0, p), (.6, p * 2.6), (1, p * 3.2)], [([(0, 1100), (1, 2700)], 380, 1), ([(0, 2400), (1, 4600)], 600, .6)], .8, .4, .4, .06, 3.6, .04, .15, -2), 0, .9), (whoosh(.8, [(0, 500), (1, 3800)], .5, .5, .15), 0, .8), (buzz(.7, 230, 12, 3) * env(int(.7 * SR), .1, .2), 0, .35))


def vespiary_call():
    d = 2.2
    x = drone(d)
    n = len(x)
    p = v(46)
    many = [(slower(spitfly_call(), R.uniform(.8, 1.3)), R.uniform(.1, 1.4), .22) for _ in range(6)]
    return mix((x * curve(n, (0, .15), (.4, 1), (1, .1)), 0, .9), (cry(d, [(0, p), (.4, p * 2.0), (.7, p * 1.7), (1, p * .8)], [([(0, 260), (.4, 640), (1, 250)], 150, 1), ([(0, 900), (.4, 1600), (1, 800)], 300, .5)], .8, .5, .8, .05, 3.4, .15, .4, -5), 0, .9), *many)


# the water: everything with some of it on top

def under(x, dark=1500, wet=.5):
    """As it is heard from above when it happens below."""
    return cave(norm(band(x, 40, dark)), wet, 1.1, dark)


def splash_(d=.8, big=1.0):
    n = int(d * SR)
    x = band(noise(n), 300 / big, 7000) * env(n, .01, .9) * (1 + .6 * np.abs(band(noise(n), hi=30)) * 8)
    return mix((norm(x), 0, .8), (thump(.4 * big, 130 / big, 40 / big, 9 / big, .5), 0, .8), (bubbles(d * 1.2, 70, 140 / big, 900, .05, .6), .06, .7))


def reef_call():
    p = v(52)
    return mix((under(cry(1.2, [(0, p), (.4, p * 1.5), (1, p * .8)], [([(0, 220), (.5, 460), (1, 230)], 110, 1), ([(0, 700), (.5, 1000), (1, 640)], 220, .5)], .6, .4, .7, .04, 3, .1, .5, -4)), 0, 1), (bubbles(1.3, 60, 110, 700, .05, .4), .1, .5), (crunch(.5, 40, 200, 1200, .1, .5), .5, .35))


def reef_death():
    return mix((reef_call(), 0, .8), (crunch(1.3, 150, 140, 1700, .02, .7), .2, .8), (bubbles(1.9, 220, 90, 800, .05, .7), .2, .9), (splash_(1.0, 1.5), .5, .7))


def fry_call():
    return mix((chitter(.5, [(0, 30), (.5, 90), (1, 40)], (1700, 2900), .003, .15, .05, .3), 0, .9), (cry(.35, [(0, v(480)), (.5, 900), (1, 700)], [(1500, 400, 1), (3000, 600, .5)], .2, .3, .1, .03, 1.6, .1, .4, -2), .15, .45), (bubbles(.4, 70, 400, 1500), .1, .4))


def fry_death():
    return mix((cry(.4, [(0, v(700)), (.3, 900), (1, 220)], [(1400, 400, 1), (2700, 500, .5)], .7, .4, .4, .06, 3, .02, .6, -3), 0, .7), (bubbles(.8, 180, 200, 1200, .02, .7), .05, .9), (crunch(.2, 60, 500, 2800), .05, .5))


def glass(d, tones, a=.02, r=.7):
    """A bell of water."""
    q = t_(d)
    x = sum(np.sin(2 * pi * f * q * (1 + .002 * np.sin(2 * pi * 3 * q)) + k) * np.exp(-q * (1.5 + k * .8) / d) * g for k, (f, g) in enumerate(tones))
    return norm(x * env(len(q), a, r))


def bell_call():
    p = v(330)
    return mix((glass(1.2, ((p, 1), (p * 1.5, .6), (p * 2.76, .4), (p * 4.1, .2))), 0, .8), (electric(.6, 38), .15, .35), (bubbles(.8, 40, 300, 1100, .1, .5), .1, .4))


def bell_death():
    p = v(300)
    n = int(1.2 * SR)
    x = np.sin(2 * pi * np.cumsum(curve(n, (0, p * 2), (1, p * .4))) / SR) * env(n, .01, .8)
    return mix((x, 0, .6), (electric(.8, 50), 0, .7), (splash_(1.0, 1.2), .25, .8), (bubbles(1.4, 160, 140, 1000, .05, .7), .2, .7))


def horn_(d, p, wet=.4):
    """A shell somebody blows through."""
    n = int(d * SR)
    f = curve(n, (0, p * .82), (.12, p), (.8, p * 1.02), (1, p * .9))
    ph = 2 * pi * np.cumsum(f * (1 + .004 * np.sin(2 * pi * 4.6 * np.arange(n) / SR))) / SR
    x = sum(np.sin(ph * k) * g for k, g in ((1, 1), (2, .75), (3, .6), (4, .34), (5, .24), (6, .14), (7, .10)))
    x = norm(np.tanh(x * 1.4)) + norm(band(noise(n), 300, 2400)) * .10
    return norm(throat(x * env(n, .08, .3), [(p * 3.1, 300, 1), (1100, 500, .5)], -2))


def maelstrom_call():
    return mix((horn_(1.9, v(58)), 0, 1), (horn_(1.5, 87), .35, .35), (reef_call(), .1, .5), (bubbles(1.8, 40, 90, 500, .1, .5), .1, .4))


def maelstrom_shot():
    return mix((horn_(.9, v(74)) * env(int(.9 * SR), .01, .7), 0, .9), (thump(.9, 130, 28, 5, .8), 0, 1.2), (whoosh(1.0, [(0, 2200), (.2, 1200), (1, 300)], .7, .02, .8), 0, .8), (splash_(.8, 1.4), .05, .5))


def maelstrom_hit():
    return mix((splash_(1.5, 2.2), 0, 1.1), (thump(1.1, 90, 22, 4, .7), 0, 1.1), (whoosh(1.4, [(0, 300), (.4, 900), (1, 260)], .8, .1, .7), .1, .7))


def whirl_():
    d = 9.0
    n = int(d * SR)
    q = np.arange(n) / SR
    turn = 1 + .45 * np.sin(2 * pi * 1.15 * q) + .2 * np.sin(2 * pi * 2.3 * q + 1)
    x = norm(band(noise(n), 90, 1300)) * turn
    y = norm(band(noise(n), 1400, 5200)) * (1 + .6 * np.sin(2 * pi * 1.15 * q + 2)) * .25
    return mix(((x + y) * env(n, .06, .22), 0, 1), (bubbles(d, 26, 70, 420, .08, .2), 0, .6))


def strangler_call():
    p = v(66)
    pops = [(thump(.09, R.uniform(300, 620), 140, 26, .8), R.uniform(.1, 1.2), .30) for _ in range(12)]
    return mix((cry(1.4, [(0, p), (.3, p * 1.8), (.6, p * 1.2), (1, p * .7)], [([(0, 300), (.3, 760), (1, 260)], 140, 1), ([(0, 1000), (.3, 1700), (1, 800)], 280, .5)], .95, .5, .9, .06, 4, .05, .4, -5), 0, 1), (bubbles(1.3, 160, 130, 900, .05, .4), .1, .7), *pops)


def leviathan_death():
    return mix((slower(cry(2.2, [(0, 130), (.15, 210), (.6, 110), (1, 38)], [([(0, 420), (.2, 900), (1, 220)], 170, 1), ([(0, 1300), (.2, 2000), (1, 700)], 300, .5)], .9, .5, .9, .06, 4, .03, .6, -5), 1.2), 0, 1), (crunch(2.2, 200, 110, 1500, .02, .8), .5, .8), (splash_(2.0, 2.4), 1.0, .9), (bubbles(3.2, 160, 60, 600, .05, .8), .6, .8))


def kraken_call():
    p = v(31)
    return mix((under(cry(2.8, [(0, p), (.3, p * 2.4), (.55, p * 1.9), (1, p * .8)], [([(0, 150), (.35, 420), (1, 160)], 110, 1), ([(0, 520), (.35, 980), (1, 480)], 220, .55), (1900, 500, .15)], .95, .4, .95, .06, 4.2, .10, .45, -5), 1900, .6), 0, 1.1), (horn_(2.2, p * 1.5), .3, .45), (bubbles(2.6, 70, 60, 420, .1, .5), .2, .6), (thump(1.2, 60, 24, 3.4, .2), .2, .7))


def arm_slam():
    return mix((splash_(1.1, 1.9), 0, 1.1), (thump(.7, v(120), 30, 6, .8), 0, 1.0), (crunch(.4, 90, 200, 2400, .002, .7), 0, .6))


def eel_launch():
    return mix((whoosh(.4, [(0, 300), (.4, v(1200)), (1, 500)], .6, .1, .6), 0, .8), (bubbles(.5, 160, 260, 1300, .02, .6), 0, .8), (thump(.18, v(210), 70, 16, .3), 0, .6))


def eel_hit():
    return mix((under(crunch(.35, 160, 260, 2600, .002, .8), 2600, .3), 0, .9), (thump(.45, v(120), 36, 8, .7), 0, 1), (bubbles(.8, 160, 120, 900, .02, .7), .03, .8))


def roe_throw():
    return mix((thump(.2, v(230), 80, 15, .4), 0, .9), (bubbles(.3, 160, 300, 1500, .01, .6), 0, .8), (whoosh(.3, [(0, 500), (1, 1500)], .5, .1, .6), .03, .5))


def roe_burst():
    return mix((under(thump(.8, v(95), 24, 5, .9), 900, .5), 0, 1.2), (splash_(.9, 1.4), .06, .8), (bubbles(1.1, 200, 90, 700, .02, .7), .04, .8))


def choir_call():
    out = []
    for k, f in enumerate((110, 164.8, 220, 277.2, 329.6)):
        n = int(1.9 * SR)
        x = cords(curve(n, (0, f * v(.97, 1.0)), (.4, f), (1, f * .98)), .12, .25, .1, .012)
        out.append((norm(throat(x, [(560, 150, 1), (1050, 200, .7), (2500, 400, .25)], -3)) * env(n, .25, .45), .10 * k, .5))
    return mix(*out, (bubbles(1.6, 24, 200, 800, .1, .5), .2, .35))


def choir_sing():
    p = v(415)
    return mix((glass(.9, ((p, 1), (p * 1.26, .8), (p * 1.5, .6), (p * 3, .2)), .01, .8), 0, .8), (bubbles(.5, 80, 400, 1700, .02, .6), 0, .5), (whoosh(.4, [(0, 700), (.5, 2200), (1, 800)], .4, .2, .5), 0, .4))


UNITS, WEAPONS, DESTROY, SELECT = 12, 6, 7, 19
#  cue: (maker, takes, category, level in dB, copies at once, room, loops, how loud on average)
CUES = {
    'Skitter_Bite': (skitter_bite, 4, WEAPONS, -6, 5, .10, 0, 3400),
    'Skitter_Call': (skitter_call, 4, SELECT, -4, 2, .12, 0, 3600),
    'Skitter_Death': (skitter_death, 5, DESTROY, -6, 7, .16, 0, 3800),
    'Slagtail_Spit': (slagtail_spit, 4, WEAPONS, -4, 5, .12, 0, 4200),
    'Slag_Hit': (slag_hit, 4, WEAPONS, -5, 6, .16, 0, 4000),
    'Borer_Devour': (borer_devour, 3, UNITS, -4, 3, .12, 0, 4200),
    'Hatch': (hatch, 4, UNITS, -2, 5, .18, 0, 4300),
    'Borer_Call': (lambda: borer_devour()[:int(.6 * SR)] * env(int(.6 * SR), .02, .3), 2, SELECT, -4, 2, .12, 0, 3600),
    'Borer_Death': (borer_death, 3, DESTROY, -4, 5, .18, 0, 4400),
    'Lurcher_Bite': (lurcher_bite, 4, WEAPONS, -4, 5, .12, 0, 4300),
    'Lurcher_Quill': (lurcher_quill, 4, WEAPONS, -8, 6, .06, 0, 3000),
    'Lurcher_Call': (lambda: lurcher_snarl(.7), 3, SELECT, -4, 2, .12, 0, 4000),
    'Lurcher_Death': (lurcher_death, 4, DESTROY, -4, 6, .20, 0, 4500),
    'Ramback_Charge': (ramback_bellow, 3, UNITS, 0, 4, .24, 0, 5600),
    'Ramback_Gore': (ramback_gore, 4, WEAPONS, -2, 4, .20, 0, 5200),
    'Ramback_Vent': (ramback_vent, 3, WEAPONS, -6, 5, .12, 0, 4200),
    'Ramback_Call': (lambda: ramback_bellow(.85, 1.1), 3, SELECT, -4, 2, .14, 0, 4300),
    'Ramback_Death': (ramback_death, 3, DESTROY, -2, 5, .24, 0, 5400),
    'Tick_Call': (tick_croak, 3, SELECT, -4, 2, .12, 0, 3800),
    'Tick_Fuse': (tick_fuse, 3, UNITS, -2, 5, .12, 0, 4600),
    'Tick_Burst': (tick_burst, 4, DESTROY, -1, 6, .24, 0, 6200),
    'Shepherd_Call': (shepherd_song, 3, SELECT, -5, 2, .30, 0, 3600),
    'Shepherd_Mend': (shepherd_mend, 3, UNITS, -8, 2, .30, 0, 3000),
    'Shepherd_Death': (shepherd_death, 3, DESTROY, -4, 4, .28, 0, 4600),
    'Veilcap_Call': (veilcap_moan, 3, SELECT, -4, 2, .22, 0, 3800),
    'Veilcap_Puff': (veilcap_puff, 3, UNITS, -8, 2, .16, 0, 3000),
    'Veilcap_Death': (veilcap_death, 3, DESTROY, -4, 4, .24, 0, 4600),
    'Mantle_Call': (lambda: mantle_shriek(.7, .85), 3, SELECT, -6, 2, .18, 0, 4000),
    'Mantle_Slash': (mantle_slash, 4, WEAPONS, -3, 5, .12, 0, 4500),
    'Mantle_Hide': (burrow, 3, UNITS, -4, 3, .14, 0, 4200),
    'Mantle_Emerge': (emerge, 3, UNITS, 0, 4, .24, 0, 5600),
    'Mantle_Death': (lambda: slower(mantle_shriek(1.2), 1.12), 4, DESTROY, -3, 5, .26, 0, 5000),
    'Kiln_Call': (kiln_rattle, 3, SELECT, -4, 2, .18, 0, 4000),
    'Kiln_Launch': (kiln_launch, 4, WEAPONS, -2, 5, .22, 0, 5200),
    'Kiln_Hit': (kiln_hit, 4, WEAPONS, -2, 6, .24, 0, 5600),
    'Kiln_Death': (kiln_death, 3, DESTROY, -1, 4, .26, 0, 5600),
    'Basilisk_Call': (lambda: basilisk_hiss(1.0), 3, SELECT, -5, 2, .20, 0, 4200),
    'Basilisk_Spit': (basilisk_spit, 4, WEAPONS, -2, 5, .16, 0, 5000),
    'Acid_Hit': (acid_hit, 4, WEAPONS, -4, 6, .14, 0, 4200),
    'Basilisk_Death': (basilisk_death, 3, DESTROY, -1, 4, .28, 0, 5600),
    'Warden_Roar': (warden_roar, 3, UNITS, 4, 2, .34, 0, 7000),
    'Warden_Strike': (warden_strike, 3, WEAPONS, 0, 3, .22, 0, 6200),
    'Warden_Spew': (warden_beam, 3, WEAPONS, 0, 3, .24, 0, 6000),
    'Warden_Step': (warden_step, 4, UNITS, -4, 4, .16, 0, 4800),
    'Warden_Death': (warden_death, 1, DESTROY, 4, 2, .36, 0, 7000),
    'Regent_Call': (regent_call, 4, SELECT, -4, 2, .20, 0, 4200),
    'Regent_Cry': (regent_cry, 3, UNITS, 2, 2, .30, 0, 6200),
    'Regent_Death': (regent_death, 2, DESTROY, 2, 2, .32, 0, 6600),
    'Regent_Slash': (regent_slash, 4, WEAPONS, -2, 4, .14, 0, 4800),
    'Mote_Call': (mote_call, 4, SELECT, -5, 2, .12, 0, 3200),
    'Mote_Death': (mote_death, 3, DESTROY, -7, 5, .14, 0, 3400),
    'Mote_Drop': (mote_drop, 4, UNITS, -14, 3, .08, 0, 2400),
    'Vaulter_Call': (vaulter_call, 4, SELECT, -4, 2, .12, 0, 3800),
    'Vaulter_Leap': (vaulter_leap, 4, UNITS, -4, 5, .12, 0, 4200),
    'Vaulter_Bite': (vaulter_bite, 4, WEAPONS, -3, 5, .12, 0, 4400),
    'Vaulter_Death': (vaulter_death, 3, DESTROY, -5, 5, .18, 0, 4200),
    'Plant': (plant, 4, UNITS, -4, 4, .14, 0, 4200),
    'Rooted': (rooted, 3, UNITS, -5, 3, .20, 0, 4000),
    'Grow': (grow, 3, UNITS, -3, 3, .18, 0, 4400),
    'Building_Call': (building_call, 3, SELECT, -5, 2, .20, 0, 3800),
    'Building_Death': (building_death, 3, DESTROY, -2, 4, .24, 0, 5200),
    'Pit_Call': (pit_call, 3, SELECT, -4, 2, .22, 0, 4000),
    'Pit_Birth': (pit_birth, 3, UNITS, -4, 4, .22, 0, 4400),
    'Drink': (drink, 3, SELECT, -5, 2, .16, 0, 3600),
    'Ember_Call': (ember_call, 3, SELECT, -5, 2, .16, 0, 3600),
    'Spine_Call': (spine_call, 3, SELECT, -5, 2, .16, 0, 3600),
    'Spine_Shot': (spine_shot, 4, WEAPONS, -5, 6, .12, 0, 4000),
    'Spine_Heavy': (spine_heavy, 4, WEAPONS, -1, 6, .20, 0, 5600),
    'Lance_Hit': (lance_hit, 4, WEAPONS, -3, 6, .18, 0, 4600),
    'Broodmother_Call': (broodmother_call, 3, SELECT, -2, 2, .30, 0, 5800),
    'Broodmother_Death': (broodmother_death, 1, DESTROY, 4, 2, .34, 0, 7000),
    'Droner_Call': (droner_call, 3, SELECT, -4, 2, .18, 0, 4000),
    'Droner_Swarm': (droner_swarm, 4, WEAPONS, -5, 5, .12, 0, 4200),
    'Droner_Death': (droner_death, 3, DESTROY, -3, 4, .20, 0, 4600),
    'Plague_Shot': (plague_shot, 4, WEAPONS, -3, 5, .16, 0, 4600),
    'Cocoon': (cocoon, 1, UNITS, 0, 2, .30, 0, 5200),
    'Swatter_Lash': (swatter_lash, 3, WEAPONS, -4, 4, .14, 0, 4200),
    'Barb_Shot': (barb_shot, 4, WEAPONS, -8, 6, .08, 0, 3000),
    'Thorn_Hit': (thorn_hit, 4, WEAPONS, -9, 6, .10, 0, 3200),
    'Hive_Warning': (hive_warning, 2, 9, 0, 1, .40, 0, 5600),
    'Swarm_Loop': (swarm_loop, 1, UNITS, -14, 3, 0, 1, 2200),
    'Heavy_Loop': (heavy_loop, 1, UNITS, -11, 3, 0, 1, 2800),
    'Drone_Loop': (drone_loop, 1, UNITS, -17, 2, 0, 1, 2600),
    'Float_Loop': (float_loop, 1, UNITS, -14, 2, 0, 1, 2600),
    'Bristle_Call': (bristle_call, 4, SELECT, -4, 2, .12, 0, 3600),
    'Bristle_Burst': (bristle_burst, 3, UNITS, -3, 4, .14, 0, 4600),
    'Brazier_Call': (brazier_call, 3, SELECT, -4, 2, .14, 0, 4000),
    'Brazier_Shot': (brazier_shot, 4, WEAPONS, -5, 6, .14, 0, 4400),
    'Stinger_Call': (stinger_call, 3, SELECT, -4, 2, .14, 0, 3600),
    'Hornet_Launch': (hornet_launch, 4, WEAPONS, -5, 5, .14, 0, 4000),
    'Hornet_Hit': (hornet_hit, 4, WEAPONS, -7, 6, .12, 0, 3600),
    'Impaler_Call': (impaler_call, 3, SELECT, -4, 2, .18, 0, 4300),
    'Impaler_Shot': (impaler_shot, 4, WEAPONS, -2, 5, .18, 0, 5200),
    'Lancet_Call': (lancet_call, 3, SELECT, -5, 2, .16, 0, 3400),
    'Lancet_Shot': (lancet_shot, 4, WEAPONS, -2, 5, .26, 0, 5200),
    'Storm_Call': (storm_call, 3, SELECT, -4, 2, .16, 0, 3800),
    'Storm_Bolt': (storm_bolt, 4, UNITS, -5, 5, .16, 0, 4400),
    'Siege_Call': (siege_call, 2, SELECT, -2, 2, .28, 0, 5400),
    'Siege_Plant': (siege_plant, 2, UNITS, 0, 3, .22, 0, 5600),
    'Siege_Shot': (siege_shot, 3, WEAPONS, 2, 4, .28, 0, 6600),
    'Siege_Hit': (siege_hit, 3, WEAPONS, 0, 6, .26, 0, 6200),
    'Bladder_Shot': (bladder_shot, 3, WEAPONS, -2, 4, .18, 0, 5000),
    'Bladder_Hit': (bladder_hit, 3, WEAPONS, -2, 5, .18, 0, 5000),
    'Worm_Dive': (worm_dive, 3, UNITS, -1, 4, .20, 0, 5200),
    'Worm_Dig': (worm_dig, 4, UNITS, -6, 4, .16, 0, 4200),
    'Worm_Burst': (worm_burst, 2, WEAPONS, 1, 3, .24, 0, 6400),
    'Sower_Shot': (sower_shot, 2, WEAPONS, 3, 3, .32, 0, 6800),
    'Sower_Split': (sower_split, 3, WEAPONS, -2, 4, .24, 0, 5000),
    'Gullet_Chew': (gullet_chew, 4, UNITS, -4, 4, .16, 0, 4600),
    'Slinger_Throw': (slinger_throw, 3, WEAPONS, 0, 3, .20, 0, 5400),
    'Biter_Bite': (biter_bite, 2, WEAPONS, 2, 3, .28, 0, 6400),
    'Spore_Launch': (spore_launch, 1, WEAPONS, 4, 2, .34, 0, 6800),
    'Spore_Hit': (spore_hit, 1, WEAPONS, 6, 2, .38, 0, 7400),
    'Hurl_Shot': (hurl_shot, 2, UNITS, 3, 3, .32, 0, 6600),
    'Hurl_Hit': (hurl_hit, 3, WEAPONS, 0, 5, .24, 0, 5800),
    'Usurper_Call': (usurper_call, 3, SELECT, 0, 2, .34, 0, 5400),
    'Usurper_Take': (usurper_take, 3, UNITS, -1, 3, .24, 0, 4800),
    # v4
    'Wing_Loop': (wing_loop, 1, UNITS, -17, 3, 0, 1, 2600),
    'Nest_Loop': (nest_loop, 1, UNITS, -11, 2, 0, 1, 3400),
    'Sea_Loop': (sea_loop, 1, UNITS, -17, 3, 0, 1, 2600),
    'Flit_Call': (flit_call, 4, SELECT, -5, 2, .12, 0, 3200),
    'Spitfly_Call': (spitfly_call, 4, SELECT, -4, 2, .12, 0, 3800),
    'Spitfly_Spit': (spitfly_spit, 4, WEAPONS, -7, 6, .08, 0, 3400),
    'Smear_Call': (smear_call, 3, SELECT, -4, 2, .16, 0, 3800),
    'Bearer_Call': (bearer_call, 3, SELECT, -4, 2, .20, 0, 3800),
    'Razor_Call': (razor_call, 4, SELECT, -4, 2, .16, 0, 3800),
    'Drench_Call': (drench_call, 3, SELECT, -4, 2, .14, 0, 3800),
    'Drench_Pour': (drench_pour, 4, WEAPONS, -5, 5, .10, 0, 3800),
    'Gannet_Call': (gannet_call, 3, SELECT, -4, 2, .16, 0, 3600),
    'Puffer_Call': (puffer_call, 3, SELECT, -4, 2, .12, 0, 3600),
    'Urchin_Call': (urchin_call, 3, SELECT, -3, 2, .24, 0, 4000),
    'Harrow_Call': (harrow_call, 3, SELECT, -3, 2, .28, 0, 4400),
    'Snatcher_Call': (snatcher_call, 3, SELECT, -3, 2, .20, 0, 4400),
    'Kamikaze_Dive': (kamikaze_dive, 4, WEAPONS, -2, 5, .16, 0, 4600),
    'Vespiary_Call': (vespiary_call, 2, SELECT, 0, 2, .26, 0, 5200),
    'Reef_Call': (reef_call, 4, SELECT, -4, 2, .22, 0, 4200),
    'Reef_Death': (reef_death, 3, DESTROY, -1, 4, .26, 0, 5200),
    'Fry_Call': (fry_call, 4, SELECT, -5, 2, .16, 0, 3600),
    'Fry_Death': (fry_death, 4, DESTROY, -5, 5, .20, 0, 4000),
    'Bell_Call': (bell_call, 3, SELECT, -4, 2, .28, 0, 3800),
    'Bell_Death': (bell_death, 3, DESTROY, -2, 4, .26, 0, 4600),
    'Maelstrom_Call': (maelstrom_call, 3, SELECT, -1, 2, .30, 0, 4800),
    'Maelstrom_Shot': (maelstrom_shot, 3, WEAPONS, 1, 3, .28, 0, 6000),
    'Maelstrom_Hit': (maelstrom_hit, 3, WEAPONS, 1, 3, .28, 0, 6200),
    'Whirl': (whirl_, 1, WEAPONS, -1, 3, .10, 0, 4800),
    'Strangler_Call': (strangler_call, 3, SELECT, -2, 2, .22, 0, 4600),
    'Leviathan_Death': (leviathan_death, 2, DESTROY, 2, 3, .30, 0, 6400),
    'Kraken_Call': (kraken_call, 2, SELECT, 2, 2, .30, 0, 6000),
    'Arm_Slam': (arm_slam, 4, WEAPONS, 0, 5, .22, 0, 5600),
    'Eel_Launch': (eel_launch, 4, WEAPONS, -5, 5, .16, 0, 4000),
    'Eel_Hit': (eel_hit, 4, WEAPONS, -3, 6, .20, 0, 4800),
    'Roe_Throw': (roe_throw, 4, WEAPONS, -5, 5, .12, 0, 4000),
    'Roe_Burst': (roe_burst, 4, WEAPONS, -2, 6, .26, 0, 5200),
    'Choir_Call': (choir_call, 2, SELECT, -3, 2, .36, 0, 3800),
    'Choir_Sing': (choir_sing, 3, WEAPONS, -5, 3, .32, 0, 3600),
}


# -- banks ---------------------------------------------------------------------------

def level(db):
    """The byte XACT keeps a volume in (180 is 0 dB)."""
    return min(range(1, 256), key=lambda b: abs(volume_db(b) - db))


def volume_db(b):
    return (-96.0 - 67.7385212334047) / (1 + (b / 80.1748600297963) ** .432254984608615) + 67.7385212334047


def render():
    takes, order = [], []
    for name, (make, n, cat, db, lim, wet, loop, loud) in CUES.items():
        ids = []
        for k in range(n):
            x = make()
            if wet:
                x = cave(x, wet)
            x = band(x, 28)
            if not loop:
                # trim the silence at the end, and never end on a click
                e = np.abs(x) > np.max(np.abs(x)) * .004
                x = x[:min(len(x), len(x) - np.argmax(e[::-1]) + 200)]
                x[-200:] *= np.linspace(1, 0, 200)
            # loud on average like the game's own, without clipping
            act = np.abs(x) > np.max(np.abs(x)) * .05
            x = x / np.sqrt(np.mean(x[act] ** 2)) * loud * 1.25
            x = np.tanh(x / 26000) * 26000
            ids.append(len(takes))
            takes.append((f'{name}_{k + 1}', x.astype('<i2')))
        order.append((name, ids))
    return takes, order


def write_xwb(path, bank, takes):
    meta, data = b'', b''
    for _, x in takes:
        while len(data) % 4:
            data += b'\0'
        raw = x.tobytes()
        fmt = 0 | 1 << 2 | SR << 5 | 2 << 23 | 1 << 31
        meta += struct.pack('<6I', len(x) << 4, fmt, len(data), len(raw), 0, 0)
        data += raw
    head = struct.pack('<4sII', b'WBND', 43, 42)
    at = 12 + 40
    bankdata = struct.pack('<II64s4I', 0x80000, len(takes), bank.encode(), 24, 64, 4, 0) + struct.pack('<Q', 0)
    m = at + len(bankdata)
    w = m + len(meta)
    seg = struct.pack('<10I', at, len(bankdata), m, len(meta), w, 0, 0, 0, w, len(data))
    open(path, 'wb').write(head + seg + bankdata + meta + data)


def write_xsb(path, bank, order):
    RPC = {UNITS: (1355, 868, 1437), WEAPONS: (918, 1355, 1437), DESTROY: (1050, 1355, 1437), SELECT: (), 9: ()}
    sounds, where = b'', {}
    base = 0x4a + 64 + 64
    for name, ids in order:
        make, n, cat, db, lim, wet, loop, loud = CUES[name]
        at = base + len(sounds)
        rpc = RPC[cat]
        flags = 1 | (2 if rpc else 0)
        block = b''
        if rpc:
            c = bytes([len(rpc)]) + b''.join(struct.pack('<I', r) for r in rpc)
            block = struct.pack('<H', 2 + len(c)) + c
        size = 9 + 1 + len(block) + 5
        ev = at + size
        pitch = (-140, 140) if cat != SELECT else (-80, 80)
        eff = struct.pack('<hhBBB', *pitch, 160, 180, 0xC0)
        if len(ids) > 1:
            e = struct.pack('<BIHBB', 1, 6 | 0x20000000, 0, 255, 0x0C) + struct.pack('<BHH', 255 if loop else 0, 0, 36000) + eff
            e += struct.pack('<HHI', len(ids), 3, 0xFFFFFFFF) + b''.join(struct.pack('<HBBB', i, 0, 0, 255) for i in ids)
        else:
            e = struct.pack('<BIHBB', 1, 4 | 0x20000000, 0, 255, 0x0C) + struct.pack('<HBBHH', ids[0], 0, 255 if loop else 0, 0, 36000) + eff
        s = struct.pack('<BHBhBH', flags, cat, level(db), 0, 0, size + len(e)) + bytes([1]) + block + struct.pack('<BI', 180, ev) + e
        where[name] = at
        sounds += s
    cues = b''.join(struct.pack('<BIIBHHB', 4, where[n], 0xFFFFFFFF, CUES[n][4], 0, 120 if CUES[n][6] else 0, 0) for n, _ in order)
    c0 = base + len(sounds)
    h0 = c0 + len(cues)
    x0 = h0 + 2 * len(order)
    n0 = x0 + 6 * len(order)
    names, idx = b'', b''
    for n, _ in order:
        idx += struct.pack('<IH', n0 + len(names), 0xFFFF)
        names += n.encode() + b'\0'
    head = struct.pack('<4sHHHQB', b'SDBK', 43, 43, 0, 0, 1)
    head += struct.pack('<HHHHBHHH', 0, len(order), 0, len(order), 1, len(order), len(names), 0)
    F = 0xFFFFFFFF
    head += struct.pack('<10I', F, c0, n0, F, F, F, 0x4a + 64, h0, x0, base)
    head += bank.encode().ljust(64, b'\0')
    assert len(head) == 0x4a + 64, len(head)
    open(path, 'wb').write(head + bank.encode().ljust(64, b'\0') + sounds + cues + b'\xff\xff' * len(order) + idx + names)


def main():
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    takes, order = render()
    write_xwb(os.path.join(folder, 'ChthonHive.xwb'), 'ChthonHive', takes)
    write_xsb(os.path.join(folder, 'ChthonHive.xsb'), 'ChthonHive', order)
    if len(sys.argv) > 2:
        os.makedirs(sys.argv[2], exist_ok=True)
        for n, x in takes:
            w = wave.open(os.path.join(sys.argv[2], n + '.wav'), 'wb')
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
            w.writeframes(x.tobytes())
            w.close()
    print(len(order), 'cues,', len(takes), 'takes,', round(sum(len(x) for _, x in takes) / SR, 1), 's,', os.path.getsize(os.path.join(folder, 'ChthonHive.xwb')) >> 10, 'KB')


if __name__ == '__main__':
    main()
