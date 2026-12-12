"""Cria edicao/blender/ de um vídeo novo a partir do modelo (o T7 aprovado em 12/12/2026), com nomes e cache próprios.
Uso: python -X utf8 novo.py <pasta do vídeo, ex.: .../tech/T3-crm>"""
import json, shutil, sys
from pathlib import Path
V = Path(sys.argv[1]).resolve(); ID = V.name.split("-")[0]; MOD = Path(__file__).resolve().parents[1]/"modelo"
D = V/"edicao/blender"
if D.exists(): raise SystemExit(f"já existe: {D}")
shutil.copytree(MOD, D)
for p in D.iterdir():
    if p.suffix in (".py", ".sh", ".html"):
        t = p.read_text(encoding="utf8").replace("t7-blender", ID.lower()+"-blender").replace("T7-dashboards", V.name).replace("T7-capa", ID+"-capa").replace("T7 ·", ID+" ·")
        p.write_text(t, encoding="utf8", newline="\n")
Path(f"D:/cache/{ID.lower()}-blender").mkdir(parents=True, exist_ok=True)
m = V/"edicao/show-3d/meta.json"
if not m.exists(): print("AVISO: falta a voz (edicao/show-3d/meta.json e assets/voz.wav); é dela que saem os tempos")
else:
    d = json.loads(m.read_text(encoding="utf8"))["marcas"]["dur"]; n = int((d-3.5)*30)
    print(f"voz + cartão: {d:.1f} s" + ("" if 33 <= d <= 44 else "  <-- FORA DO PADRÃO de 33 a 44 s: ajuste o roteiro antes do 3D"))
    print(f"render estimado: {n} quadros, cerca de {n*6.2/60:.0f} min")
print("criado:", D, "\nagora reescreva cena.py (PLANOS, objetos, câmera), telas.html e, em finalizar.py, TIT, SFX, CARTAO, DUR e o texto do cartão")
