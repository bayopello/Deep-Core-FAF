"""The frames, finished: bloom, shafts of light, smoke, a bit of grain and the words.

    python post.py <folder with the frames> <folder for the finished ones> [shot ...]
"""
import os, sys, glob
import numpy as np, cv2
SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1280, 544, 24
FONT = os.environ.get('FILM_FONT', '')
R = np.random.default_rng(4)


def cloud(n=1024, cells=5, keep=.55, seed=1):
    """Noise that repeats."""
    r = np.random.default_rng(seed); t = np.zeros((n, n), np.float32); a, tot = 1., 0.
    while cells < n / 4:
        g = r.random((cells, cells)).astype(np.float32); g = np.pad(g, 3, 'wrap')
        k = n / cells; b = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); o = int(3 * k); t += cv2.resize(b[o:o + int(cells * k), o:o + int(cells * k)], (n, n)) * a
        tot += a; a *= keep; cells *= 2
    t /= tot; return np.clip((t - t.min()) / (t.max() - t.min()), 0, 1)


SMOKE = [cloud(seed=2), cloud(cells=8, seed=5)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def smoke(k, sx, sy, zoom, t):
    s = SMOKE[k]; n = s.shape[0]
    return cv2.remap(s, ((xx / zoom + sx * t) % n).astype(np.float32), ((yy / zoom * 1.7 + sy * t) % n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def shafts(x, src, reach=.55, steps=22):
    """Light pulled away from where it comes."""
    s = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA); out = np.zeros_like(s); h, w = s.shape[:2]
    cx, cy = src[0] * w, src[1] * h
    for i in range(steps):
        k = 1 + reach * i / steps
        M = np.float32([[k, 0, cx - k * cx], [0, k, cy - k * cy]]); out += cv2.warpAffine(s, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (1 - i / steps)
    return cv2.resize(cv2.GaussianBlur(out / steps * 2, (0, 0), 2), (W, H), interpolation=cv2.INTER_CUBIC)


#          the light (x, y), shafts, smoke (how much, colour), contrast
LOOK = {'shot1': ((.66, .48), .30, .34, (.98, .66, .50)), 'shot2': ((.66, .48), .26, .46, (.95, .58, .45)), 'shot3': ((.62, .44), .34, .40, (.98, .62, .46)), 'shot4': ((.70, .46), .26, .26, (.98, .66, .52)),
        'shot5': ((.52, .45), .50, .42, (.62, .86, .92)), 'shot6': ((.50, .44), .55, .34, (.72, .95, .98))}


def words(img, text, a, y=.875, size=20, gap=3.2):
    """Small letters, well apart, as in the films of the game."""
    if a <= 0: return img
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(FONT, size)
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); w = sum(d.textlength(c, font=f) + gap for c in text) - gap; x = (W - w) / 2
    for c in text: d.text((x, H * y), c, font=f, fill=255); x += d.textlength(c, font=f) + gap
    m = np.asarray(im, np.float32)[..., None] / 255 * a; g = np.clip(cv2.GaussianBlur(m, (0, 0), 3) * 1.5 + cv2.GaussianBlur(m, (0, 0), 12) * 1.6, 0, 1)[..., None] * .62
    return img * (1 - g) * (1 - m) + m


def finish(p, shot, n, total):
    x = cv2.imread(p)[..., ::-1].astype(np.float32) / 255
    if x.shape[:2] != (H, W): x = cv2.resize(x, (W, H), interpolation=cv2.INTER_CUBIC)
    src, sh, sm, col = LOOK[shot]
    t = n
    v = np.clip((yy / H - .30) / .7, 0, 1)
    a = np.clip(smoke(0, 1.3, .15, 1.5, t) * 1.6 - .62, 0, 1) * (.25 + .75 * v) * sm; b = np.clip(smoke(1, 3.4, .3, 2.2, t) * 1.7 - .75, 0, 1) * v * sm * .9
    for q in (a, b): x = x * (1 - q[..., None]) + np.array(col, np.float32) * q[..., None]
    lum = x.max(-1, keepdims=True); hot = x * np.clip((lum - .90) / .10, 0, 1) ** 1.5
    bloom = cv2.GaussianBlur(hot, (0, 0), 6) * .16 + cv2.GaussianBlur(cv2.resize(hot, (W // 4, H // 4)), (0, 0), 14).repeat(4, 0).repeat(4, 1)[:H, :W] * .22
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(bloom, 0, 1))
    ray = shafts(np.clip((x - .80) / .20, 0, 1) ** 2, src)
    x = 1 - (1 - x) * (1 - np.clip(ray * sh, 0, 1))
    r = np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .8); x *= (1 - .55 * np.clip(r - .22, 0, 1) ** 1.4)[..., None]
    x = np.clip(x, 0, 1); x = x * x * (3 - 2 * x) * .60 + x * .40
    x += R.normal(0, .010, (H, W, 1))
    return x


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    k = 0
    shots = sys.argv[3:] or list(LOOK)
    for s in shots:
        F = sorted(glob.glob(f'{SRC}/{s}/*.png'))
        for n, p in enumerate(F):
            q = f'{OUT}/{s}_{n:04d}.png'
            if os.path.exists(q): continue
            x = finish(p, s, n, len(F))
            if s == 'shot1':
                x *= min(1, n / 26)
                x = words(x, 'SERAPHIM SPACE. THE ENDLESS WAR.', np.clip((n - 40) / 14, 0, 1) * np.clip((len(F) - 12 - n) / 12, 0, 1))
            if s == 'shot6': x = x + (1 - x) * np.clip((n - len(F) + 26) / 22, 0, 1) ** 1.6
            cv2.imwrite(q, (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])
        print(s, len(F))
    if not sys.argv[3:]:            # white, black, and the name
        for n in range(4 * FPS):
            t = n / FPS
            x = np.ones((H, W, 3), np.float32) * np.clip(1 - (t - .15) / 1.0, 0, 1) ** 2
            g = np.exp(-(((xx / W - .5) / .30) ** 2 + ((yy / H - .52) / .16) ** 2)); a = np.clip((t - 1.3) / .8, 0, 1) * np.clip((3.9 - t) / .5, 0, 1)
            sm = np.clip(smoke(0, 1.2, .1, 1.6, n) * 1.5 - .5, 0, 1); x = x + (g * sm * a * .55)[..., None] * np.array([1, .42, .16], np.float32)
            x = words(np.clip(x, 0, 1), 'THE CHTHON', a, .455, 54, 16)
            cv2.imwrite(f'{OUT}/shot7_{n:04d}.png', (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])
