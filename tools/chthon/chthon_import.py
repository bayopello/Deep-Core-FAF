"""From what Blender exported (meshes, clips, baked channels, icon) to the unit folders of the mod.

    python chthon_import.py <folder with the exports> [names...]
"""
import io
import os
import shutil
import struct
import sys
import numpy as np
from PIL import Image

E = sys.argv[1]
M = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mods', 'nucleo_profundo_mod'))
IDS = dict(Slagtail='CHL0103', Borer='CHL0105', Lurcher='CHL0201', Ramback='CHL0202', CinderTick='CHL0203', Shepherd='CHL0206', Veilcap='CHL0207',
           Mantle='CHL0303', KilnWeaver='CHL0304', Basilisk='CHL0305', Warden='CHL0401')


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
    r = np.asarray(q.resize((60, 60), Image.LANCZOS)).astype(float)
    r[..., :3] = np.clip(r[..., :3] * 1.45, 0, 255)
    f = Image.new('RGBA', (64, 64), (26, 24, 28, 255))
    f.alpha_composite(Image.fromarray(r.astype('uint8'), 'RGBA'), (2, 2))
    dds(f'{M}/icons/units/{ident}_icon.dds', np.asarray(f, float) / 255)


for name in sys.argv[2:] or list(IDS):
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
    icon(name, u)
    print(u, name)
