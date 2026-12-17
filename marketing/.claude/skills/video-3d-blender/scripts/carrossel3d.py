"""Carrossel 4:5 (1080x1350) a partir dos quadros limpos do 3D. Lê carrossel.json ao lado da cena:
{"id","marca","cor","fundo","folha","sub","contato","site","fonte" (opcional, ex.: "inter.woff2"),"slides":[[quadro, y0, "linha 1", "linha 2"], ...]}
y0 é onde o corte de 1350 px começa no quadro de 1920. Quinto item opcional: escala (ex.: 0.82), para cena alta caber inteira.
O último slide (chamada) é automático.
Uso: python -X utf8 carrossel3d.py <pasta edicao/blender> <pasta de saída>"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

B, SAIDA = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
J = json.loads((B / "carrossel.json").read_text(encoding="utf8")); REPO = Path(__file__).resolve().parents[5]
Q = Path(f"D:/cache/{J['id'].lower()}-blender/quadros"); n = len(J["slides"]) + 1; F = J["fundo"]; rgb = ",".join(str(int(F[i:i + 2], 16)) for i in (1, 3, 5))
F7, F5 = (J.get("fonte"),) * 2 if J.get("fonte") else ("plex-cond-700.woff2", "plex-cond-500.woff2")
CSS = f"""@font-face{{font-family:P;src:url({(B / 'fontes' / F7).as_uri()});font-weight:700}}@font-face{{font-family:P;src:url({(B / 'fontes' / F5).as_uri()});font-weight:500}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1350px;overflow:hidden;background:{F};font-family:P;color:#fff;position:relative}}
.q{{position:absolute;left:0;width:1080px;height:1920px}}.v{{position:absolute;inset:0;background:linear-gradient(180deg,rgb({rgb}) 0,rgb({rgb}) 250px,rgba({rgb},0) 350px),linear-gradient(0deg,rgb({rgb}) 0,rgba({rgb},.94) 90px,rgba({rgb},0) 190px)}}
h1{{position:absolute;left:64px;right:50px;top:52px;font-size:90px;line-height:1.02;letter-spacing:-.015em}}h1 em{{font-style:normal;color:{J['cor']}}}
.r{{position:absolute;left:64px;right:64px;bottom:34px;display:flex;justify-content:space-between;font-size:34px}}.r span:last-child{{color:{J['cor']}}}.r small{{font-size:26px;font-weight:500;opacity:.85}}
.c{{text-align:center;background:#f1f6f0;color:{F}}}.c img{{height:430px;margin-top:105px}}.c b{{display:block;font-size:128px;line-height:.98;margin-top:34px}}.c i{{font-style:normal;display:block;font-size:54px;margin-top:22px;opacity:.8}}
.z{{margin:44px auto 0;width:800px;background:{F};color:#fff;border-radius:34px;padding:28px 0 32px;font-size:72px;font-weight:700}}.z small{{display:block;font-size:36px;font-weight:500}}.s{{font-size:44px;font-weight:700;margin-top:34px}}"""
SAIDA.mkdir(parents=True, exist_ok=True); tmp = Path(f"D:/cache/{J['id'].lower()}-blender/carrossel.html")
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", args=["--disable-gpu"]); p = b.new_page(viewport={"width": 1080, "height": 1350})
    for i in range(1, n + 1):
        if i < n:
            f, y0, l1, l2, *e = J["slides"][i - 1]; e = e[0] if e else 1; m = "linear-gradient(90deg,transparent 0,#000 11%,#000 89%,transparent)" if e < 1 else "none"; img = next(Q.glob(f"*/{f:05d}.png")).as_uri()
            dir_ = "arraste para o lado" if i == 1 else f"{i}/{n}"
            corpo = f'<img class=q src="{img}" style="top:{-y0 * e:.0f}px;transform:scale({e});transform-origin:50% 0;-webkit-mask-image:{m}"><div class=v></div><h1>{l1}<br><em>{l2}</em></h1><p class=r><span>{J["marca"]} <small>· dados ilustrativos</small></span><span>{dir_}</span></p>'; cls = ""
        else:
            corpo = f'<img src="{(REPO / J["folha"]).as_uri()}"><b>{J["marca"].replace(" ", "<br>", 1)}</b><i>{J["sub"]}</i><div class=z><small>Fale pelo WhatsApp</small>{J["contato"]}</div><p class=s>{J["site"]}</p>'; cls = "c"
        tmp.write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}</style><body class="{cls}">{corpo}', encoding="utf8")
        p.goto(tmp.as_uri()); p.evaluate("Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode())])"); p.screenshot(path=str(SAIDA / f"carrossel-{i:02d}.png"))
    b.close()
for velho in SAIDA.glob("carrossel-*.png"):
    if int(velho.stem[-2:]) > n: print("sobrou da versão anterior:", velho.name)
print("carrossel", J["id"], n, "slides")
