"""The Long War: the pilot of the films of the Chthon. Every shot is a scene of its own.

    python film.py <folder with the cast> <folder for the frames> shot [first last step] [--scale .5]

The look: flat light with hard edges, colours that melt into a bright haze with the distance, and
silhouettes. The haze is in the materials, so that a frame needs no other pass.
"""
import math, os, random, sys
import bpy
import addon_utils
addon_utils.enable('cycles', default_set=True)
from mathutils import Vector as V, Matrix, Euler

CAST, OUT = sys.argv[1], sys.argv[2]
FPS, W, H = 30, 1280, 544        # the shots are timed at 30 a second
FILM = 24                        # and filmed at 24
COLOR = {'iron': (.040, .045, .070), 'tendon': (.17, .040, .045), 'bone': (.50, .42, .33), 'slag': (1, .28, .03), 'team': (.72, .05, .03), 'fungus': (.46, .36, .28), 'spore': (.42, .95, .16), 'crystal': (.30, .85, 1), 'flesh': (.30, .11, .11), 'ore': (.12, .72, .05), 'steel': (.17, .19, .22), 'dark': (.05, .05, .06)}
GLOW = {'slag': 2.0, 'spore': 1.1, 'crystal': 2.4, 'ore': 2}
S, C, PI = math.sin, math.cos, math.pi
smooth = lambda t: max(0, min(1, t)) ** 2 * (3 - 2 * max(0, min(1, t)))


def node(nt, kind, at=None, **k):
    n = nt.nodes.new(kind)
    for a, v in k.items(): setattr(n, a, v)
    return n


def sky_group(look):
    """The colours behind everything, by where they are on the screen: bands from the ground up, and a glow."""
    g = bpy.data.node_groups.new('Sky', 'ShaderNodeTree')
    g.interface.new_socket('Color', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = node(g, 'NodeGroupOutput'); co = node(g, 'ShaderNodeTexCoord'); sp = node(g, 'ShaderNodeSeparateXYZ')
    g.links.new(co.outputs['Window'], sp.inputs[0])
    r = node(g, 'ShaderNodeValToRGB'); e = r.color_ramp.elements
    for i, (p, c) in enumerate(look['bands']):
        q = e[i] if i < 2 else e.new(p)
        q.position, q.color = p, (*c, 1)
    g.links.new(sp.outputs['Y'], r.inputs[0])
    # the glow
    gx, gy, gr, gc, gk = look['glow']
    sub = node(g, 'ShaderNodeVectorMath', operation='SUBTRACT'); sub.inputs[1].default_value = (gx, gy, 0); g.links.new(co.outputs['Window'], sub.inputs[0])
    mul = node(g, 'ShaderNodeVectorMath', operation='MULTIPLY'); mul.inputs[1].default_value = (1 / gr, H / W / gr * 1.0, 0); g.links.new(sub.outputs[0], mul.inputs[0])
    ln = node(g, 'ShaderNodeVectorMath', operation='LENGTH'); g.links.new(mul.outputs[0], ln.inputs[0])
    m = node(g, 'ShaderNodeMath', operation='POWER'); inv = node(g, 'ShaderNodeMath', operation='SUBTRACT', use_clamp=True); inv.inputs[0].default_value = 1; g.links.new(ln.outputs['Value'], inv.inputs[1]); g.links.new(inv.outputs[0], m.inputs[0]); m.inputs[1].default_value = 2
    k = node(g, 'ShaderNodeMath', operation='MULTIPLY', name='glow'); g.links.new(m.outputs[0], k.inputs[0]); k.inputs[1].default_value = gk
    mx = node(g, 'ShaderNodeMix', data_type='RGBA', blend_type='ADD', clamp_factor=False); g.links.new(k.outputs[0], mx.inputs[0]); g.links.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*gc, 1)
    g.links.new(mx.outputs[2], out.inputs[0])
    return g


def paint(m, base, look, glow=0, pulse=False):
    """Light in flat steps, some colour in the shadows, a rim, and the haze."""
    m.use_nodes = True
    m.cycles.emission_sampling = 'NONE'         # it glows, but it lights nothing: no noise
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, 'ShaderNodeOutputMaterial')
    if glow:
        lit = node(nt, 'ShaderNodeEmission', name='glow'); lit.inputs[0].default_value = (*base, 1); lit.inputs[1].default_value = glow * look.get('hot', 1)
    else:
        geo = node(nt, 'ShaderNodeNewGeometry'); sep = node(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], sep.inputs[0])
        d = node(nt, 'ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*base, 1)
        # the shade: cold from above, warm from the ground
        r = node(nt, 'ShaderNodeValToRGB'); lo, hi = look['shade']
        r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = .25, (*[a * b + c for a, b, c in zip(base, lo, look['lift'])], 1)
        r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = .85, (*[a * b + c for a, b, c in zip(base, hi, look['lift'])], 1)
        h = node(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); h.inputs[1].default_value = h.inputs[2].default_value = .5; nt.links.new(sep.outputs['Z'], h.inputs[0]); nt.links.new(h.outputs[0], r.inputs[0])
        e = node(nt, 'ShaderNodeEmission'); nt.links.new(r.outputs[0], e.inputs[0])
        a = node(nt, 'ShaderNodeAddShader'); nt.links.new(d.outputs[0], a.inputs[0]); nt.links.new(e.outputs[0], a.inputs[1])
        for sd, se, sc in look['suns'][1:]:         # the other lights cast no shadow
            dt = node(nt, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); nt.links.new(geo.outputs['Normal'], dt.inputs[0]); dt.inputs[1].default_value = -V(sd).normalized()
            st = node(nt, 'ShaderNodeMath', operation='MULTIPLY', use_clamp=False); mxm = node(nt, 'ShaderNodeMath', operation='MAXIMUM'); nt.links.new(dt.outputs['Value'], mxm.inputs[0]); mxm.inputs[1].default_value = 0
            nt.links.new(mxm.outputs[0], st.inputs[0]); st.inputs[1].default_value = se / PI
            em = node(nt, 'ShaderNodeEmission'); em.inputs[0].default_value = (*[p * q for p, q in zip(base, sc)], 1); nt.links.new(st.outputs[0], em.inputs[1])
            a2 = node(nt, 'ShaderNodeAddShader'); nt.links.new(a.outputs[0], a2.inputs[0]); nt.links.new(em.outputs[0], a2.inputs[1]); a = a2
        lw = node(nt, 'ShaderNodeLayerWeight'); lw.inputs[0].default_value = .30
        p = node(nt, 'ShaderNodeMath', operation='POWER'); nt.links.new(lw.outputs['Facing'], p.inputs[0]); p.inputs[1].default_value = 3.0
        rim = node(nt, 'ShaderNodeEmission'); rim.inputs[0].default_value = (*look['rim'][0], 1); k = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(p.outputs[0], k.inputs[0]); k.inputs[1].default_value = look['rim'][1]; nt.links.new(k.outputs[0], rim.inputs[1])
        lit = node(nt, 'ShaderNodeAddShader'); nt.links.new(a.outputs[0], lit.inputs[0]); nt.links.new(rim.outputs[0], lit.inputs[1])
    cam = node(nt, 'ShaderNodeCameraData'); pos = node(nt, 'ShaderNodeNewGeometry'); sz = node(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(pos.outputs['Position'], sz.inputs[0])
    near, far, low = look['haze']
    x = node(nt, 'ShaderNodeMath', operation='SUBTRACT'); nt.links.new(cam.outputs['View Distance'], x.inputs[0]); x.inputs[1].default_value = near
    y = node(nt, 'ShaderNodeMath', operation='DIVIDE'); nt.links.new(x.outputs[0], y.inputs[0]); y.inputs[1].default_value = -far
    ex = node(nt, 'ShaderNodeMath', operation='EXPONENT'); mn = node(nt, 'ShaderNodeMath', operation='MINIMUM'); nt.links.new(y.outputs[0], mn.inputs[0]); mn.inputs[1].default_value = 0; nt.links.new(mn.outputs[0], ex.inputs[0])
    # thicker close to the ground
    zz = node(nt, 'ShaderNodeMath', operation='DIVIDE'); nt.links.new(sz.outputs['Z'], zz.inputs[0]); zz.inputs[1].default_value = -low
    ze = node(nt, 'ShaderNodeMath', operation='EXPONENT'); nt.links.new(zz.outputs[0], ze.inputs[0])
    dd = node(nt, 'ShaderNodeMath', operation='DIVIDE', use_clamp=True); nt.links.new(x.outputs[0], dd.inputs[0]); dd.inputs[1].default_value = far * .8
    g2 = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(ze.outputs[0], g2.inputs[0]); nt.links.new(dd.outputs[0], g2.inputs[1])
    f = node(nt, 'ShaderNodeMath', operation='SUBTRACT'); f.inputs[0].default_value = 1; nt.links.new(ex.outputs[0], f.inputs[1])
    f2 = node(nt, 'ShaderNodeMath', operation='ADD', use_clamp=True); nt.links.new(f.outputs[0], f2.inputs[0]); nt.links.new(g2.outputs[0], f2.inputs[1])
    if glow:
        q = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(f2.outputs[0], q.inputs[0]); q.inputs[1].default_value = .75; f2 = q
    sk = node(nt, 'ShaderNodeGroup', node_tree=bpy.data.node_groups['Sky']); hz = node(nt, 'ShaderNodeEmission'); nt.links.new(sk.outputs[0], hz.inputs[0])
    mx = node(nt, 'ShaderNodeMixShader'); nt.links.new(f2.outputs[0], mx.inputs[0]); nt.links.new(lit.outputs[0], mx.inputs[1]); nt.links.new(hz.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    return m


class Shot:
    def __init__(s, look, frames, fov=50):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        addon_utils.enable('cycles', default_set=True)
        s.sc = bpy.context.scene
        s.look, s.frames = look, frames
        sky_group(look)
        w = bpy.data.worlds.new('W'); s.sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
        o, b, lp, k, mx = node(nt, 'ShaderNodeOutputWorld'), node(nt, 'ShaderNodeBackground'), node(nt, 'ShaderNodeLightPath'), node(nt, 'ShaderNodeGroup', node_tree=bpy.data.node_groups['Sky']), node(nt, 'ShaderNodeMixShader')
        z = node(nt, 'ShaderNodeBackground'); z.inputs[0].default_value = (0, 0, 0, 1)
        nt.links.new(k.outputs[0], b.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(z.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
        for d, e, c in look['suns'][:1]:
            l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.color, l.angle = e, c, 0
            ob = bpy.data.objects.new('sun', l); s.sc.collection.objects.link(ob); ob.rotation_euler = V(d).to_track_quat('-Z', 'Y').to_euler()
        c = bpy.data.cameras.new('cam'); s.cam = bpy.data.objects.new('cam', c); s.sc.collection.objects.link(s.cam); s.sc.camera = s.cam; c.angle = math.radians(fov); c.clip_end = 4000
        s.loaded, s.mats = {}, {}

    def mat(s, name, base, glow=0):
        if name not in s.mats: s.mats[name] = paint(bpy.data.materials.new('Film_' + name), base, s.look, glow)
        return s.mats[name]

    def load(s, name):
        if name not in s.loaded:
            with bpy.data.libraries.load(os.path.join(CAST, name + '.blend')) as (a, b): b.objects, b.actions = a.objects, a.actions
            ob = next(o for o in b.objects if o.type == 'MESH'); rig = next(o for o in b.objects if o.type == 'ARMATURE')
            for i, m in enumerate(ob.data.materials):
                k = m.name.split('_', 1)[1].split('.')[0]
                ob.data.materials[i] = s.mat(k, COLOR.get(k, (.3, .1, .1)), GLOW.get(k, 0))
            s.loaded[name] = (ob, rig, {a.name.split('.')[0].split('_', 1)[1]: a for a in b.actions})
        return s.loaded[name]

    def put(s, name, at, turn=0, size=1.0, clips=None, shift=0, rate=1.0):
        """One of the cast. `turn` in degrees: 0 looks at -Y. `clips`: [(clip, first frame, how many times)]."""
        ob0, rig0, acts = s.load(name)
        ob, rig = ob0.copy(), rig0.copy()
        rig.data = rig0.data
        for o in (ob, rig): s.sc.collection.objects.link(o)
        ob.parent = rig; ob.matrix_parent_inverse = Matrix.Identity(4)
        for m in ob.modifiers:
            if m.type == 'ARMATURE': m.object = rig
        rig.location, rig.rotation_euler, rig.scale = V(at), (0, 0, math.radians(turn)), (size,) * 3
        rig.hide_render = True
        rig.animation_data_clear(); rig.animation_data_create()
        for c, first, times in clips or [('idle', 0, 40)]:
            if c not in acts: continue
            t = rig.animation_data.nla_tracks.new(); a = acts[c]
            st = t.strips.new(c, int(first - shift), a)
            if hasattr(st, 'action_slot') and a.slots: st.action_slot = a.slots[0]
            st.scale = 1 / rate; st.repeat = times; st.extrapolation = 'HOLD_FORWARD' if first > 0 else 'HOLD'; st.blend_type = 'REPLACE'
        return rig

    def move(s, ob, keys, what='location'):
        """keys: [(frame, value)]"""
        for f, v in keys:
            setattr(ob, what, v); ob.keyframe_insert(what, frame=f)
        return ob

    def line(s, ob, on=True):
        """The same speed all along."""
        for a in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if ob.animation_data and ob.animation_data.action else []:
            for k in a.keyframe_points: k.interpolation = 'LINEAR'

    def mesh(s, name, verts, faces, mat, at=(0, 0, 0)):
        me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(mat)
        o = bpy.data.objects.new(name, me); o.location = at; s.sc.collection.objects.link(o)
        return o

    def ground(s, size, step, bumps, mat, seed=1, flat=None, keep=0.0):
        from mathutils import noise
        n = int(size / step)
        V_, F_ = [], []
        for j in range(n + 1):
            for i in range(n + 1):
                x, y = (i - n / 2) * step, (j - n / 2) * step
                z = sum(noise.noise(V((x / l + seed * 7.3, y / l - seed * 3.1, seed))) * h for l, h in bumps)
                if flat:
                    d = math.hypot(x - flat[0], y - flat[1]); z = z * smooth((d - flat[2]) / flat[3]) + keep
                V_.append((x, y, z))
        for j in range(n):
            for i in range(n):
                a = j * (n + 1) + i
                F_ += [(a, a + 1, a + n + 2), (a, a + n + 2, a + n + 1)]
        return s.mesh('ground', V_, F_, mat)

    def horn(s, base, mid, tip, r, mat, n=7, segs=10):
        """A rib, a thorn or a tower: a curve that ends in a point."""
        b, m, t = V(base), V(mid), V(tip)
        V_, F_ = [], []
        for i in range(segs + 1):
            u = i / segs
            c = b * (1 - u) ** 2 + m * 2 * u * (1 - u) + t * u * u
            d = ((m - b) * (1 - u) + (t - m) * u).normalized()
            q = d.to_track_quat('Z', 'Y')
            k = r * (1 - u ** 1.5) + .01
            V_ += [c + q @ V((C(2 * PI * j / n) * k, S(2 * PI * j / n) * k, 0)) for j in range(n)]
        for i in range(segs):
            for j in range(n): F_.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
        return s.mesh('horn', V_, F_, mat)

    def ring(s, r, w, mat, at=(0, 0, 0), n=64, squash=1.0):
        V_ = [(C(a) * q, y, S(a) * q * squash) for a in (2 * PI * k / n for k in range(n)) for q, y in ((r - w, 0), (r, -w), (r + w, 0), (r, w))]
        F_ = [(4 * k + j, 4 * k + (j + 1) % 4, 4 * ((k + 1) % n) + (j + 1) % 4, 4 * ((k + 1) % n) + j) for k in range(n) for j in range(4)]
        return s.mesh('ring', V_, F_, mat, at)

    def beam(s, a, b, r, mat, first, last):
        """A shot of light that is there only for a moment."""
        a, b = V(a), V(b)
        o = s.horn(a, (a + b) / 2, b, r, mat, 5, 2)
        o.hide_render = True; o.keyframe_insert('hide_render', frame=0)
        o.hide_render = False; o.keyframe_insert('hide_render', frame=first)
        o.hide_render = True; o.keyframe_insert('hide_render', frame=last)
        return o

    def aim(s, keys, lens=None, shake=0.0, seed=1):
        """keys: [(frame, from, to)]; a camera held by somebody, if there is shake."""
        R = random.Random(seed)
        P = [R.uniform(0, 6) for _ in range(6)]
        for f in range(0, s.frames + 1):
            for (f0, a0, b0), (f1, a1, b1) in zip(keys, keys[1:]):
                if f <= f1: break
            u = smooth((f - f0) / max(1, f1 - f0)) if len(keys) > 2 or True else 0
            a, b = V(a0).lerp(V(a1), u), V(b0).lerp(V(b1), u)
            k = shake(f) if callable(shake) else shake
            t = f / FPS
            q = (b - a).to_track_quat('-Z', 'Y').to_euler()
            q.x += k * (S(7.1 * t + P[0]) + .6 * S(13.7 * t + P[1])) * .01; q.y += k * (S(5.3 * t + P[2])) * .006; q.z += k * (S(6.2 * t + P[3]) + .6 * S(11.3 * t + P[4])) * .01
            s.cam.location, s.cam.rotation_euler = a, q
            s.cam.keyframe_insert('location', frame=f); s.cam.keyframe_insert('rotation_euler', frame=f)

    def glow(s, keys):
        """How strong the light in the sky is: [(frame, times)]"""
        g = bpy.data.node_groups['Sky'].nodes['glow'].inputs[1]
        base = g.default_value
        for f, k in keys: g.default_value = base * k; g.keyframe_insert('default_value', frame=f)

    def render(s, name, first=0, last=None, step=1, scale=1.0, samples=6):
        sc = s.sc
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.use_adaptive_sampling = False; sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
        sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = int(100 * scale)
        sc.render.fps = FPS; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'; sc.render.image_settings.compression = 15
        sc.render.use_persistent_data = True
        os.makedirs(f'{OUT}/{name}', exist_ok=True)
        import time
        for n in range(int(first * FILM / FPS), int((last if last is not None else s.frames - 1) * FILM / FPS) + 1, step):
            p = f'{OUT}/{name}/{n:04d}.png'
            if os.path.exists(p): continue
            t = time.time(); f = n * FPS / FILM; sc.frame_set(int(f), subframe=f % 1); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print(name, n, '%.1f s' % (time.time() - t), flush=True)


# -- the places --------------------------------------------------------------------------

DUSK = dict(bands=[(0, (.44, .17, .20)), (.30, (.86, .42, .30)), (.52, (.98, .62, .42)), (.78, (.62, .33, .46)), (1, (.26, .13, .32))], glow=(.66, .52, .55, (1, .74, .42), .75), suns=[((-.55, .62, -.40), 2.6, (1, .66, .40)), ((.8, -.3, -.5), .5, (.45, .40, .9))],
            shade=((.42, .22, .30), (.55, .42, .85)), lift=(.012, .006, .018), rim=((1, .62, .40), .85), haze=(10, 120, 9))
TEAL = dict(bands=[(0, (.10, .10, .20)), (.30, (.24, .26, .40)), (.52, (.42, .60, .66)), (.78, (.26, .28, .48)), (1, (.10, .07, .20))], glow=(.52, .55, .50, (.62, 1, .96), 1.1), suns=[((0, -1, -.25), 2.4, (.60, 1, .95)), ((-.6, .7, -.5), .8, (1, .48, .35))],
            shade=((.40, .25, .40), (.45, .60, .85)), lift=(.008, .008, .020), rim=((.55, 1, .95), 1.1), haze=(8, 90, 8))


def field(s, seed, wrecks=14, away=26, keep=lambda x, y: True):
    """What a war that never stops leaves: ribs of dead giants, and towers of the other side, broken."""
    R = random.Random(seed)
    bone, dark = s.mat('bone', COLOR['bone']), s.mat('hull', (.10, .10, .15))
    for k in range(wrecks):
        x, y = R.uniform(-70, 70), R.uniform(away, away + 150)
        if not keep(x, y): continue
        h = R.uniform(4, 15)
        if k % 3:
            for j in range(R.randint(3, 6)):
                for q in (-1, 1):
                    s.horn((x + j * 2.4, y + q * h * .30, -1), (x + j * 2.4 + 1, y + q * h * .75, h * .9), (x + j * 2.4 + .4, y + q * h * .06, h * R.uniform(.9, 1.1)), .5, bone, 6, 8)
        else:
            a = R.uniform(-.5, .5)
            s.horn((x, y, -2), (x + a * h, y, h), (x + a * h * 2.2, y, h * 2.4), h * .16, dark, 6, 6)
            s.horn((x + h * .3, y + 1, -2), (x + a * h + h * .4, y, h * .7), (x + a * h * 1.4 + h * .5, y, h * 1.5), h * .09, dark, 5, 6)


def shot1():
    """The war, from far away."""
    s = Shot(DUSK, 180, 42)
    s.ground(420, 4, ((60, 7), (18, 2.4), (6, .6)), s.mat('earth', (.17, .085, .085)), 3)
    field(s, 5, 40, 30)
    R = random.Random(8)
    for k in range(9): x = R.uniform(-90, 90); s.horn((x, 190 + R.uniform(0, 60), -4), (x + R.uniform(-3, 3), 210, 26), (x + R.uniform(-8, 8), 200, R.uniform(38, 74)), R.uniform(3, 6), s.mat('hull', (.10, .10, .15)), 6, 8)
    s.put('Vespiary', (-26, 78, 20), 25, 1.5, [('idle', 0, 20)])
    s.move(s.put('Vespiary', (30, 120, 26), -20, 1.7, [('idle', 0, 20)], 20), [(0, V((30, 120, 26))), (180, V((24, 118, 25)))])
    for k in range(26):
        x, y, z = R.uniform(-40, 40), R.uniform(30, 110), R.uniform(8, 26); v = V((R.uniform(9, 16), R.uniform(-3, 3), R.uniform(-1, 2)))
        s.move(s.put('Spitfly', (x, y, z), 90, R.uniform(.7, 1.2), [('idle', 0, 60)], R.randint(0, 20)), [(0, V((x, y, z)) - v), (180, V((x, y, z)) + v)])
    for k in range(5):
        x, y = R.uniform(-46, 40), R.uniform(46, 100); s.move(s.put(R.choice(['Basilisk', 'Ramback', 'Lurcher']), (x, y, 1.5), 96, 2.2, [('walk', 0, 60)], R.randint(0, 20)), [(0, V((x, y, 1.6))), (180, V((x + 9, y, 1.6)))])
    light = s.mat('beam', (.55, 1, .95), 9)
    for k in range(16):
        f = R.randint(2, 172); y = R.uniform(90, 180); a = V((R.uniform(-80, 80), y, R.uniform(2, 12))); s.beam(a, a + V((R.uniform(-50, 50), R.uniform(-20, 20), R.uniform(4, 34))), .30, light, f, f + 5)
    s.glow([(0, .9), (60, 1.1), (66, 1.5), (74, 1.0), (128, 1.0), (133, 1.6), (142, 1.0), (180, 1.05)])
    s.aim([(0, (-9, -16, 6.4), (2, 60, 11)), (180, (-1, -10, 5.4), (6, 60, 12))], shake=.25)
    return s


def shot2():
    """The swarm goes past."""
    s = Shot(DUSK, 120, 56)
    s.ground(260, 2.6, ((40, 4), (9, 1.0), (3, .25)), s.mat('earth', (.17, .085, .085)), 6, (0, 14, 14, 26))
    field(s, 9, 20, 34)
    R = random.Random(3)
    speed = {'Skitter': 9.5, 'Lurcher': 11, 'Ramback': 7.5}
    for k in range(30):
        n = 'Skitter' if k % 3 else 'Lurcher' if k % 2 else 'Ramback'
        y = 3.4 + 1.15 * k * .62 + R.uniform(-.6, .6); x = R.uniform(-34, 14); v = speed[n] * R.uniform(.92, 1.08)
        z = {'Skitter': 1.0, 'Lurcher': 1.25, 'Ramback': 1.35}[n]
        rig = s.move(s.put(n, (x, y, 0), 90, z, [('walk', 0, 80)], R.randint(0, 20), 1.5 if n != 'Skitter' else 1.3), [(0, V((x, y, 0))), (120, V((x + v * 4, y, 0)))])
        s.line(rig)
    for k in range(7):
        x, y, z = R.uniform(-30, 6), R.uniform(6, 26), R.uniform(3.4, 8); s.line(s.move(s.put('Spitfly', (x, y, z), 90, 1.1, [('idle', 0, 60)], k * 3), [(0, V((x, y, z))), (120, V((x + 48, y + 2, z + 1)))]))
    light = s.mat('beam', (.55, 1, .95), 10)
    for k in range(9):
        f = 8 + k * 12; y = R.uniform(12, 40); s.beam((60, y, 3), (R.uniform(-30, 0), y + R.uniform(-4, 4), R.uniform(.2, 2)), .10, light, f, f + 4)
    s.aim([(0, (1.5, -3.2, .85), (-1.5, 12, 2.0)), (120, (3.2, -3.0, .95), (3.5, 12, 2.3))], shake=lambda f: 1.1)
    return s


def shot3():
    """The Hive: the queen of all of them, over the ridge."""
    s = Shot(DUSK | dict(haze=(14, 230, 12), glow=(.60, .50, .50, (1, .74, .42), .50)), 126, 44)
    s.ground(420, 4, ((60, 7), (18, 2.6), (6, .7)), s.mat('earth', (.13, .065, .075)), 12)
    field(s, 21, 14, 12, lambda x, y: abs(x) > 16)
    for q in (-1, 1):
        for k in range(4): s.horn((q * (22 + k * 6), 96 + k * 4, -3), (q * (36 + k * 7), 96, 16 + k * 3), (q * (20 + k * 5), 94, 32 + k * 5), 1.8, s.mat('bone', COLOR['bone']), 7, 12)
    q = s.put('Mother', (0, 118, -9), 0, 8.6, [('idle', 0, 6), ('call', 34, 1)], rate=.55)
    R = random.Random(5)
    for k in range(22):
        x = R.uniform(-30, 30); y = R.uniform(24, 46); s.put('Skitter' if k % 3 else 'Lurcher', (x, y, 1.2), 180 + R.uniform(-30, 30), 1.6, [('idle', 0, 30)], R.randint(0, 30))
    for k in range(16):
        a = 6.28 * k / 16; s.move(s.put('Spitfly', (0, 0, 0), 0, 1.0, [('idle', 0, 60)], k), [(f, V((C(a + f * .016) * 24, 108 + S(a + f * .016) * 14, 27 + 4 * S(a * 3)))) for f in range(0, 127, 21)])
    s.glow([(0, 1), (50, 1), (64, 1.7), (100, 1.4), (126, 1.2)])
    s.aim([(0, (3.4, 1, 3.4), (0, 118, 13)), (126, (2.0, 9, 3.2), (0, 118, 19))], shake=lambda f: .3 + 3.2 * smooth((f - 46) / 10) * (1 - smooth((f - 92) / 26)))
    return s


def shot4():
    """One of them turns her head."""
    s = Shot(DUSK | dict(suns=[((-.55, .62, -.40), 2.2, (1, .66, .40)), ((.9, .35, -.25), 1.6, (.45, 1, .95))]), 120, 30)
    s.ground(260, 4, ((40, 5), (10, 1.0)), s.mat('earth', (.15, .075, .08)), 8)
    field(s, 33, 18, 26)
    q = s.put('Regent', (0, 0, 0), -34, 1.0, [('idle', 0, 10)])
    s.move(q, [(0, Euler((0, 0, math.radians(-34)))), (52, Euler((0, 0, math.radians(-34)))), (92, Euler((0, 0, math.radians(16)))), (120, Euler((0, 0, math.radians(18))))], 'rotation_euler')
    R = random.Random(6)
    for k in range(9): s.put('Lurcher' if k % 2 else 'Skitter', (R.uniform(-9, 9), R.uniform(6, 20), 0), 90 + R.uniform(-20, 20), 1.2, [('walk', 0, 60)], R.randint(0, 20))
    s.aim([(0, (1.0, -8.6, 3.6), (-.1, 0, 4.1)), (120, (.5, -6.6, 3.8), (0, 0, 4.4))], shake=.4)
    return s


def portal(s, at, r):
    light, core = s.mat('gate', (.62, 1, .96), 4), s.mat('core', (.60, .95, .93), 1.7)
    o = s.ring(r, .16 * r / 5, light, at); i = s.ring(r * .86, .05 * r / 5, light, at)
    d = s.mesh('core', [V((C(a) * r * .84, 0, S(a) * r * .84)) for a in (2 * PI * k / 48 for k in range(48))], [tuple(range(48))], core, at)
    hull = s.mat('hull', (.10, .11, .17))
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8; u = V((C(a), 0, S(a))); p = V(at) + u * r * 1.05
        if p.z > -1: s.horn(p + u * r * .30, p + u * r * .16 + V((-u.z, 0, u.x)) * r * .2, p - u * r * .02 + V((-u.z, 0, u.x)) * r * .42, r * .075, hull, 5, 8)
    for q in (-1, 1): s.horn((at[0] + q * r * 1.5, at[1] + 1, -2), (at[0] + q * r * 1.75, at[1], r * 1.2), (at[0] + q * r * 1.15, at[1], r * 2.7), r * .17, hull, 6, 10)
    return o, i, d


def shot5():
    """The gate opens."""
    s = Shot(TEAL, 150, 46)
    s.ground(420, 4, ((60, 6), (18, 2.0), (6, .5)), s.mat('earth', (.10, .075, .10)), 15, (0, 70, 30, 40))
    field(s, 41, 18, 24, lambda x, y: abs(x) > 15)
    o, i, d = portal(s, (0, 88, 11), 12)
    for ob, a, b in ((o, 14, 44), (i, 20, 52), (d, 40, 66)): s.move(ob, [(0, V((.02, 1, .02))), (a, V((.02, 1, .02))), (b, V((1.04, 1, 1.04))), (b + 10, V((1, 1, 1))), (150, V((1, 1, 1)))], 'scale')
    R = random.Random(11)
    for k in range(38):         # what goes in: an army of tall thin things, only shapes
        x, y = R.uniform(-9, 9), R.uniform(30, 82); h = R.uniform(1.4, 3.6); hull = s.mat('host', (.05, .05, .09))
        o_ = s.horn((0, 0, 0), (R.uniform(-.2, .2), 0, h * .6), (R.uniform(-.5, .5), 0, h), h * .16, hull, 5, 5); s.move(o_, [(0, V((x, y, .2))), (150, V((x * .8, y + 11, .2)))]); s.line(o_)
    for k in range(18):
        x, y = R.uniform(-26, 26), R.uniform(8, 26); s.line(s.move(s.put('Skitter' if k % 3 else 'Lurcher', (x, y, .4), 180, 1.35, [('walk', 0, 60)], R.randint(0, 20), 1.4), [(0, V((x, y, .4))), (150, V((x * .9, y + 32, .4)))]))
    s.glow([(0, .25), (36, .4), (50, 1.9), (66, 1.1), (150, 1.25)])
    s.aim([(0, (-7, -8, 5.5), (0, 60, 9)), (150, (-3.5, 0, 4.6), (0, 70, 11))], shake=lambda f: .4 + 2.2 * smooth((f - 38) / 8) * (1 - smooth((f - 70) / 30)))
    return s


def shot6():
    """She goes in."""
    s = Shot(TEAL | dict(glow=(.5, .56, .62, (.70, 1, .97), 1.35), haze=(6, 60, 7)), 150, 40)
    s.ground(260, 3, ((40, 3), (9, .6)), s.mat('earth', (.10, .075, .10)), 18, (0, 20, 12, 26))
    field(s, 51, 12, 20, lambda x, y: abs(x) > 14)
    portal(s, (0, 40, 7.5), 9)
    q = s.put('Regent', (0, 0, 0), 180, 1.15, [('walk', 0, 40)], rate=.9)
    s.line(s.move(q, [(0, V((0, 2, 0))), (150, V((0, 24, 0)))]))
    R = random.Random(13)
    for k in range(12):
        x = R.choice((-1, 1)) * R.uniform(3, 11); y = R.uniform(-2, 16); s.line(s.move(s.put('Lurcher' if k % 3 == 0 else 'Skitter', (x, y, 0), 180, 1.1, [('walk', 0, 60)], R.randint(0, 20), 1.3), [(0, V((x, y, 0))), (150, V((x * .7, y + 30, 0)))]))
    s.glow([(0, 1), (96, 1.15), (128, 2.2), (150, 5)])
    s.aim([(0, (1.2, -6.5, 2.2), (0, 12, 3.9)), (150, (.2, 6.5, 2.8), (0, 34, 5.4))], shake=.5)
    return s


if __name__ == '__main__':
    a = [x for x in sys.argv[3:] if not x.startswith('--')]
    k = float(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 1.0
    if '--scale' in sys.argv: a.remove(sys.argv[sys.argv.index('--scale') + 1])
    s = globals()[a[0]]()
    f, l, st = [int(x) for x in a[1:4]] if len(a) >= 4 else (0, s.frames - 1, 1)
    s.render(a[0], f, l, st, k)
