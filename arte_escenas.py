"""Escenas pequenas (intro, finales y titulo) para draw-cutscene-image. Se generan desde arte.py.
Cada escena -> cut/<nombre>.png (tileset de tiles unicos 8x8) + cut/<nombre>.tmx (nametable base 1)."""
import os, random
from arte import Cv, glyph_grid

def stars(cv, n, seed, ymax=None, cols='wwwwlc'):
    r = random.Random(seed)
    for _ in range(n): cv.px(r.randrange(cv.w), r.randrange(ymax or cv.h), r.choice(cols))

def station(cv, cx, cy, s=1):
    """estacion pequena: anillo + eje + paneles solares (s=1 normal)."""
    rx, ry = 12*s, 5*s
    cv.ell(cx-rx, cy-ry, cx+rx, cy+ry, 'g'); cv.ell(cx-rx+2, cy-ry+2, cx+rx-2, cy+ry-2, 'k')
    cv.r(cx-1, cy-9*s, cx+1, cy+9*s, 'g'); cv.r(cx-2*s, cy-3*s, cx+2*s, cy+3*s, 'l')
    for sx in (-1, 1):
        x0 = cx + sx*(4*s) - (4*s if sx < 0 else 0)
        cv.r(x0, cy-9*s, x0+4*s, cy-6*s, 'b'); cv.box(x0, cy-9*s, x0+4*s, cy-6*s, 'l')
    cv.px(cx, cy-9*s, 'R')

def earth(cv, cx, cy, r):
    cv.ell(cx-r, cy-r, cx+r, cy+r, 'b')
    cv.ell(cx-r+3, cy-r+2, cx-r+10, cy-r+6, 'G'); cv.ell(cx+2, cy-r+4, cx+9, cy-r+9, 'G')
    cv.r(cx-r+4, cy-r+9, cx-r+12, cy-r+9, 'w')

def eye(cv, cx, cy, r, col='G'):
    cv.ell(cx-r, cy-r, cx+r, cy+r, col); cv.ell(cx-r+2, cy-r+2, cx+r-2, cy+r-2, 'k')
    cv.ell(cx-r//2, cy-r//2, cx+r//2, cy+r//2, 'c'); cv.px(cx-1, cy-1, 'w')

def capsule(cv, x, y, flame=True):
    cv.ell(x, y, x+13, y+7, 'g'); cv.r(x+2, y+3, x+11, y+3, 'l'); cv.ell(x+8, y+2, x+11, y+5, 'c')
    cv.r(x+1, y+6, x+12, y+6, 'k')
    if flame:
        cv.r(x-4, y+3, x-1, y+4, 'O'); cv.r(x-7, y+3, x-5, y+3, 'y'); cv.px(x-8, y+4, 'R')

def scene_intro1():
    cv = Cv(64, 48, 'k'); stars(cv, 40, 1)
    earth(cv, 52, 56, 26); station(cv, 22, 20); return cv

def scene_intro2():
    cv = Cv(64, 48, 'r'); cv.r(0, 36, 63, 47, 'k')
    for x in range(0, 64, 8): cv.r(x, 0, x, 35, 'k')
    cv.r(24, 8, 39, 35, 'g'); cv.r(24, 8, 25, 35, 'l'); cv.r(39, 8, 39, 35, 'k')
    cv.r(27, 12, 36, 32, 'k'); cv.r(28, 14, 35, 30, 'R'); cv.r(30, 17, 33, 27, 'O'); cv.r(31, 20, 32, 24, 'y')
    cv.r(8, 22, 23, 25, 'g'); cv.r(8, 22, 23, 22, 'l'); cv.r(14, 22, 17, 25, 'k')       # tuberia rota
    for (x, y) in ((12, 18), (16, 17), (14, 14), (18, 19), (10, 20)): cv.px(x, y, 'y'); cv.px(x+1, y-1, 'w')
    cv.r(48, 4, 55, 9, 'R'); cv.r(50, 5, 53, 8, 'y'); cv.px(51, 6, 'w')                  # alarma
    cv.r(0, 36, 63, 36, 'O')
    return cv

def scene_intro3():
    cv = Cv(64, 48, 'k'); stars(cv, 36, 3)
    earth(cv, 12, 60, 24); station(cv, 14, 14, 1)
    capsule(cv, 40, 22); cv.r(30, 25, 33, 25, 'l'); cv.px(26, 25, 'l')
    return cv

def scene_intro4():
    cv = Cv(64, 48, 'k')
    cv.r(0, 0, 63, 47, 'n'); cv.r(0, 40, 63, 47, 'g'); cv.r(0, 40, 63, 40, 'l')
    # capsula criogenica con Iria
    cv.r(6, 24, 33, 40, 'g'); cv.r(6, 24, 33, 25, 'l'); cv.r(8, 27, 31, 36, 'c'); cv.r(8, 27, 31, 27, 'w')
    cv.r(10, 30, 15, 34, 'h' if False else 'r'); cv.r(12, 31, 16, 35, 's'); cv.r(17, 32, 29, 35, 'O'); cv.px(14, 32, 'k')
    cv.px(8, 38, 'G'); cv.px(10, 38, 'G'); cv.px(12, 38, 'R')
    # ojo de ORFEO en pantalla
    cv.r(38, 6, 60, 30, 'k'); cv.box(38, 6, 60, 30, 'g'); eye(cv, 49, 18, 8)
    cv.r(41, 9, 45, 9, 'G'); cv.r(53, 9, 57, 9, 'G'); cv.r(41, 27, 45, 27, 'G')
    return cv

def scene_fin_a():
    cv = Cv(64, 48, 'k'); stars(cv, 34, 5)
    station(cv, 18, 24, 1); capsule(cv, 40, 8, False)
    for x in range(26, 41, 3): cv.px(x, 18 - (x-26)//2, 'c')                    # senal
    eye(cv, 52, 38, 6, 'G')
    return cv

def scene_fin_b():
    cv = Cv(64, 48, 'k'); stars(cv, 30, 9)
    earth(cv, 48, 54, 22)
    # estacion apagada: solo anillo oscuro y una ultima luz
    cv.ell(8, 12, 40, 28, 'n'); cv.ell(11, 15, 37, 25, 'k'); cv.r(23, 4, 25, 36, 'n'); cv.r(20, 17, 28, 23, 'n')
    cv.px(24, 20, 'y')
    return cv

def scene_titulo():
    cv = Cv(112, 64, 'k'); stars(cv, 55, 11, 40)
    earth(cv, 100, 86, 32); station(cv, 22, 20)
    def text(s, x, y, sc, col, sh=None):
        cx = x
        for ch in s:
            if ch == ' ': cx += 3*sc; continue
            grid = glyph_grid(ch)
            if sh:
                for yy, row in enumerate(grid):
                    for xx, v in enumerate(row):
                        if v == 'X': cv.r(cx+xx*sc+1, y+yy*sc+1, cx+xx*sc+sc, y+yy*sc+sc, sh)
            for yy, row in enumerate(grid):
                for xx, v in enumerate(row):
                    if v == 'X': cv.r(cx+xx*sc, y+yy*sc, cx+xx*sc+sc-1, y+yy*sc+sc-1, col)
            cx += (len(grid[0]) + 1) * sc
        return cx
    text("ESTACION", 12, 40, 2, 'y', 'r'); text("7", 94, 36, 3, 'O', 'r')
    return cv

SCENES = [('intro1', scene_intro1), ('intro2', scene_intro2), ('intro3', scene_intro3), ('intro4', scene_intro4),
          ('fin-a', scene_fin_a), ('fin-b', scene_fin_b), ('titulo', scene_titulo)]

def emit(name, cv, outdir):
    """Trocea en tiles 8x8 unicos -> tileset horizontal + tmx (indices base 1)."""
    assert cv.w % 8 == 0 and cv.h % 8 == 0
    uniq = {}; order = []; table = []
    for ty in range(cv.h // 8):
        row = []
        for tx in range(cv.w // 8):
            tile = cv.im.crop((tx*8, ty*8, tx*8+8, ty*8+8))
            key = tile.tobytes()
            if key not in uniq: uniq[key] = len(order) + 1; order.append(tile)
            row.append(uniq[key])
        table.append(row)
    from PIL import Image
    sheet = Image.new('RGBA', (8*len(order), 8))
    for i, t in enumerate(order): sheet.paste(t, (i*8, 0))
    sheet.save(os.path.join(outdir, name + '.png'))
    w, h = cv.w // 8, cv.h // 8
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<map version="1.0" orientation="orthogonal" renderorder="right-down" width="%d" height="%d" tilewidth="8" tileheight="8">' % (w, h),
           ' <tileset firstgid="1" name="tiles" tilewidth="8" tileheight="8" tilecount="%d" columns="%d">' % (len(order), len(order)),
           '  <image source="%s.png" width="%d" height="8"/>' % (name, 8*len(order)), ' </tileset>',
           ' <layer name="background" width="%d" height="%d">' % (w, h), '  <data encoding="csv">',
           ',\n'.join(','.join(map(str, r)) for r in table), '</data>', ' </layer>', '</map>']
    open(os.path.join(outdir, name + '.tmx'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    return len(order)

def emit_all(D):
    out = os.path.join(D, 'cut'); os.makedirs(out, exist_ok=True)
    for name, fn in SCENES:
        n = emit(name, fn(), out); print('escena', name, n, 'tiles unicos')
