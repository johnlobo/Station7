# Estación 7: versión que compila

- `estacion7.pak`: juego completo (esqueleto jugable). `gen.py` regenera los gráficos provisionales y los `.tmx` a partir del `.pak` (`python3 gen.py .`; necesita Pillow).
- Compilar: `PAKET_JAR=/ruta/a/PAKET.jar bash build.sh` (PAKET.jar se obtiene con `bash build.sh` en el repo santiontanon/paket; requiere Java). Salida en `build/`: `pac-es.dsk`, `pac-es.cdt`.
- `-Dfile.encoding=UTF-8` es necesario en Linux con locale POSIX; en macOS no hace daño.
- `font-custom.png`, `gui.png` y `pointers.png` son copias de los ejemplos de PAKET (licencia Apache 2.0): sustituir por arte propio.
- Paleta: PAKET deduce 15 colores por sala. gui/pointers ya fijan los índices CPC 0,1,3,10,12,13,16,26; el resto usa 2,6,14,15,18,20,24.
- `emulador/cpc.py`: mini-emulador de pruebas (Python, `pip install z80 pillow`): carga `build/pac-es.bin` en 0x40, simula interrupciones, joystick y captura de pantalla. Sirve para jugar por script (mover el puntero, hacer clic y leer variables) sin emulador de CPC. No es un CPC completo: sin sonido ni firmware.

## Arte (primera versión, 25-nov)
- `arte.py` dibuja todo el arte por código (`python3 arte.py .`): tiles, objetos, items, Iria, Chispa, fuente, gui, punteros y pantalla de carga. `gen.py` ya NO pisa el arte (solo con `--provisional`) y toma los tiles de `arte.py`.
- `gui.png`, `pointers.png` y `font-custom.png` ya son propios (antes copias de ejemplos de PAKET).
- Fuente: límite de PAKET 768 bytes (índices de 3 en 3); ahora 645. Glifos sin columnas vacías interiores.
- Items: no admiten transparencia (fondo negro). La pantalla de carga necesita un píxel no negro en sus primeros 67 bytes (marco azul) o PAKET la confunde con una cabecera AMSDOS.
- Compilar en una carpeta local si la montada da problemas. Vista previa de las salas: `vista-previa-salas.png`.

## Bugs corregidos (25-nov, tras la primera prueba de David)
1. **Pasillo se quedaba parado hasta pulsar espacio**: el motor de PAKET solo admite UN trigger por regla en `onRoomLoadRules`/`onRoomStartRules` (comentario en rooms.asm). Las reglas `variable-eq(..) && current-room-is(..)` ejecutaban el 2º trigger como script; con el número de sala 2 coincidía con `wait-for-space`. Ahora cada regla tiene una sola condición (ver comentario en el .pak).
2. **Pantalla negra/corrupta tras el registro del capitán (0-4)**: `MAX_DIALOGUE_OPTIONS` es 5 y el diálogo de ORFEO llegaba a 6 opciones al leer el registro, escribiendo fuera del buffer. Ahora "registro" y "Sé que te dejaron" comparten hueco.
3. Ojo: las 16 variables de estado (N_GAME_STATE_VARIABLES = 16) están todas usadas; no añadir más sin revisar.
4. **Cinta americana inalcanzable (v3)**: estaba a y=24 (pared, 16 px por encima del suelo) y el pathfinding respondía «¡No llego desde aquí!». Ahora está en el suelo del taller (78,56). El altavoz de la cámara bajó de y=20 a y=32 por lo mismo. Regla práctica: los objetos pequeños deben acabar cerca del suelo (y+alto ≥ ~40).
5. **Finales en negro (v4)**: `print(x,y,color,..)` usa el pen 1-3 de la paleta de texto (0 = fondo, invisible) y yo usaba 0. Además `clear-screen()` sin parámetro deja un modo mixto; ahora `clear-screen(cpc-mode1)`, texto en color 3 (blanco) y «FIN» en color 2.
6. **v5**: avisos «Has recibido: ...» al conseguir objetos de Chispa, taquilla y cafetera.

## v6 (25-nov): menú, intro, finales con imagen y reinicio
- Primera sala = `menu` (sin objetos, tmx generado por gen.py). Su `on-room-start-rule true()` llama al script `menu-pantalla`: `clear-screen()` (modo mixto), imagen de título y diálogo `menu` (Jugar / Cargar partida / Créditos; en los diálogos se elige con arriba/abajo y espacio).
- Escenas en `cut/*.png|tmx` (las genera `arte_escenas.py` desde `arte.py`; tiles únicos de 8x8). En el .pak: `cutscene-image(..., self-contained-tileset, palette=juego)` con `define-palette("juego", 0, 1, 2, 3, 10, 12, 13, 16, 26, 6, 20, 14, 15, 18, 24)`. OJO: PAKET antepone un 0 (pen transparente) a las paletas externas, por eso la lista empieza por 0; sin él los colores salen desplazados un pen. `draw-cutscene-image(x, y, ..)` va en tiles de 8 px (pantalla de 14 tiles de ancho): texto arriba (área de texto, modo 1) e imagen en el área de juego (modo 0), a partir de la fila 6.
- Reinicio: `reinicio.asm` (`additional-assembler-file`) con `restart_game: ei; jp game_start` (llamado con `call-assembler("restart_game")`) y `redraw_gui: jp draw_gui` (tras una pantalla completa hay que repintar el interfaz).
- Intro de la cámara (mensajes de ORFEO): regla `on-room-start-rule variable-eq(intro-hecha, 0)` en la sala `camara` en vez de la global.
- Variables: quitadas las de solo escritura (codigo-chispa, final-elegido, reactor-reparado); se usan 13 de 16.
- Binario v6: 19634 bytes, 26141 B de RAM libres (v5: 16234 y ~30,6 KB).
- Truco de pruebas en el simulador: no pongas una trampa (`jr $`) en 0x100, ahí hay código del juego (el `ret` de change_text_line_color); usa 0x30.

## v7 (25-nov)
- Quitado «Cargar partida» del menú: guardar/cargar de PAKET es solo por cinta (tape.asm) y en el .dsk se cuelga esperando la cinta. El guardado dentro del juego (diálogo de la GUI) sigue siendo por cinta.
- «FIN» en color 2 (verde); créditos limpian el área de texto al volver al menú.
- «Coger nota» → «¡No puedo coger eso!» es intencionado (solo la foto es objeto de inventario).
- Medido en el simulador: el punto activo del puntero está ~(+2,+3) px respecto a su posición, y la zona activa de un objeto acaba ~3-4 px antes de su borde inferior. No reproducido el «No llego» de Chispa.

## v8 (25-nov)
- Compilar: `PAKET_JAR=... bash build.sh` (usa `prepak.py`: genera `estacion7-build.pak` quitando el guardado en cinta; `GUARDAR=cinta` lo deja).
- `gen.py` incluye pasillo2 y los objetos nuevos (IDs: altavoces 42-47, carro 38, planta 39, extintor 40, cartel 41, puertas 48-49, trampilla 50).
- Variables en orden de aparición (cpc.py): intro-hecha 0, taquilla-abierta 1, orfeo-pasillo 2, energia 3, orfeo-pasillo2 4, reactor-abierto 5, orfeo-comedor 6, orfeo-taller 9, chispa-despierto 10, orfeo-puente 12, registro-leido 13, orfeo-reactor 14, acoplamiento-puesto 15, acoplamiento-dado 16.
