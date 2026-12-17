"""Peças de post a partir dos quadros limpos do 3D. Lê post3d.json ao lado da cena e gera:
- capa-9x16.png (1080x1920, capa do Reel e do TikTok): tudo dentro de y 250-1670, que é o que sobra dos botões do app e do corte 3:4 da grade;
- carrossel-01..NN.png (1080x1350, 4:5, feed do Instagram e Facebook): as cenas e, por último, a chamada.
post3d.json: {"id","marca" (cerrado-contabilidade|cerrado-tech|guia|cerraclass),"cor" (opcional),"sub","capa":[quadro,[topo,base],"linha 1","linha 2"],"slides":[...]}
[topo, base] = onde a cena começa e termina no quadro de 1920; o script centraliza e reduz só o necessário, para nenhum texto do 3D sair cortado.
Uso: python -X utf8 post3d.py <pasta edicao/blender> <pasta de saída> [capa|carrossel]"""
import json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]; KIT = "marketing/kits/"
ZAP = ("Fale pelo WhatsApp", "(67) 99351-5206")
MARCAS = {
    "cerrado-contabilidade": dict(nome="Cerrado Contabilidade", cor="#86efac", fundo="#071b14", papel="#f1f6f0", tinta="#071b14", logo="img/folinha-hero.png", site="cerradofinancas.com.br/contabilidade", fonte=("plex-cond-700.woff2", 700, "100%"), zap=ZAP, cta="Cerrado<br>Contabilidade"),
    "cerrado-tech": dict(nome="Cerrado Tech", cor="#fecb00", fundo="#000f2e", papel="#fbf8ef", tinta="#001f5c", logo="img/folinha-hero.png", site="cerradofinancas.com.br/tech", fonte=("inter.woff2", 800, "100%"), zap=ZAP, cta="Cerrado<br>Tech"),
    "guia": dict(nome="Guia Acadêmico", cor="#e6b84c", fundo="#10182c", papel="#f6f2e9", tinta="#1e2a44", logo=KIT + "guiacademico/logos/guia-academico.png", site="guiacademico.com.br", fonte=("plex-cond-700.woff2", 700, "100%"), zap=ZAP, cta=""),
    "cerraclass": dict(nome="CerraClass", cor="#ff9f2e", fundo="#141414", papel="", tinta="#141414", logo=KIT + "cerraclass/logos/cerraclass.png", site="cerraclass.com.br", fonte=("bricolage.woff2", 800, "75%"), zap=("Consulte a próxima turma", "(67) 99351-5206"), cta="CerraClass"),
}


def comprime(f):
    """Paleta de 256 cores com pontilhado, sem faixas no fundo. Cor rara (um pino vermelho) pesa mais na paleta, para não sumir."""
    import numpy as np
    from PIL import Image
    im = Image.open(f).convert("RGB"); u, n = np.unique((np.asarray(im).reshape(-1, 3) >> 2), axis=0, return_counts=True)
    v = np.repeat(((u << 2) + 2).astype(np.uint8), np.ceil(n ** .45).astype(int), axis=0); v = np.resize(v, (-(-len(v) // 512) * 512, 3)).reshape(-1, 512, 3)
    im.quantize(palette=Image.fromarray(v).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=2), dither=Image.Dither.FLOYDSTEINBERG).save(f, optimize=True)


def cena(img, caixa, ini, fim):
    """Posiciona o quadro para a caixa [topo, base] caber entre ini e fim; as bordas somem no fundo da marca quando ele encolhe."""
    t, b = caixa; e = min(1, (fim - ini) / (b - t)); y = (ini + fim) / 2 - (t + b) / 2 * e
    m = "linear-gradient(90deg,transparent 0,#000 4%,#000 96%,transparent)," if e < .995 else ""
    return f'<img class=q src="{img}" style="top:{y:.0f}px;transform:scale({e:.3f});-webkit-mask-image:{m}linear-gradient(180deg,transparent 0,#000 8%,#000 90%,transparent);-webkit-mask-composite:source-in">'


def gerar(B, saida, so=None):
    from playwright.sync_api import sync_playwright
    J = json.loads((B / "post3d.json").read_text(encoding="utf8")); M = {**MARCAS[J["marca"]], **({"cor": J["cor"]} if J.get("cor") else {})}; F, cor = M["fundo"], M["cor"]; C = Path(f"D:/cache/{J['id'].lower()}-blender")
    rgb = ",".join(str(int(F[i:i + 2], 16)) for i in (1, 3, 5)); arq, peso, larg = M["fonte"]; media = B / "fontes/plex-cond-500.woff2" if arq.startswith("plex") else B / "fontes" / arq
    css = f"""@font-face{{font-family:P;src:url({(B / 'fontes' / arq).as_uri()});font-weight:651 900;font-stretch:75% 100%}}@font-face{{font-family:P;src:url({media.as_uri()});font-weight:100 650;font-stretch:75% 100%}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;overflow:hidden;background:{F};font-family:P;color:#fff;position:relative}}.q{{position:absolute;left:0;width:1080px;height:1920px;transform-origin:50% 0}}
h1{{position:absolute;left:64px;right:44px;font-weight:{peso};font-stretch:{larg};line-height:1.02;letter-spacing:-.018em}}h1 em{{font-style:normal;color:{cor}}}.v{{position:absolute;inset:0}}
.r{{position:absolute;left:64px;right:64px;bottom:34px;display:flex;justify-content:space-between;align-items:baseline;font-size:34px;font-weight:700}}.r span:last-child{{color:{cor}}}.r small{{font-size:26px;font-weight:500;opacity:.85}}
.c{{text-align:center;background:{M['papel'] or cor};color:{M['tinta']}}}.z{{margin:46px auto 0;width:820px;background:{M['tinta']};color:#fff;border-radius:34px;padding:28px 0 32px;font-size:72px;font-weight:700}}.z small{{display:block;font-size:38px;font-weight:600;color:{cor if M['papel'] else '#fff'}}}"""
    quadro = lambda q: next((C / "quadros").glob(f"*/{q:05d}.png")).as_uri(); saida.mkdir(parents=True, exist_ok=True); feitos = []
    nota = "dados fictícios" if J["marca"] == "guia" else "dados ilustrativos"
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome", args=["--disable-gpu"])
        def foto(nome, corpo, h, cls=""):
            tmp = C / "post3d.html"; tmp.write_text(f'<!doctype html><meta charset=utf-8><style>{css}body{{height:{h}px}}</style><body class="{cls}">{corpo}', encoding="utf8")
            p = b.new_page(viewport={"width": 1080, "height": h}); p.goto(tmp.as_uri()); p.evaluate("Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode())])")
            for k in range(40):  # título nunca quebra em três linhas nem passa da margem
                if not p.evaluate("(()=>{const h=document.querySelector('h1');if(!h)return false;const s=parseFloat(getComputedStyle(h).fontSize);if(h.scrollWidth>h.clientWidth||h.offsetHeight>s*2.3){h.style.fontSize=(s-3)+'px';return true}return false})()"): break
            p.screenshot(path=str(saida / nome)); p.close(); comprime(saida / nome); feitos.append(nome)
        if so != "carrossel":
            q, cx, l1, l2 = J["capa"]
            foto("capa-9x16.png", cena(quadro(q), cx, 590, 1560) + f'<div class=v style="background:linear-gradient(180deg,rgb({rgb}) 0,rgb({rgb}) 480px,rgba({rgb},0) 590px),linear-gradient(0deg,rgb({rgb}) 0,rgb({rgb}) 235px,rgba({rgb},0) 380px)"></div><h1 style="top:268px;font-size:{118 if larg == "75%" else 106}px">{l1}<br><em>{l2}</em></h1><p style="position:absolute;left:0;right:0;top:1610px;text-align:center;font-size:36px;font-weight:700">{M["nome"]} <small style="font-size:28px;font-weight:500;opacity:.85">· {nota}</small></p>', 1920)
        if so != "capa":
            n = len(J["slides"]) + 1
            for i, (q, cx, l1, l2) in enumerate(J["slides"], 1):
                foto(f"carrossel-{i:02d}.png", cena(quadro(q), cx, 350, 1215) + f'<div class=v style="background:linear-gradient(180deg,rgb({rgb}) 0,rgb({rgb}) 250px,rgba({rgb},0) 340px),linear-gradient(0deg,rgb({rgb}) 0,rgba({rgb},.96) 90px,rgba({rgb},0) 185px)"></div><h1 style="top:52px;font-size:{102 if larg == "75%" else 90}px">{l1}<br><em>{l2}</em></h1><p class=r><span>{M["nome"]} <small>· {nota}</small></span><span>{"arraste para o lado" if i == 1 else f"{i}/{n}"}</span></p>', 1350)
            logo = (REPO / M["logo"]).as_uri(); selo = 'width:400px;height:400px;object-fit:contain;background:#fff;border:11px solid #141414;border-radius:50%;padding:54px;margin-top:100px' if J["marca"] == "cerraclass" else ("width:640px;margin-top:130px" if J["marca"] == "guia" else "height:430px;margin-top:105px")
            nome = f'<b style="display:block;font-size:{150 if larg == "75%" else 128}px;font-stretch:80%;line-height:.98;margin-top:34px;font-weight:{peso}">{M["cta"]}</b>' if M["cta"] else ""
            foto(f"carrossel-{n:02d}.png", f'<img src="{logo}" style="{selo}">{nome}<p style="font-size:{60 if M["cta"] == "" else 54}px;font-weight:{700 if M["cta"] == "" else 500};line-height:1.12;margin:{48 if M["cta"] == "" else 24}px 60px 0">{J["sub"]}</p><div class=z><small>{M["zap"][0]}</small>{M["zap"][1]}</div><p style="font-size:46px;font-weight:700;margin-top:36px">{M["site"]}</p>', 1350, "c")
            for velho in saida.glob("carrossel-*.png"):
                if velho.stem[-2:].isdigit() and int(velho.stem[-2:]) > n: velho.unlink(); print("tirou slide da versão anterior:", velho.name)
        b.close()
    print(J["id"], len(feitos), "peças em", saida)


if __name__ == "__main__": gerar(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), *sys.argv[3:4])
