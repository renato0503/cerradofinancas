"""Capa 9:16 (1080x1920) a partir de um quadro limpo do 3D já com a cena cheia, com o título do filme por cima.
Uso: python -X utf8 capa3d.py <id> <quadro> <saida.png> "linha 1" "linha 2" <fundo> <cor> <pasta fontes> [inter.woff2]
Também expõe comprime(png): paleta de 256 cores com pontilhado de verdade, sem faixas no fundo."""
import sys
from pathlib import Path


def comprime(f):
    from PIL import Image
    im = Image.open(f).convert("RGB"); p = im.quantize(256, method=Image.Quantize.MEDIANCUT)
    im.quantize(palette=p, dither=Image.Dither.FLOYDSTEINBERG).save(f, optimize=True)


def capa(i, q, saida, l1, l2, fundo, cor, fontes, fonte="plex-cond-700.woff2"):
    from playwright.sync_api import sync_playwright
    img = next(Path(f"D:/cache/{i.lower()}-blender/quadros").glob(f"*/{int(q):05d}.png")).as_uri(); rgb = ",".join(str(int(fundo[k:k + 2], 16)) for k in (1, 3, 5))
    h = f"""<!doctype html><meta charset=utf-8><style>@font-face{{font-family:P;src:url({(Path(fontes) / fonte).resolve().as_uri()});font-weight:100 900}}*{{margin:0}}body{{width:1080px;height:1920px;overflow:hidden;font-family:P;color:#fff;position:relative}}
img,i{{position:absolute;inset:0;width:1080px;height:1920px}}i{{background:linear-gradient(180deg,rgb({rgb}) 0,rgb({rgb}) 290px,rgba({rgb},0) 430px),linear-gradient(0deg,rgb({rgb}) 0,rgba({rgb},0) 330px)}}
h1{{position:absolute;left:70px;right:40px;top:96px;font-size:100px;line-height:1.02;letter-spacing:-.02em;font-weight:800}}em{{font-style:normal;color:{cor}}}p{{position:absolute;left:0;right:0;bottom:58px;text-align:center;font-size:26px;opacity:.85}}</style>
<img src="{img}"><i></i><h1>{l1}<br><em>{l2}</em></h1><p>Dados ilustrativos</p>"""
    tmp = Path(f"D:/cache/{i.lower()}-blender/capa.html"); tmp.write_text(h, encoding="utf8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", args=["--disable-gpu"]); p = b.new_page(viewport={"width": 1080, "height": 1920}); p.goto(tmp.as_uri())
        p.evaluate("Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode())])"); p.screenshot(path=str(saida)); b.close()


if __name__ == "__main__": capa(*sys.argv[1:])
