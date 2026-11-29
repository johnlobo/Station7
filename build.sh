#!/bin/bash
# Uso: PAKET_JAR=/ruta/a/PAKET.jar bash build.sh        (sin guardado: version .dsk)
#      GUARDAR=cinta PAKET_JAR=... bash build.sh        (con guardado en cinta, solo util en .cdt)
JAR="${PAKET_JAR:-PAKET.jar}"
[ -f "$JAR" ] || { echo "No encuentro $JAR (define PAKET_JAR)"; exit 1; }
python3 prepak.py estacion7.pak estacion7-build.pak || exit 1
java -Dfile.encoding=UTF-8 -jar "$JAR" estacion7-build.pak cpc es build/ -info -rooms-per-bank 2 -sfx-player ayfx -text-opt 2
