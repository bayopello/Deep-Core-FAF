"""What flies in the hive (v4). Runs inside faction.py, after arsenal.py: same parts, same tables."""


# ==================================================================== parts

def wing(b, name, root, span, chord, sweep=.3, rise=.25, mat='flesh', veins=3, parent='Body', dihedral=0.0, edge='bone', lobes=0, tipw=.14):
    """A pair of wings: skin between veins of bone. Bones: <name>_L and <name>_R."""
    root = V(root)
    prof = ((0, .42), (.14, .80), (.32, 1.0), (.55, .94), (.78, .70), (.92, .42), (1.0, tipw))
    def at(t):
        return root + V((span * t, rise * S(PI * min(1, t * 1.15)) + dihedral * span * t, -sweep * span * t ** 1.6))
    for n in both(b):
        b.add_bone(f'{name}_{n}', root, at(1), parent)
        b.use(f'{name}_{n}')
        rr = []
        for t, c in prof:
            p, w = at(t), chord * c
            z = 1 + (lobes * .5 * abs(S(t * PI * 4)) if lobes else 0)
            rr.append([p + V((0, 0, w * .42)), p + V((0, .045 * chord * c, w * .05)), p + V((0, .01, -w * .60 * z)), p + V((0, -.03 * chord * c, w * .05))])
        b.loft(rr, mat)
        g = .045 * chord
        curve(b, [at(t) + V((0, .01, chord * c * .42)) for t, c in prof], [g * (1.5 - 1.2 * t) for t, _ in prof], edge, 5)
        for k in range(veins):
            q = (k + .6) / veins
            curve(b, [at(t) + V((0, .05 * chord * c, chord * c * (.36 - .92 * q * min(1, t * 2.2)))) for t, c in prof[:6]], [g * (.95 - .8 * t) for t, _ in prof[:6]], edge if k == 0 else 'tendon', 4)
        b.joint(root, chord * .11, 'tendon')


def flaps(names, a, amp=.35, lag=.6, twist=.12):
    """Wings beating: each pair a bit later than the one before."""
    out = {}
    for i, n in enumerate(names):
        w, t = amp * S(a - i * lag), twist * C_(a - i * lag)
        out[f'{n}_L'] = [('z', w), ('x', t)]
        out[f'{n}_R'] = [('z', -w), ('x', t)]
    return out


def danglers(b, pts, l, r=.02, glow='spore', mat='tendon', seed=1):
    R = random.Random(seed)
    for p in pts:
        p, q = V(p), l * R.uniform(.7, 1.3)
        bead(b, [p, p + V((R.uniform(-.1, .1), -q * .4, -q * .15)), p + V((R.uniform(-.15, .15), -q * .8, -q * .1)), p + V((R.uniform(-.2, .2), -q, -q * .35))], r, (.55, 1), mat, glow)


def gasbag(b, c, r, mat='fungus', long=1.15, ribs=8, bands=True, d=(0, 1, 0)):
    """A bladder in a net of tendon: what keeps the heavy ones up."""
    c = V(c)
    egg(b, c, r, mat, d, long, 14)
    X, Y, Z = b.frame(d, (0, 0, 1) if abs(V(d).normalized().y) > .9 else (0, 1, 0))
    if bands:
        for k in range(ribs):
            w = 2 * PI * k / ribs
            o = X * C_(w) + Y * S(w)
            curve(b, [c + o * r * q * 1.03 + Z * r * long * h for h, q in ((-.92, .42), (-.6, .82), (0, 1.0), (.55, .80), (.92, .34))], [r * .035, r * .05, r * .055, r * .045, r * .03], 'tendon', 4)


def fly_clips(B, wings, amp=.40, frames=12, body=.05, extra=None, beats=1, name='idle', lag=.6):
    def fn(u):
        a = 2 * PI * u * beats
        m = {'Body': [('move', (0, body * S(a - 1.2), 0))], **flaps(wings, a, amp, lag)}
        for k, v in (extra(u, a) if extra else {}).items():
            m[k] = m.get(k, []) + v
        return m, {}
    B.clip(name, frames, fn)


# ==================================================================== T1

def flit():
    """Scout: an eye with the wings of a moth."""
    B, b = begin('Flit', 'CHA0101', (0, 0, 0))
    b.use('Body')
    trunk(b, [(.10, .16, .16, 0), (-.25, .22, .20, 0), (-.70, .15, .14, -.04), (-1.15, .06, .06, -.10), (-1.45, .02, .02, -.14)], 'flesh', 9)
    for z, w in ((-.22, .26), (-.56, .22)):
        b.plate((0, .02, z), w, w * .95, .17, -.06, team=z > -.3)
    b.add_bone('Eye', (0, 0, .30), (0, 0, .8), 'Body')
    b.use('Eye')
    egg(b, (0, 0, .34), .36, 'bone', (0, 0, 1), 1.0, 12)
    b.gem((0, 0, .58), .24, 'slag', d=(0, 0, 1), long=.55)
    for k in range(6):
        w = 2 * PI * k / 6 + .3
        o = V((C_(w), S(w), 0))
        b.spike(o * .30 + V((0, 0, .42)), o * .44 + V((0, 0, .66)), o * .24 + V((0, 0, .90)), .055, segs=3, n=4)
    for _ in both(b):
        curve(b, [(.10, .26, .30), (.30, .62, .50), (.46, .70, .92)], [.03, .022, .012], 'fungus', 4)
        egg(b, (.46, .70, .95), .055, 'spore', (0, 0, 1), 1.2, 6)
    wing(b, 'Wing', (.14, .08, .02), 1.75, 1.15, .10, .20, 'fungus', 3, lobes=.35)
    wing(b, 'Hind', (.12, .04, -.42), 1.15, .85, .55, .10, 'fungus', 2, lobes=.35)
    b.use('Body')
    danglers(b, [(.05, -.10, -.5), (-.07, -.12, -.2), (0, -.08, -.9)], .9, .016)
    B.finish()
    return B.ob, B.rig


def move_flit(B):
    fly_clips(B, ['Wing', 'Hind'], .62, 16, .10, lambda u, a: {'Eye': [('y', .18 * S(a * .5)), ('x', .08 * S(a))]})


def spitfly():
    """Fighter: it goes after them, spitting."""
    B, b = begin('Spitfly', 'CHA0102', (0, 0, 0))
    b.use('Body')
    trunk(b, [(.40, .15, .14, .05), (.12, .25, .24, .06), (-.18, .26, .25, .06), (-.40, .14, .14, .02)], 'flesh', 9)
    b.plate((0, .08, .10), .30, .27, .22, .05)
    b.add_bone('Tail', (0, .02, -.36), (0, -.4, -.9), 'Body')
    b.use('Tail')
    curve(b, [(0, .02, -.36), (0, .06, -.78), (0, -.10, -1.16), (0, -.42, -1.30), (0, -.72, -1.14)], [.12, .27, .31, .24, .08], 'spore', 10)
    for t in ((.05, -.60, .30), (.0, -.92, .335), (-.16, -1.18, .33)):
        b.loft([zring(t[1] + e, t[2] * q, t[2] * q, t[0], 10) for e, q in ((-.06, .9), (0, 1.04), (.06, .9))], 'iron', (False, False))
    b.spike((0, -.62, -1.20), (0, -.92, -1.06), (0, -1.02, -.74), .075, segs=3, n=5)
    b.add_bone('Head', (0, .05, .40), (0, 0, .9), 'Body')
    b.use('Head')
    skull(b, [(.34, .15, .13, .08), (.54, .21, .17, .06), (.78, .15, .12, .0), (.96, .07, .06, -.05)], (0, 2))
    marrow(b, (0, -.12, .42), (0, -.04, 1), .74, .32, sacs=1, glow='spore', teeth=5, team=False)
    b.add_bone('Muzzle', (0, -.14, 1.15), (0, -.14, 1.4), 'Head')
    for _ in both(b):
        b.gem((.165, .12, .70), .085, 'slag', d=(.9, .3, .5))
        b.spike((.10, -.02, .86), (.24, -.08, 1.06), (.06, -.10, 1.22), .035, segs=3, n=4)
    b.use('Body')
    for _ in both(b):
        for z in (.22, 0, -.20):
            curve(b, [(.16, -.08, z), (.30, -.32, z - .05), (.20, -.56, z - .22)], [.035, .028, .012], 'iron', 4)
    wing(b, 'Wing', (.17, .22, .08), 1.55, .46, .12, .16, 'flesh', 2, dihedral=.12)
    wing(b, 'Hind', (.16, .18, -.18), 1.15, .38, .42, .10, 'flesh', 2, dihedral=.06)
    B.finish()
    return B.ob, B.rig


def move_spitfly(B):
    fly_clips(B, ['Wing', 'Hind'], .75, 6, .02, lambda u, a: {'Tail': [('x', .05 * S(a))]}, lag=2.6)
    def spit(u):
        k, h = swing(u, .20, .40)
        return {'Head': [('x', -.25 * k + .15 * h), ('move', (0, 0, -.08 * k + .06 * h))], 'Tail': [('x', .30 * h)], **flaps(['Wing', 'Hind'], 2 * PI * u * 2, .75, 2.6)}, {}
    B.clip('spit', 12, spit)


def smearwing():
    """Bomber: a manta that leaks."""
    B, b = begin('Smearwing', 'CHA0103', (0, 0, 0))
    b.use('Body')
    trunk(b, [(1.05, .16, .10, .02), (.75, .42, .22, .05), (.20, .62, .30, .06), (-.50, .52, .27, .04), (-1.05, .26, .16, .0), (-1.60, .10, .08, -.02)], 'flesh', 12)
    for z, w in ((.52, .56), (.06, .68), (-.44, .60)):
        b.plate((0, .06, z), w, .30, .27, -.03, team=z < .4)
    curve(b, [(0, 0, -1.5), (0, .10, -2.1), (0, .04, -2.7), (0, -.10, -3.2)], [.08, .055, .035, .012], 'tendon', 6)
    b.spike((0, .10, -2.0), (0, .34, -2.2), (0, .40, -2.5), .05, segs=2, n=4)
    for _ in both(b):       # what leaks
        for z, x, r in ((.50, .20, .15), (.10, .28, .18), (-.34, .24, .16)):
            egg(b, (x, -.20, z), r, 'spore', (0, -1, -.1), 1.1, 9)
            b.loft([[(x + C_(w) * q, y, z + S(w) * q) for w in (2 * PI * j / 6 for j in range(6))] for q, y in ((r * .6, -.32), (r * .34, -.42), (r * .46, -.50))], 'tendon', (False, False))
        b.gem((.27, .10, .90), .055, 'slag', d=(.7, .3, .7))
        b.spike((.20, .02, .98), (.34, -.02, 1.26), (.14, -.04, 1.46), .06, segs=3, n=4)
    b.add_bone('Muzzle', (0, -.40, -.1), (0, -.8, -.1), 'Body')
    wing(b, 'Wing', (.46, .06, .12), 2.35, 1.75, .24, .16, 'flesh', 4, edge='iron', lobes=.18)
    B.finish()
    return B.ob, B.rig


def move_smearwing(B):
    fly_clips(B, ['Wing'], .26, 30, .06)


def cinderfly():
    """Kamikaze: a tick that learnt to fly, but not to land."""
    B, b = begin('Cinderfly', 'CHA0105', (0, 0, 0))
    b.use('Body')
    egg(b, (0, 0, -.32), .52, 'slag', (0, 0, 1), 1.12, 12)
    for k in range(5):
        w = PI * (.10 + .20 * k)
        o = V((C_(w), S(w), 0))
        b.lame(V((0, 0, .18)) + o * .34, V((0, 0, -.80)) + o * .34, .26, .16, .16, up=o, stripe=k == 2)
    trunk(b, [(.10, .30, .28, 0), (.36, .22, .20, 0), (.52, .10, .10, 0)], 'flesh', 9)
    skull(b, [(.38, .16, .13, .02), (.56, .18, .14, 0), (.80, .09, .07, -.05)], None)
    for _ in both(b):
        b.gem((.15, .06, .62), .05, 'spore', d=(.8, .4, .5))
        b.spike((.09, -.03, .74), (.22, -.06, .96), (.03, -.08, 1.10), .045, segs=3, n=4)
        for z in (.20, -.06, -.34):
            curve(b, [(.26, -.16, z), (.46, -.26, z + .08), (.50, -.52, z - .02)], [.04, .032, .010], 'iron', 4)
    wing(b, 'Wing', (.24, .28, .12), 1.25, .52, .34, .14, 'flesh', 2, dihedral=.20)
    B.finish()
    return B.ob, B.rig


def move_cinderfly(B):
    fly_clips(B, ['Wing'], .80, 6, .03)
    B.clip('dive', 6, lambda u: ({**{f'Wing_{n}': [('y', s * .95), ('z', s * .12 * S(2 * PI * u))] for n, s in (('L', 1), ('R', -1))}}, {}))


def podbearer():
    """Transport: gas bags, a cage of ribs, and what it carries inside a skin."""
    B, b = begin('Podbearer', 'CHA0107', (0, .4, 0))
    b.use('Body')
    trunk(b, [(1.55, .20, .16, .30), (1.15, .44, .34, .40), (.40, .60, .44, .46), (-.50, .58, .44, .46), (-1.25, .36, .30, .38), (-1.85, .12, .12, .28)], 'flesh', 12)
    for z, w in ((.80, .64), (.20, .72), (-.40, .72), (-.95, .60)):
        b.plate((0, .46, z), w, .48, .30, -.02, team=z in (.20, -.40))
    skull(b, [(1.30, .26, .20, .36), (1.62, .24, .18, .28), (1.96, .12, .10, .14)], (0, 2), 'bone')
    for _ in both(b):
        b.gem((.22, .34, 1.62), .06, 'slag', d=(.9, .3, .4))
        b.spike((.12, .18, 1.80), (.26, .02, 1.98), (.06, -.10, 2.10), .045, segs=3, n=4)
        for z, r, y in ((.55, .46, .82), (-.35, .54, .88), (-1.10, .36, .74)):      # bags at its sides
            gasbag(b, (.86, y, z), r, 'fungus', 1.0, 6)
        for k, z in enumerate((.95, .45, -.05, -.55, -1.05)):                       # the cage
            b.spike((.42, .28, z), (1.05, -.42, z + .06), (.16, -1.12, z + .02), .085, segs=7, n=5, up=(0, 0, 1))
    curve(b, [(0, .10, 1.1), (0, -.02, .4), (0, -.02, -.4), (0, .08, -1.3)], [.10, .16, .16, .08], 'slag', 7)
    wing(b, 'Wing', (.50, .52, 1.05), 1.50, .62, .20, .12, 'flesh', 2)
    wing(b, 'Hind', (.40, .48, -1.30), 1.15, .56, .50, .10, 'flesh', 2)
    b.use('Body')
    danglers(b, [(.3, 0, -1.5), (-.3, 0, -1.4), (0, .1, -1.8)], 1.0, .02)
    k = 0
    for z in (.70, -.05, -.80):             # where the others hold on
        for x in (.26, -.26):
            k += 1
            b.add_bone(f'Attachpoint_sml_{k:02d}', (x, -.35, z), (x, -.35, z + .2), 'Body')
    for k, z in enumerate((.50, -.60)):
        b.add_bone(f'Attachpoint_Med_{k + 1:02d}', (0, -.35, z), (0, -.35, z + .2), 'Body')
    b.add_bone('Attachpoint_Lrg_01', (0, -.35, 0), (0, -.35, .2), 'Body')
    B.finish()
    return B.ob, B.rig


def move_podbearer(B):
    fly_clips(B, ['Wing', 'Hind'], .34, 26, .06)


# ==================================================================== T2

def razorwing():
    """Fast fighter: all blade. It goes down on what is on the ground and leaves with a piece."""
    B, b = begin('Razorwing', 'CHA0202', (0, 0, 0))
    b.use('Body')
    trunk(b, [(1.10, .12, .11, .04), (.60, .24, .20, .06), (.0, .30, .25, .06), (-.70, .20, .18, .04), (-1.40, .09, .09, .02), (-2.00, .03, .03, .0)], 'flesh', 9)
    for z, w in ((.40, .32), (-.05, .36), (-.52, .30), (-.94, .22)):
        b.plate((0, .06, z), w, w * .85, .26, -.05, team=z in (-.05, -.52))
    for z in (.20, -.35, -.85, -1.30):
        b.spike((0, .22, z), (0, .42, z - .14), (0, .46, z - .46), .055, segs=3, n=4)
    b.add_bone('Head', (0, .04, 1.05), (0, 0, 1.6), 'Body')
    b.use('Head')
    skull(b, [(.98, .15, .13, .07), (1.24, .22, .16, .05), (1.62, .13, .10, .0), (2.05, .04, .03, -.05)], (0, 3), 'bone')
    b.add_bone('Muzzle', (0, -.05, 1.7), (0, -.05, 2.0), 'Head')
    for n in both(b):
        b.gem((.185, .10, 1.36), .055, 'slag', d=(.8, .4, .5))
        b.gem((.145, .07, 1.52), .040, 'slag', d=(.8, .4, .5))
        b.add_bone('Jaw_' + n, (.16, -.05, 1.20), (.10, -.10, 2.0), 'Head')
        b.use('Jaw_' + n)
        b.spike((.17, -.04, 1.18), (.52, -.08, 1.62), (.05, -.10, 2.20), .085, segs=5, n=5)
        b.use('Head')
    b.use('Body')
    for _ in both(b):
        for z, l in ((-1.50, .42), (-1.75, .30)):
            b.spike((.05, .02, z), (.20, .10, z - .25), (l * .6, .16, z - .55), .035, segs=2, n=4)
        egg(b, (.20, -.12, -.25), .14, 'slag', (.4, -1, 0), 1.0, 8)
    # the wing: a scythe with skin behind
    for n in both(b):
        r = V((.24, .10, .25))
        b.add_bone('Wing_' + n, r, r + V((2.2, .2, -.8)), 'Body')
        b.use('Wing_' + n)
        b.joint(r, .12, 'tendon')
        P = [V((.24, .10, .30)), V((1.00, .24, .66)), V((1.85, .22, .30)), V((2.55, .10, -.65))]
        Q = [V((.22, .08, -.45)), V((.90, .14, -.50)), V((1.60, .14, -.55)), V((2.52, .09, -.70))]
        b.loft([[p, p.lerp(q, .5) + V((0, .05, 0)), q, p.lerp(q, .5) - V((0, .03, 0))] for p, q in zip(P, Q)], 'flesh')
        vine(b, smooth(P, 3), [.075 * (1.15 - .95 * i / 9) for i in range(10)], 'bone', 6)
        b.lame(P[0], P[1], .15, .12, .03, up=(0, 1, 0), stripe=True)
        for t in (1, 2):
            b.spike(P[t], P[t] + V((.10, .05, .22)), P[t] + V((.34, .02, .40)), .055, segs=3, n=4)
    B.finish()
    return B.ob, B.rig


def move_razorwing(B):
    fly_clips(B, ['Wing'], .16, 16, .02)
    def bite(u):
        k, h = swing(u, .30, .45)
        return {'Head': [('x', -.35 * k + .30 * h)], 'Jaw_L': [('y', .55 * k - .15 * h)], 'Jaw_R': [('y', -.55 * k + .15 * h)], 'Wing_L': [('y', -.35 * k), ('z', .30 * k)], 'Wing_R': [('y', .35 * k), ('z', -.30 * k)]}, {}
    B.clip('bite', 16, bite)


def drencher():
    """Gunship: it stays above and pours."""
    B, b = begin('Drencher', 'CHA0203', (0, 0, 0))
    b.use('Body')
    trunk(b, [(.95, .20, .18, .20), (.55, .38, .34, .22), (.10, .44, .38, .22), (-.35, .26, .24, .18)], 'flesh', 10)
    for z, w in ((.55, .44), (.12, .50)):
        b.plate((0, .24, z), w, w * .86, .26, -.02)
    b.add_bone('Belly', (0, .10, -.30), (0, -.5, -1.0), 'Body')
    b.use('Belly')
    curve(b, [(0, .16, -.30), (0, .14, -.72), (0, -.14, -1.10), (0, -.60, -1.08), (0, -.92, -.80)], [.20, .46, .58, .50, .30], 'spore', 12)
    for (y, z), q in zip(((.16, -.56), (-.02, -.98), (-.36, -1.16)), (.50, .66, .68)):
        b.loft([[V((0, y, z)) + V((C_(w) * q * k, 0, 0)) + V((0, .72, -.70)) * (S(w) * q * k) + V((0, -.70, -.72)) * e for w in (2 * PI * j / 12 for j in range(12))] for e, k in ((-.07, .90), (0, 1.0), (.07, .90))], 'iron', (False, False))
    for k in range(6):          # the shower
        w = 2 * PI * k / 6
        p = V((C_(w) * .24, -1.00 + S(w) * .10, -.72 + S(w) * .20))
        b.loft([[p + V((C_(j) * q, -h, S(j) * q)) for j in (2 * PI * m / 6 for m in range(6))] for q, h in ((.12, -.10), (.075, .10), (.10, .20))], 'tendon', (False, False))
    b.add_bone('Muzzle', (0, -1.15, -.68), (0, -1.5, -.6), 'Belly')
    b.use('Body')
    skull(b, [(.84, .22, .17, .22), (1.12, .26, .20, .18), (1.42, .15, .12, .06), (1.62, .06, .05, -.02)], (0, 2))
    for _ in both(b):
        b.gem((.22, .27, 1.16), .095, 'slag', d=(.85, .35, .4))
        b.spike((.10, .02, 1.42), (.24, -.12, 1.60), (.06, -.22, 1.72), .045, segs=3, n=4)
        for z, l in ((.60, .8), (.26, 1.0), (-.04, 1.1)):
            curve(b, [(.32, .02, z), (.70, -.18, z + .10), (.60, -.18 - l * .5, z - .05), (.42, -.18 - l * .85, z - .25)], [.06, .05, .035, .012], 'iron', 5)
    wing(b, 'Wing', (.30, .46, .45), 2.0, .62, .10, .18, 'flesh', 3, dihedral=.14)
    wing(b, 'Hind', (.28, .42, .02), 1.6, .54, .34, .14, 'flesh', 2, dihedral=.08)
    B.finish()
    return B.ob, B.rig


def move_drencher(B):
    fly_clips(B, ['Wing', 'Hind'], .70, 6, .03, lambda u, a: {'Belly': [('x', .04 * S(a))]}, lag=2.4)
    B.clip('pour', 12, lambda u: ({**flaps(['Wing', 'Hind'], 4 * PI * u, .70, 2.4), 'Belly': [('x', -.14 * S(PI * u)), ('move', (0, -.06 * S(4 * PI * u), 0))]}, {}))


def gannet():
    """Torpedo bomber: a harpoon with fins, and two eels under it."""
    B, b = begin('Gannet', 'CHA0204', (0, 0, 0))
    b.use('Body')
    trunk(b, [(1.30, .12, .11, .06), (.80, .30, .25, .10), (.10, .40, .32, .12), (-.70, .30, .25, .10), (-1.40, .12, .12, .10)], 'flesh', 11)
    for z, w in ((.50, .40), (.0, .48), (-.50, .40)):
        b.plate((0, .12, z), w, w * .72, .28, -.04, team=z == 0)
    skull(b, [(1.10, .16, .14, .08), (1.40, .20, .15, .06), (1.90, .09, .08, .0), (2.60, .02, .02, -.06)], (0, 2), 'bone')
    for _ in both(b):
        b.gem((.18, .11, 1.48), .06, 'slag', d=(.85, .4, .4))
        egg(b, (.36, .02, .20), .17, 'slag', (1, -.3, 0), .95, 8)
    b.spike((0, .36, .30), (0, .80, -.05), (0, .92, -.62), .12, segs=4, n=5)
    for n, s in (('1', 1), ('2', -1)):
        b.add_bone('Eel' + n, (.32 * s, -.38, .1), (.32 * s, -.38, .9), 'Body')
        b.use('Eel' + n)
        eelbody(b, V((.32 * s, -.40, .75)), .16, 1.7)
    b.use('Body')
    for _ in both(b):
        b.spike((.20, .04, .42), (.62, -.24, .44), (.32, -.60, .42), .05, segs=4, n=4, up=(0, 0, 1))
        b.spike((.20, .04, -.32), (.62, -.24, -.34), (.32, -.60, -.36), .05, segs=4, n=4, up=(0, 0, 1))
    b.add_bone('Muzzle', (0, -.4, .3), (0, -.4, .8), 'Body')
    wing(b, 'Wing', (.34, .20, .30), 2.1, 1.0, .42, .20, 'flesh', 3, edge='iron')
    wing(b, 'Tail', (.10, .12, -1.25), .95, .60, .60, .10, 'flesh', 2)
    B.finish()
    return B.ob, B.rig


def eelbody(b, c, r, L, glow='slag'):
    """The torpedoes of the hive are alive: head, teeth, a body that swims and a fin."""
    c = V(c)
    q = lambda z, k, y=0: zring(c.z + z * L, r * k, r * k * 1.05, c.y + y, 8)
    rr = [[(x + c.x, y, z) for x, y, z in ring_] for ring_ in (q(.10, .55), q(0, 1.0), q(-.22, .95), q(-.50, .72), q(-.78, .42), q(-1.0, .08))]
    b.loft(rr, 'flesh')
    b.gem((c.x, c.y, c.z + .10 * L), r * .55, glow, d=(0, 0, 1), long=.5)
    for k in range(5):
        w = 2 * PI * k / 5
        o = V((C_(w), S(w), 0))
        b.spike(c + o * r * .6 + V((0, 0, .06 * L)), c + o * r * .95 + V((0, 0, .16 * L)), c + o * r * .35 + V((0, 0, .24 * L)), r * .20, segs=2, n=4)
    for y in (1, -1):
        b.loft([[c + V((.01, y * r * .5, -z * L)), c + V((-.01, y * r * .5, -z * L)), c + V((0, y * r * (.7 + h), -z * L))] for z, h in ((.35, .1), (.60, .9), (.85, 1.1), (1.02, .4))], 'fungus')


def move_gannet(B):
    fly_clips(B, ['Wing', 'Tail'], .20, 20, .04, lambda u, a: {'Eel1': [('y', .05 * S(a))], 'Eel2': [('y', .05 * S(a + 1))]})


def broodrain():
    """Bomber: a comb with wings, and somebody in every cell."""
    B, b = begin('Broodrain', 'CHA0205', (0, .1, 0))
    b.use('Body')
    trunk(b, [(1.35, .22, .18, .18), (.95, .46, .34, .22), (.20, .72, .46, .24), (-.70, .70, .46, .22), (-1.35, .42, .30, .16), (-1.90, .12, .12, .10)], 'flesh', 13)
    for z, w in ((.72, .60), (.18, .78), (-.40, .80), (-.96, .62)):
        b.plate((0, .24, z), w, .48, .34, -.03, team=z in (.18, -.40))
    skull(b, [(1.15, .24, .19, .20), (1.46, .25, .18, .14), (1.80, .13, .10, .04)], (0, 2))
    for _ in both(b):
        b.gem((.22, .22, 1.46), .07, 'slag', d=(.85, .4, .4))
        curve(b, [(.12, .34, 1.35), (.34, .78, 1.55), (.62, .86, 2.05)], [.035, .026, .012], 'fungus', 4)
        for j in range(4):
            egg(b, (.62 + .06 * j * .5, .86 - .10 * j, 1.98 - .14 * j), .035, 'spore', (0, 0, 1), 1.0, 5)
    for i, z in enumerate((.72, .30, -.12, -.54, -.96)):        # the comb
        for x in ((-.42, 0, .42) if i % 2 == 0 else (-.21, .21, .60, -.60)):
            k = 1 - .10 * abs(i - 2)
            cell(b, (x * k, -.30 + .10 * abs(x), z), (x * .35, -1, 0), .19, .24, 'slag', 'fungus', 6)
            if (i + int(x * 10)) % 2:
                egg(b, (x * k, -.42 + .10 * abs(x), z), .10, 'spore', (x * .35, -1, 0), 1.3, 6)
    b.add_bone('Muzzle', (0, -.55, 0), (0, -.9, 0), 'Body')
    wing(b, 'Wing', (.52, .42, .52), 2.6, 1.35, .10, .26, 'fungus', 4, lobes=.25)
    wing(b, 'Hind', (.50, .36, -.52), 1.9, 1.15, .42, .16, 'fungus', 3, lobes=.25)
    B.finish()
    return B.ob, B.rig


def move_broodrain(B):
    fly_clips(B, ['Wing', 'Hind'], .36, 20, .06)


def martyr():
    """Kamikaze: a sac of acid with a skull in front."""
    B, b = begin('Martyr', 'CHA0206', (0, 0, 0))
    b.use('Body')
    egg(b, (0, -.05, -.50), .72, 'spore', (0, .1, 1), 1.18, 14)
    for k in range(7):
        w = 2 * PI * k / 7 + PI / 2
        o = V((C_(w), S(w), 0))
        curve(b, [V((0, -.05, .34)) + o * .30, V((0, -.05, -.10)) + o * .74, V((0, -.05, -.62)) + o * .78, V((0, -.05, -1.20)) + o * .42], [.055, .07, .065, .03], 'tendon', 5)
        b.spike(V((0, -.05, -.60)) + o * .74, V((0, -.05, -.80)) + o * 1.00, V((0, -.05, -1.16)) + o * 1.10, .07, segs=3, n=4)
    b.lame((0, .66, .10), (0, .70, -1.05), .34, .18, .02, up=(0, 1, 0))
    trunk(b, [(.60, .18, .16, .02), (.30, .30, .28, 0), (.05, .42, .40, -.04)], 'flesh', 10)
    skull(b, [(.50, .22, .20, .06), (.80, .30, .24, .02), (1.16, .19, .15, -.08), (1.46, .08, .07, -.16)], (0, 3), 'bone')
    for _ in both(b):
        b.gem((.27, .08, .88), .095, 'spore', d=(.85, .3, .5))
        b.spike((.20, .16, .72), (.52, .34, .60), (.62, .30, .10), .085, segs=4, n=5)
        b.spike((.12, -.18, 1.16), (.26, -.32, 1.36), (.05, -.42, 1.52), .05, segs=3, n=4)
    wing(b, 'Wing', (.34, .34, .16), 1.55, .66, .38, .16, 'flesh', 3, dihedral=.10)
    wing(b, 'Hind', (.34, .26, -.62), 1.00, .48, .70, .10, 'flesh', 2, dihedral=.05)
    B.finish()
    return B.ob, B.rig


def move_martyr(B):
    fly_clips(B, ['Wing', 'Hind'], .55, 8, .04, lag=1.4)
    B.clip('dive', 6, lambda u: ({f'{w}_{n}': [('y', s * .85), ('z', s * .10 * S(2 * PI * u))] for w in ('Wing', 'Hind') for n, s in (('L', 1), ('R', -1))}, {}))


def puffer():
    """Kamikaze against planes: it swells among them, and bursts."""
    B, b = begin('Puffer', 'CHA0207', (0, 0, 0))
    b.use('Body')
    egg(b, (0, 0, 0), .78, 'fungus', (0, 1, 0), 1.0, 14)
    R = random.Random(4)
    for k in range(30):         # valves and thorns, spread over the ball
        y = 1 - 2 * (k + .5) / 30
        a = k * 2.39996
        q = math.sqrt(1 - y * y)
        u = V((C_(a) * q, y, S(a) * q))
        if u.z > .82:
            continue
        p = u * .74
        if k % 3 == 0:
            X, Y, Z = b.frame(u)
            b.loft([[p + (X * C_(w) + Y * S(w)) * r + u * h for w in (2 * PI * j / 7 for j in range(7))] for r, h in ((.20, -.05), (.17, .10), (.10, .14), (.08, .02))], 'tendon', (False, False))
            egg(b, p + u * .04, .09, 'slag', u, .8, 6)
        else:
            b.spike(p, p + u * .22, p + u * R.uniform(.34, .52), .055, segs=2, n=5)
    skull(b, [(.56, .24, .20, .04), (.82, .26, .20, .0), (1.10, .13, .11, -.08)], (0, 1))
    for _ in both(b):
        b.gem((.23, .08, .84), .085, 'slag', d=(.85, .3, .5))
        b.spike((.10, -.10, 1.02), (.22, -.18, 1.18), (.04, -.24, 1.28), .04, segs=2, n=4)
    wing(b, 'Wing', (.66, .18, .20), .95, .62, .25, .14, 'flesh', 3, dihedral=.10)
    wing(b, 'Hind', (.60, .02, -.42), .80, .54, .50, .10, 'flesh', 2)
    B.finish()
    return B.ob, B.rig


def move_puffer(B):
    fly_clips(B, ['Wing', 'Hind'], .50, 10, .06, lag=1.0)


# ==================================================================== T3 and T4

def urchin():
    """The moving defence: a ball of spines that hangs in the air. Nothing flies near it."""
    B, b = begin('Urchin', 'CHA0303', (0, 0, 0))
    b.use('Body')
    egg(b, (0, 0, 0), .80, 'slag', (0, 1, 0), 1.0, 14)
    pts = []
    for k in range(20):
        y = 1 - 2 * (k + .5) / 20
        a = k * 2.39996
        q = math.sqrt(1 - y * y)
        pts.append(V((C_(a) * q, y, S(a) * q)))
    for k, u in enumerate(pts):         # plates with fire between them
        X, Y, Z = b.frame(u)
        ring_ = lambda r, h: [u * h + (X * C_(w) + Y * S(w)) * r for w in (2 * PI * j / 6 + k for j in range(6))]
        b.loft([ring_(.30, .74), ring_(.33, .90), ring_(.24, 1.03), ring_(.12, 1.08)], 'team' if k % 6 == 2 else 'iron', (False, True))
    b.add_bone('Spines', (0, 0, 0), (0, 1.0, 0), 'Body')
    b.use('Spines')
    for k, u in enumerate(pts):
        l = 1.10 if k % 3 == 0 else .72
        o = V((-u.z, .25, u.x))
        b.spike(u * 1.00, u * (1.02 + l * .5) + o * .10, u * (1.02 + l) + o * .02, .095, segs=4, n=6)
        if k % 3 == 0:
            b.gem(u * 1.10, .13, 'slag', d=u, long=.6)
    for i, k in enumerate((3, 6, 9, 12, 15, 18)):
        b.add_bone(f'Muzzle{i + 1}', pts[k] * 2.0, pts[k] * 2.3, 'Spines')
    b.use('Body')
    for k in range(7):                  # what hangs from it
        w = 2 * PI * k / 7
        p = V((C_(w) * .42, -.86, S(w) * .42))
        bead(b, [p, p + V((C_(w) * .20, -.55, S(w) * .20)), p + V((C_(w) * .06, -1.15, S(w) * .06)), p + V((C_(w) * .24, -1.70 - .2 * (k % 2), S(w) * .24))], .035, (.4, .75, 1), 'tendon', 'spore', 2.0)
    wing(b, 'Wing', (.86, .20, 0), .95, .80, .10, .12, 'flesh', 3)
    B.finish()
    return B.ob, B.rig


def move_urchin(B):
    fly_clips(B, ['Wing'], .40, 60, .12, lambda u, a: {'Spines': [('y', 2 * PI * u)]}, beats=1)
    B.clip('shoot', 10, lambda u: ({'Body': [('move', (0, -.05 * S(PI * u), 0))]}, {}))


def harrow():
    """Strategic bomber: it carries an egg as big as itself."""
    B, b = begin('Harrow', 'CHA0304', (0, 0, 0))
    b.use('Body')
    trunk(b, [(2.10, .20, .18, .14), (1.55, .42, .36, .20), (.70, .66, .52, .24), (-.40, .66, .54, .24), (-1.40, .42, .38, .18), (-2.30, .20, .20, .12), (-3.10, .06, .06, .06)], 'flesh', 13)
    for i, z in enumerate((1.25, .70, .12, -.46, -1.04, -1.58)):
        w = (.56, .72, .80, .78, .62, .46)[i]
        b.plate((0, .24, z), w, w * .74, .34, -.05, team=i in (1, 3))
        b.spike((0, .60 + .10 * (i in (1, 2, 3)), z - .10), (0, .98, z - .25), (0, 1.10, z - .72), .10, segs=3, n=5)
    b.add_bone('Head', (0, .16, 2.0), (0, .1, 2.8), 'Body')
    b.use('Head')
    skull(b, [(1.90, .26, .22, .20), (2.30, .36, .27, .18), (2.86, .24, .18, .06), (3.36, .09, .08, -.06)], (0, 3), 'bone')
    for _ in both(b):
        for z, x, r in ((2.42, .335, .075), (2.62, .29, .060), (2.80, .24, .045)):
            b.gem((x, .20 - (z - 2.4) * .2, z), r, 'slag', d=(.85, .35, .4))
        b.spike((.26, .32, 2.10), (.62, .62, 1.96), (.74, .70, 1.36), .11, segs=5, n=5)
        b.spike((.18, -.04, 2.70), (.40, -.22, 3.04), (.08, -.34, 3.30), .075, segs=4, n=5)
    b.add_bone('Bomb', (0, -.60, .1), (0, -.6, .8), 'Body')
    b.use('Bomb')
    seedbody(b, V((0, -.62, .10)), .50, 46)
    b.use('Body')
    for _ in both(b):                   # it holds it with its legs
        for z in (.95, .30, -.35, -.95):
            b.spike((.42, .02, z), (1.02, -.62, z), (.12, -1.24, z * .8), .095, segs=6, n=5, up=(0, 0, 1))
        for z in (.35, -.35):
            egg(b, (.62, .16, z), .20, 'slag', (1, 0, 0), .8, 9)
    b.add_bone('Muzzle', (0, -1.0, 0), (0, -1.4, 0), 'Body')
    wing(b, 'Wing', (.56, .36, .70), 4.0, 1.9, .30, .42, 'flesh', 5, edge='iron', lobes=.22)
    wing(b, 'Tail', (.22, .20, -1.75), 1.5, .95, .55, .16, 'flesh', 3, edge='iron')
    B.finish()
    return B.ob, B.rig


def move_harrow(B):
    fly_clips(B, ['Wing', 'Tail'], .20, 40, .08, lambda u, a: {'Head': [('x', .04 * S(a - 1)), ('y', .05 * S(a))]})


def snatcher():
    """Heavy gunship: it picks one up, and gives it back from above."""
    B, b = begin('Snatcher', 'CHA0305', (0, 0, 0))
    b.use('Body')
    trunk(b, [(1.45, .30, .26, .22), (.90, .58, .46, .26), (.10, .72, .54, .28), (-.70, .56, .44, .24), (-1.20, .30, .26, .16)], 'flesh', 13)
    for z, w in ((.95, .66), (.38, .82), (-.24, .80), (-.80, .62)):
        b.plate((0, .30, z), w, .54, .36, -.04, team=z in (.38, -.24))
    b.add_bone('Abdomen', (0, .16, -1.1), (0, .1, -2.2), 'Body')
    b.use('Abdomen')
    curve(b, [(0, .16, -1.10), (0, .30, -1.70), (0, .18, -2.40), (0, -.22, -2.90), (0, -.70, -2.96)], [.24, .46, .50, .32, .08], 'slag', 12)
    for (y, z), q in zip(((.24, -1.46), (.28, -1.92), (.12, -2.40), (-.14, -2.74)), (.42, .55, .54, .42)):
        b.loft([zring(z + e, q * k, q * k, y, 12) for e, k in ((-.12, .88), (0, 1.0), (.12, .90))], 'iron', (False, False))
    b.spike((0, -.62, -2.95), (0, -1.10, -2.80), (0, -1.30, -2.30), .11, segs=4, n=5)
    b.use('Body')
    skull(b, [(1.30, .34, .27, .24), (1.72, .42, .32, .18), (2.20, .26, .20, .0), (2.58, .10, .09, -.14)], (0, 3))
    for n in both(b):
        b.gem((.36, .28, 1.82), .15, 'slag', d=(.85, .35, .4))
        b.spike((.20, .0, 2.20), (.46, -.18, 2.56), (.08, -.32, 2.86), .08, segs=4, n=5)
        A = V((.72, .10, 1.05))         # one gun on each shoulder
        marrow(b, A, (.06, -.16, 1), 1.15, .42, sacs=2, teeth=6, team=False)
        b.add_bone('Muzzle_' + n, A + V((.07, -.20, 1.3)), A + V((.07, -.25, 1.6)), 'Body')
    for i, z in enumerate((.70, -.55)):  # four talons
        for n in both(b):
            k = f'Talon{i + 1}_{n}'
            P = [V((.46, -.02, z)), V((1.00, -.40, z + .20 * (1 - 2 * i))), V((.92, -1.20, z + .10 * (1 - 2 * i))), V((.18, -1.72, z * .55))]
            b.add_bone(k, P[0], P[1], 'Body')
            b.use(k)
            b.joint(P[0], .20, 'tendon')
            b.tube(P[0], P[1], .15, .12, 'tendon', n=7, ribs=2)
            b.lame(P[0], P[1], .24, .20, .05, up=(.4, 1, 0))
            b.joint(P[1], .14)
            b.tube(P[1], P[2], .12, .09, 'tendon', n=7, ribs=2)
            b.lame(P[1], P[2], .20, .16, .04, up=(1, .2, 0), stripe=False)
            for q in (-.26, 0, .26):
                b.spike(P[2], P[2].lerp(P[3], .5) + V((.18, -.20, q)), P[3] + V((0, 0, q * 1.3)), .085, segs=4, n=5)
    b.add_bone('Grip', (0, -1.35, .05), (0, -1.35, .4), 'Body')
    wing(b, 'Wing', (.50, .62, .72), 3.0, .95, .10, .26, 'flesh', 3, dihedral=.12)
    wing(b, 'Hind', (.48, .58, .05), 2.4, .80, .34, .20, 'flesh', 3, dihedral=.06)
    B.finish()
    return B.ob, B.rig


def move_snatcher(B):
    hang = lambda u, a: {f'Talon{i}_{n}': [('z', s * (.10 * S(a / 1 + i)))] for i in (1, 2) for n, s in (('L', 1), ('R', -1))}
    fly_clips(B, ['Wing', 'Hind'], .60, 8, .03, lambda u, a: {'Abdomen': [('x', .03 * S(a))]}, lag=2.2)
    def grab(u):
        k, h = swing(u, .35, .55)
        m = flaps(['Wing', 'Hind'], 2 * PI * u * 3, .6, 2.2)
        for i in (1, 2):
            for n, s in (('L', 1), ('R', -1)):
                m[f'Talon{i}_{n}'] = [('z', s * (.55 * k - .20 * h))]
        m['Abdomen'] = [('x', .3 * k)]
        return m, {}
    B.clip('grab', 24, grab)
    def hold(u):
        m = flaps(['Wing', 'Hind'], 2 * PI * u, .75, 2.2)
        for i in (1, 2):
            for n, s in (('L', 1), ('R', -1)):
                m[f'Talon{i}_{n}'] = [('z', -s * .18)]
        return m, {}
    B.clip('hold', 8, hold)


def womb():
    """Kamikaze of T3: what it is full of comes out fighting."""
    B, b = begin('Womb', 'CHA0306', (0, 0, 0))
    b.use('Body')
    trunk(b, [(1.60, .26, .22, .24), (1.10, .56, .46, .22), (.35, .92, .82, .02), (-.60, 1.00, .92, -.06), (-1.45, .68, .62, .04), (-2.05, .28, .26, .14), (-2.45, .08, .08, .18)], 'flesh', 15)
    for z, w in ((.95, .70), (.40, .98), (-.22, 1.08), (-.84, 1.06), (-1.42, .78)):
        b.plate((0, .16, z), w, .86, .36, -.03, team=z in (.40, -.84))
    for n in both(b):                   # and you can see them inside
        for z, y, r in ((.45, -.30, .34), (-.20, -.36, .44), (-.90, -.30, .38)):
            egg(b, (.72 if r < .4 else .78, y, z), r, 'slag', (1, -.25, 0), .75, 10)
            for q in range(3):
                b.spike((.86 + r * .5, y + r * .55, z - r * .6 + q * r * .55), (.96 + r * .5, y, z - r * .5 + q * r * .55), (.84 + r * .4, y - r * .62, z - r * .4 + q * r * .45), .045, segs=4, n=4)
    skull(b, [(1.42, .32, .26, .26), (1.80, .38, .30, .20), (2.26, .22, .18, .04), (2.60, .08, .07, -.10)], (0, 3), 'bone')
    for _ in both(b):
        b.gem((.34, .28, 1.88), .085, 'slag', d=(.85, .35, .4))
        b.gem((.29, .22, 2.06), .060, 'slag', d=(.85, .35, .4))
        b.spike((.26, .40, 1.62), (.70, .74, 1.50), (.78, .72, .86), .11, segs=5, n=5)
        b.spike((.16, -.02, 2.24), (.36, -.20, 2.54), (.06, -.30, 2.74), .065, segs=3, n=5)
    danglers(b, [(.3, -.9, -.4), (-.3, -.95, -.6), (0, -.95, .1), (.2, -.8, -1.1), (-.25, -.8, .5)], 1.0, .025, 'spore', 'tendon', 5)
    wing(b, 'Wing', (.66, .60, .60), 2.3, 1.10, .22, .24, 'flesh', 4)
    wing(b, 'Hind', (.62, .52, -.75), 1.8, .95, .46, .18, 'flesh', 3)
    B.finish()
    return B.ob, B.rig


def move_womb(B):
    fly_clips(B, ['Wing', 'Hind'], .42, 16, .06)
    B.clip('dive', 8, lambda u: ({f'{w}_{n}': [('y', s * .80), ('z', s * .08 * S(2 * PI * u))] for w in ('Wing', 'Hind') for n, s in (('L', 1), ('R', -1))}, {}))


def vespid():
    """What the Vespiary sends."""
    B, b = begin('Vespid', 'CHA9001', (0, 0, 0))
    b.use('Body')
    egg(b, (0, 0, .20), .17, 'iron', (0, 0, 1), 1.0, 8)
    egg(b, (0, .02, .52), .14, 'iron', (0, 0, 1), 1.0, 8)
    curve(b, [(0, 0, .06), (0, .04, -.24), (0, -.06, -.58), (0, -.28, -.78)], [.07, .20, .17, .04], 'slag', 8)
    for y, z, q in ((.03, -.16, .20), (-.01, -.40, .21)):
        b.loft([zring(z + e, q * k, q * k, y, 8) for e, k in ((-.05, .9), (0, 1.0), (.05, .9))], 'team' if z > -.2 else 'iron', (False, False))
    b.spike((0, -.26, -.76), (0, -.42, -.74), (0, -.52, -.60), .035, segs=2, n=4)
    b.add_bone('Muzzle', (0, -.4, -.6), (0, -.5, -.4), 'Body')
    for _ in both(b):
        b.gem((.11, .05, .58), .055, 'spore', d=(.8, .3, .5))
        b.spike((.05, -.05, .62), (.14, -.08, .76), (.02, -.10, .84), .025, segs=2, n=4)
        curve(b, [(.10, -.10, .22), (.24, -.24, .20), (.18, -.40, .05)], [.025, .02, .008], 'iron', 4)
    wing(b, 'Wing', (.10, .13, .22), .95, .34, .26, .10, 'flesh', 1, dihedral=.15)
    B.finish()
    return B.ob, B.rig


def move_vespid(B):
    fly_clips(B, ['Wing'], .85, 5, .02)


def vespiary():
    """T4: a nest that floats. It breeds, and they come and go."""
    B, b = begin('Vespiary', 'CHA0401', (0, 0, 0))
    b.use('Body')
    # the nest: floors of comb, one under another, each with its roof of paper
    for i, (y, r, h) in enumerate(((1.05, 1.90, .95), (.05, 2.45, 1.10), (-1.05, 2.15, 1.05), (-2.05, 1.45, .95))):
        wob = [1 + .06 * S(3 * k + i) for k in range(18)]
        ring_ = lambda q, yy: [(C_(2 * PI * k / 18) * q * wob[k], yy, S(2 * PI * k / 18) * q * wob[k]) for k in range(18)]
        b.loft([ring_(r * .30, y + h * .62), ring_(r * .72, y + h * .46), ring_(r, y), ring_(r * 1.05, y - h * .30), ring_(r * .90, y - h * .42), ring_(r * .50, y - h * .30)], 'fungus', (True, True))
        b.loft([ring_(r * 1.055, y - h * .20), ring_(r * 1.085, y - h * .28), ring_(r * 1.04, y - h * .37)], 'iron', (False, False))
        n = (9, 12, 10, 7)[i]
        for k in range(n):              # doors, with light inside
            w = 2 * PI * (k + .5 * (i % 2)) / n
            u = V((C_(w), .10, S(w)))
            p = V((C_(w) * r * .86, y + h * .14, S(w) * r * .86))
            cell(b, p, u, .27, .30, 'slag', 'tendon', 6)
        for k in range(8):
            w = 2 * PI * k / 8 + .4 * i
            petal(b, w, [(r * .34, y + h * .66), (r * .74, y + h * .58), (r * 1.02, y + h * .16), (r * 1.16, y - h * .34)], .36, 'iron', .07, team=k % 4 == 0 and i in (1, 2), tip=.10)
    b.spike((0, -2.2, 0), (0, -3.3, .1), (.25, -4.3, .5), .62, 'bone', segs=8, n=9)
    for k in range(6):
        w = 2 * PI * k / 6 + .3
        b.spike((C_(w) * .62, -2.35, S(w) * .62), (C_(w) * .92, -3.0, S(w) * .92), (C_(w) * .62, -3.75, S(w) * .62), .16, segs=4, n=6)
    # what holds it up
    b.add_bone('Bags', (0, 1.6, 0), (0, 3.0, 0), 'Body')
    b.use('Bags')
    for x, y, z, r in ((0, 3.05, .1, 1.35), (1.45, 2.55, .55, 1.0), (-1.45, 2.60, .45, 1.05), (.75, 2.55, -1.25, 1.0), (-.80, 2.50, -1.20, .95), (.10, 2.40, 1.45, .85)):
        gasbag(b, (x, y, z), r, 'flesh' if r > 1.2 else 'fungus', 1.0, 9)
        curve(b, [(x * .9, y - r * .8, z * .9), (x * .55, y - r * 1.2, z * .55), (x * .25, 1.35, z * .25)], [.13, .10, .16], 'tendon', 6)
    for k in range(5):
        w = 2 * PI * k / 5 + .7
        shroom(b, (C_(w) * 1.15, 1.85, S(w) * 1.15), .34, .28, (C_(w) * .6, 1, S(w) * .6), .5, 10)
    # arms that trail
    for k in range(6):
        w = 2 * PI * k / 6
        n = f'Arm{k + 1}'
        p = V((C_(w) * 1.9, -1.4, S(w) * 1.9))
        b.add_bone(n, p, p + V((C_(w), -2, S(w))), 'Body')
        b.use(n)
        u = V((C_(w), 0, S(w)))
        vine(b, smooth([p - u * .5 + V((0, .3, 0)), p + u * .55 + V((0, -.55, 0)), p + u * .75 + V((0, -1.7, 0)), p + u * .35 + V((0, -2.8, 0)), p + u * .65 + V((0, -3.6, 0))], 2), [.17, .16, .145, .13, .115, .10, .08, .06, .025], 'tendon', 7)
        for t, q in ((-1.0, .74), (-1.9, .72), (-2.7, .38)):
            egg(b, p + u * q + V((0, t, 0)), .13, 'spore', u, 1.0, 7)
    b.use('Body')
    for i in range(4):                  # and it stings
        w = PI / 2 * i + PI / 4
        u = V((C_(w), -.15, S(w)))
        p = V((C_(w) * 2.2, -.55, S(w) * 2.2))
        marrow(b, p, u, 1.25, .46, sacs=1, teeth=6, team=False, up=(0, 1, 0))
        b.add_bone(f'Muzzle{i + 1}', p + u * 1.4, p + u * 1.7, 'Body')
    b.add_bone('Door', (0, -.2, 2.5), (0, -.2, 2.9), 'Body')
    BARE or specks(b, 40, ((-3.4, 3.4), (-3.0, 3.4), (-3.4, 3.4)), .035)
    B.finish()
    return B.ob, B.rig


def move_vespiary(B):
    def fn(u):
        a = 2 * PI * u
        return {'Body': [('move', (0, .14 * S(a), 0)), ('z', .015 * S(a + 1))], 'Bags': [('x', .02 * S(a)), ('z', .02 * C_(a))],
                **{f'Arm{k + 1}': [('x', .10 * S(a + k)), ('z', .08 * C_(a + k * 1.3))] for k in range(6)}}, {}
    B.clip('idle', 90, fn, step=3)


# ==================================================================== where they are born

def spire(stage=1):
    """The pit of those that fly: a hollow tower, and they leave from the top."""
    B, b = begin('Spire' + ('' if stage == 1 else str(stage)), {1: 'CHB0102', 2: 'CHB0202', 3: 'CHB0302'}[stage], (0, 1, 0))
    b.use('Body')
    k = (1, 1.12, 1.25)[stage - 1]
    H = (3.0, 4.2, 5.6)[stage - 1]
    mound(b, 2.35 * k, .75, 61 + stage, 'flesh', 24, hole=0, lumps=.12)
    roots(b, 14, 1.6, 3.5 * k, .20, 62)
    ring_ = lambda q, y, n=16, w0=0: [(C_(2 * PI * j / n + w0) * q, y, S(2 * PI * j / n + w0) * q) for j in range(n)]
    b.loft([ring_(1.75 * k, .30), ring_(1.38 * k, H * .22), ring_(1.02 * k, H * .50), ring_(.92 * k, H * .74), ring_(1.16 * k, H * .92), ring_(1.40 * k, H), ring_(1.18 * k, H * 1.01), ring_(.80 * k, H * .86), ring_(.62 * k, H * .55)], 'tendon', (False, False))
    b.loft([ring_(.66 * k, H * .62), ring_(.12, H * .56)], 'slag', (False, True))
    for j in range(8):              # ribs up the tower
        w = 2 * PI * j / 8
        u = V((C_(w), 0, S(w)))
        curve(b, [u * 2.15 * k + V((0, .25, 0)), u * 1.55 * k + V((0, H * .22, 0)), u * 1.16 * k + V((0, H * .50, 0)), u * 1.08 * k + V((0, H * .76, 0)), u * 1.52 * k + V((0, H * .98, 0))], [.17 * k, .15 * k, .13 * k, .12 * k, .10 * k], 'bone', 6)
        b.spike(u * 1.50 * k + V((0, H * .98, 0)), u * 1.86 * k + V((0, H * 1.10, 0)), u * 1.30 * k + V((0, H * 1.30, 0)), .13 * k, segs=5, n=6, up=u)
        petal(b, w + PI / 8, [(1.30 * k, .55), (1.62 * k, H * .20), (1.20 * k, H * .44), (1.10 * k, H * .62)], .34 * k, 'iron', .08, team=j % 4 == 0, tip=.15)
    n = 3 + 2 * stage
    for i in range(n):              # cells on the sides, and ledges to land on
        w, y = 2.4 * i + .5, H * (.30 + .50 * i / n)
        q = 1.42 * k - (y / H) * .45 * k
        cell(b, (C_(w) * q, y, S(w) * q), (C_(w), .15, S(w)), .30, .32, 'slag', 'fungus', 7)
    for i in range(2 + stage):
        w, y = 1.9 * i + 1.1, H * (.36 + .16 * i)
        q = 1.30 * k
        shroom(b, (C_(w) * (q + .25), y, S(w) * (q + .25)), .52, .26, (C_(w) * .25, 1, S(w) * .25), .3, 12)
    if stage > 1:                   # smaller towers around
        for i in range(3 if stage == 2 else 4):
            w = 2 * PI * i / (3 if stage == 2 else 4) + .8
            c = (C_(w) * 2.25 * k, S(w) * 2.25 * k)
            h = H * (.42 + .10 * (i % 2))
            b.loft([_ring(c, .62, .2, 10), _ring(c, .42, h * .45, 10), _ring(c, .38, h * .75, 10), _ring(c, .56, h, 10), _ring(c, .40, h * .98, 10), _ring(c, .24, h * .80, 10)], 'tendon', (False, False))
            b.loft([_ring(c, .27, h * .84, 10), _ring(c, .04, h * .78, 10)], 'slag', (False, True))
            for j in range(5):
                a = 2 * PI * j / 5
                b.spike((c[0] + C_(a) * .54, h * .97, c[1] + S(a) * .54), (c[0] + C_(a) * .70, h * 1.12, c[1] + S(a) * .70), (c[0] + C_(a) * .42, h * 1.30, c[1] + S(a) * .42), .07, segs=3, n=5)
    if stage == 3:
        for x, z, r in ((1.0, .6, .62), (-.9, .75, .55), (.1, -1.15, .66)):
            gasbag(b, (x * 1.35, H * 1.42, z * 1.35), r, 'fungus', 1.05, 7)
            curve(b, [(x * 1.35, H * 1.42 - r, z * 1.35), (x * 1.4, H * 1.12, z * 1.4), (x * 1.32, H * .95, z * 1.32)], [.05, .05, .08], 'tendon', 5)
    b.add_bone('Nest', (0, H * .98, 0), (0, H * 1.2, 0), 'Body')
    b.add_bone('Swarm', (0, H * 1.25, 0), (0, H * 1.5, 0), 'Body')
    b.use('Swarm')
    R = random.Random(9)
    for i in range(4 + 2 * stage):  # somebody is always flying around
        w, q = R.uniform(0, 2 * PI), R.uniform(1.0, 1.9) * k
        c = V((C_(w) * q, H * R.uniform(1.02, 1.38), S(w) * q))
        egg(b, c, .085, 'iron', (-S(w), 0, C_(w)), 1.6, 6)
        for s in (1, -1):
            o = V((C_(w), .5, S(w))) * s
            b.loft([[c, c + V((0, .02, 0)), c + V((-S(w), 0, C_(w))) * .06], [c + V((o.x * .28, .14, o.z * .28))] * 3], 'fungus')
    B.finish()
    return B.ob, B.rig


def move_spire(B):
    B.clip('idle', 90, lambda u: ({'Swarm': [('y', 2 * PI * u), ('move', (0, .12 * S(4 * PI * u), 0))]}, {}), step=3)


def roost():
    """Where the ones that fly are mended."""
    B, b = begin('Roost', 'CHB5202', (0, .6, 0))
    b.use('Body')
    mound(b, 1.7, .5, 71, 'flesh', 18)
    roots(b, 10, 1.0, 2.6, .16, 72)
    curve(b, [(0, .2, 0), (.12, 1.2, -.08), (-.05, 2.2, .05), (.05, 3.0, 0)], [.42, .28, .22, .20], 'tendon', 9)
    for i, (y, w, l) in enumerate(((1.30, .4, 1.5), (1.75, 2.5, 1.35), (2.20, 4.5, 1.25), (2.62, 1.2, 1.0))):
        u = V((C_(w), 0, S(w)))
        curve(b, [V((0, y, 0)), u * l * .5 + V((0, y + .22, 0)), u * l + V((0, y + .20, 0))], [.13, .10, .07], 'tendon', 6)
        shroom(b, u * l + V((0, y + .22, 0)), .62 - .06 * i, .24, (0, 1, 0), .15, 12)
        egg(b, u * l + V((0, y + .02, 0)), .16, 'spore', (0, -1, 0), 1.2, 8)
        petal(b, w + .5, [(.22, y - .35), (.46, y - .15), (.58, y + .2), (.44, y + .6)], .18, 'iron', .05, team=i % 2 == 0, tip=.1)
    b.loft([_ring((.05, 0), .50, 3.02, 12), _ring((.05, 0), .62, 3.20, 12), _ring((.05, 0), .30, 3.10, 12)], 'bone', (False, False))
    egg(b, (.05, 3.18, 0), .30, 'spore', (0, 1, 0), 1.0, 10)
    B.finish()
    return B.ob, B.rig


def larva():
    B, b = begin('Larva', 'CHX0010', (0, 0, 0))
    b.use('Body')
    curve(b, [(0, .05, .55), (0, .0, .25), (0, .06, -.05), (0, -.02, -.35), (0, .08, -.62)], [.10, .19, .22, .18, .05], 'fungus', 8)
    for z in (.30, .08, -.14, -.34):
        b.loft([zring(z + e, .23 * q, .23 * q, .03, 8) for e, q in ((-.04, .9), (0, 1.0), (.04, .9))], 'flesh', (False, False))
    for k in range(4):
        w = PI / 2 * k + .7
        b.spike((C_(w) * .06, .05 + S(w) * .06, .55), (C_(w) * .16, .05 + S(w) * .16, .72), (C_(w) * .03, .05 + S(w) * .03, .84), .03, segs=2, n=4)
    B.finish()
    return B.ob, B.rig


SKY = {
    'Flit': (flit, move_flit, 256, .45), 'Spitfly': (spitfly, move_spitfly, 256, .40), 'Smearwing': (smearwing, move_smearwing, 512, .36), 'Cinderfly': (cinderfly, move_cinderfly, 256, .42), 'Podbearer': (podbearer, move_podbearer, 512, .34),
    'Razorwing': (razorwing, move_razorwing, 512, .36), 'Drencher': (drencher, move_drencher, 512, .36), 'Gannet': (gannet, move_gannet, 512, .36), 'Broodrain': (broodrain, move_broodrain, 512, .34), 'Martyr': (martyr, move_martyr, 512, .36),
    'Puffer': (puffer, move_puffer, 256, .36), 'Urchin': (urchin, move_urchin, 512, .34), 'Harrow': (harrow, move_harrow, 1024, .32), 'Snatcher': (snatcher, move_snatcher, 1024, .30), 'Womb': (womb, move_womb, 512, .32),
    'Vespid': (vespid, move_vespid, 256, .45), 'Vespiary': (vespiary, move_vespiary, 1024, .30), 'Spire': (spire, move_spire, 512, .34), 'Spire2': (lambda: spire(2), move_spire, 1024, .32), 'Spire3': (lambda: spire(3), move_spire, 1024, .30),
    'Roost': (roost, None, 512, .34), 'Larva': (larva, None, 128, .6),
}
GAME.update(SKY)
MODELS.update({k: v[0] for k, v in SKY.items()})
