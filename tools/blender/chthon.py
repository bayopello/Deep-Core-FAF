"""Building blocks for the Chthon units. Runs inside Blender (5.x).

Everything is written in the game's axes: x to the side, y up, z forward.
`P` turns that into Blender's (z up, the creature looks at -Y, the front view).
"""
import math
import os
import struct
import bpy
import bmesh
from mathutils import Matrix, Quaternion, Vector as V

MATS = ['iron', 'tendon', 'bone', 'slag', 'team', 'fungus', 'spore', 'flesh', 'crystal', 'steel', 'dark', 'hazard', 'ore']


def P(p):
    return V((p[0], -p[2], p[1]))


class Builder:
    """Collects geometry; every vertex belongs to one bone (hard surface)."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.bone_layer = self.bm.verts.layers.int.new('bone')
        self.bones = []            # (name, head, tail, parent)
        self.bone = 0
        self.side = 1              # -1 mirrors what is built
        self.fine = True           # False: joints, limb armour and plates with fewer faces

    def add_bone(self, name, head, tail, parent=None):
        m = lambda p: V((p[0] * self.side, p[1], p[2]))
        self.bones.append((name, m(head), m(tail), parent))
        return len(self.bones) - 1

    def use(self, name):
        self.bone = [b[0] for b in self.bones].index(name)

    # -- the only place that makes faces
    def loft(self, rings, mat, caps=(True, True), closed=True, mats=None):
        n = len(rings[0])
        vs = []
        for r in rings:
            row = []
            for p in r:
                v = self.bm.verts.new(P((p[0] * self.side, p[1], p[2])))
                v[self.bone_layer] = self.bone
                row.append(v)
            vs.append(row)
        faces = []

        def face(l, m):
            l2 = []
            for v in l:
                if all((v.co - w.co).length > 1e-5 for w in l2):
                    l2.append(v)
            if len(l2) < 3:
                return
            f = self.bm.faces.new(l2)
            f.material_index = MATS.index(m)
            faces.append(f)
        for i in range(len(vs) - 1):
            for k in range(n if closed else n - 1):
                j = (k + 1) % n
                face([vs[i][k], vs[i][j], vs[i + 1][j], vs[i + 1][k]], mats[k] if mats else mat)
        if caps[0]:
            face(vs[0][::-1], mat)
        if caps[1]:
            face(vs[-1], mat)
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        return faces

    @staticmethod
    def frame(d, up=(0, 1, 0)):
        d = V(d).normalized()
        u = V(up)
        x = u.cross(d)
        if x.length < 1e-3:
            x = V((1, 0, 0)).cross(d)
        x.normalize()
        return x, d.cross(x).normalized(), d

    def tube(self, a, b, ra, rb, mat, n=6, ribs=0, caps=(False, False)):
        a, b = V(a), V(b)
        x, y, d = self.frame(b - a)
        k = max(1, ribs * 2)
        rings = []
        for i in range(k + 1):
            t = i / k
            r = (ra + (rb - ra) * t) * (1 if ribs == 0 or i % 2 == 0 else .78)
            c = a.lerp(b, t)
            rings.append([c + (x * math.cos(w) + y * math.sin(w)) * r for w in (2 * math.pi * j / n for j in range(n))])
        self.loft(rings, mat, caps)

    def lame(self, a, b, w, h, off, mat='iron', stripe=True, up=(0, 1, 0)):
        """Limb armour: a diamond section that tapers, pushed off the limb by `off`."""
        a, b = V(a), V(b)
        x, y, d = self.frame(b - a, up)
        sec = [(1, 0), (.62, .62), (.2, 1), (-.2, 1), (-.62, .62), (-1, 0), (-.7, -.34), (.7, -.34)]
        prof = [(.04, .42), (.2, .88), (.48, 1), (.78, .72), (.97, .34)]
        if not self.fine:
            sec = [(1, -.1), (.55, .72), (0, 1), (-.55, .72), (-1, -.1), (0, -.4)]
            prof = [(.04, .45), (.30, 1), (.68, .85), (.98, .34)]
        rings = [[a.lerp(b, t) + y * off + x * (p * w * s) + y * (q * h * s) for p, q in sec] for t, s in prof]
        self.loft(rings, mat)
        if stripe:
            rr = [[a.lerp(b, t) + y * (off + h * s * .97) + x * (p * w * .2 * s) + y * (q * h * .13) for p, q in
                   [(1, 0), (.7, 1), (-.7, 1), (-1, 0)]] for t, s in ([(.2, .86), (.3, .95), (.5, 1), (.68, .8)] if self.fine else [(.2, .9), (.35, 1.02), (.66, .84)])]
            self.loft(rr, 'team')

    def spike(self, a, m, b, r, mat='bone', n=5, segs=4, flat=1.0, up=(0, 1, 0)):
        """A curved horn from a to b through the control point m."""
        a, m, b = V(a), V(m), V(b)
        rings = []
        for i in range(segs + 1):
            t = i / segs
            c = a.lerp(m, t).lerp(m.lerp(b, t), t)
            d = (m - a).lerp(b - m, t)
            x, y, _ = self.frame(d, up)
            q = r * (1 - t) ** .8 + .004
            rings.append([c + x * math.cos(w) * q * flat + y * math.sin(w) * q for w in (2 * math.pi * j / n + .3 for j in range(n))])
        self.loft(rings, mat)

    def joint(self, c, r, mat='bone'):
        c = V(c)
        if not self.fine:
            self.loft([[c + V((math.cos(w) * r * k, r * y, math.sin(w) * r * k)) for w in (math.pi * .4 * j for j in range(5))]
                       for y, k in ((-.9, .5), (0, 1.05), (.9, .5))], mat)
            return
        self.loft([[c + V((math.cos(w) * r * k, r * y, math.sin(w) * r * k)) for w in (math.pi / 3 * j for j in range(6))]
                   for y, k in ((-.95, .4), (-.35, 1), (.35, 1), (.95, .4))], mat)

    def gem(self, c, r, mat='slag', d=(0, 0, 1), long=1.0):
        c = V(c)
        x, y, z = self.frame(d)
        self.loft([[c + (x * math.cos(w) + y * math.sin(w)) * r * k + z * r * long * q for w in (math.pi / 3 * j for j in range(6))]
                   for q, k in ((-.9, .5), (0, 1), (.75, .55))], mat)

    ARCH = [(-1, -.32), (-1.02, .22), (-.74, .7), (-.27, 1), (.27, 1), (.74, .7), (1.02, .22), (1, -.32)]

    def plate(self, c, w, h, l, tilt, flare=1.12, thick=.86, team=True):
        """A curved armour plate open below; its rear edge rises over the next one."""
        c = V(c)
        rot = Matrix.Rotation(tilt, 3, 'X')
        def ring(z, s, lift=0, zz=0):
            r = []
            for k, (px, py) in enumerate(self.ARCH):
                point = .10 * l if k in (3, 4) else (-.16 * l if k in (0, 7) else 0)
                q = V((px * w * s, py * h * s + lift, z + point * zz))
                r.append(c + rot @ q)
            return r
        out = [ring(l, .80, 0, 1), ring(l * .35, .97, 0, 1), ring(-l * .5, 1.04, 0, -1), ring(-l, flare, .02, -1)]
        inn = [ring(-l * .96, flare * thick, .02, -1), ring(0, thick, 0, 0), ring(l * .97, .80 * thick, 0, 1)]
        if self.fine:
            self.loft(out + inn + [out[0]], 'iron', caps=(False, False), closed=False)
        else:
            self.loft([out[0], out[1], out[2], out[3], ring(-l * .90, flare * .80, -.03), ring(-l * .45, flare * .70, -.05)], 'iron')
        # the two lower edges
        for k in (0, 7) if self.fine else ():
            strip = [r[k] for r in out], [r[k] for r in inn[::-1]]
            a, b = strip
            self.loft([[a[0], b[0]], [a[1], b[1]], [a[2], b[1]], [a[3], b[2]]], 'iron', caps=(False, False), closed=False)
        if team:
            rr = []
            for z, s, q in ((l * .62, .9, .55), (l * .3, .975, .9), (-l * .45, 1.04, 1), (-l * .8, 1.085, .6)):
                y0 = h * s
                rr.append([c + rot @ V((px * w * .2 * q, y0 + py * h * .055, z)) for px, py in ((1, -.3), (.72, 1), (-.72, 1), (-1, -.3))])
            self.loft(rr, 'team')

    # -- objects
    def finish(self):
        name = self.name
        me = bpy.data.meshes.new(name)
        self.bm.normal_update()
        idx = [v[self.bone_layer] for v in self.bm.verts]
        bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 4])
        self.bm.to_mesh(me)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for m in MATS:
            me.materials.append(material(m))
        arm = bpy.data.armatures.new(name + '_rig')
        rig = bpy.data.objects.new(name + '_rig', arm)
        bpy.context.scene.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode='EDIT')
        for n, h, t, p in self.bones:
            b = arm.edit_bones.new(n)
            b.head, b.tail = P(h), P(t)
            if p:
                b.parent = arm.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        arm.display_type = 'STICK'
        rig.show_in_front = True
        for k, (n, *_r) in enumerate(self.bones):
            g = ob.vertex_groups.new(name=n)
            g.add([i for i, b in enumerate(idx) if b == k], 1.0, 'REPLACE')
        ob.parent = rig
        ob.modifiers.new('Rig', 'ARMATURE').object = rig
        return ob, rig


# -- materials: each one can show its channels for baking -----------------------

GLOWS = ('slag', 'spore', 'crystal', 'ore')
LOOK = {   # base colour, darker colour, edge colour, reflection, gloss, glow
    'iron':   ((.044, .045, .055), (.014, .014, .019), (.36, .31, .26), .55, .60),
    'tendon': ((.150, .034, .026), (.040, .009, .009), (.26, .08, .06), .25, .45),
    'bone':   ((.330, .280, .215), (.085, .065, .048), (.62, .55, .45), .30, .60),
    'slag':   ((1.00, .270, .030), (.850, .090, .008), (1.0, .60, .20), .10, .20),
    'team':   ((.420, .420, .420), (.260, .260, .260), (.60, .57, .52), .35, .55),
    'fungus': ((.470, .390, .270), (.190, .120, .085), (.72, .64, .48), .08, .25),
    'spore':  ((.420, .950, .160), (.120, .520, .060), (.80, 1.0, .45), .10, .25),
    'crystal': ((.300, .850, 1.00), (.080, .480, .800), (.85, .97, 1.0), .30, .60),
    # what people make
    'steel':  ((.175, .195, .220), (.075, .080, .090), (.50, .52, .54), .45, .55),
    'dark':   ((.050, .054, .062), (.020, .021, .025), (.30, .31, .33), .40, .50),
    'hazard': ((.800, .420, .030), (.420, .190, .012), (.95, .72, .30), .25, .45),
    'ore':    ((.120, .720, .050), (.008, .150, .010), (.62, 1.0, .30), .30, .60),
    'flesh':  ((.330, .150, .120), (.120, .042, .042), (.48, .27, .21), .22, .55),
}


def material(kind):
    name = 'Chthon_' + kind
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    base, dark, edge, refl, gloss = LOOK[kind]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    def node(t, **k):
        n = N.new(t)
        for a, b in k.items():
            setattr(n, a, b)
        return n
    def math_(op, a, b, clamp=True):
        n = node('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            elif x is not None:
                L.new(x, n.inputs[i])
        return n.outputs[0]
    co = node('ShaderNodeTexCoord').outputs['Object']
    def noise(scale, detail):
        n = node('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, detail
        L.new(co, n.inputs['Vector'])
        return n.outputs[0]
    big, fine = noise(3.2, 6), noise(17, 5)
    def mix(f, a, b):
        n = node('ShaderNodeMix', data_type='RGBA')
        L.new(f, n.inputs['Factor'])
        for s, x in (('A', a), ('B', b)):
            i = [q for q in n.inputs if q.name == s and q.type == 'RGBA'][0]
            if isinstance(x, tuple):
                i.default_value = (*x, 1)
            else:
                L.new(x, i)
        return [q for q in n.outputs if q.type == 'RGBA'][0]
    # worn edges: where the rounded normal leaves the flat one
    bev = node('ShaderNodeBevel', samples=8)
    bev.inputs['Radius'].default_value = .022
    geo = node('ShaderNodeNewGeometry')
    dot = node('ShaderNodeVectorMath', operation='DOT_PRODUCT')
    L.new(bev.outputs[0], dot.inputs[0])
    L.new(geo.outputs['Normal'], dot.inputs[1])
    worn = math_('MULTIPLY', math_('SUBTRACT', 1.0, dot.outputs['Value']), 9.0)
    worn = math_('MULTIPLY', worn, math_('MULTIPLY', fine, 1.5))
    patch = math_('MULTIPLY', math_('SUBTRACT', big, .33), 2.6)
    col = mix(worn, mix(patch, dark, base), edge)
    # channels, picked by name when baking
    out = {'COLOR': col}
    def flat(v):
        n = node('ShaderNodeValue')
        n.outputs[0].default_value = v
        return n.outputs[0]
    out['REFL'] = flat(refl)
    out['GLOSS'] = math_('MULTIPLY', math_('ADD', math_('MULTIPLY', fine, .8), .5), gloss)
    glow = math_('ADD', math_('MULTIPLY', big, .7), .45) if kind in GLOWS else flat(0)
    out['GLOW'] = glow
    out['TEAM'] = flat(1.0 if kind == 'team' else 0.0)
    for k, s in out.items():
        r = node('NodeReroute', name='CH_' + k, label=k)
        L.new(s, r.inputs[0])
    bump = node('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .28 if kind not in GLOWS else .1
    bump.inputs['Distance'].default_value = .02
    L.new(fine, bump.inputs['Height'])
    L.new(bev.outputs[0], bump.inputs['Normal'])
    bs = node('ShaderNodeBsdfPrincipled', name='Principled')
    L.new(col, bs.inputs['Base Color'])
    L.new(bump.outputs[0], bs.inputs['Normal'])
    bs.inputs['Metallic'].default_value = {'iron': .7, 'bone': .15, 'team': .3}.get(kind, 0)
    bs.inputs['Roughness'].default_value = 1 - gloss * .85
    if kind in GLOWS:
        L.new(col, bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value = 1.6
    em = node('ShaderNodeEmission', name='BakeEmission')
    o = node('ShaderNodeOutputMaterial', name='Out')
    L.new(bs.outputs[0], o.inputs[0])
    return m


def bake(ob, size=1024, samples=24):
    """Bakes every channel to images named <object>_<channel>."""
    sc = bpy.context.scene
    old = sc.render.engine
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.render.bake.margin = 6
    sc.render.bake.use_clear = True
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    done = {}
    def image(ch, srgb):
        n = f'{ob.name}_{ch}'
        if n in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[n])
        im = bpy.data.images.new(n, size, size, alpha=False, float_buffer=False)
        im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
        done[ch] = im
        for m in ob.data.materials:
            t = m.node_tree.nodes.get('BakeTarget') or m.node_tree.nodes.new('ShaderNodeTexImage')
            t.name = 'BakeTarget'
            t.image = im
            m.node_tree.nodes.active = t
    for ch in ('COLOR', 'REFL', 'GLOSS', 'GLOW', 'TEAM'):
        image(ch, ch == 'COLOR')
        for m in ob.data.materials:
            nt = m.node_tree
            nt.links.new(nt.nodes['CH_' + ch].outputs[0], nt.nodes['BakeEmission'].inputs['Color'])
            nt.links.new(nt.nodes['BakeEmission'].outputs[0], nt.nodes['Out'].inputs[0])
        bpy.ops.object.bake(type='EMIT')
    for m in ob.data.materials:
        nt = m.node_tree
        nt.links.new(nt.nodes['Principled'].outputs[0], nt.nodes['Out'].inputs[0])
    image('NORMAL', False)
    bpy.ops.object.bake(type='NORMAL')
    image('AO', False)
    bpy.ops.object.bake(type='AO')
    sc.render.engine = old
    for m in ob.data.materials:
        m.node_tree.nodes.remove(m.node_tree.nodes['BakeTarget'])
    return done


# -- animation -------------------------------------------------------------------

class Poser:
    """Poses bones by where they must be, in game axes, and keys them."""

    def __init__(self, rig, action, frames):
        self.rig = rig
        self.rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
        self.parent = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
        self.order = [b.name for b in rig.data.bones]
        for pb in rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'
        rig.animation_data_create()
        if action in bpy.data.actions:
            bpy.data.actions.remove(bpy.data.actions[action])
        self.action = bpy.data.actions.new(action)
        self.action.use_fake_user = True
        self.action.frame_range = (0, frames)
        rig.animation_data.action = self.action
        self.last = {}

    def key(self, frame, world):
        """`world`: bone -> 4x4 change from its rest place (Blender axes)."""
        pose = {}
        for n in self.order:
            p = self.parent[n]
            up = pose[p] @ self.rest[p].inverted() if p else Matrix.Identity(4)
            pose[n] = (world[n] if n in world else up) @ self.rest[n]
            basis = (up @ self.rest[n]).inverted() @ pose[n]
            pb = self.rig.pose.bones[n]
            pb.location = basis.to_translation()
            q = basis.to_quaternion()
            if n in self.last and self.last[n].dot(q) < 0:
                q.negate()
            self.last[n] = q
            pb.rotation_quaternion = q
            pb.keyframe_insert('location', frame=frame)
            pb.keyframe_insert('rotation_quaternion', frame=frame)
        return pose


def turn(pivot, axis, angle, move=(0, 0, 0)):
    """Rotation about a point, in game axes, as a Blender-axes matrix."""
    p, a = P(pivot), P(axis)
    return Matrix.Translation(p + P(move)) @ Matrix.Rotation(angle, 4, a) @ Matrix.Translation(-p)


def aim(rest_a, rest_b, rest_n, a, b, n):
    """The change that takes segment rest_a-rest_b (in plane rest_n) to a-b."""
    def fr(d, m):
        d = d.normalized()
        s = m.cross(d).normalized()
        return Matrix((s, d, s.cross(d))).transposed()
    r = fr(b - a, n) @ fr(rest_b - rest_a, rest_n).transposed()
    return Matrix.Translation(a) @ r.to_4x4() @ Matrix.Translation(-rest_a)


def solve_leg(rest, hip, foot, lean=0.0):
    """rest: hip, knee, ankle, foot at rest (Blender axes). Two-bone solution
    with the claw kept as it was. Returns the change for thigh, shin and claw."""
    H, K, A, F = rest
    ankle = foot + (A - F)
    l1, l2 = (K - H).length, (A - K).length
    d = ankle - hip
    L = max(abs(l1 - l2) * 1.02, min(d.length, (l1 + l2) * .995))
    u = d.normalized()
    ankle = hip + u * L
    bend = (K - H) - u * (K - H).dot(u)
    bend.normalize()
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    knee = hip + u * a + bend * math.sqrt(max(0, l1 * l1 - a * a))
    rn = (K - H).cross(A - H).normalized()
    n = (knee - hip).cross(ankle - hip).normalized()
    return (aim(H, K, rn, hip, knee, n), aim(K, A, rn, knee, ankle, n),
            Matrix.Translation(ankle - A))


# -- export to the game's formats --------------------------------------------------

# Blender (z up, looks at -Y) to game (y up, looks at +z)
C = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))


def _section(data, start, tag):
    """Pads to 16 bytes; the next section's tag goes in the last four."""
    return data + b'\xc5' * ((-(start + len(data) + 4)) % 16) + tag


def write_scm(ob, rig, path):
    me = ob.data
    me.calc_loop_triangles()
    me.calc_tangents()
    uv = me.uv_layers.active.data
    group = {g.index: g.name for g in ob.vertex_groups}
    names = [b.name for b in rig.data.bones]
    bone_of = [names.index(group[v.groups[0].group]) for v in me.vertices]
    seen, verts, tris = {}, [], []
    for t in me.loop_triangles:
        tri = []
        for li in t.loops:
            l = me.loops[li]
            n, tan = l.normal, l.tangent
            bi = n.cross(tan) * l.bitangent_sign
            q = uv[li].uv
            rec = (*(C @ me.vertices[l.vertex_index].co), *(C @ n), *(C @ tan), *(C @ bi), q.x, 1 - q.y, q.x, 1 - q.y)
            k = (tuple(round(x, 5) for x in rec), bone_of[l.vertex_index])
            if k not in seen:
                seen[k] = len(verts)
                verts.append(struct.pack('<16f4B', *rec, k[1], 0, 0, 0))
            tri.append(seen[k])
        tris.append(struct.pack('<3H', *tri))
    text, off = b'', []
    for n in names:
        off.append(64 + len(text))
        text += n.encode() + b'\0'
    a = _section(b'\xc5' * 12 + b'NAME' + text, 48, b'SKEL')
    at_bones = 48 + len(a)
    head = {b.name: C @ b.head_local for b in rig.data.bones}
    sk = b''
    for i, b in enumerate(rig.data.bones):
        h = head[b.name]
        local = h - (head[b.parent.name] if b.parent else V((0, 0, 0)))
        sk += struct.pack('<16f3f4f4i', 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -h.x, -h.y, -h.z, 1, *local, 1, 0, 0, 0,
                          off[i], names.index(b.parent.name) if b.parent else -1, 0, 0)
    sk = _section(sk, at_bones, b'VTXL')
    at_verts = at_bones + len(sk)
    vb = _section(b''.join(verts), at_verts, b'TRIS')
    at_tris = at_verts + len(vb)
    ib = _section(b''.join(tris), at_tris, b'INFO')
    at_info = at_tris + len(ib)
    info = b'Deep Core: Chthon, made in Blender\0'
    with open(path, 'wb') as f:
        f.write(struct.pack('<4s11i', b'MODL', 5, at_bones, len(names), at_verts, 0, len(verts), at_tris, len(tris) * 3, at_info, len(info), len(names))
                + a + sk + vb + ib + info)
    return len(verts), len(tris)


def write_sca(rig, action, frames, path):
    sc = bpy.context.scene
    rig.animation_data.action = bpy.data.actions[action]
    bones = list(rig.data.bones)
    names = [b.name for b in bones]
    text = b''.join(n.encode() + b'\0' for n in names)
    at_names = 48
    a = _section(text, at_names, b'LINK')
    at_links = at_names + len(a)
    b_ = _section(b''.join(struct.pack('<i', names.index(b.parent.name) if b.parent else -1) for b in bones), at_links, b'DATA')
    at_data = at_links + len(b_)
    body = struct.pack('<7f', 0, 0, 0, 1, 0, 0, 0)
    last = {}
    for f in range(frames + 1):
        sc.frame_set(f)
        body += struct.pack('<fI', f / sc.render.fps, 0)
        rot, pos = {}, {}
        for b in bones:
            m = rig.pose.bones[b.name].matrix @ b.matrix_local.inverted()
            rot[b.name] = C @ m.to_3x3().normalized() @ C.transposed()
            pos[b.name] = C @ (m @ b.head_local)
        for b in bones:
            if b.parent:
                inv = rot[b.parent.name].transposed()
                r, p = inv @ rot[b.name], inv @ (pos[b.name] - pos[b.parent.name])
            else:
                r, p = rot[b.name], pos[b.name]
            q = r.to_quaternion()
            if b.name in last and last[b.name].dot(q) < 0:
                q.negate()
            last[b.name] = q
            body += struct.pack('<7f', *p, *q)
    h = struct.pack('<4s2if5i', b'ANIM', 5, frames + 1, frames / sc.render.fps, len(bones), at_names, at_links, at_data, 8 + 28 * len(bones))
    with open(path, 'wb') as f:
        f.write(h + b'\xc5' * (at_names - len(h) - 4) + b'NAME' + a + b_ + body)


# -- the rest of the brood: shapes ---------------------------------------------------

def zring(z, w, h, y, n=8):
    return [(math.cos(t) * w, y + math.sin(t) * h, z) for t in (2 * math.pi * k / n + math.pi / n for k in range(n))]


def trunk(b, secs, mat, n=8, caps=(True, True)):
    """A body along z: sections of (z, half width, half height, centre height)."""
    b.loft([zring(z, w, h, y, n) for z, w, h, y in secs], mat, caps)


def curve(b, pts, radii, mat, n=6, caps=(True, True), up=(0, 1, 0)):
    """A limb, neck or tail through `pts`; each radius a number or (across, along up)."""
    pts = [V(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        x, y, _ = b.frame(d, up)
        r = radii[i] if isinstance(radii[i], tuple) else (radii[i], radii[i])
        rings.append([p + x * math.cos(w) * r[0] + y * math.sin(w) * r[1] for w in (2 * math.pi * k / n + math.pi / n for k in range(n))])
    b.loft(rings, mat, caps)


def egg(b, c, r, mat='spore', d=(0, 1, 0), long=1.25, n=6):
    c = V(c)
    x, y, z = b.frame(d, (0, 0, 1) if abs(V(d).normalized().y) > .9 else (0, 1, 0))
    b.loft([[c + (x * math.cos(w) + y * math.sin(w)) * r * k + z * r * long * q for w in (2 * math.pi * j / n for j in range(n))]
            for q, k in ((-1, .25), (-.6, .8), (.05, 1), (.65, .72), (1, .2))], mat)


def shroom(b, c, r, h, d=(0, 1, 0), stem=.5, n=8, gills=True):
    """A fungus: stem, glowing gills and cap. `c` is where the cap starts."""
    c = V(c)
    x, y, z = b.frame(d, (0, 0, 1) if abs(V(d).normalized().y) > .9 else (0, 1, 0))
    def ring(k, q):
        return [c + (x * math.cos(w) + y * math.sin(w)) * r * k + z * q for w in (2 * math.pi * j / n for j in range(n))]
    b.loft([ring(.30, -stem), ring(.19, -stem * .4), ring(.22, h * .12)], 'fungus', (False, False))
    b.loft([ring(.20, h * .16), ring(.93, h * .06)], 'spore' if gills else 'fungus', (False, False))
    b.loft([ring(.93, h * .06), ring(1.0, h * .16), ring(.90, h * .52), ring(.58, h * .86), ring(.16, h)], 'fungus', (False, True))


def wheel(b, rings, mat, n=10, caps=(False, False), turn_=0.0):
    """Round about the vertical: rings of (radius, height)."""
    b.loft([[(math.cos(w) * r, y, math.sin(w) * r) for w in (2 * math.pi * k / n + turn_ for k in range(n))] for r, y in rings], mat, caps)


def skull(b, secs, stripe=None, mat='iron'):
    """A wedge of a head: sections of (z, half width, half height, centre height)."""
    sec = [(1, .05), (.86, .55), (.36, 1), (-.36, 1), (-.86, .55), (-1, .05), (-.62, -.75), (.62, -.75)]
    b.loft([[(x * w, c + y * h, z) for x, y in sec] for z, w, h, c in secs], mat)
    if stripe:
        lo, hi = stripe
        rr = []
        for k, (z, w, h, c) in enumerate(secs[lo:hi + 1]):
            q = (.55, 1, .8, .35, .2)[min(k, 4)]
            rr.append([(x * w * .24 * q, c + h * .985 + y * h, z) for x, y in ((1, 0), (.6, .10), (-.6, .10), (-1, 0))])
        b.loft(rr, 'team')


def stripe(b, pts, w, h=.05):
    """A raised strip of the owner's colour along `pts`."""
    rr = []
    for k, p in enumerate(pts):
        q = 1 if 0 < k < len(pts) - 1 else .45
        rr.append([(p[0] + x * w * q, p[1] + y * h, p[2]) for x, y in ((1, 0), (.65, 1), (-.65, 1), (-1, 0))])
    b.loft(rr, 'team')


# -- the rest of the brood: legs and movement ------------------------------------------

class Beast:
    """What the clips need to know: where the legs are and which bone holds them."""

    def __init__(self, name, ident):
        self.name, self.id = name, ident
        self.b = Builder(name)
        self.b.add_bone(ident, (0, 0, 0), (0, .4, 0))
        self.legs = {}             # (name, side) -> dict(rest, parent, phase)
        self.clips = {}            # clip -> frames

    def leg(self, name, pts, g, parent='Body', phase=0.0, foot='claw', stripes=True, n=5, ribs=3, heavy=1.0, knee=True):
        """Both legs of a pair. `phase` is the left one's; the right one goes half a step later."""
        b = self.b
        for s, sn in ((1, 'L'), (-1, 'R')):
            b.side = s
            t, c, e = (f'{name}_{sn}_{x}' for x in ('Thigh', 'Shin', 'Claw'))
            b.add_bone(t, pts[0], pts[1], parent)
            b.add_bone(c, pts[1], pts[2], t)
            b.add_bone(e, pts[2], pts[3], c)
            self.legs[name, s] = dict(rest=[P((p[0] * s, p[1], p[2])) for p in pts], parent=parent, phase=(phase + (0 if s > 0 else .5)) % 1, bones=(t, c, e))
            h, k, a, f = map(V, pts)
            up = (k - (h + a) / 2).normalized()
            b.use(t)
            b.joint(h, g * 1.25, 'tendon')
            b.tube(h, k, g * .95 * heavy, g * .62 * heavy, 'tendon', n=n, ribs=ribs)
            b.lame(h, k, g * 1.6 * heavy, g * 1.5 * heavy, g * .35, stripe=stripes)
            b.use(c)
            b.joint(k, g * .98)
            if knee:
                b.spike(k, k + up * g * 1.4, k + up * g * 2.9, g * .55, segs=2, n=4)
            b.tube(k, a, g * .64 * heavy, g * .44 * heavy, 'tendon', n=n, ribs=ribs)
            b.lame(k, a, g * 1.25 * heavy, g * 1.25 * heavy, g * .28, stripe=False, up=V((up.x, .15, up.z)))
            b.use(e)
            b.joint(a, g * .66, 'tendon')
            if foot == 'claw':
                b.tube(a + (f - a) * .03, a + (f - a) * .13, g * .72, g * .72, 'slag', n=5, caps=(True, True))
                b.spike(a.lerp(f, .10), a.lerp(f, .5) + V((up.x, 0, up.z)) * g * .6, f, g * .72, n=5, segs=3, up=(0, 0, 1))
            else:
                # an animal's foot: a short metatarsal, then toes
                r = g * (1.0 if foot == 'paw' else 1.35)
                top = V((f.x, r * .75, f.z))
                b.tube(a, top, g * .60 * heavy, r * .62, 'flesh', n=n)
                b.lame(a, top, g * .95 * heavy, g * .95 * heavy, g * .22, stripe=False, up=(0, 0, 1))
                b.joint(top, r * .72, 'flesh')
                for q in ((-1, 0, 1) if foot == 'paw' else (-1, 1)):
                    b.spike(top + V((q * r * .45, -r * .1, r * .2)), top + V((q * r * .85, r * .15, r * 1.3)), V((f.x + q * r * .95, .0, f.z + r * (1.9 if q == 0 else 1.6))), r * .42, n=4, segs=2)
        b.side = 1

    def finish(self):
        self.ob, self.rig = self.b.finish()
        Beast.last = self
        self.info = {n: (h, p) for n, h, t, p in self.b.bones}
        return self.ob, self.rig

    def world(self, moves, feet=None):
        """`moves`: bone -> list of (axis, angle) or a push ('move', (x, y, z)), about its own
        head and on top of its parent's. `feet`: where each foot is, if not at rest."""
        w = {}
        for n, (head, parent) in self.info.items():
            m = w[parent].copy() if parent else Matrix.Identity(4)
            for a, q in moves.get(n, ()):
                m = m @ (Matrix.Translation(P(q)) if a == 'move' else turn(head, {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[a], q))
            w[n] = m
        for k, L in self.legs.items():
            foot = (feet or {}).get(k, L['rest'][3])
            hold = w[L['parent']]
            if feet is not None and k in feet and feet[k] is None:      # a leg that just hangs from the body
                continue
            for bone, m in zip(L['bones'], solve_leg(L['rest'], hold @ L['rest'][0], foot)):
                w[bone] = m
        return w

    def clip(self, name, frames, fn, step=1):
        """fn(u) -> (moves, feet), u from 0 to 1."""
        p = Poser(self.rig, f'{self.name}_{name}', frames)
        for f in range(0, frames + 1, step):
            p.key(f, self.world(*fn(f / frames)))
        self.clips[name] = frames

    def walk(self, frames, stride, lift, duty=.6, bob=.035, extra=None, body='Body', sink=.05, name='walk'):
        def fn(u):
            a = 2 * math.pi * u
            m = {body: [('move', (0, bob * math.cos(2 * a) - sink, 0)), ('x', bob * math.sin(2 * a)), ('z', bob * 1.3 * math.sin(a)), ('y', bob * 1.4 * math.cos(a))]}
            for k, v in (extra(u, a) if extra else {}).items():
                m[k] = m.get(k, []) + v
            feet = {}
            for k, L in self.legs.items():
                t = (u + L['phase']) % 1
                if t < duty:
                    z, y = stride * (.5 - t / duty), 0
                else:
                    q = (t - duty) / (1 - duty)
                    z, y = stride * (q * q * (3 - 2 * q) - .5), lift * math.sin(math.pi * q) ** .9
                feet[k] = L['rest'][3] + P((0, y, z))
            return m, feet
        self.clip(name, frames, fn)

    def rest_clip(self, frames=60, extra=None, body='Body', breath=.02):
        def fn(u):
            a = 2 * math.pi * u
            m = {body: [('move', (0, breath * math.sin(a) - breath, 0))]}
            for k, v in (extra(u, a) if extra else {}).items():
                m[k] = m.get(k, []) + v
            return m, {}
        self.clip('idle', frames, fn, step=3)

    def death(self, frames=28, drop=.7, roll=.4, spread=.3, extra=None, body='Body'):
        ease = lambda t: t * t * (3 - 2 * t)
        def fn(u):
            fall = ease(min(1, max(0, (u - .12) / .6)))
            jump = math.sin(math.pi * min(1, u / .35)) * .12 * drop
            m = {body: [('move', (0, jump - drop * fall, 0)), ('z', roll * fall), ('x', .12 * fall)]}
            for k, v in (extra(u, fall) if extra else {}).items():
                m[k] = m.get(k, []) + v
            feet = {}
            for (n, s), L in self.legs.items():
                r = L['rest'][3]
                feet[n, s] = V((r.x * (1 + (spread if s > 0 else -spread * .4) * fall), r.y * (1 + .12 * fall), .05 * fall))
            return m, feet
        self.clip('death', frames, fn)


def pair(name, moves):
    """The same movement for a left and a right bone."""
    return {name + '_L': moves, name + '_R': [(a, (-q[0], q[1], q[2])) if a == 'move' else (a, q if a == 'x' else -q) for a, q in moves]}


def swing(u, back=.35, hit=.5):
    """Wind-up and strike of an attack: (how far back, how far forward)."""
    e = lambda t: t * t * (3 - 2 * t)
    if u < back:
        return e(u / back), 0
    if u < hit:
        t = e((u - back) / (hit - back))
        return 1 - t, t
    return 0, 1 - e((u - hit) / (1 - hit))


# -- the rest of the brood: from the model to the files ----------------------------------

def stage(name):
    """A clean scene of its own for each creature."""
    if name in bpy.data.scenes:
        old = bpy.data.scenes[name]
        for o in list(old.collection.all_objects):
            bpy.data.objects.remove(o)
        bpy.data.scenes.remove(old)
    for a in [a for a in bpy.data.actions if a.name.startswith(name + '_')]:
        bpy.data.actions.remove(a)
    s = bpy.data.scenes.new(name)
    bpy.context.window.scene = s
    s.render.fps = 30
    return s


def unwrap(ob, size):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=2.2 / size, area_weight=.3)
    bpy.ops.object.mode_set(mode='OBJECT')


def light_copy(ob, rig, ratio):
    """The version drawn from far away: the same textures on fewer triangles."""
    far = ob.copy()
    far.data = ob.data.copy()
    far.name = ob.name + '_lod1'
    bpy.context.scene.collection.objects.link(far)
    for m in list(far.modifiers):
        far.modifiers.remove(m)
    d = far.modifiers.new('Light', 'DECIMATE')
    d.ratio = ratio
    d.use_collapse_triangulate = True
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(far.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    far.modifiers.clear()
    far.data = me
    far.hide_render = True
    far.hide_set(True)
    # a vertex left with several bones keeps the strongest
    for v in me.vertices:
        if len(v.groups) > 1:
            best = max(v.groups, key=lambda g: g.weight).group
            for g in [g.group for g in v.groups if g.group != best]:
                far.vertex_groups[g].remove([v.index])
    return far


def deliver(beast, folder, size=512, ratio=.34, samples=24):
    """Bakes, then writes the meshes, the clips and the texture channels."""
    ob, rig = beast.ob, beast.rig
    unwrap(ob, size)
    rig.data.pose_position = 'REST'
    ims = bake(ob, size, samples)
    for ch, im in ims.items():
        im.filepath_raw = os.path.join(folder, f'{beast.id}_{ch.lower()}.png')
        im.file_format = 'PNG'
        im.save()
        im.pack()
    out = {'lod0': write_scm(ob, rig, os.path.join(folder, f'{beast.id}_lod0.scm'))[1]}
    far = light_copy(ob, rig, ratio)
    out['lod1'] = write_scm(far, rig, os.path.join(folder, f'{beast.id}_lod1.scm'))[1]
    rig.data.pose_position = 'POSE'
    for clip, frames in beast.clips.items():
        write_sca(rig, f'{beast.name}_{clip}', frames, os.path.join(folder, f'{beast.id}_a{clip}.sca'))
    if beast.clips:
        rig.animation_data.action = bpy.data.actions[f'{beast.name}_{"idle" if "idle" in beast.clips else next(iter(beast.clips))}']
    bpy.context.scene.frame_set(0)
    return out


def studio(ob, k=1.0):
    """Lights, floor, camera, and a material with the baked textures."""
    s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE'
    w = bpy.data.worlds.get('Chthon_cave') or bpy.data.worlds.new('Chthon_cave')
    s.world = w
    w.use_nodes = True
    bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0]
    bg.inputs[0].default_value = (.022, .021, .027, 1)
    def light(n, loc, e, size, col):
        l = bpy.data.lights.new(n, 'AREA')
        l.energy, l.size, l.color = e * k * k, size * k, col
        o = bpy.data.objects.new(n, l)
        s.collection.objects.link(o)
        o.location = V(loc) * k
        o.rotation_euler = (V((0, 0, .8)) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    light('Key', (-3.2, -3.6, 5.2), 560, 1.4, (1, .90, .78))
    light('Rim', (3.4, 3.6, 3.4), 800, 1.4, (.55, .78, 1))
    light('Fill', (4.5, -3.5, 2.0), 140, 3, (1, .8, .7))
    m = bpy.data.materials.get('Cave_floor') or bpy.data.materials.new('Cave_floor')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (.040, .034, .031, 1)
    b.inputs['Roughness'].default_value = .95
    me = bpy.data.meshes.new('Floor')
    me.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    s.collection.objects.link(bpy.data.objects.new('Floor', me))
    c = bpy.data.objects.new('Shot', bpy.data.cameras.new('Shot'))
    c.data.lens = 60
    s.collection.objects.link(c)
    s.camera = c
    look(c, (4.3, -6.4, 3.0), (0, -.1, .78))
    s.render.resolution_x, s.render.resolution_y = 1100, 860
    s.eevee.taa_render_samples = 64
    s.view_settings.view_transform = 'Khronos PBR Neutral'


def look(cam, at, to):
    cam.location = at
    cam.rotation_euler = (V(to) - V(at)).to_track_quat('-Z', 'Y').to_euler()


def game_material(ob, team=(.60, .03, .03)):
    """One material with what the game will see: colour, gloss, glow, team."""
    img = lambda ch: bpy.data.images[f'{ob.name}_{ch}']
    m = bpy.data.materials.new('Chthon_game')
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bs = N['Principled BSDF']
    def tex(ch):
        t = N.new('ShaderNodeTexImage')
        t.image = img(ch)
        return t.outputs[0]
    def mix(mode, f, a, b):
        n = N.new('ShaderNodeMix')
        n.data_type, n.blend_type = 'RGBA', mode
        if isinstance(f, float):
            n.inputs['Factor'].default_value = f
        else:
            L.new(f, n.inputs['Factor'])
        q = [i for i in n.inputs if i.type == 'RGBA']
        for s, x in zip(q, (a, b)):
            if isinstance(x, tuple):
                s.default_value = (*x, 1)
            else:
                L.new(x, s)
        return [o for o in n.outputs if o.type == 'RGBA'][0]
    base = mix('MULTIPLY', .8, tex('COLOR'), tex('AO'))
    col = mix('MIX', tex('TEAM'), base, mix('MULTIPLY', 1.0, base, tuple(min(1, 2.2 * c) for c in team)))
    L.new(col, bs.inputs['Base Color'])
    nm = N.new('ShaderNodeNormalMap')
    L.new(tex('NORMAL'), nm.inputs['Color'])
    L.new(nm.outputs[0], bs.inputs['Normal'])
    inv = N.new('ShaderNodeInvert')
    L.new(tex('GLOSS'), inv.inputs['Color'])
    L.new(inv.outputs[0], bs.inputs['Roughness'])
    bs.inputs['Metallic'].default_value = .35
    L.new(mix('MULTIPLY', 1.0, tex('GLOW'), tex('COLOR')), bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value = 1.9
    ob.data.materials.clear()
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.material_index = 0
