"""Two small maps for two, to try the Chthon on. Any faction and AI can play them.
Brood Flats is all flat; Brood Tides has a sea in the middle, deep enough for anything that swims.

    python map_flats.py <folder of the map> [tides]
"""
import os
import struct
import sys
import numpy as np

OUT = sys.argv[1]
SEA = 'tides' in sys.argv[2:]
NAME, TITLE = ('brood_tides', 'Brood Tides') if SEA else ('brood_flats', 'Brood Flats')
LEVEL, BOTTOM = 18.0, 5.0       # of the water, and of what is under it
N, FLOOR, SCALE = 256, 20.0, 1 / 128
STARTS = [(46, 128), (210, 128)]
MASS = [(38, 118), (38, 138), (54, 116), (54, 140), (40, 70), (62, 48), (86, 128), (40, 186), (62, 208), (100, 88), (100, 168), (112, 34), (112, 222)]      # and the same on the other side
HYDRO = [(30, 100)]
CENTRE = [(128, 118), (128, 138)]
if SEA:         # some of it under the water, and none on what is a slope
    MASS = [(38, 118), (38, 138), (54, 116), (54, 140), (40, 70), (56, 48), (40, 186), (56, 208), (112, 60), (112, 196), (112, 128)]
    CENTRE = [(128, 90), (128, 166)]


def noise(n, cells, keep=.5, seed=0):
    r = np.random.default_rng(seed)
    t, amp, total = np.zeros((n, n)), 1, 0
    while cells < n / 3:
        g = r.random((cells + 2, cells + 2))
        x = np.arange(n) * cells / n
        k = x.astype(int)
        f = x - k
        f = f * f * (3 - 2 * f)
        a = g[np.ix_(k, k)] * (1 - f) + g[np.ix_(k, k + 1)] * f
        b = g[np.ix_(k + 1, k)] * (1 - f) + g[np.ix_(k + 1, k + 1)] * f
        t += amp * (a * (1 - f)[:, None] + b * f[:, None])
        total += amp
        amp *= keep
        cells *= 2
    return t / total


# -- the ground: flat, a rim of rock, and four outcrops to walk around
v = N + 1
z, x = np.mgrid[0:v, 0:v].astype(float)
wob = noise(v, 6, .5, 3) * 10 - 5
edge = np.minimum.reduce([x, z, N - x, N - z]) + wob * .8
rock = np.clip((13 - edge) / 7, 0, 1)
for cx, cz, rx, rz in ((92, 62, 15, 7), (164, 62, 15, 7), (92, 194, 15, 7), (164, 194, 15, 7), (128, 86, 6, 11), (128, 170, 6, 11)):
    d = np.hypot((x - cx) / (rx + wob * .5), (z - cz) / (rz + wob * .4))
    rock = np.maximum(rock, np.clip((1.12 - d) / .28, 0, 1))
rock = (rock + rock[:, ::-1]) / 2                         # the same for both
rock = rock * rock * (3 - 2 * rock)
rough = noise(v, 40, .5, 7)
rough = (rough + rough[:, ::-1]) / 2
h = FLOOR + rock * (5.5 + rough * 4) + np.where(rock > .3, (rough - .5) * 3, 0)
h = (h + h[:, ::-1]) / 2
if SEA:         # the shore goes in and out, and the bottom has hills
    coast = noise(v, 5, .5, 11) * 22 - 11
    coast = (coast + coast[:, ::-1]) / 2
    out = np.abs(x - 128) + coast              # how far from the middle
    k = np.clip((84 - out) / 26, 0, 1)
    k = k * k * (3 - 2 * k)
    k = np.where(edge < 13, k * np.clip(edge / 13, 0, 1), k)
    land = FLOOR + np.where(np.abs(x - 128) > 88, h - FLOOR, 0)
    hills = noise(v, 12, .5, 13)
    hills = (hills + hills[:, ::-1]) / 2
    h = land * (1 - k) + (BOTTOM + np.clip(hills - .5, 0, 1) * 9) * k
    for q, w in [(a, b) for a, b in MASS + CENTRE] + [(N - a, b) for a, b in MASS]:       # flat where there is mass
        near = np.clip(1.6 - np.hypot(x - q, z - w) / 5, 0, 1)
        h = h * (1 - near) + h[w, q] * near


def i(*a): return struct.pack('<%di' % len(a), *a)
def f(*a): return struct.pack('<%df' % len(a), *a)
def s(t): return t.encode() + b'\0'
def blob(b): return i(len(b)) + b


def bgra(img):
    hh, ww = img.shape[:2]
    return struct.pack('<4s7I44x2I4s5I5I', b'DDS ', 124, 0x1007, hh, ww, 0, 0, 0, 32, 0x41, b'\0' * 4, 32, 0xff0000, 0xff00, 0xff, 0xff000000, 0x1000, 0, 0, 0, 0) + np.clip(img, 0, 255).astype(np.uint8).tobytes()


def dxt5(ww, hh, block):
    return struct.pack('<4s7I44x2I4s5I5I', b'DDS ', 124, 0x81007, hh, ww, ww * hh, 0, 0, 32, 4, b'DXT5', 0, 0, 0, 0, 0, 0x1000, 0, 0, 0, 0) + block * (ww * hh // 16)


c = h[:N, :N]
shade = np.clip((c - np.roll(c, 1, 0) + c - np.roll(c, 1, 1)) * .12, -.4, .4)
k = np.clip((c - FLOOR) / 6, 0, 1)[..., None]
view = np.array([96, 128, 158.]) * (1 - k) + np.array([62, 70, 82.]) * k
view = view * (.88 + .24 * noise(N, 20, .6, 5)[..., None]) * (1 + shade[..., None])
if SEA: view = np.where((c < LEVEL)[..., None], np.array([92, 66, 30.]) * (.45 + .55 * np.clip((c - BOTTOM) / 13, 0, 1))[..., None] + 14, view)
view = np.dstack([view, np.full((N, N), 255.)])

o = b'Map\x1a' + i(2) + struct.pack('<I', 0xBEEFFEED) + i(2) + f(N, N) + i(0) + struct.pack('<h', 0) + blob(bgra(view))
o += i(56, N, N) + f(SCALE) + np.round(h / SCALE).astype('<u2').tobytes() + b'\0'
o += s('TTerrainXP') + s('/textures/environment/blackbackground.dds') + s('/textures/environment/defaultskycube.dds')
o += i(1) + s('<default>') + s('/textures/environment/defaultenvcube.dds')
sun = np.array((-.55, .72, -.42))
sun /= np.linalg.norm(sun)
o += f(1.35) + f(*sun) + f(.10, .10, .12) + f(1.25, 1.10, .92) + f(.42, .44, .52) + f(.12, .12, .12, 0) + f(.12) + f(.40, .42, .48) + f(0, 1000)
o += (b'\1' + f(LEVEL, LEVEL - 4, BOTTOM) if SEA else b'\0' + f(-10000, -10000, -10000)) + f(0, .7, 1.5) + f(.06, .12) + f(.375, .15, 1.5, .5, 1.5, 50, 10) + f(.0995, -.9626, .2519) + f(.81, .47, .34) + f(5, .1)
o += s('/textures/engine/waterCubemap.dds') + s('/textures/engine/waterramp.dds') + f(.0009, .009, .05, .5)
for mv in ((.5, -.95), (.05, -.095), (.01, .03), (.0005, .0009)):
    o += f(*mv) + s('/textures/engine/waves.dds')
o += i(0) + struct.pack('<i5I', 24, 0xff6a5a48, 0xff8a7a64, 0xff5a5048, 0xff9a8c74, 0xff3c3630)
D = '/env/desert/layers/des_'
ALB = [(D + 'sandmed_albedo.dds', 10), (D + 'gravel_albedo.dds', 8), (D + 'rock_albedo.dds', 12)] + [('', 4)] * 6 + [('/env/evergreen/layers/macrotexture000_albedo.dds', 128)]
NRM = [(D + 'sandmed_normal.dds', 10), (D + 'gravel_normal.dds', 8), (D + 'rock_normal.dds', 12)] + [('', 4)] * 6
for p, e in ALB + NRM:
    o += s(p) + f(e)
o += i(0, 0) + i(0) + i(0) + i(N, N) + i(1) + blob(dxt5(N, N, bytes([127, 127, 0, 0, 0, 0, 0, 0]) + struct.pack('<HHI', 0x03E0, 0x03E0, 0)))
m = np.zeros((N // 2, N // 2, 4))
wet = m.copy()                  # what the water is drawn with: the sun on it (red) and how deep it is (green)
if SEA: wet[..., 2], wet[..., 1] = 255, np.clip((LEVEL - c[::2, ::2]) / (LEVEL - BOTTOM), 0, 1) * 255
half = c[::2, ::2]
m[..., 2] = 128 + np.clip((noise(N // 2, 14, .55, 21) - .52) * 6, 0, 1) * 110
m[..., 1] = 128 + np.clip((half - FLOOR - .25) * .8, 0, 1) * 127
o += blob(bgra(m)) + blob(bgra(m * 0)) + i(1) + blob(bgra(wet) if SEA else dxt5(N // 2, N // 2, b'\0' * 16)) + bytes(3 * (N // 2) ** 2) + bytes([1]) * (N * N) + i(0)
os.makedirs(OUT, exist_ok=True)
open(f'{OUT}/{NAME}.scmap', 'wb').write(o)

marks = []


def mark(name, kind, px, pz, extra=''):
    marks.append(f"""                ['{name}'] = {{
{extra}                    ['type'] = STRING( '{kind}' ),
                    ['orientation'] = VECTOR3( 0, 0, 0 ),
                    ['position'] = VECTOR3( {px}, {round(float(h[int(pz), int(px)]), 2)}, {pz} ),
                }},""")


REC = """                    ['size'] = FLOAT( {} ),
                    ['resource'] = BOOLEAN( true ),
                    ['amount'] = FLOAT( 100 ),
                    ['color'] = STRING( '{}' ),
                    ['editorIcon'] = STRING( '/textures/editor/marker_{}.bmp' ),
                    ['prop'] = STRING( '/env/common/props/markers/M_{}_prop.bp' ),
"""
BLANK = "                    ['color'] = STRING( 'ff800080' ),\n                    ['prop'] = STRING( '/env/common/props/markers/M_Blank_prop.bp' ),\n"
for n, (px, pz) in enumerate(STARTS):
    mark(f'ARMY_{n + 1}', 'Blank Marker', px + .5, pz + .5, BLANK)
spots = CENTRE + [(q if side == 0 else N - q, w) for side in (0, 1) for q, w in MASS]
for n, (px, pz) in enumerate(spots):
    assert np.ptp(h[pz - 2:pz + 3, px - 2:px + 3]) < .4, ('mass on a slope', px, pz)
    mark(f'Mass {n:02d}', 'Mass', px + .5, pz + .5, REC.format(1, 'ff808080', 'mass', 'Mass'))
for n, (px, pz) in enumerate(HYDRO + [(N - a, b) for a, b in HYDRO]):
    mark(f'Hydrocarbon {n:02d}', 'Hydrocarbon', px + .5, pz + .5, REC.format(3, 'ff008000', 'hydrocarbon', 'Hydrocarbon'))
army = '\n'.join(f"""        ['ARMY_{q}'] = {{
            personality = '',
            plans = '',
            color = 0,
            faction = 0,
            Economy = {{ mass = 0, energy = 0 }},
            Alliances = {{ }},
            ['Units'] = GROUP {{ orders = '', platoon = '', Units = {{ ['INITIAL'] = GROUP {{ orders = '', platoon = '', Units = {{ }} }}, }} }},
            PlatoonBuilders = {{ next_platoon_builder_id = '0', Builders = {{ }} }},
        }},""" for q in (1, 2))
NL = '\n'
open(f'{OUT}/{NAME}_save.lua', 'w').write(f"""-- Written by tools/chthon/map_flats.py
Scenario = {{
    next_area_id = '1',
    Props = {{ }},
    Areas = {{ ['AREA_1'] = {{ ['rectangle'] = RECTANGLE( 4, 4, {N - 4}, {N - 4} ) }} }},
    MasterChain = {{
        ['_MASTERCHAIN_'] = {{
            Markers = {{
{NL.join(marks)}
            }},
        }},
    }},
    Chains = {{ }},
    next_queue_id = '1',
    Orders = {{ }},
    next_platoon_id = '1',
    Platoons = {{ }},
    next_army_id = '3',
    next_group_id = '1',
    next_unit_id = '1',
    Armies = {{
{army}
    }},
}}
""")
open(f'{OUT}/{NAME}_scenario.lua', 'w').write(f"""version = 3
ScenarioInfo = {{
    name = '{TITLE}',
    description = '{'Two shores and a deep sea between them, for two players: to try what flies and what swims. Works with any faction.' if SEA else 'A small flat battlefield for two players, open enough to try every creature and building of the Chthon. Works with any faction and with AIs.'}',
    preview = '',
    map_version = 1,
    type = 'skirmish',
    starts = true,
    size = {{{N}, {N}}},
    map = '/maps/{NAME}/{NAME}.scmap',
    save = '/maps/{NAME}/{NAME}_save.lua',
    script = '/maps/{NAME}/{NAME}_script.lua',
    norushradius = 50,
    Configurations = {{
        ['standard'] = {{
            teams = {{ {{ name = 'FFA', armies = {{'ARMY_1','ARMY_2',}} }}, }},
            customprops = {{ }},
        }},
    }},
}}
""")
open(f'{OUT}/{NAME}_script.lua', 'w').write("""local ScenarioUtils = import('/lua/sim/ScenarioUtilities.lua')
local ScenarioFramework = import('/lua/ScenarioFramework.lua')

function OnPopulate()
    ScenarioUtils.InitializeArmies()
    ScenarioFramework.SetPlayableArea('AREA_1', false)
end

function OnStart(self)
end
""")
print(len(spots), 'mass,', 'flat', round(float((np.abs(h - FLOOR) < .1).mean()), 2))
