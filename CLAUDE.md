# CLAUDE.md — Estación 7 (aventura gráfica para Amstrad CPC 464 con PAKET)

Escribe y responde siempre en español (David escribe en español).

## Qué es esto
- Aventura gráfica "Estación 7" para **Amstrad CPC 464**, hecha con el compilador/framework **PAKET** (https://github.com/santiontanon/paket, wiki: https://github.com/santiontanon/paket/wiki). Para un concurso sin tema impuesto.
- Historia: Iria Costa, técnica de mantenimiento, despierta en una estación espacial abandonada. La IA ORFEO le pide reparar el reactor; la tripulación escapó dejándolo atrás. El capitán se llama Lex. Tono: ciencia ficción retro con humor seco. **Dos finales** (A «Compañía», B «Silencio»).
- Idiomas: español primero (idioma base `es`); inglés después, traduciendo `build/localization.template`. Una build por idioma.

## Estructura (esta carpeta, `estacion7/juego/`)
La raíz `~/Proyectos/paket` es un clon del repo santiontanon/paket (compilador en `src/`, `examples/`, `lib/`). Las entregas `.dsk` (`pac-es-v2..v8.dsk`) están en esa raíz. El juego vive aquí:
- `estacion7.pak`: **fuente del juego** (objetos, salas, reglas, diálogos, textos). Lo que se edita a mano.
- `build.sh`: compila. `prepak.py` genera `estacion7-build.pak` (quita el guardado en cinta; ver abajo). No edites `estacion7-build.pak` ni `build/`: son salida generada.
- `arte.py`: dibuja todo el arte por código (tiles, objetos, items, Iria, Chispa, fuente, gui, punteros, pantalla de carga). `arte_escenas.py`: escenas de intro, finales y título (`cut/*.png|tmx`).
- `gen.py`: genera los `.tmx` de `rooms/` y toma tiles de `arte.py`; solo pisa el arte con `--provisional`.
- `rooms/*.tmx`: salas (Tiled). `*.png` en la raíz de la carpeta: sprites/gui/fuente. `reinicio.asm`: reinicio del juego.
- `emulador/cpc.py`: mini-emulador Python de pruebas.
- `LEEME.md`: historial técnico detallado por versión (bugs y trampas del motor). `PENDIENTES.md`: lista de cambios de David. **Léelos antes de tocar nada.**

## Compilar
```
PAKET_JAR=/ruta/a/PAKET.jar bash build.sh            # .dsk sin guardado (por defecto)
GUARDAR=cinta PAKET_JAR=... bash build.sh            # conserva guardado (solo útil en .cdt)
```
- Equivale a `java -Dfile.encoding=UTF-8 -jar PAKET.jar estacion7-build.pak cpc es build/ -info -rooms-per-bank 2 -sfx-player ayfx -text-opt 2`. Salida en `build/`: `pac-es.dsk`, `pac-es.cdt`, `pac-es.bin`, `pac-es.sym`.
- `PAKET.jar` no está en el repo: se obtiene con `bash build.sh` en la raíz del clon de PAKET (requiere Java/javac). No he verificado en qué ruta está ahora en este Mac; comprueba con `find ~ -name 'PAKET*.jar'` o regénerala.
- Regenerar arte/tmx: `python3 arte.py .`, `python3 arte_escenas.py`, `python3 gen.py .` (necesita Pillow).
- **Tras compilar, verifica que el binario es nuevo** (fecha del `.dsk` y línea `Binary size`). Ya se entregó una vez un `.dsk` viejo por un build fallido (PAKET_JAR sin definir).
- Entrega: copiar `build/pac-es.dsk` a `~/Proyectos/paket/pac-es-vN.dsk` (siguiente número; última: v8).

## Pruebas
- Simulador Python `emulador/cpc.py` (`pip install z80 pillow`): carga `build/pac-es.bin` en 0x40, simula interrupciones y joystick, `goto(x,y)`/`click()`. No es un CPC completo (sin sonido ni firmware).
- Emulador real: Blue Pixel headless en `/Users/drodri/Proyectos/BluePixel/build/bluepixel-headless` (JSON-RPC por stdin; ROMs en `web/roms`; API en `api/schema.json`). En el momento de escribir esto esa ruta **no era visible** desde la sesión que creó este archivo; no confirmado que siga ahí.
- Estado: v8 probada solo en el simulador Python. **Pendiente reprobar** en Blue Pixel: los dos finales y recoger la cinta.

## Límites y trampas del motor (verificados, ver LEEME.md)
- `onRoomLoadRules`/`onRoomStartRules`: **un solo trigger por regla**; no combines `variable-eq(..) && current-room-is(..)`.
- `MAX_DIALOGUE_OPTIONS = 5`: 6 opciones corrompen la memoria. El diálogo de ORFEO ya está en 5.
- `N_GAME_STATE_VARIABLES = 16`; v8 usa 17 según PENDIENTES (inconsistencia sin resolver: revisar antes de añadir ninguna).
- Un `message` borra el anterior: une textos o usa `wait-for-space()`.
- `print(x,y,color,..)`: colores 1-3 (0 es invisible). Tras `clear-screen()` usa `clear-screen(cpc-mode1)` para texto. Tras pantalla completa, repinta con `redraw_gui`.
- Objetos pequeños deben acabar cerca del suelo (y+alto ≥ ~40) o el pathfinding dice «¡No llego desde aquí!».
- Items sin transparencia; la pantalla de carga necesita un píxel no negro en sus primeros 67 bytes; fuente ≤ 768 bytes y sin «"» (usa «»).
- Paletas externas: PAKET antepone un 0 (transparente), la lista empieza por 0.
- IDs de objeto 1..63 únicos; el jugador es 63. Tabla de IDs en la cabecera de `estacion7.pak`. Un objeto que adopte un estado/dirección sin definir cuelga el juego (bucle infinito).
- No uses `jr $` como trampa en 0x100 al probar (hay código del juego); usa 0x30.
- Guardado: el CPC 464 solo guarda en cinta; en `.dsk` se cuelga, por eso el build lo quita.

## Cómo trabajar (normas de David)
- **David dicta sugerencias de cambios; apúntalas en `PENDIENTES.md` y NO las implementes hasta que él diga «implementa»** (todas juntas).
- No inventes: ante duda sobre sintaxis PAKET, consulta la wiki o `src/` del compilador y distingue lo verificado de lo supuesto.
- Mantén el idioma base español en el `.pak`; textos nuevos con cuidado de caracteres (fuente limitada).

## Sin decidir
- Nombres de los créditos (provisionales).
- Salas nuevas (camarotes, módulo de cápsula, sala de música) y contenido de la trampilla del pasillo2.
- Traducción al inglés.
