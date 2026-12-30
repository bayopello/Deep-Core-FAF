"""The icons of the abilities, drawn from shapes: mods/the_chthon/textures/abilities/<name>.dds"""
import io
import math
import os
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 512
OUT = os.path.join(os.environ.get('CHTHON_MOD') or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mods', 'the_chthon')), 'textures', 'abilities')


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


def sporerain(d):
    for x, y, r in ((150, 214, 40), (256, 150, 52), (362, 236, 40)):          # three pods coming down
        d.polygon(curve([(x - r, y), (x - r * .55, y - r * 1.5), (x + 4, y - r * 2.6), (x + r * .55, y - r * 1.5), (x + r, y), (x, y + r), (x - r, y)]), fill=255)
        disc(d, (x, y), r); disc(d, (x, y), r * .46, 0)
    d.polygon(curve([(70, 420), (150, 372), (256, 356), (362, 372), (442, 420), (256, 452), (70, 420)]), fill=255)
    for x, t in ((130, 330), (206, 300), (306, 300), (382, 330)): d.line([(x, 392), (x + (x - 256) * .10, t)], fill=255, width=14); disc(d, (x + (x - 256) * .10, t), 20)


# -- what the commander can become, and what she can grow ------------------------------

def hunter(d):
    for a, t in ((-1, 80), (1, 80), (-1, 190), (1, 190)):
        horn(d, (256 + a * 60, 300 + t * .4), (256 + a * (190 - t * .25), 90 + t * .9), 30, a * 60)
    d.polygon([(256, 150), (310, 250), (256, 420), (202, 250)], fill=255)
    for a in (-1, 1): disc(d, (256 + a * 24, 250), 12, 0)


def mother(d):
    d.pieslice((110, 90, 402, 330), 180, 360, fill=255)
    d.rectangle((232, 200, 280, 330), fill=255)
    for x, y, r in ((160, 390, 44), (256, 410, 54), (352, 390, 44)): disc(d, (x, y), r); disc(d, (x, y - 6), r * .45, 0)


def plague(d):
    for a in (-1, 1):
        d.polygon([(256 + a * 40, 300), (256 + a * 150, 120), (256 + a * 196, 150), (256 + a * 92, 330)], fill=255)
        d.polygon([(256 + a * 120, 130), (256 + a * 150, 70), (256 + a * 232, 120), (256 + a * 206, 172)], fill=255)
    disc(d, (256, 350), 84); disc(d, (256, 350), 36, 0)
    for x, y, r in ((150, 420, 20), (366, 424, 26), (256, 190, 22), (210, 110, 14), (300, 90, 16)): disc(d, (x, y), r)


def elder(d):
    d.polygon(curve([(256, 440), (150, 330), (180, 210), (256, 150)]) + curve([(256, 150), (332, 210), (362, 330), (256, 440)]), fill=255)
    horn(d, (256, 170), (180, 60), 22, 20); horn(d, (256, 170), (332, 60), 22, -20); horn(d, (256, 170), (256, 40), 22)
    ring(d, (256, 310), 50, 18)


def blades(d):
    for x in (150, 250, 350): horn(d, (x - 40, 430), (x + 90, 90), 40, -70)


def bloodlust(d):
    d.polygon(curve([(256, 60), (150, 240), (140, 330), (190, 420), (256, 440)]) + curve([(256, 440), (322, 420), (372, 330), (362, 240), (256, 60)]), fill=255)
    for a in (-1, 1): horn(d, (256 + a * 80, 250), (256 + a * 14, 360), 22, a * 16, 0)


def plates(d):
    for k, y in enumerate((110, 215, 320)):
        w = 170 - 22 * k
        d.polygon([(256 - w, y), (256, y - 44), (256 + w, y), (256 + w - 24, y + 66), (256, y + 104), (256 - w + 24, y + 66)], fill=255)


def tendons(d):
    d.line(curve([(130, 420), (220, 330), (170, 230), (256, 150), (380, 90)]), fill=255, width=46, joint='curve')
    d.polygon([(330, 50), (440, 66), (392, 168)], fill=255)
    for x, y in ((130, 420), (195, 285), (205, 190)): disc(d, (x, y), 40)
    for x, y in ((130, 420), (195, 285)): disc(d, (x, y), 15, 0)


def soil(d):
    d.polygon([(70, 330), (442, 330), (400, 430), (112, 430)], fill=255)
    for x, t in ((150, 130), (256, 80), (362, 140)): d.rectangle((x - 13, t + 40, x + 13, 330), fill=255); d.pieslice((x - 60, t, x + 60, t + 110), 180, 360, fill=255)


def jelly(d):
    disc(d, (256, 290), 130); d.polygon([(256, 70), (330, 210), (182, 210)], fill=255)
    disc(d, (256, 300), 76, 0); disc(d, (256, 300), 40)


def brood(d):
    for x, y, r in ((256, 160, 74), (160, 320, 74), (352, 320, 74)): disc(d, (x, y), r); horn(d, (x - 30, y + 20), (x + 6, y - 40), 14, 8, 0); horn(d, (x + 30, y + 20), (x - 6, y - 40), 14, -8, 0)


def barrels(d):
    for y in (150, 290):
        d.polygon([(70, y + 20), (360, y), (360, y + 74), (70, y + 56)], fill=255); d.polygon([(360, y - 24), (440, y - 50), (440, y + 124), (360, y + 98)], fill=255)


def virulence(d):
    disc(d, (256, 256), 96)
    for k in range(10):
        a = 36 * k; d.line((pt(a, 90), pt(a, 170 + 20 * (k % 2))), fill=255, width=20); disc(d, pt(a, 176 + 20 * (k % 2)), 24)
    for c, r in (((230, 240), 22), ((286, 280), 16), ((276, 222), 12)): disc(d, c, r, 0)


def bark(d):
    d.polygon([(170, 440), (190, 250), (120, 130), (200, 190), (240, 70), (268, 190), (370, 110), (320, 260), (344, 440)], fill=255)
    for x in (222, 262, 302): d.line((x, 420, x - 8, 270), fill=0, width=12)


def miasma(d):
    for x, y, r in ((170, 300, 84), (270, 250, 100), (360, 320, 76), (250, 350, 80)): disc(d, (x, y), r)
    for x in (170, 256, 342): d.line(curve([(x, 160), (x + 26, 120), (x - 10, 84), (x + 16, 44)]), fill=255, width=20)


def pounce(d):
    d.line(curve([(80, 400), (150, 180), (290, 110), (400, 250)]), fill=255, width=34)
    d.polygon([(346, 236), (456, 220), (424, 344)], fill=255)
    for a in range(-60, 61, 30): horn(d, pt(180 + a, 40, (400, 400)), pt(180 + a, 96, (400, 380)), 14)


def litter(d):
    for x, y, r in ((150, 330, 66), (270, 370, 74), (380, 310, 58)): disc(d, (x, y), r); disc(d, (x, y - 8), r * .42, 0)
    d.pieslice((90, 60, 430, 330), 200, 340, fill=255); d.pieslice((140, 120, 380, 330), 195, 345, fill=0)


def blight(d):
    for x, y in ((120, 110), (256, 70), (392, 110)): d.line((x, y, 256 + (x - 256) * .5, 300), fill=255, width=26); disc(d, (256 + (x - 256) * .5, 300), 34)
    d.ellipse((70, 340, 442, 440), fill=255); d.ellipse((130, 362, 382, 418), fill=0)


GROWN = {'hunter': (hunter, FLESH), 'mother': (mother, SLAG), 'plague': (plague, SPORE), 'elder': (elder, SPORE), 'blades': (blades, FLESH), 'bloodlust': (bloodlust, FLESH), 'plates': (plates, STONE), 'tendons': (tendons, SLAG), 'soil': (soil, SPORE),
         'jelly': (jelly, SLAG), 'brood': (brood, SLAG), 'barrels': (barrels, SLAG), 'virulence': (virulence, SPORE), 'bark': (bark, STONE), 'miasma': (miasma, SPORE)}
ICONS = {'Pounce': (pounce, FLESH), 'Litter': (litter, SLAG), 'GreatLitter': (litter, SLAG), 'Blight': (blight, SPORE), 'Devour': (devour, FLESH), 'Hunt': (hunt, FLESH), 'Charge': (charge, SLAG), 'Burst': (burst, SLAG), 'Bloom': (bloom, SPORE), 'Fog': (fog, SPORE), 'Ambush': (ambush, FLESH), 'Seed': (seed, SPORE), 'SporeRain': (sporerain, SPORE), 'Petrify': (petrify, STONE), 'Roar': (roar, SLAG)}


def draw(fn, hi, lo, border=(107, 82, 54), light=1.0):
    m = Image.new('L', (S, S), 0); fn(ImageDraw.Draw(m)); m = m.filter(ImageFilter.GaussianBlur(1.5))
    y, x = np.mgrid[0:S, 0:S] / S
    back = np.stack([np.clip(34 - 20 * np.hypot(x - .5, y - .45) + v, 0, 255) for v in (4, -2, -5)], -1) * light
    glow = np.asarray(m.filter(ImageFilter.GaussianBlur(34)), float)[..., None] / 255
    ink = np.array(hi) * (1 - y[..., None]) + np.array(lo) * y[..., None]
    a = np.asarray(m, float)[..., None] / 255
    rgb = (back + glow * np.array(lo) * .55 * light) * (1 - a) + ink * a * min(1.15, .5 + .5 * light)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype('uint8')).convert('RGBA'); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, S - 1, S - 1), outline=(*border, 255), width=16); d.rectangle((16, 16, S - 17, S - 17), outline=(10, 8, 7, 255), width=8)
    return np.asarray(im.resize((64, 64), Image.LANCZOS), float) / 255


os.makedirs(OUT, exist_ok=True)
for name, (fn, (hi, lo)) in ICONS.items():
    dds(f'{OUT}/{name}.dds', draw(fn, hi, lo))
# the ones of the commander, where the game looks for them, in its four states
UPS = os.path.join(OUT, '..', 'ui', 'common', 'game', 'chthon-enhancements')
os.makedirs(UPS, exist_ok=True)
for name, (fn, (hi, lo)) in GROWN.items():
    for state, border, light in (('up', (107, 82, 54), 1.0), ('over', (255, 190, 120), 1.7), ('down', (255, 150, 60), .7), ('sel', (150, 235, 120), 1.35)):
        dds(f'{UPS}/{name}_btn_{state}.dds', draw(fn, hi, lo, border, light))
print(len(ICONS), 'icons and', len(GROWN), 'improvements')
