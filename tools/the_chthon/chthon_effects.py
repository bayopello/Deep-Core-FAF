"""Effects of the Chthon: colour ramps, a mycelium decal and the emitters."""
import math, os, struct
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
M = os.environ.get('CHTHON_MOD') or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mods', 'the_chthon'))
P = '/mods/the_chthon'
os.makedirs(M + '/effects', exist_ok=True)


def raw(path, a):
    a = np.clip(a, 0, 255).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack('<4s7I44x', b'DDS ', 124, 0x100F, h, w, w * 4, 0, 0) + struct.pack('<8I', 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000) + struct.pack('<5I', 0x1000, 0, 0, 0, 0)
    open(path, 'wb').write(head + a[..., [2, 1, 0, 3]].tobytes())


def ramp(name, keys):
    x = np.linspace(0, 1, 256)
    k = np.array([q[0] for q in keys])
    c = np.stack([np.interp(x, k, [q[1][i] for q in keys]) for i in range(4)], 1)
    raw(f'{M}/textures/ch_{name}.dds', np.repeat(c[None], 4, 0))


ramp('acid', [(0, (0, 0, 0, 0)), (.06, (165, 235, 60, 190)), (.3, (105, 190, 24, 165)), (.65, (44, 104, 10, 110)), (1, (0, 0, 0, 0))])
ramp('spore', [(0, (0, 0, 0, 0)), (.2, (120, 165, 48, 110)), (.6, (92, 118, 44, 90)), (1, (40, 50, 22, 0))])
ramp('veil', [(0, (90, 110, 70, 0)), (.3, (120, 140, 84, 70)), (.7, (92, 108, 74, 60)), (1, (60, 70, 50, 0))])
ramp('ember', [(0, (0, 0, 0, 0)), (.05, (255, 190, 80, 210)), (.3, (235, 96, 12, 185)), (.65, (130, 26, 3, 120)), (1, (0, 0, 0, 0))])
ramp('mend', [(0, (0, 0, 0, 0)), (.12, (190, 255, 225, 220)), (.45, (70, 225, 170, 170)), (1, (0, 0, 0, 0))])
ramp('gore', [(0, (120, 34, 22, 0)), (.05, (118, 30, 20, 245)), (.6, (66, 15, 10, 220)), (1, (30, 8, 6, 0))])


def curve(name, v):
    keys = v if isinstance(v, list) else [(0, *v)] if isinstance(v, tuple) else [(0, v, 0)]
    body = ''.join('{ x=%g,y=%g,z=%g },' % (k[0], k[1], k[2] if len(k) > 2 else 0) for k in keys)
    return '\t%sCurve = { XRange = %g, Keys = { %s } },\n' % (name, RT, body)


def emitter(name, tex, rmp, blend=3, life=-1, repeat=20, flat=False, resist=False, grav=False, align=False, frames=1, strips=1, lod=170, sort=0, local=True, **c):
    global RT
    RT = repeat
    d = dict(XDirection=0, YDirection=0, ZDirection=0, EmitRate=1, Lifetime=10, Velocity=0, XAccel=0, YAccel=0, ZAccel=0, Resistance=0, Size=0,
             XPos=0, YPos=0, ZPos=0, StartSize=1, EndSize=1, InitialRotation=(0, 360), RotationRate=0, FrameRate=1, TextureSelection=0, RampSelection=0)
    d.update(c)
    b = lambda v: 'true' if v else 'false'
    if tex.startswith('ch_'):
        tex = P + '/textures/' + tex
    else:
        tex = '/textures/particles/' + tex
    s = f"EmitterBlueprint {{\n\tLifetime = {life},\n\tRepeattime = {repeat},\n\tTextureFramecount = {frames},\n\tBlendmode = {blend},\n\tLocalVelocity = {b(local)},\n\tLocalAcceleration = false,\n\tGravity = {b(grav)},\n" \
        f"\tAlignRotation = {b(align)},\n\tAlignToBone = false,\n\tFlat = {b(flat)},\n\tLODCutoff = {lod},\n\tEmitIfVisible = true,\n\tCatchupEmit = true,\n\tCreateIfVisible = false,\n\tSnapToWaterline = false,\n\tOnlyEmitOnWater = false,\n" \
        f"\tParticleResistance = {b(resist)},\n\tInterpolateEmission = true,\n\tTextureStripcount = {strips},\n\tSortOrder = {sort},\n\tLowFidelity = true,\n\tMedFidelity = true,\n\tHighFidelity = true,\n" \
        f"\tTexture = '{tex}.dds',\n\tRampTexture = '{P}/textures/ch_{rmp}.dds',\n"
    for k, v in d.items():
        s += curve(k, v)
    open(f'{M}/effects/ch_{name}_emit.bp', 'w').write(s + '}\n')


UP = dict(XDirection=(0, 1), YDirection=(1, .6), ZDirection=(0, 1))
OUT = dict(XDirection=(0, 2), YDirection=(.55, .7), ZDirection=(0, 2))

# spit in the air
for n, r in (('acid', 'acid'), ('slag', 'ember')):
    emitter(f'{n}_ball', 'glow_03', r, life=-1, repeat=10, EmitRate=1.4, Lifetime=5, StartSize=(1.15, .3), EndSize=.35, local=False)
    emitter(f'{n}_trail', 'cloud_smoke_alpha_03', r, life=-1, repeat=10, EmitRate=1.6, Lifetime=(11, 5), StartSize=(.35, .2), EndSize=(.75, .3), Velocity=.012, **UP, local=False)
    emitter(f'{n}_drops', 'glow_02', r, life=4, repeat=4, EmitRate=(4.5, 1), Lifetime=(12, 6), StartSize=(.42, .25), EndSize=.12, Velocity=(.26, .18), YAccel=-.032, **OUT)
    emitter(f'{n}_splash', 'cloud_smoke_alpha_03', r, blend=3, life=3, repeat=3, EmitRate=2.2, Lifetime=(15, 7), StartSize=(.9, .4), EndSize=(2.1, .8), Velocity=(.075, .05), RotationRate=(0, 8), **OUT)
    emitter(f'{n}_flash', 'glow_03', r, life=2, repeat=2, EmitRate=1, Lifetime=5, StartSize=(2.0, .4), EndSize=.7)
    emitter(f'{n}_ring', 'ring_06', r, life=1, repeat=1, flat=True, EmitRate=1, Lifetime=12, StartSize=.6, EndSize=4.2, YPos=.2)
# what is left on the ground
emitter('acid_pool', 'cloud_smoke_alpha_03', 'acid', life=-1, repeat=30, flat=True, EmitRate=.28, Lifetime=(26, 8), StartSize=(1.0, .4), EndSize=(2.1, .6), XPos=(0, 1.5), ZPos=(0, 1.5), YPos=.12, RotationRate=(0, 6))
emitter('acid_bubbles', 'bubble_03', 'acid', life=-1, repeat=30, EmitRate=.35, Lifetime=(12, 5), StartSize=.10, EndSize=(.42, .2), Velocity=.03, XPos=(0, 1.6), ZPos=(0, 1.6), YPos=.1, **UP)
emitter('spores', 'cloud_smoke_alpha_04', 'spore', blend=0, life=-1, repeat=40, EmitRate=.32, Lifetime=(42, 16), StartSize=(1.1, .5), EndSize=(2.8, .9), Velocity=(.018, .012), XPos=(0, 2.4), ZPos=(0, 2.4), YPos=.3, RotationRate=(0, 3), **UP)
emitter('motes', 'cloud_speck_alpha_01', 'acid', life=-1, repeat=30, EmitRate=.30, Lifetime=(30, 14), StartSize=(.55, .3), EndSize=(.9, .4), Velocity=(.035, .02), XPos=(0, 1.6), ZPos=(0, 1.6), YPos=.2, RotationRate=(0, 4), **UP)
emitter('infected', 'cloud_speck_alpha_01', 'acid', life=-1, repeat=20, EmitRate=.45, Lifetime=(16, 6), StartSize=(.35, .2), EndSize=(.7, .3), Velocity=(.045, .02), XPos=(0, .9), ZPos=(0, .9), YPos=(.4, .5), RotationRate=(0, 6), **UP)
emitter('hatch', 'cloud_smoke_alpha_03', 'spore', blend=0, life=12, repeat=12, EmitRate=1.3, Lifetime=(24, 8), StartSize=(.8, .4), EndSize=(2.4, .8), Velocity=(.055, .04), RotationRate=(0, 6), **OUT)
emitter('veil', 'cloud_smoke_alpha_04', 'veil', blend=0, life=-1, repeat=60, EmitRate=.30, Lifetime=(70, 20), StartSize=(2.6, .8), EndSize=(5.2, 1.4), Velocity=(.012, .01), XPos=(0, 13), ZPos=(0, 13), YPos=(.5, .5), RotationRate=(0, 1.2), **UP)
# the shepherd
emitter('mend_ring', 'ring_06', 'mend', life=1, repeat=1, flat=True, EmitRate=1, Lifetime=20, StartSize=1.5, EndSize=24, YPos=.25)
emitter('mend', 'glow_02', 'mend', life=6, repeat=6, EmitRate=1.0, Lifetime=(12, 5), StartSize=(.35, .15), EndSize=.1, Velocity=(.10, .04), XPos=(0, .9), ZPos=(0, .9), YPos=.2, YDirection=1)
# they bleed
emitter('gore', 'cloud_smoke_alpha_03', 'gore', blend=0, life=3, repeat=3, EmitRate=2, Lifetime=(12, 6), StartSize=(.45, .25), EndSize=(1.2, .5), Velocity=(.09, .06), YAccel=-.010, RotationRate=(0, 12), **OUT)
emitter('gore_drops', 'ch_dot', 'gore', blend=0, life=3, repeat=3, EmitRate=(9, 3), Lifetime=(12, 6), StartSize=(.11, .07), EndSize=.05, Velocity=(.24, .15), YAccel=-.032, **OUT)
# kilns and their smoke
emitter('kiln', 'cloud_smoke_alpha_03', 'ember', life=8, repeat=8, EmitRate=1.4, Lifetime=(16, 6), StartSize=(.5, .2), EndSize=(1.7, .5), Velocity=(.10, .05), YDirection=1, XDirection=(0, .4), ZDirection=(0, .4), RotationRate=(0, 8))


# the gnats: at home, on their way, and the cloud they make
def dot(n=32):
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    a = np.clip((n * .42 - np.hypot(x, y)) / (n * .12), 0, 1)
    return np.dstack([np.full((n, n, 3), 255.), a * 255])


raw(f'{M}/textures/ch_dot.dds', dot())
FLY = [(0, (0, 0, 0, 0)), (.08, (18, 13, 10, 235)), (.8, (26, 18, 12, 225)), (1, (10, 8, 6, 0))]
ramp('fly', FLY)
emitter('gnats_home', 'ch_dot', 'fly', blend=0, life=-1, repeat=20, EmitRate=3, Lifetime=(16, 8), StartSize=(.045, .02), EndSize=(.045, .02), Velocity=(.05, .05), XPos=(0, .8), ZPos=(0, .8), YPos=(-.2, .5), **UP)
emitter('gnats', 'ch_dot', 'fly', blend=0, life=-1, repeat=10, EmitRate=(14, 3), Lifetime=(9, 4), StartSize=(.07, .03), EndSize=(.05, .03), Velocity=(.05, .05), XPos=(0, .9), ZPos=(0, .9), YPos=(0, .9), XDirection=(0, 2), YDirection=(0, 2), ZDirection=(0, 2), local=False, lod=220)
emitter('gnats_burst', 'ch_dot', 'fly', blend=0, life=4, repeat=4, EmitRate=(34, 6), Lifetime=(16, 7), StartSize=(.075, .035), EndSize=(.055, .03), Velocity=(.22, .14), XDirection=(0, 2), YDirection=(0, 1.4), ZDirection=(0, 2), lod=220)
emitter('gnats_cloud', 'ch_dot', 'fly', blend=0, life=46, repeat=46, EmitRate=(16, 3), Lifetime=(16, 8), StartSize=(.075, .035), EndSize=(.055, .03), Velocity=(.10, .08), XPos=(0, 4.6), ZPos=(0, 4.6), YPos=(0, 2.6), XDirection=(0, 2), YDirection=(0, 1), ZDirection=(0, 2), lod=240)
# what is heavy: dust and stones, and the ground that jumps
ramp('dust', [(0, (150, 132, 108, 0)), (.08, (142, 124, 100, 190)), (.5, (108, 94, 78, 110)), (1, (70, 62, 52, 0))])
ramp('stone', [(0, (96, 84, 70, 255)), (.8, (74, 64, 54, 255)), (1, (50, 44, 38, 0))])
emitter('quake', 'ring_06', 'dust', blend=0, life=1, repeat=1, flat=True, EmitRate=1, Lifetime=11, StartSize=.5, EndSize=5.2, YPos=.25, lod=240)
emitter('rock', 'ch_dot', 'stone', blend=0, life=3, repeat=3, EmitRate=(8, 3), Lifetime=(14, 6), StartSize=(.10, .06), EndSize=(.08, .04), Velocity=(.24, .14), YAccel=-.034, lod=200, **OUT)
emitter('spit_dust', 'cloud_smoke_alpha_03', 'dust', blend=0, life=3, repeat=3, EmitRate=2.4, Lifetime=(14, 6), StartSize=(.5, .2), EndSize=(1.7, .6), Velocity=(.09, .05), RotationRate=(0, 8), lod=200, **OUT)
# the cloud of the canopy
ramp('canopy', [(0, (120, 150, 80, 0)), (.3, (128, 156, 84, 58)), (.7, (104, 130, 74, 50)), (1, (70, 84, 50, 0))])
ramp('canopy_edge', [(0, (120, 190, 80, 0)), (.3, (130, 200, 86, 95)), (.7, (110, 176, 76, 95)), (1, (90, 130, 60, 0))])
emitter('canopy', 'cloud_smoke_alpha_04', 'canopy', blend=0, life=-1, repeat=60, EmitRate=.75, Lifetime=(80, 24), StartSize=(4, 1.2), EndSize=(7.5, 1.8), Velocity=(.012, .01), XPos=(0, 19), ZPos=(0, 19), YPos=(1.6, 2.6), RotationRate=(0, 1), lod=300, **UP)
emitter('canopy_edge', 'ring_06', 'canopy_edge', blend=3, life=-1, repeat=60, flat=True, EmitRate=.035, Lifetime=60, StartSize=26, EndSize=26, YPos=.35, InitialRotation=0, lod=300)


def trail(name, rmp, size, length, blend=3):
    open(f'{M}/effects/ch_{name}_trail.bp', 'w').write(f'TrailEmitterBlueprint {{\n    BlendMode = {blend},\n    LODCutoff = 180,\n    Lifetime = -1,\n    RampTexture = "{P}/textures/ch_{rmp}.dds",\n    RepeatTexture = "/textures/particles/railgun_trail_01.dds",\n    Size = {size},\n    SortOrder = 0,\n    TextureRepeatRate = 1,\n    TrailLength = {length},\n}}\n')


ramp('bone', [(0, (255, 246, 214, 255)), (.4, (214, 190, 140, 200)), (1, (90, 70, 44, 0))])
trail('quill', 'bone', .05, 4)
trail('vent', 'ember', .11, 5)
trail('lance', 'bone', .16, 5)
open(f'{M}/effects/ch_tongue_beam.bp', 'w').write('BeamBlueprint {\n    Blendmode = 0,\n    StartColor = { x = .34, y = .10, z = .07, w = 1 },\n    EndColor = { x = .45, y = .16, z = .10, w = 1 },\n    Length = 1, Lifetime = 0.3, Thickness = 0.16,\n    TextureName = "/textures/particles/beam_white_01.dds",\n}\n')


def mycelium(seed=3, n=512):
    """Threads that branch out from the middle, with small caps where they end."""
    r = np.random.default_rng(seed)
    im = Image.new('L', (n, n), 0)
    caps = Image.new('L', (n, n), 0)
    d, dc = ImageDraw.Draw(im), ImageDraw.Draw(caps)
    todo = [(n / 2, n / 2, a + r.uniform(-.25, .25), 7.5, 0) for a in np.linspace(0, 2 * math.pi, 11, endpoint=False)]
    while todo:
        x, y, a, w, g = todo.pop()
        for _ in range(int(r.uniform(14, 34))):
            a += r.normal(0, .23)
            x2, y2 = x + math.cos(a) * 6, y + math.sin(a) * 6
            if math.hypot(x2 - n / 2, y2 - n / 2) > n * .46:
                break
            d.line((x, y, x2, y2), fill=int(120 + 17 * w), width=max(1, round(w)))
            x, y, w = x2, y2, w * .965
            if w > 1.1 and g < 5 and r.random() < .13:
                todo.append((x, y, a + r.choice((-1, 1)) * r.uniform(.5, 1.1), w * .8, g + 1))
        else:
            if g < 5 and w > .9:
                todo.append((x, y, a + r.uniform(-.5, .5), w, g + 1))
        q = r.uniform(2, 6)
        if math.hypot(x - n / 2, y - n / 2) > n * .40 or r.random() < .68:
            continue
        dc.ellipse((x - q, y - q, x + q, y + q), fill=255)
    t = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), float) / 255
    halo = np.asarray(im.filter(ImageFilter.GaussianBlur(14)), float) / 255
    c = np.asarray(caps.filter(ImageFilter.GaussianBlur(1)), float) / 255
    yy, xx = np.mgrid[0:n, 0:n]
    fade = np.clip((n * .49 - np.hypot(xx - n / 2, yy - n / 2)) / (n * .14), 0, 1)
    halo = np.clip(halo * 2.2, 0, 1)
    rgb = np.array([26, 24, 15.]) * (1 - t[..., None]) + np.array([150, 142, 84.]) * t[..., None]
    rgb = rgb * (1 - c[..., None]) + np.array([176, 235, 70.]) * c[..., None]
    a = np.clip(halo * .80 + t * .9 + c, 0, 1) * fade
    return np.dstack([rgb, a * 255])


raw(f'{M}/textures/ch_mycelium.dds', mycelium())


def carpet(seed=11, n=1024):
    """The ground of the hive, around its buildings: a dark skin, threads finer and finer, and few small caps."""
    r = np.random.default_rng(seed)
    im, caps = Image.new('L', (n, n), 0), Image.new('L', (n, n), 0)
    d, dc = ImageDraw.Draw(im), ImageDraw.Draw(caps)
    todo = [(n / 2, n / 2, a + r.uniform(-.2, .2), 9.0, 0) for a in np.linspace(0, 2 * math.pi, 13, endpoint=False)]
    while todo:
        x, y, a, w, g = todo.pop()
        for _ in range(int(r.uniform(16, 38))):
            a += r.normal(0, .20)
            x2, y2 = x + math.cos(a) * 8, y + math.sin(a) * 8
            if math.hypot(x2 - n / 2, y2 - n / 2) > n * .485:
                break
            d.line((x, y, x2, y2), fill=int(110 + 14 * w), width=max(1, round(w)))
            x, y, w = x2, y2, w * .968
            if w > .9 and g < 7 and r.random() < .15:
                todo.append((x, y, a + r.choice((-1, 1)) * r.uniform(.4, 1.1), w * .78, g + 1))
        else:
            if g < 7 and w > .8:
                todo.append((x, y, a + r.uniform(-.5, .5), w, g + 1))
        if r.random() < .035 and math.hypot(x - n / 2, y - n / 2) < n * .42:
            for _ in range(3):
                q, u, v_ = r.uniform(1.5, 4.5), r.normal(0, 9), r.normal(0, 9)
                dc.ellipse((x + u - q, y + v_ - q, x + u + q, y + v_ + q), fill=255)
    t = np.asarray(im.filter(ImageFilter.GaussianBlur(.9)), float) / 255
    c = np.asarray(caps.filter(ImageFilter.GaussianBlur(1.1)), float) / 255
    yy, xx = np.mgrid[0:n, 0:n]
    rad = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
    g = r.random((18, 18))
    cloud = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), float) / 255
    skin = np.clip((.90 + (cloud - .5) * .34 - rad) / .22, 0, 1)
    halo = np.clip(np.asarray(im.filter(ImageFilter.GaussianBlur(9)), float) / 255 * 2.6, 0, 1)
    rgb = np.array([40, 30, 26.]) * (1 - t[..., None]) + np.array([142, 118, 86.]) * t[..., None]
    rgb = rgb * (1 - c[..., None]) + np.array([112, 132, 62.]) * c[..., None]
    a = np.clip(skin * (.50 + .16 * cloud) + halo * .22 + t * .75, 0, .95) * np.clip((1 - rad) / .10, 0, 1)
    return np.dstack([rgb, np.maximum(a, c * .9 * (rad < .9)) * 255])


raw(f'{M}/textures/ch_carpet.dds', carpet())
print(sorted(os.listdir(M + '/effects')))
