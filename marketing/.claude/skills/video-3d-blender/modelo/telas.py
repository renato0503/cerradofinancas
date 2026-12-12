"""Gera as texturas das telas e da folha (PNG) e a sequência animada do painel, a partir de telas.html.
Uso: python -X utf8 telas.py            (quadros do painel: 14,8 s a 33 s, 30 fps, nomeados pelo quadro do vídeo)"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
A=Path(__file__).resolve().parent; S=Path("D:/cache/t7-blender/tex"); (S/"painel").mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel="chrome"); p=b.new_page(viewport={"width":1700,"height":1800})
    p.goto((A/"telas.html").as_uri()); p.evaluate("planilha(0)"); p.evaluate("document.fonts.ready.then(()=>1)"); p.wait_for_timeout(500)
    el=p.locator("#tela > div")
    for k in range(3): p.evaluate(f"planilha({k})"); el.screenshot(path=str(S/f"planilha{k}.png"))
    p.evaluate("folha()"); el.screenshot(path=str(S/"folha.png"))
    q=[444,500,540,580,610,680,720,965] if "--teste" in sys.argv else range(438,992)
    ant=None
    for f in q: p.evaluate(f"painel({f}/30)"); el.screenshot(path=str(S/"painel"/f"{f:05d}.png"))
    b.close()
