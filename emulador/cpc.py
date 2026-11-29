import re, sys, z80
from PIL import Image

HW = {0:(128,128,128),1:(128,128,128),2:(0,255,128),3:(255,255,128),4:(0,0,128),5:(255,0,128),6:(0,128,128),7:(255,128,128),
 8:(255,0,128),9:(255,255,128),10:(255,255,0),11:(255,255,255),12:(255,0,0),13:(255,0,255),14:(255,128,0),15:(255,128,255),
 16:(128,128,128),17:(0,255,128),18:(0,255,0),19:(0,255,255),20:(0,0,0),21:(0,0,255),22:(0,128,0),23:(0,128,255),
 24:(128,0,128),25:(128,255,128),26:(128,255,0),27:(128,255,255),28:(128,0,0),29:(128,0,255),30:(128,128,0),31:(128,128,255)}

class CPC:
    def __init__(s, binpath, sympath, org=0x40):
        s.m = z80.Z80Machine()
        data = open(binpath,'rb').read()
        s.m.set_memory_block(org, data)
        s.m.set_memory_block(0x38, bytes([0xC3, 0x00, 0x00]))
        s.m.pc = org; s.m.sp = 0xc000
        s.sym = {}
        for l in open(sympath):
            mm = re.match(r'(\w+):\s*equ\s+(0x[0-9a-fA-F]+|\d+)', l)
            if mm: s.sym[mm.group(1)] = int(mm.group(2), 0)
        s.pens = [0]*17; s.pen = 0; s.line = 0; s.irq = 0
        s.rows = [0xff]*16          # filas de teclado (activo a 0)
        s.m.set_input_callback(s._in); s.m.set_output_callback(s._out)
        s.frames = 0
    def _in(s, port):
        hi = port >> 8
        if hi == 0xf5: return 1 if (s.irq % 6 == 0) else 0
        if hi == 0xf4: return s.rows[s.line] if s.line < 16 else 0xff
        return 0xff
    def _out(s, port, v):
        hi = port >> 8
        if hi == 0x7f:
            t = v >> 6
            if t == 0: s.pen = 16 if v & 0x10 else v & 15
            elif t == 1: s.pens[s.pen] = v & 31
        elif hi == 0xf6: s.line = v & 15
    def mem(s, a): return s.m.memory[a]
    def w16(s, a): return s.m.memory[a] | s.m.memory[a+1] << 8
    def run_irqs(s, n):
        for _ in range(n):
            s.m.ticks_to_stop = 13333
            s.m.run()
            s.irq += 1
            if s.m.iff1 and not s.m.int_disabled:
                sp = (s.m.sp - 2) & 0xffff; pc = s.m.pc
                s.m.memory[sp] = pc & 255; s.m.memory[sp+1] = pc >> 8
                s.m.sp = sp; s.m.pc = 0x38; s.m.iff1 = False; s.m.iff2 = False; s.m.halted = False
    def frames_run(s, n): s.run_irqs(6*n)
    def joy(s, up=0,down=0,left=0,right=0,a=0,b=0):
        v = 0xff
        for bit, on in enumerate((up,down,left,right,a,b)):
            if on: v &= ~(1 << bit)
        s.rows[9] = v & 0xff
    def screenshot(s, path, scale=3):
        W = s.sym.get('SCREEN_WIDTH_IN_BYTES', 56)
        im = Image.new('RGB', (W*4, 200))
        for y in range(200):
            base = 0xc000 + (y % 8) * 0x800 + (y // 8) * W
            for xb in range(W):
                b = s.m.memory[base + xb]
                if y < 40:   # zona de texto, modo 1
                    for i in range(4):
                        p = (b>>(7-i)&1) | (b>>(3-i)&1)<<1
                        im.putpixel((xb*4+i, y), HW.get(s.pens[p], (255,0,255)))
                else:
                    p0 = (b>>7&1)|(b>>3&1)<<1|(b>>5&1)<<2|(b>>1&1)<<3
                    p1 = (b>>6&1)|(b>>2&1)<<1|(b>>4&1)<<2|(b&1)<<3
                    for i, p in enumerate((p0, p1)):
                        c = HW.get(s.pens[p], (255,0,255))
                        im.putpixel((xb*4+i*2, y), c); im.putpixel((xb*4+i*2+1, y), c)
        im.resize((W*4*scale, 200*scale*2//2)).save(path)

def goto(c, x, y, tol=1, maxf=400):
    px, py = c.sym['pointer_x'], c.sym['pointer_y']
    for _ in range(maxf):
        cx, cy = c.mem(px), c.mem(py)
        dx, dy = x - cx, y - cy
        if abs(dx) <= tol and abs(dy) <= tol: break
        c.joy(up=dy < -tol, down=dy > tol, left=dx < -tol, right=dx > tol)
        c.frames_run(1)
    c.joy(); c.frames_run(2)
    return c.mem(px), c.mem(py)

def click(c, n=1):
    c.joy(a=1); c.frames_run(3); c.joy(); c.frames_run(8)

def state(c):
    rb = c.sym['room_buffer']
    return dict(room=c.mem(c.sym['current_room']), px=c.mem(c.sym['pointer_x']), py=c.mem(c.sym['pointer_y']),
                verb=c.mem(c.sym['currently_selected_verb']), vars=list(c.m.memory[c.sym['game_state_variables']:c.sym['game_state_variables']+16]))

def objs(c):
    rb = c.sym['room_buffer']; n = c.mem(rb + c.sym['ROOM_STRUCT_N_OBJECTS']); out = {}
    for i in range(n):
        a = rb + c.sym['ROOM_STRUCT_OBJECT_DATA'] + i*15
        out[c.mem(a+4)] = (c.mem(a+10), c.mem(a+1), c.mem(a+2))
    return out
