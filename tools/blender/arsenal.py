"""The rest of the land army of the Chthon (v3): what shoots from afar in every tier, the princess, the siege
beast, and every building the other factions have. Runs inside faction.py, after its own models: same parts."""

_legs = lambda B: B.legs


# ==================================================================== the troops

def bristle():
    """T1, from afar: a porcupine. Its quills fly forward, or all at once around it."""
    B, b = begin('Bristle', 'CHL0106', (0, .66, 0))
    b.add_bone('Head', (0, .64, .62), (0, .56, 1.1), 'Body')
    b.use('Body')
    trunk(b, [(.74, .22, .20, .66), (.45, .34, .29, .70), (.05, .42, .36, .74), (-.38, .40, .34, .74), (-.74, .27, .23, .70), (-.98, .10, .10, .64)], 'flesh', 9)
    for z, w, h, l, t in ((.50, .42, .36, .24, .22), (.10, .50, .42, .26, .12)):
        b.plate((0, .74, z), w, h, l, t)
    for _ in both(b):
        for z in (.30, -.10, -.48):
            egg(b, (.40, .60, z), .085, 'slag', (1, -.35, 0), .9, 6)
    b.add_bone('Quills', (0, .90, -.12), (0, 1.8, -.4), 'Body')
    b.use('Quills')
    R = random.Random(3)
    for i in range(7):
        z = .34 - i * .19
        n = 5 if i % 2 else 6
        for j in range(n):
            a = PI * (.5 + (j - (n - 1) / 2) * .135)
            u = V((C_(a), S(a) * .95, 0))
            p = V((0, .74, z)) + V((u.x * .38, u.y * .33, 0))
            l = (.95 - .34 * abs(j - (n - 1) / 2) / n) * R.uniform(.85, 1.15) * (.72 + .30 * S(PI * (i + 1.5) / 8))
            t = p + u * l * .72 + V((0, 0, -.30 - .085 * i))
            b.spike(p, p.lerp(t, .55) + u * l * .16, t, .042, 'bone', segs=3, n=4, up=u)
            if j % 2 == i % 2:
                b.gem(p + u * .03, .050, 'slag', d=u, long=.6)
    b.add_bone('Muzzle', (0, 1.45, .1), (0, 1.45, .4), 'Quills')
    b.use('Head')
    curve(b, [(0, .66, .58), (0, .62, .80), (0, .56, .96)], [.18, .16, .13], 'flesh', 7)
    skull(b, [(.76, .15, .13, .68), (.92, .19, .15, .64), (1.14, .13, .10, .55), (1.34, .06, .05, .46)], (0, 3))
    for _ in both(b):
        b.gem((.150, .67, 1.02), .040, 'slag', d=(.8, .4, .6))
        b.spike((.13, .76, .82), (.24, .92, .74), (.22, 1.04, .52), .045, segs=3, n=4)
        b.spike((.10, .50, 1.10), (.24, .40, 1.30), (.04, .32, 1.42), .040, segs=3, n=4)
    B.leg('Front', ((.30, .64, .40), (.58, .72, .36), (.56, .30, .58), (.60, 0, .64)), .085, phase=0, foot='paw', ribs=1)
    B.leg('Rear', ((.30, .64, -.46), (.60, .74, -.38), (.58, .30, -.66), (.62, 0, -.56)), .090, phase=.5, foot='paw', ribs=1)
    B.finish()
    return B.ob, B.rig


def move_bristle(B):
    B.walk(20, .72, .20, duty=.58, bob=.04, extra=lambda u, a: {'Quills': [('x', .05 * S(2 * a))], 'Head': [('y', .08 * S(a)), ('x', .05 * S(2 * a))]})
    B.rest_clip(60, extra=lambda u, a: {'Quills': [('x', .05 * S(a)), ('z', .03 * S(2 * a))], 'Head': [('y', .18 * S(a))]})
    def spit(u):
        k, h = swing(u, .30, .42)
        return {'Body': [('x', -.10 * k + .10 * h), ('move', (0, -.04 * k, -.05 * h))], 'Quills': [('x', -.18 * k + .42 * h)]}, {}
    B.clip('spit', 16, spit)
    def bristle_(u):
        f = S(PI * min(1, u / .35) / 2) * (1 if u < .55 else max(0, 1 - (u - .55) / .45))
        q = .06 * S(46 * u) * f
        return {'Body': [('move', (0, -.12 * f, 0)), ('z', q * .5)], 'Quills': [('x', .22 * f + q), ('move', (0, .10 * f, 0))], 'Head': [('x', .5 * f)]}, {}
    B.clip('bristle', 22, bristle_)
    B.death(24, .46, .9, .3, extra=lambda u, f: {'Head': [('x', .5 * f)], 'Quills': [('x', -.25 * f)]})


def brazier():
    """T2, the tank that shoots: a tortoise with a furnace on its back. It heats up."""
    B, b = begin('Brazier', 'CHL0205', (0, .92, 0))
    b.add_bone('Head', (0, .84, 1.0), (0, .8, 1.6), 'Body')
    b.use('Body')
    trunk(b, [(1.14, .34, .24, .84), (.80, .66, .36, .86), (.20, .86, .44, .88), (-.45, .82, .42, .88), (-.95, .54, .32, .84), (-1.22, .22, .18, .80)], 'flesh', 10)
    # the shell: rows of plates with fire in the seams
    ring = lambda q, y, z0=0: [(C_(w) * q * .98, y, z0 + S(w) * q * 1.22) for w in (2 * PI * j / 14 for j in range(14))]
    b.loft([ring(.96, .84), ring(1.0, 1.0), ring(.80, 1.34), ring(.46, 1.54)], 'slag', (False, True))
    for row, (n, q0, y0, q1, y1, w) in enumerate(((11, 1.04, .86, .84, 1.36, .30), (8, .86, 1.30, .46, 1.62, .27))):
        for j in range(n):
            a = 2 * PI * (j + .5 * row) / n + PI / 2
            petal(b, a, [(q0 * .92, y0 - .08), (q0 * 1.03, y0 + .10), ((q0 + q1) / 2 * 1.10, (y0 + y1) / 2 + .10), (q1 * 1.04, y1 + .04)], w, 'iron', .07, team=j % 3 == 0, tip=.75)
    for _ in both(b):
        for z in (.75, .1, -.6):
            b.spike((.90, 1.02, z), (1.22, 1.14, z - .05), (1.30, 1.34, z - .32), .085, segs=3, n=5)
    # the furnace: it turns
    b.add_bone('Yaw', (0, 1.55, 0), (0, 2.0, 0), 'Body')
    b.add_bone('Pitch', (0, 1.86, .05), (0, 1.86, 1.0), 'Yaw')
    b.use('Yaw')
    r2 = lambda q, y: [(C_(w) * q, y, S(w) * q) for w in (2 * PI * j / 12 for j in range(12))]
    b.loft([r2(.50, 1.46), r2(.54, 1.62), r2(.42, 1.78), r2(.30, 1.86)], 'tendon', (False, True))
    b.use('Pitch')
    d = V((0, .10, 1)).normalized()
    X, Y, Z = b.frame(d)
    c = V((0, 1.92, .02))
    rg = lambda q, t, e=1.0: [c + d * t + (X * C_(w) + Y * S(w) * e) * q for w in (2 * PI * j / 11 for j in range(11))]
    b.loft([rg(.12, -.80), rg(.34, -.62), rg(.46, -.28), rg(.42, .06), rg(.26, .34), rg(.22, .72), rg(.25, .98), rg(.36, 1.20), rg(.33, 1.24), rg(.22, 1.06)], 'iron', (True, False))
    b.loft([rg(.23, 1.07), rg(.06, .96)], 'slag', (False, True))
    for t, q in ((-.44, .45), (-.10, .49), (.16, .40)):          # it glows between its hoops
        b.loft([rg(q - .03, t - .07), rg(q + .02, t), rg(q - .03, t + .07)], 'slag', (False, False))
    for t, q in ((.44, .27), (.68, .26), (.92, .27)):
        b.loft([rg(q - .03, t - .05), rg(q + .05, t), rg(q - .03, t + .05)], 'bone', (False, False))
    for j in range(4):
        w = 2 * PI * j / 4 + PI / 4
        o = X * C_(w) + Y * S(w)
        b.lame(c + o * .30 - d * .66, c + o * .44 + d * .20, .26, .10, .03, up=o, stripe=j < 2)
    for x, h in ((.20, .62), (-.20, .52), (0, .80)):
        p = c + V((x, .30, -.34))
        b.tube(p, p + V((x * .4, h, -.18)), .10, .075, 'tendon', n=7, ribs=2)
        b.gem(p + V((x * .4, h + .02, -.18)), .072, 'slag', d=(0, 1, -.2), long=.5)
    b.add_bone('Muzzle', c + d * 1.24, c + d * 1.6, 'Pitch')
    b.use('Head')
    curve(b, [(0, .84, .92), (0, .84, 1.24), (0, .80, 1.42)], [.27, .24, .22], 'flesh', 8)
    skull(b, [(1.24, .22, .18, .88), (1.46, .30, .22, .84), (1.72, .22, .16, .74), (1.94, .11, .09, .64)], (0, 3))
    for _ in both(b):
        b.gem((.245, .88, 1.60), .050, 'slag', d=(.8, .35, .6))
        b.spike((.20, 1.00, 1.34), (.46, 1.14, 1.42), (.44, 1.10, 1.76), .085, segs=4, n=5)
        b.spike((.14, .66, 1.72), (.20, .50, 1.86), (.06, .46, 2.00), .050, segs=3, n=4)
    b.use('Body')
    b.spike((0, .84, -1.14), (0, .84, -1.50), (0, .60, -1.80), .12, segs=3, n=5)
    B.leg('Front', ((.62, .86, .66), (1.10, .86, .72), (1.10, .34, .90), (1.16, 0, .98)), .155, phase=0, foot='hoof', ribs=1, knee=False)
    B.leg('Rear', ((.62, .86, -.70), (1.12, .86, -.70), (1.12, .34, -.96), (1.18, 0, -.90)), .155, phase=.5, foot='hoof', ribs=1, knee=False)
    B.finish()
    return B.ob, B.rig


def move_brazier(B):
    B.walk(30, .70, .18, duty=.66, bob=.03, extra=lambda u, a: {'Head': [('x', .07 * S(2 * a)), ('y', .06 * S(a))]})
    B.rest_clip(80, extra=lambda u, a: {'Head': [('y', .20 * S(a)), ('x', .05 * S(2 * a))]})
    def fire(u):
        k, h = swing(u, .08, .16)
        return {'Pitch': [('move', (0, 0, -.20 * h)), ('x', -.06 * h)], 'Body': [('x', -.025 * h), ('move', (0, -.03 * h, -.03 * h))]}, {}
    B.clip('fire', 14, fire)
    B.death(32, .52, .35, .35, extra=lambda u, f: {'Head': [('x', .45 * f)], 'Pitch': [('x', .35 * f)], 'Yaw': [('z', .25 * f)]})


def stinger():
    """T2, missiles: a mantis that carries a nest of hornets."""
    B, b = begin('Stinger', 'CHL0209', (0, 1.30, 0))
    b.add_bone('Head', (0, 1.52, .84), (0, 1.5, 1.3), 'Body')
    b.add_bone('Nest', (0, 1.55, -.45), (0, 2.6, -.7), 'Body')
    b.use('Body')
    trunk(b, [(.98, .17, .17, 1.52), (.60, .27, .25, 1.44), (.10, .32, .29, 1.36), (-.45, .30, .27, 1.36), (-.90, .18, .17, 1.42)], 'tendon', 8)
    for z, w, h, l, t in ((.62, .36, .32, .30, .30), (.12, .44, .38, .30, .16)):
        b.plate((0, 1.42, z), w, h, l, t)
    # the nest: paper in layers, with cells looking forward and up
    b.use('Nest')
    c = V((0, 2.18, -.62))
    d = V((0, .78, .62)).normalized()
    X, Y, Z = b.frame(d, (0, 0, 1))
    rg = lambda q, t: [c + d * t + (X * C_(w) * 1.06 + Y * S(w)) * q for w in (2 * PI * j / 13 for j in range(13))]
    pr = []
    for i, (q, t) in enumerate(((.16, -.98), (.40, -.80), (.60, -.52), (.72, -.18), (.74, .14), (.66, .40))):
        pr += [rg(q * 1.05, t - .05), rg(q * .93, t + .07)]
    b.loft(pr + [rg(.60, .46)], 'fungus', (True, True))
    for k, (x, y) in enumerate([(0, 0)] + [(C_(PI / 3 * j + PI / 6) * .37, S(PI / 3 * j + PI / 6) * .37) for j in range(6)]):
        p = c + d * .42 + X * x + Y * y
        cell(b, p, (d + (X * x + Y * y) * .35), .185, .24, 'slag', 'bone' if k % 2 else 'fungus')
    for j in range(5):
        w = 2 * PI * j / 5 + .3
        o = X * C_(w) + Y * S(w)
        b.lame(c + o * .58 - d * .62, c + o * .74 + d * .34, .20, .08, .04, up=o, stripe=j % 2 == 0)
    curve(b, [(0, 1.40, -.42), (0, 1.62, -.66), c - d * .90], [.20, .19, .17], 'tendon', 8)
    for k in range(3):
        b.add_bone(f'Muzzle{k + 1}', c + d * .72 + X * (-.30, 0, .30)[k], c + d * 1.1 + X * (-.30, 0, .30)[k], 'Nest')
    for _ in both(b):           # wings that fan it
        b.loft([[(.42, 1.98, -.72), (.42, 1.95, -.74), (.42, 1.95, -.66)], [(1.05, 2.45, -1.05), (1.05, 2.42, -1.20), (1.05, 2.42, -.86)], [(1.62, 2.62, -1.42), (1.62, 2.60, -1.62), (1.62, 2.60, -1.24)], [(1.84, 2.58, -1.62)] * 3], 'spore')
        b.spike((.40, 1.96, -.68), (1.0, 2.52, -.88), (1.80, 2.62, -1.30), .035, segs=5, n=4)
    b.use('Head')
    curve(b, [(0, 1.50, .80), (0, 1.64, 1.00), (0, 1.66, 1.14)], [.13, .11, .10], 'tendon', 6)
    skull(b, [(1.00, .12, .12, 1.72), (1.14, .25, .17, 1.72), (1.32, .16, .12, 1.62), (1.48, .06, .06, 1.48)], (0, 2))
    for _ in both(b):
        egg(b, (.24, 1.76, 1.15), .10, 'slag', (.8, .3, .3), 1.1, 8)
        curve(b, [(.07, 1.84, 1.18), (.16, 2.14, 1.36), (.30, 2.22, 1.66)], [.022, .016, .008], 'tendon', 4)
        b.spike((.10, 1.54, 1.34), (.20, 1.38, 1.46), (.03, 1.30, 1.52), .04, segs=3, n=4)
    for n in both(b):           # its folded arms
        b.add_bone('Arm_' + n, (.22, 1.44, .66), (.44, 1.0, 1.1), 'Body')
        b.use('Arm_' + n)
        b.tube((.22, 1.44, .66), (.46, 1.10, 1.06), .085, .065, 'tendon', n=6, ribs=1)
        b.lame((.22, 1.44, .66), (.46, 1.10, 1.06), .12, .11, .03, stripe=False)
        b.spike((.46, 1.10, 1.06), (.52, 1.62, 1.46), (.34, 1.24, 1.86), .075, segs=5, n=5, up=(1, 0, 0))
    B.leg('Front', ((.26, 1.32, .30), (.90, 2.00, .52), (1.16, .86, .82), (1.28, 0, .96)), .080, phase=0, ribs=1)
    B.leg('Mid', ((.28, 1.30, -.06), (1.00, 2.02, -.10), (1.32, .86, -.14), (1.46, 0, -.16)), .080, phase=.36, ribs=1)
    B.leg('Rear', ((.26, 1.32, -.42), (.92, 2.04, -.74), (1.20, .86, -1.18), (1.34, 0, -1.38)), .080, phase=.70, ribs=1)
    B.finish()
    return B.ob, B.rig


def move_stinger(B):
    B.walk(26, 1.0, .34, duty=.60, bob=.035, extra=lambda u, a: {'Nest': [('x', .04 * S(2 * a)), ('z', .03 * S(a))], 'Head': [('y', .08 * S(a))], **pair('Arm', [('x', .08 * S(2 * a))])})
    B.rest_clip(70, extra=lambda u, a: {'Nest': [('x', .035 * S(a)), ('z', .02 * S(2 * a))], 'Head': [('y', .24 * S(a)), ('z', .10 * S(2 * a))], **pair('Arm', [('x', .10 * S(a))])})
    def fire(u):
        k, h = swing(u, .25, .36)
        q = .035 * S(60 * u) * (1 - u)
        return {'Nest': [('x', .16 * k - .14 * h + q), ('z', q)], 'Body': [('move', (0, -.10 * h, 0)), ('x', .04 * k)]}, {}
    B.clip('fire', 24, fire)
    B.death(30, .95, .45, .35, extra=lambda u, f: {'Nest': [('x', -.40 * f)], 'Head': [('x', .5 * f)], **pair('Arm', [('x', .5 * f)])})


def marrow(b, a, d, L, k=1.0, up=(0, 1, 0), sacs=3, glow='slag', teeth=7, team=True):
    """What throws bones: a gut of muscle in a cage of ribs, that opens in a mouth of teeth. From `a`,
    towards `d`, `L` long. Returns the axes, to hang more things from it."""
    a, d = V(a), V(d).normalized()
    X, Y, Z = b.frame(d, up)
    pt = lambda x, y, t: a + X * x * k + Y * y * k + d * t
    ring = lambda q, t, n=10, e=1.0, w0=0: [pt(C_(w) * q, S(w) * q * e, t) for w in (2 * PI * j / n + w0 for j in range(n))]
    b.loft([ring(.10, -.30 * k), ring(.30, -.12 * k), ring(.36, .22 * k), ring(.27, .30 * L), ring(.19, .52 * L), ring(.20, .74 * L), ring(.30, .92 * L), ring(.38, L), ring(.33, L + .03 * k), ring(.17, .84 * L)], 'flesh', (True, False))
    b.loft([ring(.18, .85 * L), ring(.06, .78 * L)], glow, (False, True))
    n = max(3, int(L / (.24 * k)))
    for i in range(n):          # the ribs hold it, open underneath
        t = (.10 + .72 * i / (n - 1)) * L
        q = .36 - .15 * S(PI * min(1, t / L))
        for s in (1, -1):
            b.spike(pt(0, q + .12, t - .10 * k), pt(s * (q + .30), q * .55, t + .02 * k), pt(s * (q * .55), -q - .12, t + .10 * k), .062 * k, segs=5, n=5, up=d)
        b.spike(pt(0, q + .06, t - .04 * k), pt(0, q + .26, t - .10 * k), pt(0, q + .34, t - .32 * k), .070 * k, segs=2, n=4)
    for j in range(teeth):      # the mouth
        w = 2 * PI * j / teeth + .25
        o = X * C_(w) + Y * S(w)
        c = a + d * L
        b.spike(c + o * .31 * k, c + o * .58 * k + d * .16 * k, c + o * .30 * k + d * .52 * k, .080 * k, segs=4, n=5, up=o)
    for i in range(sacs):
        t = (.02 + .20 * i) * L
        r = (.23 - .04 * i) * k
        egg(b, pt(0, .34 + r / k * .5, t) - d * .05 * k, r, glow, Y, 1.05, 9)
        egg(b, pt(0, .28 + r / k * .2, t) - d * .05 * k, r * 1.08, 'flesh', Y, .75, 9)
    if team:
        for s in (1, -1):
            b.lame(pt(s * .30, .10, -.04 * k), pt(s * .24, .10, .60 * L), .20 * k, .12 * k, .04 * k, up=X * s + Y * .5)
    return X, Y, d


def bonespear(b, a, z, r, barbs=2):
    """What it throws: a long bone, sharp at the end, with the knuckle still on it."""
    a, z = V(a), V(z)
    d = (z - a).normalized()
    X, Y, _ = b.frame(d)
    L = (z - a).length
    ring = lambda q, t: [a + d * t + (X * C_(w) + Y * S(w)) * q for w in (2 * PI * j / 7 for j in range(7))]
    b.loft([ring(r * .7, -.02 * L), ring(r * 1.55, .04 * L), ring(r * 1.35, .10 * L), ring(r * .80, .18 * L), ring(r * .85, .55 * L), ring(r * 1.05, .70 * L), ring(r * .55, .88 * L), ring(.004, L)], 'bone')
    for i in range(barbs):
        w = PI * i + .4
        o = X * C_(w) + Y * S(w)
        b.spike(a + d * .74 * L + o * r * .6, a + d * .66 * L + o * r * 2.4, a + d * .52 * L + o * r * 2.9, r * .5, segs=2, n=4)


def impaler():
    """T3, assault from afar: a mantis with guts for arms. It grows bones on its back and throws them."""
    B, b = begin('Impaler', 'CHL0306', (0, 1.70, -.10))
    b.add_bone('Abdomen', (0, 1.70, -.45), (0, 1.7, -1.4), 'Body')
    b.add_bone('Torso', (0, 1.95, .20), (0, 3.0, .35), 'Body')
    b.add_bone('Head', (0, 3.02, .52), (0, 3.0, 1.0), 'Torso')
    b.use('Body')
    trunk(b, [(.62, .30, .30, 1.78), (.28, .48, .42, 1.76), (-.20, .52, .44, 1.72), (-.60, .34, .32, 1.68)], 'flesh', 11)
    for a in (28, 152, 208, 332):
        petal(b, math.radians(a), [(.24, 2.06), (.62, 1.98), (.86, 1.66), (.92, 1.26)], .30, 'iron', .07, team=a in (28, 152), tip=.18)
    # the abdomen: a quarry of bones, each one in its hole
    b.use('Abdomen')
    trunk(b, [(-.42, .28, .28, 1.70), (-.86, .56, .48, 1.80), (-1.42, .68, .56, 1.86), (-1.98, .50, .42, 1.78), (-2.40, .22, .20, 1.62), (-2.66, .06, .06, 1.50)], 'flesh', 12)
    for z, w, h, y in ((-.74, .62, .54, 1.82), (-1.92, .56, .46, 1.80)):
        b.plate((0, y, z), w, h, .26, -.16)
    for _ in both(b):
        for z, y, x, r in ((-.86, 1.58, .50, .14), (-1.28, 1.52, .60, .17), (-1.72, 1.54, .54, .14)):
            egg(b, (x, y, z), r, 'slag', (1, -.4, 0), .95, 8)
    R = random.Random(5)
    for i, (z, n) in enumerate(((-1.10, 3), (-1.42, 4), (-1.76, 3))):
        for j in range(n):
            w = (j - (n - 1) / 2) * .40
            u = V((S(w), C_(w), -.30 - .12 * i)).normalized()
            p = V((S(w) * .52, 1.86 + C_(w) * .48, z))
            l = R.uniform(.62, 1.05)
            b.loft([[p + (V((1, 0, 0)) * C_(q) + V((0, 0, 1)) * S(q)) * rr + u * h for q in (2 * PI * m / 7 for m in range(7))] for rr, h in ((.17, -.06), (.15, .07), (.08, .04))], 'tendon', (False, True))
            bonespear(b, p + u * .02, p + u * l, .052, 0)
    # upright in front, like the queen
    b.use('Torso')
    curve(b, [(0, 1.84, .16), (0, 2.22, .30), (0, 2.66, .34), (0, 2.98, .22), (0, 3.18, .10)], [(.36, .30), (.40, .34), (.58, .42), (.48, .36), (.20, .18)], 'flesh', 11, up=(0, 0, 1))
    b.gem((0, 2.56, .74), .13, 'slag', d=(0, .1, 1), long=.9)
    for _ in both(b):
        for y, x in ((2.80, .50), (2.58, .54), (2.34, .44), (2.12, .34)):
            b.spike((x, y + .06, .26), (x + .06, y - .04, .76), (.13, y - .14, .84), .066, segs=4, n=5)
        b.lame((.16, 3.14, .10), (.92, 2.92, .16), .40, .28, .03, up=(.15, 1, 0))
        b.spike((.70, 3.10, .08), (1.00, 3.42, -.04), (1.02, 3.74, -.40), .11, segs=4, n=5)
    for y, z in ((3.02, -.18), (2.66, -.08), (2.28, .02)):
        b.spike((0, y, z), (0, y + .18, z - .30), (0, y + .50, z - .50), .085, segs=3, n=4)
    # the collar: a fan of bone that covers it from the front
    for a in (-62, -31, 0, 31, 62):
        w = math.radians(a)
        o = V((S(w), C_(w), 0))
        p = V((0, 2.96, .30)) + o * .22
        b.lame(p, p + o * .86 + V((0, 0, .30)), .33, .12, .02, 'bone', stripe=False, up=(0, .2, 1))
        b.spike(p + o * .70 + V((0, 0, .24)), p + o * 1.02 + V((0, 0, .34)), p + o * 1.18 + V((0, 0, .18)), .075, segs=3, n=5)
    # a long mask, as hers
    b.use('Head')
    curve(b, [(0, 3.02, .30), (0, 3.06, .56), (0, 3.02, .74)], [.20, .17, .14], 'tendon', 8)
    skull(b, [(.50, .16, .14, 3.12), (.74, .23, .20, 3.10), (1.04, .19, .16, 3.00), (1.34, .10, .09, 2.84), (1.52, .04, .04, 2.72)], (0, 3), 'bone')
    for _ in both(b):
        for x, y, z, r in ((.200, 3.10, .92, .048), (.172, 3.03, 1.06, .040), (.130, 2.96, 1.19, .032)):
            b.gem((x, y, z), r, 'slag', d=(.85, .35, .5))
        b.spike((.14, 2.94, 1.00), (.26, 2.74, 1.18), (.06, 2.52, 1.38), .050, segs=4, n=4)
        b.spike((.08, 2.84, 1.22), (.14, 2.66, 1.38), (.02, 2.50, 1.50), .036, segs=3, n=4)
    # the arms: they end in what throws
    for n in both(b):
        A = [V((.78, 2.88, .14)), V((1.42, 2.62, -.44)), V((1.36, 2.40, 1.66))]
        d = (A[2] - A[1]).normalized()
        b.add_bone('Arm_' + n, A[0], A[1], 'Torso')
        b.add_bone('Gun_' + n, A[1], A[2], 'Arm_' + n)
        b.use('Arm_' + n)
        b.joint(A[0], .21, 'tendon')
        b.tube(A[0], A[1], .17, .14, 'tendon', n=8, ribs=2)
        b.lame(A[0], A[1], .26, .22, .05, up=(.1, 1, -.2))
        b.use('Gun_' + n)
        b.joint(A[1], .19)
        marrow(b, A[1], d, 2.05, .88, up=(0, 1, .1), sacs=3)
        b.spike(A[1], A[1] + V((.10, .10, -.30)), A[1] + V((.06, .34, -.66)), .11, segs=3, n=5)
        b.add_bone('Spear_' + n, A[1] + d * 1.2, A[2], 'Gun_' + n)
        b.use('Spear_' + n)
        bonespear(b, A[1] + d * 1.10, A[1] + d * 2.78, .068, 2)
        b.add_bone('Muzzle_' + n, A[2] + d * .3, A[2] + d * .6, 'Gun_' + n)
    B.leg('Front', ((.40, 1.72, .30), (1.12, 2.20, .86), (1.46, .98, 1.22), (1.62, 0, 1.44)), .15, phase=0, ribs=1)
    B.leg('Mid', ((.46, 1.68, -.12), (1.30, 2.16, -.20), (1.74, .96, -.30), (1.98, 0, -.36)), .15, phase=.5, ribs=1)
    B.leg('Rear', ((.38, 1.66, -.46), (1.14, 2.16, -1.10), (1.50, .96, -1.66), (1.70, 0, -1.98)), .15, phase=.05, ribs=1)
    B.finish()
    return B.ob, B.rig


def move_impaler(B):
    B.walk(30, 1.15, .34, duty=.60, bob=.04, extra=lambda u, a: {'Torso': [('y', .06 * S(a)), ('x', .04 + .03 * S(2 * a))], 'Head': [('y', -.06 * S(a))], 'Abdomen': [('y', -.08 * S(a - .6)), ('x', .04 * S(2 * a))], 'Arm_L': [('x', .06 * S(a))], 'Arm_R': [('x', -.06 * S(a))]})
    B.rest_clip(80, extra=lambda u, a: {'Torso': [('x', .03 * S(a))], 'Head': [('y', .20 * S(a)), ('x', .04 * S(2 * a))], 'Abdomen': [('x', .05 * S(a - .8))], 'Arm_L': [('x', .05 * S(a - .5))], 'Arm_R': [('x', .05 * S(a - 1.1))]})
    def shot(n):                # the gut swallows, throws, and another bone comes up
        s = 1 if n == 'L' else -1
        def fire(u):
            k, h = swing(u, .12, .22)
            gone = 0 if u < .12 else 1 if u < .50 else max(0, 1 - (u - .50) / .40)
            return {'Torso': [('x', -.09 * h), ('y', s * (.05 * k - .12 * h))], f'Gun_{n}': [('x', .05 * k - .10 * h), ('move', (0, 0, -.14 * k - .30 * h))], f'Spear_{n}': [('move', (0, 0, -1.25 * gone))],
                    f'Arm_{n}': [('x', -.10 * h)], 'Body': [('move', (0, -.04 * h, -.08 * h))], 'Head': [('x', .08 * h)], 'Abdomen': [('x', -.10 * h)]}, {}
        return fire
    B.clip('fireL', 36, shot('L'))
    B.clip('fireR', 36, shot('R'))
    B.death(38, 1.15, .35, .25, extra=lambda u, f: {'Torso': [('x', .75 * f), ('y', .25 * f)], 'Head': [('x', .50 * f)], 'Abdomen': [('x', -.20 * f)], **pair('Arm', [('x', .45 * f), ('z', -.3 * f)])})


def lancet():
    """T3, the sniper: a crane fly with a needle longer than itself."""
    B, b = begin('Lancet', 'CHL0307', (0, 1.75, 0))
    b.add_bone('Head', (0, 1.78, .66), (0, 1.78, 1.2), 'Body')
    b.add_bone('Needle', (0, 1.72, 1.02), (0, 1.72, 3.6), 'Head')
    b.add_bone('Abdomen', (0, 1.78, -.42), (0, 2.0, -1.8), 'Body')
    b.use('Body')
    trunk(b, [(.74, .13, .13, 1.78), (.44, .25, .23, 1.80), (.0, .29, .27, 1.80), (-.36, .19, .18, 1.80), (-.52, .10, .10, 1.80)], 'tendon', 8)
    b.plate((0, 1.84, .30), .33, .29, .32, .20)
    b.plate((0, 1.86, -.12), .36, .30, .28, .04)
    b.use('Abdomen')
    curve(b, [(0, 1.80, -.44), (0, 1.90, -.90), (0, 2.02, -1.42), (0, 2.10, -1.92), (0, 2.08, -2.26)], [.09, .25, .30, .22, .06], 'spore', 9)
    for k, (y, z, q) in enumerate(((1.86, -.72, .23), (1.95, -1.10, .33), (2.03, -1.46, .34), (2.09, -1.80, .27))):
        b.plate((0, y, z), q, q * .96, .20, -.18, team=k % 2 == 1)
    b.use('Head')
    curve(b, [(0, 1.80, .64), (0, 1.80, .84)], [.10, .11], 'tendon', 7)
    skull(b, [(.78, .15, .15, 1.82), (.94, .24, .20, 1.80), (1.16, .17, .14, 1.75), (1.34, .10, .09, 1.72)], (0, 2))
    egg(b, (0, 1.98, 1.02), .15, 'spore', (0, .55, 1), 1.0, 10)              # the eye that aims
    for _ in both(b):
        egg(b, (.20, 1.88, .94), .09, 'spore', (.8, .3, .4), 1.0, 8)
        curve(b, [(.06, 2.02, .90), (.26, 2.44, .86), (.60, 2.66, 1.06), (.92, 2.62, 1.40)], [.022, .016, .012, .006], 'tendon', 4)
        for i in range(4):
            t = .3 + .2 * i
            p = V((.06, 2.02, .90)).lerp(V((.92, 2.62, 1.40)), t) + V((-.02, .18 * S(PI * t), -.10 * S(PI * t)))
            b.spike(p, p + V((.02, .10, .02)), p + V((.05, .20, -.02)), .010, 'spore', segs=1, n=3)
    # the needle: a sheath of iron, and the point
    b.use('Needle')
    c, d = V((0, 1.72, 1.10)), V((0, 0, 1))
    rg = lambda q, t: [c + d * t + V((C_(w) * q, S(w) * q, 0)) for w in (2 * PI * j / 8 for j in range(8))]
    b.loft([rg(.10, 0), rg(.13, .22), rg(.10, .70), rg(.085, 1.50), rg(.10, 1.62), rg(.055, 1.72)], 'iron')
    b.spike(c + d * 1.60, c + d * 2.2, c + d * 2.75, .050, segs=4, n=6)
    for t in (.42, .74, 1.06, 1.38):
        b.loft([rg(.095, t - .04), rg(.135, t), rg(.095, t + .04)], 'spore' if t in (.74, 1.38) else 'bone', (False, False))
    for s in (1, -1):
        b.spike(c + V((s * .10, .04, .10)), c + V((s * .26, .10, .60)), c + V((s * .10, .04, 1.40)), .035, segs=4, n=4)
        b.spike(c + V((s * .06, -.10, .10)), c + V((s * .10, -.34, .30)), c + V((s * .04, -.62, .60)), .03, segs=3, n=4)
    b.add_bone('Muzzle', c + d * 2.7, c + d * 3.0, 'Needle')
    for _ in both(b):           # small wings, for balance
        b.use('Body')
        b.loft([[(.18, 2.02, -.02), (.18, 1.99, -.08), (.18, 1.99, .04)], [(.80, 2.40, -.36), (.80, 2.37, -.50), (.80, 2.37, -.22)], [(1.42, 2.52, -.86), (1.42, 2.50, -1.02), (1.42, 2.50, -.72)], [(1.70, 2.46, -1.12)] * 3], 'fungus')
    B.leg('Front', ((.20, 1.78, .34), (.86, 2.86, .78), (1.36, 1.24, 1.34), (1.62, 0, 1.66)), .062, phase=0, ribs=1)
    B.leg('Mid', ((.22, 1.78, .02), (1.04, 2.90, .02), (1.66, 1.24, .02), (1.96, 0, .02)), .062, phase=.36, ribs=1)
    B.leg('Rear', ((.20, 1.78, -.28), (.92, 2.88, -.86), (1.44, 1.24, -1.52), (1.72, 0, -1.86)), .062, phase=.70, ribs=1)
    B.finish()
    return B.ob, B.rig


def move_lancet(B):
    B.walk(26, 1.35, .50, duty=.60, bob=.05, extra=lambda u, a: {'Abdomen': [('x', .06 * S(2 * a - .6))], 'Head': [('x', .04 * S(2 * a))]})
    B.rest_clip(80, extra=lambda u, a: {'Abdomen': [('x', .05 * S(a))], 'Head': [('y', .10 * S(a)), ('x', .03 * S(2 * a))]}, breath=.04)
    def fire(u):
        k, h = swing(u, .12, .20)
        return {'Body': [('move', (0, .02 * h, -.34 * h)), ('x', -.12 * h)], 'Head': [('x', -.04 * h)], 'Needle': [('move', (0, 0, -.55 * h))], 'Abdomen': [('x', -.16 * h + .06 * k)]}, {}
    B.clip('fire', 26, fire)
    def hide(u):                # it lets itself down until only the needle shows
        f = min(1, u / .7); f = f * f * (3 - 2 * f)
        return {'Body': [('move', (0, -1.46 * f, 0))], 'Abdomen': [('x', -.18 * f)], 'Head': [('x', -.10 * f)]}, {k: L['rest'][3] + P((L['rest'][3].x * -.10 * f, 0, 0)) for k, L in B.legs.items()}
    B.clip('hide', 24, hide)
    B.death(32, 1.40, .5, .3, extra=lambda u, f: {'Head': [('x', .4 * f)], 'Abdomen': [('x', -.3 * f)], 'Needle': [('x', .15 * f)]})


def stormcoil():
    """T3, against the air: an electric ray on legs. First it plants rods, and then the lightning."""
    B, b = begin('Stormcoil', 'CHL0308', (0, 1.05, 0))
    b.add_bone('Head', (0, 1.06, 1.05), (0, 1.0, 1.7), 'Body')
    b.use('Body')
    trunk(b, [(1.20, .28, .20, 1.06), (.80, .56, .32, 1.10), (.15, .74, .40, 1.14), (-.55, .66, .36, 1.12), (-1.10, .38, .26, 1.06), (-1.50, .16, .14, 1.02)], 'flesh', 10)
    for _ in both(b):           # the wings of a ray, edged with light
        rows = [((.50, 1.18, .92), (1.02, 1.12, .66), (1.30, 1.00, .36)), ((.66, 1.24, .20), (1.24, 1.18, .02), (1.66, 1.02, -.18)), ((.58, 1.20, -.56), (1.10, 1.14, -.70), (1.42, 1.00, -.96)), ((.34, 1.14, -1.12), (.66, 1.08, -1.26), (.80, .98, -1.52))]
        b.loft([[V(p) + V((0, .05, 0)) for p in r] + [V(p) - V((0, .07, 0)) for p in r[::-1]] for r in rows], 'iron')
        for r in rows[:3]:
            egg(b, V(r[2]) + V((.02, 0, 0)), .075, 'crystal', (1, 0, -.3), 1.3, 6)
            b.spike(V(r[0]) + V((0, .06, 0)), V(r[1]) + V((0, .10, 0)), V(r[2]) + V((.20, .06, -.14)), .05, segs=3, n=4)
        b.loft([[V(r[1]) + V((q, .065, 0)) for q in (-.16, .02)] + [V(r[1]) + V((q, .085, 0)) for q in (.02, -.16)] for r in rows[:3]], 'team')
    b.plate((0, 1.16, .78), .50, .38, .34, .16)
    b.plate((0, 1.20, .20), .56, .42, .34, .06)
    b.plate((0, 1.18, -.84), .44, .34, .34, -.08)
    # three coils: a column of iron, a spiral of tendon and a crystal on top
    for k, (x, z, h) in enumerate(((0, -.28, 1.70), (.44, .24, 1.26), (-.44, .24, 1.26))):
        n = f'Coil{k + 1}'
        p, d = V((x * .8, 1.42, z)), V((x * .55, 1, -.12 if k == 0 else .10)).normalized()
        b.add_bone(n, p, p + d * h, 'Body')
        b.use(n)
        X, Y, Z = b.frame(d, (0, 0, 1))
        rg = lambda q, t: [p + d * t + (X * C_(w) + Y * S(w)) * q for w in (2 * PI * j / 8 for j in range(8))]
        b.loft([rg(.24, -.18), rg(.17, .10), rg(.09, h * .5), rg(.075, h * .86)], 'iron')
        vine(b, [p + d * (h * (.10 + .72 * i / 26)) + (X * C_(i * .82) + Y * S(i * .82)) * (.24 - .10 * i / 26) for i in range(27)], [.040] * 27, 'tendon', 5)
        for t in (.28, .50, .70):
            b.loft([rg(.105, h * t - .035), rg(.135, h * t), rg(.105, h * t + .035)], 'crystal', (False, False))
        b.gem(p + d * (h * .98), .15 if k == 0 else .125, 'crystal', d=d, long=1.5)
        for j in range(3):
            o = X * C_(2 * PI * j / 3) + Y * S(2 * PI * j / 3)
            b.spike(p + d * h * .82 + o * .06, p + d * h * .98 + o * .30, p + d * (h * 1.14) + o * .14, .038, segs=3, n=4)
    b.add_bone('Muzzle', (0, 3.15, -.5), (0, 3.5, -.5), 'Coil1')
    b.use('Body')
    for k in range(6):          # and the rods, in a quiver behind
        x = -.25 + .10 * k
        b.spike((x * .8, 1.30, -.92), (x * 1.4, 1.75, -1.24), (x * 1.9, 2.24, -1.52 - .04 * (k % 2)), .045, segs=3, n=5)
    b.add_bone('Quiver', (0, 1.9, -1.2), (0, 2.4, -1.4), 'Body')
    b.use('Head')
    curve(b, [(0, 1.06, 1.05), (0, 1.04, 1.34)], [.24, .22], 'flesh', 8)
    skull(b, [(1.22, .24, .16, 1.08), (1.46, .36, .18, 1.04), (1.78, .24, .13, .96), (1.98, .10, .07, .88)], (0, 3))
    for _ in both(b):
        b.gem((.29, 1.10, 1.56), .050, 'crystal', d=(.8, .4, .5))
        curve(b, [(.26, 1.00, 1.70), (.44, .84, 1.98), (.40, .74, 2.30)], [.04, .03, .01], 'tendon', 4)
        curve(b, [(.14, .94, 1.82), (.20, .74, 2.08), (.12, .60, 2.28)], [.035, .025, .01], 'tendon', 4)
    b.use('Body')
    curve(b, [(0, 1.02, -1.44), (0, .96, -2.0), (0, 1.14, -2.5), (0, 1.50, -2.8)], [.13, .09, .06, .03], 'tendon', 6)
    b.gem((0, 1.56, -2.84), .09, 'crystal', d=(0, 1, -.6), long=1.3)
    B.leg('Front', ((.44, 1.02, .70), (.96, 1.42, .92), (1.24, .58, 1.24), (1.36, 0, 1.38)), .105, phase=0, ribs=1)
    B.leg('Mid', ((.52, 1.00, .02), (1.18, 1.46, .02), (1.52, .60, .04), (1.66, 0, .05)), .105, phase=.36, ribs=1)
    B.leg('Rear', ((.44, 1.00, -.68), (1.00, 1.44, -1.00), (1.32, .58, -1.42), (1.46, 0, -1.58)), .105, phase=.70, ribs=1)
    B.finish()
    return B.ob, B.rig


def move_stormcoil(B):
    coils = lambda q: {f'Coil{k}': [('x', q * (1 if k == 1 else -.7)), ('z', q * (0, 0, .8, -.8)[k])] for k in (1, 2, 3)}
    B.walk(26, .95, .28, duty=.62, bob=.03, extra=lambda u, a: {**coils(.04 * S(2 * a)), 'Head': [('y', .06 * S(a))]})
    B.rest_clip(80, extra=lambda u, a: {**coils(.05 * S(a)), 'Head': [('y', .14 * S(a)), ('x', .05 * S(2 * a))]})
    def fire(u):
        f = S(PI * min(1, u / .3) / 2) * (1 if u < .5 else max(0, 1 - (u - .5) / .5))
        return {**coils(-.16 * f + .02 * S(70 * u) * f), 'Body': [('move', (0, -.10 * f, 0))], 'Head': [('x', .20 * f)]}, {}
    B.clip('fire', 18, fire)
    B.death(32, .66, .55, .35, extra=lambda u, f: {**coils(-.55 * f), 'Head': [('x', .3 * f)]})


def parasol():
    """T3, a shield that walks: a mushroom that got up."""
    B, b = begin('Parasol', 'CHL0310', (0, 1.15, 0))
    b.use('Body')
    wheel(b, [(.30, .74), (.66, .90), (.78, 1.18), (.62, 1.52), (.40, 1.80)], 'flesh', 13, (True, True))
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8
        petal(b, a, [(.50, .82), (.82, 1.06), (.80, 1.42), (.56, 1.76)], .24, 'iron', .06, team=k % 4 == 1, tip=.2)
    for a in (FRONT - .32, FRONT + .32, FRONT):
        egg(b, (C_(a) * .78, 1.22 if a != FRONT else 1.36, S(a) * .78), .085, 'spore', (C_(a), .2, S(a)), .9, 8)
    curve(b, [(0, 1.62, 0), (.05, 2.10, -.04), (-.02, 2.60, .02), (0, 3.02, 0)], [.40, .28, .24, .30], 'fungus', 11)
    for k in range(4):
        a = PI / 2 * k
        curve(b, [(C_(a + 1.4 * t) * (.52 - .22 * t), 1.60 + 1.25 * t, S(a + 1.4 * t) * (.52 - .22 * t)) for t in (0, .33, .66, 1)], [.09, .075, .06, .04], 'tendon', 5)
    b.add_bone('Cap', (0, 2.9, 0), (0, 3.7, 0), 'Body')
    b.use('Cap')
    def cap(c, r, t=1.0, n=20, warts=7):
        c = V(c)
        ring = lambda q, y: [c + V((C_(w) * q * r * (1 + .03 * S(5 * w)), y * r * t, S(w) * q * r * (1 + .03 * S(5 * w)))) for w in (2 * PI * j / n for j in range(n))]
        b.loft([ring(.16, .06), ring(.55, .00), ring(.95, -.05)], 'spore', (False, False))
        b.loft([ring(.95, -.05), ring(1.0, .02), ring(.95, .16), ring(.76, .34), ring(.46, .48), ring(.18, .54), ring(.04, .55)], 'fungus', (False, True))
        for j in range(warts):
            w = 2 * PI * j / warts + r
            q = .50 + .22 * (j % 2)
            egg(b, c + V((C_(w) * r * q, r * t * (.53 - .28 * q * q), S(w) * r * q)), .11 * r, 'team' if j % 2 == 0 else 'spore', (C_(w) * .5, 1, S(w) * .5), .5, 7)
    cap((0, 3.02, 0), 1.72)
    cap((0, 3.86, 0), .78, 1.1, 14, 4)
    curve(b, [(0, 3.5, 0), (0, 3.95, 0)], [.22, .17], 'fungus', 9)
    for j in range(16):
        w = 2 * PI * j / 16
        q = 1.58
        l = .50 + .45 * abs(S(j * 1.7))
        bead(b, [(C_(w) * q, 2.98, S(w) * q), (C_(w) * q * 1.03, 2.98 - l * .5, S(w) * q * 1.03), (C_(w) * q, 2.98 - l, S(w) * q)], .018, (.5, 1), 'fungus')
    b.add_bone('Grove', (0, 3.2, 0), (0, 3.8, 0), 'Cap')
    B.leg('Front', ((.46, .98, .46), (.98, 1.34, .92), (1.16, .52, 1.12), (1.26, 0, 1.22)), .140, phase=0, ribs=1, foot='hoof', knee=False)
    B.leg('Rear', ((.46, .98, -.46), (.98, 1.34, -.92), (1.16, .52, -1.14), (1.26, 0, -1.22)), .140, phase=.5, ribs=1, foot='hoof', knee=False)
    B.finish()
    return B.ob, B.rig


def move_parasol(B):
    B.walk(28, .85, .24, duty=.62, bob=.035, extra=lambda u, a: {'Cap': [('x', .05 * S(2 * a - .6)), ('z', .06 * S(a - .6))]})
    B.rest_clip(90, extra=lambda u, a: {'Cap': [('move', (0, .05 * S(a), 0)), ('x', .03 * S(a + 1)), ('z', .03 * S(a))]})
    B.death(34, .66, .55, .4, extra=lambda u, f: {'Cap': [('x', .45 * f), ('z', .35 * f)]})


def siegemaw():
    """T4: a mortar with legs. It digs its claws in, opens, and nothing within a hundred steps is safe."""
    B, b = begin('Siegemaw', 'CHL0403', (0, 2.6, 0))
    b.add_bone('Head', (0, 2.2, 2.3), (0, 1.9, 3.6), 'Body')
    b.use('Body')
    trunk(b, [(2.60, .80, .56, 2.36), (2.00, 1.46, .86, 2.46), (.90, 1.92, 1.12, 2.56), (-.50, 2.00, 1.18, 2.60), (-1.80, 1.62, 1.00, 2.56), (-2.70, .82, .62, 2.44)], 'flesh', 14)
    for z, w, h, l, t, y in ((2.10, 1.66, 1.00, .60, .26, 2.56), (1.30, 1.98, 1.22, .60, .14, 2.62), (-1.90, 1.80, 1.10, .62, -.10, 2.64), (-2.60, 1.20, .84, .56, -.22, 2.54)):
        b.plate((0, y, z), w, h, l, t)
    for _ in both(b):
        for z in (1.5, .6, -.3, -1.2):
            egg(b, (1.96 - .12 * abs(z), 2.36, z), .26, 'slag', (1, -.35, 0), .85, 9)
        for z, q in ((1.7, 1.0), (.7, 1.25), (-.5, 1.25), (-1.6, 1.0)):
            b.spike((1.62 * (.8 + .2 * q), 3.10, z), (2.25 * q, 3.62, z - .10), (2.35 * q, 4.10 + .3 * q, z - .80), .26, segs=5, n=6)
            b.lame((1.10, 3.52, z + .1), (2.02, 2.92, z), .56, .22, .05, up=(.6, 1, 0), stripe=z in (.7, -.5))
    # the mortar: lying down when it walks, up when it is planted
    b.add_bone('Mortar', (0, 3.45, -1.55), (0, 4.4, 1.2), 'Body')
    b.use('Mortar')
    c = V((0, 3.62, -1.55))
    d = V((0, .12, 1)).normalized()
    X, Y, Z = b.frame(d)
    rg = lambda q, t, e=1.0, n=16: [c + d * t + (X * C_(w) + Y * S(w) * e) * q for w in (2 * PI * j / n for j in range(n))]
    b.joint(c + V((0, -.10, 0)), .66, 'tendon')
    b.loft([rg(.30, -1.10), rg(.86, -.86), rg(1.06, -.30), rg(.98, .30), rg(.74, .82), rg(.62, 1.50), rg(.60, 2.30), rg(.68, 2.95), rg(.92, 3.36), rg(.86, 3.46), rg(.56, 3.10)], 'iron', (True, False))
    b.loft([rg(.57, 3.12), rg(.42, 2.4), rg(.10, 2.2)], 'slag', (False, True))
    for t, q in ((-.52, 1.02), (-.02, 1.10), (.48, .94)):
        b.loft([rg(q - .06, t - .16), rg(q + .02, t), rg(q - .06, t + .16)], 'slag', (False, False))
    for t in (1.10, 1.62, 2.14, 2.66):
        q = .70 if t < 1.3 else .66
        b.loft([rg(q - .06, t - .12), rg(q + .10, t), rg(q - .06, t + .12)], 'bone' if t not in (1.62,) else 'team', (False, False))
    for j in range(7):          # jaws at the mouth
        w = 2 * PI * j / 7 + PI / 2
        o = X * C_(w) + Y * S(w)
        b.spike(c + d * 3.05 + o * .72, c + d * 3.70 + o * 1.22, c + d * 4.25 + o * .70, .20, segs=5, n=6, up=o)
        b.lame(c - d * .95 + o * .70, c + d * .74 + o * .88, .50, .18, .06, up=o, stripe=j == 0)
    for j in (-1, 0, 1):        # chimneys at the breech
        p = c - d * .55 + X * j * .52 + Y * .78
        b.tube(p, p + V((j * .16, 1.05, -.40)), .20, .15, 'tendon', n=8, ribs=2)
        b.gem(p + V((j * .16, 1.08, -.40)), .14, 'slag', d=(0, 1, -.3), long=.5)
    b.add_bone('Muzzle', c + d * 3.5, c + d * 4.0, 'Mortar')
    # the head: a small one, between two hands of iron
    b.use('Head')
    curve(b, [(0, 2.34, 2.2), (0, 2.24, 2.8), (0, 2.10, 3.05)], [.52, .46, .42], 'flesh', 10)
    skull(b, [(2.74, .46, .36, 2.36), (3.10, .62, .42, 2.24), (3.55, .46, .32, 2.00), (3.90, .22, .16, 1.78)], (0, 3))
    for _ in both(b):
        for x, y, z, r in ((.50, 2.36, 3.26, .085), (.44, 2.24, 3.46, .070), (.36, 2.12, 3.62, .055)):
            b.gem((x, y, z), r, 'slag', d=(.8, .35, .6))
        b.spike((.42, 2.56, 2.90), (1.05, 2.94, 3.05), (.96, 2.56, 3.90), .18, segs=6, n=6)
        b.spike((.34, 1.82, 3.40), (.62, 1.50, 3.80), (.12, 1.32, 4.10), .11, segs=4, n=5)
    b.add_bone('Mouth', (0, 1.9, 3.8), (0, 1.8, 4.3), 'Head')
    # six legs, and four spades that go into the ground
    B.leg('Front', ((1.36, 2.30, 1.60), (2.90, 3.30, 2.20), (3.45, 1.50, 2.90), (3.70, 0, 3.20)), .30, phase=0, ribs=1, heavy=1.15)
    B.leg('Mid', ((1.60, 2.26, .20), (3.30, 3.24, .24), (3.95, 1.48, .26), (4.25, 0, .28)), .30, phase=.36, ribs=1, heavy=1.15)
    B.leg('Rear', ((1.36, 2.30, -1.50), (3.00, 3.30, -2.10), (3.60, 1.50, -2.90), (3.85, 0, -3.25)), .30, phase=.70, ribs=1, heavy=1.15)
    for i, z in enumerate((1.05, -.95)):
        for n in both(b):
            nm = f'Spade{i + 1}_{n}'
            b.add_bone(nm, (1.75, 2.70, z), (2.9, 3.2, z), 'Body')
            b.use(nm)
            b.joint((1.75, 2.70, z), .28, 'tendon')
            b.tube((1.75, 2.70, z), (2.55, 3.05, z * 1.15), .22, .18, 'tendon', n=7, ribs=1)
            b.lame((2.45, 3.05, z * 1.15), (3.10, 4.30, z * 1.35), .52, .16, 0, 'iron', stripe=False, up=(1, .1, 0))
            b.spike((3.00, 4.10, z * 1.33), (3.16, 4.60, z * 1.40), (3.10, 5.10, z * 1.45), .16, segs=3, n=5)
    b.use('Body')
    for x, y, z, r, dd in ((.90, 3.62, -2.30, .50, (.4, 1, -.5)), (-.72, 3.66, -2.55, .40, (-.4, 1, -.6)), (1.35, 3.50, -1.75, .34, (.8, 1, -.2)), (-1.30, 3.56, -1.55, .42, (-.8, 1, 0))):
        shroom(b, (x, y, z), r, r * .75, dd, .5, 11)
    B.finish()
    return B.ob, B.rig


def move_siegemaw(B):
    B.walk(52, 2.0, .70, duty=.68, bob=.05, sink=.08, extra=lambda u, a: {'Head': [('x', .05 * S(2 * a)), ('y', .06 * S(a))], 'Mortar': [('x', .012 * S(2 * a))]})
    B.rest_clip(110, extra=lambda u, a: {'Head': [('y', .20 * S(a)), ('x', .05 * S(2 * a))]}, breath=.05)
    ease = lambda t: t * t * (3 - 2 * t)
    def pose(f, kick=0, spin=0):    # f: how planted it is
        dig, up_ = ease(min(1, f / .55)), ease(max(0, min(1, (f - .30) / .70)))
        m = {'Body': [('move', (0, -.95 * dig - .16 * kick, -.10 * kick))], 'Mortar': [('x', -.92 * up_ + .05 * kick), ('move', (0, 0, -.55 * kick))], 'Head': [('x', .22 * up_ + .10 * kick)]}
        for i in (1, 2):
            m.update(pair(f'Spade{i}', [('z', -1.95 * dig)]))
        return m
    grip = {k: L['rest'][3] + P((L['rest'][3].x * .10, 0, 0)) for k, L in B.legs.items()}
    B.clip('plant', 70, lambda u: (pose(u), grip), step=2)
    B.clip('lift', 50, lambda u: (pose(1 - u), grip), step=2)
    B.clip('fire', 30, lambda u: (pose(1, swing(u, .04, .12)[1]), grip))
    B.clip('planted', 60, lambda u: ({**pose(1), 'Head': [('x', .22), ('y', .18 * S(2 * PI * u))]}, grip), step=3)
    def spew(u):
        k, h = swing(u, .3, .45)
        return {'Head': [('x', -.28 * k + .22 * h)]}, {}
    B.clip('spew', 24, spew)
    B.death(66, 1.65, .20, .25, extra=lambda u, f: {'Head': [('x', .35 * f)], 'Mortar': [('x', .14 * f), ('z', .3 * f)]})


# ==================================================================== what grows from a seed

def _ring(c, q, y, n=16, wob=0, ph=0):
    return [(c[0] + C_(w) * q * (1 + wob * S(3 * w + ph)), y, c[1] + S(w) * q * (1 + wob * S(3 * w + ph))) for w in (2 * PI * j / n for j in range(n))]


def gasmaw():
    """The hydrocarbon plant: a mouth over the vent, that swells with what it breathes."""
    B, b = begin('GasMaw', 'CHB1102', (0, .8, 0))
    b.use('Body')
    mound(b, 2.3, .55, 41, 'flesh', 22, hole=1.05)
    roots(b, 14, 1.6, 3.6, .20, 42)
    b.loft([_ring((0, 0), .95, .30), _ring((0, 0), .10, .38)], 'slag', (False, True))
    b.loft([_ring((0, 0), 1.10, .48, 14), _ring((0, 0), 1.42, 1.10, 14), _ring((0, 0), 1.50, 1.62, 14), _ring((0, 0), 1.28, 1.92, 14), _ring((0, 0), 1.02, 1.80, 14), _ring((0, 0), .92, 1.10, 14)], 'tendon', (False, False))
    for k in range(9):
        a = 2 * PI * k / 9
        u = V((C_(a), 0, S(a)))
        b.spike(u * 1.20 + V((0, 1.82, 0)), u * 1.42 + V((0, 2.50, 0)), u * .55 + V((0, 2.95, 0)), .15, segs=6, n=6, up=u)
        petal(b, a + .35, [(1.18, .50), (1.72, 1.00), (1.76, 1.55), (1.50, 2.06)], .38, 'iron', .08, team=k % 3 == 0, tip=.2)
    for k in range(4):          # the lungs
        a = PI / 4 + PI / 2 * k
        c = V((C_(a) * 2.05, 1.12, S(a) * 2.05))
        n = f'Lung{k + 1}'
        b.add_bone(n, (c.x, .5, c.z), (c.x, 1.5, c.z), 'Body')
        b.use(n)
        egg(b, c, .62, 'slag', (C_(a) * .3, 1, S(a) * .3), 1.15, 12)
        for j in range(6):
            petal(b, 2 * PI * j / 6 + a, [(.40, .52), (.66, .92), (.66, 1.36), (.38, 1.82)], .17, 'tendon' if j % 2 else 'iron', .05, tip=.3, c=(c.x, c.z))
        b.use('Body')
        curve(b, [(c.x * .98, .60, c.z * .98), (c.x * .80, 1.50, c.z * .80), (c.x * .62, 1.40, c.z * .62)], [.17, .19, .15], 'tendon', 7)
    for a, q, z in ((.1, 2.5, .34), (1.7, 2.6, .26), (3.0, 2.45, .38), (4.8, 2.6, .28)):
        shroom(b, (C_(a) * q, .45 + z * .5, S(a) * q), z, z * .85, (C_(a) * .4, 1, S(a) * .4), .5, 10)
    B.finish()
    return B.ob, B.rig


def move_gasmaw(B):
    B.clip('idle', 60, lambda u: ({f'Lung{k}': [('move', (0, .10 * S(2 * PI * u + k * PI / 2), 0)), ('z', .04 * S(2 * PI * u + k * PI / 2))] for k in (1, 2, 3, 4)}, {}), step=3)


def nailer():
    """T2 point defence: a neck of vertebrae that ends in a mouth. It pulls bones out of the ground and spits them."""
    B, b = begin('Nailer', 'CHB2301', (0, .6, 0))
    b.use('Body')
    mound(b, 1.45, .50, 43, 'flesh', 18, lumps=.10)
    roots(b, 12, .8, 2.2, .16, 44)
    R = random.Random(12)
    for j in range(9):          # the bones it grows, coming out around it
        a = 2 * PI * j / 9 + .15
        if abs(a - PI / 2) < .40:
            continue
        u = V((C_(a), 0, S(a)))
        q = R.uniform(1.12, 1.42)
        b.loft([_ring((u.x * q, u.z * q), r, y, 7) for r, y in ((.24, .10), (.21, .36), (.12, .32))], 'tendon', (False, True))
        bonespear(b, u * q + V((0, .26, 0)), u * (q + R.uniform(.10, .40)) + V((0, R.uniform(1.0, 1.75), 0)), .085, j % 2)
    for a in [2 * PI * j / 5 + .5 for j in range(5)]:
        petal(b, a, [(.30, .40), (.66, .86), (.98, .84), (1.30, .42)], .34, 'iron', .07, team=int(a * 10) % 2 == 1, tip=.12)
    for a, z in ((.9, .28), (2.4, .22), (4.3, .30), (5.4, .20)):
        egg(b, (C_(a) * .82, .62, S(a) * .82), z, 'slag', (C_(a) * .5, 1, S(a) * .5), 1.05, 9)
    b.add_bone('Yaw', (0, .70, 0), (0, 1.4, 0), 'Body')
    b.add_bone('Pitch', (0, 1.95, -.05), (0, 1.95, 1), 'Yaw')
    b.use('Yaw')
    neck = [(0, .40, .10), (0, .86, -.24), (0, 1.36, -.40), (0, 1.78, -.26), (0, 1.96, .02)]
    curve(b, neck, [.50, .40, .33, .34, .36], 'flesh', 11, up=(0, 0, 1))
    P5 = smooth(neck, 3)
    for i in range(1, len(P5) - 1):     # vertebrae
        p, d = P5[i], (P5[i + 1] - P5[i - 1]).normalized()
        o = V((0, -d.z, d.y)) * (-1 if d.y > 0 else 1)
        o = V((0, d.z, -d.y)) if V((0, d.z, -d.y)).z < 0 else V((0, -d.z, d.y))
        b.lame(p + o * .28 - d * .10, p + o * .32 + d * .10, .30, .16, .02, 'bone', stripe=False, up=o)
        b.spike(p + o * .34, p + o * .58 + d * .06, p + o * .80 - d * .10, .090, segs=2, n=4)
    for _ in both(b):
        for y, z in ((.90, .10), (1.18, .02), (1.46, -.02)):
            b.spike((.34, y + .10, z - .30), (.52, y, z + .10), (.12, y - .10, z + .28), .070, segs=4, n=5)
    b.use('Pitch')
    marrow(b, (0, 2.00, -.10), (0, 0, 1), 1.55, 1.18, sacs=2, teeth=8)
    b.add_bone('Nail', (0, 2.00, .6), (0, 2.00, 2.0), 'Pitch')
    b.use('Nail')
    bonespear(b, (0, 2.00, .30), (0, 2.00, 2.30), .100, 3)
    b.add_bone('Muzzle', (0, 2.00, 1.8), (0, 2.00, 2.2), 'Pitch')
    b.use('Body')
    for a, z in ((.35, .26), (3.6, .30)):
        shroom(b, (C_(a) * 1.55, .46, S(a) * 1.55), z, z * .8, (C_(a) * .4, 1, S(a) * .4), .5, 9)
    B.finish()
    return B.ob, B.rig


def acidbladder():
    """T2 artillery: a bladder that spits its acid over the walls."""
    B, b = begin('AcidBladder', 'CHB2303', (0, .8, 0))
    b.use('Body')
    mound(b, 1.55, .50, 45, 'flesh', 20, lumps=.08)
    roots(b, 12, .9, 2.4, .18, 46)
    b.add_bone('Bladder', (0, .5, 0), (0, 1.6, 0), 'Body')
    b.use('Bladder')
    egg(b, (0, 1.40, -.05), 1.08, 'spore', (0, 1, 0), .95, 18)
    for k in range(8):          # a net of tendon holds it
        a = 2 * PI * k / 8
        pts = [(C_(a + .5 * S(3 * t)) * q, y, S(a + .5 * S(3 * t)) * q - .05) for t, q, y in ((0, .92, .52), (.25, 1.16, .98), (.5, 1.16, 1.48), (.75, .92, 2.00), (1, .52, 2.36))]
        curve(b, pts, [.13, .10, .08, .08, .09], 'tendon', 6)
        if k % 2 == 0:
            petal(b, a + PI / 8, [(.86, .42), (1.22, .88), (1.26, 1.36), (1.06, 1.82)], .40, 'iron', .08, team=k % 4 == 0, tip=.2)
    for y, q in ((1.0, 1.17), (1.72, 1.10)):
        b.loft([_ring((0, -.05), q - .02, y - .05, 20), _ring((0, -.05), q + .045, y, 20), _ring((0, -.05), q - .02, y + .05, 20)], 'tendon', (False, False))
    b.add_bone('Throat', (0, 2.25, 0), (0, 3.6, .3), 'Bladder')
    b.use('Throat')
    p, d = V((0, 2.20, -.02)), V((0, 1, .20)).normalized()
    X, Y, Z = b.frame(d, (0, 0, 1))
    rg = lambda q, t: [p + d * t + (X * C_(w) + Y * S(w)) * q for w in (2 * PI * j / 12 for j in range(12))]
    b.loft([rg(.60, -.10), rg(.50, .22), rg(.34, .60), rg(.30, 1.05), rg(.40, 1.45), rg(.58, 1.70), rg(.54, 1.78), rg(.34, 1.56)], 'tendon', (False, False))
    b.loft([rg(.35, 1.57), rg(.08, 1.40)], 'spore', (False, True))
    for t, q in ((.40, .44), (.76, .35), (1.12, .35)):
        b.loft([rg(q - .03, t - .06), rg(q + .06, t), rg(q - .03, t + .06)], 'bone', (False, False))
    for j in range(7):
        o = X * C_(2 * PI * j / 7) + Y * S(2 * PI * j / 7)
        b.lame(p + d * 1.20 + o * .30, p + d * 1.98 + o * .72, .24, .08, .02, 'fungus', stripe=False, up=o)
    b.add_bone('Muzzle', p + d * 1.8, p + d * 2.2, 'Throat')
    b.use('Body')
    for a, q, r in ((.8, 1.75, .36), (2.4, 1.80, .30), (3.9, 1.78, .38), (5.4, 1.74, .28)):       # small ones, filling up
        c = (C_(a) * q, .62, S(a) * q)
        egg(b, c, r, 'spore', (C_(a) * .3, 1, S(a) * .3), 1.1, 10)
        for j in range(4):
            petal(b, 2 * PI * j / 4 + a, [(r * .70, .30), (r * 1.10, .62), (r * .80, .62 + r * .9)], r * .34, 'iron', .04, tip=.3, c=(c[0], c[2]))
        curve(b, [(c[0], .35, c[2]), (c[0] * .75, .30, c[2] * .75), (c[0] * .5, .55, c[2] * .5)], [.12, .12, .10], 'tendon', 6)
    B.finish()
    return B.ob, B.rig


def move_acidbladder(B):
    B.clip('idle', 70, lambda u: ({'Bladder': [('move', (0, .06 * S(2 * PI * u), 0)), ('x', .02 * S(2 * PI * u))], 'Throat': [('x', .04 * S(2 * PI * u + 1)), ('z', .04 * S(2 * PI * u))]}, {}), step=4)
    def spit(u):
        k, h = swing(u, .45, .56)
        return {'Bladder': [('move', (0, -.34 * k + .22 * h, 0))], 'Throat': [('move', (0, -.22 * k + .30 * h, 0)), ('x', .06 * h)]}, {}
    B.clip('fire', 26, spit)


def wormhole():
    """T2 missiles: a burrow. What leaves it goes under the ground, and comes out far away."""
    B, b = begin('Wormhole', 'CHB2108', (0, .5, 0))
    b.use('Body')
    mound(b, 1.75, .70, 47, 'flesh', 22, hole=.98, lumps=.07)
    roots(b, 12, 1.2, 2.5, .17, 48)
    b.loft([_ring((0, 0), .86, .36), _ring((0, 0), .55, .10), _ring((0, 0), .10, .06)], 'dark', (False, True))
    for k in range(10):         # teeth of iron around the hole
        a = 2 * PI * (k + .5) / 10
        u = V((C_(a), 0, S(a)))
        n = f'Tooth{k + 1}'
        b.add_bone(n, u * 1.12 + V((0, .60, 0)), u * .3 + V((0, 1.1, 0)), 'Body')
        b.use(n)
        b.lame(u * 1.14 + V((0, .60, 0)), u * .24 + V((0, 1.02, 0)), .40, .16, .02, up=(0, 1, 0), stripe=k % 5 == 0)
        b.spike(u * 1.16 + V((0, .62, 0)), u * 1.36 + V((0, 1.10, 0)), u * 1.10 + V((0, 1.50, 0)), .10, segs=3, n=5, up=u)
        b.use('Body')
        petal(b, a + PI / 10, [(1.12, .72), (1.46, .74), (1.76, .44), (1.98, .04)], .34, 'iron', .07, team=k % 5 == 2, tip=.4)
    b.add_bone('Worm', (0, .1, 0), (0, .9, 0), 'Body')
    b.use('Worm')
    pts = smooth([V((.40, -.55, .10)), V((.52, -.05, -.10)), V((.05, .26, -.46)), V((-.44, .34, -.05)), V((-.10, .44, .38)), V((.26, .58, .06)), V((.02, .74, -.06))], 3)
    vine(b, pts, [.26 - .006 * i for i in range(len(pts))], 'flesh', 9)
    for i in range(1, len(pts) - 1, 2):
        d = (pts[i + 1] - pts[i - 1]).normalized()
        x, y, _ = b.frame(d)
        r = .27 - .006 * i
        b.loft([[pts[i] + d * e + (x * C_(w) + y * S(w)) * r * k for w in (2 * PI * j / 9 for j in range(9))] for e, k in ((-.06, .9), (0, 1.12), (.06, .9))], 'iron', (False, False))
    b.gem(pts[-1] + V((0, .06, 0)), .17, 'slag', d=(0, 1, 0), long=.6)
    b.use('Body')
    for a, q, z in ((.6, 1.95, .32), (2.0, 2.0, .24), (3.6, 1.9, .36), (5.1, 2.0, .28)):
        shroom(b, (C_(a) * q, .40 + z * .4, S(a) * q), z, z * .85, (C_(a) * .4, 1, S(a) * .4), .5, 10)
    B.finish()
    return B.ob, B.rig


def move_wormhole(B):
    teeth = [n for n in B.info if n.startswith('Tooth')]
    def flat(q):
        m = {}
        for n in teeth:
            h = V(B.info[n][0]); u_ = V((h.x, 0, h.z)).normalized()
            m[n] = [('x', q * u_.z), ('z', -q * u_.x)]
        return m
    B.clip('idle', 80, lambda u: ({**flat(.10 + .06 * S(2 * PI * u)), 'Worm': [('y', .5 * S(2 * PI * u)), ('move', (0, .05 * S(4 * PI * u), 0))]}, {}), step=4)
    def launch(u):
        f = S(PI * min(1, u / .25) / 2) * (1 if u < .75 else max(0, 1 - (u - .75) / .25))
        dive = 0 if u < .22 else min(1, (u - .22) / .25)
        return {**flat(.10 + 1.0 * f), 'Worm': [('y', 5 * u), ('move', (0, .25 * S(PI * min(1, u / .22)) - 1.5 * dive, 0))]}, {}
    B.clip('fire', 44, launch, step=2)


def choker():
    """T2 against the air: puffballs on stalks. What flies through their dust goes on choking."""
    B, b = begin('Choker', 'CHB2204', (0, .6, 0))
    b.use('Body')
    mound(b, 1.40, .50, 49, 'flesh', 18, lumps=.09)
    roots(b, 11, .8, 2.1, .15, 50)
    for k in range(6):
        petal(b, 2 * PI * k / 6 + .3, [(.60, .30), (1.10, .62), (1.40, .52), (1.66, .10)], .36, 'iron', .07, team=k % 3 == 0, tip=.2)
    for k, (x, z, h, r) in enumerate(((0, .10, 2.05, .56), (.74, .34, 1.45, .43), (-.70, .46, 1.55, .45), (.46, -.62, 1.60, .44), (-.54, -.56, 1.36, .40))):
        n = f'Puff{k + 1}'
        p = V((x * .62, .40, z * .62))
        c = V((x * 1.25, h, z * 1.25))
        b.add_bone(n, p, c, 'Body')
        b.use(n)
        curve(b, [p, p.lerp(c, .5) + V((x * .10, .05, z * .10)), c - V((0, r * .8, 0))], [.17, .13, .15], 'fungus', 8)
        rg = lambda q, y: [(c.x + C_(w) * r * q, c.y + r * y, c.z + S(w) * r * q) for w in (2 * PI * j / 14 for j in range(14))]
        b.loft([rg(.30, -.92), rg(.76, -.66), rg(1.0, -.10), rg(.94, .42), rg(.66, .78), rg(.40, .94), rg(.46, 1.10), rg(.34, 1.12), rg(.26, .90)], 'fungus', (True, False))
        b.loft([rg(.28, .92), rg(.05, .80)], 'spore', (False, True))
        for j in range(9):
            w = 2 * PI * j / 9 + k
            y = .30 * S(j * 2.3)
            o = V((C_(w), y, S(w))).normalized()
            egg(b, c + o * r * .95, r * .13, 'spore' if j % 3 else 'team', o, .6, 6)
        for j in range(5):
            w = 2 * PI * j / 5
            b.spike((c.x + C_(w) * r * .42, c.y + r * 1.0, c.z + S(w) * r * .42), (c.x + C_(w) * r * .80, c.y + r * 1.32, c.z + S(w) * r * .80), (c.x + C_(w) * r * .62, c.y + r * 1.66, c.z + S(w) * r * .62), r * .10, segs=2, n=4)
        b.add_bone(f'Muzzle{k + 1}', c + V((0, r * 1.1, 0)), c + V((0, r * 1.5, 0)), n)
    B.finish()
    return B.ob, B.rig


def move_choker(B):
    B.clip('idle', 80, lambda u: ({f'Puff{k}': [('x', .05 * S(2 * PI * u + k)), ('z', .05 * S(2 * PI * u + 2 * k))] for k in range(1, 6)}, {}), step=4)


def mistcap():
    """T2, hides the base: bells that never stop letting mist out."""
    B, b = begin('Mistcap', 'CHB4203', (0, .6, 0))
    b.use('Body')
    mound(b, 1.7, .48, 51, 'flesh', 20, lumps=.10)
    roots(b, 13, 1.0, 2.8, .18, 52)
    for k in range(5):
        petal(b, 2 * PI * k / 5 + .9, [(.80, .28), (1.36, .58), (1.72, .46), (1.98, .08)], .44, 'iron', .07, team=k % 2 == 0, tip=.2)
    def bell(at, r, name):
        at = V(at)
        b.add_bone(name, at, at - V((0, r, 0)), 'Body')
        b.use(name)
        rg = lambda q, y: [(at.x + C_(w) * r * q * (1 + .05 * S(6 * w)), at.y + r * y, at.z + S(w) * r * q * (1 + .05 * S(6 * w))) for w in (2 * PI * j / 18 for j in range(18))]
        b.loft([rg(.06, .32), rg(.34, .26), rg(.66, .04), rg(.86, -.36), rg(1.0, -.86), rg(1.12, -1.08), rg(1.02, -1.06), rg(.84, -.80), rg(.60, -.30)], 'fungus', (True, False))
        b.loft([rg(.62, -.32), rg(.20, -.10)], 'spore', (False, True))
        for j in range(9):
            w = 2 * PI * j / 9
            bead(b, [(at.x + C_(w) * r * .80, at.y - r * .85, at.z + S(w) * r * .80), (at.x + C_(w) * r * .84, at.y - r * 1.25, at.z + S(w) * r * .84), (at.x + C_(w) * r * .74, at.y - r * (1.55 + .2 * (j % 3)), at.z + S(w) * r * .74)], .022, (.5, 1), 'fungus')
        for j in range(4):
            w = 2 * PI * j / 4 + r
            egg(b, (at.x + C_(w) * r * .62, at.y + r * .08, at.z + S(w) * r * .62), r * .12, 'team' if j % 2 == 0 else 'spore', (C_(w), .8, S(w)), .5, 7)
        b.use('Body')
    for k, (a, h, q, r) in enumerate(((.4, 3.55, 1.15, .92), (2.5, 2.85, 1.25, .76), (4.5, 3.15, 1.20, .82))):
        u = V((C_(a), 0, S(a)))
        t = u * q + V((0, h - .30, 0))
        curve(b, [u * .20 + V((0, .30, 0)), u * .05 + V((0, h * .52, 0)), u * q * .45 + V((0, h + .12, 0)), t + V((0, .52, 0)), t + V((0, .22, 0))], [.30, .22, .16, .11, .08], 'fungus', 9)
        bell(t, r, f'Bell{k + 1}')
    for a, q, z in ((1.4, 1.5, .34), (3.5, 1.6, .28), (5.7, 1.55, .36), (.9, 1.9, .22)):
        shroom(b, (C_(a) * q, .45 + z * .5, S(a) * q), z, z * .9, (C_(a) * .3, 1, S(a) * .3), .5, 10)
    b.add_bone('Grove', (0, 2.6, 0), (0, 3.4, 0), 'Body')
    B.finish()
    return B.ob, B.rig


def move_mistcap(B):
    B.clip('idle', 100, lambda u: ({f'Bell{k}': [('x', .11 * S(2 * PI * u + 2 * k)), ('z', .11 * S(2 * PI * u + 1 + 2 * k))] for k in (1, 2, 3)}, {}), step=4)


def greatlistener():
    """The radar, grown: a great ear and two more, that hear whoever shoots."""
    B, b = begin('GreatListener', 'CHB3201', (0, .8, 0))
    b.use('Body')
    mound(b, 1.05, .36, 53, 'flesh', 16)
    roots(b, 10, .7, 1.8, .13, 54)
    stalk(b, [(0, .15, -.10), (0, 1.05, -.40), (0, 2.05, -.42), (0, 2.95, -.02)], .27)
    def ear(c, d, k, name, n=18):
        c, d = V(c), V(d).normalized()
        x, y, z = b.frame(d)
        b.add_bone(name, c - d * .4 * k, c + d * .6 * k, 'Body')
        b.use(name)
        ring = lambda q, t: [c + x * C_(w) * q * k * (1 + .06 * S(3 * w)) + y * S(w) * q * k * (1.12 + .05 * C_(4 * w)) + d * t * k for w in (2 * PI * j / n for j in range(n))]
        b.loft([ring(.16, -.34), ring(.62, -.10), ring(1.06, .38), ring(1.10, .44), ring(.98, .38), ring(.56, .0), ring(.16, -.14)], 'fungus', (True, False))
        b.loft([ring(.17, -.13), ring(.05, -.10)], 'spore', (False, True))
        for j in range(n - 3):
            w = 2 * PI * j / (n - 3)
            o = x * C_(w) + y * S(w) * 1.12
            b.spike(c + (o * .16 - d * .10) * k, c + (o * .56 + d * .05) * k, c + (o * .98 + d * .42) * k, .035 * k, 'spore' if j % 3 == 0 else 'fungus', segs=4, n=4, up=d)
        b.spike(c, c + d * .5 * k, c + d * 1.0 * k, .06 * k, segs=3, n=5)
        egg(b, c + d * 1.03 * k, .11 * k, 'spore', d, 1.1, 8)
        for j in range(5):
            w = 2 * PI * j / 5 + PI / 2
            o = x * C_(w) + y * S(w) * 1.12
            b.lame(c + (o * .18 - d * .32) * k, c + (o * 1.02 + d * .34) * k, .17 * k, .07 * k, .03, up=o - d, stripe=j == 0)
        b.use('Body')
    ear((0, 3.42, .16), (0, .55, .83), 1.30, 'Dish')
    for s, n in ((1, 'EarL'), (-1, 'EarR')):
        curve(b, [(0, 1.35, -.40), (s * .55, 1.70, -.55), (s * 1.02, 1.62, -.40)], [.17, .13, .11], 'tendon', 7)
        ear((s * 1.22, 1.72, -.26), (s * .95, .35, .25), .60, n, 13)
    for _ in both(b):
        curve(b, [(.9, 4.3, .5), (1.4, 5.1, .2), (1.9, 5.5, -.4)], [.035, .024, .012], 'tendon', 4)
        egg(b, (1.9, 5.5, -.4), .065, 'spore', (0, 1, 0), 1.2, 6)
    B.finish()
    return B.ob, B.rig


def allseer():
    """T3, the omni: an eye that does not close."""
    B, b = begin('AllSeer', 'CHB3104', (0, 1, 0))
    b.use('Body')
    mound(b, 1.55, .55, 55, 'flesh', 20)
    roots(b, 14, 1.0, 2.6, .18, 56)
    for k in range(5):          # ribs that hold it up
        a = 2 * PI * k / 5 + .3
        u = V((C_(a), 0, S(a)))
        b.spike(u * 1.15 + V((0, .35, 0)), u * 1.30 + V((0, 2.6, 0)), u * .95 + V((0, 4.55, 0)), .22, segs=8, n=7, up=u)
        b.lame(u * 1.18 + V((0, .5, 0)), u * 1.26 + V((0, 2.4, 0)), .34, .20, .10, up=u, stripe=k % 2 == 0)
        curve(b, [u * 1.16 + V((0, 2.4, 0)), u * .75 + V((0, 2.9, 0)), u * .50 + V((0, 3.25, 0))], [.05, .07, .06], 'tendon', 5)
    curve(b, [(0, .3, 0), (.10, 1.3, 0), (-.06, 2.2, 0), (0, 2.95, 0)], [.60, .42, .36, .40], 'tendon', 11)
    for k in range(4):
        a = PI / 2 * k
        curve(b, [(C_(a + 2 * t) * (.66 - .24 * t), .5 + 2.3 * t, S(a + 2 * t) * (.66 - .24 * t)) for t in (0, .25, .5, .75, 1)], [.12, .10, .08, .07, .05], 'flesh', 5)
    b.add_bone('Eye', (0, 3.75, 0), (0, 3.75, 1), 'Body')
    b.use('Eye')
    c = V((0, 3.80, 0))
    egg(b, c, 1.0, 'bone', (0, 0, 1), 1.0, 20)
    b.loft([[c + V((C_(w) * q, S(w) * q, z)) for w in (2 * PI * j / 18 for j in range(18))] for q, z in ((.72, .74), (.60, .90), (.30, 1.02), (.06, 1.05))], 'crystal', (False, True))
    b.loft([[c + V((C_(w) * q * .42, S(w) * q, z)) for w in (2 * PI * j / 10 for j in range(10))] for q, z in ((.46, .985), (.36, 1.08), (.05, 1.12))], 'dark', (False, True))
    for s, q in ((1, 1), (-1, .8)):                # the lids
        for i in range(3):
            z0 = .84 - .52 * i
            b.loft([[c + V((C_(w) * 1.08 * r, S(w) * 1.08 * r * s, z)) for w in (PI * j / 12 for j in range(13))] for r, z in ((math.sqrt(max(.05, 1 - (z0 + .04) ** 2)) * (1.0), z0 + .04), (math.sqrt(max(.05, 1 - (z0 - .22) ** 2)) * 1.05, z0 - .22), (math.sqrt(max(.05, 1 - (z0 - .54) ** 2)) * 1.0, z0 - .54))], 'iron' if i % 2 == 0 else 'tendon', (False, False), closed=False)
    b.lame(c + V((0, .62, .92)), c + V((0, 1.10, .05)), .22, .10, .05, up=(0, 1, .6), stripe=True)
    for j in range(9):
        w = PI * (j + .5) / 9
        b.spike(c + V((C_(w) * .84, S(w) * .84, .72)), c + V((C_(w) * 1.24, S(w) * 1.24, 1.0)), c + V((C_(w) * 1.45, S(w) * 1.50, .80)), .055, segs=3, n=4)
    b.use('Body')
    for k, (a, h, l) in enumerate(((.9, 2.0, 1.5), (2.3, 2.7, 1.4), (3.9, 1.7, 1.6), (5.4, 2.5, 1.5))):       # and the small ones
        u = V((C_(a), 0, S(a)))
        e = u * l + V((0, h + .55, 0))
        curve(b, [u * .35 + V((0, h - .6, 0)), u * l * .7 + V((0, h - .3, 0)), e], [.10, .07, .05], 'tendon', 6)
        egg(b, e, .24, 'bone', u, 1.0, 10)
        b.gem(e + u * .20, .14, 'crystal', d=u, long=.5)
        b.lame(e + V((0, .20, 0)) + u * .16, e + V((0, .16, 0)) - u * .20, .20, .08, .02, stripe=False)
    B.finish()
    return B.ob, B.rig


def move_allseer(B):
    B.clip('idle', 160, lambda u: ({'Eye': [('y', 2 * PI * u), ('x', .14 * S(4 * PI * u))]}, {}), step=4)


def rumen(stage=1):
    """The mass fabricator: a stomach. It turns fire into mass, and what is left of a battle too."""
    B, b = begin('Rumen' + ('' if stage == 1 else '3'), 'CHB1104' if stage == 1 else 'CHB1303', (0, .6, 0))
    b.use('Body')
    k = 1.0 if stage == 1 else 1.95
    mound(b, 1.05 * k, .30 * k, 57 + stage, 'flesh', 14 + 6 * stage)
    roots(b, 7 + 4 * stage, .7 * k, 1.5 * k, .12 * k ** .6, 59)
    spots = ((0, -.05, .70),) if stage == 1 else ((0, .0, .98), (1.62, .62, .70), (-1.55, .80, .74), (.55, -1.70, .72), (-1.10, -1.35, .60), (1.72, -.98, .56))
    for i, (x, z, r) in enumerate(spots):
        n = f'Gut{i + 1}'
        c = V((x, .28 * k ** .5 + r * .95, z))
        b.add_bone(n, (x, .2, z), (x, 1.2, z), 'Body')
        b.use(n)
        rg = lambda q, y: [(c.x + C_(w) * r * q * (1 + .05 * S(3 * w + i)), c.y + r * y, c.z + S(w) * r * q * (1 + .05 * S(3 * w + i))) for w in (2 * PI * j / 16 for j in range(16))]
        b.loft([rg(.50, -1.0), rg(.98, -.55), rg(1.14, .05), rg(1.02, .55), rg(.70, .92), rg(.52, 1.02), rg(.58, 1.16), rg(.46, 1.18), rg(.40, .98)], 'flesh', (True, False))
        b.loft([rg(.42, 1.0), rg(.06, .92)], 'ore', (False, True))
        for j in range(6 if r > .6 else 5):        # folds with the ore showing between them
            a = 2 * PI * j / (6 if r > .6 else 5) + i
            curve(b, [(c.x + C_(a) * r * q, c.y + r * y, c.z + S(a) * r * q) for q, y in ((.86, -.72), (1.16, -.10), (1.08, .48), (.62, .98))], [.10 * r, .13 * r, .11 * r, .06 * r], 'iron' if j % 2 else 'tendon', 6)
            w = a + PI / (6 if r > .6 else 5)
            egg(b, (c.x + C_(w) * r * 1.06, c.y - .02, c.z + S(w) * r * 1.06), r * .20, 'ore', (C_(w), 0, S(w)), 1.0, 7)
        for j in range(7):
            a = 2 * PI * j / 7
            b.spike((c.x + C_(a) * r * .54, c.y + r * 1.10, c.z + S(a) * r * .54), (c.x + C_(a) * r * .78, c.y + r * 1.45, c.z + S(a) * r * .78), (c.x + C_(a) * r * .38, c.y + r * 1.62, c.z + S(a) * r * .38), r * .085, segs=3, n=4, up=(C_(a), 0, S(a)))
        b.use('Body')
        if i:
            curve(b, [(c.x * .95, .6, c.z * .95), (c.x * .72, 1.05, c.z * .72), (c.x * .45, .85, c.z * .45)], [.20, .22, .18], 'flesh', 8)
    for j in range(5 if stage == 1 else 9):
        a = 2 * PI * j / (5 if stage == 1 else 9) + .3
        petal(b, a, [(.62 * k, .16 * k), (.98 * k, .46 * k ** .7), (1.12 * k, .44 * k ** .7), (1.30 * k, .06)], .28 * k ** .7, 'iron', .06, team=j % 3 == 0, tip=.25)
    if stage == 3:
        for j in range(6):
            a = 2 * PI * j / 6 + .1
            u = V((C_(a), 0, S(a)))
            b.spike(u * 2.35 + V((0, .10, 0)), u * 3.0 + V((0, 1.9, 0)), u * 1.9 + V((0, 3.1, 0)), .20, segs=6, n=6, up=u)
    B.finish()
    return B.ob, B.rig


def move_rumen(B):
    n = len([k for k in B.info if k.startswith('Gut')])
    B.clip('idle', 72, lambda u: ({f'Gut{k}': [('move', (0, .06 * S(2 * PI * u + 1.7 * k), 0)), ('y', .10 * S(2 * PI * u + k)), ('z', .03 * S(4 * PI * u + k))] for k in range(1, n + 1)}, {}), step=4)


def tender():
    """T2, the station: three arms that come out of the ground and help whatever is near."""
    B, b = begin('Tender', 'CHB0104', (0, .5, 0))
    b.use('Body')
    mound(b, 1.40, .50, 61, 'flesh', 18, hole=.55, lumps=.08)
    roots(b, 11, .9, 2.1, .15, 62)
    b.loft([_ring((0, 0), .48, .34, 12), _ring((0, 0), .06, .40, 12)], 'spore', (False, True))
    for k in range(7):
        petal(b, 2 * PI * k / 7, [(.62, .46), (1.06, .62), (1.38, .44), (1.60, .06)], .34, 'iron', .07, team=k % 3 == 0, tip=.25)
    for k in range(3):
        a = 2 * PI * k / 3 + FRONT
        u, t = V((C_(a), 0, S(a))), V((-S(a), 0, C_(a)))
        h = (3.0, 2.5, 2.7)[k]
        P0 = [u * .38 + V((0, .30, 0)), u * .85 + t * .10 + V((0, h * .45, 0)), u * .75 + t * .15 + V((0, h * .85, 0)), u * 1.25 + V((0, h, 0)), u * 1.75 - t * .05 + V((0, h * .80, 0))]
        n1, n2 = f'Arm{k + 1}', f'Palm{k + 1}'
        b.add_bone(n1, P0[0], P0[2], 'Body')
        b.add_bone(n2, P0[2], P0[4], n1)
        q = smooth(P0, 3)
        b.use(n1)
        vine(b, q[:8], [.24 - .012 * i for i in range(8)], 'tendon', 8)
        for i in (0, 1):
            b.lame(P0[i], P0[i + 1], .26, .20, .09, up=u, stripe=i == 1)
        b.use(n2)
        vine(b, q[6:], [.17 - .010 * i for i in range(len(q) - 6)], 'tendon', 8)
        b.joint(P0[4], .15, 'bone')
        d = (P0[4] - P0[3]).normalized()
        x, y, _ = b.frame(d)
        for j in range(4):
            w = 2 * PI * j / 4 + .4
            o = x * C_(w) + y * S(w)
            b.spike(P0[4], P0[4] + d * .26 + o * .30, P0[4] + d * .66 + o * .10, .065, segs=4, n=5)
        egg(b, P0[4] + d * .22, .12, 'spore', d, 1.1, 8)
        b.add_bone(f'Tip{k + 1}', P0[4] + d * .4, P0[4] + d * .8, n2)
    b.use('Body')
    for a, z in ((.5, .30), (2.7, .36), (4.6, .26)):
        shroom(b, (C_(a) * 1.5, .52, S(a) * 1.5), z, z * .8, (C_(a) * .4, 1, S(a) * .4), .5, 9)
    B.finish()
    return B.ob, B.rig


def move_tender(B):
    def sway(q, w):
        return lambda u: ({**{f'Arm{k}': [('x', q * S(w * 2 * PI * u + 2.1 * k)), ('z', q * S(w * 2 * PI * u + 1 + 2.1 * k))] for k in (1, 2, 3)}, **{f'Palm{k}': [('x', 1.8 * q * S(w * 2 * PI * u - .8 + 2.1 * k)), ('y', 2 * q * S(w * 2 * PI * u + 2.1 * k))] for k in (1, 2, 3)}}, {})
    B.clip('idle', 90, sway(.08, 1), step=4)
    B.clip('build', 60, sway(.17, 2), step=3)


def gullet():
    """T3 point defence: a throat in the ground. Its tongues go for whatever comes near and bring it in."""
    B, b = begin('Gullet', 'CHB2306', (0, .8, 0))
    b.use('Body')
    mound(b, 2.10, .95, 63, 'flesh', 26, hole=1.32, lumps=.06)
    roots(b, 15, 1.5, 3.3, .22, 64)
    b.loft([_ring((0, 0), 1.14, .55, 18), _ring((0, 0), .75, .20, 18), _ring((0, 0), .10, .14, 18)], 'slag', (False, True))
    b.add_bone('Mouth', (0, .5, 0), (0, 1.5, 0), 'Body')
    for row, (n, q, y, l) in enumerate(((12, 1.36, .95, .95), (9, 1.05, .72, .60))):
        for k in range(n):
            a = 2 * PI * (k + .5 * row) / n
            u = V((C_(a), 0, S(a)))
            if row == 0:
                nm = f'Fang{k + 1}'
                b.add_bone(nm, u * q + V((0, y, 0)), u * q * .8 + V((0, y + l, 0)), 'Body')
                b.use(nm)
            b.spike(u * q + V((0, y - .10, 0)), u * q * 1.18 + V((0, y + l * .8, 0)), u * q * .52 + V((0, y + l, 0)), .15 - .04 * row, segs=5, n=6, up=u)
            b.use('Body')
    for k in range(8):
        a = 2 * PI * k / 8 + .2
        petal(b, a, [(1.42, .92), (1.86, 1.02), (2.20, .60), (2.42, .04)], .56, 'iron', .10, team=k % 4 == 0, tip=.45)
    for k in range(4):          # the tongues: when it does not hunt they hang around
        a = PI / 2 * k + PI / 4
        u, t = V((C_(a), 0, S(a))), V((-S(a), 0, C_(a)))
        P0 = [u * .70 + V((0, .40, 0)), u * 1.05 + t * .15 + V((0, 1.7, 0)), u * 1.55 + t * .30 + V((0, 2.75, 0)), u * 2.30 + t * .10 + V((0, 2.95, 0)), u * 2.85 - t * .10 + V((0, 2.35, 0))]
        n1, n2 = f'Tongue{k + 1}', f'Claw{k + 1}'
        b.add_bone(n1, P0[0], P0[2], 'Body')
        b.add_bone(n2, P0[2], P0[4], n1)
        q = smooth(P0, 3)
        b.use(n1)
        vine(b, q[:8], [.27 - .014 * i for i in range(8)], 'flesh', 9)
        b.use(n2)
        vine(b, q[6:], [.18 - .010 * i for i in range(len(q) - 6)], 'flesh', 9)
        d = (P0[4] - P0[3]).normalized()
        x, y, _ = b.frame(d)
        b.joint(P0[4], .19, 'tendon')
        for j in range(4):
            w = 2 * PI * j / 4 + .4
            o = x * C_(w) + y * S(w)
            b.spike(P0[4], P0[4] + d * .30 + o * .50, P0[4] + d * .95 + o * .08, .10, segs=5, n=5)
        for i in range(2, 11, 2):
            b.use(n1 if i < 7 else n2)
            b.gem(q[i] - (u if i < 7 else V((0, 1, 0))) * .17, .055, 'slag', d=-u, long=.5)
    b.use('Body')
    for k, a in enumerate((PI / 2, PI * 7 / 6, PI * 11 / 6)):          # horns that spit
        u = V((C_(a), 0, S(a)))
        p = u * 1.70 + V((0, .85, 0))
        d = V((u.x * .35, 1, u.z * .35)).normalized()
        x, y, _ = b.frame(d, (0, 0, 1))
        rg = lambda q, t: [p + d * t + (x * C_(w) + y * S(w)) * q for w in (2 * PI * j / 9 for j in range(9))]
        b.loft([rg(.34, -.2), rg(.27, .40), rg(.19, .95), rg(.23, 1.30), rg(.15, 1.33), rg(.12, 1.15)], 'iron', (False, False))
        b.loft([rg(.13, 1.16), rg(.03, 1.10)], 'spore', (False, True))
        b.loft([rg(.25, .58), rg(.29, .66), rg(.22, .74)], 'team', (False, False))
        b.add_bone(f'Muzzle{k + 1}', p + d * 1.35, p + d * 1.7, 'Body')
    B.finish()
    return B.ob, B.rig


def move_gullet(B):
    fangs = [n for n in B.info if n.startswith('Fang')]
    def ring(q):
        m = {}
        for n in fangs:
            h = V(B.info[n][0]); u_ = V((h.x, 0, h.z)).normalized()
            m[n] = [('x', q * u_.z), ('z', -q * u_.x)]
        return m
    def sway(q, w, u):
        return {**{f'Tongue{k}': [('x', q * S(w * 2 * PI * u + 1.6 * k)), ('z', q * S(w * 2 * PI * u + 1 + 1.6 * k))] for k in (1, 2, 3, 4)}, **{f'Claw{k}': [('x', 1.7 * q * S(w * 2 * PI * u - .8 + 1.6 * k)), ('y', 1.7 * q * S(w * 2 * PI * u + 1.6 * k))] for k in (1, 2, 3, 4)}}
    B.clip('idle', 90, lambda u: ({**sway(.09, 1, u), **ring(.05 + .05 * S(2 * PI * u))}, {}), step=4)
    B.clip('chew', 24, lambda u: ({**sway(.05, 1, u), **ring(-.10 - .38 * S(PI * u) + .5 * (1 if u < .02 else 0) * 0)}, {}))


def leechtree():
    """T3 against the air: a tree that throws leeches. They hold on to the plane until it falls."""
    B, b = begin('LeechTree', 'CHB2304', (0, .8, 0))
    b.use('Body')
    mound(b, 1.45, .50, 65, 'flesh', 18)
    roots(b, 12, .9, 2.3, .17, 66)
    curve(b, [(0, .2, 0), (.10, 1.1, -.06), (-.05, 2.0, .04), (0, 2.7, 0)], [.62, .44, .38, .46], 'tendon', 12)
    for k in range(5):
        a = 2 * PI * k / 5
        b.lame((C_(a) * .50, .35, S(a) * .50), (C_(a) * .40, 1.9, S(a) * .40), .38, .20, .08, up=(C_(a), 0, S(a)), stripe=k % 2 == 0)
        petal(b, a + .6, [(.70, .30), (1.20, .60), (1.50, .48), (1.75, .08)], .38, 'iron', .07, tip=.2)
    for k in range(6):          # branches, each with a tube full of leeches
        a = 2 * PI * k / 6 + .26
        u = V((C_(a), 0, S(a)))
        h = 3.35 + .45 * (k % 2)
        p = u * 1.12 + V((0, h, 0))
        n = f'Branch{k + 1}'
        b.add_bone(n, u * .2 + V((0, 2.4, 0)), p, 'Body')
        b.use(n)
        curve(b, [u * .20 + V((0, 2.40, 0)), u * .72 + V((0, 2.62, 0)), u * 1.08 + V((0, h - .72, 0))], [.24, .17, .15], 'tendon', 8)
        d = (u * .30 + V((0, 1, 0))).normalized()
        x, y, _ = b.frame(d, (0, 0, 1))
        rg = lambda q, t: [p + d * t + (x * C_(w) + y * S(w)) * q for w in (2 * PI * j / 10 for j in range(10))]
        b.loft([rg(.10, -.80), rg(.29, -.60), rg(.36, -.10), rg(.30, .36), rg(.37, .52), rg(.32, .56), rg(.25, .40)], 'iron' if k % 2 else 'fungus', (True, False))
        b.loft([rg(.26, .42), rg(.05, .34)], 'slag', (False, True))
        b.loft([rg(.36, -.16), rg(.41, -.06), rg(.35, .05)], 'team' if k % 3 == 0 else 'bone', (False, False))
        for j in range(3):      # they look out
            w = 2 * PI * j / 3 + k
            o = x * C_(w) + y * S(w)
            curve(b, [p + d * .36 + o * .12, p + d * .74 + o * .20, p + d * .98 + o * .36], [.075, .065, .03], 'flesh', 6)
            b.gem(p + d * 1.0 + o * .37, .040, 'slag', d=d + o * .5, long=.6)
        b.add_bone(f'Muzzle{k + 1}', p + d * .7, p + d * 1.1, n)
        b.use('Body')
    egg(b, (0, 3.15, 0), .52, 'slag', (0, 1, 0), 1.1, 12)
    for k in range(6):
        petal(b, 2 * PI * k / 6, [(.36, 2.62), (.62, 2.95), (.58, 3.42), (.30, 3.86)], .22, 'iron', .06, team=k % 2 == 0, tip=.2)
    B.finish()
    return B.ob, B.rig


def move_leechtree(B):
    B.clip('idle', 90, lambda u: ({f'Branch{k}': [('x', .05 * S(2 * PI * u + k)), ('z', .05 * S(2 * PI * u + 2 * k))] for k in range(1, 7)}, {}), step=4)


def greatcanopy():
    """T3 shield: the Spore Canopy, grown into a grove."""
    B, b = begin('GreatCanopy', 'CHB4301', (0, 1, 0))
    b.use('Body')
    mound(b, 2.2, .70, 67, 'flesh', 24, lumps=.09)
    roots(b, 18, 1.4, 3.7, .26, 68)
    def cap(c, r, t=1.0, n=24, warts=8):
        c = V(c)
        ring = lambda q, y: [c + V((C_(w) * q * r * (1 + .03 * S(5 * w)), y * r * t, S(w) * q * r * (1 + .03 * S(5 * w)))) for w in (2 * PI * j / n for j in range(n))]
        b.loft([ring(.16, .06), ring(.55, .00), ring(.95, -.03)], 'spore', (False, False))
        b.loft([ring(.95, -.03), ring(1.0, .03), ring(.97, .14), ring(.80, .31), ring(.50, .45), ring(.20, .51), ring(.04, .52)], 'fungus', (False, True))
        for j in range(warts):
            w = 2 * PI * j / warts + r
            q = .52 + .2 * (j % 2)
            egg(b, c + V((C_(w) * r * q, r * t * (.50 - .26 * q * q), S(w) * r * q)), .11 * r, 'team' if j % 2 == 0 else 'spore', (C_(w) * .5, 1, S(w) * .5), .5, 7)
    curve(b, [(0, .2, 0), (.14, 1.8, -.05), (-.08, 3.6, .05), (0, 5.4, 0)], [.86, .60, .48, .52], 'fungus', 13)
    for k in range(7):
        a = 2 * PI * k / 7
        curve(b, [(C_(a + 1.8 * t) * (1.25 - .75 * t), .2 + 4.8 * t, S(a + 1.8 * t) * (1.25 - .75 * t)) for t in (0, .2, .4, .6, .8, 1)], [.17, .14, .12, .10, .08, .06], 'tendon', 5)
    b.add_bone('Cap', (0, 4.8, 0), (0, 6, 0), 'Body')
    b.use('Cap')
    cap((0, 5.30, 0), 3.0)
    cap((0, 6.75, 0), 1.75, 1.05, 20, 6)
    cap((0, 7.75, 0), .85, 1.2, 14, 4)
    curve(b, [(0, 6.2, 0), (0, 7.0, 0), (0, 7.9, 0)], [.42, .32, .22], 'fungus', 10)
    for j in range(26):
        w = 2 * PI * j / 26
        q = 2.78 + .08 * S(3 * j)
        l = 1.2 + 1.0 * abs(S(j * 1.7))
        bead(b, [(C_(w) * q, 5.22, S(w) * q), (C_(w) * q * 1.03, 5.22 - l * .5, S(w) * q * 1.03), (C_(w) * q, 5.22 - l, S(w) * q)], .026, (.5, 1), 'fungus')
    b.use('Body')
    for k, (a, h, q, r) in enumerate(((.5, 3.3, 2.0, 1.15), (2.0, 2.6, 2.15, 1.0), (3.7, 3.6, 1.9, 1.10), (5.2, 2.4, 2.2, .95))):
        u = V((C_(a), 0, S(a)))
        n = f'Cap{k + 1}'
        b.add_bone(n, u * q * .5 + V((0, h * .6, 0)), u * q + V((0, h, 0)), 'Body')
        curve(b, [u * .5 + V((0, .5, 0)), u * q * .8 + V((0, h * .55, 0)), u * q + V((0, h, 0))], [.27, .20, .20], 'fungus', 9)
        b.use(n)
        cap(u * q + V((0, h - .05, 0)), r, 1.1, 16, 5)
        b.use('Body')
    for k in range(8):          # it has ribs now
        a = 2 * PI * k / 8 + .2
        u = V((C_(a), 0, S(a)))
        b.spike(u * 1.95 + V((0, .3, 0)), u * 2.9 + V((0, 1.5, 0)), u * 2.45 + V((0, 2.6 + .3 * (k % 2), 0)), .19, segs=5, n=6, up=u)
        petal(b, a + .4, [(1.45, .52), (2.05, .82), (2.42, .60), (2.72, .06)], .50, 'iron', .09, team=k % 4 == 0, tip=.3)
    B.finish()
    return B.ob, B.rig


def move_greatcanopy(B):
    B.clip('idle', 110, lambda u: ({'Cap': [('move', (0, .14 * S(2 * PI * u), 0)), ('x', .03 * S(2 * PI * u + 1)), ('z', .03 * S(2 * PI * u))], **{f'Cap{k}': [('x', .05 * S(2 * PI * u + k)), ('z', .05 * S(2 * PI * u + 2 * k))] for k in (1, 2, 3, 4)}}, {}), step=4)


def slinger():
    """T3 against nuclear missiles: a sling that throws a beast at the missile."""
    B, b = begin('Slinger', 'CHB4302', (0, .8, 0))
    b.use('Body')
    mound(b, 1.70, .55, 71, 'flesh', 20)
    roots(b, 13, 1.1, 2.7, .19, 72)
    for k in range(7):
        petal(b, 2 * PI * k / 7 + .2, [(.90, .30), (1.42, .66), (1.72, .54), (2.00, .08)], .46, 'iron', .08, team=k % 3 == 0, tip=.25)
    for s, n in ((1, 'L'), (-1, 'R')):       # the fork
        b.side = s
        b.add_bone('Horn_' + n, (.50, .6, 0), (1.35, 3.4, .1), 'Body')
        b.use('Horn_' + n)
        b.spike((.42, .35, -.05), (1.75, 2.0, -.35), (1.30, 4.25, .30), .36, segs=9, n=8, up=(1, 0, 0))
        for t in (.22, .40, .58):
            p = V((.42, .35, -.05)).lerp(V((1.75, 2.0, -.35)), t).lerp(V((1.75, 2.0, -.35)).lerp(V((1.30, 4.25, .30)), t), t)
            b.lame(p - V((.05, .40, 0)), p + V((.10, .42, .02)), .30, .17, .24, up=(1, .1, 0), stripe=t == .40)
        b.spike((1.40, 2.9, 0), (1.85, 3.1, .05), (2.0, 3.6, .1), .10, segs=3, n=5)
        egg(b, (1.32, 3.72, .16), .16, 'spore', (0, 1, 0), 1.1, 8)
    b.side = 1
    # the sling and what it holds
    b.add_bone('Sling', (0, 3.7, .15), (0, 2.2, -.9), 'Body')
    b.use('Sling')
    for _ in both(b):
        for dy in (0, .13):
            curve(b, [(1.30, 3.72 - dy, .16), (.85, 2.75 - dy, -.55), (.36, 2.05 - dy, -1.05)], [.075, .060, .055], 'tendon', 6)
    c = V((0, 1.98, -1.12))
    b.loft([[c + V((C_(w) * q, S(w) * q * .75, z)) for w in (2 * PI * j / 12 for j in range(12))] for q, z in ((.12, -.34), (.40, -.22), (.52, .02), (.46, .06), (.30, -.12))], 'flesh', (True, True))
    b.add_bone('Biter', c + V((0, .05, .1)), c + V((0, .05, .9)), 'Sling')
    b.use('Biter')
    biter_body(b, c + V((0, .10, .28)), .62)
    b.add_bone('Muzzle', (0, 3.9, .2), (0, 4.4, .3), 'Body')
    b.use('Body')
    for k, (a, q) in enumerate(((.9, 1.75), (2.2, 1.80), (3.9, 1.78), (5.3, 1.74))):       # the next ones, asleep
        p = V((C_(a) * q, .62, S(a) * q))
        egg(b, p, .34, 'slag', (C_(a) * .3, 1, S(a) * .3), 1.15, 10)
        for j in range(5):
            petal(b, 2 * PI * j / 5 + a, [(.22, .28), (.38, .58), (.34, .94), (.12, 1.12)], .15, 'iron' if j % 2 else 'fungus', .04, tip=.3, c=(p.x, p.z))
    B.finish()
    return B.ob, B.rig


def biter_body(b, c, k):
    """The beast the Slinger throws: all jaws, with fins to steer."""
    c = V(c)
    o = lambda x, y, z: c + V((x, y, z)) * k
    b.loft([[o(C_(w) * r, S(w) * r * .9, z) for w in (2 * PI * j / 9 for j in range(9))] for r, z in ((.06, -1.15), (.24, -.70), (.40, -.15), (.44, .25), (.34, .55), (.22, .62))], 'flesh')
    for z, r in ((-.42, .36), (.02, .46), (.36, .44)):
        b.loft([[o(C_(w) * q, S(w) * q * .9, z + e) for w in (2 * PI * j / 9 for j in range(9))] for q, e in ((r * .92, -.12), (r * 1.06, 0), (r * .95, .12))], 'iron', (False, False))
    b.gem(o(0, 0, .62), .20 * k, 'slag', d=(0, 0, 1), long=.8)
    for j in range(5):          # five jaws
        w = 2 * PI * j / 5 + PI / 2
        u = V((C_(w), S(w), 0))
        b.spike(o(0, 0, .45) + u * .30 * k, o(0, 0, 1.00) + u * .62 * k, o(0, 0, 1.40) + u * .10 * k, .12 * k, segs=5, n=5, up=u)
    for j in range(4):          # fins
        w = PI / 2 * j + PI / 4
        u = V((C_(w), S(w), 0))
        b.lame(o(0, 0, -.85) + u * .14 * k, o(0, 0, -1.15) + u * .62 * k, .06 * k, .26 * k, 0, 'fungus', stripe=False, up=(0, 0, 1))
    b.gem(o(0, 0, -1.12), .13 * k, 'slag', d=(0, 0, -1), long=1.2)


def move_slinger(B):
    B.clip('idle', 80, lambda u: ({'Sling': [('x', .05 * S(2 * PI * u)), ('z', .04 * S(2 * PI * u + 1))], 'Biter': [('z', .25 * S(2 * PI * u))], **pair('Horn', [('z', .012 * S(2 * PI * u))])}, {}), step=4)
    def throw(u):
        k, h = swing(u, .30, .38)
        gone = 0 if u < .36 else 1 if u < .86 else max(0, 1 - (u - .86) / .14)
        return {'Sling': [('x', .42 * k - 1.35 * h)], **pair('Horn', [('z', .10 * k - .07 * h)]), 'Biter': [('move', (0, -1.6 * gone, 0))]}, {}
    B.clip('fire', 30, throw)


def seedbody(b, c, r, scales=70):
    """The Great Spore itself: a ball of scales that let the light out."""
    c = V(c)
    egg(b, c, r, 'spore', (0, 1, 0), 1.08, 22 if scales > 50 else 14)
    rnd = random.Random(5)
    for k in range(scales):
        t = (k + .5) / scales
        ph, th = math.acos(1 - 2 * t), PI * (1 + 5 ** .5) * k
        o = V((S(ph) * C_(th), C_(ph), S(ph) * S(th)))
        x, y, z = b.frame(o, (0, 1, 0) if abs(o.y) < .9 else (0, 0, 1))
        p = c + V((o.x * .968, o.y * 1.045, o.z * .968)) * r
        q0 = rnd.uniform(.27, .38) * (r / 1.55) * (70 / scales) ** .5
        b.loft([[p + (x * C_(w) + y * S(w)) * q0 * q + z * h * r / 1.55 for w in (2 * PI * j / 6 + k for j in range(6))] for q, h in ((1, -.12), (.95, .07), (.52, .17))], ('fungus', 'flesh', 'fungus', 'tendon', 'fungus')[k % 5])
        if k % 4 == 0:
            s = r / 1.55
            b.spike(p + z * .1 * s, p + z * .36 * s, p + z * .62 * s, .055 * s, segs=2, n=5)
            egg(b, p + z * .64 * s, .055 * s, 'spore', z, 1.1, 6)


def sporecradle():
    """The Great Spore for the game: its leaves open, and the seed leaves."""
    B, b = begin('SporeCradle', 'CHB2305', (0, 1, 0))
    b.use('Body')
    mound(b, 2.6, .85, 15, 'flesh', 26, hole=1.35, lumps=.07)
    roots(b, 16, 1.9, 3.7, .26, 61)
    b.add_bone('Seed', (0, 3.35, 0), (0, 4.9, 0), 'Body')
    b.use('Seed')
    seedbody(b, (0, 3.35, 0), 1.55)
    for k in range(6):
        a = 2 * PI * k / 6 + PI / 6
        u = V((C_(a), 0, S(a)))
        b.add_bone(f'Leaf{k + 1}', u * 1.3 + V((0, .7, 0)), u * 2.4 + V((0, 2.6, 0)), 'Body')
        b.use(f'Leaf{k + 1}')
        petal(b, a, [(1.15, .55), (2.05, 1.35), (2.30, 2.55), (2.05, 3.85), (1.15, 5.05)], 1.02, 'iron', .14, team=True, tip=.10)
        petal(b, a, [(1.05, .58), (1.92, 1.38), (2.16, 2.55), (1.92, 3.78), (1.15, 4.75)], .80, 'tendon', .04, tip=.12)
        b.use('Body')
        u = V((C_(a + PI / 6), 0, S(a + PI / 6)))
        b.spike(u * 2.0 + V((0, .5, 0)), u * 3.0 + V((0, 2.2, 0)), u * 2.65 + V((0, 3.6, 0)), .24, segs=6, n=6, up=u)
    b.loft([_ring((0, 0), 1.2, .42, 18), _ring((0, 0), .4, .60, 18), _ring((0, 0), .05, .62, 18)], 'spore', (False, True))
    curve(b, [(0, .5, 0), (0, 1.9, 0)], [.62, .42], 'tendon', 10)
    for a, q, z in ((.2, 2.9, .42), (1.3, 3.0, .30), (2.9, 2.9, .46), (4.1, 3.0, .34), (5.3, 2.9, .40)):
        shroom(b, (C_(a) * q, .5 + z * .5, S(a) * q), z, z * .85, (C_(a) * .3, 1, S(a) * .3), .6, 11)
    b.add_bone('Muzzle', (0, 3.4, 0), (0, 4.4, 0), 'Body')
    B.finish()
    return B.ob, B.rig


def move_sporecradle(B):
    leaves = [n for n in B.info if n.startswith('Leaf')]
    def open_(q):
        m = {}
        for n in leaves:
            h = V(B.info[n][0]); u_ = V((h.x, 0, h.z)).normalized()
            m[n] = [('x', q * u_.z), ('z', -q * u_.x)]
        return m
    ease = lambda t: t * t * (3 - 2 * t)
    B.clip('idle', 100, lambda u: ({**open_(.03 * S(2 * PI * u)), 'Seed': [('move', (0, .06 * S(2 * PI * u), 0)), ('y', .10 * S(2 * PI * u))]}, {}), step=4)
    def launch(u):
        f = ease(min(1, u / .30)) * (1 if u < .72 else 1 - ease((u - .72) / .28))
        return {**open_(.62 * f), 'Seed': [('move', (0, .12 * S(30 * u) * (1 if u < .36 else 0), 0))]}, {}
    B.clip('fire', 130, launch, step=3)


def sower():
    """T3 artillery: it sows the horizon. Each shell opens in the air into a field of them."""
    B, b = begin('Sower', 'CHB2302', (0, 1, 0))
    b.use('Body')
    mound(b, 3.3, .80, 75, 'flesh', 28, lumps=.06)
    roots(b, 20, 2.3, 4.6, .28, 76)
    for k in range(9):
        a = 2 * PI * k / 9
        petal(b, a, [(1.9, .45), (2.7, .95), (3.25, .80), (3.75, .08)], .80, 'iron', .12, team=k % 3 == 0, tip=.3)
    b.loft([_ring((0, 0), 1.75, .62, 22), _ring((0, 0), 1.85, .92, 22), _ring((0, 0), 1.45, 1.18, 22), _ring((0, 0), .6, 1.22, 22)], 'tendon', (False, True))
    b.add_bone('Yaw', (0, 1.1, 0), (0, 2, 0), 'Body')
    b.use('Yaw')
    b.loft([_ring((0, 0), 1.40, 1.10, 20), _ring((0, 0), 1.55, 1.34, 20), _ring((0, 0), 1.20, 1.62, 20)], 'iron', (False, True))
    for _ in both(b):           # the arms that hold the horn
        b.spike((1.05, 1.35, -.10), (1.95, 2.60, -.40), (1.05, 3.75, .25), .34, segs=7, n=7, up=(1, 0, 0))
        b.lame((1.25, 1.55, -.12), (1.60, 2.75, -.25), .46, .22, .16, up=(1, .1, 0), stripe=True)
        egg(b, (1.10, 3.05, .15), .24, 'spore', (1, 0, 0), 1.0, 9)
    b.add_bone('Horn', (0, 2.6, -.4), (0, 5.4, 3.0), 'Yaw')
    b.use('Horn')
    p, d = V((0, 2.75, -.55)), V((0, .78, .82)).normalized()
    X, Y, Z = b.frame(d, (1, 0, 0))
    rg = lambda q, t, n=16: [p + d * t + (X * C_(w) + Y * S(w)) * q for w in (2 * PI * j / n for j in range(n))]
    egg(b, p - d * .55, 1.12, 'spore', d, .95, 18)
    for j in range(8):
        w = 2 * PI * j / 8
        o = X * C_(w) + Y * S(w)
        curve(b, [p - d * 1.62 + o * .30, p - d * 1.15 + o * .98, p - d * .45 + o * 1.18, p + d * .25 + o * .92], [.13, .15, .14, .10], 'iron' if j % 2 else 'tendon', 6)
    b.loft([rg(.86, .05), rg(.78, .50), rg(.50, 1.05), rg(.42, 2.10), rg(.46, 3.10), rg(.62, 3.75), rg(.95, 4.25), rg(.90, 4.34), rg(.52, 3.95)], 'iron', (False, False))
    b.loft([rg(.53, 3.96), rg(.10, 3.70)], 'spore', (False, True))
    for t, q in ((.62, .78), (1.10, .58), (1.62, .52), (2.14, .50), (2.66, .52), (3.18, .56)):
        b.loft([rg(q - .06, t - .10), rg(q + .08, t), rg(q - .06, t + .10)], 'team' if t in (1.62,) else 'bone', (False, False))
    for j in range(9):          # a flower at the end
        w = 2 * PI * j / 9
        o = X * C_(w) + Y * S(w)
        b.lame(p + d * 3.55 + o * .52, p + d * 4.75 + o * 1.45, .46, .10, .02, 'fungus', stripe=False, up=o)
        if j % 3 == 0:
            egg(b, p + d * 4.72 + o * 1.45, .10, 'spore', d, 1.2, 6)
    for j in range(5):          # seeds in a string, waiting to be loaded
        t = -.2 + .62 * j
        egg(b, p + d * t + X * 0 - Y * (-1.0 + .10 * j) * 1.0, .20 - .012 * j, 'spore', d, 1.2, 8)
    b.add_bone('Muzzle', p + d * 4.2, p + d * 4.9, 'Horn')
    b.use('Body')
    for a, q, z in ((.4, 3.4, .48), (1.7, 3.5, .36), (3.1, 3.4, .52), (4.6, 3.5, .40), (5.6, 3.3, .34)):
        shroom(b, (C_(a) * q, .55 + z * .5, S(a) * q), z, z * .85, (C_(a) * .3, 1, S(a) * .3), .6, 11)
    B.finish()
    return B.ob, B.rig


def move_sower(B):
    B.clip('idle', 90, lambda u: ({'Horn': [('x', .015 * S(2 * PI * u))]}, {}), step=6)
    def fire(u):
        k, h = swing(u, .30, .38)
        return {'Horn': [('move', (0, -.42 * h + .06 * k, -.50 * h + .06 * k)), ('x', -.05 * h)], 'Yaw': [('move', (0, -.06 * h, 0))]}, {}
    B.clip('fire', 34, fire)


def royalchamber():
    """T3: where princesses are bred."""
    B, b = begin('RoyalChamber', 'CHB0304', (0, 1, 0))
    b.use('Body')
    mound(b, 4.1, .95, 77, 'flesh', 30, hole=2.35, lumps=.05)
    roots(b, 22, 3.2, 5.6, .28, 78)
    b.loft([_ring((0, 0), 2.10, .55, 24), _ring((0, 0), 1.3, .66, 24), _ring((0, 0), .1, .70, 24)], 'spore', (False, True))
    b.add_bone('Nest', (0, .60, 0), (0, .60, .6), 'Body')
    for k in range(10):         # a cathedral of ribs; the way out is in front
        a = FRONT + 2 * PI * (k + .5) / 10
        u = V((C_(a), 0, S(a)))
        n = f'Rib{k + 1}'
        b.add_bone(n, u * 3.2 + V((0, .7, 0)), u * 3.4 + V((0, 4, 0)), 'Body')
        b.use(n)
        h = 5.6 if k not in (0, 9) else 4.6
        b.spike(u * 3.10 + V((0, .55, 0)), u * 4.55 + V((0, h * .72, 0)), u * 1.35 + V((0, h, 0)), .34, segs=10, n=8, up=u)
        b.lame(u * 3.22 + V((0, .7, 0)), u * 3.75 + V((0, 2.6, 0)), .62, .26, .16, up=u, stripe=k % 2 == 0)
        egg(b, u * 1.42 + V((0, h - .15, 0)), .20, 'spore', u, 1.1, 8)
        b.use('Body')
        w = a + PI / 10
        if k != 9:
            petal(b, w, [(2.45, .90), (3.05, 1.80), (3.60, 2.10), (4.15, 1.55)], .72, 'fungus', .08, tip=.3)
        petal(b, w, [(2.50, .92), (3.30, 1.05), (3.95, .70), (4.40, .06)], .82, 'iron', .12, team=k % 5 == 2, tip=.45)
    # the throne at the back, with the royal cells
    for k, (a, q, h, r) in enumerate(((-PI / 2, 3.0, 3.1, .85), (-PI / 2 - .62, 2.95, 2.3, .66), (-PI / 2 + .62, 2.95, 2.3, .66))):
        u = V((C_(a), 0, S(a)))
        c = u * q + V((0, h, 0))
        n = f'Cell{k + 1}'
        b.add_bone(n, c - V((0, r, 0)), c + V((0, r, 0)), 'Body')
        curve(b, [u * q * 1.05 + V((0, .7, 0)), u * q * 1.12 + V((0, h * .55, 0)), c - V((0, r * .9, 0))], [.42, .30, .26], 'tendon', 9)
        b.use(n)
        egg(b, c, r, 'slag', (0, 1, 0), 1.35, 14)
        for j in range(7):
            petal(b, 2 * PI * j / 7, [(r * .45, h - r * 1.15), (r * 1.08, h - r * .35), (r * 1.06, h + r * .55), (r * .50, h + r * 1.45)], r * .30, 'iron' if j % 2 else 'bone', .06, team=j == 1, tip=.2, c=(c.x, c.z))
        for j in range(5):
            w = 2 * PI * j / 5
            b.spike(c + V((C_(w) * r * .2, r * 1.3, S(w) * r * .2)), c + V((C_(w) * r * .5, r * 1.8, S(w) * r * .5)), c + V((C_(w) * r * .4, r * 2.3, S(w) * r * .4)), .07, segs=3, n=5)
        b.use('Body')
    rnd = random.Random(9)
    for k in range(16):
        a, q = rnd.uniform(0, 2 * PI), rnd.uniform(1.2, 1.95)
        egg(b, (C_(a) * q, .78, S(a) * q), rnd.uniform(.16, .28), 'slag' if k % 3 == 0 else 'flesh', (rnd.uniform(-.4, .4), 1, rnd.uniform(-.4, .4)), 1.3, 9)
    B.finish()
    return B.ob, B.rig


def move_royalchamber(B):
    ribs = [n for n in B.info if n.startswith('Rib')]
    def open_(q, w=0, u=0):
        m = {}
        for i, n in enumerate(ribs):
            h = V(B.info[n][0]); u_ = V((h.x, 0, h.z)).normalized()
            f = q + w * S(2 * PI * u + i)
            m[n] = [('x', f * u_.z), ('z', -f * u_.x)]
        return m
    B.clip('idle', 110, lambda u: ({**open_(0, .02, u), **{f'Cell{k}': [('z', .04 * S(2 * PI * u + k)), ('move', (0, .06 * S(2 * PI * u + k), 0))] for k in (1, 2, 3)}}, {}), step=5)
    B.clip('birth', 50, lambda u: (open_(.24 * S(PI * u) ** .8), {}), step=2)


def broodhurler():
    """T4: it breeds an army in its belly and throws it to the other end of the world."""
    B, b = begin('Broodhurler', 'CHB2401', (0, 1.4, 0))
    b.use('Body')
    mound(b, 5.0, 1.10, 81, 'flesh', 34, lumps=.05)
    roots(b, 26, 3.6, 6.6, .36, 82)
    for k in range(12):
        a = 2 * PI * k / 12
        petal(b, a, [(3.1, .75), (4.2, 1.35), (4.9, 1.10), (5.6, .08)], 1.02, 'iron', .16, team=k % 4 == 0, tip=.35)
    b.loft([_ring((0, 0), 3.0, .95, 28), _ring((0, 0), 3.15, 1.35, 28), _ring((0, 0), 2.6, 1.70, 28), _ring((0, 0), 1.0, 1.75, 28)], 'tendon', (False, True))
    b.add_bone('Yaw', (0, 1.6, 0), (0, 3, 0), 'Body')
    b.use('Yaw')
    b.loft([_ring((0, 0), 2.45, 1.62, 26), _ring((0, 0), 2.62, 1.95, 26), _ring((0, 0), 2.2, 2.25, 26)], 'iron', (False, True))
    # the womb: three chambers full of eggs
    b.add_bone('Womb', (0, 3.4, -1.7), (0, 4.6, -1.7), 'Yaw')
    b.use('Womb')
    D = [(-4.20, .50, .45, 2.95), (-3.50, 1.40, 1.25, 3.20), (-2.40, 1.95, 1.75, 3.50), (-1.10, 1.90, 1.75, 3.75), (.05, 1.30, 1.25, 4.05)]
    trunk(b, D[::-1], 'slag', 18)
    for k in range(9):
        z = -3.95 + .48 * k
        i = 0
        while i < 3 and z > D[i + 1][0]:
            i += 1
        t = (z - D[i][0]) / (D[i + 1][0] - D[i][0])
        w, h, y = (D[i][j] + (D[i + 1][j] - D[i][j]) * t for j in (1, 2, 3))
        for _ in both(b):
            pts = [(C_(a) * w * 1.05, y + S(a) * h * 1.06, z) for a in (PI * .5, PI * .34, PI * .18, PI * .02, -PI * .14, -PI * .30, -PI * .46)]
            curve(b, pts, [(.13, .16)] * 5 + [(.10, .11), (.05, .05)], 'bone' if k % 2 else 'iron', 6)
        if k % 2 == 0:
            b.plate((0, y + h * .50, z), w * .52, h * .62, .44, -.05, team=k % 4 == 0)
        else:
            for _ in both(b):
                b.spike((w * .55, y + h * .92, z), (w * .85, y + h * 1.35, z - .1), (w * .80, y + h * 1.75, z - .5), .15, segs=4, n=5)
    # the horn
    b.add_bone('Horn', (0, 4.0, -.2), (0, 9, 5), 'Yaw')
    b.use('Horn')
    p, d = V((0, 4.05, -.25)), V((0, .80, .80)).normalized()
    X, Y, Z = b.frame(d, (1, 0, 0))
    rg = lambda q, t, n=20: [p + d * t + (X * C_(w) + Y * S(w)) * q for w in (2 * PI * j / n for j in range(n))]
    b.loft([rg(1.35, -.60), rg(1.45, .20), rg(1.12, 1.10), rg(.92, 2.40), rg(.90, 3.80), rg(1.05, 5.10), rg(1.45, 6.10), rg(2.05, 6.80), rg(1.98, 6.95), rg(1.20, 6.20), rg(.80, 5.20)], 'flesh', (False, False))
    b.loft([rg(.81, 5.21), rg(.20, 4.9)], 'slag', (False, True))
    for t, q in ((.0, 1.46), (.75, 1.30), (1.50, 1.08), (2.25, .98), (3.00, .95), (3.75, .95), (4.50, 1.02)):
        b.loft([rg(q - .10, t - .16), rg(q + .14, t), rg(q - .10, t + .16)], 'team' if t == 1.50 else 'iron', (False, False))
    for j in range(8):
        w = 2 * PI * j / 8 + PI / 8
        o = X * C_(w) + Y * S(w)
        b.spike(p + d * 5.2 + o * 1.10, p + d * 6.9 + o * 2.55, p + d * 8.3 + o * 1.95, .26, segs=7, n=7, up=o)
        b.lame(p + d * 4.7 + o * 1.0, p + d * 6.7 + o * 2.05, .72, .16, .08, up=o, stripe=j % 4 == 0)
        curve(b, [p + d * .3 + o * 1.45, p + d * 1.9 + o * 1.10, p + d * 3.6 + o * 1.02, p + d * 5.0 + o * 1.12], [.11, .09, .08, .07], 'tendon', 5)
    b.add_bone('Muzzle', p + d * 6.4, p + d * 7.6, 'Horn')
    b.use('Yaw')
    for _ in both(b):           # pillars
        b.spike((2.0, 1.95, .55), (3.3, 3.9, .7), (1.35, 6.4, 1.9), .50, segs=9, n=8, up=(1, 0, 0))
        b.lame((2.15, 2.2, .56), (2.70, 4.2, .85), .72, .30, .22, up=(1, .1, 0), stripe=True)
        b.spike((1.9, 1.95, -1.6), (3.5, 3.4, -1.9), (2.5, 5.6, -1.5), .40, segs=8, n=7, up=(1, 0, 0))
    b.use('Body')
    b.add_bone('Nest', (0, 1.2, 0), (0, 1.2, .5), 'Body')
    for a, q, z in ((.5, 4.9, .62), (1.5, 5.1, .46), (2.7, 4.9, .70), (3.9, 5.0, .52), (5.0, 5.0, .60), (5.8, 5.2, .42)):
        shroom(b, (C_(a) * q, .7 + z * .5, S(a) * q), z, z * .85, (C_(a) * .3, 1, S(a) * .3), .7, 12)
    B.finish()
    return B.ob, B.rig


def move_broodhurler(B):
    B.clip('idle', 100, lambda u: ({'Womb': [('move', (0, .06 * S(2 * PI * u), 0)), ('x', .015 * S(2 * PI * u))]}, {}), step=5)
    def fire(u):
        k, h = swing(u, .42, .50)
        return {'Womb': [('move', (0, 0, -.30 * k + .25 * h)), ('x', .03 * k)], 'Horn': [('move', (0, -.55 * h, -.55 * h)), ('x', -.03 * h)], 'Yaw': [('move', (0, -.08 * h, 0))]}, {}
    B.clip('fire', 40, fire)


def usurper():
    """T4: a fungus on the skull of something that was a machine. What it looks at stops being yours."""
    B, b = begin('Usurper', 'CHB2402', (0, 1.4, 0))
    b.use('Body')
    mound(b, 4.6, 1.0, 85, 'flesh', 32, lumps=.06)
    roots(b, 24, 3.2, 6.2, .34, 86)
    # the skull of a war machine, half buried
    b.loft([[(x * w, y0 + y * h, z) for x, y in ((1, .05), (.92, .62), (.48, 1), (-.48, 1), (-.92, .62), (-1, .05), (-.80, -.55), (.80, -.55))] for z, w, h, y0 in ((-2.7, 1.3, 1.1, 2.0), (-1.7, 2.35, 1.95, 2.25), (-.2, 2.65, 2.10, 2.35), (1.2, 2.40, 1.75, 2.15), (2.3, 1.75, 1.15, 1.70), (3.0, 1.20, .75, 1.35))], 'steel')
    b.loft([[(x * w, y0 + y * h, z) for x, y in ((1, 0), (.7, 1), (-.7, 1), (-1, 0))] for z, w, h, y0 in ((-1.6, .55, .20, 4.10), (-.2, .62, .20, 4.36), (1.1, .52, .18, 3.82))], 'team')
    for _ in both(b):
        for z, y, r in ((1.75, 2.35, .52), (1.05, 2.95, .30)):       # empty sockets, with fungus looking out
            c = V((1.72 if r > .4 else 1.86, y, z + .35))
            d = V((.62, .18, .76)).normalized()
            x, y_, _z = b.frame(d)
            ring = lambda q, t: [c + (x * C_(w) + y_ * S(w)) * q + d * t for w in (2 * PI * j / 12 for j in range(12))]
            b.loft([ring(r * 1.25, -.18), ring(r * 1.18, .10), ring(r * .95, .12), ring(r * .85, -.10)], 'iron', (False, False))
            b.loft([ring(r * .88, -.06), ring(r * .20, .10)], 'spore', (False, True))
            for j in range(4):
                w = 2 * PI * j / 4
                q = c + (x * C_(w) + y_ * S(w)) * r * .5
                curve(b, [q, q + d * r * .9 + V((0, .1, 0)), q + d * r * 1.7 + V((0, .35, 0))], [.06, .045, .03], 'fungus', 5)
                egg(b, q + d * r * 1.75 + V((0, .38, 0)), .085, 'spore', d, 1.2, 6)
        for k in range(4):      # plates and torn cables
            b.tube((2.1 - .1 * k, .95, -1.4 + .8 * k), (3.1 + .1 * k, .30, -1.5 + 1.0 * k), .11, .09, 'dark', n=6, caps=(True, True))
        b.lame((2.45, 1.0, -1.9), (2.75, 2.9, -1.1), .80, .14, .02, 'steel', stripe=False, up=(1, .1, 0))
        for k in range(3):
            b.spike((.35 + .30 * k, 1.05, 2.95 - .25 * k), (.38 + .32 * k, .60, 3.35 - .25 * k), (.35 + .32 * k, .15, 3.30 - .25 * k), .13, 'steel', segs=2, n=4)
    # what killed it: stalks that burst out of the crown, with the head that calls
    b.add_bone('Stalk', (0, 4.0, -.5), (0, 8.0, -.2), 'Body')
    b.use('Stalk')
    curve(b, [(0, 3.9, -.5), (.18, 5.2, -.85), (-.10, 6.6, -.55), (0, 7.6, 0)], [.85, .55, .42, .46], 'fungus', 12)
    for k in range(6):
        a = 2 * PI * k / 6
        curve(b, [(C_(a + 1.6 * t) * (1.35 - .95 * t), 3.8 + 3.4 * t, -.6 + S(a + 1.6 * t) * (1.35 - .95 * t) + .3 * t) for t in (0, .25, .5, .75, 1)], [.18, .14, .11, .09, .06], 'tendon', 6)
    c = V((0, 8.35, .15))
    egg(b, c, 1.05, 'spore', (0, 1, .1), 1.15, 18)
    for k in range(44):         # its face: a crowd of little mouths
        t = (k + .5) / 44
        ph, th = math.acos(1 - 2 * t), PI * (1 + 5 ** .5) * k
        o = V((S(ph) * C_(th), C_(ph), S(ph) * S(th)))
        p = c + V((o.x * 1.02, o.y * 1.17, o.z * 1.02))
        x, y, z = b.frame(o, (0, 1, 0) if abs(o.y) < .9 else (0, 0, 1))
        b.loft([[p + (x * C_(w) + y * S(w)) * .24 * q + z * h for w in (2 * PI * j / 7 for j in range(7))] for q, h in ((1, -.08), (.95, .10), (.60, .18), (.46, .06))], 'fungus' if k % 4 else 'flesh', (False, True))
    for k in range(9):          # horns of the cordyceps
        a = 2 * PI * k / 9 + .2
        u = V((C_(a), 0, S(a)))
        l = 2.5 + .7 * S(2.4 * k)
        q = [c + u * .75 + V((0, .30, 0)), c + u * 1.65 + V((0, .85 + .2 * S(k), 0)), c + u * (l * .85) + V((0, 1.9 + .35 * S(k * 1.7), 0)), c + u * l + V((0, 2.9 + .5 * S(k * 1.7), 0))]
        curve(b, smooth(q, 3), [.17 - .012 * i for i in range(10)], 'fungus', 7)
        egg(b, q[3] + V((0, .10, 0)), .21, 'spore', (q[3] - q[2]), 1.5, 8)
        for j in (3, 6):
            m = smooth(q, 3)[j]
            egg(b, m + u * .14, .08, 'spore', u, 1.0, 6)
    b.add_bone('Muzzle', c + V((0, .2, 1.1)), c + V((0, .2, 1.8)), 'Stalk')
    b.use('Body')
    for k in range(7):          # hands of root holding the skull
        a = 2 * PI * k / 7 + .3
        u = V((C_(a), 0, S(a)))
        vine(b, smooth([u * 4.6 + V((0, .15, 0)), u * 3.9 + V((0, 1.5, 0)), u * 2.9 + V((0, 2.9, 0)), u * 1.8 + V((0, 4.1, -.2))], 3), [.36 - .026 * i for i in range(10)], 'flesh', 8, up=u)
        petal(b, a + .4, [(3.1, .70), (3.9, 1.25), (4.6, .95), (5.2, .08)], .92, 'fungus', .12, tip=.35)
    for a, q, h, z in ((.6, 2.5, 3.2, .60), (2.4, 2.6, 3.0, .74), (3.6, 2.7, 2.9, .56), (5.2, 2.6, 2.6, .50), (1.4, 4.3, 1.2, .60), (4.3, 4.4, 1.2, .72)):
        shroom(b, (C_(a) * q, h + z * .4, S(a) * q), z, z * .85, (C_(a) * .5, 1, S(a) * .5), .6, 12)
    B.finish()
    return B.ob, B.rig


def move_usurper(B):
    B.clip('idle', 120, lambda u: ({'Stalk': [('x', .045 * S(2 * PI * u)), ('z', .045 * S(2 * PI * u + 1.4)), ('y', .10 * S(2 * PI * u))]}, {}), step=5)
    def call(u):
        f = S(PI * min(1, u / .25) / 2) * (1 if u < .7 else max(0, 1 - (u - .7) / .3))
        return {'Stalk': [('x', .10 * f), ('move', (0, .05 * S(46 * u) * f, 0)), ('z', .02 * S(38 * u) * f)]}, {}
    B.clip('fire', 60, call, step=2)


# ==================================================================== what flies

def biter():
    B, b = begin('Biter', 'CHX0003', (0, 0, 0))
    b.use('Body')
    biter_body(b, (0, 0, 0), 1.0)
    B.finish()
    return B.ob, B.rig


def seed():
    B, b = begin('Seed', 'CHX0004', (0, 0, 0))
    b.use('Body')
    seedbody(b, (0, 0, 0), 1.0, 40)
    for k in range(6):
        a = 2 * PI * k / 6
        u = V((C_(a), S(a), 0))
        curve(b, [u * .55 - V((0, 0, .85)), u * .75 - V((0, 0, 1.5)), u * .45 - V((0, 0, 2.3))], [.09, .07, .02], 'tendon', 5)
    B.finish()
    return B.ob, B.rig


def leech():
    B, b = begin('Leech', 'CHX0005', (0, 0, 0))
    b.use('Body')
    b.loft([zring(z, r, r * .8, .10 * S(z * 2.4), 8) for z, r in ((-1.2, .03), (-.8, .16), (-.2, .28), (.35, .30), (.70, .24), (.80, .26))], 'flesh', (True, True))
    b.gem((0, .10 * S(.8 * 2.4), .82), .20, 'slag', d=(0, 0, 1), long=.4)
    for z, r in ((-.5, .25), (-.05, .31), (.40, .32)):
        b.loft([zring(z + e, r * k, r * .8 * k, .10 * S(z * 2.4), 8) for e, k in ((-.08, .92), (0, 1.12), (.08, .92))], 'iron', (False, False))
    for j in range(6):
        w = 2 * PI * j / 6
        o = V((C_(w), S(w), 0))
        b.spike(V((0, .09, .76)) + o * .24, V((0, .09, 1.05)) + o * .30, V((0, .09, 1.20)) + o * .08, .055, segs=2, n=4)
    B.finish()
    return B.ob, B.rig


def worm():
    """What the Wormhole sends: seen only when it comes out."""
    B, b = begin('Worm', 'CHX0006', (0, 0, 0))
    b.use('Body')
    D = [(-3.2, .10), (-2.4, .34), (-1.4, .48), (-.3, .54), (.7, .55), (1.3, .52), (1.55, .60), (1.75, .58)]
    b.loft([zring(z, r, r, .12 * S(z * 1.3), 10) for z, r in D], 'flesh', (True, True))
    for k in range(8):
        z = -2.5 + .52 * k
        r = .36 + .20 * min(1, (z + 2.6) / 2)
        b.loft([zring(z + e, r * q, r * q, .12 * S(z * 1.3), 10) for e, q in ((-.16, .98), (0, 1.14), (.16, .98))], 'iron', (False, False))
    b.gem((0, .10, 1.72), .42, 'slag', d=(0, 0, 1), long=.5)
    for j in range(7):
        w = 2 * PI * j / 7
        o = V((C_(w), S(w), 0))
        b.spike(V((0, .1, 1.55)) + o * .52, V((0, .1, 2.35)) + o * .80, V((0, .1, 2.80)) + o * .16, .15, segs=5, n=5, up=o)
    B.finish()
    return B.ob, B.rig


def pod():
    """An egg with a litter inside, on its way."""
    B, b = begin('Pod', 'CHX0007', (0, 0, 0))
    b.use('Body')
    egg(b, (0, 0, 0), .80, 'slag', (0, 0, 1), 1.45, 14)
    for k in range(7):
        a = 2 * PI * k / 7
        o = V((C_(a), S(a), 0))
        curve(b, [o * .18 - V((0, 0, 1.20)), o * .72 - V((0, 0, .60)), o * .90 + V((0, 0, .10)), o * .62 + V((0, 0, .82)), o * .10 + V((0, 0, 1.24))], [.10, .15, .15, .12, .05], 'iron' if k % 2 else 'bone', 6)
        b.spike(o * .80 - V((0, 0, .7)), o * 1.15 - V((0, 0, 1.1)), o * 1.05 - V((0, 0, 1.7)), .09, segs=3, n=5)
    B.finish()
    return B.ob, B.rig


def hornet():
    B, b = begin('Hornet', 'CHX0008', (0, 0, 0))
    b.use('Body')
    for z, r, m in ((-.55, .26, 'slag'), (.05, .20, 'iron'), (.42, .17, 'iron')):
        egg(b, (0, 0, z), r, m, (0, 0, 1), 1.5 if z < 0 else 1.0, 8)
    for z in (-.35, -.62):
        b.loft([zring(z + e, .27 * q, .27 * q, 0, 8) for e, q in ((-.05, .95), (0, 1.05), (.05, .95))], 'iron', (False, False))
    b.spike((0, 0, -.85), (0, -.05, -1.1), (0, -.20, -1.3), .06, segs=2, n=4)
    for _ in both(b):
        b.loft([[(.10, .15, .10), (.10, .13, .0), (.10, .13, .16)], [(.65, .42, -.10), (.65, .40, -.30), (.65, .40, .08)], [(1.05, .52, -.45)] * 3], 'spore')
        b.spike((.08, -.04, .55), (.18, -.06, .74), (.03, -.06, .84), .035, segs=2, n=4)
    B.finish()
    return B.ob, B.rig


def bone():
    """What the Impaler and the Nailer throw."""
    B, b = begin('Bone', 'CHX0009', (0, 0, 0))
    b.use('Body')
    bonespear(b, (0, 0, -1.0), (0, 0, 1.15), .115, 3)
    B.finish()
    return B.ob, B.rig


GAME.update({
    'Bone': (bone, None, 128, .6),
    'Bristle': (bristle, move_bristle, 512, .34),
    'Brazier': (brazier, move_brazier, 512, .34),
    'Stinger': (stinger, move_stinger, 512, .34),
    'Impaler': (impaler, move_impaler, 1024, .30),
    'Lancet': (lancet, move_lancet, 512, .34),
    'Stormcoil': (stormcoil, move_stormcoil, 512, .32),
    'Parasol': (parasol, move_parasol, 512, .34),
    'Siegemaw': (siegemaw, move_siegemaw, 1024, .28),
    'Princess': (lambda: regent('princess'), move_regent, 1024, .30),
    'GasMaw': (gasmaw, move_gasmaw, 512, .34),
    'Nailer': (nailer, None, 512, .34),
    'AcidBladder': (acidbladder, move_acidbladder, 512, .34),
    'Wormhole': (wormhole, move_wormhole, 512, .34),
    'Choker': (choker, move_choker, 512, .34),
    'Mistcap': (mistcap, move_mistcap, 512, .34),
    'GreatListener': (greatlistener, None, 512, .34),
    'AllSeer': (allseer, move_allseer, 512, .34),
    'Rumen': (rumen, move_rumen, 512, .34),
    'Rumen3': (lambda: rumen(3), move_rumen, 512, .34),
    'Tender': (tender, move_tender, 512, .34),
    'Gullet': (gullet, move_gullet, 1024, .32),
    'LeechTree': (leechtree, move_leechtree, 512, .34),
    'GreatCanopy': (greatcanopy, move_greatcanopy, 1024, .32),
    'Slinger': (slinger, move_slinger, 512, .34),
    'SporeCradle': (sporecradle, move_sporecradle, 1024, .32),
    'Sower': (sower, move_sower, 1024, .34),
    'RoyalChamber': (royalchamber, move_royalchamber, 1024, .32),
    'Broodhurler': (broodhurler, move_broodhurler, 1024, .32),
    'Usurper': (usurper, move_usurper, 1024, .30),
    'Biter': (biter, None, 256, .5),
    'Seed': (seed, None, 256, .5),
    'Leech': (leech, None, 128, .6),
    'Worm': (worm, None, 256, .5),
    'Pod': (pod, None, 256, .5),
    'Hornet': (hornet, None, 128, .6),
})


def posed(f, move, clip, u):
    """The model, held in one moment of one of its clips: for the pictures."""
    def build():
        out = f()
        B = Beast.last
        move(B)
        B.rig.animation_data.action = bpy.data.actions[f'{B.name}_{clip}']
        bpy.context.scene.frame_set(round(u * B.clips[clip]))
        return out
    return build


MODELS.update({
    'Bristle': posed(bristle, move_bristle, 'bristle', .4), 'Brazier': brazier, 'Stinger': stinger, 'Impaler': posed(impaler, move_impaler, 'walk', .15), 'Lancet': lancet, 'Stormcoil': stormcoil, 'Parasol': parasol,
    'Princess': lambda: regent('princess'), 'Siegemaw': posed(siegemaw, move_siegemaw, 'planted', 0),
    'Nailer': nailer, 'AcidBladder': acidbladder, 'Wormhole': wormhole, 'Choker': choker, 'Mistcap': mistcap, 'GreatListener': greatlistener, 'AllSeer': allseer, 'Gullet': gullet, 'LeechTree': leechtree, 'GreatCanopy': greatcanopy,
    'Slinger': slinger, 'Sower': sower, 'RoyalChamber': royalchamber, 'Broodhurler': broodhurler, 'Usurper': usurper, 'Tender': tender, 'GasMaw': gasmaw, 'Rumens': lambda: row((lambda: rumen(1), -4.6, .8), (lambda: rumen(3), .4, 0)),
    'Senses': lambda: row((greatlistener, -4.4, 0), (allseer, 0, 0), (mistcap, 4.6, 0)),
})
