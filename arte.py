#!/usr/bin/env python3
"""Arte de Estacion 7 (primera version). Original, dibujado por codigo.
Uso: arte.py <carpeta del juego>   (escribe los PNG y rooms/bg-tiles.png)
Paleta: 15 colores CPC; alfa 0 = transparente (PAKET).
Los tamanos y recortes coinciden con estacion7.pak: no cambiarlos sin tocar el .pak."""
import os, sys
from PIL import Image

CPCRGB = {0:(0,0,0),1:(0,0,85),2:(0,0,255),3:(109,0,0),6:(255,0,0),10:(0,109,85),12:(109,109,0),
          13:(109,109,85),14:(109,109,255),15:(255,109,0),16:(255,109,85),18:(0,255,0),20:(0,255,255),
          24:(255,255,0),26:(255,255,255)}
# letra -> indice CPC
L = {'k':0,'n':1,'b':2,'r':3,'R':6,'t':10,'o':12,'g':13,'l':14,'O':15,'s':16,'G':18,'c':20,'y':24,'w':26}
RGB = {ch: CPCRGB[i] + (255,) for ch, i in L.items()}
RGB['h'] = RGB['r']          # pelo de Iria: rojo oscuro
RGB['.'] = (0, 0, 0, 0)

class Cv:
    def __init__(s, w, h, bg='.'):
        s.im = Image.new('RGBA', (w, h), RGB[bg]); s.w, s.h = w, h
    def px(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.im.putpixel((x, y), RGB[c])
    def r(s, x0, y0, x1, y1, c):       # rectangulo relleno, inclusivo
        for y in range(y0, y1+1):
            for x in range(x0, x1+1): s.px(x, y, c)
    def box(s, x0, y0, x1, y1, c):     # contorno
        s.r(x0, y0, x1, y0, c); s.r(x0, y1, x1, y1, c); s.r(x0, y0, x0, y1, c); s.r(x1, y0, x1, y1, c)
    def ell(s, x0, y0, x1, y1, c):     # elipse rellena
        cx, cy = (x0+x1)/2, (y0+y1)/2; rx, ry = (x1-x0+1)/2, (y1-y0+1)/2
        for y in range(y0, y1+1):
            for x in range(x0, x1+1):
                if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1.0: s.px(x, y, c)
    def asc(s, ox, oy, rows):          # sprite en ASCII ('.' = transparente, ' ' = no tocar)
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ' ': s.px(ox+i, oy+j, ch)
    def save(s, path): s.im.save(path)

def A(rows, w=None):
    w = w or len(rows[0])
    for r_ in rows: assert len(r_) == w, (len(r_), w, r_)
    return rows

# ===================================================================== JUGADOR (Iria) 8x16, 3 columnas x 4 filas
def player_sheet():
    cv = Cv(24, 64)
    head_f = ["..hhhh..", ".hhhhhh.", ".hssssh.", ".skssks.", "..ssss..", "..wwww.."]
    head_b = ["..hhhh..", ".hhhhhh.", ".hhhhhh.", ".hhhhhh.", "..hhhh..", "..ssss.."]
    body_f = [".OOOOOO.", "OOwwwwOO", "OOOOOOOO", "sOOyyOOs", ".OOOOOO."]
    body_b = [".OOOOOO.", "OOggggOO", "OOggggOO", "sOOyyOOs", ".OOOOOO."]
    legs = {'idle': [".OO..OO.", ".OO..OO.", ".OO..OO.", ".bb..bb.", ".bb..bb."],
            'w1':   [".OO..OO.", ".OO..OO.", ".OO..OO.", ".bb..bb.", ".bb....."],
            'w2':   [".OO..OO.", ".OO..OO.", ".OO..OO.", ".bb..bb.", ".....bb."]}
    head_l = ["..hhhh..", ".hhhhhh.", ".ssshhh.", ".skshhh.", "..sshh..", "...ss..."]
    body_l = ["..OOOO..", "..OwwO..", "..OOOO..", "..OysO..", "..OOOO.."]
    legs_l = {'idle': ["..OOO...", "..OOO...", "..OOO...", "..bbb...", ".bbbb..."],
              'w1':   ["..OOO...", ".OOO.rr.", ".OO..rr.", ".bb..rr.", "bbb..bb."],
              'w2':   ["..OOO...", "..rr.OOO", "..rr..OO", "..rr..bb", "..bb.bbb"]}
    for fr, key in enumerate(('idle', 'w1', 'w2')):
        cv.asc(fr*8, 0,  A(head_f + body_f + legs[key]))                  # abajo
        cv.asc(fr*8, 16, A(head_b + body_b + legs[key]))                  # arriba
        rows = A(head_l + body_l + legs_l[key])
        cv.asc(fr*8, 32, rows)                                            # izquierda
        cv.asc(fr*8, 48, [r_[::-1] for r_ in rows])                       # derecha = espejo
    return cv

# ===================================================================== TILES 8x8
TILES = [
 # --- suelos
 ('floorA',  ["llllllll","lggggggk","lggggggk","lggggggk","lggggggk","lggggggk","lggggggk","kkkkkkkk"]),
 ('floorB',  ["llllllll","lggggggk","lgkgggok","lggggggk","lggggggk","lgggkggk","lggggggk","kkkkkkkk"]),
 ('floorD',  ["kkkkkkkk","knnnnnnk","knnnnnnk","knnnnnnk","knnnnnnk","knnnnnnk","knnnnnnk","kkkkkkkk"]),
 ('floorC1', ["wwwwgggg","wwwwgggg","wwwwgggg","wwwwgggg","ggggwwww","ggggwwww","ggggwwww","ggggwwww"]),
 ('floorC2', ["ggggwwww","ggggwwww","ggggwwww","ggggwwww","wwwwgggg","wwwwgggg","wwwwgggg","wwwwgggg"]),
 # --- paredes azul marino (camara, pasillo, puente)
 ('wallN',   ["nnnnnnnb","nnnnnnnb","nnnnnnnb","nnnnnnnb","nnnnnnnb","nnnnnnnb","nnnnnnnb","bbbbbbbb"]),
 ('wallNp',  ["nnnnnnnb","nbnnnnnb","nnnnnnnb","nnnnnnnb","nnnnnnnb","nnnnnnnb","nbnnnnnb","bbbbbbbb"]),
 ('cornice', ["kkkkkkkk","kkkkkkkk","bbbbbbbb","nnnnnnnn","nnnnnnnn","kkkkkkkk","kkkkkkkk","kkkkkkkk"]),
 ('lamp',    ["nnnnnnnb","nkkkkkkb","nkcccckb","nkccccwb","nkkkkkkb","nnnnnnnb","nnnnnnnb","bbbbbbbb"]),
 ('vent',    ["nnnnnnnb","nggggggb","nkkkkkkb","nggggggb","nkkkkkkb","nggggggb","nkkkkkkb","bbbbbbbb"]),
 ('baseboard',["gggggggg","llllllll","gggggggg","gggggggg","kkkkkkkk","kkkkkkkk","kkkkkkkk","kkkkkkkk"]),
 ('hazard1', ["OOkkOOkk","OkkOOkkO","kkOOkkOO","kOOkkOOk","kkkkkkkk","kkkkkkkk","kkkkkkkk","kkkkkkkk"]),
 ('hazard2', ["kkOOkkOO","kOOkkOOk","OOkkOOkk","OkkOOkkO","kkkkkkkk","kkkkkkkk","kkkkkkkk","kkkkkkkk"]),
 # --- comedor (verde azulado)
 ('wallT',   ["ttttttto","ttttttto","ttttttto","ttttttto","ttttttto","ttttttto","ttttttto","oooooooo"]),
 ('wallTp',  ["ttttttto","tkkkkkto","tkwwwkto","tkwwwkto","tkwwwkto","tkkkkkto","ttttttto","oooooooo"]),
 # --- taller (oliva)
 ('wallO',   ["oooooook","oooooook","oooooook","oooooook","oooooook","oooooook","oooooook","kkkkkkkk"]),
 ('wallOp',  ["oooooook","okooookk","oooooook","oooookok","oooooook","okooookk","oooooook","kkkkkkkk"]),
 # --- reactor (rojo oscuro)
 ('wallR',   ["rrrrrrrk","rrrrrrrk","rrrrrrrk","rrrrrrrk","rrrrrrrk","rrrrrrrk","rrrrrrrk","kkkkkkkk"]),
 ('wallRp',  ["rrrrrrrk","rkrrrrrk","rrrrrrrk","rrrrrrrk","rrrrrrrk","rrrrrrrk","rkrrrrrk","kkkkkkkk"]),
 ('pipeH',   ["rrrrrrrk","OOOOOOOk","yyyyyyyk","OOOOOOOk","rrrrrrrk","rrrrrrrk","rrrrrrrk","kkkkkkkk"]),
 # --- subsalas (teclados)
 ('panelA',  ["nnnnnnnn","nbbbbbbn","nbnnnnbn","nbnnnnbn","nbnnnnbn","nbnnnnbn","nbbbbbbn","nnnnnnnn"]),
 ('panelB',  ["nnnnnnnn","nnnnnnnn","nnnnnnnn","nnnbbnnn","nnnbbnnn","nnnnnnnn","nnnnnnnn","nnnnnnnn"]),
]
TILE_IDX = {name: i+1 for i, (name, _) in enumerate(TILES)}   # indices TILED (base 1)
for _n, _rows in TILES: A(_rows, 8); assert len(_rows) == 8, _n
def tiles_sheet():
    cv = Cv(8*len(TILES), 8, 'k')
    for i, (_, rows) in enumerate(TILES): cv.asc(i*8, 0, rows)
    return cv

THEMES = {   # suelo(2), pared lisa, pared con panel, cornisa, zocalo, acentos en fila 2 (x) y fila 3 (x)
 'camara':  dict(fl=('floorA','floorB'), wl='wallN', wp='wallNp', rail='baseboard', acc='lamp', accx=(3,10), acc2='vent', acc2x=(6,)),
 'pasillo': dict(fl=('floorA','floorB'), wl='wallN', wp='wallNp', rail='hazard1', rail2='hazard2', acc='lamp', accx=(1,6,11), acc2='vent', acc2x=()),
 'pasillo2': dict(fl=('floorA','floorB'), wl='wallN', wp='wallNp', rail='hazard1', rail2='hazard2', acc='lamp', accx=(4,9), acc2='vent', acc2x=(1,12)),
 'comedor': dict(fl=('floorC1','floorC2'), wl='wallT', wp='wallTp', rail='baseboard', acc='wallTp', accx=(2,3,8,9), acc2='wallTp', acc2x=()),
 'taller':  dict(fl=('floorD','floorD'), wl='wallO', wp='wallOp', rail='baseboard', acc='wallOp', accx=(1,2,3,6,7,8,9,10,11,12), acc2='vent', acc2x=(5,)),
 'puente':  dict(fl=('floorA','floorB'), wl='wallN', wp='wallNp', rail='baseboard', acc='lamp', accx=(1,12), acc2='wallNp', acc2x=()),
 'reactor': dict(fl=('floorD','floorD'), wl='wallR', wp='wallRp', rail='hazard1', rail2='hazard2', acc='pipeH', accx=(), acc2='wallRp', acc2x=()),
}
def room_tiles(name, w, h):
    """(fondo, colision) como matrices de indices TILED base 1; colision: 1 = bloqueado, 0 = libre. Subsalas: colision None."""
    ti = TILE_IDX
    if name in ('taquilla', 'teclado'):
        return [[ti['panelA'] if (x in (0, w-1) or y in (0, h-1)) else ti['panelB'] for x in range(w)] for y in range(h)], None
    th = THEMES[name]; bg = []; col = []
    for y in range(h):
        brow = []; crow = []
        for x in range(w):
            c = 0
            if y == 0: t = ti['cornice']; c = 1
            elif y < 5:
                t = ti[th['wp'] if (x + y) % 5 == 0 else th['wl']]
                if y == 2 and x in th['accx']: t = ti[th['acc']]
                if y == 3 and x in th['acc2x']: t = ti[th['acc2']]
                if name == 'reactor' and y == 3: t = ti['pipeH']
                c = 1
            elif y == 5:
                t = ti[th['rail2'] if ('rail2' in th and x % 2) else th['rail']]; c = 1
            else:
                t = ti[th['fl'][(x + y) % 2]]
            brow.append(t); crow.append(c)
        bg.append(brow); col.append(crow)
    return bg, col

# ===================================================================== OBJETOS
def objs_puerta():
    cv = Cv(32, 32)
    for ox in (0, 16):                                 # marco comun
        cv.r(ox, 0, ox+15, 31, 'g'); cv.r(ox, 0, ox+15, 2, 'l'); cv.r(ox, 0, ox, 31, 'l'); cv.r(ox+15, 0, ox+15, 31, 'k')
    # abierta ("exit"): hueco oscuro con luz verde y hojas retraidas
    cv.r(3, 3, 12, 31, 'k'); cv.r(4, 4, 11, 31, 'n'); cv.r(5, 6, 10, 31, 'k'); cv.r(6, 8, 9, 30, 'n'); cv.r(7, 12, 8, 30, 'k')
    cv.r(2, 4, 3, 31, 'l'); cv.r(12, 4, 13, 31, 'g'); cv.r(6, 1, 9, 2, 'G'); cv.px(7, 1, 'w')
    # cerrada: dos hojas con junta central, luz roja y banda de peligro
    cv.r(19, 3, 28, 31, 'g'); cv.r(19, 3, 19, 31, 'l'); cv.r(28, 3, 28, 31, 'k'); cv.r(23, 3, 24, 31, 'k')
    cv.r(20, 6, 22, 7, 'l'); cv.r(25, 6, 27, 7, 'l')
    for xx in (20, 25):
        cv.r(xx, 12, xx+2, 24, 'o'); cv.r(xx, 12, xx+2, 12, 'g')
    for i in range(0, 10, 2): cv.r(19+i, 28, 20+i, 31, 'O')
    cv.r(19, 28, 28, 28, 'k'); cv.r(22, 1, 25, 2, 'R'); cv.px(23, 1, 'w')
    return cv

def objs_camara():
    cv = Cv(64, 40)
    # capsula criogenica (0,0)-(24,24)
    cv.r(0, 13, 23, 23, 'g'); cv.r(0, 13, 23, 14, 'l'); cv.r(0, 22, 23, 23, 'k'); cv.r(0, 13, 0, 23, 'l')
    cv.r(2, 15, 21, 20, 'n'); cv.r(2, 15, 21, 15, 'b')
    cv.r(3, 11, 20, 14, 'w'); cv.r(3, 11, 20, 11, 'l'); cv.r(3, 14, 20, 14, 'g'); cv.r(14, 9, 20, 10, 'w')
    cv.r(2, 1, 4, 14, 'g'); cv.r(2, 1, 2, 14, 'l'); cv.r(3, 1, 3, 10, 'k')
    cv.r(5, 1, 21, 9, 'c'); cv.r(5, 1, 21, 1, 'w'); cv.r(5, 9, 21, 9, 'l'); cv.r(21, 1, 21, 9, 'g')
    cv.r(8, 3, 10, 3, 'w'); cv.r(8, 4, 8, 6, 'w'); cv.r(14, 4, 16, 4, 'w')
    cv.px(6, 21, 'G'); cv.px(8, 21, 'G'); cv.px(10, 21, 'R'); cv.r(14, 21, 20, 21, 'b')
    # taquilla cerrada (24,0)-(40,24)
    cv.r(24, 0, 39, 23, 'g'); cv.r(24, 0, 39, 1, 'l'); cv.r(24, 0, 24, 23, 'l'); cv.r(39, 0, 39, 23, 'k'); cv.r(24, 23, 39, 23, 'k')
    cv.r(28, 3, 35, 9, 'k')
    for y in range(4, 9, 2): cv.r(29, y, 34, y, 'o')
    cv.r(27, 12, 36, 20, 'n'); cv.box(27, 12, 36, 20, 'k')
    for yy in range(14, 19, 2):
        for xx in (29, 32, 34): cv.px(xx, yy, 'y')
    cv.r(37, 10, 37, 14, 'k'); cv.px(26, 22, 'G')
    # taquilla abierta (40,0)-(56,24)
    cv.r(40, 0, 55, 23, 'k'); cv.r(41, 1, 54, 22, 'n'); cv.r(41, 12, 54, 12, 'g'); cv.r(41, 22, 54, 22, 'k'); cv.r(41, 1, 54, 1, 'b')
    cv.r(43, 14, 47, 21, 'w'); cv.r(43, 15, 47, 15, 'k'); cv.px(46, 19, 'y')
    cv.r(49, 17, 52, 21, 'O'); cv.r(49, 14, 50, 16, 'g')
    cv.r(40, 0, 43, 23, 'g'); cv.r(40, 0, 40, 23, 'l'); cv.r(43, 0, 43, 23, 'k')
    # altavoz (56,0)-(64,8)
    cv.r(56, 0, 63, 7, 'g'); cv.box(56, 0, 63, 7, 'k'); cv.r(57, 1, 62, 1, 'l'); cv.ell(58, 2, 61, 5, 'k'); cv.px(59, 3, 'g'); cv.px(62, 6, 'G')
    # planta seca en maceta (0,24) 8x16
    cv.asc(0, 24, A(["..y..y..",".y.oy.y.","..yooy..","y.yoo.y.",".yyoyy..","..yoo...","...o....","...o....","...o....","..yo....","........","OOOOOOOO",".OOOOOO.",".OrrrrO.",".OOOOOO.","..OOOO.."]))
    return cv

def objs_pasillo():
    cv = Cv(64, 32)
    for ox in (0, 16):
        cv.r(ox, 0, ox+15, 15, 'g'); cv.r(ox, 0, ox+15, 0, 'l'); cv.r(ox, 0, ox, 15, 'l')
        cv.r(ox+15, 0, ox+15, 15, 'k'); cv.r(ox, 15, ox+15, 15, 'k')
        cv.r(ox+2, 2, ox+13, 13, 'n'); cv.box(ox+2, 2, ox+13, 13, 'k')
        for xx in (ox+4, ox+7, ox+10): cv.r(xx, 4, xx+1, 9, 'k')
    # reposo: dos fusibles, hueco y piloto rojo
    cv.r(4, 4, 5, 9, 'O'); cv.r(7, 4, 8, 9, 'O'); cv.r(4, 4, 5, 4, 'y'); cv.r(7, 4, 8, 4, 'y'); cv.r(9, 11, 11, 12, 'R')
    # encendido: tres fusibles y piloto verde
    for xx in (20, 23, 26):
        cv.r(xx, 4, xx+1, 9, 'O'); cv.r(xx, 4, xx+1, 4, 'y')
    cv.r(25, 11, 27, 12, 'G'); cv.px(26, 11, 'w')
    # trampilla cerrada en el suelo (32,0) 24x8: hoja metalica con remaches y sin tirador
    cv.r(32, 0, 55, 7, 'k'); cv.r(33, 1, 54, 6, 'g'); cv.r(33, 1, 54, 1, 'l'); cv.r(33, 1, 33, 6, 'l')
    cv.r(43, 2, 44, 5, 'k')
    for xx in (35, 51): cv.px(xx, 3, 'k'); cv.px(xx, 5, 'k')
    # carro de limpieza (0,16) 16x16: cubo, fregona y ruedas
    cv.asc(0, 16, A(["...........www..","...........www..","............o...","............o...","..OOOO......o...","..yyyy......o...","..yyyy......o...","..yyyy......o...","..yyyy......o...","..yyyy......o...","llllllllllllllll","gggggggggggggggg","kkkkkkkkkkkkkkkk","..g..........g..","..g..........g..",".kkk........kkk."]))
    return cv

FONT_D = {  # digitos 4x6
 '0':["0110","1001","1001","1001","1001","0110"],'1':["0010","0110","0010","0010","0010","0111"],
 '2':["0110","1001","0001","0110","1000","1111"],'3':["1110","0001","0110","0001","0001","1110"],
 '4':["1001","1001","1111","0001","0001","0001"],'5':["1111","1000","1110","0001","0001","1110"],
 '6':["0110","1000","1110","1001","1001","0110"],'7':["1111","0001","0010","0010","0100","0100"],
 '8':["0110","1001","0110","1001","1001","0110"],'9':["0110","1001","0111","0001","0001","0110"]}
def digitos():
    cv = Cv(80, 16)
    for n in range(10):
        ox = n*8
        cv.r(ox, 0, ox+7, 7, 'k'); cv.r(ox, 0, ox, 7, 'b'); cv.r(ox+7, 0, ox+7, 7, 'b')
        for j, row in enumerate(FONT_D[str(n)]):
            for i, v in enumerate(row):
                if v == '1': cv.px(ox+2+i, 1+j, 'G')
    # boton 16x8 en (0,8): placa con "OK"
    cv.r(0, 8, 15, 15, 'g'); cv.r(0, 8, 15, 8, 'l'); cv.r(0, 8, 0, 15, 'l'); cv.r(15, 8, 15, 15, 'k'); cv.r(0, 15, 15, 15, 'k')
    cv.r(2, 10, 13, 13, 'k')
    cv.asc(3, 10, A(["GGG.G..G.", "G.G.G.G..", "G.G.GG...", "GGG.G.G.."])[:4] if False else A(["GGG.G..G", "G.G.G.G.", "G.G.GG..", "GGG.G.G."]))
    return cv

def items():
    cv = Cv(56, 12)
    cv.asc(0, 0, A(["........","wwwwwwww","wllllllw","wlssslGw","wlssslGw","wlllllly","wwwwwwww","wkkkkkkw","wkkkkkkw","wwwwwwww","wgggwwww","........"]))   # tarjeta
    cv.asc(8, 0, A(["..gg.gg.","..gg.gg.","..lgggl.","...gg.g.","...gg...","..OOO...","..OyO...","..OOO...","..OyO...","..OOO...","..rrr...","........"]))   # multiherramienta
    cv.asc(16, 0, A(["........","..gggg..","..gggg..",".cclllc.",".cwyyyc.",".cwy.yc.",".cwyyyc.",".cwy.yc.",".cwyyyc.",".cclllc.","..gggg..","..gggg.."]))   # fusible
    cv.asc(24, 0, A(["..g..g..",".g..g...","........","wwwwwwww","wrrrrrrw","wrrrrrrw","wwwwwwww",".wwwwww.",".wwwwww.",".wkwwkw.","..wwww..","........"]))   # cafe
    cv.asc(32, 0, A(["........","lllllll.","lgggggl.","lg.k.gl.","lgggggl.",".gggggl.",".gggggl.","lgggggl.","lg.k.gl.","lgggggl.","lllllll.","........"]))   # acoplamiento
    cv.asc(40, 0, A(["wwwwwwww","wnnnnnnw","wnsnsnnw","wnbnRnnw","wnbnRnnw","wnnnnnnw","wnsnsnnw","wnOnGnnw","wnOnGnnw","wnnnnnnw","wwwwwwww","........"]))   # foto
    cv.asc(48, 0, A(["........","..gggg..",".glllllg","gllgglgg","glg..glg","glg..glg","gllgglgg",".glllllg","..gggg..","...kk...","........","........"]))   # cinta
    for y in range(12):                      # los items no admiten transparencia: fondo negro (el del inventario)
        for x in range(56):
            if cv.im.getpixel((x, y))[3] == 0: cv.px(x, y, 'k')
    return cv

def objs_comedor():
    cv = Cv(48, 40)
    for ox, open_ in ((0, False), (16, True)):   # cafetera
        cv.r(ox, 0, ox+15, 23, 'g'); cv.r(ox, 0, ox+15, 1, 'l'); cv.r(ox, 0, ox, 23, 'l')
        cv.r(ox+15, 0, ox+15, 23, 'k'); cv.r(ox, 23, ox+15, 23, 'k')
        cv.r(ox+2, 3, ox+13, 8, 'n'); cv.box(ox+2, 3, ox+13, 8, 'k')
        cv.r(ox+4, 4, ox+5, 7, 'c'); cv.px(ox+11, 5, 'R'); cv.px(ox+11, 7, 'G')
        cv.r(ox+2, 10, ox+13, 12, 'r'); cv.px(ox+4, 11, 'y'); cv.px(ox+7, 11, 'y'); cv.px(ox+10, 11, 'y')
        cv.r(ox+5, 13, ox+10, 14, 'k'); cv.r(ox+3, 15, ox+12, 21, 'k')
        if open_:
            cv.r(ox+5, 17, ox+10, 21, 'w'); cv.r(ox+5, 17, ox+10, 17, 'r'); cv.r(ox+6, 15, ox+6, 16, 'c')
        else:
            cv.r(ox+3, 21, ox+12, 21, 'o')
    cv.r(32, 0, 39, 7, 'y'); cv.r(32, 0, 39, 0, 'O')           # nota
    for y in (2, 4, 6): cv.r(34, y, 37, y, 'r')
    cv.r(40, 0, 47, 7, 'g'); cv.r(41, 1, 46, 6, 'n')           # foto enmarcada
    for xx, c1 in ((42, 'R'), (44, 'c')):
        cv.px(xx, 2, 's'); cv.px(xx, 3, c1); cv.px(xx, 4, c1)
    cv.px(45, 5, 'y')
    # mesa (0,24) 24x16: tablero visto en perspectiva y patas
    cv.r(0, 24, 23, 29, 'o'); cv.r(0, 24, 23, 24, 'y'); cv.r(0, 29, 23, 29, 'k'); cv.r(1, 25, 22, 25, 'l')
    cv.r(1, 30, 3, 39, 'g'); cv.r(20, 30, 22, 39, 'g'); cv.r(1, 30, 1, 39, 'l'); cv.r(20, 30, 20, 39, 'l')
    cv.r(4, 30, 19, 31, 'k')
    # cartel «Dias sin accidentes: 0» (24,24) 16x8
    cv.r(24, 24, 39, 31, 'g'); cv.r(25, 25, 38, 30, 'w')
    cv.r(26, 26, 32, 26, 'k'); cv.r(26, 28, 32, 28, 'k')
    cv.r(34, 26, 36, 29, 'R'); cv.px(35, 27, 'w'); cv.px(35, 28, 'w')
    return cv

def objs_taller():
    cv = Cv(64, 24)
    for ox, on in ((0, False), (16, True)):      # Chispa
        cv.r(ox+2, 20, ox+5, 23, 'k'); cv.r(ox+10, 20, ox+13, 23, 'k'); cv.r(ox+3, 21, ox+4, 22, 'g'); cv.r(ox+11, 21, ox+12, 22, 'g')
        cv.r(ox+1, 10, ox+14, 20, 'g'); cv.r(ox+1, 10, ox+14, 10, 'l'); cv.r(ox+1, 10, ox+1, 20, 'l')
        cv.r(ox+14, 10, ox+14, 20, 'k'); cv.r(ox+1, 20, ox+14, 20, 'k')
        cv.r(ox, 12, ox, 17, 'g'); cv.r(ox+15, 12, ox+15, 17, 'g')
        cv.r(ox+4, 11, ox+11, 18, 'o'); cv.box(ox+4, 11, ox+11, 18, 'k')
        cv.ell(ox+3, 1, ox+12, 9, 'g'); cv.r(ox+3, 6, ox+12, 9, 'g'); cv.r(ox+3, 9, ox+12, 9, 'k')
        cv.r(ox+5, 3, ox+6, 3, 'w'); cv.r(ox+4, 4, ox+4, 6, 'l')
        cv.r(ox+5, 4, ox+10, 7, 'k')
        eye = 'c' if on else 'n'
        cv.r(ox+6, 5, ox+7, 6, eye); cv.r(ox+9, 5, ox+10, 5, eye)
        cv.r(ox+8, 0, ox+8, 1, 'g'); cv.px(ox+8, 0, 'y' if on else 'o')
        if on:
            cv.r(ox+5, 12, ox+10, 17, 'k'); cv.r(ox+6, 14, ox+9, 17, 'w'); cv.r(ox+6, 14, ox+9, 14, 'r'); cv.px(ox+7, 12, 'c')
            cv.px(ox+12, 8, 'y'); cv.px(ox+14, 7, 'y')
        else:
            cv.r(ox+6, 13, ox+9, 16, 'g'); cv.px(ox+7, 14, 'k'); cv.px(ox+8, 15, 'k')
    # banco de trabajo (32,0) 24x16
    cv.r(32, 0, 55, 3, 'o'); cv.r(32, 0, 55, 0, 'y'); cv.r(32, 3, 55, 3, 'k')
    cv.r(33, 4, 35, 15, 'g'); cv.r(52, 4, 54, 15, 'g'); cv.r(33, 4, 33, 15, 'l'); cv.r(52, 4, 52, 15, 'l')
    cv.r(36, 8, 51, 9, 'n'); cv.r(36, 8, 51, 8, 'b')
    cv.r(38, 5, 41, 7, 'l'); cv.r(38, 5, 41, 5, 'w'); cv.r(38, 7, 41, 7, 'g')
    cv.r(44, 6, 47, 7, 'O'); cv.r(44, 6, 47, 6, 'y'); cv.r(48, 6, 50, 6, 'l'); cv.px(51, 7, 'k')   # soldador sin punta
    cv.r(36, 12, 51, 14, 'k'); cv.r(38, 12, 40, 12, 'O'); cv.r(44, 13, 48, 13, 'y')
    cv.asc(56, 0, A(["........","..gggg..",".glllllg","gllgglgg","glg..glg","gllgglgg",".glllllg","..gggg.."]))   # cinta
    return cv

def objs_puente():
    cv = Cv(56, 24)
    # terminal de seguridad (0,0) 24x24
    cv.r(0, 2, 23, 18, 'g'); cv.r(0, 2, 23, 3, 'l'); cv.r(0, 2, 0, 18, 'l'); cv.r(23, 2, 23, 18, 'k')
    cv.r(2, 5, 21, 15, 'k'); cv.box(2, 5, 21, 15, 'n')
    cv.r(10, 7, 13, 7, 'w'); cv.r(10, 8, 10, 10, 'w'); cv.r(13, 8, 13, 10, 'w')       # candado: arco
    cv.r(8, 10, 15, 14, 'y'); cv.r(8, 10, 15, 10, 'O'); cv.r(8, 14, 15, 14, 'O'); cv.r(11, 11, 12, 12, 'k'); cv.px(11, 13, 'k')
    for yy in (7, 9): cv.r(3, yy, 5, yy, 'G'); cv.r(18, yy, 20, yy, 'G')
    cv.r(18, 13, 20, 13, 'G')
    cv.r(0, 19, 23, 23, 'n'); cv.r(0, 19, 23, 19, 'b'); cv.r(0, 23, 23, 23, 'k')
    cv.r(3, 20, 8, 22, 'k'); cv.r(3, 21, 8, 21, 'y'); cv.r(11, 20, 20, 22, 'g')
    for xx in (12, 14, 16, 18): cv.px(xx, 21, 'k')
    cv.px(10, 20, 'R'); cv.r(0, 0, 23, 1, 'l'); cv.r(2, 0, 21, 0, 'g')
    # ventana (24,0) 32x16 con la Tierra
    cv.r(24, 0, 55, 15, 'g'); cv.r(24, 0, 55, 0, 'l'); cv.r(24, 0, 24, 15, 'l'); cv.r(55, 0, 55, 15, 'k'); cv.r(24, 15, 55, 15, 'k')
    cv.r(26, 2, 53, 13, 'k')
    for sx, sy in ((28,4),(33,10),(37,3),(44,4),(49,11),(30,8),(51,3),(27,12),(46,2)): cv.px(sx, sy, 'w')
    cv.px(35, 6, 'l'); cv.px(52, 7, 'l')
    cv.ell(39, 6, 52, 14, 'b'); cv.r(42, 9, 44, 9, 'G'); cv.px(41, 8, 'G'); cv.r(47, 11, 49, 12, 'G'); cv.r(43, 12, 44, 12, 'G'); cv.px(42, 7, 'w'); cv.px(43, 7, 'w')
    cv.r(26, 13, 53, 13, 'n'); cv.r(26, 2, 53, 2, 'n'); cv.r(26, 2, 26, 13, 'n'); cv.r(53, 2, 53, 13, 'n')
    cv.r(40, 14, 52, 14, 'k')
    return cv

def objs_reactor():
    cv = Cv(64, 32)
    for ox, fixed in ((0, False), (16, True)):   # tuberia con acoplamiento
        cv.r(ox+4, 0, ox+11, 31, 'g'); cv.r(ox+4, 0, ox+5, 31, 'l'); cv.r(ox+11, 0, ox+11, 31, 'k')
        cv.r(ox+2, 12, ox+13, 17, 'l'); cv.r(ox+2, 12, ox+13, 12, 'w'); cv.r(ox+2, 17, ox+13, 17, 'k')
        for xx in (ox+3, ox+6, ox+9, ox+12): cv.px(xx, 14, 'k')
        if fixed:
            cv.r(ox+3, 13, ox+12, 16, 'g'); cv.r(ox+3, 13, ox+12, 13, 'l'); cv.r(ox+3, 15, ox+12, 15, 'y'); cv.r(ox+3, 16, ox+12, 16, 'k')
            cv.r(ox+7, 4, ox+8, 6, 'G')
        else:
            cv.r(ox+2, 14, ox+13, 15, 'k')
            for x_, y_ in ((1,18),(3,20),(2,23),(5,22),(9,19),(12,21),(13,24),(10,25)): cv.px(ox+x_, y_, 'c')
            for x_, y_ in ((2,19),(4,24),(11,20),(12,26)): cv.px(ox+x_, y_, 'w')
    # nucleo (32,0) 24x32
    ox = 32
    cv.r(ox+2, 28, ox+21, 31, 'n'); cv.r(ox+2, 28, ox+21, 28, 'b'); cv.r(ox, 29, ox+23, 31, 'g'); cv.r(ox, 29, ox+23, 29, 'l')
    cv.r(ox+3, 6, ox+20, 27, 'g'); cv.r(ox+3, 6, ox+4, 27, 'l'); cv.r(ox+20, 6, ox+20, 27, 'k')
    cv.r(ox+2, 4, ox+21, 7, 'l'); cv.r(ox+2, 4, ox+21, 4, 'w'); cv.r(ox+2, 7, ox+21, 7, 'k')
    cv.r(ox+6, 0, ox+17, 3, 'g'); cv.r(ox+6, 0, ox+17, 0, 'l')
    cv.r(ox+7, 9, ox+16, 24, 'k')
    cv.r(ox+8, 10, ox+15, 23, 'r'); cv.r(ox+9, 12, ox+14, 21, 'R'); cv.r(ox+10, 14, ox+13, 19, 'O'); cv.r(ox+11, 16, ox+12, 17, 'y')
    cv.px(ox+9, 11, 'w')
    cv.px(ox+5, 10, 'G'); cv.px(ox+5, 13, 'y'); cv.px(ox+5, 16, 'R'); cv.px(ox+18, 10, 'R'); cv.px(ox+18, 13, 'y'); cv.px(ox+18, 16, 'G')
    for yy in (22, 24, 26): cv.r(ox+5, yy, ox+7, yy, 'k'); cv.r(ox+16, yy, ox+18, yy, 'k')
    # extintor (56,0) 8x16
    cv.asc(56, 0, A([".kkkk...","..kg.k..","..gggk..","..kkk...",".RRRRR..","RRRRRRR.","RwwwwwR.","RwkkkwR.","RwwwwwR.","RRRRRRR.","RRRRRRR.","RRRRRRR.","RRRRRRR.","RRRRRRR.",".RRRRR..","..kkk..."]))
    return cv

# ===================================================================== FUENTE (alto 8; mayusculas 5x6, minusculas 5x5)
# Cada glifo: filas sobre la linea base (fila 6) y, opcionalmente, filas de descendente (fila 7). 'X' = pixel.
GL = {}
def g(ch, rows, desc=()): GL[ch] = (list(rows), list(desc))
g('A',[" XX ","X  X","X  X","XXXX","X  X","X  X"]); g('B',["XXX ","X  X","XXX ","X  X","X  X","XXX "])
g('C',[" XXX","X   ","X   ","X   ","X   "," XXX"]); g('D',["XXX ","X  X","X  X","X  X","X  X","XXX "])
g('E',["XXXX","X   ","XXX ","X   ","X   ","XXXX"]); g('F',["XXXX","X   ","XXX ","X   ","X   ","X   "])
g('G',[" XXX","X   ","X XX","X  X","X  X"," XXX"]); g('H',["X  X","X  X","XXXX","X  X","X  X","X  X"])
g('I',["XXX"," X "," X "," X "," X ","XXX"]); g('J',["  XX","   X","   X","   X","X  X"," XX "])
g('K',["X  X","X X ","XX  ","XX  ","X X ","X  X"]); g('L',["X   ","X   ","X   ","X   ","X   ","XXXX"])
g('M',["X   X","XX XX","X X X","X   X","X   X","X   X"]); g('N',["X  X","XX X","XXXX","X XX","X  X","X  X"])
g('O',[" XX ","X  X","X  X","X  X","X  X"," XX "]); g('P',["XXX ","X  X","X  X","XXX ","X   ","X   "])
g('Q',[" XX ","X  X","X  X","X XX","X  X"," XXX"]); g('R',["XXX ","X  X","X  X","XXX ","X X ","X  X"])
g('S',[" XXX","X   "," XX ","   X","   X","XXX "]); g('T',["XXXXX","  X  ","  X  ","  X  ","  X  ","  X  "])
g('U',["X  X","X  X","X  X","X  X","X  X"," XX "]); g('V',["X   X","X   X","X   X","X   X"," X X ","  X  "])
g('W',["X   X","X   X","X   X","X X X","XX XX","X   X"]); g('X',["X   X"," X X ","  X  ","  X  "," X X ","X   X"])
g('Y',["X   X"," X X ","  X  ","  X  ","  X  ","  X  "]); g('Z',["XXXX","   X","  X "," X  ","X   ","XXXX"])
g('0',[" XX ","X  X","X  X","X  X","X  X"," XX "]); g('1',[" X  ","XX  "," X  "," X  "," X  ","XXX "])
g('2',[" XX ","X  X","  X "," X  ","X   ","XXXX"]); g('3',["XXX ","   X"," XX ","   X","X  X"," XX "])
g('4',["  XX"," X X","X  X","XXXX","   X","   X"]); g('5',["XXXX","X   ","XXX ","   X","X  X"," XX "])
g('6',[" XX ","X   ","XXX ","X  X","X  X"," XX "]); g('7',["XXXX","   X","  X "," X  "," X  "," X  "])
g('8',[" XX ","X  X"," XX ","X  X","X  X"," XX "]); g('9',[" XX ","X  X"," XXX","   X","   X"," XX "])
g('a',[" XX ","   X"," XXX","X  X"," XXX"]); g('b',["X   ","X   ","XXX ","X  X","X  X","XXX "])
g('c',[" XXX","X   ","X   ","X   "," XXX"]); g('d',["   X","   X"," XXX","X  X","X  X"," XXX"])
g('e',[" XX ","X  X","XXXX","X   "," XXX"]); g('f',[" XX ","X   ","XXX ","X   ","X   ","X   "])
g('g',[" XXX","X  X","X  X"," XXX","   X"],[" XX "]); g('h',["X   ","X   ","XXX ","X  X","X  X","X  X"])
g('i',["X","","X","X","X","X"]); g('j',["  X","","  X","  X","  X","  X"],["XX "])
g('k',["X   ","X  X","X X ","XX  ","X X ","X  X"]); g('l',["X ","X ","X ","X ","X ","XX"])
g('m',["XXXX ","X X X","X X X","X X X","X X X"]); g('n',["XXX ","X  X","X  X","X  X","X  X"])
g('o',[" XX ","X  X","X  X","X  X"," XX "]); g('p',["XXX ","X  X","X  X","X  X","XXX "],["X   "])
g('q',[" XXX","X  X","X  X","X  X"," XXX"],["   X"]); g('r',["X XX","XX  ","X   ","X   ","X   "])
g('s',[" XXX","X   "," XX ","   X","XXX "]); g('t',[" X  ","XXX "," X  "," X  "," X  ","  XX"])
g('u',["X  X","X  X","X  X","X  X"," XXX"]); g('v',["X   X","X   X","X   X"," X X ","  X  "])
g('w',["X   X","X   X","X X X","X X X"," X X "]); g('x',["X  X","X  X"," XX ","X  X","X  X"])
g('y',["X  X","X  X","X  X"," XXX","   X"],[" XX "]); g('z',["XXXX","  X "," X  ","X   ","XXXX"])
g(' ',["   "]); g('!',["X","X","X","X"," ","X"]); g('.',[" "," "," "," "," ","X"]); g(',',[" "," "," "," "," ","X"],["X"])
g(':',[" ","X"," "," "," ","X"]); g(';',[" ","X"," "," "," ","X"],["X"]); g("'",["X","X"," "," "," "," "])
g('-',["   ","   ","XXX","   ","   ","   "]); g('?',[" XXX ","X   X","   X ","  X  ","     ","  X  "])
g('(',[" X","X ","X ","X ","X "," X"]); g(')',["X "," X"," X"," X"," X","X "])
g('$',[" XXXX","X X  "," XXX ","  X X","XXXX "," X   "]); g('&',[" XX  ","X  X "," XX  ","X  XX","X  X "," XX X"])
g('^',["  X  "," X X ","X   X","     ","     ","     "]); g('«',["   X"," XX ","XX  "," XX ","   X"]); g('»',["X   "," XX ","  XX"," XX ","X   "])
g('¡',["X"," ","X","X","X","X"]); g('¿',["  X  ","     ","  X  "," X   ","X   X"," XXX "])
g('œ',[" XX XX","X  X  X","X  XXXX","X  X   "," XX XXX"])
# acentos: caracter -> (base, tipo); la marca va 2 filas por encima de la letra (fila 0 para mayusculas y x-height 5)
ACC = {'é':('e','acute'),'è':('e','grave'),'ê':('e','circ'),'á':('a','acute'),'à':('a','grave'),'â':('a','circ'),
       'í':('i','acute'),'ì':('i','grave'),'î':('i','circ'),'ï':('i','uml'),'ó':('o','acute'),'ò':('o','grave'),'ô':('o','circ'),
       'ú':('u','acute'),'ù':('u','grave'),'û':('u','circ'),'ü':('u','uml'),'ñ':('n','tilde'),
       'È':('E','grave'),'Ê':('E','circ'),'É':('E','acute'),'Ñ':('N','tilde'),'Ç':('C','ced'),'ç':('c','ced')}
MARK = {'acute': " X", 'grave': "X ", 'circ': " X ", 'uml': "X X", 'tilde': " X X"}
def glyph_grid(ch):
    """Devuelve 8 filas de ancho uniforme (strings) para el glifo, sin columnas vacias a los lados."""
    if ch in ACC:
        b, kind = ACC[ch]
        rows, desc = GL[b]; rows = list(rows)
        if b == 'i': rows = rows[2:]                       # i sin punto
        w = max(len(r_) for r_ in rows)
        grid = [" "*w for _ in range(8)]
        top = 7 - len(rows)
        for i, r_ in enumerate(rows): grid[top+i] = r_.ljust(w)
        if kind == 'ced':
            grid[7] = "  X".ljust(w) if w >= 3 else "X".ljust(w)
        else:
            m = MARK[kind]
            if len(m) > w:                                   # i con diéresis: ensanchar el glifo
                grid = [r_.center(len(m)) for r_ in grid]; w = len(m)
            mm = m.ljust(w) if len(m) <= w else m
            if kind in ('acute',): mm = m.strip().rjust(w)
            elif kind == 'grave': mm = m.strip().ljust(w)
            else: mm = m.strip().center(w) if len(m.strip()) != len(m) else m
            grid[max(0, top-2) if b.islower() else 0] = mm.ljust(w)[:w]
    else:
        rows, desc = GL[ch]
        w = max(len(r_) for r_ in rows + desc)
        grid = [" "*w for _ in range(8)]
        top = 7 - len(rows)
        for i, r_ in enumerate(rows): grid[top+i] = r_.ljust(w)
        for i, r_ in enumerate(desc): grid[7+i] = r_.ljust(w)
        if ch.isupper() or ch.isdigit() or not ch.isalpha(): pass
    if ch == ' ': return ["   "]*8
    # recorta columnas vacias a izquierda y derecha
    cols = [any(grid[y][x] == 'X' for y in range(8)) for x in range(len(grid[0]))]
    first = cols.index(True); last = len(cols) - 1 - cols[::-1].index(True)
    grid = [r_[first:last+1] for r_ in grid]
    for x in range(len(grid[0])): assert any(r_[x] == 'X' for r_ in grid), ('columna vacia en', ch)
    return grid
FONT_LINES = [" ¡!¿$&'()?,-.", "0123456789:;Çüé", "ABCDEFGHIJKLMNO", "PQRSTUVWXYZàçèï",
              "abcdefghijklmno", "pqrstuvwxyzòáíóú", "ñÑ^ùìÈûÊœîôêÉâ«»"]
def font_sheet():
    # PAKET: cada caracter = columnas (sin columnas vacias intermedias) + 1 columna vacia de separacion + columna roja
    lines = []
    for ln in FONT_LINES:
        cols = []
        for ch in ln:
            grid = glyph_grid(ch)
            for x in range(len(grid[0])): cols.append(['w' if grid[y][x] == 'X' else 'k' for y in range(8)])
            cols.append(['k']*8); cols.append(['R']*8)
        lines.append(cols)
    total = 0
    for ln in FONT_LINES:
        for ch in ln:
            wd = len(glyph_grid(ch)[0]) + 1                     # + columna vacia
            b = 1 + wd; total += b + (-b) % 3                   # indices de 3 en 3 bytes
    print('fuente: %d bytes (limite 768)' % total); assert total < 760, 'fuente demasiado grande'
    cv = Cv(max(len(c) for c in lines) + 1, 8*len(FONT_LINES), 'k')
    for j, cols in enumerate(lines):
        for x, col in enumerate(cols):
            for y, c in enumerate(col): cv.px(x, j*8+y, c)
        for x in range(len(cols), cv.w):
            for y in range(8): cv.px(x, j*8+y, 'R')
    return cv

# ===================================================================== GUI 112x32 y PUNTEROS 48x12
def gui():
    cv = Cv(112, 32, 'k')
    for y in (0, 1, 30, 31):
        for x in range(112): cv.px(x, y, 'o' if (x + y) % 4 < 2 else 'k')
    cv.r(0, 0, 111, 0, 'g'); cv.r(0, 31, 111, 31, 'g'); cv.r(0, 1, 111, 1, 'o'); cv.r(0, 30, 111, 30, 'o')
    cv.r(109, 2, 110, 29, 'n'); cv.r(109, 2, 109, 29, 'b')
    for y in range(4, 28, 6): cv.r(110, y, 111, y+1, 'g')
    for cx, cy in ((1,3),(9,3),(17,3),(1,17),(9,17),(17,17)): cv.r(cx, cy, cx+6, cy+12, 'n')
    cv.asc(1, 3, A(["nnnnnnn","nnnnnnn","nnnnnnn","nnwwwnn","nwwtwwn","wwtttww","wtttktw","wwtttww","nwwtwwn","nnwwwnn","nnnnnnn","nnnnnnn","nnnnnnn"]))   # ojo
    cv.asc(9, 3, A(["nnnnnnn","nnsnsnn","nnsnsns","nnsnsns","nnsssss","nssssss","nssssss","nnsssss","nnnssss","nnnnsrs","nnnnrrr","nnnnnnn","nnnnnnn"]))   # mano
    cv.asc(17, 3, A(["nnnnnnn","nnnsnnn","nnssnnn","nnssnnn","nnsssss","nnsssss","nnssssr","nnsssss","nnnssss","nnnnsrs","nnnnrrr","nnnnnnn","nnnnnnn"]))  # dedo
    cv.asc(1, 17, A(["nnnnnnn","nnnnnnn","nnnnnnn","nrrnrrn","rrrrrrr","rwwwwwr","rrrrrrr","nrrrrrn","nnrrrnn","nnnnnnn","nnnnnnn","nnnnnnn","nnnnnnn"])) # boca
    cv.asc(9, 17, A(["nnnnnnn","ngggggn","ngwwwgn","ngwwwgn","ngggggn","ngggggn","nggkggn","nggkggn","ngggggn","nnnnnnn","nnnnnnn","nnnnnnn","nnnnnnn"]))   # disquete
    cv.px(20, 23, 'b')
    return cv

def pointers():
    cv = Cv(48, 12)
    cross = [(2,0),(2,1),(2,2),(2,4),(2,5),(0,3),(1,3),(3,3),(4,3)]
    for i in range(5):
        for x, y in cross: cv.px(i*8+x, y, 'w')
    # el punto activo del puntero es (+2,+3): cada icono (5x4) se centra ahi (pixel central = fila 2, columna 2)
    cv.asc(8, 1, A(["kkkkk","kwwwk","kwcwk","kkwkk"]))          # mirar
    cv.asc(16, 1, A(["kkkkk","ksksk","ksssk","kkrkk"]))         # coger
    cv.asc(24, 1, A(["kkkk.","kssk.","ksssk","kkkk."]))         # usar
    cv.asc(32, 1, A(["kkkkk","kRRRk","kRwRk","kkRkk"]))         # hablar
    cv.asc(40, 0, A(["...k....","...kk...","kkkRRk..","kRRRRRk.","kRRRRRRk","kRRRRRk.","kkkRRk..","...kk...","...k....","........","........","........"]))  # salida
    return cv

# ===================================================================== PANTALLA DE CARGA 160x200
def loading():
    import random
    rnd = random.Random(7)
    cv = Cv(160, 200, 'k')
    cv.box(0, 0, 159, 199, 'n')      # marco (ademas evita que PAKET confunda el inicio de la pantalla con una cabecera AMSDOS)
    for _ in range(90): cv.px(rnd.randrange(160), rnd.randrange(130), rnd.choice('wwwwlc'))
    cv.ell(70, 112, 230, 280, 'b'); cv.ell(76, 118, 224, 270, 'b')
    for (x0, y0, x1, y1) in ((92,126,110,134),(120,120,140,130),(140,138,170,150),(100,150,128,162),(84,172,112,182)):
        cv.ell(x0, y0, x1, y1, 'G'); cv.ell(x0+2, y0+1, x1-2, y1-1, 't')
    for (x0, y0, x1, y1) in ((120,142,155,146),(80,136,104,139),(96,166,140,169)): cv.r(x0, y0, x1, y1, 'w')
    cx, cy = 60, 64                                                     # estacion
    cv.ell(cx-34, cy-12, cx+34, cy+12, 'g'); cv.ell(cx-31, cy-9, cx+31, cy+9, 'k'); cv.ell(cx-29, cy-8, cx+29, cy+8, 'n')
    cv.r(cx-31, cy-9, cx+31, cy-9, 'l')
    cv.r(cx-3, cy-24, cx+3, cy+24, 'g'); cv.r(cx-3, cy-24, cx-3, cy+24, 'l'); cv.r(cx+3, cy-24, cx+3, cy+24, 'k')
    cv.r(cx-6, cy-8, cx+6, cy+8, 'g'); cv.box(cx-6, cy-8, cx+6, cy+8, 'k'); cv.r(cx-5, cy-7, cx+5, cy-7, 'l')
    for dx in (-26, -20, 20, 26): cv.r(cx+dx-1, cy-3, cx+dx+1, cy+3, 'y')
    for sx in (-1, 1):
        for i in range(3):
            x0 = cx + sx*(8+i*12) - (11 if sx < 0 else 0)
            cv.r(x0, cy-36, x0+10, cy-26, 'b'); cv.box(x0, cy-36, x0+10, cy-26, 'l'); cv.r(x0+5, cy-36, x0+5, cy-26, 'l'); cv.r(x0, cy-31, x0+10, cy-31, 'l')
    cv.r(cx-1, cy-26, cx+1, cy-24, 'g'); cv.px(cx, cy-22, 'R'); cv.px(cx, cy+22, 'R')
    def text(s, x, y, sc, col, sh=None):
        cxp = x
        for ch in s:
            grid = glyph_grid(ch) if ch != ' ' else None
            if grid is None: cxp += 3*sc; continue
            for yy, row in enumerate(grid):
                for xx, v in enumerate(row):
                    if v == 'X':
                        if sh: cv.r(cxp+xx*sc+sc//2+1, y+yy*sc+sc//2+1, cxp+xx*sc+sc//2+sc, y+yy*sc+sc//2+sc, sh)
            for yy, row in enumerate(grid):
                for xx, v in enumerate(row):
                    if v == 'X': cv.r(cxp+xx*sc, y+yy*sc, cxp+xx*sc+sc-1, y+yy*sc+sc-1, col)
            cxp += (len(grid[0]) + 1) * sc
        return cxp
    text("ESTACION", 14, 138, 2, 'y', 'r'); text("7", 112, 126, 4, 'O', 'r')
    text("UNA AVENTURA PARA AMSTRAD CPC", 14, 166, 1, 'c')
    text("LA TRIPULACION SE FUE", 14, 178, 1, 'l')
    text("ORFEO SIGUE AQUI", 14, 188, 1, 'G')
    return cv

# ===================================================================== MAIN
def main(D):
    os.makedirs(os.path.join(D, 'rooms'), exist_ok=True)
    player_sheet().save(os.path.join(D, 'player.png'))
    tiles_sheet().save(os.path.join(D, 'rooms', 'bg-tiles.png'))
    for name, fn in (('objs-puerta', objs_puerta), ('objs-camara', objs_camara), ('objs-pasillo', objs_pasillo),
                     ('digitos', digitos), ('items', items), ('objs-comedor', objs_comedor), ('objs-taller', objs_taller),
                     ('objs-puente', objs_puente), ('objs-reactor', objs_reactor), ('gui', gui), ('pointers', pointers),
                     ('loading-screen', loading), ('font-custom', font_sheet)):
        fn().save(os.path.join(D, name + '.png'))
    import arte_escenas; arte_escenas.emit_all(D)
    print('arte ok:', len(TILES), 'tiles')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
