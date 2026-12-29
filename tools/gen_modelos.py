"""Genera los modelos (.scm) y texturas (.dds) del mod Núcleo Profundo.

Todo es geometría procedural: no se parte de ningún modelo del juego.
Uso: python3 gen_modelos.py <carpeta del mod>
"""
import math
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MOD = sys.argv[1]
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- texturas

# Atlas de 4x4 casillas de 128 px. Cada material usa una casilla.
CELDA = 128
MATS = ['amarillo', 'rayas', 'metal', 'oruga',
        'acero', 'cian', 'naranja', 'roca',
        'cristal', 'quitina', 'carne', 'cabina',
        'oscuro', 'roca_dura', 'equipo', 'verde']


def ruido(n, celdas, semilla):
    """Ruido suave que encaja en los bordes, de 0 a 1."""
    r = np.random.default_rng(semilla)
    tot = np.zeros((n, n))
    amp = 1.0
    suma = 0
    while celdas <= n // 2:
        g = r.random((celdas, celdas))
        x = np.arange(n) * celdas / n
        i = x.astype(int)
        f = x - i
        f = f * f * (3 - 2 * f)
        j = (i + 1) % celdas
        a = g[np.ix_(i, i)] * (1 - f)[None, :] + g[np.ix_(i, j)] * f[None, :]
        b = g[np.ix_(j, i)] * (1 - f)[None, :] + g[np.ix_(j, j)] * f[None, :]
        tot += amp * (a * (1 - f)[:, None] + b * f[:, None])
        suma += amp
        amp *= 0.55
        celdas *= 2
    t = tot / suma
    return (t - t.min()) / (t.max() - t.min())


def tinte(color, n, contraste=0.35):
    c = np.array(color, float)[None, None, :]
    return np.clip(c * (1 - contraste / 2 + contraste * n[..., None]), 0, 255)


def atlas():
    alb = np.zeros((CELDA * 4, CELDA * 4, 4))
    esp = np.zeros((CELDA * 4, CELDA * 4, 4))
    # material: color, contraste, (reflejo, especular, brillo, color de equipo)
    props = {
        'amarillo': ((206, 146, 32), .35, (20, 60, 0, 0)),
        'rayas': ((206, 146, 32), .25, (20, 60, 0, 0)),
        'metal': ((92, 96, 102), .45, (60, 110, 0, 0)),
        'oruga': ((44, 42, 40), .5, (10, 30, 0, 0)),
        'acero': ((158, 162, 168), .35, (110, 190, 0, 0)),
        'cian': ((90, 225, 255), .25, (40, 90, 230, 0)),
        'naranja': ((255, 140, 40), .25, (20, 60, 220, 0)),
        'roca': ((104, 90, 76), .75, (0, 12, 0, 0)),
        'cristal': ((70, 170, 235), .55, (120, 200, 110, 0)),
        'quitina': ((62, 40, 44), .7, (50, 110, 0, 0)),
        'carne': ((190, 52, 34), .6, (30, 90, 130, 0)),
        'cabina': ((26, 38, 52), .3, (170, 220, 0, 0)),
        'oscuro': ((34, 34, 38), .4, (30, 50, 0, 0)),
        'roca_dura': ((58, 56, 62), .8, (10, 40, 0, 0)),
        'equipo': ((150, 150, 150), .2, (30, 80, 0, 235)),
        'verde': ((120, 255, 120), .25, (20, 60, 200, 0)),
    }
    for k, m in enumerate(MATS):
        color, cont, sp = props[m]
        n = ruido(CELDA, 4, 100 + k)
        a = tinte(color, n, cont)
        if m == 'rayas':
            y, x = np.mgrid[0:CELDA, 0:CELDA]
            a[((x + y) // 16) % 2 == 0] = (30, 28, 26)
        if m == 'oruga':
            y = np.mgrid[0:CELDA, 0:CELDA][0]
            a[(y // 8) % 2 == 0] *= 0.55
        if m in ('amarillo', 'metal', 'oscuro', 'equipo'):  # juntas de chapa y desgaste
            for q in (0, CELDA // 2):
                a[q:q + 2, :] *= .5
                a[:, q:q + 2] *= .5
            g = ruido(CELDA, 16, 300 + k)
            a[g > .78] = a[g > .78] * .45 + np.array((88, 82, 76)) * .55
        if m in ('roca', 'roca_dura'):
            g = np.abs(ruido(CELDA, 8, 200 + k) - .5)
            a *= np.clip(g * 14, .5, 1)[..., None]
        fy, fx = divmod(k, 4)
        s = np.s_[fy * CELDA:(fy + 1) * CELDA, fx * CELDA:(fx + 1) * CELDA]
        alb[s][..., :3] = a
        alb[s][..., 3] = 255
        esp[s] = np.array(sp, float)
    return alb.astype(np.uint8), esp.astype(np.uint8)


def dds(ruta, img, formato='DXT5'):
    """Guarda con todos los mipmaps (Pillow solo escribe el primero)."""
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    im = Image.fromarray(img) if isinstance(img, np.ndarray) else img
    im = im.convert('RGBA')
    w, h = im.size
    datos = b''
    niveles = 0
    import io
    while True:
        b = io.BytesIO()
        ww, hh = im.size
        # bloques de 4x4: los niveles más pequeños se amplían a 4
        im.resize((max(4, ww), max(4, hh)), Image.BOX).save(b, 'DDS', pixel_format=formato)
        datos += b.getvalue()[128:]
        niveles += 1
        if ww == 1 and hh == 1:
            break
        im = im.resize((max(1, ww // 2), max(1, hh // 2)), Image.BOX)
    por_bloque = 8 if formato == 'DXT1' else 16
    cab = struct.pack('<4s7I44x', b'DDS ', 124, 0xA1007, h, w, max(1, w // 4) * max(1, h // 4) * por_bloque, 0, niveles)
    cab += struct.pack('<2I4s5I', 32, 4, formato.encode(), 0, 0, 0, 0, 0)
    cab += struct.pack('<5I', 0x401008, 0, 0, 0, 0)
    assert len(cab) == 128
    with open(ruta, 'wb') as f:
        f.write(cab + datos)


# ---------------------------------------------------------------- mallas

class Malla:
    def __init__(self):
        self.v = []  # (pos, normal, uv, hueso)
        self.t = []
        self.huesos = []

    def hueso(self, nombre, pos=(0, 0, 0), padre=-1):
        self.huesos.append((nombre, np.array(pos, float), padre))
        return len(self.huesos) - 1

    def _uv(self, mat, u, v):
        k = MATS.index(mat)
        fy, fx = divmod(k, 4)
        m = .06
        return ((fx + m + (1 - 2 * m) * (u % 1.0001)) / 4, (fy + m + (1 - 2 * m) * (v % 1.0001)) / 4)

    def poli(self, pts, mat, hueso=0, uvs=None, normales=None):
        """Polígono convexo; la normal sale del orden de los puntos."""
        pts = [np.array(p, float) for p in pts]
        n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        ln = np.linalg.norm(n)
        if ln < 1e-9 and len(pts) > 3:
            n = np.cross(pts[2] - pts[0], pts[3] - pts[0])
            ln = np.linalg.norm(n)
        if ln < 1e-9:
            return
        n /= ln
        if uvs is None:
            eje = pts[1] - pts[0]
            eje /= max(np.linalg.norm(eje), 1e-9)
            otro = np.cross(n, eje)
            c = np.array([(np.dot(p - pts[0], eje), np.dot(p - pts[0], otro)) for p in pts])
            c -= c.min(0)
            uvs = c / max(c.max(), 1e-6)
        b = len(self.v)
        for i, p in enumerate(pts):
            nn = n if normales is None else np.array(normales[i], float) / max(np.linalg.norm(normales[i]), 1e-9)
            self.v.append((p, nn, self._uv(mat, *uvs[i]), hueso))
        for i in range(1, len(pts) - 1):
            self.t.append((b, b + i, b + i + 1))

    def caja(self, c, s, mat, hueso=0, techo=1.0, frente=1.0):
        """Caja centrada en c; `techo` encoge la cara de arriba y `frente` la de delante."""
        c = np.array(c, float)
        x, y, z = np.array(s, float) / 2
        p = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    k = techo if sy > 0 else 1
                    kf = frente if sz > 0 else 1
                    p[sx, sy, sz] = c + (sx * x * k * kf, sy * y, sz * z * (k if sy > 0 else 1))
        q = lambda *l: self.poli([p[i] for i in l], mat, hueso)
        q((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1))
        q((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1))
        q((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))
        q((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1))
        q((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1))
        q((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1))

    def tubo(self, a, b, ra, rb, mat, hueso=0, n=12, tapas=True):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        an = [2 * math.pi * i / n for i in range(n + 1)]
        r = [u * math.cos(t) + w * math.sin(t) for t in an]
        for i in range(n):
            self.poli([a + r[i] * ra, a + r[i + 1] * ra, b + r[i + 1] * rb, b + r[i] * rb], mat, hueso,
                      uvs=[(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, .999), (i / n, .999)],
                      normales=[r[i], r[i + 1], r[i + 1], r[i]])
        if tapas:
            for c, rad, inv in ((a, ra, True), (b, rb, False)):
                if rad > 1e-4:
                    pts = [c + r[i] * rad for i in range(n)]
                    self.poli(pts[::-1] if inv else pts, mat, hueso)

    def taladro(self, base, largo, radio, hueso):
        """Cono con aristas en espiral, a lo largo de +z."""
        n, m = 24, 14
        def p(i, j):
            t = j / m
            r = radio * (1 - t) ** .85
            ang = 2 * math.pi * i / n
            r *= 1 + .22 * (((3 * ang / (2 * math.pi) + t * 2.6) % 1.0) - .5)
            return np.array(base, float) + (r * math.cos(ang), r * math.sin(ang), largo * t)
        for j in range(m):
            for i in range(n):
                self.poli([p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)], 'acero', hueso)

    def anillo(self, c, radio, grosor, mat, hueso=0, n=28, eje='y'):
        """Anillo de sección cuadrada."""
        c = np.array(c, float)
        def p(i, dr, dy):
            t = 2 * math.pi * i / n
            q = ((radio + dr) * math.cos(t), dy, (radio + dr) * math.sin(t))
            if eje == 'z':
                q = (q[0], q[2], q[1])
            if eje == 'x':
                q = (q[1], q[0], q[2])
            return c + q
        g = grosor / 2
        for i in range(n):
            for (r0, y0), (r1, y1) in (((g, -g), (g, g)), ((g, g), (-g, g)), ((-g, g), (-g, -g)), ((-g, -g), (g, -g))):
                f = [p(i, r0, y0), p(i, r1, y1), p(i + 1, r1, y1), p(i + 1, r0, y0)]
                cen = sum(f) / 4
                t = 2 * math.pi * (i + .5) / n
                m = p(i + .5, 0, 0)
                if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), cen - m) < 0:
                    f = f[::-1]
                self.poli(f, mat, hueso)

    def esfera(self, c, radio, mat, hueso=0, sub=2, deforma=None, plana=True, escala=(1, 1, 1)):
        """Icosfera; `deforma(dirección)` multiplica el radio."""
        f = (1 + 5 ** .5) / 2
        vs = [np.array(p, float) / math.sqrt(1 + f * f) for p in
              ((-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f),
               (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1))]
        tr = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
              (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
              (8, 6, 7), (9, 8, 1)]
        for _ in range(sub):
            medio = {}
            def mid(a, b):
                k = (min(a, b), max(a, b))
                if k not in medio:
                    q = vs[a] + vs[b]
                    vs.append(q / np.linalg.norm(q))
                    medio[k] = len(vs) - 1
                return medio[k]
            tr = [t for a, b, d in tr for t in ((a, mid(a, b), mid(d, a)), (b, mid(b, d), mid(a, b)),
                                                (d, mid(d, a), mid(b, d)), (mid(a, b), mid(b, d), mid(d, a)))]
        c = np.array(c, float)
        e = np.array(escala, float)
        pos = [c + q * e * radio * (deforma(q) if deforma else 1) for q in vs]
        for a, b, d in tr:
            uv = [((q[0] * .5 + .5), (q[1] * .5 + .5)) if abs(vs[a][2]) > .6 else (q[2] * .5 + .5, q[1] * .5 + .5)
                  for q in (vs[a], vs[b], vs[d])]
            self.poli([pos[a], pos[b], pos[d]], mat, hueso, uvs=uv,
                      normales=None if plana else [vs[a], vs[b], vs[d]])

    def cristal(self, base, direc, largo, radio, mat='cristal', hueso=0, n=6):
        base = np.array(base, float)
        d = np.array(direc, float)
        d /= np.linalg.norm(d)
        self.tubo(base, base + d * largo * .7, radio, radio * .82, mat, hueso, n, tapas=False)
        self.tubo(base + d * largo * .7, base + d * largo, radio * .82, .001, mat, hueso, n, tapas=False)

    def guarda(self, ruta):
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        assert len(self.v) < 65536, len(self.v)
        # Fuera caras del revés: el juego dibuja las que se ven en sentido antihorario visto desde fuera.
        nombres = b''
        off = []
        for h, _, _ in self.huesos:
            off.append(64 + len(nombres))
            nombres += h.encode() + b'\0'
        def relleno(b, ini, marca):
            """Alinea a 16 y deja la marca de sección en los 4 últimos bytes."""
            falta = (-(ini + len(b) + 4)) % 16
            return b + b'\xc5' * falta + marca
        c = b''.join([b'\xc5' * 12, b'NAME', nombres])
        c = relleno(c, 48, b'SKEL')
        hueso_off = 48 + len(c)
        esq = b''
        absol = []
        for i, (_, p, padre) in enumerate(self.huesos):
            a = p + (absol[padre] if padre >= 0 else 0)
            absol.append(a)
            inv = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -a[0], -a[1], -a[2], 1]
            esq += struct.pack('<16f3f4f4i', *inv, *p, 1, 0, 0, 0, off[i], padre, 0, 0)
        esq = relleno(esq, hueso_off, b'VTXL')
        vert_off = hueso_off + len(esq)
        vb = b''
        for p, n, uv, h in self.v:
            t = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (0, 0, 1))
            t /= np.linalg.norm(t)
            b = np.cross(n, t)
            vb += struct.pack('<16f4B', *p, *n, *t, *b, *uv, *uv, h, 0, 0, 0)
        nv = len(self.v)
        vb = relleno(vb, vert_off, b'TRIS')
        idx_off = vert_off + len(vb)
        ib = b''.join(struct.pack('<3H', *t) for t in self.t)
        ni = len(self.t) * 3
        ib = relleno(ib, idx_off, b'INFO')
        info_off = idx_off + len(ib)
        info = b'Nucleo Profundo: modelo procedural\0'
        cab = struct.pack('<4s11i', b'MODL', 5, hueso_off, len(self.huesos), vert_off, 0, nv, idx_off, ni, info_off, len(info), len(self.huesos))
        with open(ruta, 'wb') as f:
            f.write(cab + c + esq + vb + ib + info)
        print(os.path.basename(ruta), nv, 'vértices', len(self.t), 'triángulos')


def chasis(m, largo=2.9):
    """Orugas y casco común de la excavadora y el portanúcleo (mirando a +z)."""
    for s in (-1, 1):
        m.caja((s * .72, .3, -.1), (.42, .6, largo), 'oruga', techo=.86)
        m.caja((s * .72, .62, -.1), (.5, .08, largo * .92), 'amarillo')
        for k in range(5):
            z = -.1 + (k - 2) * largo * .19
            m.tubo((s * .9, .27, z), (s * .97, .27, z), .19, .17, 'metal', n=10)
    m.caja((0, .55, -.15), (1.05, .5, largo * .86), 'oscuro')


def excavadora():
    m = Malla()
    m.hueso('NPL0101')
    taladro = m.hueso('Drill', (0, .85, 1.12), 0)
    m.hueso('Muzzle', (0, .8, 2.7), 0)
    m.hueso('Exhaust', (-.42, 1.75, -1.1), 0)
    m.hueso('AttachPoint', (0, .1, 0), 0)
    chasis(m)
    m.caja((0, 1.0, -.45), (1.15, .55, 1.7), 'amarillo', techo=.9)
    m.caja((0, 1.0, .62), (1.0, .62, .5), 'rayas', techo=.92)
    m.caja((.24, 1.42, .1), (.55, .4, .6), 'cabina', techo=.8)
    m.caja((.24, 1.66, .08), (.56, .07, .62), 'equipo', techo=.85)
    m.caja((-.3, 1.36, -.75), (.4, .22, .9), 'equipo', techo=.9)
    m.caja((.28, 1.34, -.8), (.42, .18, .7), 'metal', techo=.9)
    m.tubo((-.42, 1.3, -1.1), (-.42, 1.75, -1.1), .08, .1, 'metal', n=8)
    for s in (-1, 1):
        m.caja((s * .42, 1.36, .84), (.16, .16, .1), 'cian')
        m.tubo((s * .5, .75, .2), (s * .3, .85, 1.0), .09, .09, 'acero', n=8)
    m.tubo((0, .85, .8), (0, .85, 1.14), .5, .62, 'metal', n=16)
    m.anillo((0, .85, 1.12), .6, .12, 'rayas', n=18, eje='z')
    # el taladro gira: va en su propio hueso
    m.taladro((0, .85, 1.15), 1.65, .58, taladro)
    return m


def portanucleo():
    """El Núcleo en vuelo: flota sobre cuatro propulsores, pero no pasa por encima de la roca."""
    m = Malla()
    m.hueso('NPL0201')
    orbe = m.hueso('Orbe', (0, 1.5, 0), 0)
    a1 = m.hueso('Anillo1', (0, 1.5, 0), 0)
    m.hueso('Exhaust', (0, .4, -1.5), 0)
    m.hueso('AttachPoint', (0, .1, 0), 0)
    # aro que lo sujeta, con proa y popa
    m.anillo((0, 1.0, 0), 1.35, .3, 'metal', n=20)
    m.anillo((0, 1.2, 0), 1.35, .12, 'amarillo', n=20)
    m.caja((0, 1.0, 1.75), (.8, .34, .7), 'amarillo', techo=.8, frente=.55)
    m.caja((0, 1.2, 1.75), (.45, .12, .5), 'equipo', techo=.8)
    m.caja((0, 1.0, -1.7), (.9, .4, .5), 'oscuro', techo=.85)
    for s in (-1, 1):
        for z in (-1, 1):
            q = np.array((s * 1.45, 0, z * 1.15))
            m.tubo(q * .72 + (0, 1.0, 0), q + (0, .85, 0), .16, .13, 'acero', n=8)
            m.tubo(q + (0, .45, 0), q + (0, 1.15, 0), .34, .46, 'metal', n=12)
            m.tubo(q + (0, .3, 0), q + (0, .46, 0), .18, .3, 'cian', n=12)
            m.anillo(q + (0, 1.15, 0), .44, .1, 'amarillo', n=14)
        m.tubo((s * 1.2, 1.1, 0), (s * .85, 2.2, 0), .12, .05, 'acero', n=6)
    m.esfera((0, 1.5, 0), .72, 'cian', orbe, sub=1)
    for k in range(6):
        t = 2 * math.pi * k / 6
        m.cristal((0, 1.5, 0), (math.cos(t), .6 * (-1) ** k, math.sin(t)), 1.12, .16, 'cristal', orbe)
    m.anillo((0, 1.5, 0), 1.12, .09, 'acero', a1, eje='x')
    return m


def archivo():
    """Archivo reclamado: el edificio que hay que proteger."""
    m = Malla()
    m.hueso('NPB0401')
    datos = m.hueso('Datos', (0, 4.6, 0), 0)
    m.tubo((0, 0, 0), (0, .6, 0), 3.6, 3.3, 'metal', n=8)
    m.anillo((0, .66, 0), 2.9, .18, 'verde', n=32)
    m.tubo((0, .6, 0), (0, 3.4, 0), 1.7, 1.25, 'oscuro', n=8)
    for k in range(4):
        t = math.pi / 4 + math.pi / 2 * k
        d = np.array((math.cos(t), 0, math.sin(t)))
        m.tubo(d * 2.9 + (0, .5, 0), d * 2.3 + (0, 3.6, 0), .5, .34, 'acero', n=6)
        m.tubo(d * 2.3 + (0, 3.6, 0), d * 1.1 + (0, 5.6, 0), .34, .12, 'acero', n=6)
        m.esfera(d * 2.3 + (0, 3.6, 0), .44, 'equipo', sub=1)
        e = np.array((math.cos(t + math.pi / 4), 0, math.sin(t + math.pi / 4)))
        for h in (1.1, 1.8, 2.5):
            m.caja(e * (1.62 - .16 * h) + (0, h, 0), (.62, .34, .62), 'verde')
    m.esfera((0, 4.6, 0), .8, 'verde', datos, sub=1)
    m.anillo((0, 4.6, 0), 1.15, .12, 'acero', datos, n=26)
    m.anillo((0, 4.6, 0), 1.35, .09, 'acero', datos, n=26, eje='x')
    return m


def reliquia():
    """Obelisco de una cámara de reliquias; lo usa quien lo ocupa."""
    m = Malla()
    m.hueso('NPB0301')
    alma = m.hueso('Alma', (0, 4.3, 0), 0)
    m.tubo((0, 0, 0), (0, .5, 0), 2.6, 2.2, 'roca_dura', n=6)
    m.tubo((0, .5, 0), (0, 1.0, 0), 1.8, 1.4, 'metal', n=6)
    m.anillo((0, .75, 0), 1.95, .14, 'equipo', n=24)
    for k in range(3):
        t = 2 * math.pi * k / 3
        d = np.array((math.cos(t), 0, math.sin(t)))
        m.tubo(d * 1.7 + (0, .4, 0), d * 2.1 + (0, 3.0, 0), .36, .24, 'roca_dura', n=5)
        m.tubo(d * 2.1 + (0, 3.0, 0), d * 1.3 + (0, 5.4, 0), .24, .02, 'acero', n=5)
    m.cristal((0, 2.4, 0), (0, 1, 0), 3.6, .72, 'cristal', alma)
    m.cristal((0, 3.4, 0), (0, -1, 0), 1.8, .72, 'cristal', alma)
    m.anillo((0, 4.0, 0), 1.25, .1, 'equipo', alma, n=24)
    return m


def nucleo():
    m = Malla()
    m.hueso('NPB0101')
    orbe = m.hueso('Orbe', (0, 5.2, 0), 0)
    a1 = m.hueso('Anillo1', (0, 5.2, 0), 0)
    a2 = m.hueso('Anillo2', (0, 5.2, 0), 0)
    m.tubo((0, 0, 0), (0, .7, 0), 3.7, 3.3, 'roca_dura', n=10)
    m.tubo((0, .7, 0), (0, 1.3, 0), 2.6, 2.1, 'metal', n=10)
    m.anillo((0, 1.0, 0), 2.75, .16, 'cian', n=30)
    for k in range(5):
        t = 2 * math.pi * k / 5
        d = np.array((math.cos(t), 0, math.sin(t)))
        m.tubo(d * 3.0 + (0, .5, 0), d * 3.5 + (0, 3.6, 0), .38, .26, 'roca_dura', n=6)
        m.tubo(d * 3.5 + (0, 3.6, 0), d * 2.7 + (0, 6.4, 0), .26, .02, 'cristal', n=6)
    m.esfera((0, 5.2, 0), 1.7, 'cian', orbe, sub=1)
    for k in range(8):
        t = 2 * math.pi * k / 8
        m.cristal((0, 5.2, 0), (math.cos(t), .5 * (-1) ** k, math.sin(t)), 2.4, .34, 'cristal', orbe)
    m.anillo((0, 5.2, 0), 3.0, .2, 'acero', a1, n=36)
    m.anillo((0, 5.2, 0), 2.6, .16, 'acero', a2, n=36, eje='x')
    return m


def nido():
    m = Malla()
    m.hueso('NPB0201')
    pulso = m.hueso('Saco', (0, 1.6, 0), 0)
    r = np.random.default_rng(11)
    fase = r.random(6) * 6.28
    lomo = lambda q: 1 + .16 * math.sin(q[0] * 5 + fase[0]) * math.cos(q[2] * 6 + fase[1])
    m.esfera((0, .2, 0), 2.7, 'quitina', sub=2, deforma=lomo, escala=(1, .62, 1))
    m.esfera((0, 1.7, 0), 1.25, 'carne', pulso, sub=2, plana=False, escala=(1, 1.15, 1))
    for k in range(9):
        t = 2 * math.pi * k / 9 + r.random() * .3
        d = np.array((math.cos(t), 0, math.sin(t)))
        alto = 2.6 + 1.5 * r.random()
        a = d * 2.2 + (0, .4, 0)
        b = d * 2.7 + (0, alto * .6, 0)
        m.tubo(a, b, .42, .3, 'quitina', n=6, tapas=False)
        m.tubo(b, d * (1.5 + r.random() * .5) + (0, alto + .5, 0), .3, .015, 'quitina', n=6, tapas=False)
        if k % 3 == 0:
            m.esfera(d * 2.75 + (0, .55, 0), .5, 'carne', sub=1, plana=False)
    return m


def terminal():
    """Terminal antiguo del centro de cada sala: hay que quedarse a su lado para reclamarla."""
    m = Malla()
    m.hueso('Terminal')
    m.tubo((0, 0, 0), (0, .35, 0), 1.7, 1.45, 'metal', n=8)
    m.anillo((0, .38, 0), 1.25, .14, 'verde', n=24)
    m.tubo((0, .3, 0), (0, 2.5, 0), .5, .34, 'oscuro', n=6)
    for k in range(3):
        t = 2 * math.pi * k / 3
        d = np.array((math.cos(t), 0, math.sin(t)))
        m.tubo(d * 1.3 + (0, .3, 0), d * .75 + (0, 2.1, 0), .13, .08, 'acero', n=6)
        m.caja(d * .46 + (0, 1.6, 0), (.4, .5, .4), 'verde')
    m.esfera((0, 3.1, 0), .5, 'verde', sub=1)
    m.anillo((0, 3.1, 0), .8, .09, 'acero', n=20)
    return m


def roca(semilla, mat, cristales=0, alto=.78):
    m = Malla()
    m.hueso('Roca')
    r = np.random.default_rng(semilla)
    ejes = r.normal(size=(9, 3))
    ejes /= np.linalg.norm(ejes, axis=1)[:, None]
    corte = .72 + .24 * r.random(9)
    def forma(q):
        # cada eje corta la bola con un plano: sale un peñasco con caras
        k = 1.0
        for e, c in zip(ejes, corte):
            s = float(np.dot(q, e))
            if s > 1e-3:
                k = min(k, c / s)
        return k * (1 + .05 * math.sin(q[0] * 9 + semilla) * math.cos(q[2] * 8))
    m.esfera((0, 1.0, 0), 3.5, mat, sub=2, deforma=forma, escala=(1, alto, 1))
    for k in range(cristales):
        t = 2 * math.pi * (k + r.random() * .6) / cristales
        inc = .5 + .9 * r.random()
        d = np.array((math.cos(t) * math.cos(inc), math.sin(inc), math.sin(t) * math.cos(inc)))
        m.cristal(np.array((0, 1.0, 0)) + d * (1, alto, 1) * 2.4, d, 1.7 + 1.1 * r.random(), .3 + .22 * r.random())
    return m


def icono(m, ruta, alb):
    """Icono de 64x64 con fondo transparente: vista en tres cuartos ordenada por profundidad."""
    t = 512
    img = Image.new('RGBA', (t, t))
    d = ImageDraw.Draw(img)
    giro, alza = math.radians(145), math.radians(38)
    ry = np.array([[math.cos(giro), 0, math.sin(giro)], [0, 1, 0], [-math.sin(giro), 0, math.cos(giro)]])
    rx = np.array([[1, 0, 0], [0, math.cos(alza), -math.sin(alza)], [0, math.sin(alza), math.cos(alza)]])
    rot = rx @ ry
    p = np.array([rot @ v[0] for v in m.v])
    nor = np.array([rot @ v[1] for v in m.v])
    lo, hi = p[:, :2].min(0), p[:, :2].max(0)
    k = (t - 40) / (hi - lo).max()
    q = (p[:, :2] - (lo + hi) / 2) * k * (1, -1) + t / 2
    luz = np.array((-.4, .75, .55))
    for tri in sorted(m.t, key=lambda a: p[list(a), 2].mean()):
        n = nor[tri[0]]
        if n[2] <= 0:
            continue
        uv = np.mean([m.v[i][2] for i in tri], 0)
        c = alb[int(uv[1] * alb.shape[0]) % alb.shape[0], int(uv[0] * alb.shape[1]) % alb.shape[1], :3]
        b = .5 + .75 * max(0, float(n @ luz))
        d.polygon([tuple(q[i]) for i in tri], fill=tuple(int(min(255, v * b)) for v in c) + (255,))
    dds(ruta, img.resize((64, 64), Image.LANCZOS))
    return img


# ---------------------------------------------------------------- suelos y nombres

def suelo(ruta, base, vetas=None, placas=False, semilla=1):
    n = 256
    r1 = ruido(n, 4, semilla)
    r2 = ruido(n, 16, semilla + 1)
    a = tinte(base, r1 * .6 + r2 * .4, .8)
    if vetas is not None:
        g = np.abs(ruido(n, 6, semilla + 2) - .5)
        k = np.clip(1 - g * 22, 0, 1)[..., None]
        a = a * (1 - k) + np.array(vetas) * k
    if placas:
        y, x = np.mgrid[0:n, 0:n]
        a[(x % 64 < 3) | (y % 64 < 3)] *= .45
        a[((x + 5) % 64 < 2) | ((y + 5) % 64 < 2)] *= 1.25
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    # borde irregular y difuminado: las casillas vecinas se funden
    d = np.maximum(np.abs(x), np.abs(y)) * .55 + np.hypot(x, y) * .45
    alfa = np.clip((1.0 - d + (r2 - .5) * .35) * 3.2, 0, 1)
    borde = np.clip((1 - np.maximum(np.abs(x), np.abs(y))) * 12, 0, 1)
    img = np.dstack([np.clip(a, 0, 255), alfa * borde * 255]).astype(np.uint8)
    dds(ruta, img)


def main():
    alb, esp = atlas()
    # malla de normales plana: DXT5 "nm" (x en alfa, y en verde)
    plana = np.zeros((16, 16, 4), np.uint8)
    plana[:] = (0, 128, 0, 128)
    modelos = [
        ('units/NPL0101/NPL0101', excavadora()),
        ('units/NPL0201/NPL0201', portanucleo()),
        ('units/NPB0101/NPB0101', nucleo()),
        ('units/NPB0201/NPB0201', nido()),
        ('units/NPB0301/NPB0301', reliquia()),
        ('units/NPB0401/NPB0401', archivo()),
        ('props/NP_Terminal/NP_Terminal', terminal()),
        ('props/NP_Roca/NP_Roca', roca(3, 'roca')),
        ('props/NP_RocaDura/NP_RocaDura', roca(8, 'roca_dura', alto=.9)),
        ('props/NP_RocaRica/NP_RocaRica', roca(5, 'roca', cristales=8)),
    ]
    for ruta, m in modelos:
        m.guarda(f'{MOD}/{ruta}_lod0.scm')
        if '/NP_' not in ruta:
            icono(m, f'{MOD}/icons/units/{os.path.basename(ruta)}_icon.dds', alb)
    dds(f'{MOD}/textures/np_atlas_albedo.dds', alb)
    dds(f'{MOD}/textures/np_atlas_specteam.dds', esp)
    dds(f'{MOD}/textures/np_atlas_normalsts.dds', plana)
    suelo(f'{MOD}/textures/np_suelo.dds', (150, 128, 100), semilla=31)
    suelo(f'{MOD}/textures/np_suelo_veta.dds', (118, 130, 142), vetas=(110, 200, 245), semilla=41)
    suelo(f'{MOD}/textures/np_suelo_nido.dds', (104, 62, 54), vetas=(200, 60, 36), semilla=51)
    suelo(f'{MOD}/textures/np_suelo_metal.dds', (120, 124, 130), placas=True, semilla=61)


main()
