#!/usr/bin/env python3
"""Preprocesa estacion7.pak -> salida. Bloques '#if cinta' ... ('#else' ...) '#endif':
con GUARDAR=cinta se conserva la rama cinta (guardado en cinta); si no, la rama '#else'.
El CPC 464 solo guarda en cinta: en el .dsk el guardado se cuelga, asi que por defecto se quita."""
import sys, os
src, dst = sys.argv[1], sys.argv[2]
cinta = os.environ.get('GUARDAR') == 'cinta'
out = []; stack = []          # pila de (activo_padre, rama_cinta, en_else)
act = True
for ln in open(src, encoding='utf-8').read().split('\n'):
    t = ln.strip()
    if t == '#if cinta': stack.append((act, True)); act = act and cinta; continue
    if t == '#else': p, _ = stack[-1]; act = p and not cinta; continue
    if t == '#endif': act, _ = stack.pop(); continue
    if act: out.append(ln)
assert not stack
open(dst, 'w', encoding='utf-8').write('\n'.join(out))
