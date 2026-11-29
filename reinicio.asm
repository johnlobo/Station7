; Reinicia el juego desde el principio (menu). Se llama con call-assembler("restart_game").
restart_game:
    ei                  ; por si venimos de una rutina con las interrupciones desactivadas
    jp game_start

; Vuelve a dibujar el interfaz (inventario y verbos) tras una pantalla completa de escena.
redraw_gui:
    jp draw_gui
