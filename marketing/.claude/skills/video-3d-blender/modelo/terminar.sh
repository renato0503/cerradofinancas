#!/bin/bash
# Espera todos os quadros do 3D e monta o vídeo final sozinho (não depende do assistente).
cd "$(dirname "$0")"; N=$(python planos.py total | tr -d '\r')
while [ "$(ls D:/cache/t7-blender/quadros/*/*.png 2>/dev/null | wc -l)" -lt "$N" ]; do sleep 30; done
sleep 20; python -X utf8 finalizar.py --render
