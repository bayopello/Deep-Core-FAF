"""What swims in the hive (v4): reefs that float, and are alive. Runs inside faction.py, after sky.py.
The surface of the water is at height 0."""


# ==================================================================== parts

def hulk(b, secs, mat='flesh', n=16, lump=.10, seed=1):
    """A lumpy body along z: sections of (z, half width, height above, depth below, centre height)."""
    R = random.Random(seed)
    ph = [R.uniform(0, 6) for _ in range(4)]
    rr = []
    for i, (z, w, up, dn, y) in enumerate(secs):
        row = []
        for k in range(n):
            a = 2 * PI * k / n + PI / n
            q = 1 + lump * (S(3 * a + ph[0] + i) + .6 * S(5 * a + ph[1] - 1.7 * i))
            row.append((C_(a) * w * q, y + S(a) * (up if S(a) > 0 else dn) * q, z))
        rr.append(row)
    b.loft(rr, mat)


def coral(b, p, u, l, r, depth=2, mat='bone', tip='slag', R=None, spread=.62):
    """A branch that splits, with a light at each end."""
    R = R or random.Random(3)
    p, u = V(p), V(u).normalized()
    X, Y, Z = b.frame(u, (0, 0, 1) if abs(u.y) > .9 else (0, 1, 0))
    e = p + u * l + X * R.uniform(-.12, .12) * l
    curve(b, [p, p.lerp(e, .5) + Y * R.uniform(-.10, .10) * l, e], [r, r * .78, r * .62], mat, 5)
    if depth == 0:
        egg(b, e, r * 1.05, tip, u, 1.1, 5)
        return
    n = 3 if depth > 1 and R.random() < .4 else 2
    w0 = R.uniform(0, 6)
    for k in range(n):
        w = w0 + 2 * PI * k / n
        coral(b, e, u + (X * C_(w) + Y * S(w)) * spread, l * R.uniform(.62, .82), r * .66, depth - 1, mat, tip, R, spread)


def barnacle(b, p, u, r, glow='slag', mat='bone'):
    p = V(p)
    X, Y, Z = b.frame(u, (0, 0, 1) if abs(V(u).normalized().y) > .9 else (0, 1, 0))
    ring_ = lambda q, h: [p + (X * C_(w) + Y * S(w)) * q * r + Z * h * r for w in (2 * PI * j / 7 for j in range(7))]
    b.loft([ring_(1.0, -.2), ring_(.78, .55), ring_(.52, 1.0), ring_(.36, .92), ring_(.30, .5)], mat, (False, False))
    b.loft([ring_(.32, .62), ring_(.05, .5)], glow, (False, True))


def tubes(b, p, u, n, h, r, seed=1, mat='fungus', glow='spore'):
    """A clump of sponges like organ pipes."""
    R = random.Random(seed)
    p, u = V(p), V(u).normalized()
    X, Y, Z = b.frame(u, (0, 0, 1) if abs(u.y) > .9 else (0, 1, 0))
    for k in range(n):
        w, q = 2 * PI * k / n + R.uniform(-.3, .3), r * (1.4 if k else 0)
        c = p + (X * C_(w) + Y * S(w)) * q
        d = (u + (X * C_(w) + Y * S(w)) * (.28 if k else 0)).normalized()
        L = h * R.uniform(.65, 1.1)
        A, B_, _ = b.frame(d, (0, 0, 1) if abs(d.y) > .9 else (0, 1, 0))
        ring_ = lambda s, t: [c + (A * C_(j) + B_ * S(j)) * r * s + d * t for j in (2 * PI * m / 7 for m in range(7))]
        b.loft([ring_(.80, -.1), ring_(.72, L * .5), ring_(1.0, L * .92), ring_(1.02, L), ring_(.72, L * .98), ring_(.60, L * .7)], mat, (False, False))
        b.loft([ring_(.62, L * .8), ring_(.1, L * .7)], glow, (False, True))


def anemone(b, p, u, r, n=8, l=1.6, mat='tendon', tip='spore'):
    p, u = V(p), V(u).normalized()
    X, Y, Z = b.frame(u, (0, 0, 1) if abs(u.y) > .9 else (0, 1, 0))
    b.loft([[p + (X * C_(w) + Y * S(w)) * r * q + u * r * h for w in (2 * PI * j / 9 for j in range(9))] for q, h in ((1.0, -.3), (.85, .5), (1.05, .8), (.5, .72))], 'flesh', (False, True))
    for k in range(n):
        w = 2 * PI * k / n
        o = X * C_(w) + Y * S(w)
        e = p + o * r * l + u * r * (.8 + l * .8)
        curve(b, [p + o * r * .75 + u * r * .7, p + o * r * l * .85 + u * r * (.8 + l * .35), e], [r * .16, r * .13, r * .07], mat, 4)
        egg(b, e, r * .13, tip, u, 1.1, 5)


def seafan(b, p, u, side, r, seed=1, mat='fungus'):
    """A flat fan with veins."""
    p, u, s = V(p), V(u).normalized(), V(side).normalized()
    n = u.cross(s).normalized()
    m = 9
    rim = [p + (u * S(PI * (.12 + .76 * k / (m - 1))) + s * C_(PI * (.12 + .76 * k / (m - 1)))) * r * (1 + .10 * S(3 * k + seed)) for k in range(m)]
    b.loft([[p + n * .03 * r + s * .06 * r, p - n * .03 * r, p - s * .06 * r]] * 1 + [[p + n * .03 * r, p - n * .03 * r, p]] , mat, (False, False)) if False else None
    for k in range(m - 1):
        a, c = rim[k], rim[k + 1]
        b.loft([[p + n * .02 * r, p - n * .02 * r, p + s * .01], [a + n * .02 * r, a - n * .02 * r, a], [c + n * .02 * r, c - n * .02 * r, c]], mat, (False, True))
        if k % 2 == 0:
            curve(b, [p, p.lerp(a, .5) + n * .03 * r, a * 1.0], [.045 * r, .035 * r, .02 * r], 'bone', 4)


def feelers(b, pts, l, r, seed=1, glow='spore', mat='tendon', names=None, parent='Body', back=.25):
    """Tentacles that hang into the water; with `names`, each one on a bone of its own."""
    R = random.Random(seed)
    for i, p in enumerate(pts):
        p = V(p)
        o = V((p.x, 0, p.z)).normalized() if V((p.x, 0, p.z)).length > .05 else V((0, 0, -1))
        L = l * R.uniform(.75, 1.2)
        P_ = smooth([p, p + o * .22 * L + V((0, -.25 * L, -back * .2 * L)), p + o * .30 * L + V((0, -.60 * L, -back * .6 * L)), p + o * .12 * L + V((0, -L, -back * 1.3 * L))], 2)
        if names:
            b.add_bone(names[i], p, p + V((0, -L * .5, 0)), parent)
            b.use(names[i])
        vine(b, P_, [r * (1 - .85 * k / (len(P_) - 1)) for k in range(len(P_))], mat, 6)
        for t in (2, 4, 6):
            if t < len(P_):
                egg(b, P_[t], r * (1.15 - .10 * t), glow, (0, 1, 0), 1.0, 5)
    if names:
        b.use('Body')


def encrust(b, spots, seed=1, k=1.0, skip=()):
    """Life on the hull: each spot (point, direction, kind)."""
    R = random.Random(seed)
    for p, u, kind in spots:
        if kind in skip:
            continue
        s = k * R.uniform(.8, 1.2)
        if kind == 'c': coral(b, p, u, .62 * s, .085 * s, 2, 'bone', 'slag', R)
        elif kind == 'C': coral(b, p, u, .95 * s, .13 * s, 2, 'bone', 'slag', R)
        elif kind == 'g': coral(b, p, u, .60 * s, .085 * s, 2, 'fungus', 'spore', R)
        elif kind == 'b': barnacle(b, p, u, .22 * s)
        elif kind == 'B': barnacle(b, p, u, .38 * s)
        elif kind == 't': tubes(b, p, u, 5, .75 * s, .13 * s, R.randint(1, 99))
        elif kind == 'T': tubes(b, p, u, 6, 1.25 * s, .20 * s, R.randint(1, 99))
        elif kind == 'a': anemone(b, p, u, .22 * s, 7)
        elif kind == 'f': seafan(b, p, u, (u[2] if len(u) > 2 else 1, 0, -u[0] if u[0] else 1), .85 * s, R.randint(1, 9))
        elif kind == 's': shroom(b, p, .34 * s, .24 * s, u, .3, 10)


def reefmass(b, L, W, H, seed, knolls=18, plates=5, eyes=5):
    """A floating heap of reef: no head and no tail. Knolls of flesh, sponge and stone grown together,
    with slabs of dark shell between them, and eyes sunk here and there."""
    R = random.Random(seed)
    hulk(b, [(L, .12 * W, .10 * H, .10 * H, .0), (L * .88, .62 * W, .42 * H, .55 * H, 0), (L * .45, .96 * W, .62 * H, .95 * H, 0), (0, W * 1.02, .66 * H, 1.1 * H, 0), (-L * .45, .94 * W, .60 * H, .95 * H, 0), (-L * .86, .60 * W, .40 * H, .55 * H, 0), (-L, .12 * W, .10 * H, .10 * H, .0)], seed=seed, n=18, lump=.16)
    top = []
    for k in range(knolls):
        a = 2.39996 * k + R.uniform(-.3, .3)
        q = math.sqrt((k + .5) / knolls) * .92
        p = V((C_(a) * q * W, H * (.62 * math.sqrt(max(0, 1 - q * q * .8))) - .06 * H, S(a) * q * L * .92))
        r = W * R.uniform(.20, .36) * (1.15 - .35 * q)
        m = ('flesh', 'fungus', 'flesh', 'tendon', 'fungus', 'flesh')[k % 6]
        u = V((p.x / W * .7, 1, p.z / L * .7)).normalized()
        egg(b, p, r, m, u, R.uniform(.62, .95), 9)
        top.append((p + u * r * .7, u, r, m))
        if m == 'fungus':               # brain coral: ridges
            X, Y, Z = b.frame(u, (0, 0, 1))
            for j in range(5):
                w = PI * j / 5
                o = X * C_(w) + Y * S(w)
                curve(b, [p + o * r * .92 + u * r * .15, p + o * r * .55 + u * r * .66, p - o * r * .1 + u * r * .82], [r * .09, r * .10, r * .07], 'bone', 4)
    for k in range(plates):
        a = 2 * PI * (k + .4) / plates + R.uniform(-.2, .2)
        c = V((C_(a) * W * .98, .16 * H, S(a) * L * .82))
        t = V((-S(a) * W, 0, C_(a) * L)).normalized()
        g = W * .62
        b.lame(c - t * g * .75, c + t * g * .75, W * .34, W * .20, .02, up=(C_(a), .75, S(a)), stripe=k % 2 == 0)
    for k in range(eyes):               # it looks everywhere
        p, u, r, m = top[(k * 5 + 7) % len(top)]
        o = V((u.x * 2.0, .55, u.z * 2.0 + .6)).normalized()
        e = p + o * r * .35
        b.loft([[e + (b.frame(o)[0] * C_(w) + b.frame(o)[1] * S(w)) * r * q + o * r * h for w in (2 * PI * j / 9 for j in range(9))] for q, h in ((.62, -.35), (.58, .08), (.40, .16), (.34, .05))], 'tendon', (False, False))
        b.gem(e + o * r * .05, r * .34, 'slag', d=o, long=.8)
    return top


def gunpolyp(b, name, c, L=1.5, k=.7, sacs=2, parent='Body', glow='slag', base=.5):
    """A turret that is a polyp: it turns (Yaw), looks up (Pitch) and spits (Muzzle)."""
    c = V(c)
    b.add_bone('Yaw' + name, c, c + V((0, .5, 0)), parent)
    b.add_bone('Pitch' + name, c + V((0, base, 0)), c + V((0, base, .6)), 'Yaw' + name)
    b.use('Yaw' + name)
    b.loft([_ring((c.x, c.z), q * k, c.y + y * base, 11) for q, y in ((1.05, -.6), (.92, .1), (.62, .6), (.70, .95))], 'flesh', (False, True))
    for j in range(6):
        w = 2 * PI * j / 6 + .3
        petal(b, w, [(.55 * k, c.y - .3 * base), (.98 * k, c.y + .15 * base), (.90 * k, c.y + .85 * base)], .30 * k, 'iron', .05 * k, team=j % 3 == 0, c=(c.x, c.z), tip=.2)
    b.use('Pitch' + name)
    marrow(b, c + V((0, base + .15 * k, -.15 * k)), (0, 0, 1), L, k, sacs=sacs, glow=glow, teeth=7, team=False)
    b.add_bone('Muzzle' + name, c + V((0, base + .15 * k, L + .2)), c + V((0, base + .15 * k, L + .5)), 'Pitch' + name)
    b.use('Body')


def swim_clips(B, tails=(), sway=.05, frames=60, extra=None, feelers_=(), roll=.02):
    def fn(u):
        a = 2 * PI * u
        m = {'Body': [('move', (0, sway * S(a), 0)), ('z', roll * S(a + .8)), ('x', roll * .6 * S(a))]}
        for i, t in enumerate(tails):
            m[t] = [('y', .10 * (1 + i) * S(2 * a - i * .9))]
        for i, t in enumerate(feelers_):
            m[t] = [('x', .10 * S(a + i * 1.3)), ('z', .10 * C_(a + i * 1.7))]
        for k, v in (extra(u, a) if extra else {}).items():
            m[k] = m.get(k, []) + v
        return m, {}
    B.clip('idle', frames, fn, step=2)


# ==================================================================== T1

def shoalback():
    """Frigate: a raft of reef with a polyp that spits."""
    B, b = begin('Shoalback', 'CHS0103', (0, 0, 0))
    b.use('Body')
    top = reefmass(b, 2.5, 1.45, 1.0, 3, 15, 5, 4)
    gunpolyp(b, '', (0, .62, .55), 1.20, .56, 2, base=.34)
    encrust(b, [((.85, .45, 1.2), (.7, 1, .5), 'c'), ((-.95, .42, 1.0), (-.8, 1, .5), 'T'), ((.62, .62, -.85), (.4, 1, -.3), 'C'), ((-.66, .60, -.75), (-.4, 1, -.3), 'T'), ((1.25, .22, -.45), (1, .7, 0), 'a'), ((-1.28, .24, -.35), (-1, .8, -.1), 'c'), ((.10, .55, -1.75), (0, 1, -.6), 'g'), ((.35, .30, 2.0), (.3, .9, .9), 'B'), ((-.40, .30, 1.95), (-.3, .9, .9), 'b'), ((1.30, .15, .5), (1, .6, .1), 'B')], 4, .95)
    for n in both(b):
        b.add_bone('Fin_' + n, (1.25, -.05, -.3), (2.0, -.1, -.6), 'Body')
        b.use('Fin_' + n)
        seafan(b, (1.2, -.05, -.2), (1, .05, -.35), (0, 0, 1), 1.0, 3, 'fungus')
        b.use('Body')
    feelers(b, [(.6, -.6, 1.2), (-.7, -.6, 1.0), (.9, -.7, -.6), (-.8, -.7, -.9), (0, -.6, -1.9)], 1.7, .11, 5, names=['F1', 'F2', 'F3', 'F4', 'F5'])
    B.finish()
    return B.ob, B.rig


def move_shoalback(B):
    swim_clips(B, (), .05, 60, lambda u, a: {'Fin_L': [('z', .22 * S(2 * a)), ('y', .15 * C_(2 * a))], 'Fin_R': [('z', -.22 * S(2 * a)), ('y', -.15 * C_(2 * a))]}, ['F1', 'F2', 'F3', 'F4', 'F5'])


def needlefry():
    """Submarine of T1: one of many. A spine with a mouth, that carries its bit of reef."""
    B, b = begin('Needlefry', 'CHS0104', (0, 0, 0))
    b.use('Body')
    trunk(b, [(1.55, .10, .09, .02), (1.15, .24, .21, .02), (.45, .33, .29, .02), (-.35, .27, .24, .02)], 'flesh', 10)
    for z, w in ((.85, .34), (.30, .40)):
        b.plate((0, .02, z), w, w * .84, .26, -.05)
    skull(b, [(1.30, .16, .12, .05), (1.60, .19, .13, .03), (2.10, .08, .06, -.02), (2.80, .015, .015, -.06)], (0, 2), 'bone')
    for _ in both(b):
        b.gem((.165, .08, 1.66), .055, 'slag', d=(.85, .3, .4))
        seafan(b, (.28, -.02, .55), (1, -.15, -.6), (0, 0, 1), .62, 2, 'fungus')
        b.gem((.28, .05, .20), .07, 'slag', d=(1, .2, 0), long=.5)
    coral(b, (0, .26, .35), (0, 1, -.5), .32, .05, 1, 'bone', 'slag', random.Random(2))
    coral(b, (.10, .24, -.05), (.3, 1, -.5), .26, .045, 1, 'fungus', 'spore', random.Random(5))
    b.add_bone('Tail1', (0, .02, -.35), (0, .02, -1.0), 'Body')
    b.add_bone('Tail2', (0, .02, -1.0), (0, .02, -1.7), 'Tail1')
    b.use('Tail1')
    trunk(b, [(-.30, .27, .24, .02), (-1.02, .16, .15, .02)], 'flesh', 9, (False, False))
    b.plate((0, .02, -.62), .26, .22, .28, -.05, team=False)
    b.use('Tail2')
    trunk(b, [(-.98, .165, .155, .02), (-1.70, .05, .05, .02)], 'flesh', 8)
    for s in (1, -1):
        b.loft([[(.012, .02, -1.35), (-.012, .02, -1.35), (0, .02 + s * .02, -1.30)], [(.012, s * .34, -1.75), (-.012, s * .34, -1.75), (0, s * .36, -1.70)], [(.01, s * .52, -2.20), (-.01, s * .52, -2.20), (0, s * .54, -2.15)], [(.01, s * .10, -1.80), (-.01, s * .10, -1.80), (0, s * .10, -1.78)]], 'fungus')
    b.add_bone('Muzzle', (0, -.05, 1.9), (0, -.05, 2.2), 'Body')
    B.finish()
    return B.ob, B.rig


def move_needlefry(B):
    swim_clips(B, ('Tail1', 'Tail2'), .04, 30, roll=.03)


def bell(b, c, r, h, mat='fungus', glow='crystal', n=18, rows=8, skirt=True):
    """The bell of a jellyfish, with nerves of light."""
    c = V(c)
    ring_ = lambda q, y, w0=0: [c + V((C_(2 * PI * j / n + w0) * r * q, y * h, S(2 * PI * j / n + w0) * r * q)) for j in range(n)]
    b.loft([ring_(.10, 1.0), ring_(.46, .93), ring_(.80, .66), ring_(.99, .28), ring_(1.05, 0), ring_(.96, -.10), ring_(.70, .10), ring_(.30, .22)], mat, (True, True))
    for k in range(rows):
        w = 2 * PI * k / rows
        u = V((C_(w), 0, S(w)))
        curve(b, [c + u * r * q + V((0, y * h, 0)) for q, y in ((.16, 1.0), (.48, .95), (.82, .68), (1.01, .29), (1.07, .0))], [.035 * r, .045 * r, .05 * r, .045 * r, .03 * r], glow, 4)
    if skirt:
        for k in range(n):
            w = 2 * PI * (k + .5) / n
            u = V((C_(w), 0, S(w)))
            egg(b, c + u * r * 1.0 + V((0, -.10 * h, 0)), .06 * r, glow, (0, -1, 0), 1.3, 5)


def stingbell():
    """Escort of T1: a jellyfish that looks up."""
    B, b = begin('Stingbell', 'CHS0102', (0, .2, 0))
    b.add_bone('Bell', (0, .2, 0), (0, 1.0, 0), 'Body')
    b.use('Bell')
    bell(b, (0, .25, 0), 1.15, .95)
    egg(b, (0, .30, 0), .46, 'crystal', (0, 1, 0), 1.1, 10)
    for k in range(5):
        w = 2 * PI * k / 5 + .3
        o = V((C_(w), 0, S(w)))
        petal(b, w, [(.30, 1.16), (.72, 1.04), (1.02, .72), (1.16, .32)], .22, 'iron', .05, team=k == 0, tip=.12)
    coral(b, (0, 1.15, 0), (0, 1, 0), .48, .075, 1, 'bone', 'crystal', random.Random(4), .8)
    b.add_bone('Muzzle', (0, 1.75, 0), (0, 2.1, 0), 'Bell')
    b.use('Body')
    feelers(b, [(C_(w) * .62, .15, S(w) * .62) for w in (2 * PI * k / 7 for k in range(7))], 1.9, .075, 6, 'crystal', names=[f'F{k + 1}' for k in range(7)], back=.15)
    B.finish()
    return B.ob, B.rig


def move_stingbell(B):
    def fn(u):
        a = 2 * PI * u
        return {'Body': [('move', (0, .10 * S(a), 0))], 'Bell': [('x', .05 * S(a)), ('z', .05 * C_(a))], **{f'F{k + 1}': [('x', .16 * S(a + k * .9)), ('z', .16 * C_(a + k * 1.4))] for k in range(7)}}, {}
    B.clip('idle', 48, fn, step=2)


# ==================================================================== T2

def reefbreaker():
    """Destroyer: a reef with two mouths. On the shore it puts down roots, and it is a fortress."""
    B, b = begin('Reefbreaker', 'CHS0201', (0, 0, 0))
    b.use('Body')
    top = reefmass(b, 4.6, 2.15, 1.65, 7, 26, 7, 6)
    for a, l in ((-.9, 1.9), (-.35, 2.5), (.15, 2.7), (.65, 2.3), (1.1, 1.7)):      # the edge that breaks others
        u = V((S(a), .30, C_(a))).normalized()
        p = V((S(a) * 1.5, .25, 3.1 + C_(a) * 1.0))
        b.spike(p, p + u * l * .55 + V((0, -.05, 0)), p + u * l + V((0, .55, 0)), .34, segs=5, n=7)
    gunpolyp(b, '1', (0, 1.10, 1.85), 1.85, .84, 3, base=.50)
    gunpolyp(b, '2', (0, 1.10, -2.15), 1.85, .84, 3, base=.50)
    # the wood of coral between them
    encrust(b, [((0, .95, -.25), (0, 1, 0), 'C'), ((.62, .88, -.55), (.4, 1, 0), 'T'), ((-.70, .85, .05), (-.4, 1, .1), 'T'), ((.95, .72, .65), (.8, 1, .1), 'B'), ((-1.15, .64, .85), (-.9, .9, .1), 'c'), ((1.30, .55, -1.2), (1, .9, 0), 'c'), ((-1.30, .55, -1.0), (-1, .8, 0), 'a'), ((1.42, .40, .10), (1, .6, 0), 'a'),
                ((-1.05, .70, -2.8), (-.8, 1, -.2), 'c'), ((.95, .62, -3.2), (.7, 1, -.4), 'g'), ((0, .60, -4.0), (0, 1, -.6), 'C'), ((-.70, .66, 3.0), (-.6, 1, .1), 'b'), ((.85, .55, 2.9), (.8, 1, .1), 'b'), ((-1.45, .30, .1), (-1, .5, 0), 'B')], 9, 1.15)
    for i, z in enumerate((2.3, -.2, -2.6)):        # torpedo mouths, under the water
        for _ in both(b):
            barnacle(b, (1.30 if i != 1 else 1.55, -.45, z), (1, -.25, .3), .34)
    b.add_bone('Torpedo_L', (1.7, -.5, 2.3), (1.9, -.5, 2.7), 'Body')
    b.add_bone('Torpedo_R', (-1.7, -.5, 2.3), (-1.9, -.5, 2.7), 'Body')
    names = [f'F{k + 1}' for k in range(8)]
    feelers(b, [(s * x, -.7, z) for z, x in ((2.4, .9), (.8, 1.2), (-1.0, 1.25), (-2.8, .9)) for s in (1, -1)], 2.0, .15, 8, names=names)
    # what comes out when it takes root
    b.add_bone('Anchors', (0, -.4, 0), (0, -1.4, 0), 'Body')
    b.use('Anchors')
    R = random.Random(8)
    for k in range(16):
        w = 2 * PI * k / 16 + R.uniform(-.1, .1)
        o = V((C_(w) * 1.0, 0, S(w) * 2.2))
        q = V((C_(w), 0, S(w)))
        l = R.uniform(2.0, 3.0)
        curve(b, [o * .95 + V((0, -.30, 0)), o + q * l * .35 + V((0, -.10, 0)), o + q * l * .72 + V((0, -.55, 0)), o + q * l + V((0, -1.15, 0))], [.30, .26, .17, .04], 'tendon', 6)
    B.finish()
    return B.ob, B.rig


def move_reefbreaker(B):
    swim_clips(B, (), .06, 80, feelers_=[f'F{k + 1}' for k in range(8)], roll=.012)


def medusa():
    """Cruiser: the lightning goes from plane to plane."""
    B, b = begin('Medusa', 'CHS0202', (0, 0, 0))
    b.use('Body')
    reefmass(b, 3.3, 2.0, 1.25, 11, 16, 6, 5)
    encrust(b, [((1.25, .45, 1.2), (.9, 1, .3), 'c'), ((-1.30, .45, 1.1), (-.9, 1, .3), 'B'), ((1.35, .42, -1.0), (.9, 1, -.3), 't'), ((-1.25, .45, -1.3), (-.9, 1, -.3), 'c'), ((.35, .52, -2.4), (.2, 1, -.5), 'g'), ((-.4, .5, 2.5), (-.2, 1, .5), 'b'), ((.6, .5, 2.3), (.4, 1, .5), 'b')], 12, 1.0)
    b.add_bone('Bell', (0, .9, 0), (0, 2.6, 0), 'Body')
    b.use('Body')
    curve(b, [(0, .3, 0), (0, .9, 0), (0, 1.5, 0)], [.85, .52, .62], 'tendon', 11)
    b.use('Bell')
    bell(b, (0, 1.65, 0), 2.05, 1.45, 'fungus', 'crystal', 22, 11)
    egg(b, (0, 1.75, 0), .80, 'crystal', (0, 1, 0), 1.1, 12)
    for k in range(6):
        w = 2 * PI * k / 6
        petal(b, w, [(.42, 3.10), (1.20, 2.96), (1.78, 2.40), (2.06, 1.78)], .36, 'iron', .07, team=k % 3 == 0, tip=.12)
    for k in range(7):                  # the rods that call it
        w = 2 * PI * k / 7 + .2
        o = V((C_(w) * (.95 if k else 0), 0, S(w) * (.95 if k else 0)))
        l = 1.55 if k == 0 else .95
        p = o + V((0, 3.02 if k == 0 else 2.72, 0))
        d = (V((0, 1, 0)) + o * .32).normalized()
        b.spike(p, p + d * l * .5, p + d * l, .13, segs=4, n=6)
        b.gem(p + d * l, .16, 'crystal', d=d, long=.9)
        for t in (.35, .62):
            b.gem(p + d * l * t, .15 - .05 * t, 'crystal', d=d, long=.5)
    b.add_bone('Muzzle', (0, 4.7, 0), (0, 5.0, 0), 'Bell')
    b.use('Body')
    n = [f'F{k + 1}' for k in range(9)]
    feelers(b, [(C_(w) * 1.25, .95, S(w) * 1.25) for w in (2 * PI * k / 9 for k in range(9))], 2.6, .13, 13, 'crystal', names=n, back=.1, parent='Bell')
    B.finish()
    return B.ob, B.rig


def move_medusa(B):
    swim_clips(B, (), .06, 72, lambda u, a: {'Bell': [('x', .035 * S(a)), ('z', .035 * C_(a)), ('move', (0, .06 * S(2 * a), 0))]}, [f'F{k + 1}' for k in range(9)], roll=.012)


def remora():
    """Submarine of T2: it holds on to a hull, drinks, and goes wherever that goes."""
    B, b = begin('Remora', 'CHS0204', (0, 0, 0))
    b.use('Body')
    trunk(b, [(1.9, .45, .20, .06), (1.4, .72, .30, .04), (.4, .80, .38, .02), (-.7, .60, .32, .02), (-1.4, .36, .24, .02)], 'flesh', 13)
    # the sucker: a mouth on its back
    b.add_bone('Mouth', (0, .34, .95), (0, .9, .95), 'Body')
    b.use('Mouth')
    ring_ = lambda q, y, n=16: [(C_(2 * PI * j / n) * q * .72, y, .95 + S(2 * PI * j / n) * q) for j in range(n)]
    b.loft([ring_(.95, .16), ring_(1.02, .42), ring_(.94, .60), ring_(.80, .56), ring_(.58, .36)], 'tendon', (False, False))
    b.loft([ring_(.62, .40), ring_(.08, .30)], 'slag', (False, True))
    for r_, n, y, l in ((.80, 13, .54, .26), (.56, 9, .40, .20)):
        for k in range(n):
            w = 2 * PI * k / n
            o = V((C_(w) * .72, 0, S(w)))
            p = V((0, y, .95)) + o * r_
            b.spike(p, p + V((0, l * .7, 0)), p + V((0, l, 0)) - o * l * .8, .055, segs=3, n=4)
    b.use('Body')
    for z, w in ((-.10, .84), (-.70, .66)):
        b.plate((0, .02, z), w, .44, .34, -.04)
    for _ in both(b):
        b.gem((.62, .16, 1.70), .085, 'slag', d=(.8, .4, .5))
        b.spike((.40, .0, 1.80), (.72, -.05, 2.25), (.22, -.08, 2.55), .07, segs=4, n=5)
        seafan(b, (.70, -.04, .30), (1, -.10, -.55), (0, 0, 1), 1.0, 4, 'flesh')
        barnacle(b, (.55, .22, -.25), (.7, 1, 0), .16)
        egg(b, (.52, -.14, .20), .16, 'slag', (1, -.5, 0), .9, 8)
    coral(b, (0, .36, -.95), (0, 1, -.6), .40, .06, 1, 'fungus', 'spore', random.Random(6))
    b.add_bone('Tail1', (0, .02, -1.35), (0, .02, -2.2), 'Body')
    b.add_bone('Tail2', (0, .02, -2.2), (0, .02, -3.1), 'Tail1')
    b.use('Tail1')
    trunk(b, [(-1.30, .36, .24, .02), (-2.25, .20, .17, .02)], 'flesh', 10, (False, False))
    b.plate((0, .02, -1.75), .34, .26, .36, -.05, team=False)
    b.use('Tail2')
    trunk(b, [(-2.20, .21, .18, .02), (-3.0, .06, .06, .02)], 'flesh', 9)
    for s in (1, -1):
        b.loft([[(.015, .02, -2.5), (-.015, .02, -2.5), (0, .04 * s, -2.45)], [(.015, s * .50, -3.05), (-.015, s * .50, -3.05), (0, s * .52, -3.0)], [(.012, s * .78, -3.75), (-.012, s * .78, -3.75), (0, s * .80, -3.7)], [(.012, s * .12, -3.15), (-.012, s * .12, -3.15), (0, s * .12, -3.1)]], 'fungus')
    b.add_bone('Muzzle', (0, -.05, 2.2), (0, -.05, 2.6), 'Body')
    B.finish()
    return B.ob, B.rig


def move_remora(B):
    swim_clips(B, ('Tail1', 'Tail2'), .04, 36, roll=.03)
    B.clip('suck', 24, lambda u: ({'Mouth': [('move', (0, .10 * S(2 * PI * u), 0))], 'Tail1': [('y', .10 * S(2 * PI * u))], 'Tail2': [('y', .18 * S(2 * PI * u - .9))]}, {}))


# ==================================================================== T3 and T4

def conch(b, name, c, L, R0, turns=2.6):
    """A great shell that is a horn: the spiral behind, the mouth forward."""
    c = V(c)
    P_, rad = [], []
    N = 46
    for i in range(N + 1):
        t = i / N
        a = turns * 2 * PI * (1 - t)
        q = R0 * (.10 + 1.05 * t ** 1.25)
        P_.append(c + V((.42 * R0 * (1 - t) * 1.1, S(a) * q * (1 - .15 * t) + .12 * R0, -C_(a) * q - .4 * R0)))
        rad.append(R0 * (.05 + .62 * t ** 1.35))
    d = V((0, .10, 1)).normalized()
    e = P_[-1]
    for i in range(1, 7):               # it opens like a trumpet
        t = i / 6
        P_.append(e + d * L * t + V((0, .12 * L * t * t, 0)))
        rad.append(R0 * (.67 + .10 * t + .38 * t ** 3))
    vine(b, P_, rad, 'bone', 14, up=(1, 0, 0), caps=(True, False))
    M = P_[-1]
    dd = (P_[-1] - P_[-2]).normalized()
    X, Y, _ = b.frame(dd)
    ring_ = lambda q, t: [M + dd * t + (X * C_(w) + Y * S(w)) * q * R0 for w in (2 * PI * j / 14 for j in range(14))]
    b.loft([ring_(1.15, 0), ring_(1.26, .06 * R0), ring_(1.02, .02 * R0), ring_(.72, -.55 * R0)], 'flesh', (False, False))
    b.loft([ring_(.74, -.5 * R0), ring_(.10, -.8 * R0)], 'crystal', (False, True))
    for j in range(11):
        w = 2 * PI * j / 11
        o = X * C_(w) + Y * S(w)
        b.spike(M + o * 1.16 * R0, M + o * 1.42 * R0 + dd * .12 * R0, M + o * 1.50 * R0 + dd * .55 * R0, .12 * R0, segs=4, n=6)
    for i in range(8, len(P_) - 2, 4):  # knobs along the back of the spiral
        t = (P_[i + 1] - P_[i - 1]).normalized()
        o = (P_[i] - (c + V((0, .12 * R0, -.4 * R0)))).normalized() if i < N else V((0, 1, 0))
        o = (o - t * o.dot(t)).normalized()
        b.spike(P_[i] + o * rad[i] * .9, P_[i] + o * rad[i] * 1.35, P_[i] + o * rad[i] * 1.7 - t * rad[i] * .4, rad[i] * .26, segs=3, n=5)
    return M, dd


def maelstrom():
    """T3, from very far: it blows, and where it falls the sea opens."""
    B, b = begin('Maelstrom', 'CHS0302', (0, 0, 0))
    b.use('Body')
    top = reefmass(b, 6.6, 3.5, 2.5, 17, 34, 9, 8)
    for a, l in ((-1.2, 2.2), (-.7, 3.0), (-.25, 3.6), (.2, 3.7), (.65, 3.1), (1.15, 2.3)):
        u = V((S(a), .28, C_(a))).normalized()
        p = V((S(a) * 2.4, .3, 4.6 + C_(a) * 1.2))
        b.spike(p, p + u * l * .55 + V((0, -.1, 0)), p + u * l + V((0, .9, 0)), .50, segs=6, n=7)
    # the horn: it turns whole
    b.add_bone('Yaw', (0, 1.4, -.6), (0, 2.5, -.6), 'Body')
    b.add_bone('Pitch', (0, 3.5, -.6), (0, 3.5, .8), 'Yaw')
    b.use('Yaw')
    b.loft([_ring((0, -.6), q, y, 16) for q, y in ((2.7, .9), (2.3, 1.7), (1.75, 2.1), (1.95, 2.6))], 'flesh', (False, True))
    for j in range(9):
        w = 2 * PI * j / 9
        petal(b, w, [(1.75, 1.2), (2.65, 1.7), (2.55, 2.7), (2.05, 3.5)], .72, 'iron', .12, team=j % 3 == 0, c=(0, -.6), tip=.2)
    b.use('Pitch')
    M, dd = conch(b, 'Horn', (0, 4.1, -.5), 3.6, 2.15)
    b.add_bone('Muzzle', M + dd * .3, M + dd * .9, 'Pitch')
    b.use('Body')
    encrust(b, [((1.3, 1.15, 3.6), (.5, 1, .3), 'C'), ((-1.4, 1.10, 3.4), (-.6, 1, .2), 'T'), ((2.2, .75, 2.9), (1, .8, .2), 'B'), ((-2.4, .70, 2.6), (-1, .8, .2), 'a'), ((0, 1.25, -4.4), (0, 1, -.2), 'C'), ((1.2, 1.15, -3.6), (.5, 1, -.2), 'T'), ((-1.3, 1.15, -3.8), (-.5, 1, -.2), 'C'), ((2.0, .85, -4.2), (.9, .9, -.2), 'c'), ((-2.2, .80, -3.0), (-1, .9, 0), 'B'),
                ((.6, .9, -5.6), (.3, 1, -.5), 'g'), ((-.7, .85, -5.9), (-.3, 1, -.6), 'c'), ((2.75, .45, .6), (1, .5, 0), 'a'), ((-2.8, .45, -.8), (-1, .5, 0), 'a'), ((2.7, .40, -1.6), (1, .5, 0), 'B')], 19, 1.55)
    for i, z in enumerate((3.4, .6, -2.2)):
        for _ in both(b):
            barnacle(b, (2.55 if i != 1 else 2.85, -.65, z), (1, -.25, .2), .50)
    b.add_bone('Torpedo_L', (3.2, -.7, 3.4), (3.4, -.7, 3.8), 'Body')
    b.add_bone('Torpedo_R', (-3.2, -.7, 3.4), (-3.4, -.7, 3.8), 'Body')
    feelers(b, [(s * x, -1.2, z) for z, x in ((3.8, 1.6), (1.4, 2.2), (-1.2, 2.3), (-3.8, 1.8)) for s in (1, -1)], 3.0, .24, 21, names=[f'F{k + 1}' for k in range(8)])
    B.finish()
    return B.ob, B.rig


def move_maelstrom(B):
    swim_clips(B, (), .08, 90, feelers_=[f'F{k + 1}' for k in range(8)], roll=.008)


def atoll():
    """Heavy cruiser: a ring of reef with light in the middle, and a wood of parasols over the fleet."""
    B, b = begin('Atoll', 'CHS0303', (0, 0, 0))
    b.use('Body')
    n, m = 26, 9
    rows = []
    for k in range(n + 1):              # the ring, open in front
        a = PI / 2 + .30 + (2 * PI - .60) * k / n
        q = 3.1 + .18 * S(5 * a)
        g = (.95 + .16 * S(3 * a + 1)) * (1 if 1 < k < n - 1 else .72 if k in (1, n - 1) else .30)
        rows.append([(C_(a) * (q + C_(w) * g), S(w) * g * (.75 if S(w) > 0 else 1.0), S(a) * (q + C_(w) * g) * 1.12) for w in (2 * PI * j / m for j in range(m))])
    b.loft(rows, 'flesh')
    b.loft([[(C_(a) * r_, y, S(a) * r_ * 1.12) for a in (2 * PI * j / 20 for j in range(20))] for r_, y in ((2.5, -.02), (1.4, -.10), (.2, -.14))], 'spore', (False, True))
    for k in range(7):
        a = PI / 2 + .75 + (2 * PI - 1.5) * k / 6
        u = V((C_(a), 0, S(a) * 1.12))
        b.lame(u * 3.95 + V((-S(a) * .8, .25, C_(a) * .8)), u * 3.95 + V((S(a) * .8, .25, -C_(a) * .8)), .62, .34, .06, up=(C_(a), .7, S(a)), stripe=k % 3 == 0)
    b.add_bone('Caps', (0, 1.5, 0), (0, 3, 0), 'Body')
    b.use('Caps')
    for a, r_, h, k in ((-1.57, 2.9, 4.3, 1.75), (.05, 3.05, 3.3, 1.35), (3.09, 3.05, 3.4, 1.40), (-.75, 3.2, 2.5, .95), (3.9, 3.15, 2.6, 1.0)):
        p = V((C_(a) * r_, .4, S(a) * r_ * 1.12))
        t = V((p.x * .72, h, p.z * .72))
        curve(b, [p, p.lerp(t, .5) + V((p.x * .10, .1, p.z * .10)), t], [.34 * k, .24 * k, .20 * k], 'fungus', 9)
        shroom(b, t, 1.35 * k, .75 * k, (p.x * .06, 1, p.z * .06), .1, 18)
        for j in range(8):
            w = 2 * PI * j / 8
            bead(b, [t + V((C_(w) * 1.2 * k, .05, S(w) * 1.2 * k)), t + V((C_(w) * 1.28 * k, -.35 * k, S(w) * 1.28 * k)), t + V((C_(w) * 1.18 * k, -.85 * k, S(w) * 1.18 * k))], .028 * k, (.55, 1), 'fungus', 'spore')
    b.use('Body')
    for i, (a, r_) in enumerate(((.62, 3.0), (2.52, 3.0), (-2.2, 3.1), (-.95, 3.1))):    # leeches ready to go
        p = V((C_(a) * r_, .55, S(a) * r_ * 1.12))
        u = V((C_(a) * .4, 1, S(a) * .4)).normalized()
        cell(b, p + u * .2, u, .42, .95, 'slag', 'tendon', 8)
        for j in range(6):
            w = 2 * PI * j / 6
            X, Y, _ = b.frame(u, (0, 0, 1))
            o = X * C_(w) + Y * S(w)
            b.spike(p + u * 1.05 + o * .40, p + u * 1.35 + o * .62, p + u * 1.75 + o * .35, .09, segs=4, n=5)
        b.add_bone(f'Muzzle{i + 1}', p + u * 1.5, p + u * 1.9, 'Body')
    encrust(b, [((C_(a) * r_, .55, S(a) * r_ * 1.12), (C_(a) * .6, 1, S(a) * .6), k) for a, r_, k in ((.35, 3.5, 'c'), (1.05, 3.1, 'B'), (2.1, 3.1, 'c'), (2.85, 3.6, 'a'), (3.45, 3.5, 'T'), (4.3, 3.4, 'C'), (4.95, 3.4, 'T'), (5.7, 3.5, 'c'), (-.35, 3.6, 'b'), (1.25, 3.3, 't'))], 23, 1.25)
    feelers(b, [(C_(a) * 3.0, -.7, S(a) * 3.3) for a in (.4, 1.2, 2.0, 2.8, 3.6, 4.4, 5.2, 6.0)], 2.6, .20, 24, names=[f'F{k + 1}' for k in range(8)], back=0)
    B.finish()
    return B.ob, B.rig


def move_atoll(B):
    swim_clips(B, (), .07, 90, lambda u, a: {'Caps': [('x', .015 * S(a)), ('z', .015 * C_(a))]}, [f'F{k + 1}' for k in range(8)], roll=.008)


def abyssal():
    """Submarine of T3: a trench with three seeds in its back."""
    B, b = begin('Abyssal', 'CHS0304', (0, 0, 0))
    b.use('Body')
    hulk(b, [(5.6, .35, .28, .25, .05), (4.6, 1.05, .65, .62, .02), (2.6, 1.55, .95, 1.0, 0), (0, 1.70, 1.05, 1.12, 0), (-2.4, 1.40, .92, .95, 0), (-4.0, .85, .62, .60, 0)], seed=29, n=16, lump=.07)
    for z, w, h in ((3.6, 1.42, .92), (-3.1, 1.32, .90)):
        b.plate((0, .02, z), w, h, .70, -.03, team=True)
    for i, z in enumerate((1.95, .05, -1.75)):      # the cradles
        r_ = (.78, .86, .74)[i]
        b.loft([_ring((0, z), q * r_, y, 14) for q, y in ((1.28, .62), (1.20, 1.10), (1.02, 1.22), (.90, 1.05), (.80, .80))], 'tendon', (False, False))
        seedbody(b, V((0, 1.02, z)), r_ * .74, 40)
        b.add_bone(f'Seed{i + 1}', (0, 1.1, z), (0, 1.9, z), 'Body')
        for j in range(7):
            w = 2 * PI * j / 7 + .2
            o = V((C_(w), 0, S(w)))
            b.spike(V((0, 1.10, z)) + o * r_ * 1.15, V((0, 1.62, z)) + o * r_ * 1.42, V((0, 2.10, z)) + o * r_ * .72, .13, segs=5, n=6)
    skull(b, [(5.0, .62, .42, .20), (5.8, .78, .50, .12), (6.8, .44, .32, -.10), (7.6, .14, .12, -.36)], (0, 3), 'bone')
    for _ in both(b):
        for z, x, r in ((5.85, .68, .12), (6.2, .58, .095)):
            b.gem((x, .30 - (z - 5.8) * .3, z), r, 'slag', d=(.85, .35, .4))
        for z, l in ((6.3, .7), (6.6, .55), (6.9, .42)):          # teeth of the deep
            b.spike((.36 - (z - 6.3) * .2, -.10, z), (.46, -.40 * l, z + .25), (.18, .75 * l, z + .55), .075, segs=4, n=5)
        for z, x in ((2.6, 1.55), (.2, 1.70), (-2.2, 1.45)):
            barnacle(b, (x, -.10, z), (1, .1, .1), .30)
        seafan(b, (1.45, -.10, 1.4), (1, -.12, -.65), (0, 0, 1), 1.7, 5, 'flesh')
        seafan(b, (1.10, -.05, -2.6), (1, -.10, -.75), (0, 0, 1), 1.2, 3, 'flesh')
    curve(b, [(0, .62, 5.4), (0, 1.75, 5.7), (0, 2.25, 6.6), (0, 1.95, 7.5)], [.11, .075, .055, .035], 'tendon', 5)
    egg(b, (0, 1.80, 7.6), .24, 'spore', (0, 0, 1), 1.0, 9)
    encrust(b, [((1.05, .72, 3.0), (.8, 1, .1), 'c'), ((-1.10, .70, 2.9), (-.8, 1, .1), 'b'), ((1.35, .62, -.8), (1, .9, 0), 'c'), ((-1.35, .60, -.9), (-1, .9, 0), 'a'), ((.45, .70, -3.8), (.3, 1, -.5), 'c'), ((-.50, .66, -3.6), (-.4, 1, -.4), 't')], 31, 1.1)
    b.add_bone('Tail1', (0, 0, -3.9), (0, 0, -5.4), 'Body')
    b.add_bone('Tail2', (0, 0, -5.4), (0, 0, -7.0), 'Tail1')
    b.use('Tail1')
    trunk(b, [(-3.85, .86, .62, 0), (-5.45, .48, .40, 0)], 'flesh', 13, (False, False))
    b.plate((0, .0, -4.65), .80, .60, .65, -.04, team=False)
    b.use('Tail2')
    trunk(b, [(-5.40, .50, .42, 0), (-7.0, .14, .14, 0)], 'flesh', 11)
    for s in (1, -1):
        b.loft([[(.03, 0, -5.9), (-.03, 0, -5.9), (0, .06 * s, -5.8)], [(.03, s * .95, -7.0), (-.03, s * .95, -7.0), (0, s * 1.0, -6.9)], [(.02, s * 1.55, -8.5), (-.02, s * 1.55, -8.5), (0, s * 1.6, -8.4)], [(.02, s * .24, -7.3), (-.02, s * .24, -7.3), (0, s * .24, -7.2)]], 'fungus')
    b.add_bone('Muzzle', (0, -.2, 7.0), (0, -.2, 7.6), 'Body')
    B.finish()
    return B.ob, B.rig


def move_abyssal(B):
    swim_clips(B, ('Tail1', 'Tail2'), .06, 60, roll=.012)


def sucker(b, p, u, r, glow='flesh', mat='fungus'):
    """A barnacle for when there are hundreds of them."""
    p = V(p)
    X, Y, Z = b.frame(u, (0, 0, 1) if abs(V(u).normalized().y) > .9 else (0, 1, 0))
    ring_ = lambda q, h: [p + (X * C_(w) + Y * S(w)) * q * r + Z * h * r for w in (2 * PI * j / 5 for j in range(5))]
    b.loft([ring_(.95, -.1), ring_(.62, .85)], mat, (False, False))
    b.loft([ring_(.62, .85), ring_(.05, .45)], glow, (False, True))


def tentacle(b, P_, r, mat='tendon', suck='fungus', inside=None, n=9, tip=.10, hooks=False, fine=3):
    """An arm of the sea: thick, with suckers on the inner side."""
    P_ = smooth(P_, fine)
    N = len(P_) - 1
    rad = [r * (1 - (1 - tip) * (i / N) ** 1.15) for i in range(N + 1)]
    vine(b, P_, rad, mat, n)
    for i in range(1, N):
        d = (P_[i + 1] - P_[i - 1]).normalized()
        o = V(inside(P_[i])) if inside else V((0, 1, 0))
        o = (o - d * o.dot(d))
        if o.length < .05:
            continue
        o.normalize()
        s = d.cross(o)
        for k in (.34, -.34):
            q = P_[i] + (o + s * k * 1.6).normalized() * rad[i] * .92
            sucker(b, q, o + s * k, rad[i] * .36, 'slag' if i % 3 == 0 else 'flesh', suck)
        if hooks and i > N * .55:
            b.spike(P_[i] + o * rad[i] * .8, P_[i] + o * rad[i] * 1.7, P_[i] + o * rad[i] * 1.9 - d * rad[i] * 1.2, rad[i] * .28, segs=3, n=4)
        if i % 2 == 0:
            b.lame(P_[i] - o * rad[i] * .75 - d * rad[i] * .8, P_[i] - o * rad[i] * .75 + d * rad[i] * .8, rad[i] * .95, rad[i] * .42, rad[i] * .10, up=-o, stripe=i % 4 == 0)
    return P_


def strangler():
    """T3, from very close: a knot of arms around a mouth, full of roe."""
    B, b = begin('Strangler', 'CHS0305', (0, 0, 0))
    b.use('Body')
    reefmass(b, 4.7, 2.75, 1.9, 37, 22, 5, 5)
    # the mouth, on the front of the heap
    c, d = V((0, 1.15, 2.1)), V((0, .55, 1)).normalized()
    X, Y, Z = b.frame(d)
    ring_ = lambda q, t, n=16: [c + d * t + (X * C_(w) + Y * S(w)) * q for w in (2 * PI * j / n for j in range(n))]
    b.loft([ring_(1.55, -.7), ring_(1.62, .05), ring_(1.42, .45), ring_(1.10, .40), ring_(.75, -.25)], 'flesh', (False, False))
    b.loft([ring_(.80, -.18), ring_(.1, -.45)], 'slag', (False, True))
    for q, n, l, r_ in ((1.28, 15, 1.0, .15), (.98, 11, .72, .12)):
        for k in range(n):
            w = 2 * PI * k / n
            o = X * C_(w) + Y * S(w)
            b.spike(c + o * q + d * .40, c + o * q * 1.02 + d * (.40 + l * .7), c + o * q * .45 + d * (.40 + l), r_, segs=4, n=5)
    for z, w, h in ((-.6, 2.35, 1.30), (-2.0, 2.05, 1.22), (-3.3, 1.45, .92)):
        b.plate((0, .05, z), w, h, .78, -.02, team=z != -2.0)
    R = random.Random(38)               # the roe
    for k in range(16):
        a = R.uniform(0, 2 * PI)
        z = R.uniform(-3.4, 1.0)
        x = (1.8 + .35 * R.random()) * (1 if C_(a) > 0 else -1) * (1 - .10 * abs(z + 1) / 2)
        egg(b, (x, .55 + R.uniform(-.25, .55), z), R.uniform(.20, .36), 'slag', (x * .4, 1, 0), 1.05, 8)
    encrust(b, [((0, 1.30, -.2), (0, 1, -.1), 'C'), ((.8, 1.2, -1.3), (.4, 1, -.1), 'c'), ((-.8, 1.2, -1.2), (-.4, 1, -.1), 'T'), ((0, 1.05, -2.9), (0, 1, -.3), 'C'), ((.6, .7, -4.0), (.3, 1, -.5), 'c')], 39, 1.3)
    # the arms: they rise out of the water, and hold
    for i, (z, w0) in enumerate(((2.4, .45), (.6, .05), (-1.4, -.30), (-3.0, -.60))):
        for n in both(b):
            k = f'Arm{i + 1}_{n}'
            u = V((C_(w0), 0, S(w0)))
            p = V((1.7 - .25 * (i == 3), -.10, z))
            b.add_bone(k, p, p + u * 2 + V((0, .8, 0)), 'Body')
            b.add_bone(k + 't', p + u * 2.4 + V((0, 1.35, 0)), p + u * 2.6 + V((0, 2.6, 0)), k)
            b.use(k)
            in_ = lambda q: (-(q.x - 0) * .4, 1.0, (0 - q.z) * .15)
            P_ = [p, p + u * .95 + V((0, .05, 0)), p + u * 1.85 + V((0, .60, 0)), p + u * 2.40 + V((0, 1.35, 0))]
            tentacle(b, P_, .52, inside=in_, tip=.66, n=8)
            b.use(k + 't')
            P2 = [p + u * 2.36 + V((0, 1.28, 0)), p + u * 2.70 + V((0, 2.30, 0)), p + u * 2.35 + V((0, 3.30, .1)), p + u * 1.50 + V((0, 3.85, .2)), p + u * .75 + V((0, 3.55, .25))]
            tentacle(b, P2, .36, inside=lambda q: (-(q.x) * .8, -.2, 0), tip=.20, hooks=True, n=7, fine=2)
    b.use('Body')
    b.add_bone('Muzzle', c + d * 1.0, c + d * 1.5, 'Body')
    feelers(b, [(1.2, -1.0, 1.8), (-1.2, -1.0, 1.8), (1.4, -1.1, -1.8), (-1.4, -1.1, -1.8)], 2.4, .20, 40, names=['F1', 'F2', 'F3', 'F4'])
    B.finish()
    return B.ob, B.rig


def move_strangler(B):
    arms = [f'Arm{i}_{n}' for i in (1, 2, 3, 4) for n in ('L', 'R')]
    def wave(u, a, k=1.0):
        m = {}
        for i, n in enumerate(arms):
            s = 1 if n.endswith('L') else -1
            m[n] = [('z', s * k * .10 * S(a + i * .8)), ('y', k * .10 * C_(a + i * 1.1))]
            m[n + 't'] = [('z', s * k * .16 * S(a + i * .8 - .7)), ('x', k * .10 * S(a + i))]
        return m
    swim_clips(B, (), .07, 72, wave, ['F1', 'F2', 'F3', 'F4'], roll=.012)
    def grab(u):
        a = 2 * PI * u
        f = S(PI * min(1, u / .3) / 2) * (1 if u < .8 else max(0, 1 - (u - .8) / .2))
        m = {'Body': [('x', -.05 * f), ('move', (0, .08 * S(6 * PI * u) * f, .3 * f))]}
        for i, n in enumerate(arms):
            s = 1 if n.endswith('L') else -1
            m[n] = [('y', -s * (.75 - .18 * (i // 2)) * f), ('z', -s * .15 * f)]
            m[n + 't'] = [('z', s * .55 * f + .06 * S(8 * a + i) * f), ('x', .30 * f)]
        return m, {}
    B.clip('grab', 60, grab, step=2)


def kraken():
    """T4: what lives at the bottom. Its arms come up on their own (KrakenArm)."""
    B, b = begin('Kraken', 'CHS0401', (0, 1.5, 0))
    b.use('Body')
    # the mantle: a mountain of reef, leaning back
    hulk(b, [(3.2, 1.9, 1.5, 1.3, 1.4), (1.8, 3.2, 2.9, 1.7, 1.6), (-.2, 3.9, 4.1, 1.9, 1.9), (-2.6, 3.9, 4.7, 1.9, 2.3), (-5.2, 3.2, 4.2, 1.7, 3.0), (-7.4, 2.0, 2.7, 1.4, 3.9), (-9.0, .8, 1.1, .8, 4.6), (-9.8, .2, .3, .2, 4.9)], seed=43, n=20, lump=.09)
    for z, w, h, y in ((-.6, 3.85, 4.2, 1.9), (-2.9, 3.85, 4.75, 2.3), (-5.1, 3.2, 4.25, 3.0), (-7.0, 2.2, 2.95, 3.8)):
        b.plate((0, y, z), w, h, 1.15, .10, team=z in (-2.9, -7.0))
    b.add_bone('Head', (0, 1.8, 2.8), (0, 1.7, 5), 'Body')
    b.use('Head')
    skull(b, [(2.2, 2.0, 1.5, 2.3), (3.8, 2.5, 1.6, 2.0), (5.6, 1.6, 1.05, 1.4), (7.0, .6, .5, .7)], (0, 3), 'bone')
    for _ in both(b):
        for x, y, z, r in ((2.15, 2.9, 3.9, .46), (1.85, 2.45, 4.8, .34), (1.45, 2.05, 5.5, .25)):
            b.gem((x, y, z), r, 'slag', d=(.85, .35, .5))
        b.spike((1.3, .75, 5.6), (2.5, .2, 7.0), (.6, -.3, 8.2), .42, segs=6, n=7)
        b.spike((.75, .55, 6.2), (1.4, .0, 7.2), (.25, -.35, 7.9), .28, segs=5, n=6)
        b.spike((1.9, 3.6, 2.6), (3.6, 5.2, 2.0), (4.2, 6.0, -.6), .52, segs=6, n=7)
    b.use('Body')
    encrust(b, [((0, 6.6, -2.2), (0, 1, .1), 'C'), ((1.6, 6.2, -2.8), (.4, 1, 0), 'T'), ((-1.7, 6.1, -2.0), (-.4, 1, .1), 'T'), ((2.8, 4.6, -1.0), (.9, .8, .1), 'C'), ((-2.9, 4.5, -1.4), (-.9, .8, 0), 'C'), ((2.7, 5.2, -4.2), (.8, 1, -.1), 'c'), ((-2.6, 5.4, -4.4), (-.8, 1, -.1), 'B'), ((0, 7.0, -4.8), (0, 1, -.2), 'C'), ((.8, 6.6, -6.4), (.3, 1, -.3), 'T'), ((-.9, 6.4, -6.6), (-.3, 1, -.3), 'c'),
                ((3.5, 2.9, -.6), (1, .5, .1), 'a'), ((-3.6, 2.8, -2.6), (-1, .5, 0), 'a'), ((3.6, 3.4, -3.4), (1, .5, 0), 'B'), ((0, 5.3, .8), (0, 1, .4), 'c')], 44, 2.4)
    names = []
    for i, a in enumerate((.50, 1.05, 2.09, 2.64, -.10, 3.24, -.70, 3.84)):     # the stumps, always moving
        u = V((C_(a), 0, S(a)))
        n = f'Arm{i + 1}'
        names.append(n)
        p = V((C_(a) * 2.6, .7, S(a) * 2.2 + 1.0))
        b.add_bone(n, p, p + u * 3, 'Body')
        b.use(n)
        tentacle(b, [p - u * .6, p + u * 1.6 + V((0, .35, 0)), p + u * 3.6 + V((0, -.35, 0)), p + u * 5.4 + V((-u.z * .9, .45, u.x * .9)), p + u * 6.8 + V((-u.z * 2.2, 1.5, u.x * 2.2)), p + u * 7.2 + V((-u.z * 3.6, 2.7, u.x * 3.6))], .95, inside=lambda q: (0, 1, 0), n=10, tip=.10)
    b.use('Body')
    b.add_bone('Muzzle', (0, 1.2, 7.0), (0, 1.2, 8.0), 'Head')
    B.finish()
    return B.ob, B.rig


def move_kraken(B):
    def fn(u):
        a = 2 * PI * u
        return {'Body': [('move', (0, .12 * S(a), 0)), ('x', .015 * S(a))], 'Head': [('x', .04 * S(a - .6)), ('y', .06 * S(a))], **{f'Arm{k + 1}': [('y', .16 * S(a + k * .8)), ('x', .07 * S(a + k * 1.2)), ('z', .07 * C_(a + k * 1.2))] for k in range(8)}}, {}
    B.clip('idle', 90, fn, step=3)


def krakenarm():
    """One of the arms of the Kraken, out of the water next to its prey."""
    B, b = begin('KrakenArm', 'CHS9001', (0, 0, 0))
    seg = [V((0, -3.0, 0)), V((0, 1.2, -.35)), V((0, 4.0, -.75)), V((0, 6.6, -.45)), V((0, 8.6, .9)), V((0, 9.5, 2.9)), V((0, 9.0, 4.6))]
    names = ['Body', 'A2', 'A3', 'A4']
    P_ = smooth(seg, 3)
    N = len(P_) - 1
    rad = [1.15 * (1 - .84 * (i / N) ** 1.2) for i in range(N + 1)]
    cuts = [0, 6, 10, 14, N]
    for j in range(1, 4):
        b.add_bone(names[j], P_[cuts[j]], P_[cuts[j] + 1], names[j - 1])
    x = None
    rings = []
    for i, p in enumerate(P_):
        d = (P_[min(i + 1, N)] - P_[max(i - 1, 0)]).normalized()
        x = V((1, 0, 0))
        y = d.cross(x)
        rings.append([p + (x * C_(w) + y * S(w)) * rad[i] for w in (2 * PI * k / 12 for k in range(12))])
    for j in range(4):
        b.use(names[j])
        b.loft(rings[cuts[j]:cuts[j + 1] + 1], 'tendon', (j == 0, j == 3))
        for i in range(max(1, cuts[j]), cuts[j + 1]):
            d = (P_[i + 1] - P_[i - 1]).normalized()
            o = V((0, d.z, -d.y)) if V((0, d.z, -d.y)).z > 0 else V((0, -d.z, d.y))      # towards the prey
            for k in (.42, -.42):
                barnacle(b, P_[i] + (o + V((k * 1.4, 0, 0))).normalized() * rad[i] * .92, o + V((k, 0, 0)), rad[i] * .34, 'slag' if i % 3 == 0 else 'flesh', 'fungus')
            if i % 2 == 0:
                b.lame(P_[i] - o * rad[i] * .72 - d * rad[i] * .8, P_[i] - o * rad[i] * .72 + d * rad[i] * .8, rad[i] * 1.05, rad[i] * .46, rad[i] * .10, up=-o, stripe=i % 4 == 0)
            else:
                b.spike(P_[i] - o * rad[i] * .9, P_[i] - o * rad[i] * 1.5, P_[i] - o * rad[i] * 1.8 - d * rad[i] * .7, rad[i] * .22, segs=3, n=5)
            if i > 13:
                b.spike(P_[i] + o * rad[i] * .8, P_[i] + o * rad[i] * 2.0, P_[i] + o * rad[i] * 2.2 - d * rad[i] * 1.4, rad[i] * .36, 'iron', segs=3, n=5)
    b.use('Body')
    encrust(b, [((.9, .8, -.6), (.8, .8, -.5), 'c'), ((-.8, 1.8, -.8), (-.7, .8, -.6), 'B'), ((0, 3.0, -1.4), (0, .7, -1), 'c')], 47, 1.4)
    b.add_bone('Muzzle', P_[-1], P_[-1] + V((0, -.4, .3)), 'A4')
    B.finish()
    return B.ob, B.rig


def move_krakenarm(B):
    B.clip('idle', 60, lambda u: ({'Body': [('z', .05 * S(2 * PI * u))], 'A2': [('x', .07 * S(2 * PI * u)), ('z', .08 * C_(2 * PI * u))], 'A3': [('x', .10 * S(2 * PI * u - .8)), ('z', .10 * C_(2 * PI * u - .8))], 'A4': [('x', .16 * S(2 * PI * u - 1.6))]}, {}), step=2)
    def slam(u):
        k, h = swing(u, .45, .60)
        return {'Body': [('x', -.14 * k + .22 * h)], 'A2': [('x', -.22 * k + .42 * h)], 'A3': [('x', -.28 * k + .46 * h)], 'A4': [('x', -.40 * k + .40 * h)]}, {}
    B.clip('slam', 40, slam)
    def rise(u):
        q = 1 - (1 - min(1, u / .8)) ** 2
        return {'Body': [('move', (0, -12 * (1 - q), 0))], 'A2': [('x', .30 * (1 - q))], 'A3': [('x', .5 * (1 - q))], 'A4': [('x', .9 * (1 - q))]}, {}
    B.clip('rise', 30, rise)


# ==================================================================== buildings of the water

def reef(stage=1):
    """The pit of those that swim: a harbour of ribs around a pool."""
    B, b = begin('Reef' + ('' if stage == 1 else str(stage)), {1: 'CHB0103', 2: 'CHB0203', 3: 'CHB0303'}[stage], (0, 0, 0))
    b.use('Body')
    k = (1.0, 1.12, 1.25)[stage - 1]
    n, m = 30, 10
    rows = []
    for i in range(n + 1):              # a horseshoe, open to where they leave
        a = PI / 2 + .62 + (2 * PI - 1.24) * i / n
        q = 4.6 * k * (1 + .04 * S(5 * a))
        g = (1.05 + .20 * S(3 * a + 1) + .15 * stage) * (1 if 1 < i < n - 1 else .75 if i in (1, n - 1) else .35)
        rows.append([(C_(a) * (q + C_(w) * g), S(w) * g * (.85 if S(w) > 0 else 1.6), S(a) * (q * 1.12 + C_(w) * g)) for w in (2 * PI * j / m for j in range(m))])
    b.loft(rows, 'flesh')
    b.loft([[(C_(a) * r_ * k, y, S(a) * r_ * k * 1.12) for a in (2 * PI * j / 22 for j in range(22))] for r_, y in ((3.9, -.50), (2.4, -.72), (.3, -.90))], 'tendon', (False, True))
    R = random.Random(56 + stage)
    for i in range(16 + 7 * stage):     # what is about to leave
        a, q = 2.39996 * i, 3.4 * k * math.sqrt((i + .5) / (16 + 7 * stage))
        egg(b, (C_(a) * q, -.45, S(a) * q * 1.1), R.uniform(.26, .50) * k, 'slag' if i % 3 else 'spore', (0, 1, 0), .8, 9)
    c = 5 + stage
    for i in range(c):                  # the ribs that close over it
        a = PI / 2 + 1.0 + (2 * PI - 2.0) * i / (c - 1)
        u = V((C_(a), 0, S(a) * 1.12))
        H = (3.2 + .9 * stage) * (.75 + .35 * S(PI * i / (c - 1)))
        b.spike(u * 4.7 * k + V((0, .4, 0)), u * 6.0 * k + V((0, H, 0)), u * 2.4 * k + V((0, H * 1.12, 0)), .42 * k, segs=9, n=7, up=(-u.z, 0, u.x))
        petal(b, math.atan2(u.z, u.x), [(4.5 * k, .55), (5.5 * k, 1.1), (5.7 * k, 2.1), (5.4 * k, 2.9)], .72, 'iron', .12, team=i % 3 == 1, tip=.2)
    spots = []
    kinds = 'CTcBaCtgcTBC'
    for i in range(8 + 3 * stage):
        a = PI / 2 + .85 + (2 * PI - 1.7) * (i + .5) / (8 + 3 * stage)
        q = (4.9 if i % 2 else 4.2) * k
        spots.append(((C_(a) * q, .85, S(a) * q * 1.12), (C_(a) * (.6 if i % 2 else -.4), 1, S(a) * (.6 if i % 2 else -.4)), kinds[i % 12]))
    encrust(b, spots, 50 + stage, 1.5)
    if stage > 1:
        for a, h in ((-1.57, 3.2), (-.7, 2.4), (3.84, 2.5))[:1 + stage - 1 + (stage == 3)]:
            p = V((C_(a) * 5.0 * k, .6, S(a) * 5.0 * k * 1.12))
            curve(b, [p, p + V((0, h * .5, 0)), p * .92 + V((0, h, 0))], [.46, .34, .30], 'fungus', 9)
            shroom(b, p * .92 + V((0, h, 0)), 1.5, .7, (0, 1, 0), .1, 16)
    if stage == 3:
        bell(b, (0, 5.4, -4.6 * k), 1.7, 1.3, 'fungus', 'spore', 18, 9)
        curve(b, [(0, .8, -5.2 * k), (0, 3.2, -5.4 * k), (0, 5.6, -4.6 * k)], [.55, .36, .40], 'tendon', 9)
    b.add_bone('Nest', (0, -.3, 0), (0, .5, 0), 'Body')
    feelers(b, [(C_(a) * 5.0 * k, -.9, S(a) * 5.0 * k * 1.12) for a in (0, .8, 2.3, 3.1, 4.0, 4.7, 5.4)], 3.0, .28, 53, names=[f'F{j + 1}' for j in range(7)], back=0)
    B.finish()
    return B.ob, B.rig


def move_reef(B):
    B.clip('idle', 90, lambda u: ({f'F{k + 1}': [('x', .10 * S(2 * PI * u + k)), ('z', .10 * C_(2 * PI * u + k))] for k in range(7)}, {}), step=3)


def polyp(stage=3, ident=None):
    """T1 against what swims: it floats, and grows with what it kills: more heads and more coral."""
    B, b = begin('Polyp', ident or 'CHB2109', (0, 0, 0))
    b.use('Body')
    b.loft([_ring((0, 0), q, y, 15, .06, 1) for q, y in ((.30, -.75), (.95, -.55), (1.30, -.10), (1.22, .28), (.80, .50), (.45, .46))], 'flesh', (True, True))
    for j in range(7):
        w = 2 * PI * j / 7
        petal(b, w, [(.85, .45), (1.32, .30), (1.62, -.10), (1.50, -.50)], .40, 'iron', .07, team=j % 3 == 0, tip=.15)
    b.add_bone('Yaw', (0, .3, 0), (0, .9, 0), 'Body')
    b.add_bone('Pitch', (0, .75, 0), (0, .75, .8), 'Yaw')
    b.use('Yaw')
    b.loft([_ring((0, 0), q, y, 11) for q, y in ((.62, .30), (.50, .62), (.58, .85))], 'tendon', (False, True))
    for i, (x, y) in enumerate(((0, 1.45), (.44, .95), (-.44, .95))):
        n = f'Head{i + 1}'
        b.add_bone(n, (x, y, -.1), (x, y, .6), 'Pitch')
        b.use(n)
        if i == 0:
            curve(b, [(0, .75, -.1), (0, 1.1, -.35), (0, 1.42, -.2)], [.34, .28, .30], 'tendon', 8)
        marrow(b, (x, y, -.25), (x * .25, -.10, 1), 1.15, .46, sacs=1, teeth=6, team=False)
        b.add_bone(f'Muzzle{i + 1}', (x * 1.3, y - .1, 1.1), (x * 1.4, y - .1, 1.5), n)
    for g in (1, 2, 3):
        n = f'Coral{g}'
        b.add_bone(n, (0, .3, 0), (0, .9, 0), 'Body')
        b.use(n)
        spots = {1: ((.6, 'b'), (3.6, 'b')), 2: ((2.3, 'c'), (5.0, 'c')), 3: ((1.5, 'c'), (4.3, 't'), (.1, 'a'))}[g]
        encrust(b, [((C_(a) * .95, .42, S(a) * .95), (C_(a), 1, S(a)), t) for a, t in spots], 60 + g, .85)
    b.use('Body')
    feelers(b, [(C_(a) * .8, -.5, S(a) * .8) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)], 2.2, .12, 61, back=0)
    B.finish()
    return B.ob, B.rig


def roebuoy():
    """T2 against what swims: it spits roe that sinks. Nothing stops an egg."""
    B, b = begin('RoeBuoy', 'CHB2205', (0, 0, 0))
    b.use('Body')
    b.loft([_ring((0, 0), q, y, 18, .07, 2) for q, y in ((.6, -1.1), (1.7, -.85), (2.25, -.15), (2.10, .42), (1.40, .72), (.9, .66))], 'flesh', (True, True))
    for j in range(8):
        w = 2 * PI * j / 8
        petal(b, w, [(1.5, .62), (2.25, .45), (2.75, -.10), (2.60, -.75)], .62, 'iron', .10, team=j % 4 == 0, tip=.15)
    R = random.Random(64)
    for k in range(20):                 # the clutch
        a = 2.4 * k
        q = .28 * math.sqrt(k)
        egg(b, (C_(a) * q, .75 + .62 * (1 - (q / 1.35) ** 2) + R.uniform(-.05, .05), S(a) * q), R.uniform(.24, .34), 'slag', (C_(a) * .3, 1, S(a) * .3), 1.05, 9)
    for k in range(4):                  # and the arms that throw it
        w = PI / 2 * k + PI / 4
        u = V((C_(w), 0, S(w)))
        p = u * 1.45 + V((0, .5, 0))
        curve(b, [p, p + u * .35 + V((0, 1.0, 0)), p + u * .15 + V((0, 1.9, 0)), p + u * .75 + V((0, 2.5, 0))], [.30, .22, .18, .20], 'tendon', 7)
        t = p + u * .75 + V((0, 2.5, 0))
        dd = (u + V((0, .9, 0))).normalized()
        X, Y, _ = b.frame(dd)
        ring_ = lambda q, h: [t + dd * h + (X * C_(j) + Y * S(j)) * q for j in (2 * PI * m / 10 for m in range(10))]
        b.loft([ring_(.18, -.05), ring_(.42, .25), ring_(.52, .55), ring_(.40, .52), ring_(.22, .25)], 'bone', (False, False))
        egg(b, t + dd * .42, .30, 'slag', dd, 1.0, 9)
        b.add_bone(f'Muzzle{k + 1}', t + dd * .7, t + dd * 1.1, 'Body')
    encrust(b, [((C_(a) * 1.75, .55, S(a) * 1.75), (C_(a), 1, S(a)), t) for a, t in ((0, 'c'), (1.57, 'a'), (3.14, 'T'), (4.71, 'C'), (.35, 'b'), (2.0, 'b'))], 65, 1.1)
    feelers(b, [(C_(a) * 1.5, -.8, S(a) * 1.5) for a in (0, .8, 1.6, 2.4, 3.2, 4.0, 4.8, 5.6)], 3.0, .18, 66, 'slag', back=0)
    B.finish()
    return B.ob, B.rig


def coralchoir():
    """T3 against what swims: it grows on the bottom, taller than any other, and sings the torpedoes back."""
    B, b = begin('CoralChoir', 'CHB2308', (0, 1, 0))
    b.use('Body')
    mound(b, 2.6, 1.0, 67, 'flesh', 22, lumps=.14)
    roots(b, 14, 1.6, 4.2, .28, 68)
    trunkp = smooth([(0, .3, 0), (.35, 2.4, -.2), (-.25, 4.8, .2), (.20, 7.0, 0), (0, 8.6, 0)], 4)
    vine(b, trunkp, [1.05 - .62 * i / (len(trunkp) - 1) for i in range(len(trunkp))], 'tendon', 12)
    R = random.Random(69)
    for i, (y, a, l) in enumerate(((2.0, .4, 2.3), (3.2, 2.5, 2.4), (4.3, 4.5, 2.2), (5.4, .9, 2.0), (6.4, 3.1, 1.8), (7.3, 5.2, 1.5))):       # the voices
        u = V((C_(a), .55, S(a))).normalized()
        p = trunkp[min(len(trunkp) - 1, int(y / 8.6 * (len(trunkp) - 1)))]
        e = p + u * l
        curve(b, [p, p.lerp(e, .5) + V((0, -.15, 0)), e], [.40, .27, .24], 'tendon', 8)
        d = V((C_(a), .12, S(a))).normalized()
        marrow(b, e - d * .15, d, 1.30, .56, sacs=1, glow='slag', teeth=8, team=False, up=(0, 1, 0))
        b.add_bone(f'Muzzle{i + 1}', e + d * 1.3, e + d * 1.7, 'Body')
        coral(b, e + V((0, .3, 0)), (C_(a) * .4, 1, S(a) * .4), .85, .13, 1, 'bone', 'slag', R)
    for i, (y, a) in enumerate(((1.6, 3.4), (2.7, 5.6), (3.8, 1.3), (4.9, 3.5), (6.0, 5.7))):
        p = trunkp[int(y / 8.6 * (len(trunkp) - 1))]
        u = V((C_(a), .5, S(a)))
        if i % 3 == 0: seafan(b, p + u * .3, u, (-S(a), 0, C_(a)), 2.1 - .15 * i, i + 1)
        elif i % 3 == 1: coral(b, p + u * .3, u, 1.25, .19, 2, 'fungus', 'spore', R)
        else: tubes(b, p + u * .4, u, 6, 1.5, .24, i)
    b.add_bone('Crown', (0, 8.6, 0), (0, 10, 0), 'Body')
    b.use('Crown')
    bell(b, (0, 8.5, 0), 1.55, 1.25, 'fungus', 'spore', 18, 9)
    egg(b, (0, 8.55, 0), .70, 'spore', (0, 1, 0), 1.1, 10)
    for k in range(9):
        w = 2 * PI * k / 9
        o = V((C_(w), 0, S(w)))
        b.spike(o * 1.35 + V((0, 8.9, 0)), o * 2.2 + V((0, 9.9, 0)), o * 1.35 + V((0, 11.0, 0)), .17, segs=5, n=6, up=o)
        bead(b, [o * 1.5 + V((0, 8.4, 0)), o * 1.7 + V((0, 7.6, 0)), o * 1.5 + V((0, 6.7, 0))], .05, (.5, 1), 'tendon', 'spore')
    b.use('Body')
    for j in range(7):
        w = 2 * PI * j / 7 + .2
        petal(b, w, [(1.0, 1.0), (1.55, 1.7), (1.35, 2.9), (1.05, 3.9)], .52, 'iron', .10, team=j % 3 == 0, tip=.12)
    encrust(b, [((C_(a) * 1.8, .75, S(a) * 1.8), (C_(a) * .7, 1, S(a) * .7), t) for a, t in ((0, 'C'), (1.2, 'B'), (2.3, 'T'), (3.5, 'c'), (4.6, 'b'))], 70, 1.4)
    B.finish()
    return B.ob, B.rig


def move_coralchoir(B):
    B.clip('idle', 90, lambda u: ({'Crown': [('x', .05 * S(2 * PI * u)), ('z', .05 * C_(2 * PI * u)), ('move', (0, .10 * S(4 * PI * u), 0))]}, {}), step=3)
    B.clip('sing', 30, lambda u: ({'Crown': [('move', (0, .35 * S(PI * u), 0)), ('y', .8 * S(PI * u))]}, {}))


def tideear(stage=1):
    """Sonar: an ear under the water."""
    B, b = begin('TideEar' + ('' if stage == 1 else '2'), 'CHB3102' if stage == 1 else 'CHB3202', (0, 0, 0))
    b.use('Body')
    k = 1 if stage == 1 else 1.3
    b.loft([_ring((0, 0), q * k, y * k, 13, .06, 1) for q, y in ((.3, -.55), (.85, -.35), (1.05, .05), (.80, .38), (.35, .48))], 'flesh', (True, True))
    for j in range(5):
        petal(b, 2 * PI * j / 5, [(.62 * k, .42 * k), (1.02 * k, .30 * k), (1.26 * k, -.12 * k), (1.10 * k, -.5 * k)], .34 * k, 'iron', .06, team=j == 0, tip=.15)
    curve(b, [(0, .4 * k, 0), (.05, 1.2 * k, 0), (0, 1.9 * k, 0)], [.20 * k, .13 * k, .11 * k], 'tendon', 7)
    egg(b, (0, 2.0 * k, 0), .28 * k, 'crystal', (0, 1, 0), 1.1, 9)
    for j in range(5):
        w = 2 * PI * j / 5 + .3
        b.spike((C_(w) * .14 * k, 1.75 * k, S(w) * .14 * k), (C_(w) * .55 * k, 2.1 * k, S(w) * .55 * k), (C_(w) * .28 * k, 2.6 * k, S(w) * .28 * k), .06 * k, segs=4, n=5)
    b.add_bone('Ear', (0, -.5 * k, 0), (0, -1.5 * k, 0), 'Body')
    b.use('Ear')                        # the funnel hangs below
    b.loft([_ring((0, 0), q * k, y * k, 15) for q, y in ((.14, -.5), (.20, -1.0), (.55, -1.6), (1.20, -2.0), (1.12, -2.06), (.45, -1.72), (.10, -1.3))], 'fungus', (False, True))
    for j in range(8 if stage == 1 else 12):
        w = 2 * PI * j / (8 if stage == 1 else 12)
        bead(b, [(C_(w) * 1.16 * k, -2.0 * k, S(w) * 1.16 * k), (C_(w) * 1.3 * k, -2.6 * k, S(w) * 1.3 * k), (C_(w) * 1.1 * k, -3.2 * k, S(w) * 1.1 * k)], .035 * k, (.5, 1), 'tendon', 'crystal')
    if stage == 2:
        b.use('Body')
        for j in range(3):
            w = 2 * PI * j / 3 + .9
            coral(b, (C_(w) * .8, .4, S(w) * .8), (C_(w) * .7, 1, S(w) * .7), .55, .08, 2, 'bone', 'crystal', random.Random(j))
    B.finish()
    return B.ob, B.rig


def move_tideear(B):
    B.clip('idle', 60, lambda u: ({'Ear': [('y', 2 * PI * u), ('x', .06 * S(2 * PI * u))]}, {}), step=2)


# what they throw
def eel():
    B, b = begin('Eel', 'CHX0011', (0, 0, 0))
    b.use('Body')
    eelbody(b, V((0, 0, .8)), .22, 2.0)
    B.finish()
    return B.ob, B.rig


def roe():
    B, b = begin('Roe', 'CHX0012', (0, 0, 0))
    b.use('Body')
    for x, y, z, r in ((0, 0, 0, .42), (.40, .12, .10, .28), (-.36, -.10, .16, .30), (.08, .36, -.18, .26), (-.12, -.34, -.22, .27), (.10, -.10, .44, .25), (-.05, .15, -.46, .27)):
        egg(b, (x, y, z), r, 'slag', (x, y + .3, z), 1.05, 8)
    for k in range(3):
        w = 2 * PI * k / 3
        curve(b, [(C_(w) * .5, S(w) * .5, -.45), (C_(w) * .66, S(w) * .66, 0), (C_(w) * .45, S(w) * .45, .5)], [.05, .06, .03], 'tendon', 5)
    B.finish()
    return B.ob, B.rig


SEA = {
    'Shoalback': (shoalback, move_shoalback, 512, .34), 'Needlefry': (needlefry, move_needlefry, 256, .40), 'Stingbell': (stingbell, move_stingbell, 256, .36), 'Reefbreaker': (reefbreaker, move_reefbreaker, 1024, .28), 'Medusa': (medusa, move_medusa, 1024, .30),
    'Remora': (remora, move_remora, 512, .36), 'Maelstrom': (maelstrom, move_maelstrom, 1024, .26), 'Atoll': (atoll, move_atoll, 1024, .28), 'Abyssal': (abyssal, move_abyssal, 1024, .28), 'Strangler': (strangler, move_strangler, 1024, .24),
    'Kraken': (kraken, move_kraken, 1024, .24), 'KrakenArm': (krakenarm, move_krakenarm, 512, .30), 'Reef': (reef, move_reef, 1024, .30), 'Reef2': (lambda: reef(2), move_reef, 1024, .28), 'Reef3': (lambda: reef(3), move_reef, 1024, .26),
    'Polyp': (polyp, None, 512, .34), 'RoeBuoy': (roebuoy, None, 512, .32), 'CoralChoir': (coralchoir, move_coralchoir, 1024, .28),
    'TideEar': (tideear, move_tideear, 256, .36), 'TideEar2': (lambda: tideear(2), move_tideear, 512, .36), 'Eel': (eel, None, 128, .6), 'Roe': (roe, None, 128, .5),
}
GAME.update(SEA)
MODELS.update({k: v[0] for k, v in SEA.items()})
