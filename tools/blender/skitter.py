"""Skitter: T1 raider of the Chthon. Builds the model, the rig and its clips."""
import math
import os
import bpy
from mathutils import Matrix, Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, 'chthon.py'), encoding='utf-8').read(), 'chthon.py', 'exec'))

LEGS = {   # hip, knee, ankle, foot of the left side; the right one mirrors it
    'Front': ((.27, 1.00, .36), (.84, 1.60, .66), (1.14, .74, 1.02), (1.27, .0, 1.16)),
    'Rear': ((.27, 1.00, -.34), (.88, 1.68, -.62), (1.24, .76, -1.04), (1.40, .0, -1.20)),
}
MOUTH = (0, .92, 1.62)
ID = 'CHL0101'                   # the unit's id in the game, and its root bone


def build():
    b = Builder('Skitter')
    b.add_bone(ID, (0, 0, 0), (0, .4, 0))
    b.add_bone('Body', (0, 1.0, 0), (0, 1.0, .5), ID)
    b.add_bone('Head', (0, 1.0, .58), (0, .98, 1.1), 'Body')
    b.add_bone('Tail', (0, 1.03, -.55), (0, 1.05, -1.2), 'Body')
    b.add_bone('Mouth', MOUTH, (0, .92, 1.8), 'Head')

    # --- body: a ribbed core under four overlapping plates
    b.use('Body')
    def ring(z, w, h, y):
        return [(math.cos(t) * w, y + math.sin(t) * h, z) for t in (2 * math.pi * k / 8 + math.pi / 8 for k in range(8))]
    core = []
    for k in range(13):
        z = .66 - .11 * k
        g = math.sin(math.pi * (k + 1.6) / 15.5) ** .6 * (1 if k % 2 else .86)
        core.append(ring(z, .30 * g, .25 * g, 1.0))
    b.loft(core, 'tendon')
    for z, w, h, l, t in ((.44, .39, .30, .25, .30), (.10, .48, .385, .27, .27), (-.25, .44, .35, .26, .25)):
        b.plate((0, 1.05, z), w, h, l, t)
    # slag burning between the plates, on the flanks
    for s in (1, -1):
        b.side = s
        for z in (.27, -.08):
            b.loft([[(.27, .955, z + .13), (.315, .90, z + .13), (.24, .85, z + .13)],
                    [(.31, .965, z), (.375, .895, z), (.27, .83, z)],
                    [(.27, .955, z - .13), (.315, .90, z - .13), (.24, .85, z - .13)]], 'slag')
    b.side = 1
    # dorsal spines, one behind each plate
    for z, y, r in ((.30, 1.38, .046), (-.05, 1.46, .056), (-.40, 1.42, .05)):
        b.spike((0, y - .05, z), (0, y + .20, z - .12), (0, y + .24, z - .42), r, flat=.7)

    # --- tail: a wedge with two short stings
    b.use('Tail')
    b.loft([ring(-.5, .17, .15, 1.03), ring(-.62, .14, .12, 1.03), ring(-.72, .16, .13, 1.03)], 'tendon')
    b.plate((0, 1.06, -.66), .30, .24, .20, .2, flare=.98, team=False)
    b.loft([[(x * w, y * h + 1.03, z) for x, y in ((1, .1), (.5, .9), (-.5, .9), (-1, .1), (-.55, -.7), (.55, -.7))]
            for z, w, h in ((-.70, .25, .20), (-.90, .215, .185), (-1.20, .08, .08))], 'iron')
    b.loft([[(x * w, 1.03 + y * h, z) for x, y in ((1, .5), (.4, 1.1), (-.4, 1.1), (-1, .5))]
            for z, w, h in ((-.88, .085, .175), (-.98, .075, .155), (-1.12, .03, .11))], 'team')
    for s in (1, -1):
        b.side = s
        b.spike((.10, 1.05, -.98), (.20, 1.10, -1.28), (.10, 1.30, -1.52), .05, flat=.7)
    b.side = 1

    # --- head: a low wedge with a brow over the eyes
    b.use('Head')
    b.tube((0, 1.0, .5), (0, 1.0, .82), .17, .14, 'tendon', n=8, ribs=3)
    sec = [(1, .05), (.86, .55), (.36, 1), (-.36, 1), (-.86, .55), (-1, .05), (-.62, -.75), (.62, -.75)]
    head = [(.66, .19, .13, 1.05), (.78, .27, .19, 1.04), (.98, .265, .17, 1.01), (1.18, .19, .115, .965), (1.34, .10, .06, .93)]
    b.loft([[(x * w, c + y * h, z) for x, y in sec] for z, w, h, c in head], 'iron')
    b.loft([[(x * w, c + y, z) for x, y in ((1, 0), (.6, .035), (-.6, .035), (-1, 0))]
            for z, w, c in ((.76, .06, 1.215), (.92, .075, 1.195), (1.12, .05, 1.11), (1.24, .02, 1.05))], 'team')
    b.loft([[(x * .055, .885 + y * .022, z) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for z in (1.20, 1.325)], 'slag')
    for s in (1, -1):
        b.side = s
        b.gem((.165, 1.045, 1.12), .052, d=(.7, .25, .9))
        b.gem((.222, 1.065, .97), .036, d=(1, .3, .4))
        # brow: throws the eyes into shadow
        b.loft([[(.10, 1.16, .86), (.27, 1.13, .84), (.27, 1.095, .84), (.12, 1.10, .86)],
                [(.10, 1.135, 1.05), (.255, 1.105, 1.04), (.245, 1.085, 1.04), (.11, 1.09, 1.05)],
                [(.09, 1.075, 1.23), (.165, 1.06, 1.22), (.16, 1.045, 1.22), (.10, 1.045, 1.23)]], 'iron')
        b.spike((.22, 1.12, .88), (.33, 1.24, .70), (.30, 1.36, .46), .045, flat=.6)

    # --- jaws: two hooked blades
    for s, n in ((1, 'Jaw_L'), (-1, 'Jaw_R')):
        b.side = s
        b.add_bone(n, (.17, .92, 1.08), (.34, .82, 1.45), 'Head')
        b.use(n)
        b.joint((.17, .92, 1.08), .07, 'tendon')
        b.spike((.17, .92, 1.08), (.52, .80, 1.45), (.05, .74, 1.86), .098, n=6, segs=6, flat=1.0, up=(1, 0, 0))
        b.loft([[(.20, .97, 1.12), (.30, .98, 1.14), (.31, .90, 1.14), (.20, .88, 1.12)],
                [(.27, .955, 1.28), (.37, .955, 1.30), (.38, .87, 1.30), (.28, .85, 1.28)],
                [(.285, .90, 1.42), (.33, .90, 1.44), (.335, .85, 1.44), (.29, .84, 1.42)]], 'iron')
        for q in ((.245, .855, 1.46), (.235, .82, 1.58)):
            b.spike(q, (q[0] - .07, q[1], q[2] + .02), (q[0] - .13, q[1] - .01, q[2] + .07), .028, n=4, segs=2)

    # --- legs
    g = .094
    for s, sn in ((1, 'L'), (-1, 'R')):
        b.side = s
        for name, (h, k, a, f) in LEGS.items():
            t, c, e = (f'{name}_{sn}_{x}' for x in ('Thigh', 'Shin', 'Claw'))
            b.add_bone(t, h, k, 'Body')
            b.add_bone(c, k, a, t)
            b.add_bone(e, a, f, c)
            h, k, a, f = map(V, (h, k, a, f))
            b.use(t)
            b.joint(h, g * 1.25, 'tendon')
            b.tube(h, k, g * .85, g * .6, 'tendon', n=6, ribs=5)
            b.lame(h, k, g * 1.6, g * 1.5, g * .35)
            b.use(c)
            b.joint(k, g * .98)
            up = (k - (h + a) / 2).normalized()
            b.spike(k, k + up * g * 1.6, k + up * g * 3.4, g * .58, segs=3)
            b.tube(k, a, g * .62, g * .42, 'tendon', n=6, ribs=6)
            out = V((up.x, .15, up.z))
            b.lame(k, a, g * 1.3, g * 1.3, g * .28, stripe=False, up=out)
            b.use(e)
            b.joint(a, g * .62, 'tendon')
            b.tube(a + (f - a) * .03, a + (f - a) * .13, g * .72, g * .72, 'slag', n=6, caps=(True, True))
            mid = a.lerp(f, .5) + V((up.x, 0, up.z)) * .05
            b.spike(a.lerp(f, .10), mid, f, g * .70, n=6, segs=4, up=(0, 0, 1))
            b.spike(a.lerp(f, .34), a.lerp(f, .42) - V((up.x, 0, up.z)) * .10, a.lerp(f, .62) - V((up.x, 0, up.z)) * .13, g * .26, n=4, segs=2)
    return b.finish()


def rest_leg(name, s):
    return [P((p[0] * s, p[1], p[2])) for p in LEGS[name]]


def feet(world, body, targets):
    """Fills in the legs so that the feet are at `targets`."""
    for (name, s), foot in targets.items():
        r = rest_leg(name, s)
        w = solve_leg(r, body @ r[0], foot)
        sn = 'L' if s > 0 else 'R'
        for part, m in zip(('Thigh', 'Shin', 'Claw'), w):
            world[f'{name}_{sn}_{part}'] = m


def follow(world, body, head=(0, 0, 0), jaw=0.0, tail=0.0):
    """Head: pitch, yaw, push. Jaws open by `jaw`."""
    world['Body'] = body
    h = body @ turn((0, 1.0, .58), (1, 0, 0), head[0], (0, 0, head[2])) @ turn((0, 1.0, .58), (0, 1, 0), head[1])
    world['Head'] = h
    world['Mouth'] = h
    world['Jaw_L'] = h @ turn((.17, .92, 1.08), (0, 1, 0), jaw)
    world['Jaw_R'] = h @ turn((-.17, .92, 1.08), (0, 1, 0), -jaw)
    world['Tail'] = body @ turn((0, 1.03, -.55), (1, 0, 0), tail)


WALK, BITE, DEATH, IDLE = 24, 16, 26, 60
STRIDE = 1.15


def animate(rig):
    ease = lambda t: t * t * (3 - 2 * t)
    # walk: diagonal pairs, feet on the ground 60 % of the time
    p = Poser(rig, 'Skitter_walk', WALK)
    phase = {('Front', 1): 0, ('Rear', -1): .06, ('Front', -1): .5, ('Rear', 1): .56}
    for f in range(WALK + 1):
        u = f / WALK
        w = {}
        body = turn((0, 1, 0), (1, 0, 0), .035 * math.sin(4 * math.pi * u), (0, .035 * math.cos(4 * math.pi * u) - .05, 0)) \
            @ turn((0, 1, 0), (0, 0, 1), .05 * math.sin(2 * math.pi * u)) @ turn((0, 1, 0), (0, 1, 0), .06 * math.cos(2 * math.pi * u))
        follow(w, body, (.05 * math.sin(4 * math.pi * u + 1), -.07 * math.cos(2 * math.pi * u), 0), .10 + .06 * math.sin(4 * math.pi * u), .08 * math.sin(4 * math.pi * u + 2))
        tg = {}
        for leg, ph in phase.items():
            t = (u + ph) % 1
            if t < .6:
                z, y = STRIDE * (.5 - t / .6), 0
            else:
                q = (t - .6) / .4
                z, y = STRIDE * (ease(q) - .5), .42 * math.sin(math.pi * q) ** .9
            tg[leg] = rest_leg(*leg)[3] + P((0, y, z))
        feet(w, body, tg)
        p.key(f, w)
    # bite: rear back, then snap
    p = Poser(rig, 'Skitter_bite', BITE)
    for f in range(BITE + 1):
        u = f / BITE
        back = ease(min(1, u / .35)) if u < .35 else 1 - ease(min(1, (u - .35) / .15))
        lunge = 0 if u < .35 else ease(min(1, (u - .35) / .15)) if u < .5 else 1 - ease((u - .5) / .5)
        body = turn((0, 1, -.3), (1, 0, 0), -.20 * back + .14 * lunge, (0, .04 * back - .06 * lunge, -.16 * back + .30 * lunge))
        w = {}
        jaw = .75 * back - .20 * lunge
        follow(w, body, (-.22 * back + .12 * lunge, 0, .10 * lunge), jaw, -.3 * back + .15 * lunge)
        feet(w, body, {(n, s): rest_leg(n, s)[3] for n in LEGS for s in (1, -1)})
        p.key(f, w)
    # idle: breathing and a look around
    p = Poser(rig, 'Skitter_idle', IDLE)
    for f in range(0, IDLE + 1, 3):
        a = 2 * math.pi * f / IDLE
        body = Matrix.Translation(P((0, .02 * math.sin(a) - .02, 0)))
        w = {}
        follow(w, body, (.03 * math.sin(a), .16 * math.sin(a), 0), .08 + .10 * max(0, math.sin(3 * a)), .06 * math.sin(a + 1))
        feet(w, body, {(n, s): rest_leg(n, s)[3] for n in LEGS for s in (1, -1)})
        p.key(f, w)
    # death: the legs give way and it rolls over on one side
    p = Poser(rig, 'Skitter_death', DEATH)
    for f in range(DEATH + 1):
        u = f / DEATH
        jump = math.sin(math.pi * min(1, u / .35)) * .18
        fall = ease(min(1, max(0, (u - .12) / .55)))
        body = turn((0, 1, 0), (0, 0, 1), .42 * fall, (0, jump - .74 * fall, 0)) @ turn((0, 1, 0), (1, 0, 0), .16 * fall)
        w = {}
        follow(w, body, (.35 * fall, .2 * fall, 0), .5 * math.sin(math.pi * min(1, u * 1.4)) + .15 * fall, .3 * fall)
        tg = {}
        for n in LEGS:
            for s in (1, -1):
                r = rest_leg(n, s)[3]
                tg[n, s] = V((r.x * (1 + (.28 if s > 0 else -.12) * fall), r.y * (1 + .15 * fall), .05 * fall))
        feet(w, body, tg)
        p.key(f, w)
    rig.animation_data.action = bpy.data.actions['Skitter_idle']


def scene():
    """A scene of its own; whatever was open stays as it was."""
    if 'Skitter' in bpy.data.scenes:
        old = bpy.data.scenes['Skitter']
        for o in list(old.collection.all_objects):
            bpy.data.objects.remove(o)
        if len(bpy.data.scenes) == 1:
            bpy.data.scenes.new('Scene')
        bpy.data.scenes.remove(old)
    for m in [m for m in bpy.data.materials if m.name.startswith('Chthon_')]:
        bpy.data.materials.remove(m)
    s = bpy.data.scenes.new('Skitter')
    bpy.context.window.scene = s
    s.render.fps = 30
    return s


def make():
    scene()
    ob, rig = build()
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0025, area_weight=.3)
    bpy.ops.object.mode_set(mode='OBJECT')
    animate(rig)
    return ob, rig


def export(ob, rig, folder):
    """Mesh and clips for the game."""
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    n = write_scm(ob, rig, os.path.join(folder, f'{ID}_lod0.scm'))
    rig.data.pose_position = 'POSE'
    for clip, frames in (('walk', WALK), ('bite', BITE), ('idle', IDLE), ('death', DEATH)):
        write_sca(rig, f'Skitter_{clip}', frames, os.path.join(folder, f'{ID}_a{clip}.sca'))
    return n
