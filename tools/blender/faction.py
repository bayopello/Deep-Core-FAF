"""The playable Chthon: the queen, the new troops and the buildings.

    ns = runpy.run_path('.../faction.py'); ob, rig = ns['MODELS']['Regent']()

Same parts and materials as brood.py. For now they are designs: no clips yet.
"""
import math
import os
import random
import bpy
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 'chthon.py'), encoding='utf-8').read(), 'chthon.py', 'exec'))
S, C_, PI = math.sin, math.cos, math.pi
FRONT = PI / 2
BARE = False            # True for the game: without what only the pictures need


def begin(name, ident, body):
    B = Beast(name, ident)
    B.b.fine = False
    B.b.add_bone('Body', body, (body[0], body[1], body[2] + .5), ident)
    return B, B.b


def both(b):
    for s, n in ((1, 'L'), (-1, 'R')):
        b.side = s
        yield n
    b.side = 1


# -- more parts ------------------------------------------------------------------------

def petal(b, a, pts, w, mat='iron', th=.05, team=False, c=(0, 0), tip=.12):
    """A curved leaf of armour or fungus going out at the angle `a` (90 degrees is forward).
    pts: (distance from the centre, height) from the root to the tip."""
    u, t = V((C_(a), 0, S(a))), V((-S(a), 0, C_(a)))
    o = V((c[0], 0, c[1]))
    n = len(pts) - 1
    rr, ss = [], []
    for i, (r, y) in enumerate(pts):
        p, q = pts[max(0, i - 1)], pts[min(n, i + 1)]
        d = V((q[0] - p[0], q[1] - p[1], 0)).normalized()
        out = u * -d.y + V((0, d.x, 0))
        if out.dot(u) + out.y * .2 < 0:
            out = -out
        k = w * (.62 + .38 * S(PI * min(1, i / n * 1.25)) if i < n else tip)
        m = o + u * r + V((0, y, 0))
        rr.append([m + t * k, m + t * k * .5 + out * th, m - t * k * .5 + out * th, m - t * k, m - out * th * .5])
        if 0 < i < n or n < 3:
            ss.append([m + t * k * .26 + out * th * .9, m + t * k * .16 + out * th * 1.7, m - t * k * .16 + out * th * 1.7, m - t * k * .26 + out * th * .9])
    b.loft(rr, mat)
    if team and len(ss) > 1:
        b.loft(ss, 'team')


def vine(b, pts, rad, mat='tendon', n=8, up=(0, 0, 1), caps=(True, True)):
    """Like curve(), but it never twists, however it winds."""
    pts = [V(p) for p in pts]
    x = None
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        x = b.frame(d, up)[0] if x is None else (x - d * x.dot(d)).normalized()
        y = d.cross(x)
        rings.append([p + (x * math.cos(w) + y * math.sin(w)) * rad[i] for w in (2 * math.pi * k / n for k in range(n))])
    b.loft(rings, mat, caps)


def smooth(pts, k=4):
    """More points along the same line."""
    pts = [V(p) for p in pts]
    out = []
    for i in range(len(pts) - 1):
        a, p, q, c = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for j in range(k):
            t = j / k
            out.append(.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - c) * t * t + (3 * p - a - 3 * q + c) * t ** 3))
    return out + [pts[-1]]


def scythe(b, P0, P1, P2, k=1.0, teeth=3, steps=9):
    """A blade that curves from P0 to P2."""
    P0, P1, P2 = V(P0), V(P1), V(P2)
    ws = (.10, .155, .175, .18, .175, .16, .13, .085, .01)
    ts = (.075, .070, .060, .052, .045, .038, .030, .020, .005)
    rr = []
    for i in range(steps):
        t = i / (steps - 1)
        c = P0.lerp(P1, t).lerp(P1.lerp(P2, t), t)
        d = (P1 - P0).lerp(P2 - P1, t).normalized()
        side = (P1 - P0).cross(P2 - P1).normalized()
        out = side.cross(d).normalized()
        w, th = ws[i] * k, ts[i] * k
        rr.append([c - out * w * .75, c + side * th, c + out * w, c - side * th])
    b.loft(rr, 'bone')
    side = (P1 - P0).cross(P2 - P1).normalized()
    out = side.cross((P1 - P0).normalized())
    b.lame(P0.lerp(P1, .02), P0.lerp(P1, .5), .15 * k, .13 * k, .05 * k, up=-out, stripe=False)
    for i in range(teeth):
        t = .52 + .13 * i
        c = P0.lerp(P1, t).lerp(P1.lerp(P2, t), t)
        d = (P1 - P0).lerp(P2 - P1, t).normalized()
        o = side.cross(d).normalized()
        b.spike(c + o * .10 * k, c + o * .24 * k, c + o * .30 * k + d * .14 * k, .045 * k, segs=1, n=4)


def hand(b, H, r=.06, fingers=3, mat='bone'):
    H = [V(h) for h in H]
    curve(b, H, [r, r * .92, r * .75], 'tendon', 5)
    b.lame(H[0], H[1], r * 1.7, r * 1.6, r * .3, stripe=False)
    d = (H[2] - H[1]).normalized()
    x, y, _ = b.frame(d)
    for q in range(fingers):
        w = 2 * PI * q / fingers + .5
        o = x * C_(w) + y * S(w)
        b.spike(H[2], H[2] + d * r * 2.2 + o * r * 1.8, H[2] + d * r * 4.6 + o * r * .3, r * .5, mat, segs=2, n=4)


def bead(b, pts, r=.02, beads=(.5, 1), mat='tendon', glow='spore', k=2.4):
    """A thread with drops of light."""
    curve(b, pts, [r * (1 - .5 * i / (len(pts) - 1)) for i in range(len(pts))], mat, 4)
    for q in beads:
        i = q * (len(pts) - 1)
        j = min(int(i), len(pts) - 2)
        p = V(pts[j]).lerp(V(pts[j + 1]), i - j)
        egg(b, p, r * k, glow, (0, 1, 0), 1.3, 5)


def roots(b, n, r0, r1, g, seed=1, mat='tendon', y=.05, a0=0, a1=2 * PI):
    """What holds a building to the ground: roots that go out and sink."""
    R = random.Random(seed)
    for k in range(n):
        a = a0 + (a1 - a0) * (k + R.uniform(.2, .8)) / n
        q = r1 * R.uniform(.75, 1.15)
        bend = R.uniform(-.35, .35)
        pts = []
        for i in range(6):
            t = i / 5
            w = a + bend * t * t
            rr = r0 + (q - r0) * t
            pts.append((C_(w) * rr, y + g * 1.5 * (1 - t) ** 2 + .05 * S(9 * t + k) * (1 - t), S(w) * rr))
        curve(b, pts, [g * (1 - t / 5.4) for t in range(6)], mat, 6)


def mound(b, r, h, seed=2, mat='flesh', n=16, hole=0, lumps=.10):
    """A swollen ground; `hole`: radius of the mouth on top."""
    R = random.Random(seed)
    ph = [R.uniform(0, 6) for _ in range(3)]
    def ring(q, y, k=1.0):
        return [(C_(w) * q * (1 + k * lumps * (S(3 * w + ph[0]) + .6 * S(5 * w + ph[1]))), y, S(w) * q * (1 + k * lumps * (S(3 * w + ph[0]) + .6 * S(5 * w + ph[1])))) for w in (2 * PI * j / n for j in range(n))]
    top = hole or r * .2
    b.loft([ring(r, -.02), ring(r * .88, h * .32), ring(r * .72, h * .70), ring((r * .55 + top) / 2, h * .96, .5), ring(top, h, .3)] + ([ring(top * .86, h * .80, .2), ring(top * .74, h * .3, .1)] if hole else []), mat, (False, not hole))


def specks(b, n, box, r, mat='spore', seed=3, inside=None):
    """Loose glowing motes in the air."""
    R = random.Random(seed)
    k = 0
    while k < n:
        p = [R.uniform(*box[i]) for i in range(3)]
        if inside and not inside(p):
            continue
        q = r * R.uniform(.5, 1.5)
        b.loft([[(p[0] + q, p[1], p[2]), (p[0] - q * .5, p[1], p[2] + q * .87), (p[0] - q * .5, p[1], p[2] - q * .87)], [(p[0], p[1] + q * 1.3, p[2])] * 3], mat)
        b.loft([[(p[0] + q, p[1], p[2]), (p[0] - q * .5, p[1], p[2] + q * .87), (p[0] - q * .5, p[1], p[2] - q * .87)], [(p[0], p[1] - q * 1.3, p[2])] * 3], mat)
        k += 1


# ==================================================================== the commander

def crown(b, form, base=(0, 4.12, -.20)):
    """A fan of bone behind the head with lights of fungus between the points."""
    o = V(base)
    back = {'queen': .42, 'hunter': 1.25, 'mother': .30, 'plague': .55, 'princess': .60}[form]
    big = {'queen': 1.55, 'hunter': 1.45, 'mother': 1.05, 'plague': 1.10, 'princess': .92}[form]
    if form == 'plague':        # no bone is left to see: a grove
        for x, y, z, r, l in ((0, 1.50, -.20, .30, 1.4), (.34, 1.12, -.10, .24, 1.0), (-.36, 1.22, -.16, .22, 1.1), (.62, .74, -.20, .21, .72), (-.64, .70, -.16, .24, .70), (.16, .86, .10, .17, .8), (-.17, .80, .12, .15, .75), (.12, 1.05, -.48, .24, 1.0), (-.30, .62, -.50, .26, .7)):
            c = o + V((x, y, z))
            curve(b, [o + V((x * .25, -.02, z * .3)), o + V((x * .75, y * .5, z * .8)), c], [.075, .05, .045], 'fungus', 7)
            shroom(b, c, r, r * 1.15, (x * .5, 1, z * .3), .04, 10)
        return
    for k in range(-3, 4):
        a = math.radians(25 * k)
        d = V((S(a), C_(a), 0))
        L = big * (1 - .085 * abs(k))
        p = o + d * .13
        b.spike(p, p + d * L * .55 + V((0, 0, .16 - back * .35)), p + d * L * (.95 if form != 'hunter' else .72) + V((0, 0, -back)), .092, segs=5, n=5, up=(0, 0, 1))
    if form == 'hunter':
        return
    for k in range(-3, 3):
        a = math.radians(25 * k + 12.5)
        d = V((S(a), C_(a), 0))
        L = big * (.66 - .05 * abs(k + .5))
        p = o + d * .12 + V((0, 0, .03))
        q = p + d * L + V((0, 0, -back * .4))
        curve(b, [p, p.lerp(q, .5) + V((0, 0, .10)), q], [.032, .022, .018], 'fungus', 5)
        egg(b, q, .070, 'spore', d, 1.25, 6)
    for k, (x, y, z, r) in enumerate(((0, .10, .16, .17), (.19, .06, .06, .13), (-.19, .06, .06, .13), (.30, -.06, -.08, .11), (-.30, -.06, -.08, .11))):
        shroom(b, o + V((x, y + .06, z)), r, r * .8, (x * 1.6, 1, .25), .12, 8)


def regent(form='queen'):
    """The queen of the hive, upright: a crown of fungus and scythes for arms."""
    hunter, mother, plague = (form == q for q in ('hunter', 'mother', 'plague'))
    B, b = begin('Regent' + ('' if form == 'queen' else '_' + form), {'queen': 'CHL0001', 'hunter': 'CHL0002', 'mother': 'CHL0003', 'plague': 'CHL0004', 'princess': 'CHL0301'}[form], (0, 2.0, 0))
    b.add_bone('Abdomen', (0, 1.95, -.25), (0, 1.8, -1.4), 'Body')
    b.add_bone('Torso', (0, 2.25, .06), (0, 3.4, .05), 'Body')
    b.add_bone('Head', (0, 3.72, .0), (0, 3.95, .5), 'Torso')
    b.use('Body')
    curve(b, [(0, 1.66, -.12), (0, 1.95, -.04), (0, 2.32, .06)], [(.26, .24), (.40, .36), (.23, .20)], 'tendon', 10, up=(0, 0, 1))
    # the gown: armour over leaves of fungus
    long = {'queen': 1.0, 'hunter': .55, 'mother': 1.25, 'plague': 1.05, 'princess': .72}[form]
    for a in (18, 162, 218, 322) + ((-15, 195) if not hunter else ()):
        petal(b, math.radians(a), [(.20, 2.36), (.52, 2.12), (.74, 2.12 - .52 * long), (.80, 2.12 - 1.02 * long)], .30, 'iron', .06, team=a in (18, 162), tip=.10)
    if not hunter:
        for a in (52, 128, 250, 290, 0, 180):
            petal(b, math.radians(a), [(.18, 2.22), (.42, 1.95), (.58, 1.95 - .62 * long), (.60, 1.95 - 1.16 * long)], .24, 'fungus', .035, tip=.35)
    petal(b, FRONT, [(.20, 2.34), (.36, 2.10), (.40, 1.74), (.34, 1.40)], .17, 'iron', .06, team=True, tip=.08)
    # the abdomen, with what is about to be born showing through
    b.use('Abdomen')
    q = {'queen': 1.0, 'hunter': .62, 'mother': 1.75, 'plague': 1.05, 'princess': .80}[form]
    drop = .10 if mother else 0
    secs = [(-.12, .20, .20, 1.96), (-.50 * q, .40 * q, .38 * q, 1.96 + drop), (-1.05 * q, .56 * q, .52 * q, 1.90 + drop * 2), (-1.60 * q, .50 * q, .46 * q, 1.76 + drop * 2), (-2.10 * q, .30 * q, .28 * q, 1.56 + drop), (-2.45 * q, .12 * q, .12 * q, 1.38)]
    trunk(b, secs, 'tendon' if not mother else 'flesh', 12)
    for k, (z, w, h, y) in enumerate(((-.55, .48, .42, 2.0), (-1.02, .60, .53, 1.96), (-1.48, .56, .49, 1.86), (-1.90, .42, .38, 1.68))):
        b.plate((0, y + drop * 1.5, z * q), w * q, h * q, .28 * q, -.10 - .05 * k, team=k in (1, 2))
    for _ in both(b):
        for z, y, x, r in ((-.72, 1.76, .43, .12), (-1.08, 1.66, .49, .15), (-1.46, 1.56, .45, .13), (-1.80, 1.44, .34, .10)):
            egg(b, (x * q, y + drop - (.12 if mother else 0), z * q), r * q, 'spore' if plague else 'slag', (1, -.35, 0), 1.0, 8)
        if mother:
            for z, y, x, r in ((-.90, 1.42, .30, .20), (-1.30, 1.30, .28, .22), (-1.68, 1.24, .22, .17)):
                egg(b, (x * q, y, z * q), r * 1.5, 'slag', (.6, -1, 0), 1.1, 8)
    b.spike((0, 1.40, -2.36 * q), (0, 1.24, -2.75 * q), (0, 1.62, -3.02 * q), .10, segs=4, n=5)
    # the torso: a narrow waist, and the core in a cage of ribs
    b.use('Torso')
    curve(b, [(0, 2.22, .05), (0, 2.58, .13), (0, 3.02, .10), (0, 3.36, .02), (0, 3.60, -.02)], [(.20, .18), (.25, .22), (.42, .31), (.36, .26), (.15, .14)], 'tendon', 10, up=(0, 0, 1))
    b.gem((0, 3.00, .37), .155, 'crystal' if not plague else 'spore', d=(0, .12, 1), long=1.1)
    b.gem((0, 2.70, .34), .070, 'crystal' if not plague else 'spore', d=(0, -.1, 1))
    for _ in both(b):
        for y, x in ((3.22, .40), (3.02, .44), (2.80, .36), (2.60, .28)):
            b.spike((x, y + .05, .02), (x + .04, y - .04, .44), (.12, y - .13, .50), .055, segs=4, n=4)
        b.lame((.09, 3.42, .22), (.42, 3.10, .27), .20, .12, .02, up=(0, .3, 1))
        # shoulders
        b.lame((.24, 3.50, -.06), (.96, 3.30, -.02), .34, .27, .02, up=(.1, 1, 0))
        b.lame((.40, 3.62, -.10), (.94, 3.56, -.10), .24, .18, .02, up=(.1, 1, 0), stripe=False)
        b.spike((.78, 3.58, -.08), (1.06, 3.92, -.16), (1.16, 4.32, -.52), .10, segs=4, n=5)
        b.spike((.56, 3.66, -.14), (.70, 3.96, -.24), (.72, 4.24, -.56), .075, segs=3, n=5)
    for y, z in ((3.36, -.26), (3.04, -.22), (2.72, -.10)):
        b.spike((0, y, z), (0, y + .16, z - .30), (0, y + .52, z - .52), .075, segs=3, n=4)
        b.plate((0, y - .10, z + .12), .30, .16, .16, 1.25, team=False)
    # the ruff
    if not hunter:
        for a in (205, 238, 270, 302, 335):
            petal(b, math.radians(a), [(.12, 3.50), (.30, 3.70), (.50, 4.02), (.56, 4.36)], .17, 'fungus', .03, tip=.5, c=(0, .02))
            egg(b, (C_(math.radians(a)) * .57, 4.36, .02 + S(math.radians(a)) * .57), .045, 'spore', (0, 1, 0), 1.2, 6)
    # the head: a long mask
    b.use('Head')
    b.tube((0, 3.52, -.02), (0, 3.94, .02), .13, .12, 'tendon', n=7, ribs=2)
    skull(b, [(-.26, .15, .14, 4.12), (.0, .225, .21, 4.08), (.28, .20, .17, 3.98), (.56, .115, .10, 3.83), (.76, .045, .04, 3.72)], (0, 3), 'bone')
    for _ in both(b):
        for x, y, z, r in ((.200, 4.08, .20, .050), (.172, 4.01, .34, .042), (.132, 3.94, .47, .033)):
            b.gem((x, y, z), r, 'slag' if not plague else 'spore', d=(.85, .35, .5))
        b.spike((.13, 3.90, .24), (.24, 3.70, .42), (.05, 3.48, .62), .045, segs=4, n=4)
        b.spike((.08, 3.80, .42), (.13, 3.62, .60), (.02, 3.46, .74), .032, segs=3, n=4)
        b.spike((.18, 4.12, -.06), (.36, 4.22, -.22), (.42, 4.20, -.58), .055, segs=3, n=4)
    crown(b, form)
    if not hunter:
        for _ in both(b):       # a veil of threads down its back
            for x, l in ((.12, 1.5), (.26, 1.9), (.40, 1.5)):
                bead(b, [(x, 4.18, -.36), (x * 1.5, 3.9, -.66), (x * 1.9, 3.3, -.80), (x * 2.0, 4.1 - l, -.74)], .017, (.45, .75, 1))
    # arms
    k = {'queen': 1.15, 'hunter': 1.35, 'mother': .8, 'plague': 1.0, 'princess': .95}[form]
    for n in both(b):
        if plague:              # cannons instead of blades
            A = [V((.72, 3.30, .02)), V((1.42, 3.02, -.42)), V((1.52, 2.62, 2.55))]
        else:
            A = [V((.72, 3.30, .02)), V((1.36, 3.72, -.16)), V((1.60, 3.86, .4))]
        b.add_bone('Arm_' + n, A[0], A[1], 'Torso')
        b.add_bone('Blade_' + n, A[1], A[2], 'Arm_' + n)
        b.use('Arm_' + n)
        b.joint(A[0], .17, 'tendon')
        b.tube(A[0], A[1], .125, .095, 'tendon', n=7, ribs=2)
        b.lame(A[0], A[1], .18, .17, .05, up=(-.2, .8, -.5))
        b.use('Blade_' + n)
        b.joint(A[1], .13)
        b.spike(A[1], A[1] + V((.06, .24, -.14)), A[1] + V((.08, .40, -.42)), .075, segs=2, n=4)
        if plague:
            d = (A[2] - A[1]).normalized()
            X, Y, Z = b.frame(d)
            ring = lambda q, t, e=1.0: [A[1] + d * t + (X * C_(w) + Y * S(w) * e) * q for w in (2 * PI * j / 10 for j in range(10))]
            L = (A[2] - A[1]).length
            # a long barrel of tendon, held by hoops of bone, that opens like a trumpet
            b.loft([ring(.10, -.22), ring(.25, -.08), ring(.27, .30), ring(.17, .62), ring(.135, 1.10), ring(.125, 1.80), ring(.15, L - .55), ring(.24, L - .22), ring(.37, L), ring(.34, L + .03), ring(.18, L - .16)], 'tendon', (True, False))
            b.loft([ring(.185, L - .15), ring(.05, L - .24)], 'spore', (False, True))
            for t, q in ((.72, .20), (1.12, .175), (1.52, .165), (1.92, .165), (2.28, .18)):
                b.loft([ring(q - .04, t - .06), ring(q + .02, t), ring(q - .04, t + .06)], 'bone', (False, False))
            for j in range(5):
                w = 2 * PI * j / 5 + .3
                o = X * C_(w) + Y * S(w)
                b.lame(A[1] + d * (L - .50) + o * .14, A[1] + d * (L + .10) + o * .40, .15, .06, .02, 'fungus', stripe=False, up=o)
            b.lame(A[1] + d * -.16 + Y * .12, A[1] + d * 1.55 + Y * .10, .22, .16, .06, up=Y)
            b.add_bone('Muzzle_' + n, A[2], A[2] + d * .3, 'Blade_' + n)
            for t, r in ((.02, .24), (.42, .20), (.76, .15)):       # what feeds it
                egg(b, A[1] + d * t + Y * (.26 + r * .55) + X * .02, r, 'spore', Y, 1.05, 9)
                egg(b, A[1] + d * t + Y * (.18 + r * .30), r * 1.10, 'fungus', Y, .75, 9)
            for t in (.30, .62, 1.0):
                bead(b, [A[1] + d * t - Y * .20, A[1] + d * (t + .10) - Y * .46, A[1] + d * (t + .06) - Y * (.66 + .1 * t)], .016, (.6, 1))
        else:
            scythe(b, A[1], A[1] + V((.52, .22, 1.35)) * (k / 1.15), A[1] + V((-.16, -2.0 * k / 1.15, 1.75 * k / 1.15)), k)
        if hunter:              # a second pair, underneath
            E = [V((.50, 2.92, .10)), V((1.10, 2.84, -.10))]
            b.use('Torso')
            b.joint(E[0], .12, 'tendon')
            b.tube(E[0], E[1], .09, .075, 'tendon', n=6, ribs=2)
            b.lame(E[0], E[1], .14, .13, .04)
            b.add_bone('Low_' + n, E[1], E[1] + V((.62, .10, .95)), 'Torso')
            b.use('Low_' + n)
            b.joint(E[1], .10)
            scythe(b, E[1], E[1] + V((.62, .10, .95)), E[1] + V((.10, -1.15, 1.55)), .85, 2)
        else:                   # the hands that build
            b.add_bone('Hand_' + n, (.36, 2.80, .18), (.60, 2.64, 1.02), 'Torso')
            b.use('Hand_' + n)
            for j, (y, o) in enumerate(((2.80, 0),) if not mother else ((2.92, .12), (2.72, 0), (2.52, -.14))):
                hand(b, [(.36, y, .18), (.84 + o * .6, y - .34, .50), (.60 + o, y - .16 + o * .3, 1.02)], .062, 3)
    if form == 'queen':
        b.use('Hand_L')
        egg(b, (.58, 2.66, 1.30), .11, 'spore', (0, 1, 0), 1.0, 8)      # what it is about to plant
    if plague:                  # overgrown
        b.use('Torso')
        for x, y, z, r, d in ((.62, 3.86, -.22, .42, (.5, 1, -.2)), (-.56, 3.90, -.30, .34, (-.5, 1, -.3)), (.30, 3.62, -.52, .30, (.2, 1, -.8)), (-.86, 3.62, -.10, .24, (-1, .9, 0)), (.98, 3.60, -.08, .22, (1, .8, .1)), (-.24, 3.30, -.56, .26, (-.3, .8, -1))):
            shroom(b, (x, y, z), r, r * .75, d, .30, 10)
        for a in range(200, 341, 20):
            petal(b, math.radians(a), [(.26, 3.30), (.66, 2.9), (.92, 2.1), (1.10, 1.25), (1.35, .55)], .24, 'fungus', .03, tip=.6)
        BARE or specks(b, 70, ((-2.0, 2.0), (.4, 4.4), (-1.2, 3.2)), .020)
    if form == 'princess':      # the wings of the ones that leave the nest to found another
        b.use('Torso')
        for _ in both(b):
            for (x1, y1, z1), (x2, y2, z2), w in (((1.05, 3.95, -1.05), (1.75, 3.10, -2.75), .42), ((.80, 3.10, -1.00), (1.30, 1.85, -2.35), .32)):
                p, m, t = V((.20, 3.34, -.24)), V((x1, y1, z1)), V((x2, y2, z2))
                e = (t - m).cross(V((1, 0, 0))).normalized()
                b.loft([[p, p + V((0, .02, 0)), p + V((0, 0, .02))], [m + e * w * .55, m - e * w * .75, m + V((.02, 0, 0))], [m.lerp(t, .55) + e * w * .70, m.lerp(t, .55) - e * w * .95, m.lerp(t, .55) + V((.02, 0, 0))], [t + e * w * .22, t - e * w * .30, t + V((.02, 0, 0))]], 'spore')
                curve(b, [p, m + e * w * .52, m.lerp(t, .55) + e * w * .68, t], [.050, .038, .026, .010], 'bone', 5)
                curve(b, [p, m - e * w * .05, m.lerp(t, .6) - e * w * .30, t - e * w * .1], [.030, .024, .016, .006], 'tendon', 4)
    if mother:                  # a parasol over the head
        b.use('Head')
        wheel(b, [(.10, 4.35), (.09, 4.95)], 'fungus', 8)
        wheel(b, [(.12, 5.02), (1.06, 4.86)], 'spore', 16)
        wheel(b, [(1.06, 4.86), (1.14, 4.92), (1.10, 5.06), (.86, 5.30), (.46, 5.50), (.10, 5.56)], 'fungus', 16, (False, True))
        for j in range(8):
            w = 2 * PI * j / 8
            egg(b, (C_(w) * .74, 5.38, S(w) * .74), .12, 'team', (C_(w) * .5, 1, S(w) * .5), .5, 7)
            bead(b, [(C_(w + .4) * 1.06, 4.90, S(w + .4) * 1.06), (C_(w + .4) * 1.10, 4.60, S(w + .4) * 1.10), (C_(w + .4) * 1.02, 4.30 - .1 * (j % 3), S(w + .4) * 1.02)], .016, (.6, 1), 'fungus')
    # legs
    g = .118
    if hunter:
        B.leg('Front', ((.28, 1.92, .20), (1.02, 2.62, .92), (1.40, 1.12, 1.62), (1.60, 0, 1.95)), g * 1.1, phase=0, ribs=1)
        B.leg('Rear', ((.26, 1.92, -.20), (1.06, 2.72, -.86), (1.52, 1.12, -1.55), (1.76, 0, -1.90)), g * 1.1, phase=.5, ribs=1)
    else:
        B.leg('Front', ((.28, 1.88, .20), (.98, 2.34, .74), (1.28, 1.02, 1.18), (1.46, 0, 1.40)), g, phase=0, ribs=1)
        B.leg('Rear', ((.28, 1.88, -.24), (1.04, 2.34, -.74), (1.42, 1.02, -1.22), (1.64, 0, -1.48)), g, phase=.5, ribs=1)
        if mother:
            B.leg('Last', ((.40, 1.80, -1.2), (1.30, 2.20, -1.7), (1.66, 1.0, -2.2), (1.86, 0, -2.5)), g * 1.1, phase=.3, ribs=1)
    B.finish()
    return B.ob, B.rig


def chrysalis():
    """While it changes: a cocoon hung from its own crown."""
    B, b = begin('Chrysalis', 'CHL0009', (0, 1.6, 0))
    b.use('Body')
    H = [(.16, .06), (.62, .42), (.98, 1.05), (1.06, 1.75), (.88, 2.55), (.52, 3.30), (.22, 4.00)]
    lean = lambda y: (.16 * S(y * 1.1), .10 * S(y * .9 + 1))
    n = 18
    b.loft([[(C_(w) * q + lean(y)[0], y, S(w) * q + lean(y)[1]) for w in (2 * PI * k / n for k in range(n))] for q, y in H], 'slag', (True, True))
    R = random.Random(4)
    for k in range(9):          # husk: leaves that do not quite close
        a = 2 * PI * k / 9 + R.uniform(-.10, .10)
        top = R.uniform(.80, 1.0)
        pts = [(q + .10 + (.10 if i in (2, 3) else 0), y) for i, (q, y) in enumerate(H)]
        pts = pts[:6] + [(pts[6][0] + .10 * (1 - top) * 4, pts[6][1] * top)]
        petal(b, a, pts, R.uniform(.24, .40), 'iron' if k % 3 else 'fungus', .09, team=k in (1, 5), tip=.16, c=(.08, .05))
    for k in range(5):          # threads wound around it
        w0, d = R.uniform(0, 6), 1 if k % 2 else -1
        pts = []
        for i in range(15):
            t = i / 14
            y = .35 + 3.2 * t
            q = 1.30 * S(PI * (.18 + .74 * t)) + .12
            w = w0 + d * t * 4.4
            pts.append((C_(w) * q + lean(y)[0], y, S(w) * q + lean(y)[1]))
        curve(b, pts, [.045] * 15, 'tendon', 5)
    crown(b, 'queen', (.02, 4.02, .02))
    for k in range(8):
        a = 2 * PI * k / 8 + R.uniform(-.2, .2)
        l = R.uniform(1.9, 2.7)
        curve(b, [(C_(a) * .85, 2.7 - .30 * (k % 3), S(a) * .85), (C_(a) * l * .55, 1.7 - .2 * (k % 3), S(a) * l * .55), (C_(a) * l * .85, .55, S(a) * l * .85), (C_(a) * l, .02, S(a) * l)], [.04, .05, .065, .13], 'tendon', 6)
    mound(b, 1.5, .34, 5, 'flesh', 18)
    roots(b, 12, .6, 2.4, .15, 5)
    for a, q, z in ((.5, 1.3, .30), (1.2, 1.6, .20), (2.6, 1.4, .28), (4.0, 1.5, .36), (4.4, 1.85, .20), (5.4, 1.35, .24)):
        shroom(b, (C_(a) * q, .34 + z * .4, S(a) * q), z, z * .8, (C_(a) * .3, 1, S(a) * .3), .34, 9)
    B.finish()
    return B.ob, B.rig


# ==================================================================== the new troops

def small_skitter(b, at, a, k=.42):
    """A Skitter, simplified: to show what hatches and how big things are."""
    M = lambda x, y, z: V(at) + V((x * C_(a) + z * S(a), y, -x * S(a) + z * C_(a))) * k
    b.lame(M(0, .78, -.7), M(0, .80, .55), .34 * k, .26 * k, 0)
    b.lame(M(0, .80, .40), M(0, .66, 1.15), .22 * k, .18 * k, 0)
    for s in (1, -1):
        b.gem(M(s * .15, .84, .80), .055 * k, 'slag', d=M(s, .8, 1) - M(0, 0, 0))
        b.spike(M(s * .12, .68, 1.0), M(s * .34, .60, 1.35), M(s * .05, .55, 1.62), .07 * k, segs=2, n=4)
        for z, q in ((.30, .75), (-.35, -.85)):
            b.tube(M(s * .22, .80, z), M(s * .85, 1.45, z + q * .45), .075 * k, .06 * k, 'iron', n=4)
            b.spike(M(s * .85, 1.45, z + q * .45), M(s * 1.15, .8, z + q * .8), M(s * 1.30, 0, z + q), .075 * k, segs=2, n=4)


def clutch():
    """What a pit has inside while it breeds: three eggs, one for each of the litter."""
    B, b = begin('Clutch', 'CHQ0101', (0, .4, 0))
    b.use('Body')
    for k in range(3):
        a = k * 2 * PI / 3 + .5
        u = V((C_(a), 0, S(a)))
        egg(b, u * .52 + V((0, .50, 0)), .44, 'flesh', u * .35 + V((0, 1, 0)), 1.45, 10)
        egg(b, u * .60 + V((0, .56, 0)), .36, 'slag', u * .35 + V((0, 1, 0)), 1.35, 8)
        for j in range(3):
            q = a + (j - 1) * .8
            w = V((C_(q), 0, S(q)))
            petal(b, q, [(.30, .02), (1.02, .20), (1.16, .62), (.98, .98)], .20, 'bone', .04)
    B.finish()
    return B.ob, B.rig


def eyelet(b, px=0, pz=0, q=1):
    """What a Mote leaves behind."""
    curve(b, [(px, 0, pz), (px + .03, .16 * q, pz), (px, .32 * q, pz)], [.05 * q, .03 * q, .035 * q], 'fungus', 5)
    egg(b, (px, .42 * q, pz), .13 * q, 'spore', (0, 1, 0), 1, 8)
    egg(b, (px, .42 * q, pz + .125 * q), .045 * q, 'iron', (0, 0, 1), .5, 6)
    for w in range(5):
        petal(b, 2 * PI * w / 5, [(.02, .02), (.14 * q, .06 * q), (.24 * q, .02)], .05 * q, 'fungus', .012, c=(px, pz), tip=.3)


def spore_eye():
    B, b = begin('SporeEye', 'CHB9102', (0, .3, 0))
    b.use('Body')
    eyelet(b, 0, 0, 2.2)
    B.finish()
    return B.ob, B.rig


def mote():
    """T1 scout: an eye on legs. Where it walks it leaves smaller eyes that see for a while."""
    B, b = begin('Mote', 'CHL0102', (0, .92, 0))
    b.use('Body')
    trunk(b, [(.50, .08, .07, .90), (.26, .16, .13, .93), (-.06, .19, .16, .96), (-.40, .14, .13, .95), (-.72, .05, .05, .90)], 'tendon', 7)
    b.plate((0, .97, .22), .24, .18, .24, .22)
    b.plate((0, 1.00, -.12), .29, .22, .25, .10)
    b.plate((0, .98, -.46), .23, .18, .24, -.05, team=False)
    skull(b, [(.46, .10, .08, .92), (.62, .14, .10, .90), (.84, .09, .06, .84), (.98, .03, .03, .80)], (0, 2))
    for _ in both(b):
        curve(b, [(.07, .98, .68), (.22, 1.38, 1.00), (.42, 1.46, 1.46), (.56, 1.30, 1.78)], [.022, .018, .014, .010], 'tendon', 4)
        egg(b, (.56, 1.30, 1.79), .035, 'spore', (0, 0, 1), 1.2, 5)
        b.spike((.08, .82, .82), (.18, .76, 1.0), (.03, .72, 1.12), .032, segs=2, n=4)
        b.gem((.10, .93, .76), .030, 'slag', d=(.8, .4, .6))
    # the eye, on a stalk
    b.add_bone('Eye', (0, 1.10, .02), (0, 1.84, .4), 'Body')
    b.use('Eye')
    curve(b, [(0, 1.08, .02), (0, 1.34, -.10), (0, 1.56, -.02)], [.12, .085, .11], 'tendon', 7)
    c = V((0, 1.84, .06))
    egg(b, c, .33, 'fungus', (0, .15, -1), .98, 12)
    egg(b, c + V((0, .045, .12)), .285, 'spore', (0, .18, 1), .92, 12)
    x, y, z = b.frame((0, .18, 1))
    m = c + V((0, .04, .12)) + z * .235
    b.loft([[m + (x * C_(w) * .105 + y * S(w) * .175) * q + z * h for w in (2 * PI * k / 10 for k in range(10))] for q, h in ((1, 0), (.8, .045), (.2, .05))], 'iron')
    for a in range(5):          # lids
        w = PI * .15 + a * PI * .175
        o = x * C_(w) + y * S(w)
        b.spike(c + o * .30, c + o * .40 + z * .20, c + o * .27 + z * .42, .055, 'bone', segs=3, n=4)
    # the bag that sheds them
    b.use('Body')
    shroom(b, (0, 1.18, -.52), .20, .17, (0, 1, -.5), .16, 8)
    egg(b, (0, .90, -.80), .15, 'fungus', (0, .1, -1), 1.15, 8)
    egg(b, (0, .90, -.93), .075, 'spore', (0, .1, -1), 1.1, 7)
    for px, pz, q in () if BARE else ((.10, -1.55, 1.0), (-.16, -2.45, .80), (.20, -3.3, .58)):
        eyelet(b, px, pz, q)
    B.leg('Front', ((.13, .92, .24), (.74, 1.52, .80), (1.16, .62, 1.28), (1.36, 0, 1.48)), .050, ribs=1, phase=0)
    B.leg('Rear', ((.13, .92, -.28), (.76, 1.54, -.70), (1.20, .62, -1.14), (1.42, 0, -1.34)), .050, ribs=1, phase=.5)
    B.finish()
    return B.ob, B.rig


def vaulter():
    """T1 anti-air: a flea with a trap for a mouth. It jumps, bites and brings the plane down."""
    B, b = begin('Vaulter', 'CHL0104', (0, .95, 0))
    b.use('Body')
    A = [V(p) for p in ((0, .52, -.86), (0, .74, -.48), (0, 1.00, -.05), (0, 1.26, .34), (0, 1.44, .60))]
    curve(b, A, [(.09, .08), (.25, .22), (.30, .27), (.24, .22), (.17, .16)], 'tendon', 9)
    for t, w, h, l in ((.88, .30, .24, .24), (.62, .40, .32, .27), (.36, .40, .32, .27), (.14, .28, .24, .24)):
        i = t * 4; j = min(3, int(i)); c = A[j].lerp(A[j + 1], i - j)
        b.plate(c + V((0, .02, 0)), w, h, l, -.58, team=t in (.62, .36))
    for _ in both(b):
        for t, r in ((.20, .07), (.36, .085), (.52, .075)):
            i = t * 4; j = min(3, int(i)); c = A[j].lerp(A[j + 1], i - j)
            egg(b, c + V((.27, -.10, .04)), r, 'slag', (1, -.4, 0), .9, 6)
        # what is left of its wings
        for a, l in ((.0, 1.0), (.35, .75)):
            p0 = V((.20, 1.30, .18 - a * .6))
            b.lame(p0, p0 + V((.34 * l, .28 * l, -.86 * l)), .15, .035, 0, 'fungus', stripe=False, up=(.8, 1, .3))
    # the jaws, open to the sky
    d = V((0, .74, .67)).normalized()
    x, y, z = b.frame(d, (0, 1, 0))
    H = A[4]
    b.loft([[H + (x * C_(w) * q + y * S(w) * q) + d * t for w in (2 * PI * k / 9 for k in range(9))] for q, t in ((.17, -.10), (.27, .06), (.30, .24), (.25, .32))], 'iron', (True, False))
    b.loft([[H + (x * C_(w) * q + y * S(w) * q) + d * t for w in (2 * PI * k / 9 for k in range(9))] for q, t in ((.25, .32), (.17, .10))], 'tendon', (False, False))
    b.loft([[H + (x * C_(w) * q + y * S(w) * q) + d * t for w in (2 * PI * k / 9 for k in range(9))] for q, t in ((.17, .10), (.05, .04))], 'slag', (False, True))
    for s in (1, -1):
        f = H + y * s * .22 + d * .16
        b.add_bone('Jaw_' + ('U' if s > 0 else 'D'), f, f + d, 'Body')
        b.use('Jaw_' + ('U' if s > 0 else 'D'))
        pts = [f, f + y * s * .42 + d * .36, f + y * s * .50 + d * .86, f + y * s * .10 + d * 1.34]
        bez = lambda t: pts[0] * (1 - t) ** 3 + pts[1] * 3 * t * (1 - t) ** 2 + (pts[2] + y * s * .22) * 3 * t * t * (1 - t) + pts[3] * t ** 3
        line = [bez(i / 9) for i in range(10)]
        rings = []
        for i, c in enumerate(line):
            t = (line[min(9, i + 1)] - line[max(0, i - 1)]).normalized()
            o = x.cross(t).normalized()
            q = (.75, 1, 1.05, 1, .92, .82, .68, .50, .28, .03)[i]
            rings.append([c + x * C_(w) * .125 * q + o * S(w) * .085 * q for w in (2 * PI * k / 7 for k in range(7))])
        b.loft(rings, 'bone')
        b.lame(line[0], line[4], .16, .11, .06, up=y * s, stripe=s > 0)
        for q in range(4):
            c = line[4 + q] if q < 4 else line[8]
            for e in (1, -1):
                b.spike(c + x * .06 * e - y * s * .03, c + x * .08 * e - y * s * .15 + d * .02, c + x * .06 * e - y * s * .25 + d * .09, .034, segs=2, n=4)
    b.use('Body')
    for _ in both(b):
        for q, t, r in ((.27, .10, .058), (.29, .24, .042)):
            b.gem(H + x * q + d * t + y * .06, r, 'slag', d=x + d * .6)
        curve(b, [H + x * .16 + y * .16, H + x * .5 + y * .7 - d * .2, H + x * .9 + y * .85 - d * .9], [.02, .015, .008], 'tendon', 4)
    # legs: two springs behind, four hooks in front
    B.leg('Spring', ((.26, .80, -.22), (.80, 2.10, -1.02), (.94, .46, -1.72), (1.00, 0, -1.10)), .115, ribs=1, phase=0, heavy=1.25)
    for _ in both(b):
        b.use('Body')
        c = V((.55, 1.42, -.62)); u = (V((.80, 2.10, -1.02)) - V((.26, .80, -.22))).normalized()
        egg(b, c - u * .16, .21, 'tendon', u, 2.4, 8)
        b.lame(V((.40, 1.02, -.38)), V((.80, 2.02, -.98)), .27, .22, .07, up=(.9, .3, .4))
    B.leg('Front', ((.18, 1.08, .26), (.58, 1.36, .66), (.74, .56, .92), (.84, 0, 1.02)), .052, ribs=1, phase=.2)
    B.leg('Mid', ((.22, .88, -.04), (.72, 1.18, .10), (.98, .50, .22), (1.12, 0, .28)), .052, ribs=1, phase=.6)
    B.finish()
    return B.ob, B.rig


def cell(b, at, d, r, h, glow='slag', mat='fungus', n=6):
    """One cell of a comb: a hexagonal tube with light at the bottom."""
    at = V(at)
    x, y, z = b.frame(d, (0, 0, 1) if abs(V(d).normalized().y) > .9 else (0, 1, 0))
    ring = lambda q, t: [at + (x * C_(w) + y * S(w)) * q + z * t for w in (2 * PI * j / n for j in range(n))]
    b.loft([ring(r * .9, -h * .35), ring(r, h * .1), ring(r * 1.04, h), ring(r * .80, h), ring(r * .74, h - r * .55)], mat, (False, False))
    b.loft([ring(r * .75, h - r * .5), ring(r * .3, h - r * .62)], glow, (False, True))


def droner():
    """T2 anti-air: an ox that carries a hive. Its flies fill a piece of sky."""
    B, b = begin('Droner', 'CHL0204', (0, 1.40, 0))
    b.add_bone('Head', (0, 1.45, 1.05), (0, 1.1, 1.7), 'Body')
    b.use('Body')
    trunk(b, [(1.10, .26, .26, 1.44), (.70, .50, .46, 1.46), (.15, .62, .56, 1.48), (-.45, .56, .50, 1.40), (-.95, .40, .38, 1.30), (-1.25, .16, .18, 1.24)], 'flesh', 10)
    b.plate((0, 1.55, .74), .64, .52, .36, .22)
    b.plate((0, 1.42, -.84), .56, .46, .40, -.06)
    for _ in both(b):
        b.lame((.52, 1.82, .62), (.66, 1.12, .52), .34, .16, .04, up=(1, .1, 0), stripe=False)
        b.lame((.48, 1.66, -.70), (.60, 1.04, -.66), .30, .15, .04, up=(1, .1, 0), stripe=False)
    b.spike((0, 1.26, -1.20), (0, 1.20, -1.60), (0, .80, -1.86), .10, segs=3, n=5)
    # the comb: chimneys of wax growing out of the hump
    R = random.Random(8)
    top = V((0, 1.86, -.10))
    for i in range(-3, 4):
        for j in range(-3, 4):
            px, pz = .30 * (i + .5 * (j % 2)), .27 * j
            q = math.hypot(px / .80, pz / .86)
            if q > 1.05:
                continue
            d = V((px * .85, 1, pz * .75 - .06)).normalized()
            y0 = 1.86 + .34 * math.sqrt(max(0, 1.12 - q * q)) - .16
            h = .30 + .85 * max(0, 1 - q) ** .8 + R.uniform(0, .26)
            cell(b, (px * .9, y0, pz * .9 - .10), d, .155, h, 'slag', 'fungus' if R.random() < .78 else 'bone')
    for _ in both(b):
        shroom(b, (.62, 1.98, -.20), .24, .18, (.8, 1, -.1), .16, 9)
        shroom(b, (.56, 1.92, .30), .17, .13, (.8, 1, .2), .14, 8)
    # flies, turning as they rise
    b.add_bone('Swarm', (0, 3.0, -.1), (0, 3.4, -.1), 'Body')        # where they come out
    for k in range(0 if BARE else 240):
        t = R.random()
        w = 2.0 * t * PI + R.choice((0, PI)) + R.gauss(0, .42)
        q = .35 + 1.30 * t + R.gauss(0, .16)
        p = V((C_(w) * q, 2.75 + 2.1 * t + R.gauss(0, .16), S(w) * q - .1))
        e = R.uniform(.022, .042)
        v = V((-S(w), .3, C_(w))) * e
        b.loft([[p + v * 1.8, p + v * 1.8, p + v * 1.8], [p + V((e * .6, 0, 0)), p + V((0, e * .7, 0)), p + V((-e * .6, 0, 0))], [p - v * 1.6] * 3], 'iron' if k % 4 else 'slag')
        if k % 4:
            for s in (1, -1):
                o = V((C_(w), 0, S(w))) * s * e * 2.0 + V((0, e * 1.1, 0))
                b.loft([[p, p + v * .3, p + V((0, .002, 0))], [p + o + v * .5, p + o - v * .9, p + o + V((0, .002, 0))]], 'bone')
    # the head, low and heavy
    b.use('Head')
    curve(b, [(0, 1.48, .98), (0, 1.42, 1.28), (0, 1.26, 1.48)], [.27, .23, .21], 'flesh', 8)
    skull(b, [(1.34, .20, .17, 1.36), (1.56, .29, .22, 1.28), (1.86, .23, .18, 1.12), (2.10, .16, .12, .96), (2.20, .10, .08, .88)], (0, 3))
    for _ in both(b):
        b.spike((.20, 1.44, 1.46), (.78, 1.62, 1.30), (.70, 1.12, 1.72), .125, segs=7, n=6)
        b.spike((.70, 1.12, 1.72), (.66, .84, 1.96), (.98, .96, 2.16), .07, segs=4, n=5)
        b.gem((.255, 1.27, 1.72), .046, 'slag', d=(.9, .3, .5))
        b.gem((.215, 1.18, 1.88), .036, 'slag', d=(.9, .3, .5))
        for z in (1.60, 1.78, 1.94):       # a beard
            bead(b, [(.12, 1.02 - (z - 1.6) * .4, z), (.14, .82 - (z - 1.6) * .4, z + .02), (.10, .62 - (z - 1.6) * .3, z)], .022, (1,), 'fungus')
    B.leg('Front', ((.46, 1.34, .60), (.74, 1.02, .46), (.72, .44, .74), (.76, 0, .82)), .155, phase=0, foot='hoof', ribs=1, knee=False)
    B.leg('Rear', ((.42, 1.26, -.70), (.74, .98, -.46), (.70, .44, -.98), (.74, 0, -.86)), .155, phase=.25, foot='hoof', ribs=1, knee=False)
    B.finish()
    return B.ob, B.rig


def broodmother():
    """T4: a walking nursery. It eats wrecks, gives birth as it fights and heals the ones around it."""
    B, b = begin('Broodmother', 'CHL0402', (0, 2.9, .4))
    b.add_bone('Head', (0, 2.9, 1.9), (0, 2.5, 3.2), 'Body')
    b.add_bone('Abdomen', (0, 3.1, -.6), (0, 3.2, -3), 'Body')
    b.use('Body')
    trunk(b, [(1.95, .62, .58, 2.86), (1.45, 1.05, .92, 2.90), (.65, 1.28, 1.08, 2.94), (-.20, 1.10, .98, 3.00), (-.75, .70, .66, 3.05)], 'tendon', 12)
    for z, y, w, h, l, t in ((1.45, 3.02, 1.20, .98, .52, .34), (.72, 3.10, 1.46, 1.16, .56, .20), (-.10, 3.12, 1.34, 1.08, .52, .06)):
        b.plate((0, y, z), w, h, l, t)
    for _ in both(b):
        for z, y in ((1.35, 3.62), (.55, 3.82), (-.25, 3.80)):
            b.spike((.92, y, z), (1.52, y + .50, z - .05), (1.62, y + 1.15, z - .65), .17, segs=4, n=5)
        for z in (1.25, .65, .05):
            egg(b, (1.12, 2.46, z), .19, 'slag', (1, -.4, 0), .9, 8)
    # the abdomen: ribs around a crowd of eggs
    b.use('Abdomen')
    D = [(-.55, .60, .56, 3.05), (-1.15, 1.30, 1.18, 3.12), (-2.10, 1.92, 1.70, 3.30), (-3.20, 2.02, 1.78, 3.34), (-4.25, 1.60, 1.42, 3.16), (-5.05, .92, .84, 2.84), (-5.55, .42, .40, 2.56)]
    trunk(b, D, 'flesh', 16)
    def at(z):
        for p, q in zip(D, D[1:]):
            if q[0] <= z <= p[0]:
                t = (p[0] - z) / (p[0] - q[0]); return [p[i] + (q[i] - p[i]) * t for i in (1, 2, 3)]
        return D[-1][1:]
    for k, z in enumerate((-.95, -1.60, -2.30, -3.02, -3.74, -4.40, -4.98)):
        w, h, y = at(z)
        for _ in both(b):
            pts = [(C_(a) * w * 1.05, y + S(a) * h * 1.06, z + .10 * S(a)) for a in (PI * .5, PI * .36, PI * .22, PI * .08, -PI * .06, -PI * .20, -PI * .32)]
            pts[0] = (.05, pts[0][1], pts[0][2])
            curve(b, pts, [(.10, .13), (.10, .13), (.095, .12), (.09, .11), (.08, .09), (.055, .06), (.01, .01)], 'bone', 6)
        w, h, y = at(z - .02)
        b.plate((0, y + h * .56, z), w * .46, h * .54, .40, -.08 * (k - 2) * .6, team=k % 2 == 1)
    for k, z in enumerate((-1.28, -1.95, -2.66, -3.38, -4.07, -4.70)):
        w, h, y = at(z)
        for _ in both(b):
            for a, q in ((.20, .23), (-.02, .25), (-.24, .21)):
                r = q * (h / 1.75) ** .5
                egg(b, (C_(PI * a) * w * .95, y + S(PI * a) * h * .95, z), r * 1.15, 'slag', (C_(PI * a), S(PI * a), 0), .72, 9)
    # where they come out
    w, h, y = at(-5.4)
    for k in range(7):
        a = 2 * PI * k / 7 + .2
        o = V((C_(a), S(a), 0))
        b.spike(V((0, 2.60, -5.30)) + o * .36, V((0, 2.56, -5.85)) + o * .62, V((0, 2.44, -6.30)) + o * .34, .11, segs=4, n=5, up=o)
    egg(b, (0, 2.50, -5.72), .34, 'slag', (0, -.2, -1), 1.15, 10)
    # the garden that heals: lamps over the herd
    for _ in both(b):
        for z, x, y, l, r in ((-1.5, .72, 4.55, 1.05, .20), (-2.95, .92, 4.85, 1.35, .24), (-4.2, .62, 4.30, 1.0, .18)):
            curve(b, [(x, y - .25, z), (x + .35, y + l * .7, z - .05), (x + 1.05, y + l * .95, z), (x + 1.55, y + l * .55, z + .05)], [.13, .10, .075, .045], 'fungus', 7)
            c = V((x + 1.58, y + l * .55 - .46, z + .05))
            curve(b, [(x + 1.55, y + l * .55, z + .05), c + V((0, .20, 0))], [.03, .03], 'tendon', 4)
            b.gem(c, r, 'crystal', d=(0, 1, 0), long=1.7)
            for w_ in range(4):
                o = V((C_(w_ * PI / 2), 0, S(w_ * PI / 2)))
                b.spike(c + V((0, .34, 0)) + o * .04, c + o * r * 1.6, c - V((0, .42, 0)) + o * .05, .03, segs=4, n=4)
    for x, y, z, r in ((0, 5.95, -2.35, 1.02), (.34, 5.55, -3.55, .72), (-.40, 5.35, -1.30, .58)):
        curve(b, [(x * .5, 4.6, z), (x * .9, (4.6 + y) / 2, z - .05), (x, y, z)], [.24 * r, .16 * r, .17 * r], 'fungus', 9)
        wheel_at = [(.18 * r, .10), (r * .92, 0)]
        ring = lambda q, h: [(x + C_(w) * q, y + h * r, z + S(w) * q) for w in (2 * PI * j / 14 for j in range(14))]
        b.loft([ring(.18 * r, .08), ring(.94 * r, .02)], 'spore', (False, False))
        b.loft([ring(.94 * r, .02), ring(1.02 * r, .08), ring(.98 * r, .20), ring(.72 * r, .42), ring(.36 * r, .56), ring(.08 * r, .60)], 'fungus', (False, True))
        for j in range(6):
            w = 2 * PI * j / 6
            egg(b, (x + C_(w) * r * .66, y + .47 * r, z + S(w) * r * .66), .12 * r, 'team', (C_(w) * .5, 1, S(w) * .5), .5, 7)
    # the head: a mill
    b.use('Head')
    curve(b, [(0, 2.92, 1.7), (0, 2.80, 2.25), (0, 2.62, 2.6)], [.66, .60, .56], 'tendon', 10)
    skull(b, [(2.05, .72, .62, 3.10), (2.55, 1.02, .74, 2.96), (3.10, .86, .56, 2.72), (3.50, .50, .30, 2.50)], (0, 3))
    m = V((0, 2.30, 3.02))
    for q, t, mat in ((.62, 0, 'iron'),):
        d = V((0, -.42, 1)).normalized()
        x_, y_, z_ = b.frame(d)
        ring = lambda q, t: [m + x_ * C_(w) * q * 1.12 + y_ * S(w) * q * .86 + d * t for w in (2 * PI * j / 14 for j in range(14))]
        b.loft([ring(.56, -.55), ring(.70, -.10), ring(.72, .16), ring(.58, .22)], 'iron', (True, False))
        b.loft([ring(.58, .22), ring(.30, -.05)], 'slag', (False, True))
        for j in range(12):
            w = 2 * PI * j / 12
            o = x_ * C_(w) * 1.12 + y_ * S(w) * .86
            b.spike(m + o * .62 + d * .16, m + o * .52 + d * .44, m + o * .24 + d * .40, .075, segs=2, n=4)
    for _ in both(b):
        b.spike((.74, 2.42, 2.70), (1.75, 2.10, 3.45), (.52, 1.75, 4.55), .24, segs=7, n=6, up=(1, 0, 0))
        b.spike((.62, 2.02, 2.70), (1.15, 1.45, 3.15), (.25, 1.20, 3.75), .15, segs=5, n=5, up=(1, 0, 0))
        for x, y, z, r in ((.88, 2.98, 2.92, .11), (.80, 2.88, 3.14, .09), (.64, 2.76, 3.34, .075), (.94, 3.08, 2.66, .08), (.46, 2.72, 3.50, .055)):
            b.gem((x, y, z), r, 'slag', d=(.75, .35, .7))
        for a, l in ((22, 1.55), (48, 1.75), (74, 1.45)):          # the crest
            u = V((S(math.radians(a)), C_(math.radians(a)), 0))
            p = V((0, 3.28, 2.05)) + u * .62
            b.spike(p, p + u * l * .5 + V((0, 0, .10)), p + u * l + V((0, 0, -.75)), .19, segs=5, n=5, up=(0, 0, 1))
    b.spike((0, 3.80, 2.05), (0, 4.75, 2.10), (0, 5.55, 1.25), .20, segs=5, n=5)
    for k in range(-2, 3):
        a = math.radians(32 * k)
        u = V((S(a), C_(a), 0))
        p = V((0, 3.20, 1.92))
        b.lame(p + u * .4, p + u * 1.75 + V((0, 0, -.40)), .46, .07, 0, 'fungus', stripe=False, up=(0, 0, 1))
    # legs like pillars
    B.leg('Front', ((1.02, 2.70, 1.20), (2.35, 3.85, 1.95), (2.90, 1.75, 2.70), (3.15, 0, 3.00)), .30, ribs=1, phase=0, heavy=1.12)
    B.leg('Mid', ((1.12, 2.62, .25), (2.65, 3.75, .20), (3.30, 1.70, .20), (3.60, 0, .20)), .30, ribs=1, phase=.36, heavy=1.12)
    B.leg('Rear', ((1.00, 2.70, -.62), (2.70, 3.95, -1.35), (3.45, 1.75, -2.05), (3.78, 0, -2.40)), .30, ribs=1, phase=.7, heavy=1.12)
    b.use('Body')
    b.add_bone('Womb', (0, 2.5, -5.9), (0, 2.4, -6.5), 'Abdomen')      # where they are born
    b.add_bone('Vent', (0, 5.1, -2.4), (0, 6.0, -2.4), 'Abdomen')       # and what she throws far away
    b.add_bone('Mouth', (0, 2.2, 3.3), (0, 2.0, 4.0), 'Head')
    for p, a in () if BARE else (((-1.5, 0, 4.9), .5), ((1.9, 0, 5.1), -.3), ((.2, 0, 5.9), .1), ((4.6, 0, 1.6), .7), ((-4.4, 0, 2.4), -.4)):
        small_skitter(b, p, a, .55)
    B.finish()
    return B.ob, B.rig


# ==================================================================== what grows from a seed

def pit(stage=1):
    """The factory: a pit that gives birth in litters, and opens up as it grows."""
    B, b = begin(f'BroodPit{stage}', f'CHB0{stage}01', (0, .5, 0))
    b.use('Body')
    R = (0, 2.0, 2.45, 2.9)[stage]
    h = (0, .75, .95, 1.10)[stage]
    mound(b, R, h, 2 + stage, 'flesh', 24, hole=R * .50, lumps=.06)
    y = h * .45
    b.loft([[(C_(w) * R * q, y + d, S(w) * R * q) for w in (2 * PI * k / 20 for k in range(20))] for q, d in ((.44, 0), (.25, .06), (.05, .08))], 'slag', (False, True))
    rnd = random.Random(stage)
    for k in range(9 + 3 * stage):              # what is about to hatch
        a, q = rnd.uniform(0, 2 * PI), R * rnd.uniform(.08, .36)
        egg(b, (C_(a) * q, y + .12, S(a) * q), rnd.uniform(.14, .22), 'flesh' if k % 3 else 'fungus', (rnd.uniform(-.4, .4), 1, rnd.uniform(-.4, .4)), 1.35, 8)
    b.add_bone('Nest', (0, y - .1, 0), (0, y - .1, .5), 'Body')      # where the eggs go
    n = (0, 7, 9, 11)[stage]
    for k in range(n):                          # claws over the mouth; the way out is in front
        a = FRONT + 2 * PI * (k + .5) / n
        if abs((a - FRONT + PI) % (2 * PI) - PI) < .5:
            continue
        u = V((C_(a), 0, S(a)))
        t = (0, 1.9, 2.7, 3.5)[stage] * rnd.uniform(.88, 1.1)
        inn = (0, .30, .42, .72)[stage]
        b.add_bone(f'Claw{k + 1}', u * R * .80 + V((0, h * .5, 0)), u * R * 1.1 + V((0, t, 0)), 'Body')
        b.use(f'Claw{k + 1}')
        b.spike(u * R * .74 + V((0, h * .5, 0)), u * R * (1.20 + .12 * stage) + V((0, t * .85, 0)), u * R * inn + V((0, t, 0)), .20 + .035 * stage, segs=7, n=6, up=u)
        b.use('Body')
        petal(b, a, [(R * .60, h * .95), (R * .86, h * 1.05), (R * 1.03, h * .55), (R * 1.10, -.02)], .32 + .05 * stage, 'iron', .08, team=k % 2 == 0, tip=.5)
    for a, q, z in ((.35, .98, .30), (2.75, 1.0, .36), (3.7, 1.04, .26), (5.6, 1.02, .32), (4.6, 1.05, .22)):
        shroom(b, (C_(a) * R * q, h * .55 + z * .7, S(a) * R * q), z * (1 + .12 * stage), z * .85, (C_(a) * .5, 1, S(a) * .5), .5, 10)
    if stage >= 2:                              # kilns on its back
        for a, t in ((-1.05, 2.2), (-2.05, 2.5)) + (((-1.57, 3.3),) if stage == 3 else ()):
            c = V((C_(a) * R * .98, 0, S(a) * R * .98))
            ring = lambda q, y_: [c + V((C_(w) * q, y_, S(w) * q)) for w in (2 * PI * j / 10 for j in range(10))]
            b.loft([ring(.52, 0), ring(.40, t * .45), ring(.34, t * .8), ring(.42, t), ring(.30, t), ring(.27, t - .16)], 'iron', (False, False))
            b.loft([ring(.27, t - .16), ring(.08, t - .20)], 'slag', (False, True))
            for q in (.35, .62):
                b.loft([ring(.46 - .16 * q, t * q - .05), ring(.52 - .16 * q, t * q), ring(.46 - .16 * q, t * q + .05)], 'team' if q > .5 else 'tendon', (False, False))
    if stage == 3:                              # the flower: it is open for good
        for k in range(8):
            a = FRONT + 2 * PI * (k + .5) / 8
            petal(b, a, [(R * .52, h * .9), (R * .80, h * 1.7), (R * 1.22, h * 2.0), (R * 1.62, h * 1.45)], .62, 'fungus', .07, tip=.25)
            u = V((C_(a), 0, S(a)))
            bead(b, [u * R * 1.50 + V((0, h * 1.62, 0)), u * R * 1.56 + V((0, h * 1.1, 0)), u * R * 1.53 + V((0, h * .65, 0))], .03, (1,))
    roots(b, 12 + 2 * stage, R * .9, R * 1.55, .15 + .02 * stage, 11 + stage)
    for k in range(0 if BARE else stage + 1):                  # a litter
        a = FRONT + (k - stage / 2) * .34
        small_skitter(b, (C_(a) * R * 1.42, 0, S(a) * R * (1.42 + .1 * (k % 2))), PI / 2 - a, .42)
    B.finish()
    return B.ob, B.rig


def stalk(b, H, r, mat='tendon', armour=True):
    H = [V(p) for p in H]
    curve(b, H, [r * (1 - .10 * i) for i in range(len(H))], mat, 8)
    if armour:
        for i in range(len(H) - 1):
            back = V((0, .25, -1))
            b.lame(H[i], H[i + 1], r * 1.35, r * 1.2, r * .35, up=back, stripe=i % 2 == 1)


def spine(stage=1, ident=None):
    """The turret: a thorn that grows with what it kills."""
    B, b = begin(f'Spine{stage}', ident or f'CHB2{stage}01', (0, .5, 0))
    b.use('Body')
    k = (0, .62, .95, 1.35)[stage]
    mound(b, .95 * k, .32 * k, 6, 'flesh', 14, lumps=.08)
    roots(b, 5 + 2 * stage, .5 * k, 1.45 * k, .10 * k, 20 + stage)
    top = V((0, (0, .62, 1.55, 2.55)[stage], (0, .02, .10, .16)[stage]))
    if stage == 1:
        curve(b, [(0, .1, -.04), top], [.20, .22], 'tendon', 8)
    else:
        stalk(b, [(0, .1, -.05)] + [(0, .1 + (top.y - .1) * q, -.05 - .34 * k * S(PI * q) + top.z * q) for q in ((.5, 1) if stage == 2 else (.35, .7, 1))], .23 * k)
    for a in [2 * PI * j / (4 + stage) + .3 for j in range(4 + stage)]:          # leaves at the foot
        petal(b, a, [(.10 * k, .18 * k), (.46 * k, .60 * k), (.86 * k, .62 * k), (1.16 * k, .30 * k)], .24 * k, 'iron' if stage > 1 else 'fungus', .05 * k, team=stage > 1 and int(a * 10) % 2 == 0, tip=.10)
    # the head, looking forward
    b.add_bone('Yaw', top, top + V((0, .5, 0)), 'Body')
    b.add_bone('Pitch', top + V((0, .02, .02)), top + V((0, .02, 1)), 'Yaw')
    b.use('Pitch')
    d = V((0, 0 if BARE else .24, 1)).normalized()
    x, y, z = b.frame(d)
    c = top + d * .10 * k
    ring = lambda q, t, e=1.0: [c + (x * C_(w) + y * S(w) * e) * q * k + d * t * k for w in (2 * PI * j / 9 for j in range(9))]
    b.loft([ring(.12, -.52), ring(.34, -.34), ring(.44, -.02), ring(.38, .26), ring(.24, .34)], 'tendon', (True, False))
    b.loft([ring(.25, .33), ring(.08, .26)], 'slag', (False, True))
    for j in range((0, 4, 5, 6)[stage]):         # sepals
        w = 2 * PI * j / (0, 4, 5, 6)[stage] + PI / 2
        o = x * C_(w) + y * S(w)
        b.lame(c + o * .20 * k - d * .50 * k, c + o * .44 * k + d * .34 * k, .25 * k, .10 * k, .02, up=o, stripe=j == 0)
    q = (0, [0], [0, 1, 2], [0, 1, 2, 3, 4])[stage]
    for j in q:                                 # the thorns it throws
        w = 2 * PI * j / max(1, len(q) - (stage == 3)) + PI / 2
        o = (x * C_(w) + y * S(w)) * (.0 if len(q) == 1 or (stage == 3 and j == 4) else .22) * k
        l = (1.15 if len(q) == 1 or j == 4 else 1.0) * k
        b.add_bone(f'Thorn{j + 1}', c + o + d * .15 * k, c + o * 1.9 + d * (.2 + l) * k, 'Pitch')
        b.use(f'Thorn{j + 1}')
        b.spike(c + o + d * .15 * k, c + o * 1.6 + d * (.15 + l * .55) * k, c + o * 1.9 + d * (.2 + l) * k, .105 * k, segs=4, n=6)
        b.gem(c + o * 1.05 + d * .30 * k, .10 * k, 'slag', d=d, long=.5)
    if stage == 3:                              # what is left of its meals
        b.add_bone('Meals', (0, .1, 0), (0, .5, 0), 'Body')
        b.use('Meals')
        for x_, z_, a, m in ((.95, 1.10, .4, 'steel'), (-1.10, .80, 1.9, 'steel'), (-.60, 1.45, 2.8, 'dark')):
            b.lame((x_ - .3 * C_(a), .10, z_ - .3 * S(a)), (x_ + .35 * C_(a), .20, z_ + .35 * S(a)), .24, .12, 0, m, stripe=False)
            b.tube((x_, .15, z_), (x_ + .55 * S(a), .42, z_ + .3 * C_(a)), .05, .04, 'dark', n=6, caps=(True, True))
        b.use('Body')
        for a in (.9, 2.4, 4.2):
            shroom(b, (C_(a) * 1.15, .52, S(a) * 1.15), .24, .20, (C_(a) * .4, 1, S(a) * .4), .5, 9)
    B.finish()
    return B.ob, B.rig


def barb():
    """The same plant, looking up."""
    B, b = begin('Barb', 'CHB2104', (0, .5, 0))
    b.use('Body')
    mound(b, .95, .32, 7, 'flesh', 14, lumps=.08)
    roots(b, 9, .5, 1.45, .10, 31)
    stalk(b, [(0, .1, -.05), (0, .70, -.18), (0, 1.35, 0)], .22)
    for a in [2 * PI * j / 6 + .3 for j in range(6)]:
        petal(b, a, [(.10, .18), (.46, .60), (.86, .62), (1.16, .30)], .24, 'iron', .05, team=int(a * 10) % 2 == 0, tip=.10)
    ring = lambda q, y: [(C_(w) * q, y, S(w) * q) for w in (2 * PI * j / 12 for j in range(12))]
    b.loft([ring(.18, 1.25), ring(.42, 1.48), ring(.56, 1.80), ring(.46, 1.84), ring(.36, 1.66)], 'tendon', (True, False))
    b.loft([ring(.37, 1.67), ring(.12, 1.60)], 'slag', (False, True))
    for k in range(8):
        a = 2 * PI * k / 8
        u = V((C_(a), 0, S(a)))
        petal(b, a, [(.30, 1.42), (.58, 1.62), (.82, 1.95), (.94, 2.36)], .20, 'iron' if k % 2 else 'fungus', .04, team=k % 4 == 1, tip=.10)
        b.add_bone(f'Thorn{k + 1}', u * .24 + V((0, 1.70, 0)), u * .30 + V((0, 3.0, 0)), 'Body')
        b.use(f'Thorn{k + 1}')
        b.spike(u * .24 + V((0, 1.70, 0)), u * .34 + V((0, 2.4, 0)), u * .30 + V((0, 3.0 + .15 * (k % 2), 0)), .07, segs=4, n=5, up=u)
    b.use('Body')
    b.spike((0, 1.65, 0), (0, 2.5, 0), (0, 3.35, 0), .10, segs=4, n=6, up=(0, 0, 1))
    B.finish()
    return B.ob, B.rig


def dome(r, y=0, name='Cloud', col=(.22, .85, .18), k=1.0):
    """The cloud of a spore shield: thin in the middle, thick at the edge."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=r)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.02], context='VERTS')
    for v in bm.verts:
        v.co.z = v.co.z * .72 + y
    bm.to_mesh(me)
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    lw, n1, tc = N.new('ShaderNodeLayerWeight'), N.new('ShaderNodeTexNoise'), N.new('ShaderNodeTexCoord')
    n1.inputs['Scale'].default_value, n1.inputs['Detail'].default_value = 1.6 / r * 3, 6
    L.new(tc.outputs['Object'], n1.inputs['Vector'])
    pw, mu, ad = (N.new('ShaderNodeMath') for _ in range(3))
    pw.operation, mu.operation, ad.operation = 'POWER', 'MULTIPLY', 'MULTIPLY'
    lw.inputs[0].default_value = .5
    L.new(lw.outputs['Facing'], pw.inputs[0]); pw.inputs[1].default_value = 2.6
    L.new(pw.outputs[0], mu.inputs[0]); L.new(n1.outputs[0], mu.inputs[1])
    L.new(mu.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 1.15 * k
    e, t, x, o = N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value, e.inputs[1].default_value = (*col, 1), .55
    L.new(ad.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.visible_shadow = False
    bpy.context.scene.collection.objects.link(ob)
    return ob


def canopy():
    """The spore shield: shots go in, but the cloud takes the damage."""
    B, b = begin('Canopy', 'CHB4202', (0, 1, 0))
    b.use('Body')
    mound(b, 1.7, .55, 9, 'flesh', 20, lumps=.09)
    roots(b, 14, 1.0, 3.0, .22, 40)
    curve(b, [(0, .2, 0), (.12, 1.3, -.05), (-.05, 2.6, .05), (0, 3.9, 0)], [.62, .44, .36, .42], 'fungus', 12)
    for k in range(6):          # tendons that climb the trunk
        a = 2 * PI * k / 6
        pts = [(C_(a + 1.5 * t) * (.95 - .55 * t) , .15 + 3.4 * t, S(a + 1.5 * t) * (.95 - .55 * t)) for t in (0, .2, .4, .6, .8, 1)]
        curve(b, pts, [.13, .11, .09, .08, .07, .05], 'tendon', 5)
    def cap(c, r, t=1.0, n=22, warts=7):
        c = V(c)
        ring = lambda q, y, w0=0: [c + V((C_(w) * q * r * (1 + .03 * S(5 * w)), y * r * t, S(w) * q * r * (1 + .03 * S(5 * w)))) for w in (2 * PI * j / n for j in range(n))]
        b.loft([ring(.16, .06), ring(.55, .00), ring(.95, -.03)], 'spore', (False, False))
        b.loft([ring(.95, -.03), ring(1.0, .03), ring(.97, .14), ring(.80, .31), ring(.50, .45), ring(.20, .51), ring(.04, .52)], 'fungus', (False, True))
        for j in range(warts):
            w = 2 * PI * j / warts + r
            q = .52 + .2 * (j % 2)
            egg(b, c + V((C_(w) * r * q, r * t * (.50 - .26 * q * q), S(w) * r * q)), .11 * r, 'team' if j % 2 == 0 else 'spore', (C_(w) * .5, 1, S(w) * .5), .5, 7)
    b.add_bone('Cap', (0, 3.6, 0), (0, 4.6, 0), 'Body')
    b.use('Cap')
    cap((0, 3.85, 0), 2.7)
    cap((0, 5.10, 0), 1.35, 1.1, 18, 5)
    curve(b, [(0, 4.6, 0), (0, 5.2, 0)], [.34, .26], 'fungus', 10)
    b.use('Body')
    for x, y, z, r in ((1.35, 1.75, .9, .72), (-1.30, 1.35, .75, .60), (-1.05, 2.05, -1.1, .66), (.9, 1.1, -1.35, .5)):
        curve(b, [(x * .25, y * .35, z * .25), (x * .8, y * .7, z * .8), (x, y, z)], [.17, .12, .11], 'fungus', 7)
        cap((x, y - .04, z), r, 1.1, 14, 4)
    b.use('Cap')
    for j in range(22):         # the veil
        w = 2 * PI * j / 22
        q = 2.5 + .08 * S(3 * j)
        l = 1.0 + .75 * abs(S(j * 1.7))
        bead(b, [(C_(w) * q, 3.80, S(w) * q), (C_(w) * q * 1.03, 3.8 - l * .5, S(w) * q * 1.03), (C_(w) * q, 3.8 - l, S(w) * q)], .022, (.5, 1), 'fungus')
    b.use('Body')
    R = 6.4
    if BARE:
        B.finish()
        return B.ob, B.rig
    specks(b, 190, ((-R, R), (.2, R * .7), (-R, R)), .035, seed=12, inside=lambda p: (p[0] ** 2 + p[2] ** 2 + (p[1] / .72) ** 2) < (R * .97) ** 2 and p[0] ** 2 + p[2] ** 2 > 4)
    for x, z, a in ((3.4, 2.4, .2), (4.4, .9, .1), (2.4, 3.7, -.1), (-3.5, 2.6, .1), (-2.2, 3.9, 0), (-4.5, 1.1, -.2)):
        small_skitter(b, (x, 0, z), a, .55)
    B.finish()
    dome(R)
    return B.ob, B.rig


def swatter():
    """Anti-missile: it catches them in flight, and eats them."""
    B, b = begin('Swatter', 'CHB4201', (0, .8, 0))
    b.use('Body')
    mound(b, 1.25, .50, 12, 'flesh', 18, lumps=.08)
    roots(b, 11, .8, 2.0, .15, 51)
    ring = lambda q, y: [(C_(w) * q, y, .12 + S(w) * q) for w in (2 * PI * j / 14 for j in range(14))]
    b.loft([ring(.62, .30), ring(.88, .72), ring(.84, 1.10), ring(.62, 1.26), ring(.50, 1.12)], 'tendon', (True, False))
    b.loft([ring(.51, 1.13), ring(.18, .96)], 'slag', (False, True))
    for k in range(10):
        a = 2 * PI * k / 10
        u = V((C_(a), 0, S(a)))
        b.spike(u * .60 + V((0, 1.20, .12)), u * .74 + V((0, 1.62, .12)), u * .38 + V((0, 1.78, .12)), .075, segs=3, n=5, up=u)
        if k % 2 == 0:
            petal(b, a, [(.70, .30), (1.00, .72), (1.00, 1.12), (.78, 1.42)], .26, 'iron', .06, team=k % 4 == 0, tip=.2, c=(0, .12))
    # the arm: up, over, and around what it caught
    M = V((1.75, 4.55, .95))
    md = V((.90, -.34, .28)).normalized()
    X, Y, Z = b.frame(md)
    base = [V((-.30, .7, -.55)), V((-.80, 1.7, -.85)), V((-.90, 2.8, -.75)), V((-.45, 3.8, -.35)), V((.30, 4.55, .10)), V((.95, 4.98, .50))]
    pts = smooth(base, 3)
    coil = []
    for i in range(25):
        t = i / 24
        w = 1.75 + t * 12.2
        q = .33 - .06 * t
        coil.append(M + md * (-.50 + 1.05 * t) + (X * C_(w) + Y * S(w)) * q)
    line = pts[:-1] + coil
    n = len(line)
    rad = [.34 * (1 - i / 15) + .13 * i / 15 if i <= 15 else .13 - .10 * (i - 15) / (n - 16) for i in range(n)]
    b.add_bone('Arm1', line[0], line[6], 'Body')
    b.add_bone('Arm2', line[6], line[13], 'Arm1')
    b.add_bone('Arm3', line[13], M, 'Arm2')
    held = lambda i: b.use('Arm1' if i < 2 else 'Arm2' if i < 4 else 'Arm3')
    for q, i0, i1 in (('Arm1', 0, 7), ('Arm2', 6, 14), ('Arm3', 13, n)):
        b.use(q)
        vine(b, line[i0:i1], rad[i0:i1], 'tendon', 9)
    pts = base
    rad = [rad[min(n - 1, 3 * i)] for i in range(7)]
    for i in range(0, 5):
        held(i)
        a, c = pts[i], pts[i + 1]
        b.lame(a, c, rad[i] * 1.15, rad[i] * 1.0, rad[i] * .40, up=V((-1, .5, -.6)), stripe=i % 2 == 1)
        d = (c - a).normalized()
        o = V((1, .2, .6)) - d * V((1, .2, .6)).dot(d)
        for q in (.25, .75):
            b.gem(a.lerp(c, q) + o.normalized() * rad[i] * .92, .075 * (1 - i * .08), 'spore', d=o, long=.6)
    b.use('Body')
    # the missile
    rg = lambda q, t: [M + md * t + (X * C_(w) + Y * S(w)) * q for w in (2 * PI * j / 10 for j in range(10))]
    if not BARE:
        b.loft([rg(.15, -1.25), rg(.20, -1.20), rg(.20, .82), rg(.16, 1.10), rg(.02, 1.42)], 'steel')
        b.loft([rg(.206, .60), rg(.206, .78)], 'hazard', (False, False))
    for j in range(0 if BARE else 4):
        w = PI / 4 + j * PI / 2
        o = X * C_(w) + Y * S(w)
        b.lame(M - md * 1.24 + o * .24, M - md * .74 + o * .20, .02, .26, 0, 'dark', stripe=False, up=o)
    BARE or b.loft([rg(.12, -1.26), rg(.09, -1.6), rg(.01, -2.3)], 'slag')
    for x, z, l, s_ in ((.85, -.35, 1.7, 1), (.35, -.95, 1.3, -1)):       # two that rest
        q = [V((x * .7, .7, z * .7)), V((x * 1.3, .7 + l * .55, z * 1.3)), V((x * 1.5, .7 + l, z * 1.4)), V((x * 1.1, .7 + l * 1.25, z * 1.2)), V((x * .8, .7 + l * 1.1, z * 1.1)), V((x * .95, .7 + l * .92, z * 1.15))]
        qq = smooth(q, 4)
        vine(b, qq, [.17 - .155 * i / (len(qq) - 1) for i in range(len(qq))], 'tendon', 7)
        for i in range(4):
            b.gem(q[i].lerp(q[i + 1], .5) - V((x, 0, z)).normalized() * .12, .05, 'spore', d=-V((x, 0, z)), long=.6)
    for a, z in ((.6, .30), (2.4, .24), (4.0, .28)):
        shroom(b, (C_(a) * 1.35, .62, S(a) * 1.35), z, z * .8, (C_(a) * .4, 1, S(a) * .4), .5, 9)
    B.finish()
    return B.ob, B.rig


def greatspore():
    """T3 strategic: not a blast but a plague. The seed is ready when the leaves open."""
    B, b = begin('GreatSpore', 'CHB2305', (0, 1, 0))
    b.use('Body')
    mound(b, 2.6, .85, 15, 'flesh', 26, hole=1.35, lumps=.07)
    roots(b, 18, 1.9, 4.2, .26, 61)
    c = V((0, 3.35, 0))
    egg(b, c, 1.55, 'spore', (0, 1, 0), 1.08, 22)
    rnd = random.Random(5)
    for k in range(70):         # its skin: scales that let the light out
        t = (k + .5) / 70
        ph, th = math.acos(1 - 2 * t), PI * (1 + 5 ** .5) * k
        o = V((S(ph) * C_(th), C_(ph), S(ph) * S(th)))
        x, y, z = b.frame(o, (0, 1, 0) if abs(o.y) < .9 else (0, 0, 1))
        p = c + V((o.x * 1.50, o.y * 1.62, o.z * 1.50))
        r = rnd.uniform(.27, .38)
        b.loft([[p + (x * C_(w) + y * S(w)) * r * q + z * h for w in (2 * PI * j / 6 + k for j in range(6))] for q, h in ((1, -.12), (.95, .07), (.52, .17))], ('fungus', 'flesh', 'fungus', 'tendon', 'fungus')[k % 5])
        if k % 4 == 0:
            b.spike(p + z * .1, p + z * .36, p + z * .62, .055, segs=2, n=5)
            egg(b, p + z * .64, .055, 'spore', z, 1.1, 6)
    for k in range(6):          # the cradle
        a = 2 * PI * k / 6 + PI / 6
        petal(b, a, [(1.15, .55), (2.05, 1.35), (2.50, 2.55), (2.95, 3.85), (3.75, 4.75)], 1.02, 'iron', .14, team=True, tip=.10)
        petal(b, a, [(1.05, .58), (1.92, 1.38), (2.36, 2.55), (2.80, 3.78), (3.40, 4.45)], .80, 'tendon', .04, tip=.12)
        u = V((C_(a + PI / 6), 0, S(a + PI / 6)))
        b.spike(u * 2.0 + V((0, .5, 0)), u * 3.1 + V((0, 2.6, 0)), u * 2.55 + V((0, 4.4, 0)), .24, segs=6, n=6, up=u)
        bead(b, [c + u * 1.4 - V((0, .5, 0)), u * 1.75 + V((0, 1.7, 0)), u * 1.9 + V((0, .8, 0))], .07, (.5,), 'tendon')
    b.loft([[(C_(w) * q, y, S(w) * q) for w in (2 * PI * j / 18 for j in range(18))] for q, y in ((1.2, .42), (.4, .60), (.05, .62))], 'spore', (False, True))
    curve(b, [(0, .5, 0), (0, 1.9, 0)], [.62, .42], 'tendon', 10)
    for a, q, z in ((.2, 3.0, .42), (1.3, 3.3, .30), (2.9, 3.1, .46), (4.1, 3.2, .34), (5.3, 3.0, .40)):
        shroom(b, (C_(a) * q, .5 + z * .5, S(a) * q), z, z * .85, (C_(a) * .3, 1, S(a) * .3), .6, 11)
    specks(b, 90, ((-3.4, 3.4), (1.2, 6.6), (-3.4, 3.4)), .035, seed=9)
    B.finish()
    return B.ob, B.rig


def taproot(stage=1):
    """The extractor: a root that drinks the ore. As it grows, it has more hearts."""
    B, b = begin('Taproot' + ('' if stage == 1 else str(stage)), {1: 'CHB1103', 2: 'CHB1202', 3: 'CHB1302'}[stage], (0, .6, 0))
    b.use('Body')
    for k in range((0, 0, 3, 5)[stage]):        # the new ones, around it
        a = 2 * PI * k / (0, 0, 3, 5)[stage] + .4
        q, y, r = (1.15, 1.05, .32) if stage == 2 else (1.35, 1.45 if k % 2 else 1.05, .36)
        c = V((C_(a) * q, y, S(a) * q))
        curve(b, [(C_(a) * .35, .5, S(a) * .35), (C_(a) * q * .95, .35, S(a) * q * .95), (c.x, c.y - r * .6, c.z)], [.16, .15, .10], 'tendon', 7)
        curve(b, [(c.x, c.y - r, c.z), (C_(a + .35) * q * 1.25, .45, S(a + .35) * q * 1.25), (C_(a + .5) * q * 1.55, .02, S(a + .5) * q * 1.55)], [.10, .13, .08], 'tendon', 6)
        egg(b, c, r, 'flesh', (0, 1, 0), 1.05, 10)
        for j in range(5):
            petal(b, 2 * PI * j / 5 + a, [(r * .45, y - r * .75), (r * 1.12, y - r * .1), (r * 1.10, y + r * .65), (r * .55, y + r * 1.25)], r * .58, 'iron' if j % 2 else 'fungus', .04, team=j % 2 == 1, tip=.15, c=(c.x, c.z))
        b.gem(c + V((0, r * 1.15, 0)), r * .42, 'ore', d=(0, 1, 0))
    if stage == 3:
        for k in range(5):
            a = 2 * PI * k / 5 + 1.0
            b.spike((C_(a) * .55, 1.2, S(a) * .55), (C_(a) * .95, 2.3, S(a) * .95), (C_(a) * .45, 3.3, S(a) * .45), .15, segs=6, n=6, up=(C_(a), 0, S(a)))
    for k in range(5):
        a = 2 * PI * k / 5
        pts = [(C_(a + 2.6 * t) * q, y, S(a + 2.6 * t) * q) for t, q, y in ((0, 1.35, .02), (.2, 1.0, .30), (.45, .58, .75), (.7, .42, 1.30), (1, .30, 1.85))]
        curve(b, pts, [.10, .19, .22, .19, .13], 'tendon', 7)
        b.lame(pts[1], pts[3], .22, .20, .12, up=V((C_(a + 1), .4, S(a + 1))), stripe=k % 2 == 0)
    for y, r in ((.55, .30), (1.0, .27), (1.45, .24)):
        for k in range(5):
            a = 2 * PI * (k + .5) / 5 + y * 2
            egg(b, (C_(a) * r * 1.5, y, S(a) * r * 1.5), r * .55, 'ore', (C_(a), .3, S(a)), 1.1, 7)
    b.add_bone('Heart', (0, 1.75, 0), (0, 2.6, 0), 'Body')
    b.use('Heart')
    egg(b, (0, 2.10, 0), .44, 'flesh', (0, 1, 0), 1.0, 12)
    for k in range(6):
        petal(b, 2 * PI * k / 6 + .2, [(.20, 1.80), (.50, 2.02), (.52, 2.40), (.30, 2.72)], .26, 'iron' if k % 2 else 'fungus', .05, team=k % 2 == 1, tip=.15)
    b.gem((0, 2.62, 0), .17, 'ore', d=(0, 1, 0))
    b.use('Body')
    roots(b, 9, .9, 1.7, .12, 71)
    B.finish()
    return B.ob, B.rig


def ember(stage=1):
    """Energy: a gland full of fire. The great ones are a cluster."""
    B, b = begin('EmberGland' + ('' if stage == 1 else str(stage)), {1: 'CHB1101', 2: 'CHB1201', 3: 'CHB1301'}[stage], (0, .6, 0))
    b.use('Body')
    n = (0, 0, 4, 6)[stage]
    for k in range(n):
        a = 2 * PI * k / n + .5
        q, r = (1.42, .46) if stage == 2 else (1.75, .58 if k % 2 else .46)
        cx, cz = C_(a) * q, S(a) * q
        rk = lambda e, y: [(cx + C_(w) * e * r, y * r, cz + S(w) * e * r) for w in (2 * PI * j / 11 for j in range(11))]
        b.loft([rk(.45, .1), rk(.92, .55), rk(1, 1.1), rk(.8, 1.7), rk(.4, 2.1), rk(.2, 2.25)], 'slag')
        for j in range(6):
            petal(b, 2 * PI * j / 6 + a, [(r * .66, .02), (r * 1.08, r * .55), (r * 1.15, r * 1.1), (r * .94, r * 1.75), (r * .48, r * 2.2), (r * .36, r * 2.6)], r * .30, 'iron', .05, team=j % 2 == 0, tip=.3, c=(cx, cz))
        curve(b, [(cx * .95, r * 1.0, cz * .95), (cx * .7, r * 1.6, cz * .7), (cx * .4, 1.0, cz * .4)], [.10, .12, .10], 'tendon', 7)
    if stage > 1:
        mound(b, 1.9 if stage == 2 else 2.3, .26, 27, 'flesh', 22)
        roots(b, 12, 1.5, 2.7, .15, 83)
    if stage == 3:                  # ribs around the fire
        for k in range(6):
            a = 2 * PI * k / 6 + 1.02
            u = V((C_(a), 0, S(a)))
            b.spike(u * 1.15 + V((0, .1, 0)), u * 1.75 + V((0, 2.4, 0)), u * .45 + V((0, 4.0, 0)), .19, segs=7, n=6, up=u)
    mound(b, 1.1, .30, 21, 'flesh', 16)
    roots(b, 9, .7, 1.6, .12, 81)
    ring = lambda q, y: [(C_(w) * q, y, S(w) * q) for w in (2 * PI * j / 14 for j in range(14))]
    b.loft([ring(.45, .18), ring(.84, .52), ring(.92, .95), ring(.74, 1.42), ring(.36, 1.74), ring(.22, 1.84)], 'slag')
    for k in range(7):
        a = 2 * PI * k / 7
        petal(b, a, [(.62, .10), (.98, .50), (1.06, .95), (.86, 1.46), (.44, 1.84), (.30, 2.04)], .25, 'iron', .07, team=k % 2 == 0, tip=.3)
    for k in range(3):
        a = 2 * PI * k / 3 + .5
        c = V((C_(a) * .42, 0, S(a) * .42)); o = V((C_(a) * .20, 0, S(a) * .20))
        rg = lambda q, y, m: [c + o * m + V((C_(w) * q, y, S(w) * q)) for w in (2 * PI * j / 8 for j in range(8))]
        t = 2.5 + .22 * k
        b.loft([rg(.20, 1.45, 0), rg(.15, t - .3, .8), rg(.20, t, 1), rg(.14, t, 1), rg(.12, t - .10, 1)], 'tendon', (False, False))
        b.loft([rg(.125, t - .10, 1), rg(.03, t - .12, 1)], 'slag', (False, True))
    B.finish()
    return B.ob, B.rig


def crop():
    """Storage: it swells as it fills."""
    B, b = begin('Crop', 'CHB1106', (0, .6, 0))
    b.use('Body')
    mound(b, 1.0, .25, 23, 'flesh', 14)
    roots(b, 8, .7, 1.5, .11, 91)
    for x, z, r in ((0, 0, .78), (.72, .30, .46), (-.62, .42, .50), (.10, -.72, .48)):
        egg(b, (x, .15 + r * 1.02, z), r, 'flesh', (x * .2, 1, z * .2), 1.12, 12)
        for k in range(5):
            a = 2 * PI * k / 5 + x
            petal(b, a, [(r * .50, .10), (r * 1.02, r * .7), (r * 1.06, r * 1.25), (r * .72, r * 1.85)], r * .20, 'iron' if r > .6 else 'tendon', .04, team=r > .6 and k % 2 == 0, tip=.2, c=(x, z))
        for k in range(4):
            a = 2 * PI * (k + .5) / 5 + x
            egg(b, (x + C_(a) * r * .92, .15 + r * 1.0, z + S(a) * r * .92), r * .17, 'ore', (C_(a), 0, S(a)), .7, 7)
    b.spike((0, 1.75, 0), (.05, 2.1, -.05), (.28, 2.35, -.2), .10, segs=3, n=5, up=(0, 0, 1))
    B.finish()
    return B.ob, B.rig


def hearth():
    """Energy storage: embers kept in a cage of ribs."""
    B, b = begin('Hearth', 'CHB1105', (0, .6, 0))
    b.use('Body')
    mound(b, 1.05, .28, 27, 'flesh', 16)
    roots(b, 8, .7, 1.5, .11, 97)
    egg(b, (0, 1.12, 0), .62, 'slag', (0, 1, 0), 1.25, 14)
    for k in range(6):          # the cage
        a = 2 * PI * k / 6
        u = V((C_(a), 0, S(a)))
        vine(b, smooth([u * .72 + V((0, .10, 0)), u * .96 + V((0, .75, 0)), u * .90 + V((0, 1.45, 0)), u * .50 + V((0, 2.02, 0)), u * .10 + V((0, 2.22, 0))], 3), [.11 - .005 * i for i in range(13)], 'bone', 6, up=u)
        if k % 2 == 0:
            petal(b, a + PI / 6, [(.62, .10), (.92, .55), (.90, 1.05), (.72, 1.35)], .30, 'iron', .06, team=True, tip=.12)
    for y, q in ((.62, .92), (1.55, .82)):
        b.loft([[(C_(w) * q_, y_, S(w) * q_) for w in (2 * PI * j / 18 for j in range(18))] for q_, y_ in ((q - .02, y - .05), (q + .05, y), (q - .02, y + .05))], 'tendon', (False, False))
    egg(b, (0, 2.26, 0), .20, 'iron', (0, 1, 0), .9, 8)
    b.spike((0, 2.36, 0), (.03, 2.70, -.05), (.20, 2.98, -.24), .09, segs=3, n=5, up=(0, 0, 1))
    for a, q in ((PI / 6 + PI / 3, 1.0), (PI / 6 + PI, 1.02), (PI / 6 + 5 * PI / 3, .98)):      # embers waiting outside
        c = V((C_(a) * q * 1.12, .42, S(a) * q * 1.12))
        egg(b, c, .27, 'slag', (C_(a) * .3, 1, S(a) * .3), 1.1, 9)
        for j in range(4):
            w = 2 * PI * j / 4 + a
            petal(b, w, [(.16, .12), (.31, .34), (.27, .62)], .13, 'iron', .03, c=(c.x, c.z), tip=.2)
    B.finish()
    return B.ob, B.rig


def listener():
    """Radar: an ear."""
    B, b = begin('Listener', 'CHB3101', (0, .6, 0))
    b.use('Body')
    mound(b, .8, .25, 25, 'flesh', 14)
    roots(b, 8, .5, 1.4, .10, 95)
    stalk(b, [(0, .1, -.1), (0, .85, -.30), (0, 1.6, -.28), (0, 2.15, 0)], .19)
    d = V((0, .55, .83)).normalized()
    x, y, z = b.frame(d)
    c = V((0, 2.40, .12))
    b.add_bone('Dish', (0, 2.15, 0), (0, 3.0, 0), 'Body')
    b.use('Dish')
    ring = lambda q, t: [c + x * C_(w) * q * (1 + .06 * S(3 * w)) + y * S(w) * q * (1.12 + .05 * C_(4 * w)) + d * t for w in (2 * PI * j / 18 for j in range(18))]
    b.loft([ring(.16, -.34), ring(.62, -.10), ring(1.06, .38), ring(1.10, .44), ring(.98, .38), ring(.56, .0), ring(.16, -.14)], 'fungus', (True, False))
    b.loft([ring(.17, -.13), ring(.05, -.10)], 'spore', (False, True))
    for k in range(15):          # gills
        w = 2 * PI * k / 15
        o = x * C_(w) + y * S(w) * 1.12
        b.spike(c + o * .16 - d * .10, c + o * .56 + d * .05, c + o * .98 + d * .42, .035, 'spore' if k % 3 == 0 else 'fungus', segs=4, n=4, up=d)
    b.spike(c, c + d * .5, c + d * .95, .06, segs=3, n=5)
    egg(b, c + d * .98, .10, 'spore', d, 1.1, 8)
    for k in range(5):
        w = 2 * PI * k / 5 + PI / 2
        o = x * C_(w) + y * S(w) * 1.12
        b.lame(c + o * .18 - d * .32, c + o * 1.02 + d * .34, .16, .07, .03, up=o - d, stripe=k == 0)
    for _ in both(b):
        curve(b, [c + V((.6, .8, .2)), c + V((.9, 1.5, .0)), c + V((1.25, 1.9, -.4))], [.03, .02, .012], 'tendon', 4)
        egg(b, c + V((1.25, 1.9, -.4)), .05, 'spore', (0, 1, 0), 1.2, 6)
    B.finish()
    return B.ob, B.rig


def wall():
    """Ribs. Whoever wants to pass, bleeds."""
    B, b = begin('RibWall', 'CHB5101', (0, .4, 0))
    b.use('Body')
    for k in range(9):
        x = -2.4 + .6 * k
        s = 1 if k % 2 else -1
        b.spike((x, 0, -.18 * s), (x + .05, 1.0, -.42 * s), (x, 1.75 + .2 * (k % 3), .10 * s), .19, segs=5, n=6, up=(0, 0, 1))
        b.lame((x, .02, .0), (x + .02, .95, .0), .30, .20, .05, up=(0, 0, 1), stripe=k % 3 == 1)
    curve(b, [(-2.7, .30, 0), (-1.2, .42, .1), (.3, .34, -.08), (1.6, .42, .1), (2.8, .28, 0)], [.14, .20, .20, .20, .13], 'tendon', 7)
    for x, z in ((-1.8, .35), (.9, .40), (2.0, -.35)):
        shroom(b, (x, .42, z), .22, .18, (0, 1, z), .36, 8)
    B.finish()
    return B.ob, B.rig


def row(*what):
    """Several in one scene: (function, x, z)."""
    out = None
    for f, x, z in what:
        ob, rig = f()
        rig.location = P((x, 0, z))
        rig.hide_render = True
        out = out or (ob, rig)
    return out


def post():
    """One stretch of wall, one square wide."""
    B, b = begin('RibPost', 'CHB5101', (0, .4, 0))
    b.use('Body')
    for x, s, h in ((-.26, 1, 1.0), (.28, -1, 1.16)):
        b.spike((x, 0, -.16 * s), (x + .03, .75 * h, -.40 * s), (x, 1.35 * h, .12 * s), .19, segs=5, n=6, up=(0, 0, 1))
        b.lame((x, .02, 0), (x + .02, .80, 0), .27, .22, .05, up=(0, 0, 1), stripe=x < 0)
    curve(b, [(-.56, .22, 0), (0, .36, .05), (.56, .22, 0)], [.16, .21, .16], 'tendon', 7)
    curve(b, [(0, .22, -.56), (.05, .34, 0), (0, .22, .56)], [.14, .19, .14], 'tendon', 7)
    B.finish()
    return B.ob, B.rig


# ==================================================================== how they move

def move_regent(B):
    arms = lambda x, y=0, z=0: pair('Arm', [('x', x), ('y', y), ('z', z)])
    B.walk(34, 1.15, .34, duty=.62, bob=.03, extra=lambda u, a: {'Torso': [('y', .06 * S(a)), ('x', .03 * S(2 * a))], 'Head': [('y', -.06 * S(a)), ('x', .03 * S(2 * a + 1))], 'Abdomen': [('y', -.08 * S(a - .6)), ('x', .04 * S(2 * a))],
           'Arm_L': [('x', .08 * S(a)), ('z', .03)], 'Arm_R': [('x', -.08 * S(a)), ('z', -.03)], **pair('Blade', [('x', .05 * S(2 * a))]), **pair('Hand', [('x', .06 * S(2 * a + 1))])})
    B.rest_clip(90, extra=lambda u, a: {'Torso': [('x', .03 * S(a))], 'Head': [('y', .16 * S(a)), ('z', .05 * S(2 * a))], 'Abdomen': [('x', .05 * S(a - .8))], 'Arm_L': [('x', .05 * S(a - .4))], 'Arm_R': [('x', .05 * S(a - 1.0))],
                **pair('Blade', [('x', .06 * S(a))]), **pair('Hand', [('x', .08 * S(2 * a))])})
    def slash(u):
        k, h = swing(u, .30, .46)
        k2, h2 = swing(min(1, max(0, (u - .16) / .84)), .30, .46)
        return {'Torso': [('x', -.16 * k + .34 * h2), ('y', .20 * k - .22 * h + .20 * h2)], 'Head': [('x', .10 * k - .18 * h2)], 'Body': [('move', (0, -.05 * h2, -.16 * k + .34 * h2))],
                'Arm_L': [('x', -.70 * k + .55 * h), ('y', .30 * k - .45 * h)], 'Blade_L': [('x', -.35 * k + .65 * h)],
                'Arm_R': [('x', -.70 * k2 + .55 * h2), ('y', -.30 * k2 + .45 * h2)], 'Blade_R': [('x', -.35 * k2 + .65 * h2)]}, {}
    B.clip('slash', 24, slash)
    def plant(u):               # the hands work, the blades keep away
        a = 2 * PI * u
        return {'Torso': [('x', .16 + .02 * S(a))], 'Head': [('x', .14), ('y', .06 * S(a))], **arms(-.18, .12), **pair('Blade', [('x', -.16)]),
                'Hand_L': [('x', .10 + .12 * S(2 * a)), ('y', .10 * S(a))], 'Hand_R': [('x', .10 + .12 * S(2 * a + 1.6)), ('y', -.10 * S(a + 1))]}, {}
    B.clip('build', 40, plant, step=2)
    def call(u):                # everything open: the hive hears it
        f = S(PI * min(1, u / .3) / 2) * (1 if u < .7 else max(0, 1 - (u - .7) / .3))
        q = .03 * S(40 * u) * f
        return {'Body': [('move', (0, .16 * f, 0))], 'Torso': [('x', -.30 * f + q)], 'Head': [('x', -.30 * f + q)], 'Abdomen': [('x', .22 * f)], **arms(-.75 * f, -.35 * f, .30 * f), **pair('Blade', [('x', -.55 * f)]), **pair('Hand', [('x', -.5 * f)])}, {}
    B.clip('call', 48, call, step=2)
    B.death(46, 1.35, .30, .3, extra=lambda u, f: {'Torso': [('x', .85 * f), ('z', .25 * f)], 'Head': [('x', .55 * f)], 'Abdomen': [('x', -.25 * f)], **pair('Arm', [('x', .5 * f), ('z', -.4 * f)]), **pair('Blade', [('x', .4 * f)]), **pair('Hand', [('x', .7 * f)])})


def move_mote(B):
    B.walk(16, 1.25, .40, duty=.55, bob=.05, extra=lambda u, a: {'Eye': [('x', .10 * S(2 * a - .7)), ('z', .08 * S(a - .7))]})
    B.rest_clip(80, extra=lambda u, a: {'Eye': [('y', .75 * S(a)), ('x', .14 * S(2 * a)), ('z', .08 * S(3 * a))]}, breath=.04)
    B.death(22, .70, .5, .4, extra=lambda u, f: {'Eye': [('x', 1.1 * f), ('z', .4 * f)]})


def move_vaulter(B):
    chew = lambda q: {'Jaw_U': [('x', q)], 'Jaw_D': [('x', -q)]}
    B.walk(20, .95, .30, duty=.58, bob=.05, extra=lambda u, a: chew(.08 * S(2 * a)))
    B.rest_clip(60, extra=lambda u, a: {'Body': [('x', .05 * S(a))], **chew(.10 * S(a) + .05 * S(3 * a))})
    free = {k: None for k in B.legs}
    def leap(u):                # crouch, spring, and it holds itself like an arrow
        c = S(PI * min(1, u / .24)) if u < .24 else 0
        f = 0 if u < .20 else min(1, (u - .20) / .12)
        m = {'Body': [('move', (0, -.34 * c, -.10 * c)), ('x', .16 * c - .62 * f)], **chew(-.30 * f)}
        if f == 0:
            return m, {}
        for sn, s in (('L', 1), ('R', -1)):
            m[f'Spring_{sn}_Thigh'] = [('x', -1.00 * f)]
            m[f'Spring_{sn}_Shin'] = [('x', .95 * f)]
            m[f'Front_{sn}_Thigh'] = [('x', .55 * f)]
            m[f'Mid_{sn}_Thigh'] = [('x', .35 * f)]
        return m, free
    B.clip('leap', 26, leap)
    def bite(u):
        k, h = swing(u, .25, .40)
        return {'Body': [('x', -.18 * k + .10 * h), ('move', (0, .10 * h, .10 * h))], **chew(-.38 * k + .55 * h)}, {}
    B.clip('bite', 14, bite)
    B.death(24, .62, .5, .3, extra=lambda u, f: chew(-.4 * f))


def move_pit(B):
    claws = [n for n in B.info if n.startswith('Claw')]
    def birth(u):
        f = S(PI * u) ** .8
        m = {}
        for n in claws:
            h = V(B.info[n][0]); u_ = V((h.x, 0, h.z)).normalized()
            m[n] = [('x', .34 * f * u_.z), ('z', -.34 * f * u_.x)]
        return m, {}
    B.clip('birth', 36, birth, step=2)
    B.clip('idle', 90, lambda u: ({n: [('x', .05 * S(2 * PI * u + i) * V(B.info[n][0]).normalized().z), ('z', -.05 * S(2 * PI * u + i) * V(B.info[n][0]).normalized().x)] for i, n in enumerate(claws)}, {}), step=6)


def move_taproot(B):
    B.clip('pump', 48, lambda u: ({'Heart': [('move', (0, .10 * S(2 * PI * u), 0)), ('y', .25 * S(2 * PI * u))]}, {}), step=3)


def only(B, moves):
    """Leaves out the bones that this one does not have."""
    return {k: v for k, v in moves.items() if k in B.info}


def move_form(form):
    """The three forms of the queen. The Hunter runs and leaps; the Mother gives birth; the Plague shoots."""
    def move(B):
        O = lambda m: only(B, m)
        hunter, mother, plague = (form == q for q in ('hunter', 'mother', 'plague'))
        B.walk(26 if hunter else 38 if mother else 34, 1.75 if hunter else 1.05, .46 if hunter else .30, duty=.56 if hunter else .64, bob=.05 if hunter else .03, extra=lambda u, a: O({
            'Torso': [('y', .07 * S(a)), ('x', (.16 if hunter else 0) + .03 * S(2 * a))], 'Head': [('y', -.06 * S(a)), ('x', (-.12 if hunter else 0) + .03 * S(2 * a + 1))], 'Abdomen': [('y', -.08 * S(a - .6)), ('x', .05 * S(2 * a))],
            'Arm_L': [('x', .08 * S(a)), ('z', .03)], 'Arm_R': [('x', -.08 * S(a)), ('z', -.03)], **pair('Blade', [('x', .05 * S(2 * a))]), **pair('Hand', [('x', .06 * S(2 * a + 1))]), **pair('Low', [('x', .10 * S(2 * a + .6))])}))
        B.rest_clip(90, extra=lambda u, a: O({'Torso': [('x', .03 * S(a))], 'Head': [('y', .16 * S(a)), ('z', .05 * S(2 * a))], 'Abdomen': [('x', (.07 if mother else .05) * S(a - .8))],
            'Arm_L': [('x', .05 * S(a - .4))], 'Arm_R': [('x', .05 * S(a - 1.0))], **pair('Blade', [('x', .05 * S(a))]), **pair('Hand', [('x', .08 * S(2 * a))]), **pair('Low', [('x', .08 * S(a - .5))])}))
        if plague:
            def fire(u):            # one cannon, and then the other
                k, h = swing(min(1, u / .55), .30, .42)
                k2, h2 = swing(min(1, max(0, (u - .40) / .60)), .30, .42)
                return O({'Torso': [('x', -.08 * h - .08 * h2), ('y', .10 * h - .10 * h2)], 'Head': [('x', .05 * h + .05 * h2)], 'Body': [('move', (0, 0, -.10 * h - .10 * h2))],
                          'Blade_L': [('move', (0, 0, .10 * k - .42 * h)), ('x', -.10 * h)], 'Blade_R': [('move', (0, 0, .10 * k2 - .42 * h2)), ('x', -.10 * h2)]}), {}
            B.clip('fire', 30, fire)
        else:
            def slash(u):
                k, h = swing(u, .30, .46)
                k2, h2 = swing(min(1, max(0, (u - .16) / .84)), .30, .46)
                return O({'Torso': [('x', -.16 * k + .36 * h2), ('y', .20 * k - .24 * h + .20 * h2)], 'Head': [('x', .10 * k - .18 * h2)], 'Body': [('move', (0, -.05 * h2, -.16 * k + .42 * h2))],
                        'Arm_L': [('x', -.70 * k + .55 * h), ('y', .30 * k - .45 * h)], 'Blade_L': [('x', -.35 * k + .65 * h)], 'Arm_R': [('x', -.70 * k2 + .55 * h2), ('y', -.30 * k2 + .45 * h2)], 'Blade_R': [('x', -.35 * k2 + .65 * h2)],
                        'Low_L': [('x', -.45 * k2 + .70 * h2), ('y', .25 * k2 - .50 * h2)], 'Low_R': [('x', -.45 * k + .70 * h), ('y', -.25 * k + .50 * h)]}), {}
            B.clip('slash', 22 if hunter else 26, slash)
        def plant(u):
            a = 2 * PI * u
            return O({'Torso': [('x', .16 + .02 * S(a))], 'Head': [('x', .14), ('y', .06 * S(a))], **pair('Arm', [('x', -.18 if not plague else .08), ('y', .12)]), **pair('Blade', [('x', -.16 if not plague else .10)]),
                    'Hand_L': [('x', .10 + .12 * S(2 * a)), ('y', .10 * S(a))], 'Hand_R': [('x', .10 + .12 * S(2 * a + 1.6)), ('y', -.10 * S(a + 1))], 'Low_L': [('x', .20 + .18 * S(2 * a))], 'Low_R': [('x', .20 + .18 * S(2 * a + 1.6))]}), {}
        B.clip('build', 40, plant, step=2)
        def call(u):
            f = S(PI * min(1, u / .3) / 2) * (1 if u < .7 else max(0, 1 - (u - .7) / .3))
            q = .03 * S(40 * u) * f
            return O({'Body': [('move', (0, .16 * f, 0))], 'Torso': [('x', -.30 * f + q)], 'Head': [('x', -.30 * f + q)], 'Abdomen': [('x', .22 * f)], **pair('Arm', [('x', -.75 * f if not plague else -.45 * f), ('y', -.35 * f), ('z', .30 * f)]),
                      **pair('Blade', [('x', -.55 * f if not plague else -.25 * f)]), **pair('Hand', [('x', -.5 * f)]), **pair('Low', [('x', -.6 * f), ('y', -.4 * f)])}), {}
        B.clip('call', 48, call, step=2)
        if hunter:
            free = {k: None for k in B.legs}
            def leap(u):            # crouch, spring, and blades back until it lands
                c = S(PI * min(1, u / .24)) if u < .24 else 0
                f = 0 if u < .20 else min(1, (u - .20) / .12)
                m = {'Body': [('move', (0, -.55 * c, -.15 * c)), ('x', .20 * c + .30 * f)], 'Torso': [('x', .15 * f)], 'Head': [('x', -.35 * f)], 'Abdomen': [('x', -.30 * f)], **pair('Arm', [('x', -1.0 * f), ('y', -.3 * f)]), **pair('Blade', [('x', -.5 * f)]), **pair('Low', [('x', -.7 * f)])}
                if f == 0:
                    return O(m), {}
                for sn in 'LR':
                    m[f'Front_{sn}_Thigh'], m[f'Front_{sn}_Shin'] = [('x', .55 * f)], [('x', -.35 * f)]
                    m[f'Rear_{sn}_Thigh'], m[f'Rear_{sn}_Shin'] = [('x', -.65 * f)], [('x', .45 * f)]
                return O(m), free
            B.clip('leap', 28, leap)
        if mother:
            def birth(u):
                f = S(PI * u) ** .7
                q = S(22 * u) * f
                return O({'Body': [('move', (0, -.12 * f, .10 * f))], 'Torso': [('x', .20 * f)], 'Head': [('x', -.25 * f)], 'Abdomen': [('x', .20 * f + .04 * q), ('z', .04 * q)], **pair('Arm', [('x', -.25 * f)])}), {}
            B.clip('birth', 40, birth, step=2)
        B.death(46, 1.35, .30, .3, extra=lambda u, f: O({'Torso': [('x', .85 * f), ('z', .25 * f)], 'Head': [('x', .55 * f)], 'Abdomen': [('x', -.25 * f)], **pair('Arm', [('x', (.5 if not plague else .2) * f), ('z', -.4 * f)]), **pair('Blade', [('x', (.4 if not plague else .15) * f)]), **pair('Hand', [('x', .7 * f)]), **pair('Low', [('x', .6 * f)])}))
    return move


def move_droner(B):
    B.walk(32, .62, .20, duty=.66, bob=.03, extra=lambda u, a: {'Head': [('x', .06 * S(2 * a + .8)), ('y', .04 * S(a))]})
    B.rest_clip(90, extra=lambda u, a: {'Head': [('x', .14 * S(a) + .05), ('y', .10 * S(2 * a))]}, breath=.03)
    def swarm(u):                   # it shakes them out
        f = S(PI * u) ** .7
        q = S(50 * u) * f
        return {'Body': [('move', (0, -.10 * f, 0)), ('x', .06 * f), ('z', .05 * q)], 'Head': [('x', .30 * f), ('z', -.04 * q)]}, {}
    B.clip('swarm', 26, swarm)
    B.death(34, .80, .75, .35, extra=lambda u, f: {'Head': [('x', .45 * f), ('y', .3 * f)]})


def move_broodmother(B):
    B.walk(56, 2.3, .85, duty=.68, bob=.05, sink=.10, extra=lambda u, a: {'Head': [('x', .04 * S(2 * a + .5)), ('y', .05 * S(a))], 'Abdomen': [('x', .035 * S(2 * a - .9)), ('y', .05 * S(a - .7))]})
    B.rest_clip(120, extra=lambda u, a: {'Head': [('y', .14 * S(a)), ('x', .05 * S(2 * a))], 'Abdomen': [('x', .04 * S(a - .8))]}, breath=.06)
    def bite(u):                    # the mill comes down on it
        k, h = swing(u, .34, .50)
        return {'Body': [('move', (0, .15 * k - .30 * h, -.30 * k + .55 * h)), ('x', -.08 * k + .12 * h)], 'Head': [('x', -.40 * k + .42 * h), ('z', .08 * h)], 'Abdomen': [('x', .06 * k - .10 * h)]}, {}
    B.clip('bite', 34, bite)
    def birth(u):
        f = S(PI * u) ** .7
        q = S(26 * u) * f
        return {'Body': [('move', (0, .10 * f, .12 * f))], 'Abdomen': [('x', -.20 * f + .025 * q), ('z', .02 * q)], 'Head': [('x', -.16 * f)]}, {}
    B.clip('birth', 48, birth, step=2)
    def throw(u):                   # everything that is ready goes up at once
        k, h = swing(u, .40, .52)
        return {'Body': [('move', (0, -.35 * k + .12 * h, 0)), ('x', .05 * k)], 'Abdomen': [('x', .14 * k - .16 * h)], 'Head': [('x', .12 * k - .20 * h)]}, {}
    B.clip('throw', 36, throw)
    B.death(70, 2.05, .22, .25, extra=lambda u, f: {'Head': [('x', .30 * f), ('z', .3 * f)], 'Abdomen': [('x', -.05 * f), ('z', -.12 * f)]})


def move_canopy(B):
    B.clip('idle', 100, lambda u: ({'Cap': [('move', (0, .10 * S(2 * PI * u), 0)), ('x', .035 * S(2 * PI * u + 1)), ('z', .035 * S(2 * PI * u))]}, {}), step=4)


def move_swatter(B):
    B.clip('idle', 96, lambda u: ({'Arm1': [('x', .05 * S(2 * PI * u)), ('z', .05 * S(2 * PI * u + 1.5))], 'Arm2': [('x', .07 * S(2 * PI * u - .8)), ('z', .06 * S(2 * PI * u + .5))], 'Arm3': [('x', .10 * S(2 * PI * u - 1.6)), ('y', .12 * S(2 * PI * u))]}, {}), step=4)
    def lash(u):
        k, h = swing(u, .22, .38)
        return {'Arm1': [('x', .25 * k - .30 * h), ('z', .20 * k - .25 * h)], 'Arm2': [('x', .35 * k - .40 * h), ('z', .30 * k - .30 * h)], 'Arm3': [('x', .45 * k - .60 * h), ('z', .30 * k - .40 * h)]}, {}
    B.clip('lash', 22, lash)


def thorn():
    """What the Spine throws."""
    B, b = begin('Thorn', 'CHX0001', (0, 0, 0))
    b.use('Body')
    b.spike((0, 0, -.55), (.04, .02, .10), (0, 0, 1.15), .17, segs=5, n=6)
    for k in range(4):
        a = PI / 2 * k + .4
        b.spike((C_(a) * .10, S(a) * .10, -.35), (C_(a) * .30, S(a) * .30, -.55), (C_(a) * .34, S(a) * .34, -.95), .055, segs=3, n=4)
    egg(b, (0, 0, -.60), .15, 'slag', (0, 0, -1), 1.3, 7)
    B.finish()
    return B.ob, B.rig


def sac():
    """What the Broodmother and the Warden throw far away: something about to be born."""
    B, b = begin('Sac', 'CHX0002', (0, 0, 0))
    b.use('Body')
    egg(b, (0, 0, 0), .52, 'slag', (0, 0, 1), 1.25, 10)
    for k in range(5):
        a = 2 * PI * k / 5
        o = V((C_(a), S(a), 0))
        curve(b, [V((0, 0, -.72)), o * .50 + V((0, 0, -.30)), o * .58 + V((0, 0, .15)), o * .34 + V((0, 0, .62))], [.06, .11, .10, .03], 'tendon', 6)
        b.spike(o * .54, o * .74 + V((0, 0, -.12)), o * .86 + V((0, 0, -.42)), .07, segs=3, n=4)
    B.finish()
    return B.ob, B.rig


# name -> (model, how it moves, size of the texture, share of triangles far away)
GAME = {
    'Regent': (regent, move_regent, 1024, .30),
    'Mote': (mote, move_mote, 256, .40),
    'SporeEye': (spore_eye, None, 128, .5),
    'Vaulter': (vaulter, move_vaulter, 512, .34),
    'Clutch': (clutch, None, 256, .5),
    'Pit': (lambda: pit(1), move_pit, 512, .34),
    'Spine': (lambda: spine(3, 'CHB2101'), None, 512, .34),
    'Barb': (barb, None, 512, .34),
    'Taproot': (taproot, move_taproot, 512, .34),
    'Ember': (ember, None, 512, .34),
    'Crop': (crop, None, 512, .34),
    'Hearth': (hearth, None, 512, .34),
    'Listener': (listener, None, 512, .34),
    'Post': (post, None, 256, .5),
    'Hunter': (lambda: regent('hunter'), move_form('hunter'), 1024, .30),
    'Mother': (lambda: regent('mother'), move_form('mother'), 1024, .30),
    'Plague': (lambda: regent('plague'), move_form('plague'), 1024, .30),
    'Chrysalis': (chrysalis, None, 512, .34),
    'Droner': (droner, move_droner, 512, .30),
    'Broodmother': (broodmother, move_broodmother, 1024, .28),
    'Pit2': (lambda: pit(2), move_pit, 512, .34),
    'Pit3': (lambda: pit(3), move_pit, 1024, .34),
    'Canopy': (canopy, move_canopy, 512, .34),
    'Swatter': (swatter, move_swatter, 512, .34),
    'Taproot2': (lambda: taproot(2), move_taproot, 512, .34),
    'Taproot3': (lambda: taproot(3), move_taproot, 512, .34),
    'Ember2': (lambda: ember(2), None, 512, .34),
    'Ember3': (lambda: ember(3), None, 512, .34),
    'Thorn': (thorn, None, 128, .6),
    'Sac': (sac, None, 128, .6),
}


def make(name, folder, samples=16):
    """Builds, animates, bakes and exports one for the game."""
    globals()['BARE'] = True
    f, move, size, far = GAME[name]
    stage(name)
    f()
    B = Beast.last
    if move:
        move(B)
    out = deliver(B, folder, size, far, samples)
    globals()['BARE'] = False
    return B, out


MODELS = {
    'Regent': regent,
    'Hunter': lambda: regent('hunter'),
    'Mother': lambda: regent('mother'),
    'Plague': lambda: regent('plague'),
    'Chrysalis': chrysalis,
    'Mote': mote,
    'Vaulter': vaulter,
    'Droner': droner,
    'Broodmother': broodmother,
    'Pits': lambda: row((lambda: pit(1), -7.4, .6), (lambda: pit(2), 0, 0), (lambda: pit(3), 9.2, -.9)),
    'Spines': lambda: row((lambda: spine(1), -3.4, .5), (lambda: spine(2), -1.0, .2), (lambda: spine(3), 2.3, -.4)),
    'Barb': barb,
    'Canopy': canopy,
    'Swatter': swatter,
    'GreatSpore': greatspore,
    'Economy': lambda: row((taproot, -7.0, 0), (ember, -3.6, 0), (crop, 0, 0), (hearth, 3.5, 0), (listener, 7.0, 0)),
    'RibWall': wall,
}


# v3: the rest of the land army lives in a file of its own, and joins the same tables
exec(compile(open(os.path.join(HERE, 'arsenal.py'), encoding='utf-8').read(), 'arsenal.py', 'exec'))
# v4: what flies and what swims
for _f in ('sky.py', 'sea.py'):
    if os.path.exists(os.path.join(HERE, _f)):
        exec(compile(open(os.path.join(HERE, _f), encoding='utf-8').read(), _f, 'exec'))
