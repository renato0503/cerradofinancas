#!/bin/bash
# Render final na GPU, um plano por vez; pula os quadros prontos, então retoma de onde parou.
# bash render.sh ["A B C"] [amostras]
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"; C=D:/cache/t7-blender
for p in ${1:-$(python planos.py nomes | tr -d '\r')}; do "$B" -b --factory-startup -P cena.py -- $p --q ${2:-72} > $C/log-$p.txt 2>&1; echo "$p $(ls $C/quadros/$p | wc -l)"; done
