# Pendientes de Estación 7 (David los va dictando; NO implementar nada hasta que él lo diga, confirmado 25-nov; incluye el arreglo del puntero para la v8)

## Hecho en pac-es-v5.dsk
- Avisos «Has recibido: ...» (acoplamiento, tarjeta y multiherramienta, fusible y café).

## Hecho en pac-es-v6.dsk (25-nov)
- Puerta del reactor: «Un teclado junto a la puerta pide un código de cuatro cifras.»
- Finales: imagen (fin-a / fin-b) + texto, espacio, «FIN», espacio y reinicio completo (vuelve al menú).
- Menú principal: pantalla de título con Jugar, Cargar partida y Créditos (sala `menu`, primera sala).
- Chispa («Un robot parlanchín, apagado...» / «Chispa, robot parlanchín. Habla con él.») y terminal de ORFEO («Un terminal apagado. Pide una tarjeta de acceso.» / «ORFEO, la IA de la estación. Le gusta hablar.»).
- Objetos repartidos por el suelo: cápsula, mesa nueva en el comedor (con nota y foto encima), banco, Chispa, terminal, núcleo del reactor y cinta (ahora en (6,60), lejos del punto de aparición).
- Intro de 4 escenas con imagen pequeña de apoyo (Jugar → intro-1..4 → cámara).

## Hecho en pac-es-v8.dsk (25-nov, tras «implementa»)
- ORFEO por altavoces en TODAS las salas (cámara, pasillo, pasillo2, comedor, taller, puente, reactor): «Hablar» abre su diálogo (¿Qué hago ahora? / ¿Dónde está la tripulación? / ¿Quién eres? / «Sé que te dejaron» solo tras leer el registro / Adiós = 5 opciones, el máximo). Se quitaron «¿Qué necesita el reactor?» y «registro del capitán».
- Pistas de «¿Qué hago ahora?» según progreso (taquilla, fusible, café de Chispa, acoplamiento, código, tubería, cinta).
- Comentario de ORFEO la primera vez que entras en cada sala (1 variable por sala), y líneas extra: código malo (taquilla y reactor), carro de limpieza, terminal sin tarjeta.
- Terminal del puente = terminal de seguridad (candado): con la tarjeta muestra «última apertura: 0-4-?-?» y «Clave fijada por: capitán Lex». El 1-9 lo sigue dando Chispa (ahora «el capitán Lex»).
- Pasillo2 nuevo (entrada por el extremo derecho del pasillo; puerta del reactor con teclado al otro lado; trampilla cerrada en medio, sin contenido; altavoz).
- Banco del taller: «Cables, tornillos y un soldador sin punta. Nada que me sirva.» + soldador dibujado.
- Objetos de broma: carro (pasillo), planta (cámara), extintor (reactor), cartel (comedor; comillas «»: la fuente no tiene «"»).
- Puntero: iconos centrados en el punto activo (+2,+3). Clic en la cabeza de Chispa con «Hablar» abre el diálogo en las pruebas del simulador.
- Guardado: el CPC 464 solo guarda en cinta (el modo «disk» existe solo para CPC 6128). Por defecto el build quita el guardado y el botón del disquete dice «Aquí no se puede guardar...». `GUARDAR=cinta bash build.sh` lo conserva (solo útil en .cdt).
- Los mensajes seguidos se pisan: un `message` borra el anterior; por eso los textos extra van unidos o con `wait-for-space()`.
- Binario v8: 20373 B, 25500 B de RAM libres; 17 variables.

## Por hacer / sin decidir
- Nombres de los créditos (siguen provisionales).
- Salas nuevas (camarotes, módulo de cápsula, sala de música) y contenido de la trampilla.
- Prueba en Blue Pixel de v8 (solo probado en el simulador de Python: cadena hasta el reactor, pasillo2, terminal, pistas; no repetidos los dos finales ni recoger la cinta tras el cambio).

## Ideas propuestas por Claude, sin confirmar
- Créditos: el texto es provisional («Estación 7. Una aventura para Amstrad CPC hecha con PAKET.» / «Gracias por jugar. Y por traer café.»); David debería poner autoría real.
