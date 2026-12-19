# Protagonista estilo anime, 32x48, en 5 vistas (las otras 3 direcciones son espejo) y 19 cuadros por vista.
# Uso: python3 generar_protagonista.py <carpeta_salida>
# Filas de la hoja: 0 abajo, 1 abajo-lado, 2 lado, 3 arriba-lado, 4 arriba (mirando a la derecha).
# Columnas: 0-3 quieto, 4-9 caminar, 10-12 salto, 13-14 dash, 15-18 levitar.
from PIL import Image, ImageDraw, ImageFont
import math, sys
OUT = sys.argv[1]
W, H = 48, 48
OX = 8  # el personaje se dibuja en x 0-31 y luego se desplaza OX para dejar sitio a armas y efectos
VIEWS = ['abajo', 'abajo_lado', 'lado', 'arriba_lado', 'arriba']

def blank(): return [['.'] * W for _ in range(H)]
def span(g, y, x0, x1, c):
    for x in range(x0, x1 + 1):
        if 0 <= x < W and 0 <= y < H: g[y][x] = c
def put(g, pts, c):
    for x, y in pts:
        if 0 <= x < W and 0 <= y < H: g[y][x] = c

PAL = {
 'O': (22, 18, 30),
 'S': (246, 212, 186), 's': (222, 170, 146), 'x': (196, 140, 124), 'B': (230, 184, 172),
 'H': (58, 54, 88), 'h': (116, 122, 178), 'k': (160, 170, 220), 'D': (42, 38, 66), 'd': (30, 26, 46),
 'E': (28, 22, 36), 'J': (140, 82, 36), 'I': (208, 148, 70), 'i': (255, 238, 196),
 'M': (196, 128, 118), 'T': (232, 232, 238), 't': (186, 188, 202),
 'P': (60, 64, 86), 'p': (44, 47, 64), 'F': (46, 40, 44), 'f': (96, 86, 90), 'Q': (32, 28, 32),
 'L': (96, 66, 40), 'Y': (236, 196, 84),
 'C': (54, 60, 82), 'c': (38, 42, 58), 'g': (84, 94, 124),
}
HAIR = set('HhkDd')
LEGS = set('PpFfQ')

# ---------- cabeza ----------
BANG = {7: 20, 8: 21, 9: 18, 10: 16, 11: 12, 12: 13, 13: 12, 14: 14, 15: 11, 16: 12,
        17: 14, 18: 12, 19: 11, 20: 13, 21: 17, 22: 19, 23: 18, 24: 15}
TOP = {7: 6, 8: 4, 9: 3, 10: 3, 11: 2, 12: 2, 13: 1, 14: 1, 15: 0, 16: 0, 17: 1,
       18: 2, 19: 2, 20: 1, 21: 1, 22: 3, 23: 4, 24: 5}

def face_front(g, turn=0):
    for y in range(10, 20): span(g, y, 11, 20, 'S')
    span(g, 20, 12, 19, 'S'); span(g, 21, 13, 18, 'S'); span(g, 22, 14, 17, 'S')
    for y in range(15, 20): put(g, [(11, y)], 's')
    put(g, [(12, 20), (13, 21), (14, 22)], 's')
    t = turn
    # ojo izquierdo (lejano si gira a la derecha: más estrecho)
    if t:
        put(g, [(12, 14), (13, 14)], 'E'); put(g, [(12, 15)], 'E'); put(g, [(13, 15)], 'J'); put(g, [(13, 16)], 'I')
    else:
        put(g, [(10, 13), (11, 14), (12, 14), (13, 14)], 'E')
        put(g, [(11, 15)], 'E'); put(g, [(12, 15)], 'J'); put(g, [(13, 15)], 'i'); put(g, [(12, 16), (13, 16)], 'I')
    put(g, [(21 + t, 13), (18 + t, 14), (19 + t, 14), (20 + t, 14)], 'E')
    put(g, [(20 + t, 15)], 'E'); put(g, [(18 + t, 15)], 'J'); put(g, [(19 + t, 15)], 'i'); put(g, [(18 + t, 16), (19 + t, 16)], 'I')
    put(g, [(12 + t, 17), (19 + t, 17)], 'B')
    put(g, [(16 + t, 18)], 's')
    span(g, 20, 15 + t, 16 + t, 'M')
    if t: put(g, [(21, 11), (21, 12), (21, 13), (21, 16), (21, 17), (21, 18), (20, 19)], 'S')   # mejilla girada
    for y in range(23, 26): span(g, y, 14, 17, 'S')
    span(g, 23, 14, 17, 'x'); put(g, [(14, 24), (14, 25)], 's')

def hair_front(g, back=False):
    for x, top in TOP.items():
        bottom = BACK_BOT.get(x, BANG[x]) if back else BANG[x]
        for y in range(top, bottom + 1):
            g[y][x] = 'D' if x <= 10 else 'H'
            if back and y >= 9 and x % 3 == 0: g[y][x] = 'D'           # mechones
        if not back and g[bottom + 1][x] == 'S': g[bottom + 1][x] = 's'
        g[bottom][x] = 'd'
    put(g, [(6, 7), (6, 8), (25, 6), (25, 7), (26, 6)], 'H')
    put(g, [(11, 5), (12, 4), (13, 4), (14, 4), (17, 4), (18, 4), (19, 5), (20, 5)], 'h')
    put(g, [(13, 4), (18, 4)], 'k'); put(g, [(22, 6), (23, 7), (21, 8)], 'h')

# Pelo por detrás: puntas desiguales hacia la nuca.
BACK_BOT = {7: 18, 8: 20, 9: 19, 10: 21, 11: 20, 12: 22, 13: 21, 14: 23, 15: 22, 16: 23, 17: 21, 18: 22, 19: 20, 20: 21, 21: 19, 22: 20, 23: 18, 24: 16}

SIDE_TOP = {6: 7, 7: 5, 8: 4, 9: 3, 10: 2, 11: 1, 12: 1, 13: 0, 14: 1, 15: 1, 16: 2, 17: 2, 18: 3, 19: 4, 20: 5, 21: 7}
SIDE_BOT = {6: 12, 7: 17, 8: 20, 9: 21, 10: 22, 11: 22, 12: 21, 13: 19, 14: 14, 15: 13, 16: 12, 17: 13, 18: 11, 19: 12, 20: 11, 21: 10}

def head_side(g):
    for y in range(10, 20): span(g, y, 13, 20, 'S')
    put(g, [(21, 16), (21, 17)], 'S')                                   # nariz
    span(g, 20, 14, 20, 'S'); span(g, 21, 15, 19, 'S'); span(g, 22, 16, 18, 'S')
    put(g, [(14, 20), (15, 21), (16, 22)], 's')
    put(g, [(14, 15), (14, 16), (14, 17), (15, 16)], 's')               # oreja
    put(g, [(17, 14), (18, 14), (19, 14), (20, 13)], 'E'); put(g, [(18, 15)], 'J'); put(g, [(19, 15)], 'i'); put(g, [(18, 16)], 'I')
    put(g, [(18, 17)], 'B'); put(g, [(19, 20)], 'M')
    for y in range(23, 26): span(g, y, 15, 18, 'S')
    span(g, 23, 15, 18, 'x')
    for x, top in SIDE_TOP.items():
        for y in range(top, SIDE_BOT[x] + 1): g[y][x] = 'D' if x <= 12 else 'H'
        if g[SIDE_BOT[x] + 1][x] == 'S': g[SIDE_BOT[x] + 1][x] = 's'
        g[SIDE_BOT[x]][x] = 'd'
    put(g, [(5, 8), (4, 7), (5, 9), (5, 10), (6, 13)], 'D')              # puntas hacia atrás
    put(g, [(13, 3), (14, 3), (15, 3), (16, 4), (17, 4), (18, 5)], 'h'); put(g, [(15, 3)], 'k')

# ---------- cuerpo ----------
def coat_front(g, back=False, tails=True, arms=False):
    put(g, [(12, 24), (13, 24), (18, 24), (19, 24)], 'C')
    if back: span(g, 24, 12, 19, 'C')
    span(g, 25, 11, 20, 'C'); span(g, 26, 9, 22, 'C')
    if not back: span(g, 25, 14, 17, 'T'); span(g, 26, 14, 17, 'T')
    for y in range(27, 37):
        span(g, y, 11, 20, 'C')
        if not back:
            if y < 31: span(g, y, 14, 17, 'T'); put(g, [(14, y)], 't')
            else: span(g, y, 15, 16, 'T'); put(g, [(15, y)], 't')
        else:
            put(g, [(16, y)], 'c')                                       # costura de la espalda
        if arms: span(g, y, 8, 10, 'C'); span(g, y, 21, 23, 'C')
        put(g, [(11, y), (12, y)], 'c'); put(g, [(20, y)], 'g')
    if not back: put(g, [(13, 26), (13, 27), (18, 26), (18, 27)], 'g')
    span(g, 33, 11, 20, 'L')
    if not back: put(g, [(15, 33), (16, 33)], 'Y')
    for y in range(37, 44):
        span(g, y, 12, 14, 'P'); span(g, y, 17, 19, 'P'); put(g, [(12, y), (17, y)], 'p')
    for y in (44, 45): span(g, y, 11, 14, 'F'); span(g, y, 17, 20, 'F')
    put(g, [(14, 44), (20, 44)], 'f')
    if tails:
        for y in range(37, 42):
            span(g, y, 10, 12, 'C'); span(g, y, 19, 21, 'C'); put(g, [(10, y)], 'c'); put(g, [(21, y)], 'g')

def coat_side(g, tails=True):
    span(g, 24, 14, 18, 'C'); span(g, 25, 13, 19, 'C'); put(g, [(19, 25), (19, 26)], 'T')
    for y in range(26, 37):
        span(g, y, 12, 19, 'C'); put(g, [(12, y), (13, y)], 'c')
        if y < 32: put(g, [(19, y)], 'T')
        else: put(g, [(19, y)], 'g')
    span(g, 33, 12, 19, 'L'); put(g, [(19, 33)], 'Y')
    for y in range(37, 44):
        span(g, y, 13, 15, 'p'); span(g, y, 16, 18, 'P')
    for y in (44, 45): span(g, y, 12, 15, 'Q'); span(g, y, 16, 19, 'F')
    put(g, [(19, 44)], 'f')
    if tails:
        for y in range(37, 42): span(g, y, 11, 14, 'C'); put(g, [(11, y)], 'c')

# ---------- clases ----------
def accessories(g, variant, view, pal):
    side = view == 'lado'
    back = view in ('arriba', 'arriba_lado')
    if variant == 'velocidad':
        pal.update({'C': (70, 170, 214), 'c': (46, 120, 162), 'g': (140, 214, 242), 'F': (226, 234, 242), 'f': (255, 255, 255),
                    'R': (226, 70, 70), 'r': (170, 44, 50), 'K': (244, 244, 250), 'q': (196, 200, 216)})
        if side:
            span(g, 8, 8, 21, 'R'); put(g, [(7, 9), (6, 9), (5, 10), (4, 10), (6, 10), (4, 11)], 'R'); put(g, [(5, 10), (4, 11)], 'r')
            span(g, 24, 14, 18, 'K'); span(g, 25, 13, 19, 'K'); put(g, [(12, 25), (11, 26), (10, 26), (9, 27), (8, 27)], 'K'); put(g, [(10, 26), (8, 27)], 'q')
        else:
            span(g, 8, 7, 24, 'R'); put(g, [(7, 8), (8, 8)], 'r')
            if back:
                put(g, [(15, 9), (16, 9), (15, 10), (17, 10), (14, 11), (17, 11), (14, 12)], 'R')
                span(g, 24, 12, 19, 'K'); span(g, 25, 11, 20, 'K'); put(g, [(15, 26), (16, 26), (15, 27), (16, 28), (16, 29)], 'K'); put(g, [(16, 29)], 'q')
            else:
                put(g, [(25, 8), (26, 9), (27, 9), (26, 10), (27, 11), (28, 11), (28, 10)], 'R'); put(g, [(27, 11), (28, 11)], 'r')
                span(g, 24, 12, 19, 'K'); span(g, 25, 11, 20, 'K'); put(g, [(11, 25), (12, 25)], 'q')
                put(g, [(21, 25), (22, 26), (23, 26), (24, 27), (25, 27), (25, 28), (26, 28)], 'K'); put(g, [(24, 27), (26, 28)], 'q')
    elif variant == 'fuerza':
        pal.update({'C': (200, 82, 50), 'c': (150, 56, 36), 'g': (236, 128, 88), 'G': (130, 82, 46), 'e': (92, 56, 30), 'j': (170, 116, 70)})
        pass
    elif variant == 'defensa':
        pal.update({'C': (96, 112, 132), 'c': (70, 82, 100), 'g': (130, 150, 172), 'A': (150, 214, 236), 'a': (84, 150, 190), 'w': (240, 252, 255)})
        if side:
            span(g, 24, 14, 18, 'A'); span(g, 25, 13, 19, 'a')
        else:
            span(g, 24, 13, 18, 'A'); span(g, 25, 12, 19, 'a'); put(g, [(18, 24)], 'w')
            for y in range(30, 33): span(g, y, 13, 18, 'A'); put(g, [(13, y)], 'a'); put(g, [(18, y)], 'w')
    elif variant == 'magia':
        pal.update({'C': (112, 72, 190), 'c': (78, 48, 140), 'g': (154, 116, 226), 'R': (112, 72, 190), 'r': (78, 48, 140),
                    'T': (240, 220, 150), 't': (200, 172, 96), 'W': (120, 82, 50), 'Z': (159, 240, 255), 'z': (90, 200, 230), 'u': (240, 255, 255)})
        dx = -2 if side else 0
        for y, (a, b) in enumerate([(13, 15), (12, 16), (12, 17), (11, 18), (10, 19), (9, 20), (8, 22)]):
            span(g, y, a + dx, b + dx, 'R'); put(g, [(a + dx, y), (a + 1 + dx, y)], 'r')
        put(g, [(16 + dx, 0), (17 + dx, 0), (18 + dx, 1), (19 + dx, 1)], 'R'); put(g, [(19 + dx, 2), (20 + dx, 2)], 'r')
        span(g, 7, 5 + dx, 26 + dx, 'r'); span(g, 6, 8 + dx, 22 + dx, 'Y'); put(g, [(8 + dx, 6), (9 + dx, 6)], 't')
        lo, hi = (11, 19) if side else (10, 21)
        for y in range(37, 46): span(g, y, lo, hi, 'C'); put(g, [(lo, y), (lo + 1, y)], 'c'); put(g, [(hi, y)], 'g')
        span(g, 45, lo, hi, 'Y')

def make(variant, view):
    g = blank(); pal = dict(PAL)
    tails = variant != 'fuerza'
    if view == 'lado':
        coat_side(g, tails); head_side(g)
    elif view in ('arriba', 'arriba_lado'):
        for y in range(23, 26): span(g, y, 14, 17, 'S')
        coat_front(g, back=True, tails=tails); hair_front(g, back=True)
        if view == 'arriba_lado': put(g, [(23, 14), (23, 15), (24, 15)], 's')   # oreja asomando
    else:
        face_front(g, turn=1 if view == 'abajo_lado' else 0); coat_front(g, tails=tails); hair_front(g)
    accessories(g, variant, view, pal)
    if view in ('abajo_lado', 'arriba_lado'):
        # 3/4: la cabeza gira un poco hacia la derecha
        g = move(g, lambda x, y, c: y <= 23 and not (x >= 25 and y >= 9) and not (x <= 5), 1, 0)
    return g, pal


# ---------- animación ----------
import random

def move(g, sel, dx, dy):
    out = [row[:] for row in g]; moved = []
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.' and sel(x, y, g[y][x]):
                moved.append((x + dx, y + dy, g[y][x])); out[y][x] = '.'
    for x, y, c in moved:
        if 0 <= x < W and 0 <= y < H: out[y][x] = c
    return out

def shift_all(g, dx):
    return move(g, lambda x, y, c: True, dx, 0)

def line_pts(a, b):
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]

def polar(p, ang, length):
    r = math.radians(ang)
    return (round(p[0] + math.cos(r) * length), round(p[1] + math.sin(r) * length))

def draw_arm(g, shoulder, hand, style):
    """Brazo de 3 px de ancho del hombro a la mano, con sombra y mano de piel o guantelete."""
    pts = line_pts(shoulder, hand)
    cells = {}
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        fore = i >= n * 0.5
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
            cells[(x + dx, y + dy)] = fore
    for (x, y), fore in cells.items():
        if not (0 <= x < W and 0 <= y < H): continue
        if style == 'fuerza':
            c = 'G' if fore else 'S'
            if (x - 1, y) not in cells: c = 'e' if fore else 's'
            elif (x + 1, y) not in cells: c = 'j' if fore else 'S'
        else:
            c = 'C'
            if (x - 1, y) not in cells: c = 'c'
            elif (x + 1, y) not in cells: c = 'g'
        g[y][x] = c
    draw_hand(g, hand, style)

def draw_hand(g, hand, style):
    x, y = hand
    c1, c2 = ('G', 'e') if style == 'fuerza' else ('S', 's')
    put(g, [(x, y), (x + 1, y)], c1); put(g, [(x, y + 1), (x + 1, y + 1)], c2)

def draw_axe(g, grip, ang):
    """Hacha: mango de madera desde la mano y hoja al final, perpendicular al mango."""
    end = polar(grip, ang, AXE_LEN)
    for p in line_pts(polar(grip, ang + 180, 3), end): put(g, [p], 'W')
    r = math.radians(ang); ux, uy = math.cos(r), math.sin(r)           # a lo largo del mango
    px_, py_ = -uy, ux                                                  # perpendicular (lado de la hoja)
    for v in range(-3, 2):
        for u in range(0, 7):
            if u >= 4 and abs(v + 1) > 1 + (u - 4) * 0.7 + 0.5: continue    # la hoja se abre hacia el filo
            if u < 1 and abs(v + 1) > 1: continue
            for ox_, oy_ in ((0, 0), (0.5, 0.5)):
                x = round(end[0] + ux * v + px_ * u + ox_); y = round(end[1] + uy * v + py_ * u + oy_)
                put(g, [(x, y)], 'w' if u >= 5 else ('X' if u >= 2 else 'V'))
    put(g, [polar(end, ang, 1)], 'V')
    return end

AXE_LEN = 14

def draw_staff(g, grip, ang):
    top = polar(grip, ang, 20); bottom = polar(grip, ang + 180, 12)
    for p in line_pts(bottom, top): put(g, [p], 'W')
    x, y = top
    put(g, [(x, y - 1), (x - 1, y), (x, y), (x + 1, y), (x, y + 1)], 'Z')
    put(g, [(x - 1, y), (x, y + 1)], 'z'); put(g, [(x + 1, y)], 'u')
    return top

def draw_pauldrons(g, view, dy):
    if view == 'lado':
        for y in range(26, 30): span(g, y + dy, OX + 13, OX + 19, 'A'); put(g, [(OX + 13, y + dy)], 'a'); put(g, [(OX + 19, y + dy)], 'w')
        span(g, 29 + dy, OX + 13, OX + 19, 'a')
    else:
        for y in range(26, 30):
            span(g, y + dy, OX + 6, OX + 11, 'A'); span(g, y + dy, OX + 20, OX + 25, 'A')
            put(g, [(OX + 6, y + dy), (OX + 20, y + dy)], 'a'); put(g, [(OX + 25, y + dy), (OX + 11, y + dy)], 'w')
        span(g, 29 + dy, OX + 6, OX + 11, 'a'); span(g, 29 + dy, OX + 20, OX + 25, 'a')

# Columnas de la hoja
ANIM = [('quieto', 6), ('caminar', 8), ('salto', 3), ('dash', 3), ('levitar', 4), ('atacar', 6)]
COLS = []
for name, n in ANIM: COLS += [(name, k) for k in range(n)]
NFR = len(COLS)

def pose(cls, view, name, k):
    """Devuelve la postura de un cuadro: brazos, piernas, arma, cuerpo."""
    side = view == 'lado'; back = view in ('arriba', 'arriba_lado')
    P = dict(up=0, hair=0, liftA=0, liftB=0, legdx=0, hem=0, lean=0, hands=None, weapon=None, fx=None)
    if side:
        sh = [(OX + 16, 27)]; hd = [(OX + 16, 37)]
    else:
        sh = [(OX + 9, 27), (OX + 22, 27)]; hd = [(OX + 9, 37), (OX + 22, 37)]
    hands = [list(h) for h in hd]
    W_I = 0 if (back or side) else 1                                     # mano del arma
    if side: W_I = 0
    run = cls == 'velocidad'
    if name == 'quieto':
        P['up'] = [0, 0, 1, 1, 1, 0][k]; P['hair'] = [0, 0, 0, 1, 1, 0][k]
        for h in hands: h[1] += P['up']
        if not side: hands[0][0] -= [0, 0, 0, 1, 0, 0][k]; hands[1][0] += [0, 0, 0, 1, 0, 0][k]
    elif name == 'caminar':
        sw = [0, 2, 3, 2, 0, -2, -3, -2][k] * (2 if run else 1)
        P['up'] = [0, 1, 1, 0, 0, 1, 1, 0][k] + (1 if run else 0)
        P['hair'] = [0, 0, 1, 1, 0, 0, 1, 1][k]
        P['hem'] = [0, 1, 1, 0, 0, -1, -1, 0][k]
        if side:
            P['legdx'] = [2, 3, 2, 0, -2, -3, -2, 0][k]
            P['liftA'] = [1, 2, 1, 0, 0, 0, 0, 0][k]; P['liftB'] = [0, 0, 0, 0, 1, 2, 1, 0][k]
            hands[0][0] += -sw // (1 if run else 2) if run else -sw
            hands[0][1] += P['up'] - abs(sw) // 2 - (3 if run else 0)
            if run: P['lean'] = 2
        else:
            P['liftA'] = [2, 3, 1, 0, 0, 0, 0, 0][k]; P['liftB'] = [0, 0, 0, 0, 2, 3, 1, 0][k]
            hands[1][1] += P['up'] - max(sw, 0) - (2 if run else 0); hands[1][0] -= 1 if sw > 0 else 0
            hands[0][1] += P['up'] - max(-sw, 0) - (2 if run else 0); hands[0][0] += 1 if sw < 0 else 0
    elif name == 'salto':
        P['up'] = [2, 0, 0][k]; P['liftA'] = P['liftB'] = [0, 3, 1][k]; P['hair'] = [1, 1, -1][k]
        for i, h in enumerate(hands):
            out = -1 if (i == 0 and not side) else 1
            h[0] += out * [0, 2, 3][k]; h[1] += [1, -3, -6][k] + P['up']
    elif name == 'dash':
        P['up'] = 2; P['hair'] = -1; P['hem'] = -2; P['lean'] = 2 if side else 0
        for i, h in enumerate(hands):
            out = -1 if (i == 0 and not side) else 1
            if side: h[0] -= 5; h[1] -= 3 - k
            else: h[0] += out * 3; h[1] -= 2
    elif name == 'levitar':
        P['hem'] = [-1, 0, 1, 0][k]
        for i, h in enumerate(hands):
            out = -1 if (i == 0 and not side) else 1
            h[0] += out * 2; h[1] += [-2, -3, -3, -2][k]
    elif name == 'atacar' and cls not in ('fuerza', 'magia'):          # combo de puñetazos
        P['up'] = [1, 0, 1, 0, 0, 0][k]
        if side:
            hands[0] = [[OX + 13, 31], [OX + 24, 29], [OX + 20, 31], [OX + 25, 28], [OX + 24, 28], [OX + 16, 37]][k]
            if k in (1, 3): P['fx'] = ('golpe', (hands[0][0] + 2, hands[0][1]))
        else:
            r = [[OX + 21, 33], [OX + 29, 29], [OX + 25, 31], [OX + 23, 36], [OX + 23, 37], [OX + 22, 37]][k]
            l = [[OX + 9, 36], [OX + 9, 37], [OX + 9, 35], [OX + 1, 29], [OX + 3, 30], [OX + 9, 37]][k]
            if back: r, l = [OX + 31 - l[0] + 2 * OX - 2 * OX, l[1]], [OX + 31 - r[0], r[1]]
            hands = [l, r]
            if k == 1: P['fx'] = ('golpe', ((hands[1][0] + 2), hands[1][1]))
            if k == 3: P['fx'] = ('golpe', ((hands[0][0] - 1), hands[0][1]))
    # armas
    if cls == 'fuerza':
        grip = hands[W_I]
        flip = back and not side
        if name == 'atacar':
            P['up'] = [0, 0, 1, 2, 3, 1][k]
            if side:
                grip = [[OX + 15, 22], [OX + 14, 18], [OX + 18, 24], [OX + 21, 30], [OX + 22, 34], [OX + 16, 37]][k]
            else:
                grip = [[OX + 22, 22], [OX + 20, 17], [OX + 22, 24], [OX + 24, 30], [OX + 24, 34], [OX + 22, 37]][k]
                if back: grip = [OX + 31 - grip[0], grip[1]]
            ang = [-80, -110, -20, 40, 75, -65][k]
            if k == 5: grip = [OX + (17 if side else (8 if back else 23)), 33]; ang = -150 if side else -65
            if k == 4: P['fx'] = ('polvo', None)
        else:
            # el hacha descansa sobre el hombro; se mece al caminar
            base_grip = [OX + 17, 32] if side else [OX + 23, 32]
            if back and not side: base_grip = [OX + 8, 32]
            sway = {'quieto': [0, 0, 1, 1, 1, 0][k % 6], 'caminar': [0, 1, 1, 0, 0, 1, 1, 0][k % 8], 'salto': [2, -2, -3][k % 3],
                    'dash': 1, 'levitar': [-1, -2, -2, -1][k % 4]}[name]
            grip = [base_grip[0], base_grip[1] + sway + (P['up'] if name != 'salto' else 0)]
            ang = -150 if side else -65
            if name == 'caminar': ang += [0, 3, 6, 3, 0, -3, -6, -3][k] * (-1 if side else 1)
            if name == 'dash': ang = 175 if side else -40
        if flip or (side and name == 'atacar' and False): ang = 180 - ang
        hands[W_I] = list(grip)
        P['weapon'] = ('hacha', tuple(grip), ang)
        if name == 'atacar' and k in (2, 3): P['fx'] = ('estela', None)
    elif cls == 'magia':
        grip = [hands[W_I][0] + (4 if side else 1), hands[W_I][1] - 4]  # de perfil lo lleva delante
        ang = -90
        if name == 'quieto': ang = [-90, -88, -86, -86, -88, -90][k]
        elif name == 'caminar': ang = -90 + [0, 3, 6, 3, 0, -3, -6, -3][k]
        elif name == 'salto': ang = [-90, -70, -110][k]
        elif name == 'dash': ang = -10 if side else -30
        elif name == 'levitar': grip = [grip[0], grip[1] - 4]; ang = [-92, -88, -86, -90][k]
        elif name == 'atacar':                                          # floritura: gira el bastón y lanza
            ang = [-90, 0, 90, 180, -90, -90][k]
            grip = [OX + (20 if side else 23), [30, 30, 30, 30, 22, 31][k]]
            if back and not side: grip[0] = OX + 8
            if k == 4: P['fx'] = ('hechizo', None)
        if back and not side and name != 'atacar': ang = -180 - ang if ang != -90 else -90
        hands[W_I] = [grip[0], grip[1]]
        P['weapon'] = ('baston', tuple(grip), ang)
    P['shoulders'] = sh; P['hands'] = [tuple(h) for h in hands]; P['W_I'] = W_I
    return P

def build_frame(cls, view, base, name, k):
    side = view == 'lado'
    P = pose(cls, view, name, k)
    g = base
    if side:
        legA = lambda x, y, c: y >= 37 and c in 'PFf'
        legB = lambda x, y, c: y >= 37 and c in 'pQ'
        g = move(g, legA, P['legdx'], -P['liftA']); g = move(g, legB, -P['legdx'], -P['liftB'])
    else:
        g = move(g, lambda x, y, c: y >= 37 and x <= OX + 15 and c in LEGS, 0, -P['liftA'])
        g = move(g, lambda x, y, c: y >= 37 and x >= OX + 16 and c in LEGS, 0, -P['liftB'])
    if P['hem']: g = move(g, lambda x, y, c: y >= 37 and c not in LEGS, P['hem'], 0)
    if P['up']: g = move(g, lambda x, y, c: y < 37 and c not in LEGS, 0, P['up'])
    if P['lean']:
        g = move(g, lambda x, y, c: y < 14 + P['up'], P['lean'], 0)
        g = move(g, lambda x, y, c: 14 + P['up'] <= y < 30 + P['up'], P['lean'] // 2, 0)
    if P['hair']: g = move(g, lambda x, y, c: c in HAIR and (y >= 15 or x <= OX + 7 or x >= OX + 24), 0, P['hair'])
    style = 'fuerza' if cls == 'fuerza' else 'coat'
    sh = [(x + (P['lean'] // 2 if side else 0), y + P['up']) for x, y in P['shoulders']]
    tip = None
    for i, (s, h) in enumerate(zip(sh, P['hands'])):
        draw_arm(g, s, h, style)
    if P['weapon']:
        kind, grip, ang = P['weapon']
        tip = draw_axe(g, grip, ang) if kind == 'hacha' else draw_staff(g, grip, ang)
        draw_hand(g, grip, style)                                       # la mano agarra el arma por encima
    if cls == 'defensa': draw_pauldrons(g, view, P['up'])
    return g, P, tip

# ---------- efectos ----------
def mask_of(img):
    a = img.split()[3]; return {(x, y) for y in range(H) for x in range(W) if a.getpixel((x, y)) > 0}

def ring(mask, r):
    out = set()
    for (x, y) in mask:
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                p = (x + dx, y + dy)
                if p not in mask and abs(dx) + abs(dy) <= r: out.add(p)
    return out

def px(img, x, y, rgba):
    if 0 <= x < W and 0 <= y < H:
        img.alpha_composite(Image.new('RGBA', (1, 1), rgba), (x, y))

def effects(cls, view, t, name, k, sprite, P, tip, prev_tip, prev_w=None):
    back = Image.new('RGBA', (W, H), (0, 0, 0, 0)); front = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    pulse = math.sin(t * 2 * math.pi / 4)
    m = mask_of(sprite)
    if cls == 'fuerza':
        r1, r2 = ring(m, 1), ring(m, 2)
        for (x, y) in r2 - r1: px(back, x, y, (255, 40, 30, int(35 + 20 * pulse)))
        for (x, y) in r1: px(back, x, y, (255, 70, 40, int(80 + 35 * pulse)))
        for i in range(3):
            ex = OX + [9, 22, 15][i]; ey = 34 - ((t * 3 + i * 7) % 22)
            px(front, ex + (t + i) % 2, ey, (255, 140, 70, 210))
    elif cls == 'defensa':
        for i in range(3):
            a = t * 2 * math.pi / 10 + i * 2 * math.pi / 3
            cx, cy = round(OX + 16 + 14 * math.cos(a)), round(30 + 4 * math.sin(a))
            layer = front if math.sin(a) > 0 else back
            shape = {(0, -3), (-1, -2), (0, -2), (1, -2), (-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 2)}
            for (dx, dy) in ring(shape, 1): px(layer, cx + dx, cy + dy, (30, 60, 100, 255))
            for (dx, dy) in shape: px(layer, cx + dx, cy + dy, (150, 222, 246, 255) if dx >= 0 else (100, 176, 220, 255))
            px(layer, cx, cy - 2, (255, 255, 255, 255))
    elif cls == 'magia' and tip:
        ox, oy = tip
        big = name in ('levitar', 'dash', 'atacar')
        rad = 3 + (1 if big else 0) + (1 if pulse > 0 else 0)
        for y in range(oy - rad, oy + rad + 1):
            for x in range(ox - rad, ox + rad + 1):
                d = math.hypot(x - ox, y - oy)
                if d <= rad and (x, y) not in m: px(back, x, y, (140, 240, 255, int(160 * (1 - d / rad))))
        for i in range(3 if big else 2):
            a = t * 1.3 + i * 2.1
            px(front, round(ox + (rad + 1) * math.cos(a)), round(oy + (rad + 1) * math.sin(a)), (220, 250, 255, 230))
    fx = P['fx']
    if fx and fx[0] == 'golpe':                                         # destello del puñetazo
        x, y = fx[1]
        col = {'velocidad': (120, 230, 255, 255), 'defensa': (170, 235, 255, 255)}.get(cls, (255, 245, 200, 255))
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)): px(front, x + dx, y + dy, col)
        for dx, dy in ((2, 2), (-2, -2), (2, -2), (-2, 2)): px(front, x + dx, y + dy, col[:3] + (150,))
    if fx and fx[0] == 'estela' and prev_w and P['weapon']:             # arco del hachazo
        _, grip, ang = P['weapon']; a0 = prev_w[2]
        steps = max(2, int(abs(ang - a0) / 6))
        for i in range(steps + 1):
            a = a0 + (ang - a0) * i / steps
            for rr in (AXE_LEN + 2, AXE_LEN + 4):
                x, y = polar(grip, a, rr); px(back, x, y, (255, 235, 215, 70 + 120 * i // steps))
    if fx and fx[0] == 'polvo' and tip:
        for dx, dy in ((-4, 0), (-3, -1), (-2, -2), (3, -1), (4, 0), (2, -2), (0, -3), (-5, -1), (5, -1)):
            px(front, tip[0] + dx, min(46, tip[1]) + dy, (200, 180, 150, 200))
    if fx and fx[0] == 'hechizo' and tip:                               # descarga mágica del bastón
        ox, oy = tip
        for rad in (5, 7):
            for a in range(0, 360, 20):
                px(front, round(ox + rad * math.cos(math.radians(a))), round(oy + rad * math.sin(math.radians(a))), (180, 245, 255, 220 if rad == 5 else 120))
    out = back; out.alpha_composite(sprite); out.alpha_composite(front)
    return out

def outline(g):
    out = [row[:] for row in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.': continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and g[ny][nx] != '.':
                    out[y][x] = 'O'; break
    return out

def render(g, pal):
    g = outline(g)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.': img.putpixel((x, y), pal[g[y][x]] + (255,))
    return img

PAL.update({'X': (196, 204, 214), 'V': (60, 64, 76), 'W': (120, 82, 50), 'w': (240, 248, 255)})
NAMES = ['base', 'velocidad', 'fuerza', 'defensa', 'magia']
LABELS = ['Base', 'Velocidad', 'Fuerza', 'Defensa', 'Magia']
sheets = {}
for n in NAMES:
    sheet = Image.new('RGBA', (W * NFR, H * len(VIEWS)), (0, 0, 0, 0))
    for r, v in enumerate(VIEWS):
        g0, pal = make(n, v)
        g0 = shift_all(g0, OX)
        prev_tip = None; prev_w = None
        for c, (name, k) in enumerate(COLS):
            g, P, tip = build_frame(n, v, g0, name, k)
            img = effects(n, v, c, name, k, render(g, pal), P, tip, prev_tip, prev_w)
            sheet.paste(img, (c * W, r * H))
            prev_tip = tip; prev_w = P['weapon']
    sheet.save(f'{OUT}/protagonista_{n}.png')
    sheets[n] = sheet

def cell(n, row, col, flip=False):
    im = sheets[n].crop((col * W, row * H, col * W + W, row * H + H))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

if __name__ == '__main__':
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
    SC = 3; SW, SH = W * SC, H * SC
    DIRS = [(0, False), (2, False), (4, False), (1, True)]               # abajo, derecha, arriba, abajo-izquierda
    start = {}
    c = 0
    for name, n in ANIM: start[name] = c; c += n
    seq = []
    for name, reps, dur in [('quieto', 1, 180), ('caminar', 2, 90), ('atacar', 2, 110), ('salto', 1, 160), ('dash', 1, 120), ('levitar', 1, 150)]:
        n = dict(ANIM)[name]
        for _ in range(reps):
            for k in range(n): seq.append((name, start[name] + k, dur))
    gif, durs = [], []
    for t, (name, col, dur) in enumerate(seq):
        fr = Image.new('RGB', (len(DIRS) * (SW + 6) + 110, len(NAMES) * (SH + 6) + 36), (34, 30, 42))
        d = ImageDraw.Draw(fr)
        for r, n in enumerate(NAMES):
            y = 6 + r * (SH + 6)
            d.text((8, y + SH / 2 - 9), LABELS[r], fill=(235, 230, 240), font=font)
            for kx, (row, flip) in enumerate(DIRS):
                cc = col
                if name == 'salto' and n == 'magia': cc = start['levitar'] + t % 4
                x = 104 + kx * (SW + 6)
                d.rectangle([x, y, x + SW, y + SH], fill=(52, 48, 62))
                im = cell(n, row, cc, flip).resize((SW, SH), Image.NEAREST); fr.paste(im, (x, y), im)
        d.text((104, len(NAMES) * (SH + 6) + 8), name, fill=(170, 165, 185), font=font)
        gif.append(fr); durs.append(dur)
    gif[0].save(f'{OUT}/protagonista_animado.gif', save_all=True, append_images=gif[1:], duration=durs, loop=0)
    print('ok', NFR)
