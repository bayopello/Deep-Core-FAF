"""The emblem of the faction, for the lobby: a crown of horns over an open jaw.
mods/the_chthon/textures/faction/"""
import io
import math
import os
import struct
import sys
import numpy as np
from PIL import Image, ImageDraw

S = 720
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mods', 'the_chthon', 'textures', 'faction'))


def dds(path, im):
    """Uncompressed 32 bits: small and with soft edges."""
    a = np.asarray(im.convert('RGBA'))
    h, w = a.shape[:2]
    head = struct.pack('<4s7I44x', b'DDS ', 124, 0x100F, h, w, w * 4, 0, 0) + struct.pack('<2I4s5I', 32, 0x41, b'\0\0\0\0', 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000) + struct.pack('<5I', 0x1000, 0, 0, 0, 0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(head + a[..., [2, 1, 0, 3]].tobytes())


def horn(d, base, ctrl, tip, w, fill=255):
    B, C, T = (np.array(p, float) for p in (base, ctrl, tip))
    left, right = [], []
    for i in range(41):
        t = i / 40
        p = (1 - t) ** 2 * B + 2 * t * (1 - t) * C + t * t * T
        v = 2 * (1 - t) * (C - B) + 2 * t * (T - C)
        n = np.array([-v[1], v[0]]) / np.hypot(*v)
        q = w * (1 - t) ** .75
        left.append(tuple(p + n * q)); right.append(tuple(p - n * q))
    d.polygon(left + right[::-1], fill=fill)


def shape():
    m = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(m)
    c = S / 2
    for a, l, w in ((0, 330, 34), (30, 300, 32), (-30, 300, 32), (62, 250, 30), (-62, 250, 30)):
        r = math.radians(a)
        o = (c + math.sin(r) * 70, 400 - math.cos(r) * 70)
        t = (c + math.sin(r) * l, 400 - math.cos(r) * l)
        k = (c + math.sin(r * .82) * l * .62, 400 - math.cos(r * .82) * l * .62)
        horn(d, o, k, t, w)
    for s in (-1, 1):
        horn(d, (c + s * 62, 425), (c + s * 250, 470), (c + s * 46, 690), 46)
    d.ellipse((c - 66, 334, c + 66, 466), fill=0)
    d.polygon([(c, 330), (c + 52, 400), (c, 505), (c - 52, 400)], fill=255)
    return m


M = shape()


def emblem(size, col, alpha=1.0, pad=.04):
    k = int(size * (1 - 2 * pad))
    a = np.asarray(M.resize((k, k), Image.LANCZOS), float) * alpha
    im = np.zeros((size, size, 4), 'uint8')
    o = (size - k) // 2
    im[..., :3] = col
    im[o:o + k, o:o + k, 3] = a
    return Image.fromarray(im, 'RGBA')


HIVE, PALE, DIM = (255, 122, 40), (255, 214, 170), (120, 84, 62)
for name, size, col in (('small', 18, HIVE), ('icon', 32, HIVE), ('large', 64, HIVE)):
    dds(f'{OUT}/{name}.dds', emblem(size, col))
for k, size in (('s', 60), ('d', 24)):
    for state, col in (('up', HIVE), ('over', PALE if k == 'd' else HIVE), ('dis', DIM)):
        dds(f'{OUT}/chthon/{k}_{state}.dds', emblem(size, col))
emblem(360, HIVE).save('/tmp/look/emblema.png') if os.path.isdir('/tmp/look') else None
print('emblem')
