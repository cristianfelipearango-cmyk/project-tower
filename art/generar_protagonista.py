# Protagonista estilo anime, 32x48, en 5 vistas (las otras 3 direcciones son espejo) y 19 cuadros por vista.
# Uso: python3 generar_protagonista.py <carpeta_salida>
# Filas de la hoja: 0 abajo, 1 abajo-lado, 2 lado, 3 arriba-lado, 4 arriba (mirando a la derecha).
# Columnas: 0-3 quieto, 4-9 caminar, 10-12 salto, 13-14 dash, 15-18 levitar.
from PIL import Image, ImageDraw, ImageFont
import math, sys
OUT = sys.argv[1]
W, H = 32, 48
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
def coat_front(g, back=False, tails=True):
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
        span(g, y, 8, 10, 'C'); span(g, y, 21, 23, 'C')
        put(g, [(8, y), (11, y), (12, y)], 'c'); put(g, [(23, y), (20, y)], 'g')
    if not back: put(g, [(13, 26), (13, 27), (18, 26), (18, 27)], 'g')
    span(g, 33, 11, 20, 'L')
    if not back: put(g, [(15, 33), (16, 33)], 'Y')
    span(g, 37, 8, 10, 'S'); span(g, 37, 21, 23, 'S'); put(g, [(8, 37)], 's')
    span(g, 38, 9, 10, 's'); span(g, 38, 21, 22, 'S')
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
    for y in range(27, 37):                                             # brazo cercano
        span(g, y, 15, 17, 'C'); put(g, [(15, y)], 'c'); put(g, [(17, y)], 'g')
    span(g, 37, 15, 17, 'S'); span(g, 38, 15, 16, 's')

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
        arms = [(15, 17)] if side else [(8, 10), (21, 23)]
        for a, b in arms:
            for y in range(27, 32): span(g, y, a, b, 'S'); put(g, [(a, y)], 's')
            for y in range(32, 39): span(g, y, a - 1, b + 1, 'G'); put(g, [(a - 1, y)], 'e'); put(g, [(b + 1, y)], 'j')
            span(g, 32, a - 1, b + 1, 'j')
    elif variant == 'defensa':
        pal.update({'C': (132, 142, 158), 'c': (96, 104, 118), 'g': (176, 186, 200), 'A': (196, 206, 218), 'a': (124, 132, 146), 'w': (236, 242, 248)})
        if side:
            span(g, 24, 14, 18, 'A'); span(g, 25, 13, 19, 'a')
            for y in range(26, 30): span(g, y, 13, 19, 'A'); put(g, [(13, y)], 'a'); put(g, [(19, y)], 'w')
            span(g, 29, 13, 19, 'a')
        else:
            span(g, 24, 13, 18, 'A'); span(g, 25, 12, 19, 'a'); put(g, [(18, 24)], 'w')
            for y in range(26, 30):
                span(g, y, 6, 11, 'A'); span(g, y, 20, 25, 'A'); put(g, [(6, y), (20, y)], 'a'); put(g, [(25, y), (11, y)], 'w')
            span(g, 29, 6, 11, 'a'); span(g, 29, 20, 25, 'a')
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
        sx = 20 if side else (4 if back else 27)
        for y in range(10, 47): put(g, [(sx, y)], 'W')
        put(g, [(sx, 4), (sx - 1, 5), (sx, 5), (sx + 1, 5), (sx - 1, 6), (sx, 6), (sx + 1, 6), (sx, 7)], 'Z')
        put(g, [(sx - 1, 6), (sx, 7)], 'z'); put(g, [(sx + 1, 5)], 'u')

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
def move(g, sel, dx, dy):
    out = [row[:] for row in g]; moved = []
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.' and sel(x, y, g[y][x]):
                moved.append((x + dx, y + dy, g[y][x])); out[y][x] = '.'
    for x, y, c in moved:
        if 0 <= x < W and 0 <= y < H: out[y][x] = c
    return out

def staff(x, y): return y >= 4 and (x <= 5 or x >= 25 or (x == 20 and y >= 26)) and False
def upper(x, y, c): return y < 37 and c not in LEGS
def hair_tips(x, y, c): return c in HAIR and (y >= 15 or x <= 7 or x >= 24)
def hem(x, y, c): return y >= 37 and c not in LEGS and c not in 'SsW'

def frames(g, view):
    side = view == 'lado'
    if side:
        legA = lambda x, y, c: y >= 37 and c in 'PFf'                    # pierna cercana
        legB = lambda x, y, c: y >= 37 and c in 'pQ'                     # pierna lejana
        armA = lambda x, y, c: 26 <= y <= 39 and 14 <= x <= 18 and c not in LEGS and c not in HAIR
        armB = None
    else:
        legA = lambda x, y, c: y >= 37 and x <= 15 and c in LEGS
        legB = lambda x, y, c: y >= 37 and x >= 16 and c in LEGS
        armA = lambda x, y, c: 26 <= y <= 39 and x <= 11 and c not in LEGS and c != 'W'
        armB = lambda x, y, c: 26 <= y <= 39 and 20 <= x <= 25 and c not in LEGS and c != 'W'
    f = []
    # quieto (4): respira y se encorva, cansado
    f.append(g)
    f.append(move(g, upper, 0, 1))
    s = move(g, upper, 0, 1); s = move(s, hair_tips, 0, 1)
    f.append(s)
    f.append(move(g, hair_tips, 0, 1))
    # caminar (6)
    for i in range(6):
        h = g
        step = [2, 1, 0, -2, -1, 0][i]
        if side:
            h = move(h, legA, step, 0); h = move(h, legB, -step, 0)
            if step: h = move(h, legA if abs(step) == 2 and step > 0 else legB, 0, -1)
            h = move(h, armA, -step // 2 if step else 0, 0)
            h = move(h, hem, -1 if step > 0 else (1 if step < 0 else 0), 0)
        else:
            if step > 0: h = move(h, legA, 0, -step)
            if step < 0: h = move(h, legB, 0, step)
            if step: 
                h = move(h, armB if step > 0 else armA, 0, -2)
                h = move(h, armA if step > 0 else armB, 0, 1)
            h = move(h, hem, 1 if step > 0 else (-1 if step < 0 else 0), 0)
        if i in (1, 4): h = move(h, upper, 0, 1)
        if i in (2, 5): h = move(h, hair_tips, 0, 1)
        f.append(h)
    # salto (3): agacharse, arriba, caída
    f.append(move(move(g, upper, 0, 2), hair_tips, 0, 1))
    j = move(move(g, legA, 0, -3), legB, 0, -3)
    j = move(j, armA, 0, -2)
    if armB: j = move(j, armB, 0, -2)
    f.append(move(j, hair_tips, 0, 1))
    k = move(move(g, legA, 0, -1), legB, 0, -2)
    k = move(k, armA, 0, -3)
    if armB: k = move(k, armB, 0, -3)
    f.append(move(k, hair_tips, 0, -1))
    # dash (2): se inclina hacia donde va
    if side or view.endswith('_lado'):
        d = move(g, lambda x, y, c: y < 14 and x > 5, 2, 0); d = move(d, lambda x, y, c: 14 <= y < 30 and x > 5, 1, 0)
        d = move(d, hem, -2, 0)
    else:
        d = move(g, upper, 0, 2); d = move(d, hem, 0, 0)
    f.append(d)
    f.append(move(d, hair_tips, -1 if side else 0, -1))
    # levitar (4): túnica ondea y brazos flotan
    for i in range(4):
        h = move(g, hem, [-1, 0, 1, 0][i], 0)
        if i in (1, 2):
            h = move(h, armA, 0, -1)
            if armB: h = move(h, armB, 0, -1)
        f.append(h)
    return f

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

NAMES = ['base', 'velocidad', 'fuerza', 'defensa', 'magia']
LABELS = ['Base', 'Velocidad', 'Fuerza', 'Defensa', 'Magia']
NFR = 19
sheets = {}
for n in NAMES:
    sheet = Image.new('RGBA', (W * NFR, H * len(VIEWS)), (0, 0, 0, 0))
    for r, v in enumerate(VIEWS):
        g, pal = make(n, v)
        fr = frames(g, v)
        assert len(fr) == NFR
        for c, fg in enumerate(fr):
            sheet.paste(render(fg, pal), (c * W, r * H))
    sheet.save(f'{OUT}/protagonista_{n}.png')
    sheets[n] = sheet

def cell(n, row, col, flip=False):
    im = sheets[n].crop((col * W, row * H, col * W + W, row * H + H))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

if __name__ == '__main__':
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    SC = 4; SW, SH = W * SC, H * SC
    # 8 direcciones: (fila, espejo)
    DIRS = [(0, False), (1, False), (2, False), (3, False), (4, False), (3, True), (2, True), (1, True)]
    seq = []
    for name, cols, reps, dur in [('quieto', [0, 1, 2, 3], 2, 260), ('caminar', [4, 5, 6, 7, 8, 9], 3, 110),
                                  ('salto / levitar', [10, 11, 11, 12], 1, 180), ('dash', [13, 14, 14], 1, 160)]:
        for _ in range(reps):
            for c in cols: seq.append((name, c, dur))
    gif = []; durs = []
    for t, (name, c, dur) in enumerate(seq):
        fr = Image.new('RGB', (8 * (SW + 8) + 16 + 120, len(NAMES) * (SH + 10) + 50), (34, 30, 42))
        d = ImageDraw.Draw(fr)
        for r, n in enumerate(NAMES):
            y = 10 + r * (SH + 10)
            d.text((10, y + SH / 2 - 10), LABELS[r], fill=(235, 230, 240), font=font)
            for k, (row, flip) in enumerate(DIRS):
                col = c
                if n == 'magia' and name.startswith('salto'): col = 15 + t % 4
                x = 130 + k * (SW + 8)
                d.rectangle([x, y, x + SW, y + SH], fill=(52, 48, 62))
                im = cell(n, row, col, flip).resize((SW, SH), Image.NEAREST); fr.paste(im, (x, y), im)
        d.text((130, len(NAMES) * (SH + 10) + 15), name, fill=(170, 165, 185), font=font)
        gif.append(fr); durs.append(dur)
    gif[0].save(f'{OUT}/protagonista_animado.gif', save_all=True, append_images=gif[1:], duration=durs, loop=0)
    # captura fija: caminar, cuadro 4, todas las direcciones
    gif[2 * 4 + 1].save(f'{OUT}/protagonista_direcciones.png')
    print('ok')
