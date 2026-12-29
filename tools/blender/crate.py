"""The ore crate: what the first expedition left packed. Reclaim it for mass.

    ns = runpy.run_path('.../crate.py'); ob, rig, tris = ns['build'](); ns['export'](ob, rig, folder)
"""
import math
import os
import random
import bpy
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 'chthon.py'), encoding='utf-8').read(), 'chthon.py', 'exec'))
NAME = 'NP_Crate'


def slab(b, y0, y1, w0, d0, w1, d1, mat, cut=.05, caps=(True, True), c=(0, 0)):
    """A box with its corners cut, from half sizes (w0, d0) at y0 to (w1, d1) at y1."""
    def ring(y, w, d, k):
        return [(c[0] + x, y, c[1] + z) for x, z in ((w - k, d), (w, d - k), (w, -d + k), (w - k, -d), (-w + k, -d), (-w, -d + k), (-w, d - k), (-w + k, d))]
    e = min(cut, (y1 - y0) * .3)
    b.loft([ring(y0, w0 - e, d0 - e, cut), ring(y0 + e, w0, d0, cut), ring(y1 - e, w1, d1, cut), ring(y1, w1 - e, d1 - e, cut)][::1], mat, caps)


def beam(b, a, z, w, h, mat):
    """A square bar from a to z."""
    a, z = V(a), V(z)
    x, y, d = b.frame(z - a, (0, 1, 0) if abs((z - a).normalized().y) < .9 else (0, 0, 1))
    def ring(p, k):
        return [p + x * (i * w * k) + y * (j * h * k) for i, j in ((1, .55), (.55, 1), (-.55, 1), (-1, .55), (-1, -.55), (-.55, -1), (.55, -1), (1, -.55))]
    q = (z - a).normalized() * min(w, h) * .5
    b.loft([ring(a, .75), ring(a + q, 1), ring(z - q, 1), ring(z, .75)], mat)


def build():
    stage(NAME)
    b = Builder(NAME)
    b.fine = False
    b.add_bone('Crate', (0, 0, 0), (0, .4, 0))
    b.use('Crate')
    # two skids: machines dragged it down here
    for x in (-.62, .62):
        beam(b, (x, .075, -.98), (x, .075, .98), .10, .075, 'dark')
        for z in (-.55, 0, .55):
            beam(b, (x, .10, z - .12), (x, .10, z + .12), .15, .07, 'steel')
    # the hull opens upwards, like a hopper
    slab(b, .14, .30, .78, .64, .84, .70, 'dark', .10)
    slab(b, .27, .82, .82, .68, .97, .83, 'steel', .12, (True, True))
    # ribs, and between them slots where the ore shows
    for s in (-1, 1):
        for z in (-.62, -.21, .21, .62):
            beam(b, (s * .855, .24, z * .92), (s * 1.015, .84, z), .075, .055, 'dark')
        for z in (-.415, 0, .415):
            y0, y1 = .42, .68
            x0, x1 = .862 + (y0 - .27) * .272, .862 + (y1 - .27) * .272
            b.loft([[(s * (x0 + .012), y0, z - .11), (s * (x0 + .012), y0, z + .11), (s * (x0 - .04), y0, z + .11), (s * (x0 - .04), y0, z - .11)][::s],
                    [(s * (x1 + .012), y1, z - .11), (s * (x1 + .012), y1, z + .11), (s * (x1 - .04), y1, z + .11), (s * (x1 - .04), y1, z - .11)][::s]], 'ore')
    # both ends: warning stripes and a plate
    for s in (-1, 1):
        for k in range(-2, 3):
            x = k * .27
            y0, y1 = .40, .62
            z = lambda y: s * (.712 + (y - .27) * .272)
            r = lambda y, o: [(x + o - .062, y, z(y) + s * .022), (x + o + .062, y, z(y) + s * .022), (x + o + .062, y, z(y) - s * .03), (x + o - .062, y, z(y) - s * .03)][::-s]
            b.loft([r(y0, -.07), r(y1, .07)], 'hazard')
        beam(b, (-.80, .335, s * .745), (.80, .335, s * .745), .035, .03, 'dark')
        beam(b, (-.86, .70, s * .845), (.86, .70, s * .845), .035, .03, 'dark')
    # rim
    for s in (-1, 1):
        beam(b, (-1.02, .86, s * .84), (1.02, .86, s * .84), .085, .085, 'steel')
        beam(b, (s * .99, .86, -.86), (s * .99, .86, .86), .085, .085, 'steel')
        for t in (-1, 1):
            # corner irons, leaning with the hull, and an eye to lift it by
            beam(b, (s * .84, .13, t * .70), (s * 1.02, .97, t * .87), .115, .115, 'dark')
            curve(b, [(s * .93, .94, t * .79), (s * .95, 1.09, t * .80), (s * 1.05, 1.13, t * .89), (s * 1.12, 1.03, t * .96), (s * 1.08, .92, t * .92)], [.030] * 5, 'steel', 4)
    # the load
    slab(b, .70, .85, .88, .74, .84, .70, 'dark', .1, (False, True))
    rnd = random.Random(7)
    lumps = []
    for k in range(900):
        x, z = rnd.uniform(-.80, .80), rnd.uniform(-.66, .66)
        r = rnd.uniform(.13, .23)
        if all((x - p) ** 2 + (z - q) ** 2 > ((r + t) * .60) ** 2 for p, q, t in lumps):
            lumps.append((x, z, r))
        if len(lumps) >= 27:
            break
    for x, z, r in lumps:
        h = .87 + .30 * max(0, 1 - (x / .85) ** 2 - (z / .72) ** 2)
        d = V((rnd.uniform(-.7, .7) + x * .6, 1, rnd.uniform(-.7, .7) + z * .6))
        n = rnd.choice((5, 6))
        c = V((x, h - r * .3, z))
        X, Y, Z = b.frame(d)
        t0 = rnd.uniform(0, 6)
        def ring(k, y):
            return [c + (X * math.cos(w) + Y * math.sin(w)) * r * k * rnd.uniform(.82, 1.12) + Z.normalized() * r * y for w in (t0 + 2 * math.pi * j / n for j in range(n))]
        b.loft([ring(.80, -.8), ring(1.05, -.1), ring(.72, .62), ring(.30, .92)], 'ore' if rnd.random() < .74 else 'dark')
    ob, rig = b.finish()
    return ob, rig, sum(len(p.vertices) - 2 for p in ob.data.polygons)


def export(ob, rig, folder, size=512, samples=24):
    unwrap(ob, size)
    rig.data.pose_position = 'REST'
    for ch, im in bake(ob, size, samples).items():
        im.filepath_raw = os.path.join(folder, f'{NAME}_{ch.lower()}.png')
        im.file_format = 'PNG'
        im.save()
        im.pack()
    out = [write_scm(ob, rig, os.path.join(folder, f'{NAME}_lod0.scm'))]
    far = light_copy(ob, rig, .35)
    out.append(write_scm(far, rig, os.path.join(folder, f'{NAME}_lod1.scm')))
    return out
