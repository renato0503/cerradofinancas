#!/bin/bash
# Prancha de conferência: bash stills.sh "A:15,70 C:170,240" [amostras] [escala %]
cd "$(dirname "$0")"
B="/c/Program Files/Blender Foundation/Blender 5.0/blender.exe"
C=D:/cache/t7-blender
rm -rf $C/stills
for x in $1; do
  p=${x%%:*}
  "$B" -b --factory-startup -P cena.py -- $p --q ${2:-48} --esc ${3:-40} --quadros ${x##*:} > $C/log-$p.txt 2>&1
  grep -E "Error|Traceback|File .*line" $C/log-$p.txt | head -8
done
python - <<'E'
from pathlib import Path
from PIL import Image
a=sorted(Path("D:/cache/t7-blender/stills").rglob("*.png"),key=lambda p:p.name)
if a:
    im=[Image.open(p).convert("RGB") for p in a]; h=760; im=[i.resize((i.width*h//i.height,h)) for i in im]; c=6
    w=im[0].width; P=Image.new("RGB",(w*min(c,len(im)),h*-(-len(im)//c)))
    for k,i in enumerate(im): P.paste(i,(k%c*w,k//c*h))
    P.save("D:/cache/t7-blender/prancha.jpg",quality=90); print([p.stem for p in a])
E
