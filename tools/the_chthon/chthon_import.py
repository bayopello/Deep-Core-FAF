"""From what Blender exported (meshes, clips, baked channels, icon) to the unit folders of the mod.

    python chthon_import.py <folder with the exports> [names...]
"""
import io
import os
import re
import shutil
import struct
import sys
import numpy as np
from PIL import Image

E = sys.argv[1]
M = os.environ.get('CHTHON_MOD') or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mods', 'the_chthon'))
IDS = dict(Slagtail='CHL0103', Borer='CHL0105', Lurcher='CHL0201', Ramback='CHL0202', CinderTick='CHL0203', Shepherd='CHL0206', Veilcap='CHL0207',
           Mantle='CHL0303', KilnWeaver='CHL0304', Basilisk='CHL0305', Warden='CHL0401',
           Regent='CHL0001', Mote='CHL0102', Vaulter='CHL0104', Pit='CHB0101', Spine='CHB2101', Barb='CHB2104', Taproot='CHB1103', Ember='CHB1101', Crop='CHB1106', Hearth='CHB1105', Listener='CHB3101', Post='CHB5101',
           Clutch='CHQ0101', SporeEye='CHB9102',
           Hunter='CHL0002', Mother='CHL0003', Plague='CHL0004', Chrysalis='CHL0009', Droner='CHL0204', Broodmother='CHL0402', Pit2='CHB0201', Pit3='CHB0301', Canopy='CHB4202', Swatter='CHB4201',
           Taproot2='CHB1202', Taproot3='CHB1302', Ember2='CHB1201', Ember3='CHB1301', Thorn='CHX0001', Sac='CHX0002',
           Bristle='CHL0106', Brazier='CHL0205', Stinger='CHL0209', Princess='CHL0301', Impaler='CHL0306', Lancet='CHL0307', Stormcoil='CHL0308', Parasol='CHL0310', Siegemaw='CHL0403',
           GasMaw='CHB1102', Rumen='CHB1104', Rumen3='CHB1303', Tender='CHB0104', Nailer='CHB2301', Gullet='CHB2306', AcidBladder='CHB2303', Wormhole='CHB2108', Sower='CHB2302', SporeCradle='CHB2305', Choker='CHB2204', LeechTree='CHB2304',
           Slinger='CHB4302', GreatListener='CHB3201', AllSeer='CHB3104', Mistcap='CHB4203', GreatCanopy='CHB4301', RoyalChamber='CHB0304', Broodhurler='CHB2401', Usurper='CHB2402',
           Biter='CHX0003', Seed='CHX0004', Leech='CHX0005', Worm='CHX0006', Pod='CHX0007', Hornet='CHX0008', Bone='CHX0009',
           Flit='CHA0101', Spitfly='CHA0102', Smearwing='CHA0103', Cinderfly='CHA0105', Podbearer='CHA0107', Razorwing='CHA0202', Drencher='CHA0203', Gannet='CHA0204', Broodrain='CHA0205', Martyr='CHA0206', Puffer='CHA0207',
           Urchin='CHA0303', Harrow='CHA0304', Snatcher='CHA0305', Womb='CHA0306', Vespiary='CHA0401', Vespid='CHA9001', Spire='CHB0102', Spire2='CHB0202', Spire3='CHB0302', Roost='CHB5202', Larva='CHX0010',
           Shoalback='CHS0103', Needlefry='CHS0104', Stingbell='CHS0102', Reefbreaker='CHS0201', Medusa='CHS0202', Remora='CHS0204', Maelstrom='CHS0302', Atoll='CHS0303', Abyssal='CHS0304', Strangler='CHS0305', Kraken='CHS0401', KrakenArm='CHS9001',
           Reef='CHB0103', Reef2='CHB0203', Reef3='CHB0303', Polyp='CHB2109', RoeBuoy='CHB2205', CoralChoir='CHB2308', TideEar='CHB3102', TideEar2='CHB3202', Eel='CHX0011', Roe='CHX0012')
NO_ICON = ('Clutch', 'SporeEye', 'Chrysalis', 'Thorn', 'Sac', 'Biter', 'Seed', 'Leech', 'Worm', 'Pod', 'Hornet', 'Bone', 'Larva', 'Eel', 'Roe')


def dds(path, a):
    """Channels 0-1 to DXT5 with every mip level."""
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
    w, h = im.size
    data, lv = b'', 0
    while True:
        b = io.BytesIO()
        ww, hh = im.size
        im.resize((max(4, ww), max(4, hh)), Image.BOX).save(b, 'DDS', pixel_format='DXT5')
        data += b.getvalue()[128:]
        lv += 1
        if ww == hh == 1:
            break
        im = im.resize((max(1, ww // 2), max(1, hh // 2)), Image.BOX)
    head = struct.pack('<4s7I44x', b'DDS ', 124, 0xA1007, h, w, (w // 4) * (h // 4) * 16, 0, lv)
    head += struct.pack('<2I4s5I', 32, 4, b'DXT5', 0, 0, 0, 0, 0) + struct.pack('<5I', 0x401008, 0, 0, 0, 0)
    open(path, 'wb').write(head + data)


def textures(ident, out):
    g = lambda c, m='L': np.asarray(Image.open(f'{E}/{ident}_{c}.png').convert(m), float) / 255
    col, ao, glow, team = g('color', 'RGB'), g('ao'), g('glow'), g('team')
    ao = .38 + .62 * ao
    col = np.where(glow[..., None] > .05, col, np.clip(col * 1.18, 0, 1) * ao[..., None])
    one = np.ones_like(ao)
    dds(f'{out}_albedo.dds', np.dstack([col, one]))
    dds(f'{out}_specteam.dds', np.dstack([g('refl') * ao, g('gloss') * ao, glow, team * .92]))
    n = g('normal', 'RGB')
    dds(f'{out}_normalsts.dds', np.dstack([one, n[..., 1], n[..., 1] * 0, n[..., 0]]))


def icon(name, ident):
    a = Image.open(f'{E}/icon_{name}_0.png').convert('RGBA')
    a = a.crop(a.getbbox())
    k = max(a.size)
    q = Image.new('RGBA', (k, k))
    q.paste(a, ((k - a.width) // 2, (k - a.height) // 2))
    # smaller, without the dark edge that transparency leaves, and a bit lighter in the shadows
    f = np.asarray(q, float) / 255
    p = np.dstack([f[..., :3] * f[..., 3:], f[..., 3:]])
    n = 60
    p = np.dstack([np.asarray(Image.fromarray(p[..., c].astype(np.float32), 'F').resize((n, n), Image.LANCZOS)) for c in range(4)])
    al = np.clip(p[..., 3:], 0, 1)
    rgb = np.clip(p[..., :3] / np.maximum(al, .02), 0, 1) ** .80
    rgb = np.clip(rgb.mean(-1, keepdims=True) + (rgb - rgb.mean(-1, keepdims=True)) * 1.18, 0, 1)
    out = np.ones((64, 64, 4))
    out[..., :3] = (.10, .094, .11)
    out[2:62, 2:62, :3] = out[2:62, 2:62, :3] * (1 - al) + rgb * al
    plain(f'{M}/icons/units/{ident}_icon.dds', out)


def plain(path, a):
    """Without compression: it is small, and it is looked at from very close."""
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    h, w = a.shape[:2]
    head = struct.pack('<4s7I44x', b'DDS ', 124, 0x100F, h, w, w * 4, 0, 0) + struct.pack('<8I', 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000) + struct.pack('<5I', 0x1000, 0, 0, 0, 0)
    open(path, 'wb').write(head + a[..., [2, 1, 0, 3]].tobytes())


ICONS_ONLY = '--icons' in sys.argv
for name in [a for a in sys.argv[2:] if a != '--icons'] or list(IDS):
    if ICONS_ONLY:
        if name not in NO_ICON and os.path.exists(f'{E}/icon_{name}_0.png'): icon(name, IDS[name])
        continue
    if name == 'Crate':            # the ore crate is a prop, not a creature
        d = f'{M}/props/NP_Caja'
        for k in (0, 1):
            shutil.copyfile(f'{E}/NP_Crate_lod{k}.scm', f'{d}/NP_Caja_lod{k}.scm')
        textures('NP_Crate', f'{d}/NP_Caja')
        print('NP_Caja', name)
        continue
    u = IDS[name]
    d = f'{M}/units/{u}'
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(E):
        if f.startswith(u) and f[-4:] in ('.scm', '.sca'):
            shutil.copyfile(f'{E}/{f}', f'{d}/{f}')
    textures(u, f'{d}/{u}')
    if name not in NO_ICON and os.path.exists(f'{E}/icon_{name}_0.png'): icon(name, u)
    print(u, name)


def cut(a, size):
    """The creature without its background."""
    small = np.asarray(a.resize((size, size), Image.LANCZOS), float)
    bg = np.array(a.getpixel((1, 1)), float)
    k = np.clip(np.abs(small[..., :3] - bg[:3]).max(-1) / 14, 0, 1)
    return Image.fromarray(np.dstack([small[..., :3], k * 255]).astype('uint8'), 'RGBA')


def litter_icons():
    """The icon of a litter: the creature, as many times as are born."""
    PLACES = {2: (42, ((0, 14), (22, 4))), 3: (36, ((14, 0), (0, 26), (28, 27))), 4: (34, ((0, 0), (30, 2), (0, 30), (30, 32))), 6: (29, ((4, 0), (31, 0), (-2, 18), (36, 18), (4, 35), (31, 35)))}
    for u in sorted(os.listdir(f'{M}/units')):       # the older Borers: the same face, and a mark
        OLDER = {'CHL0208': ('CHL0105', 2), 'CHL0309': ('CHL0105', 3), 'CHA0208': ('CHA0107', 2), 'CHA0302': ('CHA0101', 3)}
        if u in OLDER and os.path.exists(f'{M}/icons/units/{OLDER[u][0]}_icon.dds'):
            a = Image.open(f'{M}/icons/units/{OLDER[u][0]}_icon.dds').convert('RGBA')
            for k in range(OLDER[u][1]):
                a.paste((255, 150, 60, 255), (5 + 9 * k, 52, 11 + 9 * k, 58))
            plain(f'{M}/icons/units/{u}_icon.dds', np.asarray(a, float) / 255)
    for litter in sorted(u for u in os.listdir(f'{M}/units') if u[:3] in ('CHQ', 'CHR', 'CHN')):
        s = open(f'{M}/units/{litter}/{litter}_unit.bp').read()
        child, n = re.search(r'bp = "(\w+)", count = (\d+)', s).groups()
        n = int(n)
        if not os.path.exists(f'{M}/icons/units/{child.upper()}_icon.dds'):
            print('no icon yet for', child)
            continue
        a = Image.open(f'{M}/icons/units/{child.upper()}_icon.dds').convert('RGBA')
        f = a.copy()
        if n > 1:
            size, places = PLACES[n]
            f = Image.new('RGBA', (64, 64), a.getpixel((1, 1)))
            small, layer = cut(a, size), Image.new('RGBA', (110, 110))
            for x, y in places: layer.alpha_composite(small, (x + 20, y + 20))
            f.alpha_composite(layer.crop((20, 20, 84, 84)))
        plain(f'{M}/icons/units/{litter}_icon.dds', np.asarray(f, float) / 255)


litter_icons()
