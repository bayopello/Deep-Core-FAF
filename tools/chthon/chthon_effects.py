"""Effects of the Chthon: colour ramps, a mycelium decal and the emitters."""
import math, os, struct
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
M = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mods', 'nucleo_profundo_mod'))
P = '/mods/nucleo_profundo_mod'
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
emitter('gore_drops', 'glow_alpha_01', 'gore', blend=0, life=3, repeat=3, EmitRate=(6, 2), Lifetime=(12, 6), StartSize=(.22, .15), EndSize=.10, Velocity=(.24, .15), YAccel=-.032, **OUT)
# kilns and their smoke
emitter('kiln', 'cloud_smoke_alpha_03', 'ember', life=8, repeat=8, EmitRate=1.4, Lifetime=(16, 6), StartSize=(.5, .2), EndSize=(1.7, .5), Velocity=(.10, .05), YDirection=1, XDirection=(0, .4), ZDirection=(0, .4), RotationRate=(0, 8))


def trail(name, rmp, size, length, blend=3):
    open(f'{M}/effects/ch_{name}_trail.bp', 'w').write(f'TrailEmitterBlueprint {{\n    BlendMode = {blend},\n    LODCutoff = 180,\n    Lifetime = -1,\n    RampTexture = "{P}/textures/ch_{rmp}.dds",\n    RepeatTexture = "/textures/particles/railgun_trail_01.dds",\n    Size = {size},\n    SortOrder = 0,\n    TextureRepeatRate = 1,\n    TrailLength = {length},\n}}\n')


ramp('bone', [(0, (255, 246, 214, 255)), (.4, (214, 190, 140, 200)), (1, (90, 70, 44, 0))])
trail('quill', 'bone', .05, 4)
trail('vent', 'ember', .11, 5)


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
print(sorted(os.listdir(M + '/effects')))
