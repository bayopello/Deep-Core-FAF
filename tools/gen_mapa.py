"""Genera el mapa Núcleo Profundo: terreno (.scmap), _save.lua y _scenario.lua.

El terreno es roca maciza con una sola cueva. Todo lo demás (túneles, salas)
lo abre el script durante la partida.
Uso: python3 gen_mapa.py <carpeta del mapa>
"""
import math
import os
import struct
import sys

import numpy as np

OUT = sys.argv[1]
NOMBRE = 'nucleo_profundo'
N = 1024         # unidades del mapa (20 km; en 10x10 se juega solo el centro)
B = 8            # lado de una casilla de roca
SUELO, ROCA = 20.0, 30.0
ESCALA = 1 / 128
CENTRO = (64, 64)  # casilla central de la cueva de inicio
# 8 puestos alrededor del ascensor; los primeros quedan en lados opuestos
D = 256          # del antiguo mapa de 512 al centro de este
INICIOS = [(x + D, z + D) for x, z in [(312, 243), (208, 277), (239, 219), (281, 301), (208, 243), (312, 277), (281, 219), (239, 301)]]
MASA = [(-10, -4), (-10, 5), (10, -4), (10, 5)]
HIDRO = [(x + D, z + D) for x, z in [(330.5, 260.5), (189.5, 260.5), (260.5, 206.5), (260.5, 314.5)]]
rng = np.random.default_rng(2026)


def ruido(n, celdas, pers=.5, semilla=0):
    r = np.random.default_rng(semilla)
    t = np.zeros((n, n))
    amp, suma = 1, 0
    while celdas < n / 3:
        g = r.random((celdas + 2, celdas + 2))
        x = np.arange(n) * celdas / n
        i = x.astype(int)
        f = x - i
        f = f * f * (3 - 2 * f)
        a = g[np.ix_(i, i)] * (1 - f) + g[np.ix_(i, i + 1)] * f
        b = g[np.ix_(i + 1, i)] * (1 - f) + g[np.ix_(i + 1, i + 1)] * f
        t += amp * (a * (1 - f)[:, None] + b * f[:, None])
        suma += amp
        amp *= pers
        celdas *= 2
    return t / suma


# ---------------------------------------------------------------- alturas
abierta = np.zeros((N // B, N // B), bool)
for bz in range(N // B):
    for bx in range(N // B):
        a = math.atan2(bz - CENTRO[1], bx - CENTRO[0])
        k = 1 + .07 * math.sin(3 * a + 1) + .05 * math.sin(5 * a)
        if ((bx - CENTRO[0]) / 10.8) ** 2 + ((bz - CENTRO[1]) / 8.6) ** 2 <= k:
            abierta[bz, bx] = True
abierta[:2] = abierta[-2:] = False
abierta[:, :2] = abierta[:, -2:] = False

v = N + 1
h = ROCA + (ruido(v, 14, .5, 5) - .5) * 9
# Picos entre vértices vecinos: así la roca no es transitable ni edificable.
h += rng.uniform(.75, 1.5, (v, v)) * np.where(np.add.outer(np.arange(v), np.arange(v)) % 2, 1, -1)
z, x = np.mgrid[0:v, 0:v]
borde = np.minimum.reduce([x, z, N - x, N - z])
h += np.clip((16 - borde) / 16, 0, 1) * 7
jit = .4 + 2.0 * ruido(v, 180, .4, 9)
libre = np.ones((v, v), bool)
for sx in (-1, 0, 1):
    for sz in (-1, 0, 1):
        cx = np.clip((x + sx * jit) // B, 0, N // B - 1).astype(int)
        cz = np.clip((z + sz * jit) // B, 0, N // B - 1).astype(int)
        libre &= abierta[cz, cx]
h[libre] = SUELO
alturas = np.round(h / ESCALA).astype('<u2')


# ---------------------------------------------------------------- .scmap
def dds_bgra(img):
    """DDS sin comprimir; img es h x w x 4 en orden b, g, r, a."""
    hh, ww = img.shape[:2]
    return struct.pack('<4s7I44x2I4s5I5I', b'DDS ', 124, 0x1007, hh, ww, 0, 0, 0, 32, 0x41, b'\0' * 4, 32,
                       0xff0000, 0xff00, 0xff, 0xff000000, 0x1000, 0, 0, 0, 0) + img.astype(np.uint8).tobytes()


def dds_dxt5(ww, hh, bloque):
    return struct.pack('<4s7I44x2I4s5I5I', b'DDS ', 124, 0x81007, hh, ww, ww * hh, 0, 0, 32, 4, b'DXT5', 0,
                       0, 0, 0, 0, 0x1000, 0, 0, 0, 0) + bloque * (ww * hh // 16)


def i(*a):
    return struct.pack('<%di' % len(a), *a)


def f(*a):
    return struct.pack('<%df' % len(a), *a)


def s(t):
    return t.encode() + b'\0'


def blob(b):
    return i(len(b)) + b


vista = np.zeros((256, 256, 4))
hs = h[:1024, :1024].reshape(256, 4, 256, 4).mean((1, 3))
som = np.clip((hs - np.roll(hs, 1, 0)) * .05 + (hs - np.roll(hs, 1, 1)) * .05, -.3, .3)
roca = np.clip((hs - 24) / 14, 0, 1)
vista[..., 0], vista[..., 1], vista[..., 2] = 40 + 34 * roca, 46 + 40 * roca, 56 + 46 * roca
vista[hs < 21] = (92, 126, 150, 0)
vista[..., :3] *= (1 + som)[..., None]
zz, xx = np.mgrid[0:256, 0:256]
# contorno de la zona de 10x10
borde1 = np.maximum(np.abs(xx - 128), np.abs(zz - 128))
vista[(borde1 >= 63) & (borde1 <= 64) & ((xx + zz) % 8 < 5), :3] = (60, 150, 230)
vista = np.clip(vista, 0, 255)
vista[..., 3] = 255

o = b'Map\x1a' + i(2) + struct.pack('<I', 0xBEEFFEED) + i(2) + f(N, N) + i(0) + struct.pack('<h', 0)
o += blob(dds_bgra(vista))
o += i(56, N, N) + f(ESCALA) + alturas.tobytes() + b'\0'
o += s('TTerrainXP') + s('/textures/environment/blackbackground.dds') + s('/textures/environment/defaultskycube.dds')
o += i(1) + s('<default>') + s('/textures/environment/defaultenvcube.dds')
sol = np.array((-.52, .74, -.42))
sol /= np.linalg.norm(sol)
o += f(1.25) + f(*sol) + f(.06, .06, .08) + f(1.18, 1.0, .82) + f(.34, .36, .46) + f(.12, .12, .12, 0)
o += f(.12) + f(.10, .10, .13) + f(0, 1000)
# sin agua
o += b'\0' + f(-10000, -10000, -10000) + f(0, .7, 1.5) + f(.06, .12) + f(.375, .15, 1.5, .5, 1.5, 50, 10)
o += f(.0995, -.9626, .2519) + f(.81, .47, .34) + f(5, .1)
o += s('/textures/engine/waterCubemap.dds') + s('/textures/engine/waterramp.dds') + f(.0009, .009, .05, .5)
for mov in ((.5, -.95), (.05, -.095), (.01, .03), (.0005, .0009)):
    o += f(*mov) + s('/textures/engine/waves.dds')
o += i(0)
o += struct.pack('<i5I', 24, 0xff1a2430, 0xff4a4038, 0xff4a4a50, 0xff6b5a48, 0xff2c2a2e)
CAPAS = [('/env/lava/layers/lav_rock03_albedo.dds', 9), ('/env/lava/layers/lav_rock10_albedo.dds', 7),
         ('/env/lava/layers/lav_gravel_albedo.dds', 5)] + [('', 4)] * 6 + [('/env/evergreen/layers/macrotexture000_albedo.dds', 128)]
NORM = [('/env/lava/layers/lav_rock04_normals.dds', 9), ('/env/lava/layers/lav_rock01_normals.dds', 7),
        ('/env/lava/layers/lav_gravel_normals.dds', 5)] + [('', 4)] * 6
for p, e in CAPAS + NORM:
    o += s(p) + f(e)
o += i(0, 0) + i(0) + i(0) + i(N, N)
o += i(1) + blob(dds_dxt5(N, N, bytes([127, 127, 0, 0, 0, 0, 0, 0]) + struct.pack('<HHI', 0x03E0, 0x03E0, 0)))
m = np.zeros((N // 2, N // 2, 4))
q = ruido(N // 2, 24, .55, 21)
m[..., 2] = np.clip((q - .5) * 6, 0, 1) * 127 + 128 * (q > .5) * 0  # capa 1
m[..., 1] = np.clip((ruido(N // 2, 40, .5, 23) - .56) * 9, 0, 1) * 127  # capa 2
o += blob(dds_bgra(m)) + blob(dds_bgra(m * 0))
o += i(1) + blob(dds_dxt5(N // 2, N // 2, b'\0' * 16))
o += bytes(3 * (N // 2) ** 2) + bytes([1]) * (N * N) + i(0)
os.makedirs(OUT, exist_ok=True)
open(f'{OUT}/{NOMBRE}.scmap', 'wb').write(o)

# ---------------------------------------------------------------- _save.lua
marcas = []


def marca(nombre, tipo, px, pz, extra=''):
    marcas.append(f"""                ['{nombre}'] = {{
{extra}                    ['type'] = STRING( '{tipo}' ),
                    ['orientation'] = VECTOR3( 0, 0, 0 ),
                    ['position'] = VECTOR3( {px}, {SUELO}, {pz} ),
                }},""")


REC = """                    ['size'] = FLOAT( {} ),
                    ['resource'] = BOOLEAN( true ),
                    ['amount'] = FLOAT( 100 ),
                    ['color'] = STRING( '{}' ),
                    ['editorIcon'] = STRING( '/textures/editor/marker_{}.bmp' ),
                    ['prop'] = STRING( '/env/common/props/markers/M_{}_prop.bp' ),
"""
for k, (px, pz) in enumerate(INICIOS):
    marca(f'ARMY_{k + 1}', 'Blank Marker', px + .5, pz + .5, "                    ['color'] = STRING( 'ff800080' ),\n                    ['prop'] = STRING( '/env/common/props/markers/M_Blank_prop.bp' ),\n")
for k in (9, 10):
    marca(f'ARMY_{k}', 'Blank Marker', 516.5, 518.5 + k, "                    ['color'] = STRING( 'ff800080' ),\n                    ['prop'] = STRING( '/env/common/props/markers/M_Blank_prop.bp' ),\n")
for k, (px, pz) in enumerate(INICIOS):
    for j, (dx, dz) in enumerate(MASA):  # NP_M<jugador>_<n>: el script quita los de los puestos vacíos
        marca(f'NP_M{k + 1}_{j + 1}', 'Mass', px + dx + .5, pz + dz + .5, REC.format(1, 'ff808080', 'mass', 'Mass'))
for k, (px, pz) in enumerate(HIDRO):
    marca(f'NP_H{k + 1}', 'Hydrocarbon', px, pz, REC.format(3, 'ff008000', 'hydrocarbon', 'Hydrocarbon'))
marca('ASCENSOR', 'Blank Marker', CENTRO[0] * B + 4, CENTRO[1] * B + 4)

ejercitos = '\n'.join(f"""        ['ARMY_{k}'] = {{
            personality = '',
            plans = '',
            color = 0,
            faction = {2 if k == 9 else 0},
            Economy = {{ mass = 0, energy = 0 }},
            Alliances = {{ }},
            ['Units'] = GROUP {{
                orders = '',
                platoon = '',
                Units = {{
                    ['INITIAL'] = GROUP {{ orders = '', platoon = '', Units = {{ }} }},
                }},
            }},
            PlatoonBuilders = {{ next_platoon_builder_id = '0', Builders = {{ }} }},
        }},""" for k in range(1, 11))
NL = '\n'
open(f'{OUT}/{NOMBRE}_save.lua', 'w').write(f"""-- Lo escribe tools/gen_mapa.py: posiciones de inicio y yacimientos de la cueva.
Scenario = {{
    next_area_id = '1',
    Props = {{ }},
    Areas = {{ }},
    MasterChain = {{
        ['_MASTERCHAIN_'] = {{
            Markers = {{
{NL.join(marcas)}
            }},
        }},
    }},
    Chains = {{ }},
    next_queue_id = '1',
    Orders = {{ }},
    next_platoon_id = '1',
    Platoons = {{ }},
    next_army_id = '11',
    next_group_id = '1',
    next_unit_id = '1',
    Armies = {{
{ejercitos}
    }},
}}
""")
open(f'{OUT}/{NOMBRE}_scenario.lua', 'w').write(f"""version = 3
-- Lo escribe tools/gen_mapa.py.
ScenarioInfo = {{
    name = 'Deep Core',
    description = 'Co-op digging campaign for 1-8 players. Dig through a solid mountain, explore and claim its hidden rooms, crack the vault, beat the guardian and haul the Core back to the elevator. Digging makes noise, and noise wakes what lives down there. Rooms and Core move every game. Solo works, two or more players recommended. 10x10 or 20x20 in the options. Needs the Deep Core mod. Works with M28AI allies.',
    preview = '',
    map_version = 3,
    type = 'skirmish',
    starts = true,
    size = {{{N}, {N}}},
    map = '/maps/{NOMBRE}/{NOMBRE}.scmap',
    save = '/maps/{NOMBRE}/{NOMBRE}_save.lua',
    script = '/maps/{NOMBRE}/{NOMBRE}_script.lua',
    norushradius = 0,
    Configurations = {{
        ['standard'] = {{
            teams = {{
                {{ name = 'FFA', armies = {{'ARMY_1','ARMY_2','ARMY_3','ARMY_4','ARMY_5','ARMY_6','ARMY_7','ARMY_8',}} }},
            }},
            customprops = {{
                ['ExtraArmies'] = STRING( 'ARMY_9 ARMY_10' ),
            }},
        }},
    }},
}}
""")
print('casillas abiertas', abierta.sum(), 'suelo', libre.sum(), 'bytes', len(o))
