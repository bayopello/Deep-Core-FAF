"""The Chthon after the Skitter: T1 like insects, T2 like animals, T3 the elite."""
import math
import os
import bpy
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 'chthon.py'), encoding='utf-8').read(), 'chthon.py', 'exec'))
S, C_, PI = math.sin, math.cos, math.pi


def begin(name, ident, body):
    B = Beast(name, ident)
    B.b.fine = False
    B.b.add_bone('Body', body, (body[0], body[1], body[2] + .5), ident)
    return B, B.b


def both(b):
    """Runs a block for the left side and then for the right one."""
    for s, n in ((1, 'L'), (-1, 'R')):
        b.side = s
        yield n
    b.side = 1


# ==================================================================== T1: insects

def slagtail():
    B, b = begin('Slagtail', 'CHL0103', (0, .80, 0))
    b.add_bone('Head', (0, .80, .60), (0, .76, 1.1), 'Body')
    b.use('Body')
    trunk(b, [(.62, .17, .15, .82), (.42, .27, .21, .83), (.18, .31, .24, .84), (-.10, .32, .25, .85), (-.38, .28, .23, .87), (-.66, .19, .18, .92)], 'tendon', 7)
    for z, w, h, l, t in ((.40, .42, .30, .27, .24), (.05, .52, .39, .29, .20), (-.32, .46, .37, .28, .10)):
        b.plate((0, .87, z), w, h, l, t)
    for _ in both(b):
        b.spike((.36, 1.10, .02), (.56, 1.30, -.04), (.62, 1.42, -.26), .055, segs=2, n=4)
        b.spike((.30, 1.08, -.36), (.48, 1.26, -.44), (.52, 1.34, -.66), .05, segs=2, n=4)
        egg(b, (.36, .84, .23), .085, 'slag', (1, -.2, 0), 1.0, 5)
    shroom(b, (.26, 1.27, -.18), .155, .13, (.35, 1, -.1), .22, 6)
    shroom(b, (-.20, 1.30, -.40), .11, .10, (-.35, 1, -.2), .2, 6)
    # the head, small: it does not fight with it
    b.use('Head')
    b.tube((0, .82, .56), (0, .80, .76), .13, .12, 'tendon', n=6, ribs=1)
    skull(b, [(.68, .16, .12, .84), (.84, .24, .16, .82), (1.06, .20, .12, .78), (1.26, .09, .05, .74)], (0, 3))
    for _ in both(b):
        b.gem((.165, .84, 1.02), .045, d=(.8, .3, .8))
        b.spike((.17, .74, 1.02), (.36, .68, 1.28), (.07, .64, 1.46), .06, segs=3, n=4)
        b.spike((.19, .92, .80), (.27, 1.05, .66), (.24, 1.14, .46), .04, segs=2, n=4)
    # the tail that spits, over the body
    T = [V(p) for p in ((0, .95, -.60), (0, 1.32, -1.08), (0, 1.88, -1.26), (0, 2.38, -.98), (0, 2.58, -.46))]
    up = 'Body'
    for i in range(4):
        n = f'Tail{i + 1}'
        b.add_bone(n, T[i], T[i + 1], up)
        b.use(n)
        r = .165 - .018 * i
        b.joint(T[i], r * 1.12, 'tendon')
        b.tube(T[i], T[i + 1], r, r * .86, 'tendon', n=6, ribs=2)
        out = (T[i] + T[i + 1]) / 2 - V((0, 1.62, -.30))
        b.lame(T[i], T[i + 1], r * 1.75, r * 1.7, r * .25, stripe=i in (1, 2), up=out)
        if i in (1, 2):
            c = (T[i] + T[i + 1]) / 2 + out.normalized() * r * 1.4
            b.spike(c, c + out.normalized() * .16, c + out.normalized() * .20 - (T[i + 1] - T[i]).normalized() * .20, .045, segs=2, n=4)
        up = n
    b.add_bone('Bulb', T[4], (0, 2.60, .1), up)
    b.add_bone('Muzzle', (0, 2.60, .50), (0, 2.60, .7), 'Bulb')
    b.use('Bulb')
    b.joint(T[4], .15, 'bone')
    egg(b, (0, 2.60, -.10), .24, 'slag', (0, .02, 1), 1.25, 8)
    trunk(b, [(-.46, .10, .10, 2.58), (-.34, .22, .22, 2.59), (-.22, .235, .235, 2.6)], 'iron', 7)
    for w in (PI / 2, PI * 7 / 6, PI * 11 / 6):
        c = lambda r, z: (C_(w) * r, 2.60 + S(w) * r, z)
        b.spike(c(.20, -.30), c(.44, .10), c(.10, .48), .075, segs=4, n=4, up=(C_(w), S(w), 0))
    B.leg('Front', ((.26, .82, .38), (.80, 1.34, .66), (1.06, .58, .98), (1.18, 0, 1.10)), .082, ribs=1, phase=0)
    B.leg('Mid', ((.30, .82, .04), (.92, 1.38, .06), (1.24, .60, .08), (1.38, 0, .09)), .082, ribs=1, phase=.36)
    B.leg('Rear', ((.26, .82, -.30), (.82, 1.36, -.58), (1.12, .60, -.96), (1.26, 0, -1.10)), .082, ribs=1, phase=.70)
    B.finish()
    tail = lambda q: {'Tail2': [('x', q)], 'Tail3': [('x', q * 1.2)], 'Tail4': [('x', q * .9)]}
    B.walk(26, .85, .30, extra=lambda u, a: {**tail(.05 * S(2 * a)), 'Head': [('y', -.08 * C_(a)), ('x', .05 * S(2 * a))]})
    B.rest_clip(extra=lambda u, a: {**tail(.05 * S(a)), 'Head': [('y', .14 * S(a))]})
    def spit(u):
        k, h = swing(u, .45, .56)
        return {'Body': [('x', -.07 * k + .05 * h), ('move', (0, -.05 * k, -.06 * k))], **tail(-.28 * k + .26 * h), 'Head': [('x', .1 * k)]}, {}
    B.clip('spit', 24, spit)
    B.death(28, .62, .5, extra=lambda u, f: {**tail(.42 * f), 'Tail1': [('z', .5 * f)], 'Head': [('x', .3 * f)]})
    return B


def borer():
    B, b = begin('Borer', 'CHL0105', (0, .60, .30))
    for n, h, t, p in (('Seg1', (0, .60, -.32), (0, .58, -.8), 'Body'), ('Seg2', (0, .56, -.98), (0, .5, -1.6), 'Seg1'), ('Drill', (0, .60, 1.0), (0, .60, 1.7), 'Body')):
        b.add_bone(n, h, t, p)
    b.use('Body')
    trunk(b, [(1.0, .42, .40, .60), (.70, .40, .38, .60), (.30, .44, .40, .60), (-.12, .42, .38, .60), (-.40, .36, .34, .60)], 'tendon', 8)
    for z, w, h in ((.58, .58, .50), (.12, .62, .54)):
        b.plate((0, .62, z), w, h, .31, .14)
    # the maw: a collar of iron with fire inside
    trunk(b, [(.84, .44, .42, .60), (.96, .55, .53, .60), (1.14, .57, .55, .60), (1.20, .50, .48, .60)][::-1], 'iron', 10, (False, True))
    b.loft([zring(1.205, .50, .48, .60, 10), zring(1.02, .30, .28, .60, 10)], 'slag', (False, True))
    for k in range(5):
        w = PI * (.10 + .2 * k)
        b.spike((C_(w) * .52, .60 + S(w) * .50, 1.05), (C_(w) * .74, .60 + S(w) * .74, 1.0), (C_(w) * .80, .60 + S(w) * .84, .74), .06, segs=2, n=4)
    b.use('Drill')
    for q in range(3):
        pts, rad = [], []
        for i in range(7):
            t = i / 6
            w = 2 * PI * q / 3 + t * 3.6
            r = .22 * (1 - t) ** .8
            pts.append((C_(w) * r, .60 + S(w) * r, 1.02 + .92 * t))
            rad.append((.17 * (1 - t) ** .75 + .012))
        curve(b, pts, rad, 'bone', 4)
    for n in both(b):
        b.add_bone('Jaw_' + n, (.46, .48, 1.06), (.8, .44, 1.5), 'Body')
        b.use('Jaw_' + n)
        b.joint((.46, .48, 1.06), .11, 'tendon')
        b.spike((.46, .48, 1.06), (1.02, .42, 1.50), (.40, .36, 2.02), .105, segs=5, n=5, up=(1, 0, 0))
    b.use('Seg1')
    trunk(b, [(-.28, .37, .34, .60), (-.60, .38, .34, .59), (-1.02, .30, .28, .57)], 'tendon', 8)
    b.plate((0, .61, -.36), .58, .51, .29, .14)
    b.plate((0, .59, -.76), .50, .44, .27, .14)
    # the brood it carries: what it eats comes out of here
    for x, y, z, r in ((-.25, 1.06, -.50, .17), (.24, 1.05, -.62, .155), (0, 1.14, -.34, .19), (.04, 1.03, -.92, .15)):
        egg(b, (x, y, z), r, 'spore', (x * .8, 1, -.25), 1.35, 6)
    b.use('Seg2')
    trunk(b, [(-.94, .31, .28, .57), (-1.30, .25, .22, .54), (-1.72, .11, .10, .50)], 'tendon', 7)
    b.plate((0, .57, -1.12), .42, .36, .25, .14)
    b.plate((0, .54, -1.44), .32, .27, .23, .14, team=False)
    b.spike((0, .55, -1.62), (0, .62, -1.95), (0, .95, -2.12), .085, segs=3, n=5)
    shroom(b, (.16, .92, -1.10), .13, .11, (.4, 1, -.2), .2, 6)
    B.stubs = []
    for z, bone in ((.62, 'Body'), (.22, 'Body'), (-.18, 'Body'), (-.58, 'Seg1'), (-.94, 'Seg1'), (-1.30, 'Seg2')):
        k = len(B.stubs) + 1
        q = 1 if z > -1 else .8
        for n in both(b):
            b.add_bone(f'Stub{k}_{n}', (.36 * q, .46, z), (.75 * q, 0, z), bone)
            b.use(f'Stub{k}_{n}')
            b.joint((.38 * q, .45, z), .085, 'tendon')
            b.spike((.38 * q, .45, z), (.88 * q, .56, z + .03), (.80 * q, 0, z + .05), .085, segs=3, n=4)
        B.stubs.append(k)
    B.finish()
    def crawl(a, k=1.0):
        m = {'Seg1': [('y', .10 * k * S(a - .8)), ('x', .06 * k * S(2 * a - .9))], 'Seg2': [('y', .16 * k * S(a - 1.7)), ('x', -.08 * k * S(2 * a - 1.8))]}
        for i in B.stubs:
            for n, ph in (('L', 0), ('R', PI)):
                w = 2 * a + ph - i * .9
                m[f'Stub{i}_{n}'] = [('y', (.42 if n == 'L' else -.42) * k * S(w)), ('z', (.30 if n == 'L' else -.30) * k * max(0, C_(w)))]
        return m
    chew = lambda q: pair('Jaw', [('y', q)])
    B.walk(30, .5, .1, bob=.025, sink=.0, extra=lambda u, a: {**crawl(a), 'Drill': [('z', 2 * PI * u / 3 * 3)], **chew(.10 * S(2 * a))})
    B.rest_clip(extra=lambda u, a: {'Seg1': [('y', .05 * S(a))], 'Seg2': [('y', .08 * S(a - 1))], 'Drill': [('z', 2 * PI * u)], **chew(.12 * S(3 * a))})
    def bite(u):
        k, h = swing(u, .4, .52)
        return {'Body': [('x', -.10 * k + .06 * h), ('move', (0, .02 * k, -.10 * k + .22 * h))], 'Drill': [('z', 4 * PI * u)], **chew(.40 * k - .22 * h), 'Seg1': [('x', .08 * k)], 'Seg2': [('x', .1 * k)]}, {}
    B.clip('bite', 22, bite)
    def die(u, f):
        m = {'Seg1': [('y', .35 * f)], 'Seg2': [('y', .55 * f), ('x', -.2 * f)], 'Drill': [('z', 3 * u)], **chew(.35 * f)}
        for i in B.stubs:
            m.update(pair(f'Stub{i}', [('z', .75 * f)]))
        return m
    B.death(30, .22, .95, extra=die)
    return B


# ==================================================================== T2: animals

def lurcher():
    """A hound: all legs, jaw and quills."""
    B, b = begin('Lurcher', 'CHL0201', (0, 1.30, 0))
    b.add_bone('Hips', (0, 1.32, -.30), (0, 1.32, -.8), 'Body')
    b.add_bone('Neck', (0, 1.42, .66), (0, 1.62, 1.1), 'Body')
    b.add_bone('Head', (0, 1.68, 1.08), (0, 1.62, 1.7), 'Neck')
    b.add_bone('Jaw', (0, 1.58, 1.16), (0, 1.48, 1.7), 'Head')
    b.add_bone('Tail1', (0, 1.36, -.98), (0, 1.42, -1.5), 'Hips')
    b.add_bone('Tail2', (0, 1.44, -1.50), (0, 1.66, -2.1), 'Tail1')
    b.use('Body')
    trunk(b, [(.86, .17, .20, 1.44), (.62, .28, .36, 1.30), (.28, .30, .42, 1.24), (-.06, .235, .31, 1.29), (-.36, .18, .22, 1.35)], 'flesh', 8)
    b.plate((0, 1.36, .54), .40, .36, .30, .20)
    b.plate((0, 1.36, .12), .37, .33, .27, .16)
    for k in range(3):       # ribs that show
        z = .44 - .19 * k
        for _ in both(b):
            curve(b, [(.30, 1.30, z), (.325, 1.10, z + .02), (.20, .90, z + .06)], [.030, .034, .015], 'bone', 4)
    # quills: they fly in bursts
    for _ in both(b):
        for k in range(4):
            z = .58 - .22 * k
            b.spike((.13, 1.62, z), (.22, 1.92, z - .10), (.34, 2.20 - .05 * k, z - .52), .045, segs=2, n=4)
        egg(b, (.17, 1.60, .28), .07, 'spore', (.4, 1, 0), 1.2, 5)
        egg(b, (.16, 1.60, .04), .06, 'spore', (.4, 1, 0), 1.2, 5)
    for n in both(b):
        b.add_bone('Quill_' + n, (.24, 1.90, .55), (.24, 1.90, .8), 'Body')
    b.use('Hips')
    trunk(b, [(-.28, .18, .22, 1.35), (-.58, .22, .26, 1.32), (-.84, .22, .25, 1.30), (-1.06, .09, .10, 1.35)], 'flesh', 8)
    b.plate((0, 1.38, -.66), .32, .27, .28, .10)
    b.use('Tail1')
    curve(b, [(0, 1.36, -.98), (0, 1.38, -1.25), (0, 1.46, -1.54)], [.095, .075, .06], 'tendon', 5)
    b.spike((0, 1.44, -1.10), (0, 1.62, -1.20), (0, 1.66, -1.42), .035, segs=2, n=4)
    b.use('Tail2')
    curve(b, [(0, 1.46, -1.52), (0, 1.58, -1.82), (0, 1.80, -2.06)], [.06, .045, .03], 'tendon', 5)
    b.spike((0, 1.76, -2.02), (0, 1.98, -2.22), (0, 2.26, -2.18), .055, segs=3, n=4)
    b.use('Neck')
    curve(b, [(0, 1.36, .66), (0, 1.50, .88), (0, 1.66, 1.10)], [(.17, .21), (.14, .18), (.13, .15)], 'flesh', 7)
    b.lame((0, 1.44, .66), (0, 1.76, 1.12), .17, .15, .13, up=(0, 1, -.5))
    # the head: a long wedge, mostly jaw
    b.use('Head')
    skull(b, [(1.00, .15, .13, 1.76), (1.16, .23, .18, 1.72), (1.42, .19, .15, 1.68), (1.72, .12, .10, 1.63), (1.92, .06, .05, 1.60)], (0, 3))
    for _ in both(b):
        b.gem((.185, 1.75, 1.36), .048, d=(.8, .35, .7))
        b.gem((.150, 1.74, 1.50), .034, d=(.8, .35, .7))
        b.spike((.17, 1.80, 1.12), (.32, 1.98, .92), (.34, 2.06, .56), .06, segs=3, n=4)
        b.spike((.09, 1.57, 1.80), (.12, 1.44, 1.86), (.085, 1.34, 1.80), .034, segs=2, n=4)
        b.spike((.13, 1.58, 1.60), (.16, 1.48, 1.63), (.12, 1.42, 1.60), .026, segs=1, n=4)
    b.use('Jaw')
    b.loft([[(x * w, c + y * h, z) for x, y in ((1, .5), (-1, .5), (-.7, -1), (.7, -1))] for z, w, h, c in ((1.08, .16, .09, 1.56), (1.34, .15, .07, 1.52), (1.64, .09, .05, 1.47), (1.84, .045, .03, 1.45))], 'iron')
    b.loft([[(x * w, 1.565 - .10 * (z - 1.1), z) for x in (1, -1)] for z, w in ((1.12, .10), (1.36, .09), (1.60, .05))], 'slag', (False, False), closed=False)
    for _ in both(b):
        for z, h in ((1.78, .19), (1.60, .15), (1.44, .11)):
            x = .15 - .14 * (z - 1.34)
            b.spike((x, 1.50, z), (x + .03, 1.58, z + .02), (x - .005, 1.50 + h, z - .02), .030, segs=1, n=4)
    B.leg('Front', ((.27, 1.22, .56), (.40, .84, .36), (.38, .34, .60), (.39, 0, .66)), .095, phase=0, foot='paw', ribs=1, knee=False)
    B.leg('Rear', ((.22, 1.28, -.72), (.38, .88, -.44), (.36, .44, -.98), (.38, 0, -.86)), .105, parent='Hips', phase=.5, foot='paw', ribs=1, heavy=1.05, knee=False)
    for (n, s), L in B.legs.items():      # a gallop: the pairs almost together
        L['phase'] = {('Front', 1): .0, ('Front', -1): .10, ('Rear', 1): .48, ('Rear', -1): .56}[n, s]
    B.finish()
    def run(u, a):
        q = S(a + .4)
        return {'Body': [('x', .16 * S(a + .9))], 'Hips': [('x', -.34 * q)], 'Neck': [('x', -.14 * S(a + .9))], 'Head': [('x', -.05 * S(a))], 'Jaw': [('x', .16 + .08 * S(2 * a))],
                'Tail1': [('x', .30 * S(a - .5))], 'Tail2': [('x', .30 * S(a - 1.2))]}
    B.walk(18, 1.75, .36, duty=.40, bob=.0, sink=.08, extra=lambda u, a: {**run(u, a), 'Body': run(u, a)['Body'] + [('move', (0, .09 * S(a * 1 - .6), 0))]})
    B.rest_clip(extra=lambda u, a: {'Neck': [('y', .22 * S(a))], 'Head': [('y', .16 * S(a - .4)), ('x', .05 * S(2 * a))], 'Jaw': [('x', .08 + .08 * max(0, S(3 * a)))], 'Tail1': [('y', .25 * S(2 * a))], 'Tail2': [('y', .3 * S(2 * a - 1))]})
    def bite(u):
        k, h = swing(u, .32, .48)
        return {'Body': [('x', -.16 * k + .12 * h), ('move', (0, .03 * k - .05 * h, -.16 * k + .30 * h))], 'Neck': [('x', -.30 * k + .22 * h)], 'Head': [('x', .12 * k)], 'Jaw': [('x', .62 * k - .04 * h)], 'Hips': [('x', .1 * k)], 'Tail1': [('x', -.3 * k)]}, {}
    B.clip('bite', 14, bite)
    B.death(24, .98, 1.1, .2, extra=lambda u, f: {'Neck': [('x', .35 * f), ('y', .3 * f)], 'Head': [('x', .2 * f)], 'Jaw': [('x', .45 * f)], 'Tail1': [('x', -.3 * f)], 'Hips': [('y', .2 * f)]})
    return B


def ramback():
    """The tank: a wall of a head on four pillars."""
    B, b = begin('Ramback', 'CHL0202', (0, 1.25, 0))
    b.add_bone('Head', (0, 1.25, 1.00), (0, 1.0, 1.8), 'Body')
    b.add_bone('Guns', (0, 2.06, .10), (0, 2.1, .6), 'Body')
    b.use('Body')
    trunk(b, [(1.12, .36, .38, 1.22), (.70, .58, .56, 1.24), (.15, .66, .64, 1.24), (-.45, .58, .56, 1.18), (-.98, .40, .40, 1.08), (-1.30, .14, .16, 1.0)], 'flesh', 8)
    for z, w, h, l, t, y in ((.62, .78, .68, .40, .18, 1.32), (.08, .86, .74, .42, .12, 1.32), (-.46, .78, .66, .40, .06, 1.24), (-.94, .58, .48, .36, .02, 1.12)):
        b.plate((0, y, z), w, h, l, t)
    for _ in both(b):
        for z, y, r in ((.55, 1.62, .10), (.0, 1.68, .11), (-.52, 1.54, .10)):
            b.spike((.66, y, z), (1.02, y + .16, z - .02), (1.12, y + .34, z - .36), r, segs=3, n=4)
        egg(b, (.72, 1.16, .34), .12, 'slag', (1, -.3, 0), .9, 6)
        egg(b, (.70, 1.12, -.20), .11, 'slag', (1, -.3, 0), .9, 6)
    # the wood it has grown: shelves and caps on the rump
    shroom(b, (.34, 1.92, -.62), .30, .24, (.30, 1, -.25), .34, 7)
    shroom(b, (-.22, 1.98, -.46), .22, .19, (-.25, 1, -.1), .32, 7)
    shroom(b, (-.30, 1.66, -1.02), .19, .15, (-.35, 1, -.5), .28, 6)
    b.spike((0, 1.05, -1.18), (0, 1.02, -1.62), (0, .62, -1.86), .11, segs=3, n=5)
    # two vents on the back that shoot
    b.use('Guns')
    b.loft([[(x * w, y * h + 2.12, z) for x, y in ((1, -.5), (1, .3), (.6, 1), (-.6, 1), (-1, .3), (-1, -.5))] for z, w, h in ((-.26, .24, .15), (-.05, .36, .22), (.24, .34, .20), (.36, .26, .15))], 'iron')
    for n in both(b):
        b.tube((.19, 2.16, .20), (.19, 2.18, .82), .115, .095, 'bone', n=7, ribs=2)
        b.tube((.19, 2.18, .80), (.19, 2.18, .83), .100, .075, 'slag', n=7, caps=(False, True))
        b.add_bone('Muzzle_' + n, (.19, 2.18, .88), (.19, 2.18, 1.0), 'Guns')
    stripe(b, [(0, 2.30, -.16), (0, 2.335, 0), (0, 2.32, .24)], .12, .05)
    # the ram
    b.use('Head')
    b.tube((0, 1.22, .86), (0, 1.16, 1.20), .36, .34, 'tendon', n=8, ribs=1)
    secs = [(1.12, .46, .40, 1.20), (1.42, .60, .50, 1.12), (1.78, .52, .44, 1.00), (2.06, .32, .30, .88), (2.18, .16, .16, .80)]
    skull(b, secs, None)
    # frill: a crest behind the skull that covers the body from the front
    arc = [PI * (.02 + .16 * k) for k in range(7)]
    rr = []
    for rad, z in ((.52, 1.40), (.92, 1.12), (1.02, 1.00), (.92, 1.00), (.52, 1.22)):
        rr.append([(C_(w) * rad * .98, 1.12 + S(w) * rad * .98, z) for w in arc])
    b.loft(rr + [rr[0]], 'iron', (False, False), closed=False)
    b.loft([[(C_(w) * r1, 1.12 + S(w) * r1, z) for w in arc[1:-1]] for r1, z in ((.62, 1.355), (.74, 1.29), (.84, 1.20))], 'team', (False, False), closed=False)
    for k in range(1, 6):
        w = arc[k]
        b.spike((C_(w) * .92, 1.12 + S(w) * .92, 1.05), (C_(w) * 1.12, 1.12 + S(w) * 1.14, 1.0), (C_(w) * 1.22, 1.12 + S(w) * 1.30, .80), .085, segs=2, n=4)
    # horns: one that lifts and two that gore
    b.spike((0, 1.20, 1.78), (0, 1.22, 2.42), (0, 1.86, 2.66), .20, segs=5, n=6)
    b.loft([[(x * w, y, z) for x in (1, 0, -1)] for w, y, z in ((.20, 1.62, 1.44), (.26, 1.46, 1.74), (.15, 1.22, 2.02))], 'bone', (False, False), closed=False)
    for _ in both(b):
        b.spike((.40, .88, 1.60), (.98, .62, 2.05), (.42, .70, 2.72), .15, segs=5, n=5, up=(1, 0, 0))
        b.gem((.46, 1.22, 1.74), .07, d=(.8, .3, .7))
        b.gem((.40, 1.16, 1.92), .05, d=(.8, .3, .7))
    B.leg('Front', ((.52, 1.10, .62), (.84, .78, .40), (.78, .36, .70), (.80, 0, .74)), .205, phase=0, foot='hoof', ribs=1, heavy=1.18)
    B.leg('Rear', ((.46, 1.04, -.62), (.80, .80, -.34), (.74, .36, -.80), (.76, 0, -.70)), .195, phase=.25, foot='hoof', ribs=1, heavy=1.18)
    B.finish()
    B.walk(30, .95, .22, duty=.64, bob=.03, extra=lambda u, a: {'Head': [('x', .05 * S(2 * a + .6)), ('y', -.05 * C_(a))]})
    keep = {k: L['phase'] for k, L in B.legs.items()}
    for (n, s), L in B.legs.items():
        L['phase'] = {('Front', 1): .0, ('Front', -1): .12, ('Rear', 1): .5, ('Rear', -1): .62}[n, s]
    B.walk(18, 1.55, .34, duty=.44, bob=.0, sink=.06, name='charge', extra=lambda u, a: {'Body': [('x', .05 + .09 * S(a + .8)), ('move', (0, .07 * S(a - .6), 0))], 'Head': [('x', .30 - .08 * S(a + .8))]})
    for k, L in B.legs.items():
        L['phase'] = keep[k]
    B.rest_clip(extra=lambda u, a: {'Head': [('x', .06 * S(a)), ('y', .10 * S(a - .6))]})
    def gore(u):
        k, h = swing(u, .38, .54)
        return {'Body': [('x', .05 * k - .06 * h), ('move', (0, -.04 * k, -.14 * k + .24 * h))], 'Head': [('x', .32 * k - .50 * h), ('y', .10 * k - .10 * h)]}, {}
    B.clip('gore', 24, gore)
    B.death(34, .70, .30, .3, extra=lambda u, f: {'Head': [('x', .34 * f), ('z', -.25 * f)]})
    return B


def cindertick():
    """A toad with a furnace for a back. It hops, and it bursts."""
    B, b = begin('CinderTick', 'CHL0203', (0, .85, 0))
    b.add_bone('Head', (0, .82, .50), (0, .7, 1.1), 'Body')
    b.add_bone('Sac', (0, .98, -.10), (0, 1.5, -.3), 'Body')
    b.use('Body')
    trunk(b, [(.66, .28, .22, .80), (.36, .42, .32, .78), (-.10, .46, .34, .76), (-.56, .38, .30, .78), (-.88, .14, .14, .82)], 'flesh', 8)
    b.use('Sac')
    c, r = V((0, 1.22, -.24)), .66
    b.loft([[(c.x + C_(w) * r * k, c.y + r * .92 * q, c.z + S(w) * r * 1.08 * k) for w in (2 * PI * j / 9 for j in range(9))] for q, k in ((-.75, .62), (-.38, .92), (.06, 1), (.48, .86), (.82, .54), (.98, .16))], 'slag')
    for z, q in ((.36, .84), (.02, 1.0), (-.34, .99), (-.70, .76)):          # ribs around the furnace
        arc = [PI * (-.12 + .155 * k) for k in range(9)]
        curve(b, [(C_(w) * (r + .05) * q, c.y + S(w) * (r * .92 + .05) * q, z + c.z * .25 + .06) for w in arc], [.050, .062, .072, .082, .092, .082, .072, .062, .050], 'iron', 4, up=(0, 0, 1))
        b.spike((0, c.y + (r * .92 + .06) * q, z), (0, c.y + (r + .28) * q, z - .06), (0, c.y + (r + .38) * q, z - .32), .06, segs=2, n=4)
    stripe(b, [(0, c.y + .54, .34), (0, c.y + .68, .02), (0, c.y + .68, -.38), (0, c.y + .54, -.72)], .15, .06)
    for x, y, z, q, d in ((.44, 1.62, -.30, .16, (.8, 1, -.1)), (-.48, 1.52, -.06, .14, (-.9, 1, .1)), (-.30, 1.62, -.66, .17, (-.5, 1, -.8)), (.38, 1.42, -.74, .12, (.7, .8, -.9))):
        shroom(b, (x, y, z), q, q * .85, d, .2, 6)
    # a wide mouth with fire in it
    b.use('Head')
    skull(b, [(.46, .36, .22, .84), (.74, .46, .24, .82), (1.02, .40, .18, .76), (1.24, .22, .10, .70)], (1, 3))
    b.loft([[(x * w, .66 + y, z) for x, y in ((1, .03), (-1, .03), (-1, -.03), (1, -.03))] for z, w in ((.66, .43), (1.00, .40), (1.26, .22), (1.30, .12))], 'slag')
    b.loft([[(x * w, c2 + y * h, z) for x, y in ((1, .5), (-1, .5), (-.75, -1), (.75, -1))] for z, w, h, c2 in ((.56, .36, .10, .58), (.98, .40, .08, .58), (1.24, .22, .05, .59))], 'iron')
    for _ in both(b):
        b.joint((.30, 1.02, .80), .115, 'flesh')
        b.gem((.325, 1.045, .885), .070, d=(.5, .2, .9))
        for x, z in ((.38, 1.0), (.26, 1.18)):
            b.spike((x, .74, z), (x + .03, .62, z + .05), (x - .01, .53, z + .02), .032, segs=1, n=4)
        b.spike((.36, .96, .62), (.56, 1.10, .48), (.60, 1.18, .22), .055, segs=2, n=4)
    B.leg('Front', ((.38, .78, .40), (.74, .72, .16), (.76, .28, .50), (.80, 0, .60)), .088, phase=0, foot='paw', ribs=1, knee=False)
    B.leg('Rear', ((.38, .76, -.42), (.92, .98, .02), (.98, .24, -.62), (1.02, 0, -.38)), .110, phase=.5, foot='paw', ribs=1)
    for (n, s), L in B.legs.items():
        L['phase'] = {'Front': .0, 'Rear': .42}[n] + (0 if s > 0 else .06)
    B.finish()
    slosh = lambda a, k: {'Sac': [('x', k * S(a)), ('z', k * .6 * S(a + 1))]}
    B.walk(20, 1.15, .30, duty=.44, bob=0, sink=.05, extra=lambda u, a: {'Body': [('x', .16 * S(a + .8)), ('move', (0, .13 * S(a - .7), 0))], 'Head': [('x', -.12 * S(a + .8))], **slosh(a - 1.4, .09)})
    B.rest_clip(48, extra=lambda u, a: {'Head': [('y', .10 * S(a))], **slosh(2 * a, .035)})
    def burst(u):
        k, h = swing(u, .7, .9)
        return {'Body': [('move', (0, -.14 * k + .3 * h, 0)), ('x', -.14 * k)], 'Head': [('x', -.35 * k)], **slosh(26 * u, .10 * k)}, {}
    B.clip('burst', 18, burst)
    B.death(20, .45, .3, .35, extra=lambda u, f: {'Head': [('x', .2 * f)], 'Sac': [('x', .2 * f)]})
    return B


def shepherd():
    """A cap that floats: gills that glow, a crystal and arms that mend."""
    B, b = begin('Shepherd', 'CHL0206', (0, 2.00, 0))
    b.add_bone('Core', (0, 1.72, 0), (0, 1.2, 0), 'Body')
    b.use('Body')
    wheel(b, [(.24, 1.80), (.80, 1.78), (1.02, 1.82), (1.10, 1.93), (1.00, 2.14), (.72, 2.34), (.34, 2.47), (.08, 2.50)], 'fungus', 12, (False, True))
    wheel(b, [(.98, 1.80), (.62, 1.70), (.34, 1.74)], 'spore', 12)
    for k in range(6):            # armour like petals
        w = 2 * PI * k / 6 + PI / 6
        d, t = V((C_(w), 0, S(w))), V((-S(w), 0, C_(w)))
        rr = []
        for rad, y, half in ((.22, 2.53, .10), (.62, 2.44, .25), (.96, 2.23, .31), (1.17, 1.98, .20), (1.24, 1.84, .05)):
            p = d * rad + V((0, y, 0))
            rr.append([p + t * half - V((0, .05, 0)), p + t * half * .4 + V((0, .05, 0)) + d * .03, p - t * half * .4 + V((0, .05, 0)) + d * .03, p - t * half - V((0, .05, 0))])
        b.loft(rr, 'iron')
        if k % 2:
            b.loft([[q + V((0, .025, 0)) + d * .02 for q in (d * rad + V((0, y, 0)) + t * half, d * rad + V((0, y + .035, 0)), d * rad + V((0, y, 0)) - t * half)] for rad, y, half in ((.40, 2.535, .04), (.66, 2.465, .09), (.92, 2.30, .08), (1.06, 2.17, .03))], 'team', (False, False), closed=False)
        else:
            p = d * .92 + V((0, 2.26, 0))
            b.spike(p, p + d * .34 + V((0, .20, 0)), p + d * .26 + V((0, .72, 0)), .085, segs=4, n=4)
    b.gem((0, 2.56, 0), .13, 'crystal', (0, 1, 0), 1.2)
    b.use('Core')
    wheel(b, [(.32, 1.80), (.26, 1.62), (.20, 1.56)], 'tendon', 7)
    b.loft([[(C_(w) * q, y, S(w) * q) for w in (2 * PI * j / 6 for j in range(6))] for y, q in ((1.62, .13), (1.42, .25), (1.10, .20), (.82, .03))], 'crystal')
    for k in range(3):
        w = 2 * PI * k / 3 + .5
        curve(b, [(C_(w) * .22, 1.64, S(w) * .22), (C_(w) * .34, 1.36, S(w) * .34), (C_(w) * .20, 1.0, S(w) * .20)], [.05, .045, .015], 'iron', 4)
    arms = []
    for k in range(5):
        w = 2 * PI * k / 5 + PI / 2
        d = V((C_(w), 0, S(w)))
        a1, a2 = f'Arm{k + 1}', f'Hand{k + 1}'
        p = [d * .56 + V((0, 1.72, 0)), d * .78 + V((0, 1.22, 0)), d * .62 + V((0, .72, 0))]
        b.add_bone(a1, p[0], p[1], 'Body')
        b.add_bone(a2, p[1], p[2], a1)
        b.use(a1)
        b.tube(p[0], p[1], .075, .055, 'tendon', n=5, ribs=2)
        b.lame(p[0], p[1], .085, .08, .045, stripe=False, up=d)
        b.use(a2)
        b.joint(p[1], .085)
        b.tube(p[1], p[2], .055, .035, 'tendon', n=5, ribs=2)
        egg(b, p[2], .075, 'spore', (0, -1, 0), 1.2, 5)
        s = d.cross(V((0, 1, 0)))
        for q in (-1, 1):
            b.spike(p[2], p[2] + s * q * .16 - V((0, .14, 0)) + d * .06, p[2] + s * q * .05 - V((0, .36, 0)), .032, segs=2, n=4)
        arms.append((a1, a2, w))
    B.finish()
    def drift(a, k):
        m = {'Body': [('move', (0, .07 * S(a), 0)), ('x', .03 * S(a + 1))], 'Core': [('y', a / 3 * 0 + .3 * S(a))]}
        for i, (a1, a2, w) in enumerate(arms):
            q = S(a - .7 - i * .5)
            m[a1] = [('x', k * q * S(w) - .10 * S(w)), ('z', -k * q * C_(w) + .10 * C_(w))]
            m[a2] = [('x', 1.5 * k * S(a - 1.6 - i * .5) * S(w)), ('z', -1.5 * k * S(a - 1.6 - i * .5) * C_(w))]
        return m
    B.clip('walk', 40, lambda u: ({**drift(2 * PI * u, .16), 'Body': [('x', .10), ('move', (0, .07 * S(2 * PI * u), 0))]}, {}))
    B.clip('idle', 60, lambda u: (drift(2 * PI * u, .10), {}), 3)
    def mend(u):
        k = S(PI * u)
        m = {'Body': [('move', (0, .14 * k, 0))]}
        for a1, a2, w in arms:
            m[a1] = [('x', -.55 * k * S(w)), ('z', .55 * k * C_(w))]
            m[a2] = [('x', -.35 * k * S(w)), ('z', .35 * k * C_(w))]
        return m, {}
    B.clip('mend', 30, mend)
    def die(u):
        f = min(1, u / .6) ** 2
        m = {'Body': [('move', (0, -1.15 * f, 0)), ('z', .42 * f), ('x', .25 * f)], 'Core': [('x', .8 * f)]}
        for a1, a2, w in arms:
            m[a1] = [('x', -1.1 * f * S(w)), ('z', 1.1 * f * C_(w))]
            m[a2] = [('x', -.5 * f * S(w)), ('z', .5 * f * C_(w))]
        return m, {}
    B.clip('death', 30, die)
    return B


def veilcap():
    """A slow grazer with a grove on its back; the grove hides the herd."""
    B, b = begin('Veilcap', 'CHL0207', (0, .95, 0))
    b.add_bone('Head', (0, .92, .84), (0, .8, 1.4), 'Body')
    b.add_bone('Grove', (0, 1.42, -.08), (0, 2.3, -.1), 'Body')
    b.use('Body')
    trunk(b, [(.94, .26, .24, .92), (.56, .46, .36, .90), (0, .56, .42, .90), (-.56, .46, .36, .90), (-1.02, .16, .16, .90)], 'flesh', 8)
    for z, w, h, l, t in ((.56, .64, .48, .34, .16), (.06, .74, .58, .36, .10), (-.44, .66, .50, .36, .02)):
        b.plate((0, .96, z), w, h, l, t)
    for _ in both(b):
        for z in (.36, -.12, -.58):
            shroom(b, (.60 - .05 * abs(z), 1.22, z), .19, .13, (.62, 1, 0), .16, 7)
    b.spike((0, .94, -.94), (0, .92, -1.3), (0, .70, -1.5), .09, segs=2, n=5)
    # the grove
    b.use('Grove')
    curve(b, [(0, 1.30, -.06), (.03, 1.72, -.10), (0, 2.16, -.02)], [.27, .19, .21], 'fungus', 8)
    wheel(b, [(.20, 1.92), (.40, 1.80), (.44, 1.68)], 'spore', 8)
    wheel(b, [(.21, 1.95), (.42, 1.82), (.45, 1.68)], 'fungus', 8)
    wheel(b, [(.22, 2.22), (.94, 2.06)], 'spore', 12)
    wheel(b, [(.94, 2.06), (1.02, 2.10), (1.00, 2.22), (.80, 2.44), (.44, 2.62), (.10, 2.68)], 'fungus', 12, (False, True))
    for k in range(7):            # warts of the owner's colour and a hanging veil
        w = 2 * PI * k / 7
        if k % 2 == 0:
            egg(b, (C_(w) * .62, 2.52, S(w) * .62), .14, 'team', (C_(w) * .5, 1, S(w) * .5), .55, 6)
        else:
            egg(b, (C_(w) * .66, 2.50, S(w) * .66), .11, 'spore', (C_(w) * .5, 1, S(w) * .5), .55, 6)
        egg(b, (C_(w + .3) * .90, 2.31, S(w + .3) * .90), .075, 'spore', (C_(w + .3), 1, S(w + .3)), .6, 5)
        b.spike((C_(w) * .90, 2.08, S(w) * .90), (C_(w) * .97, 1.86, S(w) * .97), (C_(w) * .84, 1.52, S(w) * .84), .035, 'spore', segs=2, n=3)
    egg(b, (0, 2.68, 0), .17, 'team', (0, 1, 0), .5, 6)
    curve(b, [(.38, 1.36, .28), (.62, 1.62, .40), (.66, 1.86, .44)], [.11, .08, .08], 'fungus', 6)
    shroom(b, (.66, 1.86, .44), .34, .27, (.15, 1, .1), .06, 8)
    curve(b, [(-.38, 1.36, -.42), (-.60, 1.52, -.58), (-.64, 1.70, -.64)], [.11, .08, .08], 'fungus', 6)
    shroom(b, (-.64, 1.70, -.64), .38, .29, (-.15, 1, -.15), .06, 8)
    # a blunt head with feelers
    b.use('Head')
    b.tube((0, .92, .78), (0, .88, 1.02), .21, .19, 'flesh', n=7, ribs=1)
    skull(b, [(.94, .22, .18, .92), (1.16, .30, .21, .88), (1.44, .24, .16, .80), (1.62, .12, .08, .74)], (0, 2))
    for _ in both(b):
        b.gem((.255, .93, 1.32), .05, 'spore', d=(.9, .3, .5))
        b.gem((.215, .90, 1.44), .038, 'spore', d=(.9, .3, .5))
        curve(b, [(.12, 1.04, 1.24), (.26, 1.34, 1.46), (.30, 1.42, 1.86)], [.034, .024, .014], 'tendon', 4)
        egg(b, (.30, 1.42, 1.88), .05, 'spore', (0, .2, 1), 1.1, 5)
        b.spike((.18, .72, 1.42), (.30, .62, 1.66), (.12, .58, 1.80), .05, segs=2, n=4)
    B.leg('Front', ((.46, .88, .48), (.80, .74, .36), (.80, .30, .62), (.84, 0, .68)), .130, phase=0, foot='hoof', ribs=1, knee=False)
    B.leg('Rear', ((.44, .88, -.52), (.78, .74, -.34), (.78, .30, -.72), (.82, 0, -.62)), .130, phase=.25, foot='hoof', ribs=1, knee=False)
    B.finish()
    B.walk(34, .72, .16, duty=.66, bob=.022, extra=lambda u, a: {'Grove': [('z', .035 * S(a - .8)), ('x', .025 * S(2 * a - .8))], 'Head': [('y', -.06 * C_(a)), ('x', .04 * S(2 * a))]})
    B.rest_clip(extra=lambda u, a: {'Grove': [('z', .02 * S(a)), ('x', .02 * S(a + 1))], 'Head': [('x', .12 + .10 * S(a)), ('y', .10 * S(a + .5))]})
    B.death(34, .56, .2, .3, extra=lambda u, f: {'Grove': [('z', .5 * f), ('x', .15 * f)], 'Head': [('x', .35 * f)]})
    return B


# ==================================================================== T3: the elite

def mantle():
    """Tall and thin under a cloak of shelf fungus, with two scythes."""
    B, b = begin('Mantle', 'CHL0303', (0, 1.45, 0))
    b.add_bone('Abdomen', (0, 1.42, -.42), (0, 1.3, -1.2), 'Body')
    b.add_bone('Torso', (0, 1.55, .34), (0, 2.5, .6), 'Body')
    b.add_bone('Head', (0, 2.72, .72), (0, 2.8, 1.2), 'Torso')
    b.add_bone('Jaw', (0, 2.68, .86), (0, 2.56, 1.2), 'Head')
    b.use('Body')
    trunk(b, [(.60, .20, .22, 1.58), (.36, .32, .30, 1.50), (0, .36, .30, 1.45), (-.30, .28, .26, 1.44), (-.50, .20, .20, 1.42)], 'tendon', 8)
    b.plate((0, 1.50, .16), .46, .34, .30, .16)
    b.plate((0, 1.48, -.24), .42, .32, .28, .10)
    b.use('Abdomen')
    trunk(b, [(-.42, .20, .20, 1.42), (-.74, .33, .30, 1.38), (-1.14, .30, .27, 1.28), (-1.52, .15, .14, 1.14)], 'tendon', 8)
    for z, w, h, y in ((-.62, .42, .36, 1.42), (-.98, .40, .34, 1.35), (-1.32, .30, .26, 1.24)):
        b.plate((0, y, z), w, h, .27, .04)
    b.spike((0, 1.15, -1.46), (0, 1.12, -1.92), (0, 1.62, -2.18), .10, segs=4, n=5)
    for _ in both(b):
        egg(b, (.32, 1.32, -.80), .10, 'spore', (1, -.2, 0), 1, 6)
        egg(b, (.29, 1.24, -1.14), .085, 'spore', (1, -.2, 0), 1, 6)
    # torso: a cage of ribs around a coal
    b.use('Torso')
    curve(b, [(0, 1.48, .30), (0, 1.86, .52), (0, 2.26, .58), (0, 2.62, .66)], [(.24, .22), (.23, .22), (.34, .26), (.16, .16)], 'tendon', 8, up=(0, 0, 1))
    egg(b, (0, 2.10, .74), .17, 'slag', (0, 1, .12), 1.6, 7)
    for k in range(4):
        y, w = 2.36 - .17 * k, .34 - .035 * k
        for _ in both(b):
            curve(b, [(w * .8, y + .06, .48), (w, y + .01, .72), (w * .55, y - .07, .90), (.05, y - .10, .94 - .03 * k)], [.040, .048, .042, .018], 'bone', 4)
    for n in both(b):         # shoulders
        b.loft([[(x, y, z) for x, y, z in q] for q in (
            [(.16, 2.52, .82), (.44, 2.46, .86), (.50, 2.30, .84), (.22, 2.36, .84)],
            [(.14, 2.74, .56), (.60, 2.72, .60), (.74, 2.42, .62), (.24, 2.44, .60)],
            [(.10, 2.66, .22), (.52, 2.70, .20), (.68, 2.44, .18), (.20, 2.40, .30)])], 'iron')
        stripe(b, [(.34, 2.60, .74), (.38, 2.74, .56), (.33, 2.70, .30)], .09, .05)
        b.spike((.60, 2.62, .54), (.90, 2.92, .44), (.88, 3.18, .08), .085, segs=3, n=4)
    # the cloak: shelves of fungus, each over the next
    for k, (y, z, r) in enumerate(((2.56, .20, .60), (2.24, .06, .66), (1.92, -.06, .60), (1.64, -.20, .48))):
        arc = [PI * (1.02 + .1371 * j) for j in range(8)]
        def shelf(q, dy, dz=0.0):
            return [(C_(w) * r * q, y + dy - .05 * (j % 2), z + .22 + dz + S(w) * r * q * .78) for j, w in enumerate(arc)]
        b.loft([shelf(.15, .10), shelf(.72, .06), shelf(1.0, -.14)], 'fungus', (False, False), closed=False)
        b.loft([shelf(1.0, -.14), shelf(.96, -.20)], 'spore', (False, False), closed=False)
        b.loft([shelf(.96, -.20), shelf(.15, -.04)], 'fungus', (False, False), closed=False)
    # head: a mask with a crest
    b.use('Head')
    b.tube((0, 2.56, .64), (0, 2.74, .78), .13, .11, 'tendon', n=6, ribs=1)
    skull(b, [(.64, .14, .13, 2.88), (.82, .21, .19, 2.84), (1.08, .17, .14, 2.76), (1.34, .08, .07, 2.66)], (0, 3))
    for _ in both(b):
        b.gem((.165, 2.86, 1.02), .050, d=(.8, .3, .8))
        b.gem((.130, 2.82, 1.15), .036, d=(.8, .3, .8))
        b.spike((.10, 2.98, .76), (.18, 3.28, .56), (.20, 3.46, .14), .070, segs=4, n=4)
        b.spike((.18, 2.90, .72), (.38, 3.04, .56), (.44, 3.10, .24), .050, segs=3, n=4)
    b.use('Jaw')
    for _ in both(b):
        b.spike((.12, 2.66, .92), (.24, 2.54, 1.20), (.04, 2.42, 1.44), .055, segs=3, n=4)
    b.loft([[(x * w, y, z) for x in (1, -1)] for w, y, z in ((.10, 2.66, .92), (.07, 2.60, 1.16))], 'slag', (False, False), closed=False)
    # scythes and, under them, hands to hold what they catch
    for n in both(b):
        A = [V((.52, 2.40, .62)), V((1.02, 2.98, .96)), V((1.10, 2.86, 1.40))]
        b.add_bone('Arm_' + n, A[0], A[1], 'Torso')
        b.add_bone('Blade_' + n, A[1], (.92, 1.6, 2.1), 'Arm_' + n)
        b.use('Arm_' + n)
        b.joint(A[0], .16, 'tendon')
        b.tube(A[0], A[1], .115, .085, 'tendon', n=6, ribs=2)
        b.lame(A[0], A[1], .17, .16, .05, up=(.4, .5, -.6))
        b.use('Blade_' + n)
        b.joint(A[1], .125)
        b.spike(A[1], A[1] + V((.02, .22, -.16)), A[1] + V((.02, .30, -.46)), .07, segs=2, n=4)
        P0, P1, P2 = A[1], V((1.14, 3.10, 2.20)), V((.84, 1.10, 2.10))
        rr = []
        for i in range(9):
            t = i / 8
            c = P0.lerp(P1, t).lerp(P1.lerp(P2, t), t)
            d = (P1 - P0).lerp(P2 - P1, t).normalized()
            side = V((1, .05, 0))
            out = side.cross(d).normalized()
            if out.y < 0 and i < 4 or out.z < 0 and i >= 4:
                out = -out
            w = (.10, .155, .175, .18, .175, .16, .13, .085, .01)[i]
            th = (.075, .070, .060, .052, .045, .038, .030, .020, .005)[i]
            rr.append([c + out * w * .75, c + side * th, c - out * w, c - side * th])
        b.loft(rr, 'bone')
        b.lame(P0.lerp(P1, .02), P0.lerp(P1, .42) - V((0, .05, 0)), .15, .13, .06, up=(0, 1, -.3), stripe=False)
        for i in range(3):       # teeth on the inner edge
            t = .52 + .13 * i
            c = P0.lerp(P1, t).lerp(P1.lerp(P2, t), t)
            b.spike(c + V((0, -.04, -.10)), c + V((0, -.06, -.24)), c + V((0, -.20, -.30)), .045, segs=1, n=4)
        H = [V((.30, 2.04, .74)), V((.52, 1.74, 1.02)), V((.32, 1.78, 1.38))]
        b.add_bone('Hand_' + n, H[0], H[1], 'Torso')
        b.use('Hand_' + n)
        curve(b, H, [.065, .06, .05], 'tendon', 5)
        for q in (-1, 0, 1):
            b.spike(H[2], H[2] + V((.09 * q, -.02 + .05 * abs(q), .16)), H[2] + V((.05 * q - .05, -.14, .30)), .032, segs=2, n=4)
    B.leg('Front', ((.30, 1.46, .34), (.98, 2.02, .72), (1.24, .86, 1.06), (1.40, 0, 1.24)), .108, phase=0, ribs=1)
    B.leg('Rear', ((.28, 1.44, -.22), (.98, 2.06, -.62), (1.30, .88, -1.12), (1.48, 0, -1.34)), .108, phase=.5, ribs=1)
    B.finish()
    for (n, s), L in B.legs.items():
        L['phase'] = {('Front', 1): 0, ('Rear', -1): .06, ('Front', -1): .5, ('Rear', 1): .56}[n, s]
    B.walk(24, 1.45, .46, extra=lambda u, a: {'Torso': [('x', .16 + .05 * S(2 * a)), ('y', .07 * S(a))], 'Head': [('x', -.12), ('y', -.07 * S(a))], 'Abdomen': [('x', .05 * S(2 * a + 1)), ('y', -.06 * S(a))],
           **pair('Arm', [('x', -.10 + .05 * S(2 * a + .5))]), **pair('Blade', [('x', .30)]), **pair('Hand', [('x', .1 * S(2 * a))])})
    B.rest_clip(extra=lambda u, a: {'Torso': [('x', .03 * S(a))], 'Head': [('y', .20 * S(a)), ('z', .06 * S(2 * a))], 'Jaw': [('x', .12 * max(0, S(3 * a)))], 'Abdomen': [('x', .05 * S(a - .6))], **pair('Arm', [('x', .04 * S(a - .4))]), **pair('Blade', [('x', .06 * S(a))])})
    def slash(u):
        k, h = swing(u, .34, .50)
        k2, h2 = swing(min(1, max(0, (u - .10) / .9)), .34, .50)
        m = {'Torso': [('x', -.24 * k + .42 * h), ('y', .16 * k - .16 * h)], 'Head': [('x', .14 * k - .2 * h)], 'Jaw': [('x', .5 * k)], 'Body': [('move', (0, 0, -.14 * k + .30 * h))]}
        m['Arm_L'] = [('x', -.62 * k + .40 * h), ('y', .25 * k - .35 * h)]
        m['Blade_L'] = [('x', -.50 * k + .55 * h)]
        m['Arm_R'] = [('x', -.62 * k2 + .40 * h2), ('y', -.25 * k2 + .35 * h2)]
        m['Blade_R'] = [('x', -.50 * k2 + .55 * h2)]
        return m, {}
    B.clip('slash', 18, slash)
    # it folds up until only the cloak shows
    def hide(u):
        f = u * u * (3 - 2 * u)
        return {'Body': [('move', (0, -1.06 * f, 0)), ('x', .10 * f)], 'Torso': [('x', 1.02 * f)], 'Head': [('x', -.30 * f)], 'Abdomen': [('x', -.12 * f)],
                **pair('Arm', [('x', .10 * f), ('z', -.55 * f)]), **pair('Blade', [('x', 1.15 * f)]), **pair('Hand', [('x', -.6 * f)])}, {}
    B.clip('hide', 16, hide)
    B.death(30, 1.08, .35, .3, extra=lambda u, f: {'Torso': [('x', .75 * f), ('z', .3 * f)], 'Head': [('x', .4 * f)], 'Jaw': [('x', .4 * f)], **pair('Arm', [('x', .25 * f), ('z', -.35 * f)]), **pair('Blade', [('x', .5 * f)])})
    return B


def kilnweaver():
    """A furnace on eight stilts; it walks over the others."""
    B, b = begin('KilnWeaver', 'CHL0304', (0, 2.00, 0))
    b.add_bone('Head', (0, 1.92, .74), (0, 1.7, 1.2), 'Body')
    b.use('Body')
    trunk(b, [(.84, .22, .20, 1.94), (.50, .44, .34, 1.98), (.0, .52, .42, 2.02), (-.50, .60, .52, 2.10), (-1.00, .50, .46, 2.10), (-1.36, .18, .18, 2.02)], 'tendon', 9)
    for z, w, h, l, t, y in ((.46, .56, .42, .32, .20, 2.02), (.0, .66, .52, .34, .12, 2.06), (-1.02, .62, .50, .36, -.12, 2.12)):
        b.plate((0, y, z), w, h, l, t)
    for _ in both(b):
        for z, y in ((.22, 1.86), (-.24, 1.86), (-.66, 1.90)):
            egg(b, (.55, y, z), .115, 'slag', (1, -.35, 0), .9, 6)
        b.spike((.52, 2.38, -.96), (.86, 2.62, -1.04), (.92, 2.72, -1.40), .085, segs=3, n=4)
    # three chimneys grown out of the back
    for k, (x, z, h, r) in enumerate(((0, .06, 1.02, .25), (.33, -.48, .84, .22), (-.33, -.48, .84, .22))):
        n = f'Stack{k + 1}'
        p, d = V((x, 2.36, z)), V((x * .55, 1, .16)).normalized()
        b.add_bone(n, p, p + d * h, 'Body')
        b.add_bone(f'Muzzle{k + 1}', p + d * (h + .10), p + d * (h + .3), n)
        b.use(n)
        X, Y, Z = b.frame(d, (0, 0, 1))
        ring = lambda q, t: [p + d * t + (X * C_(w) + Y * S(w)) * r * q for w in (2 * PI * j / 9 for j in range(9))]
        b.loft([ring(1.30, -.20), ring(1.16, h * .22), ring(.92, h * .55), ring(.90, h * .74)], 'iron', (False, False))
        b.loft([ring(.96, h * .72), ring(1.12, h * .80), ring(1.10, h), ring(.80, h * 1.02)], 'bone', (False, False))
        b.loft([ring(.80, h * 1.02), ring(.62, h * .80)], 'slag', (False, True))
        b.loft([ring(1.05, h * .34), ring(1.13, h * .40), ring(1.02, h * .47)], 'team', (False, False))
        for w in (0.4, 2.5, 4.6):
            c = p + d * h * .92 + (X * C_(w) + Y * S(w)) * r * 1.05
            o = (X * C_(w) + Y * S(w))
            b.spike(c, c + o * .16 + d * .12, c + o * .10 + d * .36, .045, segs=2, n=4)
    b.use('Body')
    for x, y, z, q, d in ((.56, 2.36, -.10, .23, (.9, .8, .2)), (-.58, 2.32, .10, .19, (-.9, .8, .2)), (.10, 2.62, -1.02, .26, (.1, 1, -.5)), (-.46, 2.40, -1.18, .18, (-.6, .9, -.6))):
        shroom(b, (x, y, z), q, q * .75, d, .26, 7)
    # a small head full of eyes
    b.use('Head')
    b.tube((0, 1.94, .70), (0, 1.86, .96), .18, .16, 'tendon', n=7, ribs=1)
    skull(b, [(.88, .20, .17, 1.92), (1.06, .29, .21, 1.86), (1.30, .22, .16, 1.76), (1.46, .10, .07, 1.68)], (0, 2))
    for _ in both(b):
        for x, y, z, q in ((.225, 1.88, 1.24, .055), (.17, 1.82, 1.37, .042), (.26, 1.92, 1.10, .040)):
            b.gem((x, y, z), q, d=(.8, .3, .8))
        b.spike((.17, 1.70, 1.22), (.34, 1.50, 1.42), (.10, 1.32, 1.50), .065, segs=3, n=4)
        curve(b, [(.24, 1.74, 1.10), (.46, 1.44, 1.36), (.38, 1.16, 1.52)], [.045, .035, .012], 'tendon', 4)
    B.leg('First', ((.40, 1.94, .52), (1.02, 3.02, 1.06), (1.40, 1.32, 1.72), (1.58, 0, 2.00)), .090, phase=0, ribs=1)
    B.leg('Second', ((.46, 1.94, .18), (1.36, 3.10, .42), (1.86, 1.36, .66), (2.10, 0, .78)), .090, phase=.5, ribs=1)
    B.leg('Third', ((.46, 1.94, -.18), (1.38, 3.12, -.44), (1.88, 1.36, -.78), (2.12, 0, -.92)), .090, phase=.12, ribs=1)
    B.leg('Fourth', ((.40, 1.94, -.52), (1.06, 3.04, -1.12), (1.44, 1.32, -1.86), (1.62, 0, -2.16)), .090, phase=.62, ribs=1)
    B.finish()
    B.walk(32, 1.25, .55, duty=.62, bob=.035, extra=lambda u, a: {'Head': [('y', -.06 * C_(a)), ('x', .05 * S(2 * a))]})
    B.rest_clip(extra=lambda u, a: {'Head': [('y', .16 * S(a)), ('x', .06 * S(2 * a))], 'Stack1': [('x', .02 * S(2 * a))]})
    def fire(u):
        m = {}
        tot = 0
        for k in range(3):
            q = min(1, max(0, (u - .12 - .14 * k) / .30))
            kick = S(PI * q) * (1 - q) * 1.6
            tot += kick
            m[f'Stack{k + 1}'] = [('x', -.10 * kick)]
        m['Body'] = [('move', (0, -.15 * tot, -.05 * tot)), ('x', -.03 * tot)]
        m['Head'] = [('x', .10 * tot)]
        return m, {}
    B.clip('fire', 36, fire)
    B.death(38, 1.42, .25, .28, extra=lambda u, f: {'Head': [('x', .4 * f)]})
    return B


def basilisk():
    """What a Slagtail becomes: the tail is still there, but now the throat spits."""
    B, b = begin('Basilisk', 'CHL0305', (0, 1.20, 0))
    b.add_bone('Neck1', (0, 1.36, .92), (0, 2.02, 1.34), 'Body')
    b.add_bone('Neck2', (0, 2.02, 1.34), (0, 2.66, 1.40), 'Neck1')
    b.add_bone('Head', (0, 2.72, 1.42), (0, 2.66, 2.1), 'Neck2')
    b.add_bone('Jaw', (0, 2.60, 1.52), (0, 2.42, 2.1), 'Head')
    b.add_bone('Muzzle', (0, 2.58, 2.36), (0, 2.58, 2.6), 'Head')
    b.use('Body')
    trunk(b, [(1.10, .34, .36, 1.36), (.70, .52, .48, 1.24), (.15, .56, .50, 1.20), (-.45, .52, .46, 1.20), (-1.00, .40, .36, 1.22), (-1.32, .25, .25, 1.26)], 'flesh', 9)
    for z, w, h, l, t, y in ((.78, .62, .52, .36, .26, 1.34), (.28, .72, .60, .38, .12, 1.28), (-.24, .70, .58, .38, .08, 1.26), (-.74, .58, .48, .36, .02, 1.26)):
        b.plate((0, y, z), w, h, l, t)
    for _ in both(b):
        for z, q in ((.60, 1.0), (.10, 1.1), (-.42, 1.0)):
            b.spike((.42 * q, 1.70, z), (.66 * q, 1.98, z - .04), (.70 * q, 2.20 * (.97 if q < 1.05 else 1), z - .42), .085, segs=3, n=4)
        for z in (.42, -.08, -.56):
            egg(b, (.60, 1.12, z), .12, 'spore', (1, -.3, 0), .9, 6)
    shroom(b, (.22, 1.86, -.52), .24, .19, (.3, 1, -.2), .3, 7)
    shroom(b, (-.26, 1.82, -.82), .19, .16, (-.4, 1, -.4), .28, 6)
    # the neck and its hood
    b.use('Neck1')
    curve(b, [(0, 1.28, .92), (0, 1.64, 1.22), (0, 2.06, 1.36)], [(.34, .32), (.28, .27), (.24, .23)], 'flesh', 8, up=(0, 1, -1))
    b.lame((0, 1.52, .84), (0, 2.12, 1.24), .34, .26, .18, up=(0, .6, -1))
    b.use('Neck2')
    curve(b, [(0, 2.00, 1.34), (0, 2.36, 1.40), (0, 2.74, 1.42)], [(.24, .23), (.22, .21), (.20, .20)], 'flesh', 8, up=(0, 0, -1))
    b.lame((0, 2.06, 1.20), (0, 2.78, 1.22), .28, .22, .10, up=(0, .1, -1))
    egg(b, (0, 2.26, 1.62), .185, 'spore', (0, 1, .1), 1.7, 8)          # what it spits
    for _ in both(b):
        H = [(1.70, .24, .52, 1.20), (2.00, .22, .92, 1.10), (2.36, .20, 1.06, 1.02), (2.70, .19, .90, .96), (2.96, .16, .56, .92)]
        front, back = [], []
        for y, xi, xo, z in H:
            row = lambda dz: [(xi, y, 1.42 + dz), ((xi + xo) * .5, y + .02, (1.42 + z) / 2 + .10 + dz), (xo, y + .05, z + dz)]
            front.append(row(.045))
            back.append(row(-.055))
        b.loft(front, 'flesh', (False, False), closed=False)
        b.loft([r[::-1] for r in back], 'iron', (False, False), closed=False)
        b.loft([[f[2], k[2]] for f, k in zip(front, back)], 'bone', (False, False), closed=False)
        b.loft([front[0], back[0]], 'bone', (False, False), closed=False)
        b.loft([front[-1], back[-1]], 'bone', (False, False), closed=False)
        for (y, xi, xo, z), lift in zip(H[0:5], (-.10, -.04, .06, .16, .24)):         # rays of the hood
            b.spike((xi, y, 1.44), ((xi + xo) * .55, y + .02, (1.42 + z) / 2 + .15), (xo + .16, y + .05 + lift, z - .06), .055, segs=3, n=4)
        for x, y, q in ((.46, 2.16, .095), (.60, 2.44, .115), (.44, 2.70, .085)):
            egg(b, (x, y, 1.42 - (x - .2) * .42 + .10), q, 'spore', (.25, 0, 1), .7, 6)
        b.loft([[(xi + (xo - xi) * t, y + .02, 1.42 + (z - 1.42) * t - (.075 if t > .5 else .045)) for t in (.45, .80)] for y, xi, xo, z in H[1:4]], 'team', (False, False), closed=False)
    # head
    b.use('Head')
    skull(b, [(1.24, .20, .17, 2.86), (1.44, .32, .24, 2.82), (1.76, .28, .20, 2.75), (2.10, .19, .13, 2.66), (2.34, .10, .07, 2.60)], (0, 3))
    for _ in both(b):
        b.gem((.275, 2.84, 1.72), .062, 'slag', d=(.8, .35, .7))
        b.gem((.235, 2.81, 1.90), .045, 'slag', d=(.8, .35, .7))
        b.spike((.20, 2.98, 1.42), (.36, 3.28, 1.20), (.36, 3.46, .74), .085, segs=4, n=4)
        b.spike((.08, 3.02, 1.36), (.12, 3.34, 1.20), (.12, 3.56, .86), .070, segs=3, n=4)
        b.spike((.13, 2.58, 2.20), (.17, 2.40, 2.28), (.12, 2.24, 2.18), .045, segs=2, n=4)
        b.spike((.19, 2.60, 1.96), (.22, 2.50, 2.0), (.18, 2.40, 1.96), .034, segs=1, n=4)
    b.use('Jaw')
    b.loft([[(x * w, c + y * h, z) for x, y in ((1, .5), (-1, .5), (-.7, -1), (.7, -1))] for z, w, h, c in ((1.42, .24, .12, 2.56), (1.76, .24, .10, 2.49), (2.08, .15, .07, 2.42), (2.28, .07, .04, 2.39))], 'iron')
    b.loft([[(x * w, y, z) for x in (1, -1)] for w, y, z in ((.18, 2.625, 1.46), (.17, 2.55, 1.76), (.09, 2.465, 2.06))], 'spore', (False, False), closed=False)
    for _ in both(b):
        for z, h, x in ((2.20, .22, .09), (2.00, .16, .15), (1.82, .13, .20)):
            b.spike((x, 2.44, z), (x + .03, 2.54, z + .02), (x, 2.46 + h, z - .02), .036, segs=1, n=4)
    # the tail of the Slagtail, heavier and split in three
    T = [V(p) for p in ((0, 1.28, -1.24), (0, 1.52, -1.86), (0, 2.10, -2.22), (0, 2.72, -2.00))]
    up = 'Body'
    for i in range(3):
        n = f'Tail{i + 1}'
        b.add_bone(n, T[i], T[i + 1], up)
        b.use(n)
        r = .235 - .035 * i
        b.joint(T[i], r * 1.1, 'tendon')
        b.tube(T[i], T[i + 1], r, r * .82, 'tendon', n=7, ribs=2)
        out = (T[i] + T[i + 1]) / 2 - V((0, 2.1, -1.2))
        b.lame(T[i], T[i + 1], r * 1.75, r * 1.7, r * .25, stripe=i == 1, up=out)
        up = n
    b.use('Tail3')
    for x, d in ((0, (0, .35, 1)), (.26, (.55, .15, .9)), (-.26, (-.55, .15, .9))):
        c = T[3] + V((x, .06, .10))
        dd = V(d).normalized()
        egg(b, c + dd * .12, .155, 'spore', d, 1.4, 6)
        b.spike(c - dd * .06, c + dd * .26 + V((x * .5, .24, 0)), c + dd * .66, .06, segs=3, n=4)
    B.leg('Front', ((.50, 1.16, .68), (1.02, 1.22, .66), (1.10, .46, 1.02), (1.18, 0, 1.12)), .150, phase=0, foot='paw', ribs=1)
    B.leg('Mid', ((.54, 1.14, .02), (1.12, 1.28, -.02), (1.24, .48, .10), (1.34, 0, .16)), .150, phase=.36, foot='paw', ribs=1)
    B.leg('Rear', ((.48, 1.14, -.66), (1.02, 1.24, -.80), (1.10, .46, -1.14), (1.18, 0, -1.02)), .150, phase=.70, foot='paw', ribs=1)
    B.finish()
    tail = lambda y, x: {f'Tail{k}': [('y', y), ('x', x)] for k in (1, 2, 3)}
    B.walk(30, .95, .28, duty=.62, bob=.03, extra=lambda u, a: {'Neck1': [('x', .05 * S(2 * a)), ('y', .06 * S(a))], 'Neck2': [('x', -.04 * S(2 * a)), ('y', .05 * S(a - .5))], 'Head': [('y', -.10 * S(a - .3))], 'Jaw': [('x', .08)], **tail(.07 * S(a - 1), .03 * S(2 * a))})
    B.rest_clip(extra=lambda u, a: {'Neck1': [('y', .09 * S(a))], 'Neck2': [('y', .09 * S(a - .4)), ('x', .03 * S(2 * a))], 'Head': [('y', .10 * S(a - .8))], 'Jaw': [('x', .06 + .08 * max(0, S(3 * a)))], **tail(.05 * S(a), .03 * S(a))})
    def spit(u):
        k, h = swing(u, .46, .58)
        return {'Body': [('move', (0, -.05 * k, -.10 * k + .12 * h))], 'Neck1': [('x', -.26 * k + .30 * h)], 'Neck2': [('x', -.30 * k + .26 * h)], 'Head': [('x', .34 * k - .30 * h)], 'Jaw': [('x', .12 * k + .62 * h)], **tail(0, -.08 * k + .08 * h)}, {}
    B.clip('spit', 28, spit)
    def bite(u):
        k, h = swing(u, .36, .50)
        return {'Neck1': [('x', -.30 * k + .55 * h)], 'Neck2': [('x', -.25 * k + .35 * h)], 'Head': [('x', .20 * k - .55 * h)], 'Jaw': [('x', .70 * k)], 'Body': [('move', (0, 0, .12 * h))]}, {}
    B.clip('bite', 18, bite)
    B.death(36, .72, .28, .3, extra=lambda u, f: {'Neck1': [('x', .55 * f), ('z', .25 * f)], 'Neck2': [('x', .45 * f), ('y', .3 * f)], 'Head': [('x', -.3 * f)], 'Jaw': [('x', .55 * f)], **tail(.25 * f, -.22 * f)})
    return B


# ==================================================================== the experimental

def warden():
    """The guardian: a fortress of a centipede that rears up to fight."""
    B, b = begin('Warden', 'CHL0401', (0, 2.30, .30))
    b.add_bone('Head', (0, 2.95, 1.30), (0, 2.8, 2.2), 'Body')
    b.add_bone('Jaw', (0, 2.50, 1.50), (0, 2.2, 2.3), 'Head')
    b.add_bone('Muzzle', (0, 2.62, 2.45), (0, 2.6, 2.8), 'Head')
    b.use('Body')
    curve(b, [(0, 1.98, -.72), (0, 2.12, -.10), (0, 2.44, .50), (0, 2.80, .98), (0, 2.92, 1.36)], [(.56, .50), (.74, .66), (.84, .76), (.70, .64), (.50, .48)], 'tendon', 10)
    for (y, z), w, h, l, t in (((2.98, .92), .92, .72, .46, .40), ((2.66, .34), 1.04, .86, .50, .40), ((2.28, -.26), .94, .80, .48, .30)):
        b.plate((0, y, z), w, h, l, t)
    for _ in both(b):
        for y, z, q in ((3.14, .78, .16), (2.88, .20, .17), (2.52, -.42, .15)):
            b.spike((.74, y, z), (1.28, y + .36, z - .08), (1.36, y + .92, z - .62), q, segs=4, n=5)
        for y, z in ((2.52, .82), (2.24, .34), (1.98, -.16)):
            egg(b, (.80, y, z), .17, 'slag', (1, -.2, .2), 1.0, 7)
    # head: a helm over a furnace
    b.use('Head')
    skull(b, [(1.12, .52, .42, 3.10), (1.46, .84, .58, 3.04), (1.94, .76, .48, 2.90), (2.34, .46, .28, 2.74), (2.56, .22, .13, 2.64)], (0, 3))
    b.loft([[(x * w, y, z) for x, y in ((1, 2.66), (-1, 2.66), (-.8, 2.44), (.8, 2.44))] for w, z in ((.60, 1.40), (.60, 1.96), (.34, 2.36))], 'slag')
    for _ in both(b):
        for x, y, z, q in ((.66, 3.02, 2.04, .095), (.54, 2.95, 2.22, .070), (.72, 3.08, 1.84, .070), (.42, 2.88, 2.36, .050)):
            b.gem((x, y, z), q, d=(.7, .35, .8))
        # brow
        b.loft([[(.28, 3.42, 1.60), (.88, 3.26, 1.56), (.90, 3.14, 1.56), (.34, 3.24, 1.60)], [(.26, 3.32, 2.00), (.80, 3.17, 1.98), (.80, 3.08, 1.98), (.30, 3.18, 2.00)], [(.20, 3.10, 2.38), (.48, 3.02, 2.36), (.46, 2.96, 2.36), (.22, 3.00, 2.38)]], 'iron')
        # crown
        b.spike((.24, 3.44, 1.42), (.38, 4.10, 1.10), (.40, 4.60, .30), .17, segs=5, n=5)
        b.spike((.54, 3.38, 1.38), (.98, 3.86, 1.06), (1.10, 4.18, .36), .14, segs=4, n=5)
        b.spike((.78, 3.16, 1.36), (1.34, 3.34, 1.10), (1.52, 3.46, .52), .11, segs=3, n=5)
        # tusks
        b.spike((.58, 2.66, 1.90), (1.16, 2.32, 2.50), (.52, 2.10, 3.24), .17, segs=6, n=6, up=(1, 0, 0))
    b.use('Jaw')
    b.loft([[(x * w, c + y * h, z) for x, y in ((1, .5), (-1, .5), (-.7, -1), (.7, -1))] for z, w, h, c in ((1.34, .58, .20, 2.36), (1.86, .56, .17, 2.26), (2.28, .32, .11, 2.18), (2.46, .14, .06, 2.15))], 'iron')
    for _ in both(b):
        for x, z, h in ((.20, 2.32, .34), (.36, 2.12, .28), (.48, 1.88, .24), (.52, 1.64, .20)):
            b.spike((x, 2.24, z), (x + .05, 2.38, z + .03), (x, 2.30 + h, z - .03), .060, segs=2, n=4)
    # arms that end in drills
    for n in both(b):
        A = [V((.74, 2.40, .98)), V((1.46, 2.06, 1.24)), V((1.36, 1.52, 2.02))]
        b.add_bone('Arm_' + n, A[0], A[1], 'Body')
        b.add_bone('Fore_' + n, A[1], A[2], 'Arm_' + n)
        d = (A[2] - A[1]).normalized()
        b.add_bone('Drill_' + n, A[2], A[2] + d, 'Fore_' + n)
        b.use('Arm_' + n)
        b.joint(A[0], .30, 'tendon')
        b.tube(A[0], A[1], .21, .17, 'tendon', n=7, ribs=2)
        b.lame(A[0], A[1], .34, .32, .10)
        b.use('Fore_' + n)
        b.joint(A[1], .25)
        b.spike(A[1], A[1] + V((.18, .22, -.22)), A[1] + V((.22, .52, -.52)), .12, segs=3, n=4)
        b.tube(A[1], A[2], .20, .24, 'tendon', n=7, ribs=2)
        X, Y, Z = b.frame(d)
        ring = lambda q, t: [A[2] + d * t + (X * C_(w) + Y * S(w)) * q for w in (2 * PI * j / 9 for j in range(9))]
        b.loft([ring(.24, -.52), ring(.36, -.34), ring(.42, .04), ring(.35, .10)], 'iron', (False, False))
        b.loft([ring(.345, .10), ring(.22, .02)], 'slag', (False, True))
        b.loft([ring(.385, -.24), ring(.435, -.14), ring(.415, -.04)], 'team', (False, False))
        b.use('Drill_' + n)
        for q in range(3):
            pts, rad = [], []
            for i in range(8):
                t = i / 7
                w = 2 * PI * q / 3 + t * 4.2
                r = .20 * (1 - t) ** .8
                pts.append(A[2] + d * (.02 + 1.30 * t) + (X * C_(w) + Y * S(w)) * r)
                rad.append(.17 * (1 - t) ** .75 + .014)
            curve(b, pts, rad, 'bone', 4)
    # the long body, with a kiln on every segment
    up, B.segs = 'Body', []
    zs = [-.70, -1.52, -2.32, -3.08, -3.78]
    for k, z in enumerate(zs):
        n = f'Seg{k + 1}'
        q = 1 - .085 * k
        y = 1.92 - .05 * k
        z2 = zs[k + 1] if k < 4 else z - .62
        b.add_bone(n, (0, y, z), (0, y, z2), up)
        b.use(n)
        trunk(b, [(z + .08, .44 * q, .40 * q, y), ((z + z2) / 2, .56 * q, .48 * q, y), (z2 - .02, .42 * q, .38 * q, y - .03)], 'tendon', 8)
        c = (z + z2) / 2 + .02
        b.plate((0, y + .08, c), .80 * q, .64 * q, .50 * q, .10, team=k % 2 == 0)
        for _ in both(b):
            b.spike((.60 * q, y + .46 * q, c), (.98 * q, y + .78 * q, c - .06), (1.04 * q, y + 1.12 * q, c - .50), .115 * q, segs=3, n=4)
            egg(b, (.62 * q, y - .06, c), .125 * q, 'slag', (1, -.3, 0), .9, 6)
        if k < 4:             # kilns, and what grows around them
            top = V((0, y + .66 * q, c - .02))
            b.loft([[top + V((C_(w) * r, h, S(w) * r)) for w in (2 * PI * j / 8 for j in range(8))] for r, h in ((.34 * q, -.12), (.29 * q, .16), (.31 * q, .24), (.23 * q, .26))], 'iron', (False, False))
            egg(b, top + V((0, .22, 0)), .23 * q, 'slag', (0, 1, 0), .8, 8)
            s = 1 if k % 2 else -1
            shroom(b, (s * .44 * q, y + .74 * q, c + .16), .20 * q, .17 * q, (s * .6, 1, .1), .28, 7)
            shroom(b, (-s * .40 * q, y + .74 * q, c - .22), .14 * q, .12 * q, (-s * .6, 1, -.3), .24, 6)
        B.segs.append(n)
        up = n
    b.use('Seg5')
    for _ in both(b):
        b.spike((.18, 1.72, -4.30), (.46, 1.84, -4.86), (.20, 2.46, -5.14), .12, segs=4, n=5)
    B.leg('First', ((.72, 2.14, .52), (1.62, 3.00, .92), (2.06, 1.36, 1.40), (2.30, 0, 1.62)), .165, phase=0, ribs=1)
    B.leg('Second', ((.66, 1.96, -.24), (1.62, 2.80, -.12), (2.12, 1.30, .00), (2.38, 0, .08)), .160, phase=.16, ribs=1)
    for k, z in enumerate(zs):
        q = 1 - .075 * k
        c = (z + (zs[k + 1] if k < 4 else z - .62)) / 2
        y = 1.84 - .05 * k
        B.leg(f'L{k + 3}', ((.50 * q, y, c), (1.40 * q, y + .82 * q, c - .10), (1.86 * q, 1.18 * q, c - .22), (2.08 * q, 0, c - .28)), .135 * q, parent=f'Seg{k + 1}', phase=.32 + .16 * k, ribs=1, stripes=False)
    B.finish()
    def slither(a, k=1.0):
        m = {}
        for i, n in enumerate(B.segs):
            m[n] = [('y', .055 * k * S(a - .9 * (i + 1))), ('x', .022 * k * S(2 * a - .8 * i))]
        return m
    drills = lambda q: {'Drill_L': [], 'Drill_R': []}
    B.walk(40, 1.15, .42, duty=.66, bob=.03, sink=.04, extra=lambda u, a: {**slither(a), 'Head': [('y', -.05 * C_(a)), ('x', .04 * S(2 * a))], 'Jaw': [('x', .10 + .05 * S(2 * a))], **pair('Arm', [('x', .07 * S(a))]), **pair('Fore', [('x', .08 * S(a - .6))])})
    B.rest_clip(80, extra=lambda u, a: {**slither(a, .35), 'Head': [('y', .13 * S(a)), ('x', .04 * S(2 * a))], 'Jaw': [('x', .08 + .10 * max(0, S(2 * a)))], **pair('Arm', [('x', .05 * S(a + .5))]), **pair('Fore', [('x', .07 * S(a))])}, breath=.03)
    def strike(u):
        k, h = swing(u, .36, .52)
        k2, h2 = swing(min(1, max(0, (u - .22) / .78)), .36, .52)
        m = {'Body': [('x', -.07 * k + .07 * h2), ('y', .10 * k - .10 * h2)], 'Head': [('x', -.10 * k + .10 * h)], 'Jaw': [('x', .42 * k)]}
        m['Arm_L'] = [('x', -.70 * k + .30 * h), ('y', .28 * k - .30 * h)]
        m['Fore_L'] = [('x', -.50 * k - .20 * h)]
        m['Arm_R'] = [('x', -.70 * k2 + .30 * h2), ('y', -.28 * k2 + .30 * h2)]
        m['Fore_R'] = [('x', -.50 * k2 - .20 * h2)]
        return m, {}
    B.clip('strike', 30, strike)
    def roar(u):
        k = S(PI * min(1, u * 1.15)) ** .6 if u < .87 else 0
        t = .02 * S(60 * u) * k
        return {'Body': [('x', -.16 * k + t)], 'Head': [('x', -.30 * k), ('y', t * 2)], 'Jaw': [('x', .62 * k)], **pair('Arm', [('x', -.35 * k), ('y', .40 * k)]), **pair('Fore', [('x', -.35 * k)])}, {}
    B.clip('roar', 45, roar)
    B.death(60, 1.35, .22, .25, extra=lambda u, f: {'Head': [('x', .42 * f), ('z', .3 * f)], 'Jaw': [('x', .5 * f)], **{n: [('y', .10 * f * (1 if i % 2 else -1))] for i, n in enumerate(B.segs)}, **pair('Arm', [('x', .5 * f)])})
    return B


BROOD = dict(Slagtail=slagtail, Borer=borer, Lurcher=lurcher, Ramback=ramback, CinderTick=cindertick, Shepherd=shepherd,
             Veilcap=veilcap, Mantle=mantle, KilnWeaver=kilnweaver, Basilisk=basilisk, Warden=warden)
FRAMING = dict(Slagtail=(1.15, 1.1), Borer=(1.0, .6), Lurcher=(1.15, 1.1), Ramback=(1.3, 1.1), CinderTick=(.95, .8), Shepherd=(1.1, 1.5), Veilcap=(1.2, 1.2), Mantle=(1.6, 1.6), KilnWeaver=(1.75, 1.7), Basilisk=(1.6, 1.6), Warden=(2.6, 2.0))


def build(name):
    stage(name)
    B = BROOD[name]()
    tris = sum(len(p.vertices) - 2 for p in B.ob.data.polygons)
    return B, tris


def strip(name, folder, shots, tag='a', res=(420, 340), view=(4.9, -5.4, 2.6)):
    """Frames of its clips: shots = [(clip, how far 0-1), ...]"""
    out = []
    for i, (clip, u) in enumerate(shots):
        a = bpy.data.actions[f'{name}_{clip}']
        out += shoot(name, folder, (view,), res, f'{tag}{i}', clip, round(u * a.frame_range[1]))
    return out


def shoot(name, folder, views=((4.3, -6.4, 3.0),), res=(700, 560), tag='p', clip=None, frame=0, B=None):
    """Quick pictures of one of them."""
    sc = bpy.context.scene
    rig = bpy.data.objects[name + '_rig']
    if clip:
        rig.animation_data.action = bpy.data.actions[f'{name}_{clip}']
        sc.frame_set(frame)
    k, y = FRAMING[name]
    cam = sc.camera
    sc.render.resolution_x, sc.render.resolution_y = res
    out = []
    for i, v in enumerate(views):
        look(cam, (v[0] * k, v[1] * k, v[2] * k), (0, 0, y))
        sc.render.filepath = os.path.join(folder, f'{tag}_{name}_{i}.png')
        bpy.ops.render.render(write_still=True)
        out.append(sc.render.filepath)
    return out
