# Protagonista estilo anime, 32x48: sombreado (luz desde arriba a la derecha) y contorno automático.
from PIL import Image, ImageDraw, ImageFont
import sys
OUT = sys.argv[1]
W, H = 32, 48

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
 'M': (196, 128, 118),
 'T': (232, 232, 238), 't': (186, 188, 202),
 'P': (60, 64, 86), 'p': (44, 47, 64), 'F': (46, 40, 44), 'f': (96, 86, 90),
 'L': (96, 66, 40), 'Y': (236, 196, 84),
 'C': (54, 60, 82), 'c': (38, 42, 58), 'g': (84, 94, 124),
}

def face(g):
    for y in range(10, 20): span(g, y, 11, 20, 'S')
    span(g, 20, 12, 19, 'S'); span(g, 21, 13, 18, 'S'); span(g, 22, 14, 17, 'S')
    for y in range(15, 20): put(g, [(11, y)], 's')                    # lado en sombra
    put(g, [(12, 20), (13, 21), (14, 22)], 's')
    for y in range(23, 26): span(g, y, 14, 17, 'S')                    # cuello
    span(g, 23, 14, 17, 'x'); put(g, [(14, 24), (14, 25)], 's')
    # ojos: rasgados, párpado pesado, iris con brillo
    put(g, [(10, 13), (11, 14), (12, 14), (13, 14)], 'E')
    put(g, [(11, 15)], 'E'); put(g, [(12, 15)], 'J'); put(g, [(13, 15)], 'i')
    put(g, [(12, 16), (13, 16)], 'I')
    put(g, [(21, 13), (18, 14), (19, 14), (20, 14)], 'E')
    put(g, [(20, 15)], 'E'); put(g, [(18, 15)], 'J'); put(g, [(19, 15)], 'i')
    put(g, [(18, 16), (19, 16)], 'I')
    put(g, [(12, 17), (19, 17)], 'B')                                  # ojeras suaves
    put(g, [(16, 18)], 's')                                            # nariz
    span(g, 20, 15, 16, 'M')                                           # boca pequeña

BANG_BOTTOM = {7: 20, 8: 21, 9: 18, 10: 16, 11: 12, 12: 13, 13: 12, 14: 14, 15: 11, 16: 12,
               17: 14, 18: 12, 19: 11, 20: 13, 21: 17, 22: 19, 23: 18, 24: 15}
HAIR_TOP = {7: 6, 8: 4, 9: 3, 10: 3, 11: 2, 12: 2, 13: 1, 14: 1, 15: 0, 16: 0, 17: 1,
            18: 2, 19: 2, 20: 1, 21: 1, 22: 3, 23: 4, 24: 5}

def hair(g):
    for x, top in HAIR_TOP.items():
        for y in range(top, BANG_BOTTOM[x] + 1):
            g[y][x] = 'D' if x <= 10 else 'H'                          # lado izquierdo en sombra
        if 0 <= BANG_BOTTOM[x] + 1 < H and g[BANG_BOTTOM[x] + 1][x] == 'S':
            g[BANG_BOTTOM[x] + 1][x] = 's'                             # sombra del flequillo en la cara
        g[BANG_BOTTOM[x]][x] = 'd'
    put(g, [(6, 7), (6, 8), (25, 6), (25, 7), (26, 6)], 'H')
    # brillo de anime en arco
    put(g, [(11, 5), (12, 4), (13, 4), (14, 4), (17, 4), (18, 4), (19, 5), (20, 5)], 'h')
    put(g, [(13, 4), (18, 4)], 'k')
    put(g, [(22, 6), (23, 7), (21, 8)], 'h')                           # borde iluminado a la derecha

def coat(g, tails=True):
    put(g, [(12, 24), (13, 24), (18, 24), (19, 24)], 'C')             # cuello alto
    span(g, 25, 11, 20, 'C'); span(g, 25, 14, 17, 'T')
    span(g, 26, 9, 22, 'C'); span(g, 26, 14, 17, 'T')
    for y in range(27, 37):
        span(g, y, 11, 20, 'C')
        if y < 31: span(g, y, 14, 17, 'T'); put(g, [(14, y)], 't')
        else: span(g, y, 15, 16, 'T'); put(g, [(15, y)], 't')
        span(g, y, 8, 10, 'C'); span(g, y, 21, 23, 'C')
        put(g, [(8, y), (11, y), (12, y)], 'c'); put(g, [(23, y), (20, y)], 'g')
    put(g, [(13, 26), (13, 27), (18, 26), (18, 27)], 'g')              # solapas
    span(g, 33, 11, 20, 'L'); put(g, [(15, 33), (16, 33)], 'Y')        # cinturón
    span(g, 37, 8, 10, 'S'); span(g, 37, 21, 23, 'S'); put(g, [(8, 37)], 's')
    span(g, 38, 9, 10, 's'); span(g, 38, 21, 22, 'S')
    for y in range(37, 44):                                            # piernas
        span(g, y, 12, 14, 'P'); span(g, y, 17, 19, 'P'); put(g, [(12, y), (17, y)], 'p')
    span(g, 44, 11, 14, 'F'); span(g, 45, 11, 14, 'F'); span(g, 44, 17, 20, 'F'); span(g, 45, 17, 20, 'F')
    put(g, [(14, 44), (20, 44)], 'f')
    if tails:                                                          # faldones del abrigo
        for y in range(37, 42):
            span(g, y, 10, 12, 'C'); span(g, y, 19, 21, 'C')
            put(g, [(10, y)], 'c'); put(g, [(21, y)], 'g')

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

def make(variant):
    g = blank(); pal = dict(PAL)
    face(g); coat(g, tails=variant != 'fuerza'); hair(g)
    if variant == 'velocidad':
        pal.update({'C': (70, 170, 214), 'c': (46, 120, 162), 'g': (140, 214, 242), 'F': (226, 234, 242), 'f': (255, 255, 255),
                    'R': (226, 70, 70), 'r': (170, 44, 50), 'K': (244, 244, 250), 'q': (196, 200, 216)})
        span(g, 8, 7, 24, 'R'); put(g, [(7, 8), (8, 8)], 'r')
        put(g, [(25, 8), (26, 9), (27, 9), (26, 10), (27, 11), (28, 11), (28, 10)], 'R'); put(g, [(27, 11), (28, 11)], 'r')
        span(g, 24, 12, 19, 'K'); span(g, 25, 11, 20, 'K'); put(g, [(11, 25), (12, 25)], 'q')     # bufanda
        put(g, [(21, 25), (22, 26), (23, 26), (24, 27), (25, 27), (25, 28), (26, 28)], 'K'); put(g, [(24, 27), (26, 28)], 'q')
    elif variant == 'fuerza':
        pal.update({'C': (200, 82, 50), 'c': (150, 56, 36), 'g': (236, 128, 88), 'G': (130, 82, 46), 'e': (92, 56, 30), 'j': (170, 116, 70)})
        for y in range(27, 33):
            span(g, y, 8, 10, 'S'); span(g, y, 21, 23, 'S'); put(g, [(8, y), (10, y), (21, y)], 's')
        for y in range(32, 39):
            span(g, y, 7, 11, 'G'); span(g, y, 20, 24, 'G')
            put(g, [(7, y), (20, y)], 'e'); put(g, [(11, y), (24, y)], 'j')
        span(g, 32, 7, 11, 'j'); span(g, 32, 20, 24, 'j')
    elif variant == 'defensa':
        pal.update({'C': (132, 142, 158), 'c': (96, 104, 118), 'g': (176, 186, 200), 'A': (196, 206, 218), 'a': (124, 132, 146), 'w': (236, 242, 248)})
        span(g, 24, 13, 18, 'A'); span(g, 25, 12, 19, 'a'); put(g, [(18, 24)], 'w')
        for y in range(26, 30):
            span(g, y, 6, 11, 'A'); span(g, y, 20, 25, 'A'); put(g, [(6, y), (20, y)], 'a'); put(g, [(25, y), (11, y)], 'w')
        span(g, 29, 6, 11, 'a'); span(g, 29, 20, 25, 'a')
        for y in range(30, 33): span(g, y, 13, 18, 'A'); put(g, [(13, y)], 'a'); put(g, [(18, y)], 'w')
    elif variant == 'magia':
        pal.update({'C': (112, 72, 190), 'c': (78, 48, 140), 'g': (154, 116, 226), 'R': (112, 72, 190), 'r': (78, 48, 140),
                    'T': (240, 220, 150), 't': (200, 172, 96), 'W': (120, 82, 50), 'Z': (159, 240, 255), 'z': (90, 200, 230), 'u': (240, 255, 255)})
        for y, (a, b) in enumerate([(13, 15), (12, 16), (12, 17), (11, 18), (10, 19), (9, 20), (8, 22)]):
            span(g, y, a, b, 'R'); put(g, [(a, y), (a + 1, y)], 'r')
        put(g, [(16, 0), (17, 0), (18, 1), (19, 1)], 'R'); put(g, [(19, 2), (20, 2)], 'r')
        span(g, 7, 5, 26, 'r'); span(g, 6, 8, 22, 'Y'); put(g, [(8, 6), (9, 6)], 't')
        for y in range(37, 46):                                        # túnica larga
            span(g, y, 10, 21, 'C'); put(g, [(10, y), (11, y)], 'c'); put(g, [(21, y)], 'g')
        span(g, 45, 10, 21, 'Y')
        for y in range(10, 47): put(g, [(27, y)], 'W')
        put(g, [(27, 4), (26, 5), (27, 5), (28, 5), (26, 6), (27, 6), (28, 6), (27, 7)], 'Z')
        put(g, [(26, 6), (27, 7)], 'z'); put(g, [(28, 5)], 'u')
    g = outline(g)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.': img.putpixel((x, y), pal[g[y][x]] + (255,))
    return img

names = ['base', 'velocidad', 'fuerza', 'defensa', 'magia']
labels = ['Base', 'Velocidad', 'Fuerza', 'Defensa', 'Magia']
sprites = {n: make(n) for n in names}
for n, im in sprites.items(): im.save(f'{OUT}/protagonista_{n}.png')
SC = 8; SW, SH = W * SC, H * SC
sheet = Image.new('RGB', (len(names) * (SW + 30) + 30, SH + 90), (34, 30, 42))
d = ImageDraw.Draw(sheet)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
for i, n in enumerate(names):
    x = 30 + i * (SW + 30)
    d.rectangle([x, 30, x + SW, 30 + SH], fill=(52, 48, 62))
    big = sprites[n].resize((SW, SH), Image.NEAREST); sheet.paste(big, (x, 30), big)
    tw = d.textlength(labels[i], font=font); d.text((x + (SW - tw) / 2, SH + 45), labels[i], fill=(235, 230, 240), font=font)
sheet.save(f'{OUT}/protagonista_preview.png')
print('ok')
