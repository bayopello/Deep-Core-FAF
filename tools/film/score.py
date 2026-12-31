"""The sound of the film, made from the same voices as the game: nothing is recorded.

    python score.py <folder with chthon_sounds.py> <out.wav>
"""
import sys, wave
sys.path.insert(0, sys.argv[1])
import numpy as np
import chthon_sounds as K
from chthon_sounds import SR, band, noise, norm, env, curve, cry, chitter, bubbles, crunch, whoosh, thump, cave, slower, drone, throat, cords
R = np.random.default_rng(12)
pi = np.pi
#          start of each shot, in seconds
CUTS = [0, 6, 10, 14.2, 18.2, 23.2, 28.2, 32.2]
N = int((CUTS[-1] + .3) * SR)
L, Rr = np.zeros(N), np.zeros(N)


def lay(x, at, k=1.0, pan=0.0, fade=.01):
    """One more sound: when, how loud, and from where (-1 left, 1 right)."""
    x = np.asarray(x, float)
    i = int(at * SR)
    if i < 0: x, i = x[-i:], 0
    x = x[:max(0, N - i)]
    f = int(fade * SR)
    if len(x) > 2 * f: x = x.copy(); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    a = (pan + 1) * pi / 4
    d = int(abs(pan) * .0005 * SR)                                  # it gets to one ear before the other
    for buf, g, late in ((L, np.cos(a), d if pan > 0 else 0), (Rr, np.sin(a), d if pan < 0 else 0)):
        e = min(N, i + late + len(x)); buf[i + late:e] += x[:e - i - late] * g * 1.414 * k


def far(x, k=1.0): return cave(norm(band(x, 50, 1500 / k)), .8, 1.8, 1400 / k)


def swarm(d, dens=1.0, seed=0):
    """A sea of them: wings, feet, clicks that answer each other, and throats underneath. The clicks come in
    waves that run from one side to the other, as if it were only one animal."""
    n = int(d * SR); q = np.arange(n) / SR
    l, r = np.zeros(n), np.zeros(n)
    for j in range(3):
        x = drone(d + .1)[:n] * (.6 + .4 * np.sin(2 * pi * (.21 + .1 * j) * q + j * 2)); p = .5 + .5 * np.sin(2 * pi * (.13 + .07 * j) * q + j * 1.7)
        l += x * p * .16; r += x * (1 - p) * .16
    for j in range(int(9 * dens)):
        lo = R.uniform(700, 2600); x = chitter(d, [(0, R.uniform(8, 20)), (.5, R.uniform(20, 46)), (1, R.uniform(8, 24))], (lo, lo * R.uniform(1.5, 1.9)), R.uniform(.004, .010), .4, .1, .1)[:n]
        wave_ = np.clip(np.sin(2 * pi * (.55 * q - j / 9)), 0, 1) ** 2 + .15; p = j / max(1, 9 * dens - 1)
        l += x * wave_ * (1 - p) * .22; r += x * wave_ * p * .22
    for j in range(int(d * 3.2 * dens)):                             # voices, near and far
        c = [K.skitter_call, K.skitter_bite, K.vaulter_call, K.spitfly_call, lambda: K.lurcher_snarl(.5), K.mote_call][R.integers(6)]()
        c = norm(slower(c, R.uniform(.85, 1.5))); i = int(R.uniform(0, max(.1, d - 1)) * SR); c = c[:n - i]; p = R.uniform(0, 1); k = R.uniform(.06, .24)
        l[i:i + len(c)] += c * (1 - p) * k; r[i:i + len(c)] += c * p * k
    under = norm(cords(curve(n, (0, 46), (.3, 61), (.6, 50), (1, 66)), .7, .5, .8, .05)); under = norm(throat(under, [(230, 120, 1), (620, 200, .4)], -5)) * .5
    return l + under * .4, r + under * .4


def psi(d, root, rise=1.0, bright=1.0):
    """The other side: a voice that is not of a throat. Glass, fifths, and something that turns."""
    n = int(d * SR); q = np.arange(n) / SR; x = np.zeros(n)
    g = curve(n, (0, 1), (1, rise))
    for k, (f, a) in enumerate(((1, 1), (1.5, .7), (2, .55), (2.98, .35), (4.01, .25), (6.02, .14 * bright), (8.05, .08 * bright))):
        ph = 2 * pi * np.cumsum(root * f * g * (1 + .003 * np.sin(2 * pi * (.7 + .23 * k) * q + k))) / SR
        x += np.sin(ph + 1.4 * np.sin(ph * .5 + k)) * a * (.65 + .35 * np.sin(2 * pi * (.9 + .37 * k) * q + 2 * k))
    return norm(np.tanh(norm(x) * 1.6))


def rumble(d, f=38): n = int(d * SR); return norm(band(noise(n), 18, 95) + .6 * np.sin(2 * pi * f * np.arange(n) / SR) * (1 + .4 * band(noise(n), hi=3) * 40))


def boom(big=1.0): return K.cave(K.mix((thump(2.2 * big, 88 / big, 21 / big, 2.4 / big, .8), 0, 1), (crunch(.8, 90, 90, 900, .002, .8), 0, .35), (whoosh(1.6, [(0, 700), (.2, 300), (1, 90)], .8, .02, .9), 0, .5)), .6, 2.2, 900)


def horn_low(d, p): return K.mix((K.horn_(d, p), 0, 1), (K.horn_(d, p * 1.498), .02, .35), (K.horn_(d, p * .5), 0, .6))


def lay2(lr, at, k=1.0):
    l, r = lr; i = int(at * SR); e = min(N, i + len(l)); f = int(.35 * SR); w = np.ones(len(l)); w[:f] = np.linspace(0, 1, f); w[-f:] = np.linspace(1, 0, f)
    L[i:e] += (l * w)[:e - i] * k; Rr[i:e] += (r * w)[:e - i] * k


# -- the bed: wind over a plain that is never quiet
w = band(noise(N), 120, 1100) * (.5 + .5 * np.interp(np.arange(N) / SR, [0, 3, 6, 14, 18, 27, 28.4, 29, 33], [0, 1, .8, .7, 1, 1.4, 0, .15, .1])); lay(norm(w) * .10, 0, 1, -.2); lay(np.roll(norm(w), SR // 3) * .10, 0, 1, .3)
lay(rumble(14.4) * curve(int(14.4 * SR), (0, 0), (.15, 1), (1, .8)), 0, .20)
for t in (1.3, 2.9, 3.6, 4.7, 5.5, 7.2, 8.4, 9.3, 15.1, 16.8): lay(far(boom(R.uniform(.7, 1.2)), 1.3), t, R.uniform(.14, .30), R.uniform(-.8, .8))
for t in (1.9, 3.1, 4.2, 5.2, 6.7, 7.7, 8.8, 9.5): lay(cave(norm(psi(.22, R.uniform(500, 900), .45) * env(int(.22 * SR), .01, .8) + band(noise(int(.22 * SR)), 1500, 8000) * .25 * env(int(.22 * SR), .005, .9)), .5, 1.4, 4000), t, .13, R.uniform(-.9, .9))   # their shots
# 1. the war
lay2(swarm(6.6, .6), 0, .20)
lay(far(horn_low(3.6, 49)), 1.0, .42, -.3); lay(far(K.vespiary_call()), 3.7, .34, .5); lay(far(slower(K.basilisk_hiss(1.35, .9), 1.5)), 2.3, .22, -.7)
# 2. the swarm passes: from the right to the left, and under it, the ground
lay2(swarm(4.6, 1.6), 5.7, .52)
steps = K.mix(*[(thump(.18, R.uniform(70, 130), 34, 18, .5), .05 + .11 * k + R.uniform(-.03, .03), R.uniform(.4, 1)) for k in range(36)]); lay(steps, 6.0, .34)
lay(K.ramback_bellow(1.2, 1.0), 6.8, .50, .7); lay(K.lurcher_snarl(.7), 7.7, .42, -.5); lay(slower(K.ramback_bellow(1.1, .9), 1.2), 8.8, .42, -.8); lay(K.lurcher_snarl(.6), 9.2, .38, .4)
for t, p in ((6.3, .8), (7.4, -.6), (8.3, .5), (9.0, -.9)): x = K.buzz(1.1, R.uniform(150, 210), 4, 5); lay(x * env(len(x), .45, .5), t, .20, p)
# 3. the Hive: first it is quiet, and then it is not
lay2(swarm(4.4, .5), 10.0, .16)
lay(horn_low(3.9, 36.7), 10.1, .40)
p = 27.0
roar = K.mix((cry(2.7, [(0, p * 1.1), (.18, p * 3.4), (.45, p * 2.9), (.8, p * 2.1), (1, p)], [([(0, 220), (.2, 700), (.6, 560), (1, 190)], 150, 1), ([(0, 900), (.2, 1900), (.6, 1500), (1, 600)], 300, .7), (2900, 900, .25)], .95, .5, .95, .06, 4.6, .05, .45, -4), 0, 1.1),
             (cry(2.4, [(0, 160), (.2, 460), (.6, 400), (1, 150)], [([(0, 900), (.25, 2100), (1, 900)], 500, 1), (3600, 900, .5)], .9, .5, .5, .08, 4, .08, .45, -2), .06, .38), (slower(K.warden_roar(2.0), 1.35), .05, .55), (psi(2.4, 73, 1.12, .4) * env(int(2.4 * SR), .1, .5), .1, .22), (thump(1.8, 70, 20, 2.6, .3), .10, .8))
lay(cave(roar, .55, 2.4, 2600), 11.45, .92); lay(boom(1.3), 11.6, .55)
lay2(swarm(2.4, 2.0), 12.2, .46)                                    # and all of them answer
# 4. one of them listens to something else
lay2(swarm(4.2, .35), 14.1, .10); lay(rumble(14.0, 33), 14.2, .15)
lay(K.regent_call(), 14.9, .46, -.15); x = psi(3.4, 110, 1.0, .8); lay(x * curve(len(x), (0, 0), (.6, .5), (1, 1)), 15.2, .16, .6); lay(K.mote_call(), 16.5, .10, .7); lay(slower(K.regent_cry(.8, 1.15), 1.1) * .8, 16.9, .26, .1)
for k in range(8): lay(thump(.35, 58, 34, 10, .1), 14.4 + .95 * k * .5 + (.16 if k % 2 else 0), .20)       # a heart
# 5. the gate
x = whoosh(1.7, [(0, 200), (.8, 2600), (1, 5200)], .7, .85, .05); lay(x, 18.05, .42)
lay(boom(1.5), 19.65, .95); lay(cave(norm(psi(4.6, 55, 1.0, 1.6)) * env(int(4.6 * SR), .02, .35), .5, 2.4, 5000), 19.6, .34, -.2); lay(psi(4.4, 82.5, 1.0, 1.4) * env(int(4.4 * SR), .05, .35), 19.7, .20, .4)
lay(cave(K.choir_call(), .6, 2.2, 4000), 20.6, .26, .3); lay2(swarm(4.6, .9), 18.8, .24); lay(K.lurcher_snarl(.8), 21.2, .26, -.7); lay(far(K.harrow_call()), 22.0, .26, .6)
# 6. she goes in, and the voice of the Hive with her, until it breaks
lay2(swarm(4.6, .7), 23.0, .22)
for k in range(8): lay(K.mix((thump(.22, 92, 34, 14, .5), 0, 1), (crunch(.2, 50, 300, 1900), .02, .35)), 23.35 + .56 * k, .34, .25 if k % 2 else -.25)
for k, d in enumerate((2, 3, 4.7)): x = psi(4.6, 55 * (1, 1.5, 2)[k], 1.35, 1.6); lay(x * curve(len(x), (0, .1), (.7, .6), (1, 1)) ** 1.5, 23.4, .24, (-.4, .4, 0)[k])
x = horn_low(3.6, 36.7); lay(x * curve(len(x), (0, .4), (.8, 1), (1, .9)), 24.3, .34); lay(slower(cry(2.4, [(0, 40), (.6, 78), (1, 96)], [([(0, 260), (1, 760)], 160, 1), ([(0, 900), (1, 2100)], 320, .5)], .9, .5, .9, .06, 4, .3, .05, -4), 1.2), 24.9, .40)
x = whoosh(2.4, [(0, 160), (.85, 2400), (1, 6500)], .8, .92, .02); lay(x, 25.75, .75)
# 7. nothing. And then, one voice alone
i = int(28.15 * SR); g = np.ones(N); g[i:] = np.maximum(0, 1 - np.arange(N - i) / (.05 * SR)); L *= g; Rr *= g
lay(boom(1.6), 28.18, .62); n = int(3.2 * SR); lay(np.sin(2 * pi * 3150 * np.arange(n) / SR) * env(n, .01, .9), 28.2, .030)
lay(cave(K.regent_call(), .9, 2.6, 2400), 29.75, .42); lay(thump(.4, 58, 34, 9, .1), 29.0, .26); lay(thump(.4, 56, 34, 9, .1), 29.17, .18); lay(thump(.4, 58, 34, 9, .1), 30.9, .22); lay(thump(.4, 56, 34, 9, .1), 31.07, .15)

x = np.stack([L, Rr], 1)
# one room for all, and loud without breaking
ir = np.stack([band(noise(int(1.5 * SR)), 200, 3600) * np.exp(-np.arange(int(1.5 * SR)) / SR * 4.2) for _ in range(2)], 1)
from scipy.signal import fftconvolve
wet = np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1); i28 = int(28.2 * SR); wet[i28:] *= np.exp(-np.arange(N - i28) / SR * 9)[:, None]
x = x + wet / (np.abs(wet).max() + 1e-9) * np.abs(x).max() * .10
x = np.tanh(x / np.percentile(np.abs(x), 99.7) * .85) * .92
f = wave.open(sys.argv[2], 'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32000).astype('<i2').tobytes()); f.close()
print(round(N / SR, 2), 's', 'rms', np.round([np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) for a, b in zip(CUTS, CUTS[1:])], 3))
