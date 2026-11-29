#!/usr/bin/env python3
"""Genera los .tmx (y, con --provisional, graficos provisionales) de Estacion 7 a partir de estacion7.pak.
Uso: gen.py <carpeta con estacion7.pak>   (escribe PNG y rooms/*.tmx en esa carpeta)"""
import re, sys, os
from collections import defaultdict
from PIL import Image, ImageDraw

D = sys.argv[1]
PROV = '--provisional' in sys.argv      # solo con esta opcion se regeneran los graficos provisionales (pisan el arte real)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arte
CPC = [(0,0,0),(0,0,85),(0,0,255),(109,0,0),(128,0,128),(109,0,255),(255,0,0),(255,0,85),(255,0,255),
       (0,109,0),(0,109,85),(0,109,255),(109,109,0),(109,109,85),(109,109,255),(255,109,0),(255,109,85),
       (255,109,255),(0,255,0),(0,255,85),(0,255,255),(109,255,0),(109,255,85),(109,255,255),(255,255,0),
       (255,253,128),(255,255,255)]
# paleta unica de 15 colores (indices CPC); el 0 de PAKET es transparente
PAL = [0,1,2,3,6,10,12,13,14,15,16,18,20,24,26]
REMAP = {9: 10, 4: 12}   # gui.png/pointers.png ya usan 10,12,16: los reutilizamos
def C(i): return CPC[REMAP.get(i, i)] + (255,)

# ---------- 1. leer .pak: tipos de objeto (estado,direccion)->(fichero,rect) ----------
pak = open(os.path.join(D, 'estacion7.pak'), encoding='utf-8').read().split('\n')
types = defaultdict(dict)   # tipo -> {(estado,dir): (fich,x0,y0,x1,y1)}
items = []                  # (fich,x0,y0,x1,y1)
cur = None; curstate = None; mode = None
for ln in pak:
    m = re.match(r'object\("([^"]+)"', ln)
    if m: cur = m.group(1); mode = 'obj'; continue
    if re.match(r'item\(', ln): mode = 'item'; continue
    m = re.match(r'\s*state\("([^"]+)",\s*"([^"]+)"\)', ln)
    if m: curstate = (m.group(1), m.group(2)); continue
    m = re.match(r'\s*image\("([^"]+)",\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\)', ln)
    if m:
        f = m.group(1); r = tuple(int(g) for g in m.groups()[1:])
        if mode == 'item': items.append((f,)+r)
        elif cur: types[cur][curstate] = (f,)+r
def size(t, st, d):
    for (s, dd), v in types[t].items():
        if s == st and dd == d: return v[3]-v[1], v[4]-v[2]
    raise KeyError((t, st, d))

if PROV:
    # ---------- 2. imagenes provisionales ----------
    FONT3 = {  # fuente 3x5 para digitos
     '0':["111","101","101","101","111"],'1':["010","110","010","010","111"],'2':["111","001","111","100","111"],
     '3':["111","001","111","001","111"],'4':["101","101","111","001","001"],'5':["111","100","111","001","111"],
     '6':["111","100","111","101","111"],'7':["111","001","010","010","010"],'8':["111","101","111","101","111"],
     '9':["111","101","111","001","111"]}
    COL = {  # tipo -> (relleno, borde) indices CPC
     'player':(24,26),'capsula':(14,26),'taquilla':(13,26),'altavoz':(3,26),'puerta':(10,24),'panel':(15,26),
     'digito':(1,26),'boton':(6,26),'cafetera':(3,24),'nota':(24,0),'foto-obj':(20,0),'chispa':(18,0),
     'banco':(12 if False else 13,26),'cinta-obj':(24,0),'terminal':(2,20),'ventana':(1,20),'tuberia':(9,18),
     'nucleo':(6,24)}
    ITEMCOL = [(20,26),(13,26),(15,26),(3,24),(18,0),(24,0),(14,26)]
    sheets = defaultdict(lambda: [0, 0, []])   # fichero -> [w,h,[(rect,fill,border,etiqueta)]]
    for t, sts in types.items():
        for (st, d), (f, x0, y0, x1, y1) in sts.items():
            sh = sheets[f]; sh[0] = max(sh[0], x1); sh[1] = max(sh[1], y1)
            fill, bd = COL.get(t, (13, 26))
            if st == 'closed': fill = 3 if t == 'puerta' else fill
            if st == 'open': fill = 18 if t != 'puerta' else fill
            sh[2].append(((x0,y0,x1,y1), fill, bd, d if st == 'number' else None, t, st))
    for i, (f, x0, y0, x1, y1) in enumerate(items):
        sh = sheets[f]; sh[0] = max(sh[0], x1); sh[1] = max(sh[1], y1)
        fl, bd = ITEMCOL[i % len(ITEMCOL)]
        sh[2].append(((x0,y0,x1,y1), fl, bd, None, 'item', 'idle'))
    for f, (w, h, rects) in sheets.items():
        im = Image.new('RGBA', (w, h), (0,0,0,0)); dr = ImageDraw.Draw(im)
        for (x0,y0,x1,y1), fill, bd, label, t, st in rects:
            if t == 'player':   # monigote 8x16
                dr.rectangle((x0+2,y0,x1-3,y0+5), fill=C(24))           # cabeza
                dr.rectangle((x0+1,y0+6,x1-2,y0+12), fill=C(2))         # cuerpo
                dr.rectangle((x0+1,y0+6,x1-2,y0+6), fill=C(26))
                off = 2 if st == 'walking-1' else 0
                dr.rectangle((x0+2,y0+13,x0+3,y1-1-(off//2)), fill=C(6))
                dr.rectangle((x1-4,y0+13,x1-3,y1-1-(1-off//2 if off else 0)), fill=C(6))
                continue
            dr.rectangle((x0,y0,x1-1,y1-1), fill=C(fill), outline=C(bd))
            if t == 'puerta' and st == 'exit': dr.rectangle((x0+3,y0+4,x1-4,y1-1), fill=C(0))
            if label is not None and label in FONT3:
                g = FONT3[label]; ox = x0 + (x1-x0-3)//2; oy = y0 + (y1-y0-5)//2
                for r, row in enumerate(g):
                    for c, v in enumerate(row):
                        if v == '1': dr.point((ox+c, oy+r), fill=C(26))
        im.save(os.path.join(D, f))

    # ---------- 3. tiles ----------
    # 8 tiles 8x8: 1 suelo, 2 suelo alt, 3 pared, 4 pared sombreada, 5 zocalo, 6 panel subsala, 7 pared+luz, 8 cristal
    T = Image.new('RGBA', (64, 8), (0,0,0,255)); d = ImageDraw.Draw(T)
    def tile(i, base, detail=None, y0=0, y1=7):
        x = (i-1)*8; d.rectangle((x,0,x+7,7), fill=C(base))
        if detail is not None:
            for yy in range(y0, y1+1, 4): d.line((x, yy, x+7, yy), fill=C(detail))
    tile(1, 13); d.line((0,7,7,7), fill=C(9)); d.line((7,0,7,7), fill=C(9))
    tile(2, 13); d.point((3,3), fill=C(26))
    tile(3, 1, 2, 3, 7)
    tile(4, 1, 0, 7, 7)
    tile(5, 9); d.line((32,0,39,0), fill=C(18))
    tile(6, 2); d.rectangle((40,0,47,7), outline=C(14))
    tile(7, 1, 2, 3, 7); d.rectangle((48+2,2,48+5,4), fill=C(24))
    tile(8, 0); d.point((56+2,2), fill=C(26)); d.point((56+5,5), fill=C(20))
    T.save(os.path.join(D, 'rooms', 'bg-tiles.png'))
    Col = Image.new('RGBA', (16, 8), (0,0,0,255)); ImageDraw.Draw(Col).rectangle((8,0,15,7), fill=(255,255,255,255))
    Col.save(os.path.join(D, 'rooms', 'bg-collision-masks.png'))
    NT = 8                    # tiles de fondo; el primero de colision es NT+1 (negro) y NT+2 (blanco)
    WHITE = NT + 2

    # ---------- 4. loading screen ----------
    ls = Image.new('RGB', (160, 200), CPC[1]); dl = ImageDraw.Draw(ls); dl.fontmode = "1"
    for y in range(0, 200, 4): dl.line((0, y, 159, y), fill=CPC[2] if y % 8 == 0 else CPC[1])
    dl.rectangle((12, 70, 147, 130), fill=CPC[0], outline=CPC[26])
    dl.text((40, 84), "ESTACION 7", fill=CPC[24]); dl.text((34, 104), "PROVISIONAL", fill=CPC[20])
    ls.save(os.path.join(D, 'loading-screen.png'))


NT = len(arte.TILES)   # tiles de fondo; el primero de colision es NT+1 (negro) y NT+2 (blanco)
WHITE = NT + 2

# ---------- 5. salas (.tmx) ----------
# (id, tipo, x, y, estado, direccion)
P = lambda x, y: (63, 'player', x, y, 'idle', 'down')
doors = lambda i, x, st='exit': (i, 'puerta', x, 16, st, 'front')
ROOMS = {
 'camara': dict(w=14, h=11, objs=[(2,'capsula',10,36,'idle','front'),(3,'taquilla',44,24,'closed','front'),
     (4,'altavoz',70,32,'idle','front'),(39,'planta',36,52,'idle','front'),doors(5,92),P(50,64)]),
 'pasillo': dict(w=14, h=11, objs=[doors(11,2),doors(12,20),doors(13,38,'closed'),(10,'panel',56,24,'idle','front'),
     doors(14,74,'closed'),doors(48,94),(42,'altavoz',62,40,'idle','front'),(38,'carro',58,52,'idle','front'),P(40,64)]),
 'pasillo2': dict(w=14, h=11, objs=[doors(49,2),doors(15,94,'closed'),(47,'altavoz',50,32,'idle','front'),
     (50,'trampilla',44,62,'idle','front',50),P(24,64)]),
 'comedor': dict(w=14, h=11, objs=[(17,'cafetera',16,24,'closed','front'),(37,'mesa',48,52,'idle','front'),(18,'nota',54,48,'idle','front',70),
     (19,'foto-obj',66,48,'idle','front',70),(41,'cartel',30,32,'idle','front'),(43,'altavoz',74,32,'idle','front'),doors(20,92),P(44,64)]),
 'taller': dict(w=14, h=11, objs=[(21,'chispa',16,32,'idle','front'),(22,'banco',46,44,'idle','front'),
     (23,'cinta-obj',6,60,'idle','front'),(44,'altavoz',78,32,'idle','front'),doors(24,92),P(44,64)]),
 'puente': dict(w=14, h=11, objs=[(25,'terminal',20,32,'idle','front'),(26,'ventana',56,16,'idle','front'),
     (45,'altavoz',46,32,'idle','front'),doors(27,92),P(44,64)]),
 'reactor': dict(w=14, h=11, objs=[(34,'tuberia',20,16,'idle','front'),(36,'nucleo',46,36,'idle','front'),
     (40,'extintor',78,24,'idle','front'),(46,'altavoz',6,32,'idle','front'),doors(35,92),P(44,64)]),
 'menu': dict(w=14, h=11, objs=[]),
 'taquilla': dict(w=6, h=4, sub=True, objs=[(6,'digito',6,8,'number','0'),(7,'digito',18,8,'number','0'),
     (8,'digito',30,8,'number','0'),(9,'boton',16,20,'idle','front')]),
 'teclado': dict(w=6, h=4, sub=True, objs=[(28,'digito',4,8,'number','0'),(29,'digito',14,8,'number','0'),
     (30,'digito',24,8,'number','0'),(31,'digito',34,8,'number','0'),(32,'boton',16,20,'idle','front')]),
}
for name, r in ROOMS.items():
    w, h, sub = r['w'], r['h'], r.get('sub', False)
    bg, cl = arte.room_tiles('camara' if name == 'menu' else name, w, h)
    col = None if cl is None else [[WHITE if v else 0 for v in row] for row in cl]
    # la pared llega hasta la fila 6 (y=48); las puertas apoyan en y=48
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<map version="1.0" orientation="orthogonal" renderorder="right-down" width="%d" height="%d" tilewidth="8" tileheight="8" nextobjectid="64">' % (w, h),
           ' <tileset firstgid="1" name="tiles" tilewidth="8" tileheight="8" tilecount="%d" columns="%d">' % (NT, NT),
           '  <image source="bg-tiles.png" width="%d" height="8"/>' % (NT*8), ' </tileset>']
    if not sub:
        out += [' <tileset firstgid="%d" name="collision" tilewidth="8" tileheight="8" tilecount="2" columns="2">' % (NT+1),
                '  <image source="bg-collision-masks.png" width="16" height="8"/>', ' </tileset>']
    out.append(' <layer name="background" width="%d" height="%d">' % (w, h))
    out.append('  <data encoding="csv">'); out.append(',\n'.join(','.join(map(str, row)) for row in bg)); out.append('</data>'); out.append(' </layer>')
    if not sub:
        out.append(' <layer name="collision" width="%d" height="%d">' % (w, h))
        out.append('  <data encoding="csv">'); out.append(',\n'.join(','.join(map(str, row)) for row in col)); out.append('</data>'); out.append(' </layer>')
    out.append(' <objectgroup name="Objects">')
    for (i, t, x, y, st, d, *rest) in r['objs']:
        ow, oh = size(t, st, d)
        assert x % 2 == 0, (name, i, x)
        assert x + ow <= w*8 and y + oh <= h*8, (name, i, 'fuera de la sala', x+ow, y+oh)
        if t == 'puerta': depth = 48
        elif t == 'player': depth = y + oh
        else: depth = rest[0] if rest else y + oh
        out.append('  <object id="%d" name="%s" x="%d" y="%d" width="%d" height="%d">' % (i, t, x, y, ow, oh))
        out.append('   <properties>')
        out.append('    <property name="ID" type="int" value="%d"/>' % i)
        out.append('    <property name="depth" type="int" value="%d"/>' % depth)
        out.append('    <property name="direction" value="%s"/>' % d)
        out.append('    <property name="state" value="%s"/>' % st)
        out.append('   </properties>'); out.append('  </object>')
    out.append(' </objectgroup>'); out.append('</map>')
    open(os.path.join(D, 'rooms', name + '.tmx'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('ok:', len(ROOMS), 'salas')
