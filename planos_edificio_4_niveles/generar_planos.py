# -*- coding: utf-8 -*-
"""
Juego de planos (PDF y DXF, A2 horizontal) de un edificio habitacional de
4 niveles con 4 departamentos por nivel (16 en total). Cada departamento
tiene 2 recámaras y 2½ baños (2 baños completos + 1 medio baño).

Incluye: plantas arquitectónicas, fachada, corte, instalación hidráulica
de agua potable en planta, isométrico general con cisterna y equipo de
bombeo, isométrico del departamento tipo y cuadro de muebles.

Sólo dibujo: no incluye memoria de cálculo.

Uso:  python3 generar_planos.py
"""
import os
import sys

from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib import colors

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dibujo import (Vista, lw, texto, rect_m, linea_m, cota_h, cota_v, nivel_marca, norte,  # noqa: E402
                    titulo_dibujo, parrafo, mueble, regadera, closet, Iso, iso_linea, valvula,
                    medidor, ang_iso, iso_caja, NEGRO, GRIS, GRIS_C, GRIS_MC, AZUL, AZUL_C,
                    ROJO, VERDE)

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = "Edificio_4_niveles_16_deptos_2.5_banos"
SALIDA = os.path.join(AQUI, BASE + ".pdf")
SALIDA_DXF = os.path.join(AQUI, BASE + ".dxf")

PW, PH = 594.0, 420.0
FECHA = "Noviembre 2026"
NIVELES = ["Planta Baja", "Nivel 1", "Nivel 2", "Nivel 3"]
NPT = ['±0.00', '+3.00', '+6.00', '+9.00']
ZP, ZPC = 2.60, 2.50          # plafón AF / AC

# Edificio 20.00 x 24.00 m; deptos de 10.00 x 10.00 m; núcleo central de 4.00 m
BX, BY = 20.0, 24.0
LOTE = (-2.5, -5.0, 22.5, 26.0)
APTS = ['A', 'B', 'C', 'D']    # A frente-poniente, B frente-oriente, C fondo-poniente, D fondo-oriente
NUM = {'A': 1, 'B': 2, 'C': 3, 'D': 4}
TE, TI, TM = 0.25, 0.12, 0.20

# cisterna (interior), cuarto de máquinas, montantes
CX0, CX1, CY0, CY1 = 7.5, 12.5, -4.2, -1.2
C_FONDO, C_AGUA = -3.00, -0.40
MAQ = (13.1, -4.4, 15.7, -1.0)
RIS_F = (10.0, 9.7)            # montante 1: deptos A y B
RIS_R = (10.0, 14.3)           # montante 2: deptos C y D
SUCC = (12.0, -2.8)
TOMA_X = 16.5


MAGENTA = colors.Color(0.85, 0.0, 0.75)
CRIT_APT, CRIT_LEV = 'C', 3          # Depto. 403 (el 404 es simétrico)
CRIT_FIX = (0.7, 9.7, 1.00)          # salida de lavadora (coordenadas del depto A)


def M(apt, x, y):
    if apt in ('B', 'D'):
        x = BX - x
    if apt in ('C', 'D'):
        y = BY - y
    return x, y


def depto_nombre(lev, apt):
    return '%d0%d' % (lev + 1, NUM[apt])


# ----------------------------------------------------------------------
#  MUROS
# ----------------------------------------------------------------------
def esp_x(vanos):
    return [(BX - vb, BX - va, t, {'a': 'b', 'b': 'a'}.get(bi, bi), la) for (va, vb, t, bi, la) in vanos]


def esp_y(vanos):
    return [(BY - vb, BY - va, t, {'a': 'b', 'b': 'a'}.get(bi, bi), la) for (va, vb, t, bi, la) in vanos]


def muros_globales(nivel):
    pb = nivel == 0
    vf = [(0.8, 4.6, 'V', None, 0), (6.6, 9.0, 'V', None, 0)]
    vf = vf + esp_x(vf)
    lado = [(1.0, 3.4, 'V', None, 0), (5.2, 7.0, 'V', None, 0), (8.1, 9.2, 'V', None, 0)]
    lado = lado + esp_y(lado)
    acceso = [(10.6, 11.8, 'P', 'a', 1)] if pb else [(10.6, 11.8, 'V', None, 0)]
    pa = [(4.0, 4.9, 'P', 'b', -1)]
    pc = [(4.0, 4.9, 'P', 'b', 1)]
    return [
        ('h', 0.0, 0.0, BX, TE, vf),
        ('h', BY, 0.0, BX, TE, vf),
        ('v', 0.0, 0.0, BY, TE, sorted(lado + acceso)),
        ('v', BX, 0.0, BY, TE, sorted(lado + [(10.6, 11.8, 'V', None, 0)])),
        ('h', 10.0, 0.0, BX, TM, pa + esp_x(pa)),
        ('h', 14.0, 0.0, BX, TM, pc + esp_x(pc)),
        ('v', 10.0, 0.0, 9.4, TM, []),
        ('v', 10.0, 14.6, BY, TM, []),
        ('h', 9.4, 9.6, 10.4, TI, []), ('v', 9.6, 9.4, 10.0, TI, []), ('v', 10.4, 9.4, 10.0, TI, []),
        ('h', 14.6, 9.6, 10.4, TI, []), ('v', 9.6, 14.0, 14.6, TI, []), ('v', 10.4, 14.0, 14.6, TI, []),
        ('h', 12.6, 8.6, 12.7, TM, []),
        ('v', 12.7, 10.0, 12.6, TM, []),
    ]


MUROS_A = [
    ('v', 5.6, 0.0, 6.2, TI, [(3.0, 3.85, 'P', 'b', 1)]),
    ('h', 4.0, 5.6, 10.0, TI, [(5.8, 7.2, 'H', None, 0), (7.55, 8.3, 'P', 'a', 1)]),
    ('v', 7.4, 4.0, 6.2, TI, []),
    ('h', 6.2, 5.6, 10.0, TI, []),
    ('h', 4.4, 0.0, 3.4, TI, []),
    ('v', 3.4, 4.4, 10.0, TI, [(6.75, 7.55, 'P', 'b', -1), (8.1, 9.7, 'H', None, 0)]),
    ('h', 7.8, 0.0, 3.4, TI, []),
    ('v', 5.6, 7.4, 10.0, TI, []),
    ('h', 7.4, 5.6, 10.0, TI, [(5.8, 6.5, 'P', 'a', 1), (7.6, 8.35, 'P', 'a', 1)]),
    ('v', 7.4, 7.4, 10.0, TI, []),
    ('v', 8.6, 6.2, 7.4, TI, [(6.3, 7.3, 'H', None, 0)]),
]

CUARTOS_A = [  # nombre, x0, y0, x1, y1, punto de texto, mostrar área
    ('Sala - comedor', 0, 0, 5.6, 4.4, (3.0, 0.55), True),
    ('Recámara principal', 5.6, 0, 10, 4.0, (7.2, 3.3), True),
    ('Baño principal', 7.4, 4.0, 10, 6.2, (8.45, 5.0), True),
    ('Vestidor', 5.6, 4.0, 7.4, 6.2, (6.5, 5.25), True),
    ('Recámara 2', 0, 4.4, 3.4, 7.8, (1.6, 6.75), True),
    ('Cocina', 0, 7.8, 3.4, 10, (1.7, 8.65), True),
    ('Vestíbulo', 3.4, 4.4, 5.6, 10, (4.5, 8.2), False),
    ('Pasillo', 5.6, 6.2, 8.6, 7.4, (7.1, 6.7), False),
    ('Blancos', 8.6, 6.2, 10, 7.4, (9.1, 7.05), False),
    ('½ Baño', 5.6, 7.4, 7.4, 10, (6.6, 8.5), True),
    ('Baño 2', 7.4, 7.4, 10, 10, (9.0, 8.75), True),
]


def tramos_muro(a, b, t, vanos):
    ext = t / 2
    res, ini = [], a - ext
    for (va, vb, *_r) in sorted(vanos):
        res.append((ini, va))
        ini = vb
    res.append((ini, b + ext))
    return [(u0, u1) for (u0, u1) in res if u1 - u0 > 1e-6]


def dibujar_muros(c, v, lista, col=NEGRO):
    for o, k, a, b, t, vanos in lista:
        for (u0, u1) in tramos_muro(a, b, t, vanos):
            if o == 'h':
                rect_m(c, v, u0, k - t / 2, u1, k + t / 2, fill=col, stroke=None)
            else:
                rect_m(c, v, k - t / 2, u0, k + t / 2, u1, fill=col, stroke=None)
        for (va, vb, tipo, bis, lado) in vanos:
            if tipo == 'V':
                if o == 'h':
                    rect_m(c, v, va, k - t / 2, vb, k + t / 2, stroke=col, w=0.12)
                    linea_m(c, v, [(va, k), (vb, k)], 0.12, col)
                else:
                    rect_m(c, v, k - t / 2, va, k + t / 2, vb, stroke=col, w=0.12)
                    linea_m(c, v, [(k, va), (k, vb)], 0.12, col)
            elif tipo == 'P':
                w = vb - va
                hx = va if bis == 'a' else vb
                R = w * v.k
                c.saveState(); lw(c, 0.25); c.setStrokeColor(col)
                if o == 'h':
                    cx, cy = v.p(hx, k)
                    hx2, hy2 = v.p(hx, k + lado * w)
                    st = {('a', 1): 0, ('a', -1): 270, ('b', 1): 90, ('b', -1): 180}[(bis, lado)]
                else:
                    cx, cy = v.p(k, hx)
                    hx2, hy2 = v.p(k + lado * w, hx)
                    st = {('a', 1): 0, ('a', -1): 90, ('b', 1): 270, ('b', -1): 180}[(bis, lado)]
                c.line(cx, cy, hx2, hy2)
                lw(c, 0.1)
                c.arc(cx - R, cy - R, cx + R, cy + R, st, 90)
                c.restoreState()


class Espejo:
    def __init__(self, c, v, apt):
        self.c, self.v, self.apt = c, v, apt

    def __enter__(self):
        c, v = self.c, self.v
        c.saveState()
        if self.apt in ('B', 'D'):
            px = v.p(BX / 2, 0)[0]
            c.translate(2 * px, 0); c.scale(-1, 1)
        if self.apt in ('C', 'D'):
            py = v.p(0, BY / 2)[1]
            c.translate(0, 2 * py); c.scale(1, -1)

    def __exit__(self, *a):
        self.c.restoreState()


def interior_A(c, v, modo):
    col = NEGRO if modo == 'arq' else GRIS_C
    colm = NEGRO if modo == 'arq' else GRIS
    dibujar_muros(c, v, MUROS_A, col)
    regadera(c, v, 9.0, 5.0, 10.0, 6.2, colm)          # baño principal
    mueble(c, v, 'WC', 10.0, 4.5, 90, colm)
    mueble(c, v, 'LAV', 8.0, 6.2, 180, colm)
    regadera(c, v, 7.4, 8.8, 8.6, 10.0, colm)          # baño 2
    mueble(c, v, 'WC', 9.1, 10.0, 180, colm)
    mueble(c, v, 'LAV', 10.0, 8.0, 90, colm)
    mueble(c, v, 'WC', 6.9, 10.0, 180, colm)           # medio baño
    mueble(c, v, 'LAV', 5.6, 9.2, -90, colm)
    rect_m(c, v, 0.0, 9.4, 3.4, 10.0, stroke=colm, w=0.12)   # cocina
    mueble(c, v, 'LVD', 0.7, 10.0, 180, colm)
    mueble(c, v, 'FRE', 1.75, 10.0, 180, colm)
    mueble(c, v, 'EST', 2.85, 10.0, 180, colm)
    px, py = v.p(9.75, 6.8)                             # calentador
    c.saveState(); lw(c, 0.12); c.setStrokeColor(colm); c.circle(px, py, 0.22 * v.k); c.restoreState()
    if modo == 'arq':
        mueble(c, v, 'CAMA', 10.0, 2.0, 90)
        closet(c, v, 5.7, 0.3, 6.3, 2.7)
        mueble(c, v, 'CAMA1', 1.7, 4.4, 0)
        closet(c, v, 0.1, 7.15, 2.3, 7.7)
        mueble(c, v, 'SOFA', 0.0, 1.8, -90)
        mueble(c, v, 'MESA', 3.4, 2.3, 0)
        closet(c, v, 5.7, 4.1, 6.1, 6.1)


def textos_deptos(c, v, lev, modo):
    for apt in APTS:
        for (nom, x0, y0, x1, y1, tp, area) in CUARTOS_A:
            px, py = v.p(*M(apt, *tp))
            if modo == 'arq':
                texto(c, px, py, nom, 1.45, 'Helvetica-Bold', 'c')
                if area:
                    texto(c, px, py - 1.8, '%.2f m²' % ((x1 - x0) * (y1 - y0)), 1.2, al='c')
            else:
                texto(c, px, py, nom, 1.3, al='c', col=GRIS)
        px, py = v.p(*M(apt, 9.75, 6.8))
        texto(c, px, py - 0.45, 'Cal.', 0.9, al='c', col=NEGRO if modo == 'arq' else GRIS)
        px, py = v.p(*M(apt, 3.0, 1.75))
        texto(c, px, py, 'DEPTO. %s' % depto_nombre(lev, apt), 2.2, 'Helvetica-Bold', 'c',
              NEGRO if modo == 'arq' else GRIS)
        if modo == 'arq':
            texto(c, px, py - 2.6, '100.00 m² · 2½ baños', 1.4, al='c')


def escalera(c, v, col=NEGRO):
    dx, dy = 2.0, 2.5
    for i in range(10):
        x = 6.6 + dx + i * 0.28
        linea_m(c, v, [(x, 7.6 + dy), (x, 8.8 + dy)], 0.1, col)
        linea_m(c, v, [(x, 8.9 + dy), (x, 10.0 + dy)], 0.1, col)
    rect_m(c, v, 6.6 + dx, 8.8 + dy, 9.12 + dx, 8.9 + dy, fill=col, stroke=None)
    linea_m(c, v, [(6.0 + dx, 8.2 + dy), (9.9 + dx, 8.2 + dy), (9.9 + dx, 9.45 + dy), (7.0 + dx, 9.45 + dy)],
            0.12, col)
    a = v.p(7.0 + dx, 9.45 + dy)
    c.saveState(); c.setFillColor(col); p = c.beginPath()
    p.moveTo(a[0], a[1]); p.lineTo(a[0] + 1.4, a[1] + 0.6); p.lineTo(a[0] + 1.4, a[1] - 0.6)
    p.close(); c.drawPath(p, fill=1, stroke=0); c.restoreState()
    px, py = v.p(5.95 + dx, 8.0 + dy)
    texto(c, px, py - 0.6, 'SUBE', 1.2, al='c', col=col)


def planta(c, v, lev, modo='arq'):
    col = NEGRO if modo == 'arq' else GRIS_C
    colm = NEGRO if modo == 'arq' else GRIS
    dibujar_muros(c, v, muros_globales(lev), col)
    for apt in APTS:
        with Espejo(c, v, apt):
            interior_A(c, v, modo)
    escalera(c, v, colm)
    textos_deptos(c, v, lev, modo)
    for (tx, ty, s) in ((3.6, 11.6, 'Vestíbulo'), (16.4, 11.6, 'Vestíbulo'), (10.0, 13.1, 'Pasillo común')):
        px, py = v.p(tx, ty)
        texto(c, px, py, s, 1.6, 'Helvetica-Bold' if modo == 'arq' else 'Helvetica', 'c', colm)
    px, py = v.p(3.6, 10.6)
    texto(c, px, py, 'N.P.T. ' + ('±0.00' if lev == 0 else '+3.00 / +6.00 / +9.00'), 1.3, al='c', col=colm)


def exterior_pb(c, v, modo='arq'):
    col = NEGRO if modo == 'arq' else GRIS
    x0, y0, x1, y1 = LOTE
    rect_m(c, v, x0, y0, x1, y1, stroke=GRIS, w=0.2, dash=(4, 1, 1, 1))
    linea_m(c, v, [(x0, y0), (x1, y0)], 0.35, col)
    px, py = v.p(10.0, y0 - 2.6)
    texto(c, px, py, 'ALINEAMIENTO  —  CALLE', 1.9, 'Helvetica-Bold', 'c', col)
    rect_m(c, v, CX0 - 0.2, CY0 - 0.2, CX1 + 0.2, CY1 + 0.2, fill=GRIS_MC if modo == 'arq' else AZUL_C,
           stroke=col, w=0.25)
    rect_m(c, v, CX0, CY0, CX1, CY1, fill=colors.white, stroke=col, w=0.15)
    rect_m(c, v, 8.0, -3.8, 8.6, -3.2, stroke=col, w=0.15)
    linea_m(c, v, [(8.0, -3.8), (8.6, -3.2)], 0.08, col)
    linea_m(c, v, [(8.0, -3.2), (8.6, -3.8)], 0.08, col)
    rect_m(c, v, 11.8, -3.0, 12.2, -2.6, stroke=col, w=0.1, dash=(1, 0.8))
    px, py = v.p(10.0, -2.2)
    texto(c, px, py, 'CISTERNA', 1.8, 'Helvetica-Bold', 'c', col)
    texto(c, px, py - 2.2, '5.00 x 3.00 m', 1.4, al='c', col=col)
    rect_m(c, v, *MAQ, stroke=col, w=0.25)
    px, py = v.p((MAQ[0] + MAQ[2]) / 2, -4.0)
    texto(c, px, py, 'CTO. MÁQ.', 1.4, 'Helvetica-Bold', 'c', col)
    linea_m(c, v, [(-1.25, y0 + 0.3), (-1.25, 11.2), (-0.3, 11.2)], 0.18, col)
    a = v.p(-0.3, 11.2)
    c.saveState(); c.setFillColor(col); p = c.beginPath()
    p.moveTo(a[0], a[1]); p.lineTo(a[0] - 1.4, a[1] + 0.6); p.lineTo(a[0] - 1.4, a[1] - 0.6); p.close()
    c.drawPath(p, fill=1, stroke=0); c.restoreState()
    px, py = v.p(-1.25, 4.0)
    texto(c, px - 0.8, py, 'ACCESO PEATONAL', 1.6, 'Helvetica-Bold', 'c', col, rot=90)
    px, py = v.p(21.25, 12.0)
    texto(c, px + 0.6, py, 'ANDADOR / JARDÍN', 1.4, al='c', col=col, rot=90)
    px, py = v.p(10.0, 25.0)
    texto(c, px, py, 'PATIO POSTERIOR', 1.5, al='c', col=col)


def cotas(c, v, pb):
    yb = LOTE[1] if pb else 0.0
    xs = [0, 5.6, 10.0, 14.4, 20.0]
    for a, b in zip(xs, xs[1:]):
        cota_h(c, v, a, b, yb, -6)
    if pb:
        cota_h(c, v, LOTE[0], 0, yb, -6)
        cota_h(c, v, 20.0, LOTE[2], yb, -6)
        cota_h(c, v, LOTE[0], LOTE[2], yb, -11, '%.2f' % (LOTE[2] - LOTE[0]))
    else:
        cota_h(c, v, 0, BX, yb, -11, '%.2f' % BX)
    xr = LOTE[2] if pb else BX
    ys = [0, 4.0, 6.2, 7.4, 10.0, 14.0, 16.6, 17.8, 20.0, 24.0]
    for a, b in zip(ys, ys[1:]):
        cota_v(c, v, a, b, xr, 5)
    if pb:
        cota_v(c, v, LOTE[1], 0, xr, 5)
        cota_v(c, v, BY, LOTE[3], xr, 5)
        cota_v(c, v, LOTE[1], LOTE[3], xr, 10, '%.2f' % (LOTE[3] - LOTE[1]))
    else:
        cota_v(c, v, 0, BY, xr, 10, '%.2f' % BY)


# ----------------------------------------------------------------------
#  MARCO
# ----------------------------------------------------------------------
TOTAL = 5


def marco(c, clave, nombre, escala, num):
    lw(c, 0.7); c.rect(10, 10, PW - 20, PH - 20)
    lw(c, 0.2); c.rect(12, 12, PW - 24, PH - 24)
    x0 = PW - 107
    lw(c, 0.5); c.line(x0, 12, x0, PH - 12)
    xm = x0 + 4
    y = PH - 22
    texto(c, xm, y, 'PROYECTO TIPO', 4.2, 'Helvetica-Bold'); y -= 6
    texto(c, xm, y, 'Edificio habitacional de 4 niveles', 3.0, 'Helvetica-Bold'); y -= 4.4
    texto(c, xm, y, '16 departamentos (4 por nivel)', 2.5); y -= 3.6
    texto(c, xm, y, '2 recámaras · 2½ baños por departamento', 2.5); y -= 3.6
    texto(c, xm, y, 'Agua potable: cisterna + equipo de bombeo', 2.5); y -= 5
    lw(c, 0.25); c.line(x0, y, PW - 12, y); y -= 5
    texto(c, xm, y, 'DATOS DEL PROYECTO', 2.6, 'Helvetica-Bold'); y -= 4
    y = parrafo(c, xm, y, [
        'Terreno: 25.00 x 31.00 m',
        'Desplante: 20.00 x 24.00 m',
        'Niveles: planta baja + 3 niveles = 4 pisos',
        'Departamentos: 4 por nivel = 16 en total',
        'Depto. tipo: 10.00 x 10.00 m = 100.00 m²',
        '  sala-comedor, cocina con lavadora,',
        '  recámara principal con vestidor y baño,',
        '  recámara 2, baño 2 y medio baño',
        '  = 2 baños completos + 1 medio = 2½ baños',
        'Entrepiso: 3.00 m · altura a pretil 12.90 m',
    ], 2.1) - 2
    lw(c, 0.25); c.line(x0, y, PW - 12, y); y -= 5
    texto(c, xm, y, 'NOTAS GENERALES', 2.6, 'Helvetica-Bold'); y -= 4
    parrafo(c, xm, y, [
        '1. Cotas y niveles en metros.',
        '2. N.P.T. = nivel de piso terminado;',
        '    N.T.N. = nivel de terreno natural (±0.00).',
        '3. Numeración: 101-104 en P.B., 201-204 en N1,',
        '    301-304 en N2 y 401-404 en N3.',
        '4. Baños sin ventana con extractor mecánico.',
        '5. Tubería de agua: cobre tipo M o PP-R.',
        '6. Proyecto tipo de referencia; adecuar al',
        '    reglamento local y al terreno real.',
    ], 2.0)
    yb = 92
    lw(c, 0.25); c.line(x0, yb, PW - 12, yb)
    texto(c, xm, yb - 5, 'CONTENIDO DE LA LÁMINA', 2.3, 'Helvetica-Bold')
    yy = yb - 10
    for s in nombre:
        texto(c, xm, yy, s, 3.0, 'Helvetica-Bold'); yy -= 4.4
    c.line(x0, 52, PW - 12, 52)
    texto(c, xm, 47, 'ESCALA', 2.0, col=GRIS)
    texto(c, xm, 42, escala, 3.0, 'Helvetica-Bold')
    texto(c, xm + 46, 47, 'ACOTACIONES', 2.0, col=GRIS)
    texto(c, xm + 46, 42, 'metros', 3.0, 'Helvetica-Bold')
    c.line(x0, 37, PW - 12, 37)
    texto(c, xm, 32, 'FECHA', 2.0, col=GRIS)
    texto(c, xm, 27.5, FECHA, 2.8, 'Helvetica-Bold')
    texto(c, xm + 46, 32, 'REVISÓ / D.R.O.', 2.0, col=GRIS)
    c.line(xm + 46, 22, PW - 16, 22)
    texto(c, xm, 15.5, 'Lámina %d de %d' % (num, TOTAL), 2.4)
    texto(c, PW - 16, 15.5, clave, 7.5, 'Helvetica-Bold', 'r')


def tabla_simple(c, x, y, cols, filas, t=1.75, h=3.3, negritas=()):
    ancho = sum(w for _, w, _ in cols)
    c.saveState(); c.setFillColor(GRIS_MC); c.rect(x, y - 1.0, ancho, h, fill=1, stroke=0); c.restoreState()
    for i, fila in enumerate([[tt for tt, _, _ in cols]] + filas):
        xx = x
        bold = i == 0 or (i - 1) in negritas
        for (tt, w, al), val in zip(cols, fila):
            px = xx + (w / 2 if al == 'c' else (w - 0.8 if al == 'r' else 0.8))
            texto(c, px, y, str(val), t, 'Helvetica-Bold' if bold else 'Helvetica', al)
            xx += w
        c.saveState(); lw(c, 0.08); c.setStrokeColor(GRIS_C)
        c.line(x, y - 1.0, x + ancho, y - 1.0); c.restoreState()
        y -= h
    c.saveState(); lw(c, 0.15); c.rect(x, y + h - 1.0, ancho, (len(filas) + 1) * h, fill=0); c.restoreState()
    return y


# ----------------------------------------------------------------------
#  A-01  PLANTAS ARQUITECTÓNICAS
# ----------------------------------------------------------------------
V_PB = (42, 102, 125)
V_TIPO = (298, 132, 125)


def lamina_A01(c):
    marco(c, 'A-01', ['Plantas arquitectónicas', 'Planta baja', 'Planta tipo (N1 a N3)'], '1:125', 1)
    v1 = Vista(*V_PB)
    exterior_pb(c, v1)
    planta(c, v1, 0)
    cotas(c, v1, True)
    titulo_dibujo(c, 28, 26, 'PLANTA BAJA  ·  Deptos. 101 a 104', 'Esc. 1:125   N.P.T. ±0.00')
    v2 = Vista(*V_TIPO)
    planta(c, v2, 1)
    cotas(c, v2, False)
    titulo_dibujo(c, 280, 113, 'PLANTA TIPO  ·  Niveles 1, 2 y 3',
                  'Esc. 1:125   Deptos. 201-204, 301-304 y 401-404')
    norte(c, 270, 380)
    for vv, y0, y1 in ((v1, -5.8, 26.8), (v2, -1.2, 25.2)):
        linea_m(c, vv, [(8.0, y0), (8.0, y1)], 0.25, NEGRO, dash=(6, 1.5, 1, 1.5))
        for yy in (y0, y1):
            px, py = vv.p(8.0, yy)
            texto(c, px + 1.2, py + (0.8 if yy > 5 else -2.6), "A'" if yy > 5 else 'A', 2.6, 'Helvetica-Bold')
    texto(c, 280, 96, 'CUADRO DE DEPARTAMENTOS', 2.4, 'Helvetica-Bold')
    filas = [[NIVELES[lev], ', '.join(depto_nombre(lev, a) for a in APTS), 4, '4 x 2½ = 10'] for lev in range(4)]
    filas.append(['Total', '16 departamentos', 16, '40 baños'])
    tabla_simple(c, 280, 91, [('Nivel', 20, 'l'), ('Departamentos', 36, 'l'), ('Deptos.', 13, 'c'),
                              ('Baños', 24, 'c')], filas, negritas=(4,))
    texto(c, 382, 96, 'DEPARTAMENTO TIPO (100.00 m²)', 2.4, 'Helvetica-Bold')
    filas = [[nom, '%.2f' % ((x1 - x0) * (y1 - y0))] for (nom, x0, y0, x1, y1, tp, ar) in CUARTOS_A]
    filas.append(['Total (a ejes)', '100.00'])
    tabla_simple(c, 382, 91, [('Local', 34, 'l'), ('m²', 16, 'r')], filas, t=1.6, h=2.9,
                 negritas=(len(filas) - 1,))


# ----------------------------------------------------------------------
#  A-02  FACHADA Y CORTE
# ----------------------------------------------------------------------
def lamina_A02(c):
    marco(c, 'A-02', ['Fachada principal', "Corte A-A'"], '1:125', 2)
    v = Vista(62, 262, 125)
    linea_m(c, v, [(LOTE[0], 0), (LOTE[2], 0)], 0.5)
    for i in range(26):
        x = LOTE[0] + 0.2 + i * 0.95
        linea_m(c, v, [(x, 0), (x - 0.4, -0.4)], 0.08)
    rect_m(c, v, 0, 0, BX, 12.9, stroke=NEGRO, w=0.4)
    rect_m(c, v, 7.3, 12.9, 12.7, 14.7, stroke=GRIS, w=0.3)
    rect_m(c, v, 0, 12.9, BX, 13.05, fill=GRIS_C, stroke=NEGRO, w=0.15)
    for i in range(1, 5):
        rect_m(c, v, 0, i * 3.0 - 0.2, BX, i * 3.0, fill=GRIS_MC, stroke=NEGRO, w=0.12)
    rect_m(c, v, 9.9, 0, 10.1, 12.9, fill=GRIS_MC, stroke=NEGRO, w=0.1)
    for i in range(4):
        z = i * 3.0
        for (a, b, s) in ((0.8, 4.6, 0.9), (6.6, 9.0, 1.0), (BX - 4.6, BX - 0.8, 0.9), (BX - 9.0, BX - 6.6, 1.0)):
            rect_m(c, v, a, z + s, b, z + 2.4, fill=AZUL_C, stroke=NEGRO, w=0.25)
            n = max(2, int(round((b - a) / 1.1)))
            for k in range(1, n):
                xx = a + k * (b - a) / n
                linea_m(c, v, [(xx, z + s), (xx, z + 2.4)], 0.12)
            linea_m(c, v, [(a - 0.05, z + s), (b + 0.05, z + s)], 0.35)
        for apt, xm in (('A', 2.7), ('B', BX - 2.7)):
            px, py = v.p(xm, z + 2.6)
            texto(c, px, py, 'Depto. %s' % depto_nombre(i, apt), 1.3, al='c', col=GRIS)
    rect_m(c, v, MAQ[0], 0, MAQ[2], 2.2, fill=GRIS_MC, stroke=NEGRO, w=0.3)
    rect_m(c, v, MAQ[0] + 0.5, 0, MAQ[0] + 1.3, 2.0, stroke=NEGRO, w=0.15)
    rect_m(c, v, CX0 - 0.2, C_FONDO - 0.2, CX1 + 0.2, 0.15, stroke=GRIS, w=0.2, dash=(2, 1))
    px, py = v.p(10.0, -1.7)
    texto(c, px, py, 'Cisterna (oculta)', 1.5, al='c', col=GRIS)
    for z, s in ((0, '±0.00 P.B.'), (3, '+3.00 N1'), (6, '+6.00 N2'), (9, '+9.00 N3'),
                 (12, '+12.00 Azotea'), (12.9, '+12.90 Pretil'), (14.7, '+14.70 Caseta')):
        px, py = v.p(LOTE[2], z)
        nivel_marca(c, px + 2, py, s, 1.6)
    for i in range(4):
        cota_v(c, v, i * 3.0, i * 3.0 + 3.0, LOTE[0], -4)
    cota_v(c, v, 12, 12.9, LOTE[0], -4)
    cota_v(c, v, 0, 12.9, LOTE[0], -9, '12.90')
    for a, b in ((0, 10), (10, 20)):
        cota_h(c, v, a, b, C_FONDO - 0.2, -4)
    cota_h(c, v, 0, 20, C_FONDO - 0.2, -9, '20.00')
    titulo_dibujo(c, 300, 300, 'FACHADA PRINCIPAL (SUR)', 'Esc. 1:125')

    # ---------------- corte A-A' por x = 8.00 ----------------
    v = Vista(80, 88, 125)
    Y0, Y1 = LOTE[1], LOTE[3]
    linea_m(c, v, [(Y0, 0), (CY0 - 0.2, 0)], 0.5)
    linea_m(c, v, [(CY1 + 0.2, 0), (Y1, 0)], 0.5)
    for i in range(33):
        y = Y0 + 0.3 + i * 0.95
        if CY0 - 0.4 < y < CY1 + 0.6:
            continue
        linea_m(c, v, [(y, 0), (y - 0.4, -0.4)], 0.08)
    rect_m(c, v, 0, -0.1, BY, 0.0, fill=GRIS, stroke=NEGRO, w=0.1)
    for i in range(1, 5):
        rect_m(c, v, -0.125, i * 3.0 - 0.2, BY + 0.125, i * 3.0, fill=GRIS, stroke=NEGRO, w=0.1)
    rect_m(c, v, -0.125, 12.0, 0.125, 12.9, fill=GRIS, stroke=NEGRO, w=0.1)
    rect_m(c, v, BY - 0.125, 12.0, BY + 0.125, 12.9, fill=GRIS, stroke=NEGRO, w=0.1)
    rect_m(c, v, 10.0, 12.0, 12.6, 14.7, stroke=NEGRO, w=0.25)
    rect_m(c, v, 10.0, 14.5, 12.6, 14.7, fill=GRIS, stroke=None)
    XC = 8.0
    lista = list(muros_globales(1))
    for apt in APTS:
        for (o, k, a, b, t, vanos) in MUROS_A:
            if o != 'h':
                continue
            x0, y0 = M(apt, a, k); x1, _ = M(apt, b, k)
            vv = []
            for (va, vb, tp, bi, la) in vanos:
                p0, _ = M(apt, va, k); p1, _ = M(apt, vb, k)
                vv.append((min(p0, p1), max(p0, p1), tp, bi, la))
            lista.append(('h', y0, min(x0, x1), max(x0, x1), t, vv))
    for lev in range(4):
        z0 = lev * 3.0
        for (o, k, a, b, t, vanos) in lista:
            if o != 'h' or not (a - t / 2 <= XC <= b + t / 2):
                continue
            tipo = None
            for (va, vb, tp, bi, la) in vanos:
                if va <= XC <= vb:
                    tipo = tp
            segs = {None: [(z0, z0 + 2.8)], 'V': [(z0, z0 + 1.0), (z0 + 2.4, z0 + 2.8)],
                    'P': [(z0 + 2.1, z0 + 2.8)], 'H': [(z0 + 2.1, z0 + 2.8)]}[tipo]
            for (za, zb) in segs:
                rect_m(c, v, k - t / 2, za, k + t / 2, zb, fill=NEGRO, stroke=None)
            if tipo == 'V':
                rect_m(c, v, k - t / 2, z0 + 1.0, k + t / 2, z0 + 2.4, stroke=NEGRO, w=0.1)
        for (ym, s) in ((2.0, 'Rec. ppal.'), (5.1, 'Baño'), (6.8, 'Pas.'), (8.7, 'Baño 2'),
                        (12.0, 'Vestíbulo'), (15.3, 'Baño 2'), (17.2, 'Pas.'), (18.9, 'Baño'),
                        (22.0, 'Rec. ppal.')):
            px, py = v.p(ym, z0 + 1.2)
            texto(c, px, py, s, 1.3, al='c')
        for (ym, apt) in ((2.0, 'A'), (22.0, 'C')):
            px, py = v.p(ym, z0 + 0.5)
            texto(c, px, py, depto_nombre(lev, apt), 1.2, al='c', col=GRIS)
        linea_m(c, v, [(0.15, z0 + 2.7), (BY - 0.15, z0 + 2.7)], 0.07, GRIS, dash=(1.5, 1))
    for yy in (0.0, 4.0, 7.4, 10.0, 14.0, 16.6, 20.0, BY):
        rect_m(c, v, yy - 0.45, -0.9, yy + 0.45, -0.6, stroke=GRIS, w=0.15, dash=(1.5, 1))
        rect_m(c, v, yy - 0.1, -0.6, yy + 0.1, -0.1, stroke=GRIS, w=0.15, dash=(1.5, 1))
    rect_m(c, v, CY0 - 0.2, C_FONDO - 0.2, CY1 + 0.2, 0.15, fill=GRIS, stroke=NEGRO, w=0.15)
    rect_m(c, v, CY0, C_FONDO, CY1, 0.0, fill=colors.white, stroke=NEGRO, w=0.1)
    rect_m(c, v, CY0, C_FONDO, CY1, C_AGUA, fill=AZUL_C, stroke=None)
    linea_m(c, v, [(CY0, C_AGUA), (CY1, C_AGUA)], 0.2, AZUL)
    px, py = v.p((CY0 + CY1) / 2, -1.7)
    texto(c, px, py, 'CISTERNA', 1.6, 'Helvetica-Bold', 'c')
    linea_m(c, v, [(CY1 + 0.2, -0.3), (RIS_R[1], -0.3), (RIS_R[1], 11.6)], 0.3, AZUL, dash=(3, 1.2))
    linea_m(c, v, [(RIS_F[1], -0.3), (RIS_F[1], 11.6)], 0.3, AZUL, dash=(3, 1.2))
    for (yy, s) in ((RIS_F[1], 'Montante 1'), (RIS_R[1], 'Montante 2')):
        px, py = v.p(yy - 0.15, 4.4)
        texto(c, px, py, s, 1.3, col=AZUL, rot=90)
    for z, s in ((0, '±0.00'), (3, '+3.00'), (6, '+6.00'), (9, '+9.00'), (12, '+12.00'),
                 (12.9, '+12.90'), (14.7, '+14.70')):
        px, py = v.p(Y1, z)
        nivel_marca(c, px + 2, py, s, 1.6)
    for z, s in ((C_AGUA, 'N.A.M. %.2f' % C_AGUA), (C_FONDO, 'Fondo %.2f' % C_FONDO)):
        px, py = v.p(CY0 - 0.3, z)
        nivel_marca(c, px, py, s, 1.4, izq=True)
    for i in range(4):
        cota_v(c, v, i * 3.0, i * 3.0 + 3.0, BY, 4)
    cota_v(c, v, 0, 12.9, BY, 9, '12.90')
    for a, b in ((Y0, 0), (0, 10), (10, 14), (14, 24), (24, Y1)):
        cota_h(c, v, a, b, C_FONDO - 0.2, -4)
    px, py = v.p(Y0 + 0.4, 1.0)
    texto(c, px, py, 'Calle', 1.5)
    titulo_dibujo(c, 345, 120, "CORTE A-A'", 'Esc. 1:125')
    texto(c, 345, 109, 'Por el eje x = 8.00: deptos. A y C, vestíbulo y cisterna', 1.9)


# ----------------------------------------------------------------------
#  RED DE AGUA (coordenadas del depto A)
# ----------------------------------------------------------------------
A0 = (9.45, 9.7)
AF_PLAFON = [
    [(9.45, 9.7), (9.1, 9.7), (8.0, 9.7), (6.9, 9.7), (5.85, 9.7), (1.75, 9.7), (0.7, 9.7)],
    [(5.85, 9.7), (5.85, 9.2)],
    [(9.45, 9.7), (9.45, 8.0), (9.75, 8.0)],
    [(9.45, 8.0), (9.45, 6.8), (9.75, 6.8)],
    [(9.45, 6.8), (9.45, 4.5), (9.75, 4.5)],
    [(9.45, 5.6), (9.75, 5.6)],
    [(9.45, 5.95), (8.0, 5.95)],
]
AF_BAJADAS = [(9.1, 9.7, 0.25, 'W.C.'), (8.0, 9.7, 1.10, 'Reg.'), (6.9, 9.7, 0.25, 'W.C.'),
              (5.85, 9.2, 0.55, 'Lav.'), (1.75, 9.7, 0.55, 'Freg.'), (0.7, 9.7, 1.00, 'Lavad.'),
              (9.75, 8.0, 0.55, 'Lav.'), (9.75, 6.8, 1.50, 'Cal.'), (9.75, 5.6, 1.10, 'Reg.'),
              (9.75, 4.5, 0.25, 'W.C.'), (8.0, 5.95, 0.55, 'Lav.')]
AC_PLAFON = [
    [(9.6, 6.65), (9.25, 6.65), (9.25, 8.2), (9.75, 8.2)],
    [(9.25, 8.2), (8.2, 8.2), (8.2, 9.55)],
    [(8.2, 8.2), (6.1, 8.2), (6.1, 9.0), (5.85, 9.0)],
    [(6.1, 8.2), (5.2, 8.2), (5.2, 9.5), (1.95, 9.5)],
    [(9.25, 6.65), (9.25, 5.4), (9.75, 5.4)],
    [(9.25, 6.1), (8.2, 6.1)],
]
AC_BAJADAS = [(9.75, 8.2, 0.55), (8.2, 9.55, 1.10), (5.85, 9.0, 0.55), (1.95, 9.5, 0.55),
              (9.75, 5.4, 1.10), (8.2, 6.1, 0.55)]
DIAM_A = [((9.45, 9.7), (8.0, 9.7), 'Ø19'), ((6.9, 9.7), (1.75, 9.7), 'Ø19'),
          ((9.45, 9.7), (9.45, 8.0), 'Ø19'), ((9.45, 6.8), (9.45, 5.6), 'Ø19'),
          ((9.45, 5.95), (8.0, 5.95), 'Ø13')]
DIAM_MONT = ['Ø50', 'Ø38', 'Ø38', 'Ø32']


def red_planta(c, v, rotular=True):
    for apt in APTS:
        for pl in AF_PLAFON:
            linea_m(c, v, [M(apt, *p) for p in pl], 0.4, AZUL)
        rx, ry = RIS_F if apt in 'AB' else RIS_R
        linea_m(c, v, [(rx, ry), M(apt, *A0)], 0.4, AZUL)
        for (x, y, z, s) in AF_BAJADAS:
            px, py = v.p(*M(apt, x, y))
            c.saveState(); c.setFillColor(AZUL); c.circle(px, py, 0.45, fill=1, stroke=0); c.restoreState()
        if rotular:
            for (a, b, s) in DIAM_A[:2]:
                pa, pb = v.p(*M(apt, *a)), v.p(*M(apt, *b))
                texto(c, (pa[0] + pb[0]) / 2, pa[1] + (0.6 if apt in 'AB' else -2.0), s, 1.2,
                      'Helvetica-Bold', 'c', AZUL)
    for (rx, ry) in (RIS_F, RIS_R):
        px, py = v.p(rx, ry)
        c.saveState(); lw(c, 0.3); c.setStrokeColor(AZUL); c.setFillColor(colors.white)
        c.circle(px, py, 1.0, fill=1); c.setFillColor(AZUL); c.circle(px, py, 0.4, fill=1)
        c.restoreState()


def leyenda(c, x, y):
    texto(c, x, y, 'SIMBOLOGÍA', 2.6, 'Helvetica-Bold'); y -= 5
    items = [('lin', AZUL, None, 'Agua fría (AF) por plafón'),
             ('lin', AZUL, (3, 1), 'AF enterrada (bajo piso)'),
             ('lin', ROJO, (2, 1), 'Agua caliente (AC)'),
             ('lin', VERDE, None, 'Toma municipal / llenado de cisterna'),
             ('pto', AZUL, None, 'Salida a mueble'),
             ('sub', AZUL, None, 'Montante (subida de agua fría)'),
             ('med', AZUL, None, 'Llave de paso + medidor por depto.'),
             ('lin', MAGENTA, None, 'Ruta crítica al punto más alejado y alto')]
    for tipo, col, dash, s in items:
        c.saveState(); c.setStrokeColor(col); c.setFillColor(col); lw(c, 0.5)
        if tipo == 'lin':
            if dash:
                c.setDash(list(dash), 0)
            c.line(x, y + 0.8, x + 10, y + 0.8)
        elif tipo == 'pto':
            c.circle(x + 5, y + 0.8, 0.6, fill=1, stroke=0)
        elif tipo == 'sub':
            lw(c, 0.3); c.circle(x + 5, y + 0.8, 1.2); c.circle(x + 5, y + 0.8, 0.45, fill=1)
        elif tipo == 'med':
            lw(c, 0.2); c.setFillColor(colors.white); c.circle(x + 5, y + 0.8, 1.0, fill=1)
        c.restoreState()
        if col is MAGENTA:
            c.saveState(); lw(c, 1.0); c.setStrokeColor(MAGENTA); c.line(x, y + 0.8, x + 10, y + 0.8)
            c.restoreState()
        texto(c, x + 13, y, s, 2.0)
        y -= 4.2
    return y


MUEBLES_DEPTO = [  # elemento, ubicación, cantidad, AF, AC
    ('Inodoro (W.C. de tanque)', '2 baños + ½ baño', 3, 'Sí', '—'),
    ('Lavabo', '2 baños + ½ baño', 3, 'Sí', 'Sí'),
    ('Regadera', 'Baño ppal. y baño 2', 2, 'Sí', 'Sí'),
    ('Fregadero', 'Cocina', 1, 'Sí', 'Sí'),
    ('Lavadora', 'Cocina', 1, 'Sí', '—'),
    ('Calentador eléctrico de paso', 'Blancos', 1, 'Entrada', 'Salida'),
]


def cuadro_muebles(c, x, y):
    texto(c, x, y, 'CUADRO DE MUEBLES Y EQUIPOS QUE USAN AGUA', 2.4, 'Helvetica-Bold')
    y -= 5
    texto(c, x, y, 'Por departamento (los 16 son iguales)', 1.9, 'Helvetica-Bold')
    filas = [list(m) for m in MUEBLES_DEPTO]
    filas.append(['Total por departamento', '', 11, '11 salidas', '6 salidas'])
    tabla_simple(c, x, y - 4, [('Elemento', 34, 'l'), ('Ubicación', 26, 'l'), ('Cant.', 8, 'c'),
                               ('Agua fría', 13, 'c'), ('Agua cal.', 13, 'c')], filas,
                 negritas=(len(filas) - 1,))
    x2 = x + 98
    texto(c, x2, y, 'Por piso (4 departamentos por piso)', 1.9, 'Helvetica-Bold')
    filas = []
    for lev in range(4):
        filas.append([NIVELES[lev], '%s-%s' % (depto_nombre(lev, 'A'), depto_nombre(lev, 'D')),
                      12, 12, 8, 4, 4, 4, 44])
    filas.append(['Total edificio', '16', 48, 48, 32, 16, 16, 16, 176])
    tabla_simple(c, x2, y - 4, [('Piso', 15, 'l'), ('Deptos.', 12, 'c'), ('W.C.', 8, 'c'),
                                ('Lav.', 8, 'c'), ('Reg.', 8, 'c'), ('Freg.', 8, 'c'),
                                ('Lavad.', 9, 'c'), ('Cal.', 7, 'c'), ('Total', 9, 'c')], filas,
                 negritas=(len(filas) - 1,))
    texto(c, x2, y - 28.5, 'Sin tina: los baños completos llevan regadera.', 1.5, col=GRIS)
    texto(c, x2, y - 31.0, 'Además: cisterna, 2 bombas, tanque hidroneumático y toma.', 1.5, col=GRIS)


def lamina_IH01(c):
    marco(c, 'IH-01', ['Instalación hidráulica', 'Agua potable en planta', 'P.B. y planta tipo'], '1:125', 3)
    v1 = Vista(*V_PB)
    exterior_pb(c, v1, 'hid')
    planta(c, v1, 0, 'hid')
    red_planta(c, v1)
    linea_m(c, v1, [(14.3, -2.0), (14.3, -0.7), (RIS_F[0], -0.7), (RIS_F[0], RIS_R[1])], 0.55, AZUL, dash=(3, 1))
    linea_m(c, v1, [SUCC, (13.5, SUCC[1])], 0.4, AZUL)
    for yy, nb in ((-3.4, 'B-1'), (-2.4, 'B-2')):
        px, py = v1.p(13.9, yy)
        c.saveState(); lw(c, 0.25); c.setStrokeColor(AZUL); c.circle(px, py, 2.2); c.restoreState()
        texto(c, px, py - 0.5, nb, 1.2, 'Helvetica-Bold', 'c', AZUL)
    linea_m(c, v1, [(13.5, -3.4), (13.5, -2.4)], 0.35, AZUL)
    linea_m(c, v1, [(14.3, -3.4), (14.3, -2.0)], 0.35, AZUL)
    px, py = v1.p(15.0, -1.6)
    c.saveState(); lw(c, 0.25); c.setStrokeColor(AZUL); c.circle(px, py, 1.4); c.restoreState()
    texto(c, px, py - 0.5, 'T', 1.2, 'Helvetica-Bold', 'c', AZUL)
    linea_m(c, v1, [(TOMA_X, LOTE[1]), (TOMA_X, -4.6), (12.1, -4.6), (12.1, -3.9)], 0.4, VERDE)
    px, py = v1.p(TOMA_X, LOTE[1])
    c.saveState(); lw(c, 0.25); c.setStrokeColor(VERDE); c.rect(px - 1.4, py - 0.9, 2.8, 1.8); c.restoreState()
    texto(c, px + 2.0, py - 3.2, 'Toma municipal + medidor', 1.4, 'Helvetica-Bold', col=VERDE)
    px, py = v1.p(RIS_F[0], 3.0)
    texto(c, px - 0.6, py, 'Línea enterrada Ø64', 1.3, 'Helvetica-Bold', 'c', AZUL, rot=90)
    linea_m(c, v1, [(14.3, -2.0), (14.3, -0.7), (RIS_R[0], -0.7), RIS_R], 1.0, MAGENTA)
    linea_m(c, v1, [SUCC, (13.5, SUCC[1]), (13.5, -3.4), (14.3, -3.4), (14.3, -2.0)], 1.0, MAGENTA)
    px, py = v1.p(RIS_R[0] + 0.3, 6.3)
    texto(c, px + 0.6, py, 'Ruta crítica a M-2', 1.4, 'Helvetica-Bold', 'c', MAGENTA, rot=90)
    cotas(c, v1, True)
    titulo_dibujo(c, 28, 26, 'INST. HIDRÁULICA  ·  PLANTA BAJA',
                  'Esc. 1:125   Cisterna, equipo de bombeo, línea a montantes y deptos. 101-104')
    v2 = Vista(*V_TIPO)
    planta(c, v2, 1, 'hid')
    red_planta(c, v2)
    for (rx, ry), s in ((RIS_F, 'M-1'), (RIS_R, 'M-2')):
        px, py = v2.p(rx, ry)
        texto(c, px + 1.6, py + (1.2 if ry > 12 else -2.4), s, 1.4, 'Helvetica-Bold', 'l', AZUL)
    ax, ay = M(CRIT_APT, *A0)
    fx, fy = M(CRIT_APT, CRIT_FIX[0], CRIT_FIX[1])
    linea_m(c, v2, [RIS_R, (ax, ay), (fx, fy)], 1.0, MAGENTA)
    px, py = v2.p(fx, fy)
    c.saveState(); lw(c, 0.35); c.setStrokeColor(MAGENTA); c.setFillColor(colors.white)
    c.circle(px, py, 1.5, fill=1); c.setFillColor(MAGENTA); c.circle(px, py, 0.6, fill=1); c.restoreState()
    x0p = v2.p(0, 0)[0] - 1.5
    c.saveState(); lw(c, 0.12); c.setStrokeColor(MAGENTA); c.line(px - 1.5, py, x0p, py); c.restoreState()
    texto(c, x0p - 0.5, py + 0.8, 'PUNTO CRÍTICO (N3)', 1.5, 'Helvetica-Bold', 'r', MAGENTA)
    texto(c, x0p - 0.5, py - 1.6, 'Lavadora Depto. 403', 1.4, al='r', col=MAGENTA)
    cotas(c, v2, False)
    titulo_dibujo(c, 280, 113, 'INST. HIDRÁULICA  ·  PLANTA TIPO',
                  'Esc. 1:125   Niveles 1, 2 y 3 (red idéntica en los tres niveles)')
    leyenda(c, 380, 392)
    cuadro_muebles(c, 280, 97)
    parrafo(c, 280, 58, [
        '**Notas',
        '1. M-1 alimenta los deptos. A y B (x01, x02); M-2 los deptos. C y D (x03, x04).',
        '2. Cada depto. tiene en el ducto su llave de paso y medidor; la red corre por plafón',
        '    y baja a cada mueble ahogada en muro. Bajadas a muebles Ø13.',
        '3. Salidas sobre N.P.T.: W.C. 0.25 · lavabo y fregadero 0.55 · lavadora 1.00 ·',
        '    mezcladora de regadera 1.10 · calentador 1.50.',
        '4. Agua caliente con calentador eléctrico de paso en blancos (ver IH-03).',
        '5. Diámetros en mm: 13 = 1/2"  19 = 3/4"  25 = 1"  32 = 1 1/4"  38 = 1 1/2"  50 = 2"  64 = 2 1/2"',
    ], 1.85)


# ----------------------------------------------------------------------
#  ISOMÉTRICOS
# ----------------------------------------------------------------------
def ruta_critica():
    """Puntos (x, y, z, nivel) de la ruta crítica, desde la succión en la cisterna
    hasta la salida más alejada y alta. Devuelve también la longitud por tramos."""
    sx, sy = SUCC
    ax, ay = M(CRIT_APT, *A0)
    fx, fy = M(CRIT_APT, CRIT_FIX[0], CRIT_FIX[1])
    rx, ry = RIS_R
    equipo = [(sx, sy, C_FONDO - 0.15, 0), (sx, sy, 0.3, 0), (13.5, sy, 0.3, 0), (13.5, -3.4, 0.3, 0),
              (14.3, -3.4, 0.3, 0), (14.3, -2.0, 0.3, 0)]
    linea = [(14.3, -0.7, 0.3, 0), (14.3, -0.7, -0.3, 0), (rx, -0.7, -0.3, 0), (rx, ry, -0.3, 0)]
    montante = [(rx, ry, ZP, lev) for lev in range(4)]
    depto = [(ax, ay, ZP, CRIT_LEV), (8.0, ay, ZP, CRIT_LEV)]
    # recorrido interno: A0 -> W.C. -> regadera -> medio baño -> cocina -> lavadora
    depto += [(fx, fy, ZP, CRIT_LEV), (fx, fy, CRIT_FIX[2], CRIT_LEV)]
    return equipo, linea, montante, depto


def _long(pts):
    import math
    t = [(p[0], p[1], p[3] * 3.0 + p[2]) for p in pts]
    return sum(math.dist(a, b) for a, b in zip(t, t[1:]))


def datos_ruta():
    eq, li, mo, de = ruta_critica()
    l_eq = _long(eq)
    l_li = _long([eq[-1]] + li)
    l_mo = _long([li[-1]] + mo)
    l_de = _long([mo[-1]] + de)
    return dict(equipo=l_eq, linea=l_li, montante=l_mo, depto=l_de, total=l_eq + l_li + l_mo + l_de,
                cota=CRIT_LEV * 3.0 + CRIT_FIX[2], desnivel=CRIT_LEV * 3.0 + CRIT_FIX[2] - (C_FONDO + 0.2))


def dibujar_ruta_iso(c, I, solo_equipo=False, w=1.1, rotulo=True):
    eq, li, mo, de = ruta_critica()
    pts = eq + (li[:3] if solo_equipo else li + mo + de)
    iso_linea(c, I, pts, w, MAGENTA)
    if solo_equipo or not rotulo:
        return
    q = I.p(*de[-1])
    c.saveState(); lw(c, 0.4); c.setStrokeColor(MAGENTA); c.setFillColor(colors.white)
    c.circle(q[0], q[1], 1.8, fill=1); c.setFillColor(MAGENTA); c.circle(q[0], q[1], 0.8, fill=1)
    lw(c, 0.15); c.line(q[0] - 1.6, q[1] + 1.0, q[0] - 18, q[1] + 16); c.restoreState()
    texto(c, q[0] - 18.5, q[1] + 18.6, 'PUNTO CRÍTICO', 2.2, 'Helvetica-Bold', 'r', MAGENTA)
    texto(c, q[0] - 18.5, q[1] + 16.0, 'Lavadora Depto. %s · +%.2f' % (depto_nombre(CRIT_LEV, CRIT_APT),
                                                                     datos_ruta()['cota']), 1.8, al='r', col=MAGENTA)


def nota_ruta(c, x, y, t=1.9):
    d = datos_ruta()
    return parrafo(c, x, y, [
        '**RUTA CRÍTICA (en magenta)',
        'Punto más alejado y alto desde la cisterna: salida de la lavadora',
        'del Depto. %s, Nivel 3 (cota +%.2f). El Depto. %s es simétrico.' % (
            depto_nombre(CRIT_LEV, CRIT_APT), d['cota'], depto_nombre(CRIT_LEV, 'D')),
        'Recorrido: cisterna > succión > B-1 > línea enterrada > montante M-2 >',
        'Nivel 3 > medidor del depto. > baños > cocina > lavadora.',
        'Longitudes medidas en el dibujo (sin accesorios):',
        '   cisterna y equipo %.1f m · línea enterrada %.1f m · montante %.1f m' % (
            d['equipo'], d['linea'], d['montante']),
        '   dentro del depto. %.1f m · TOTAL %.1f m' % (d['depto'], d['total']),
        'Desnivel desde el nivel mínimo de succión (%.2f): %.2f m' % (C_FONDO + 0.2, d['desnivel']),
    ], t, col=NEGRO)


def poly_iso(c, I, pts, w=0.45, col=AZUL, dash=None):
    iso_linea(c, I, pts, w, col, dash)


def rot_iso(c, I, a, b, s, t=1.6, col=AZUL, abajo=False):
    pa, pb = I.p(*a), I.p(*b)
    ang = ang_iso(I, a, b)
    if ang > 90:
        ang -= 180
    if ang < -90:
        ang += 180
    c.saveState(); c.translate((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2); c.rotate(ang)
    texto(c, 0, -2.2 if abajo else 0.6, s, t, 'Helvetica-Bold', 'c', col)
    c.restoreState()


def red_depto_iso(c, I, apt, lev, rot=False, t=1.6, ac=False, w=0.4):
    rx, ry = RIS_F if apt in 'AB' else RIS_R
    a0 = M(apt, *A0)
    poly_iso(c, I, [(rx, ry, ZP, lev), (a0[0], a0[1], ZP, lev)], w)
    pa, pb = I.p(rx, ry, ZP, lev), I.p(a0[0], a0[1], ZP, lev)
    medidor(c, pa[0] + (pb[0] - pa[0]) * 0.55, pa[1] + (pb[1] - pa[1]) * 0.55, AZUL, 1.1 if rot else 0.6)
    for pl in AF_PLAFON:
        poly_iso(c, I, [(*M(apt, *p), ZP, lev) for p in pl], w)
    for (x, y, z, s) in AF_BAJADAS:
        X, Y = M(apt, x, y)
        poly_iso(c, I, [(X, Y, ZP, lev), (X, Y, z, lev)], w * 0.9)
        q = I.p(X, Y, z, lev)
        c.saveState(); c.setFillColor(AZUL); c.circle(q[0], q[1], 0.45 if rot else 0.3, fill=1, stroke=0)
        c.restoreState()
        if rot:
            texto(c, q[0], q[1] - 2.3, s, t * 0.95, al='c')
    if rot:
        for (a, b, s) in DIAM_A:
            rot_iso(c, I, (*M(apt, *a), ZP, lev), (*M(apt, *b), ZP, lev), s, t)
        rot_iso(c, I, (rx, ry, ZP, lev), (a0[0], a0[1], ZP, lev), 'Ø25', t, abajo=True)
    if ac:
        for pl in AC_PLAFON:
            poly_iso(c, I, [(*M(apt, *p), ZPC, lev) for p in pl], w, ROJO, (2, 1))
        X, Y = M(apt, 9.6, 6.65)
        poly_iso(c, I, [(X, Y, 1.6, lev), (X, Y, ZPC, lev)], w, ROJO, (2, 1))
        for (x, y, z) in AC_BAJADAS:
            X, Y = M(apt, x, y)
            poly_iso(c, I, [(X, Y, ZPC, lev), (X, Y, z, lev)], w * 0.9, ROJO, (2, 1))
            q = I.p(X, Y, z, lev)
            c.saveState(); c.setFillColor(ROJO); c.circle(q[0], q[1], 0.45, fill=1, stroke=0); c.restoreState()


def iso_cisterna(c, I, det):
    t = 1.8
    iso_caja(c, I, CX0, CY0, C_FONDO, CX1, CY1, 0.0, NEGRO, 0.2)
    pa = [I.p(CX0, CY0, C_AGUA), I.p(CX1, CY0, C_AGUA), I.p(CX1, CY1, C_AGUA), I.p(CX0, CY1, C_AGUA)]
    c.saveState(); c.setFillColor(AZUL_C); c.setStrokeColor(AZUL); lw(c, 0.2)
    p = c.beginPath(); p.moveTo(*pa[0])
    for q in pa[1:]:
        p.lineTo(*q)
    p.close(); c.drawPath(p, fill=1, stroke=1); c.restoreState()
    iso_caja(c, I, CX0, CY0, C_FONDO, CX1, CY1, 0.0, NEGRO, 0.25 if det else 0.2)
    iso_caja(c, I, 11.8, -3.0, C_FONDO - 0.3, 12.2, -2.6, C_FONDO, GRIS, 0.12)
    iso_caja(c, I, 8.0, -3.8, 0.0, 8.6, -3.2, 0.15, NEGRO, 0.15)
    w = 0.8 if det else 0.5
    sx, sy = SUCC
    poly_iso(c, I, [(sx, sy, C_FONDO - 0.15), (sx, sy, 0.3), (13.5, sy, 0.3)], w)
    poly_iso(c, I, [(TOMA_X, LOTE[1], -0.4), (TOMA_X, -4.6, -0.4), (12.1, -4.6, -0.4), (12.1, -3.9, -0.4),
                    (12.1, -3.9, -0.6)], w * 0.8, VERDE)
    q = I.p(TOMA_X, LOTE[1], -0.4)
    medidor(c, q[0], q[1], VERDE, 1.6 if det else 1.0)
    for yy in (-3.4, -2.4):
        poly_iso(c, I, [(13.5, yy, 0.3), (14.3, yy, 0.3)], w)
    poly_iso(c, I, [(13.5, -3.4, 0.3), (13.5, -2.4, 0.3)], w)
    poly_iso(c, I, [(14.3, -3.4, 0.3), (14.3, -2.0, 0.3)], w)
    poly_iso(c, I, [(14.3, -2.0, 0.3), (15.0, -2.0, 0.3)], w * 0.8)
    for yy, nb in ((-3.4, 'B-1'), (-2.4, 'B-2')):
        q = I.p(13.9, yy, 0.3)
        r = 2.6 if det else 1.2
        c.saveState(); c.setFillColor(colors.white); c.setStrokeColor(AZUL); lw(c, 0.3)
        c.circle(q[0], q[1], r, fill=1); c.restoreState()
        texto(c, q[0], q[1] - 0.6, nb, 1.8 if det else 0.9, 'Helvetica-Bold', 'c', AZUL)
    q = I.p(15.0, -2.0, 0.3)
    hT, wT = (10.0, 4.6) if det else (4.0, 2.0)
    c.saveState(); c.setFillColor(colors.white); c.setStrokeColor(AZUL); lw(c, 0.3)
    c.roundRect(q[0] - wT / 2, q[1], wT, hT, wT / 2 - 0.1, fill=1); c.restoreState()
    texto(c, q[0], q[1] + hT / 2 - 0.6, 'T', 1.8 if det else 1.0, 'Helvetica-Bold', 'c', AZUL)
    iso_caja(c, I, MAQ[0], MAQ[1], 0.0, MAQ[2], MAQ[3], 2.2, GRIS, 0.12, (1.5, 1))
    if not det:
        q = I.p(CX1, CY0, C_FONDO)
        texto(c, q[0] + 3, q[1] - 1, 'Cisterna y equipo:', 1.7, 'Helvetica-Bold')
        texto(c, q[0] + 3, q[1] - 3.5, 'ver detalle (derecha)', 1.7)
        return
    poly_iso(c, I, [(14.3, -2.0, 0.3), (14.3, -0.7, 0.3), (14.3, -0.7, -0.3), (11.0, -0.7, -0.3)], 0.8)
    poly_iso(c, I, [(11.0, -0.7, -0.3), (10.0, -0.7, -0.3)], 0.8, AZUL, (3, 1.2))
    for yy in (-3.4, -2.4):
        q = I.p(14.15, yy, 0.3)
        valvula(c, q[0], q[1], ang_iso(I, (13.5, yy, 0.3), (14.3, yy, 0.3)), AZUL, 1.0)
    q = I.p(14.3, -1.3, 0.3)
    valvula(c, q[0], q[1], ang_iso(I, (14.3, -2.0, 0.3), (14.3, -0.7, 0.3)), AZUL, 1.0)
    q = I.p(12.1, -3.9, -0.6)
    valvula(c, q[0], q[1] - 0.5, 90, VERDE, 0.9)

    def rot(x, y, z, s, dx, dy, al='l', col=NEGRO, b=False):
        q = I.p(x, y, z)
        c.saveState(); lw(c, 0.1); c.setStrokeColor(GRIS); c.line(q[0], q[1], q[0] + dx, q[1] + dy)
        c.restoreState()
        texto(c, q[0] + dx + (0.8 if al == 'l' else -0.8), q[1] + dy - 0.6, s, t,
              'Helvetica-Bold' if b else 'Helvetica', al, col)
    rot(15.0, -2.0, 1.0, 'T: tanque hidroneumático precargado', 14, 10)
    rot(13.9, -2.4, 0.3, 'B-2: bomba de reserva (alterna)', 24, 4)
    rot(13.9, -3.4, 0.3, 'B-1: bomba centrífuga', 24, -6)
    rot(14.3, -1.3, 0.3, 'Válvulas check y de compuerta', 16, -15)
    rot(MAQ[0], MAQ[1], 2.2, 'Cuarto de máquinas', 6, 12, b=True)
    rot(10.5, -0.7, -0.3, 'Línea enterrada Ø64 a montantes M-1 y M-2', -10, 22, 'r', AZUL, True)
    rot(TOMA_X, LOTE[1], -0.4, 'Toma municipal con medidor', -2, -16, 'r', VERDE, True)
    rot(12.1, -3.9, -0.6, 'Válvula de flotador', -12, -24, 'r', VERDE)
    rot(sx, sy, C_FONDO - 0.15, 'Pichancha / válvula de pie', 6, -16, 'l', AZUL)
    rot(sx, sy, -1.0, 'Succión Ø64', 10, -3, 'l', AZUL, True)
    rot(sx, sy, C_FONDO - 0.3, 'Cárcamo de succión', -14, -14, 'r')
    rot(8.3, -3.5, 0.15, 'Registro hermético 0.60 x 0.60', -2, 26, 'r')
    poly_iso(c, I, [(8.3, -1.6, 0.0), (8.3, -1.6, 1.0)], 0.4, GRIS)
    rot(8.3, -1.6, 1.0, 'Tubo de ventilación con malla', -4, 6, 'r')
    for zz in (C_AGUA - 0.1, C_FONDO + 0.2):
        poly_iso(c, I, [(10.0, -1.8, 0.0), (10.0, -1.8, zz)], 0.12, GRIS)
        q = I.p(10.0, -1.8, zz)
        c.saveState(); lw(c, 0.2); c.circle(q[0], q[1], 0.9); c.restoreState()
    rot(10.0, -1.8, C_FONDO + 0.2, 'Electronivel: paro por bajo nivel', -22, -2, 'r')
    rot(10.0, -1.8, C_AGUA - 0.1, 'Electronivel: nivel alto', -22, 4, 'r')
    rot(CX0, CY1, C_AGUA, 'N.A.M. %.2f' % C_AGUA, -8, 0, 'r', AZUL)
    rot(CX0, CY1, C_FONDO, 'Fondo %.2f' % C_FONDO, -8, 0, 'r')
    rot(CX0, CY1, 0.0, '±0.00 N.T.N.', -8, 0, 'r')


def lamina_IH02(c):
    marco(c, 'IH-02', ['Isométrico general', 'de agua potable', 'Cisterna · equipo · montantes'], 'Sin escala', 4)
    I = Iso(152, 50, 3.9, 20.0)
    for lev in range(4):
        iso_linea(c, I, [(0, 0, 0, lev), (BX, 0, 0, lev), (BX, BY, 0, lev), (0, BY, 0, lev), (0, 0, 0, lev)],
                  0.12, GRIS_C, (2, 1.5))
    iso_cisterna(c, I, False)
    poly_iso(c, I, [(14.3, -2.0, 0.3), (14.3, -0.7, 0.3), (14.3, -0.7, -0.3), (10.0, -0.7, -0.3),
                    (10.0, RIS_R[1], -0.3)], 0.7, AZUL, (3, 1.2))
    rot_iso(c, I, (14.3, -0.7, -0.3), (10.0, -0.7, -0.3), 'Ø64', 1.4)
    for (rx, ry), nom in ((RIS_F, 'M-1'), (RIS_R, 'M-2')):
        pts = [(rx, ry, -0.3, 0)] + [(rx, ry, ZP, lev) for lev in range(4)] + [(rx, ry, 3.3, 3)]
        poly_iso(c, I, pts, 0.75)
        for lev in range(4):
            a = (rx, ry, ZP, lev - 1) if lev else (rx, ry, -0.3, 0)
            rot_iso(c, I, a, (rx, ry, ZP, lev), DIAM_MONT[lev], 1.4)
        q = I.p(rx, ry, 3.3, 3)
        c.saveState(); c.setFillColor(colors.white); c.setStrokeColor(AZUL); lw(c, 0.3)
        c.rect(q[0] - 0.8, q[1], 1.6, 1.8, fill=1); c.restoreState()
        texto(c, q[0], q[1] + 2.6, nom, 1.9, 'Helvetica-Bold', 'c', AZUL)
    for lev in range(4):
        for apt in APTS:
            red_depto_iso(c, I, apt, lev, w=0.35)
    for apt in APTS:
        X, Y = M(apt, 3.0, 9.7)
        q = I.p(X, Y, ZP, 3)
        texto(c, q[0], q[1] + 1.2, depto_nombre(3, apt), 1.6, 'Helvetica-Bold', 'c')
    dibujar_ruta_iso(c, I)
    nota_ruta(c, 24, 372, 1.85)
    for lev in range(4):
        q = I.p(RIS_F[0], RIS_F[1], ZP, lev)
        x0 = 24
        c.saveState(); lw(c, 0.12); c.setStrokeColor(GRIS); c.setDash([1, 1], 0)
        c.line(x0 + 40, q[1], x0 + 58, q[1]); c.restoreState()
        texto(c, x0, q[1] + 2.0, '%s  N.P.T. %s' % (NIVELES[lev], NPT[lev]), 2.4, 'Helvetica-Bold')
        texto(c, x0, q[1] - 1.4, 'Deptos. %s a %s' % (depto_nombre(lev, 'A'), depto_nombre(lev, 'D')), 1.9)
    texto(c, 24, 388, 'ISOMÉTRICO GENERAL DE AGUA POTABLE', 4.2, 'Helvetica-Bold')
    texto(c, 24, 382, 'Sin escala · entrepiso ampliado para claridad · M-1: deptos. A y B · M-2: deptos. C y D · '
          'red de cada depto. según el isométrico tipo (IH-03)', 2.0)
    leyenda(c, 380, 392)
    D = Iso(145, 120, 17, 0)
    iso_cisterna(c, D, True)
    dibujar_ruta_iso(c, D, solo_equipo=True, w=1.4)
    titulo_dibujo(c, 300, 322, 'DETALLE ISOMÉTRICO: CISTERNA Y EQUIPO', 'Sin escala')
    parrafo(c, 300, 60, [
        '**CISTERNA',
        'Interior 5.00 x 3.00 m · tirante útil 2.60 m',
        'Concreto impermeable, tapa 0.15 sobre N.T.N.',
        'Registro hermético y tubo de ventilación',
    ], 2.0)
    parrafo(c, 385, 60, [
        '**EQUIPO DE BOMBEO',
        '2 bombas alternadas + tanque hidroneumático',
        'Paro automático por bajo nivel en cisterna',
        'Sin tinacos: suministro presurizado',
    ], 2.0)


def lamina_IH03(c):
    marco(c, 'IH-03', ['Isométrico departamento tipo', '(agua fría y caliente)', 'Detalles de cisterna'],
          'Sin escala / 1:50', 5)
    I = Iso(178, 92, 17, 0)
    for (o, k, a, b, t, vanos) in MUROS_A + [('h', 0, 0, 10, 0, []), ('h', 10, 0, 10, 0, []),
                                              ('v', 0, 0, 10, 0, []), ('v', 10, 0, 10, 0, [])]:
        if o == 'h':
            iso_linea(c, I, [(a, k, 0), (b, k, 0)], 0.12, GRIS_C)
        else:
            iso_linea(c, I, [(k, a, 0), (k, b, 0)], 0.12, GRIS_C)
    for (nom, x0, y0, x1, y1, tp, ar) in CUARTOS_A:
        q = I.p((x0 + x1) / 2, (y0 + y1) / 2, 0)
        texto(c, q[0], q[1], nom, 1.7, al='c', col=GRIS)
    rx, ry = RIS_F
    poly_iso(c, I, [(rx, ry, -0.8, 0), (rx, ry, 3.4, 0)], 1.0)
    q = I.p(rx, ry, 3.4, 0)
    texto(c, q[0] + 1.5, q[1] + 0.8, 'Montante M-1', 2.0, 'Helvetica-Bold', col=AZUL)
    red_depto_iso(c, I, 'A', 0, rot=True, t=1.9, ac=True, w=0.45)
    iso_linea(c, I, [(RIS_F[0], RIS_F[1], -0.8), (RIS_F[0], RIS_F[1], ZP), (A0[0], A0[1], ZP),
                     (CRIT_FIX[0], CRIT_FIX[1], ZP), CRIT_FIX], 1.2, MAGENTA)
    q = I.p(*CRIT_FIX)
    c.saveState(); lw(c, 0.4); c.setStrokeColor(MAGENTA); c.setFillColor(colors.white)
    c.circle(q[0], q[1], 1.8, fill=1); c.setFillColor(MAGENTA); c.circle(q[0], q[1], 0.8, fill=1); c.restoreState()
    texto(c, q[0] - 3, q[1] - 6, 'Punto crítico del edificio en el Depto. 403/404 (Nivel 3)', 1.8,
          'Helvetica-Bold', 'l', MAGENTA)
    for (a, b, s) in (((9.25, 6.65), (9.25, 8.2), 'AC Ø19'), ((6.1, 8.2), (5.2, 8.2), 'AC Ø13'),
                      ((9.25, 6.65), (9.25, 5.4), 'AC Ø13')):
        rot_iso(c, I, (*a, ZPC), (*b, ZPC), s, 1.7, ROJO, abajo=True)
    for (x, y, z, s) in AF_BAJADAS:
        q = I.p(x, y, z)
        texto(c, q[0] + 1.0, q[1] + 0.4, '+%.2f' % z, 1.5, col=GRIS)
    q = I.p(9.75, 6.8, 1.5)
    c.saveState(); c.setFillColor(colors.white); c.setStrokeColor(NEGRO); lw(c, 0.3)
    c.roundRect(q[0] - 1.5, q[1] - 1.0, 3.0, 4.0, 0.6, fill=1); c.restoreState()
    c.saveState(); lw(c, 0.1); c.setStrokeColor(GRIS); c.line(q[0] + 1.5, q[1] + 2, q[0] + 14, q[1] + 10)
    c.restoreState()
    texto(c, q[0] + 14.5, q[1] + 10.3, 'Calentador eléctrico de paso', 1.8, 'Helvetica-Bold')
    texto(c, 24, 388, 'ISOMÉTRICO DEPARTAMENTO TIPO  (los 16 deptos. son iguales o simétricos)', 4.0,
          'Helvetica-Bold')
    texto(c, 24, 382, 'Sin escala · AF azul continuo · AC rojo discontinuo · diámetros en mm · '
          'salidas en m sobre N.P.T.', 2.2)
    parrafo(c, 24, 372, [
        '**Muebles por departamento (2½ baños)',
        'Baño principal: W.C., lavabo y regadera',
        'Baño 2: W.C., lavabo y regadera',
        'Medio baño: W.C. y lavabo',
        'Cocina: fregadero y lavadora',
        'Blancos: calentador eléctrico de paso',
        '',
        '**Diámetros',
        '13 = 1/2"   19 = 3/4"   25 = 1"',
    ], 2.1)

    k = 1000 / 50.0
    vv = Vista(352 - (CX0 - 0.2) * k, 290 - (CY0 - 0.2) * k, 50)
    rect_m(c, vv, CX0 - 0.2, CY0 - 0.2, CX1 + 0.2, CY1 + 0.2, fill=GRIS_C, stroke=NEGRO, w=0.3)
    rect_m(c, vv, CX0, CY0, CX1, CY1, fill=AZUL_C, stroke=NEGRO, w=0.2)
    rect_m(c, vv, 8.0, -3.8, 8.6, -3.2, fill=colors.white, stroke=NEGRO, w=0.25)
    px, py = vv.p(8.3, -3.55); texto(c, px, py, 'Registro', 1.4, al='c')
    rect_m(c, vv, 11.8, -3.0, 12.2, -2.6, fill=colors.white, stroke=NEGRO, w=0.2, dash=(1.5, 1))
    px, py = vv.p(12.0, -2.45); texto(c, px, py, 'Cárcamo', 1.4, al='c')
    px, py = vv.p(*SUCC)
    c.saveState(); c.setFillColor(AZUL); c.circle(px, py, 0.9, fill=1, stroke=0); c.restoreState()
    linea_m(c, vv, [SUCC, (12.7, SUCC[1])], 0.6, AZUL)
    linea_m(c, vv, [(12.7, -3.9), (12.1, -3.9)], 0.5, VERDE)
    px, py = vv.p(12.75, -4.0); texto(c, px, py, 'Llenado', 1.4, col=VERDE)
    px, py = vv.p(12.75, -2.9); texto(c, px, py, 'Succión', 1.4, col=AZUL)
    for (x, y, s) in ((10.0, -1.8, 'Electroniveles'), (8.3, -1.6, 'Ventila')):
        px, py = vv.p(x, y)
        c.saveState(); lw(c, 0.2); c.circle(px, py, 0.8); c.restoreState()
        texto(c, px, py + 1.3, s, 1.3, al='c')
    cota_h(c, vv, CX0, CX1, CY0 - 0.2, -5)
    cota_h(c, vv, CX0 - 0.2, CX1 + 0.2, CY0 - 0.2, -10)
    cota_v(c, vv, CY0, CY1, CX1 + 0.2, 6)
    cota_v(c, vv, CY0 - 0.2, CY1 + 0.2, CX1 + 0.2, 11)
    linea_m(c, vv, [(CX0 - 0.5, -2.8), (CX1 + 0.5, -2.8)], 0.2, NEGRO, (5, 1, 1, 1))
    px, py = vv.p(CX0 - 0.55, -2.75); texto(c, px, py, 'B', 2.4, 'Helvetica-Bold', 'r')
    px, py = vv.p(CX1 + 0.55, -2.75); texto(c, px + 9, py, "B'", 2.4, 'Helvetica-Bold')
    titulo_dibujo(c, 345, 268, 'DETALLE CISTERNA · PLANTA', 'Esc. 1:50')

    vv = Vista(362 - (CX0 - 0.2) * k, 150 - (C_FONDO - 0.2) * k, 50)
    rect_m(c, vv, CX0 - 0.2, C_FONDO - 0.2, CX1 + 0.2, 0.15, fill=GRIS_C, stroke=NEGRO, w=0.3)
    rect_m(c, vv, CX0, C_FONDO, CX1, 0.0, fill=colors.white, stroke=NEGRO, w=0.2)
    rect_m(c, vv, CX0, C_FONDO, CX1, C_AGUA, fill=AZUL_C, stroke=None)
    linea_m(c, vv, [(CX0, C_AGUA), (CX1, C_AGUA)], 0.25, AZUL)
    rect_m(c, vv, 11.8, C_FONDO - 0.3, 12.2, C_FONDO, fill=AZUL_C, stroke=NEGRO, w=0.2)
    rect_m(c, vv, 8.0, 0.0, 8.6, 0.15, fill=colors.white, stroke=NEGRO, w=0.15)
    rect_m(c, vv, 7.95, 0.15, 8.65, 0.2, fill=NEGRO, stroke=None)
    linea_m(c, vv, [(12.0, C_FONDO - 0.15), (12.0, 0.45), (12.9, 0.45)], 0.7, AZUL)
    px, py = vv.p(11.9, -1.4); texto(c, px, py, 'Succión Ø64', 1.5, 'Helvetica-Bold', 'r', AZUL)
    linea_m(c, vv, [(12.9, -0.25), (11.2, -0.25), (11.2, -0.45)], 0.5, VERDE)
    px, py = vv.p(10.9, -0.55)
    c.saveState(); lw(c, 0.2); c.setStrokeColor(VERDE); c.circle(px, py, 1.3); c.restoreState()
    px, py = vv.p(10.6, -0.15); texto(c, px, py, 'Válv. de flotador', 1.4, al='r', col=VERDE)
    linea_m(c, vv, [(10.0, 0.0), (10.0, C_FONDO + 0.2)], 0.15, GRIS)
    for zz in (C_AGUA - 0.1, C_FONDO + 0.2):
        px, py = vv.p(10.0, zz)
        c.saveState(); lw(c, 0.2); c.circle(px, py, 0.8); c.restoreState()
    px, py = vv.p(9.9, C_FONDO + 0.15); texto(c, px, py, 'Paro bajo nivel', 1.4, al='r')
    linea_m(c, vv, [(8.3, 0.15), (8.3, 0.8), (8.5, 0.8)], 0.3, GRIS)
    cota_v(c, vv, C_FONDO, C_AGUA, CX1 + 0.2, 6, '2.60 útil')
    cota_v(c, vv, C_AGUA, 0.0, CX1 + 0.2, 6, '0.40')
    cota_v(c, vv, C_FONDO, 0.0, CX1 + 0.2, 12)
    cota_h(c, vv, CX0, CX1, C_FONDO - 0.2, -5)
    for z, s in ((0.15, '+0.15 Tapa'), (0.0, '±0.00 N.T.N.'), (C_AGUA, '%.2f N.A.M.' % C_AGUA),
                 (C_FONDO, '%.2f Fondo' % C_FONDO)):
        px, py = vv.p(CX0 - 0.25, z)
        nivel_marca(c, px - 1, py, s, 1.4, izq=True)
    titulo_dibujo(c, 345, 128, "DETALLE CISTERNA · CORTE B-B'", 'Esc. 1:50')
    parrafo(c, 345, 116, [
        'Muros y losa de concreto con impermeabilizante integral;',
        'aplanado pulido interior; chaflanes en esquinas;',
        'fondo con pendiente hacia el cárcamo de succión;',
        'tapa 15 cm sobre N.T.N. para evitar escurrimientos;',
        'a más de 3 m de albañales y registros sanitarios.',
    ], 1.9)


LAMINAS = (lamina_A01, lamina_A02, lamina_IH01, lamina_IH02, lamina_IH03)


def main():
    c = canvas.Canvas(SALIDA, pagesize=(PW * mm, PH * mm))
    c.setTitle('Edificio 4 niveles, 16 departamentos con 2.5 baños - Planos e isométrico de agua potable')
    for f in LAMINAS:
        c.saveState(); c.scale(mm, mm)
        f(c)
        c.restoreState(); c.showPage()
    c.save()
    print('PDF:', SALIDA)
    from dxf_canvas import DXFCanvas
    d = DXFCanvas()
    for i, f in enumerate(LAMINAS):
        d.saveState(); d.translate(i * (PW + 50), 0)
        f(d)
        d.restoreState()
    d.save(SALIDA_DXF)
    print('DXF:', SALIDA_DXF)


if __name__ == '__main__':
    main()
