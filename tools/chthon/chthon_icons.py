"""The icons of the abilities, drawn from shapes: mods/nucleo_profundo_mod/textures/abilities/<name>.dds"""
import io
import math
import os
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 512
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mods', 'nucleo_profundo_mod', 'textures', 'abilities'))


def dds(path, a):
    """Channels 0-1 to DXT5 with every mip level."""
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
    w, h = im.size
    data, lv = b'', 0
    while True:
        b = io.BytesIO()
        ww, hh = im.size
        im.resize((max(4, ww), max(4, hh)), Image.BOX).save(b, 'DDS', pixel_format='DXT5')
        data += b.getvalue()[128:]
        lv += 1
        if ww == hh == 1:
            break
        im = im.resize((max(1, ww // 2), max(1, hh // 2)), Image.BOX)
    head = struct.pack('<4s7I44x', b'DDS ', 124, 0xA1007, h, w, (w // 4) * (h // 4) * 16, 0, lv)
    head += struct.pack('<2I4s5I', 32, 4, b'DXT5', 0, 0, 0, 0, 0) + struct.pack('<5I', 0x401008, 0, 0, 0, 0)
    open(path, 'wb').write(head + data)


SLAG, SPORE, STONE, FLESH = ((255, 150, 60), (255, 70, 16)), ((190, 255, 120), (74, 190, 50)), ((150, 235, 255), (40, 140, 200)), ((255, 170, 150), (190, 50, 50))


def pt(a, r, c=(256, 256)): return c[0] + math.sin(math.radians(a)) * r, c[1] - math.cos(math.radians(a)) * r


def curve(p, n=24):
    """Smooth closed or open line through the points."""
    out = []
    for k in range(len(p) - 1):
        a, b, c, d = p[max(0, k - 1)], p[k], p[k + 1], p[min(len(p) - 1, k + 2)]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in (0, 1)))
    return out + [tuple(p[-1])]


def horn(d, base, tip, w, bend=0, fill=255):
    """A curved spike from `base` to `tip`."""
    bx, by = base; tx, ty = tip; dx, dy = tx - bx, ty - by; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
    m = ((bx + tx) / 2 + nx * bend, (by + ty) / 2 + ny * bend)
    d.polygon(curve([(bx + nx * w, by + ny * w), (m[0] + nx * w * .62, m[1] + ny * w * .62), tip]) + curve([tip, (m[0] - nx * w * .62, m[1] - ny * w * .62), (bx - nx * w, by - ny * w)]), fill=fill)


def disc(d, c, r, fill=255): d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=fill)


def ring(d, c, r, w, a0=0, a1=360): d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), a0, a1, fill=255, width=w)


def devour(d):
    for k in range(-3, 4):                                     # two rows of teeth closing
        x = 256 + k * 54; y = 96 + abs(k) ** 1.7 * 9
        horn(d, (x, y), (256 + k * 47, y + 130), 27); horn(d, (x, 512 - y), (256 + k * 47, 512 - y - 130), 27)
    d.polygon([(214, 256), (240, 226), (286, 232), (300, 262), (270, 288), (226, 282)], fill=255)


def hunt(d):
    ring(d, (256, 256), 158, 26, -70, 40); ring(d, (256, 256), 158, 26, 110, 220)
    for a in (0, 180):
        e = pt(a + 128, 158); q = pt(a + 128 + 14, 158); t = pt(a + 170, 160)
        d.polygon([pt(a + 130, 108), pt(a + 130, 208), pt(a + 164, 156)], fill=255)
    for k in (-1, 0, 1): horn(d, (256 + k * 52 + 26, 168 + abs(k) * 14), (256 + k * 52 - 30, 344 - abs(k) * 14), 17, 14)


def charge(d):
    d.polygon(curve([(196, 408), (150, 300), (176, 214), (256, 184), (336, 214), (362, 300), (316, 408), (256, 436), (196, 408)]), fill=255)
    horn(d, (180, 236), (84, 66), 40, -56); horn(d, (332, 236), (428, 66), 40, 56)
    horn(d, (256, 250), (256, 96), 26)
    for s in (-1, 1): d.polygon([(256 + s * 34, 306), (256 + s * 82, 278), (256 + s * 76, 318)], fill=0)
    d.line([(222, 384), (290, 384)], fill=0, width=14)


def burst(d):
    for k in range(12):
        r = 214 if k % 2 == 0 else 160
        horn(d, pt(k * 30, 104), pt(k * 30, r), 22 if k % 2 == 0 else 16)
    disc(d, (256, 256), 92); disc(d, (256, 256), 62, 0); disc(d, (256, 256), 40)


def bloom(d):
    for k in range(6):
        c = pt(k * 60, 112); d.polygon(curve([pt(k * 60 - 34, 62), pt(k * 60 - 24, 150), pt(k * 60, 208), pt(k * 60 + 24, 150), pt(k * 60 + 34, 62), pt(k * 60 - 34, 62)]), fill=255)
    disc(d, (256, 256), 76, 0); d.rounded_rectangle((236, 200, 276, 312), 8, fill=255); d.rounded_rectangle((200, 236, 312, 276), 8, fill=255)


def fog(d):
    for c, r in (((256, 178), 92), ((170, 214), 70), ((342, 214), 70), ((214, 250), 70), ((300, 250), 70)): disc(d, c, r)
    for k, (x0, x1) in enumerate(((104, 408), (150, 440), (90, 350))):
        y = 330 + k * 46
        d.line(curve([(x0, y), (x0 + (x1 - x0) * .25, y - 14), (x0 + (x1 - x0) * .5, y), (x0 + (x1 - x0) * .75, y + 14), (x1, y)]), fill=255, width=22, joint='curve')
    for x, y in ((214, 196), (298, 196)): d.polygon(curve([(x - 34, y), (x, y - 20), (x + 34, y), (x, y + 20), (x - 34, y)]), fill=0)


def ambush(d):
    for s in (-1, 1):
        d.polygon(curve([(256 + s * 8, 78), (256 + s * 120, 150), (256 + s * 172, 290), (256 + s * 150, 430)]) + curve([(256 + s * 150, 430), (256 + s * 96, 350), (256 + s * 56, 260), (256 + s * 8, 190)]), fill=255)
        d.polygon(curve([(256 + s * 14, 296), (256 + s * 46, 268), (256 + s * 84, 288), (256 + s * 46, 306), (256 + s * 14, 296)]), fill=255)
        horn(d, (256 + s * 60, 340), (256 + s * 14, 446), 20, s * 20)


def seed(d):
    for a, r in ((-62, 176), (-31, 198), (0, 206), (31, 198), (62, 176)):
        b = pt(a * .5, 40, (256, 356)); t = pt(a, r + 60, (256, 396)); d.line(curve([(256 + a * 1.1, 392), ((256 + a * 1.1 + t[0]) / 2 + a * .2, (392 + t[1]) / 2), t]), fill=255, width=16); disc(d, t, 32 if a % 62 else 26)
    d.polygon(curve([(96, 420), (170, 384), (256, 372), (342, 384), (416, 420), (256, 446), (96, 420)]), fill=255)


def petrify(d):
    d.polygon(curve([(72, 256), (160, 160), (256, 128), (352, 160), (440, 256), (352, 352), (256, 384), (160, 352), (72, 256)]), fill=255)
    disc(d, (256, 256), 96, 0); d.polygon(curve([(256, 170), (286, 256), (256, 342), (226, 256), (256, 170)]), fill=255)
    for p in ([(98, 236), (138, 220), (150, 190)], [(414, 236), (374, 220), (362, 190)], [(180, 352), (190, 322), (170, 300)], [(332, 352), (322, 322), (342, 300)]): d.line(p, fill=0, width=10)
    for a in (-46, 0, 46): horn(d, pt(a, 164), pt(a, 224), 15)


def roar(d):
    d.polygon(curve([(92, 226), (128, 142), (214, 120), (268, 168), (212, 214), (262, 256), (212, 298), (268, 344), (214, 392), (128, 370), (92, 286), (92, 226)]), fill=255)
    for y0, y1 in ((168, 214), (344, 298)): horn(d, (246, y0), (226, y1 + (14 if y0 < 256 else -14)), 14, 0, 255)
    for r, w in ((74, 20), (130, 22), (188, 24)): ring(d, (236, 256), r + 20, w, -38, 38)


ICONS = {'Devour': (devour, FLESH), 'Hunt': (hunt, FLESH), 'Charge': (charge, SLAG), 'Burst': (burst, SLAG), 'Bloom': (bloom, SPORE), 'Fog': (fog, SPORE), 'Ambush': (ambush, FLESH), 'Seed': (seed, SPORE), 'Petrify': (petrify, STONE), 'Roar': (roar, SLAG)}
os.makedirs(OUT, exist_ok=True)
for name, (fn, (hi, lo)) in ICONS.items():
    m = Image.new('L', (S, S), 0); fn(ImageDraw.Draw(m)); m = m.filter(ImageFilter.GaussianBlur(1.5))
    y, x = np.mgrid[0:S, 0:S] / S
    back = np.stack([np.clip(34 - 20 * np.hypot(x - .5, y - .45) + v, 0, 255) for v in (4, -2, -5)], -1) * 1.0
    glow = np.asarray(m.filter(ImageFilter.GaussianBlur(34)), float)[..., None] / 255
    ink = np.array(hi) * (1 - y[..., None]) + np.array(lo) * y[..., None]
    a = np.asarray(m, float)[..., None] / 255
    rgb = (back + glow * np.array(lo) * .55) * (1 - a) + ink * a
    im = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')).convert('RGBA'); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, S - 1, S - 1), outline=(107, 82, 54, 255), width=16); d.rectangle((16, 16, S - 17, S - 17), outline=(10, 8, 7, 255), width=8)
    dds(f'{OUT}/{name}.dds', np.asarray(im.resize((64, 64), Image.LANCZOS), float) / 255)
print(len(ICONS), 'icons')
