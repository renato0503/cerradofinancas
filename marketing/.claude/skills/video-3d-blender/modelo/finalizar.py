"""T7 · junta o 3D do Blender com títulos, legenda karaokê, cartão final e áudio (um único documento HyperFrames).
Uso: python -X utf8 finalizar.py            monta o projeto e tira fotos de conferência
     python -X utf8 finalizar.py --render   render, loudness, .srt, capa e entrega em finalizado/"""
import html, json, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
AQUI = Path(__file__).resolve().parent; T7 = AQUI.parents[1]; BASE = T7.parents[1]; MKT = BASE.parent; ROOT = MKT.parent
sys.path[:0] = [str(BASE/"finalizados_2d/_base"), str(BASE/"_edicao")]
from montar_cartoon import agrupar_legendas
from finalizar_reel3d import mixar_trilha_e_sfx
HF = MKT/"filmes/node_modules/.bin/hyperframes.cmd"; CACHE = Path("D:/cache/t7-blender"); PROJ = CACHE/"hf"; SFX = MKT/".claude/skills/sound-effects/sfx"
META = json.loads((T7/"edicao/show-3d/meta.json").read_text(encoding="utf8")); PAL = [w for w in META["palavras"] if w["w"]]
VOZ = T7/"edicao/show-3d/assets/voz.wav"; DUR, CARTAO, SR = 36.6, 32.40, 48000
TIT = [(0, 5.10, "3 planilhas,<br><em>3 números</em>"), (5.25, 8.40, "A decisão<br><em>fica parada</em>"), (9.05, 14.95, "Painel de BI<br><em>sob medida</em>"),
       (15.10, 17.90, "Resultado<br><em>contra a meta</em>"), (18.02, 21.35, "Onde investigar,<br><em>em segundos</em>"),
       (21.50, 25.12, "Fonte e horário<br><em>à vista</em>"), (25.29, 27.92, "Fim das planilhas<br><em>paralelas</em>"), (28.05, 31.20, "Decida<br><em>mais rápido</em>")]
def rodar(c, **k): subprocess.run([str(x) for x in c], check=True, **k)

def audio():
    base = CACHE/"base.wav"; mixar_trilha_e_sfx(VOZ, base, "tech", [], 0.0, DUR, trilha_slug="inspired")
    ler = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    b = ler(base); fx = np.zeros_like(b)
    def poe(arq, t, pico, corta=None, fade=.08):
        x = ler(SFX/arq); x = x[:int(corta*SR)] if corta else x; n = min(len(x), int(fade*SR)); x[-n:] *= np.linspace(1, 0, n)[:, None]
        i = int(t*SR); x = x[:max(0, len(fx)-i)]; fx[i:i+len(x)] += x*pico/max(1e-6, np.abs(x).max())
    for k in range(6): poe("tick/fs384187.ogg", 5.35+k*.5, .05, .3)
    poe("typing/fs-511418-data-reveal-sound.ogg", 9.0, .06, 2.2, .6); poe("transition/fs-683096-woosh.ogg", 9.5, .07)
    for k in range(20): poe("ui-blip/kenney-ui-rollover2.ogg", 10.65+k*.168+.03*(k*7 % 3), .045, .2)
    poe("impact/kenney-impact-impactsoft-heavy-000.ogg", 14.40, .16); poe("whoosh/fs-264777-swoosh.ogg", 15.35, .07)
    for k in range(5): poe("click/kenney-interface-tick-001.ogg", 17.40+k*.09, .06)
    poe("click/kenney-interface-select-002.ogg", 18.55, .09); poe("ui-blip/kenney-digital-twotone1.ogg", 19.45, .04); poe("pop/fs-824189-pop-in-sfx.ogg", 20.0, .08)
    for t in (22.55, 23.60): poe("ding/kenney-interface-confirmation-001.ogg", t, .07)
    for t in (26.18, 26.73, 27.33): poe("impact/kenney-impact-impactsoft-heavy-001.ogg", t, .15)
    # caneta no papel: ruído filtrado que segue a velocidade do traço
    n = int(1.9*SR); r = np.random.default_rng(3).normal(size=n); e = np.fft.rfft(r); f = np.fft.rfftfreq(n, 1/SR); e *= np.exp(-((f-4200)/2300)**2); r = np.fft.irfft(e, n)
    s = np.linspace(0, 1, n); r *= (.25+.75*np.abs(np.cos(s*27+.6)))*np.minimum(1, np.minimum(s, 1-s)*20); i = int(28.45*SR); fx[i:i+n] += (r/np.abs(r).max()*.05)[:, None]
    poe("transition/fs-786514-swoosh-v2.ogg", 31.65, .07); poe("ding/kenney-interface-confirmation-002.ogg", 32.65, .07)
    pre = CACHE/"pre.wav"; m = (b+fx).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", str(pre)], input=m.tobytes(), check=True)
    txt = subprocess.run(["ffmpeg", "-i", str(pre), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; L = float(txt.split("I:")[-1].split("LUFS")[0])
    rodar(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", f"volume={-14-L:.2f}dB,alimiter=limit=0.80:attack=2:release=60:level=false", "-ar", SR, "-c:a", "pcm_s16le", CACHE/"mix.wav"])

def montar():
    a = PROJ/"assets"; a.mkdir(parents=True, exist_ok=True); g = MKT/"filmes/comercial-tech-v2/hf/9x16/assets/gsap/gsap.min.js"
    shutil.copy2(g, a); shutil.copy2(AQUI/"fontes/inter.woff2", a)
    lg = Image.open(ROOT/"img/folinha-hero.png").convert("RGBA"); lg.crop(lg.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()).save(a/"folinha.png")
    lista = CACHE/"seq"; shutil.rmtree(lista, ignore_errors=True); lista.mkdir()
    import os
    for p in (CACHE/"quadros").glob("*/*.png"): os.link(p, lista/p.name)
    n = len(list(lista.iterdir())); print("quadros 3D:", n)
    rodar(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", lista/"%05d.png", "-c:v", "libx264", "-crf", "10", "-g", "15", "-pix_fmt", "yuv420p",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", a/"sala.mp4"])
    tits = "\n".join(f'<h1 class="tit clip" data-start="{x:.3f}" data-duration="{y-x:.3f}" data-track-index="5">{"".join(f"<span class=m><span>{l}</span></span>" for l in t.split("<br>"))}</h1>' for x, y, t in TIT)
    gr = agrupar_legendas(PAL); legs = []
    for i, gp in enumerate(gr):
        x = gp[0]["a"]; y = min(CARTAO, gp[-1]["b"]+.12, gr[i+1][0]["a"]-.02 if i+1 < len(gr) else 99)
        if y-x > .08: legs.append(f'<div class="leg clip" data-start="{x:.3f}" data-duration="{y-x:.3f}" data-track-index="{6+i%2}"><p>'+" ".join(f'<span class="w" data-a="{w["a"]:.3f}">{html.escape(w["w"])}</span>' for w in gp)+"</p></div>")
    doc = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>T7 · painéis de BI</title><script src="assets/gsap.min.js"></script><style>
@font-face{{font-family:Inter;src:url(assets/inter.woff2) format("woff2");font-weight:100 900}}*{{box-sizing:border-box;margin:0;padding:0}}
html,body,#root{{width:1080px;height:1920px;overflow:hidden;position:relative;background:#050b1f;font-family:Inter;color:#fff}}
video{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
#veu{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(3,12,38,.9) 0,rgba(3,12,38,.78) 300px,rgba(3,12,38,.34) 440px,rgba(3,12,38,0) 560px),linear-gradient(0deg,rgba(3,12,38,.72) 0,rgba(3,12,38,0) 330px)}}
#veu2{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(3,12,38,.97) 0,rgba(3,12,38,.95) 400px,rgba(3,12,38,0) 600px)}}
.tit{{position:absolute;left:70px;right:60px;top:150px;font-weight:850;font-size:104px;line-height:1.02;letter-spacing:-.04em}}.tit em{{font-style:normal;color:#fecb00}}
.m{{display:block;overflow:hidden;padding:.04em .04em .14em;margin:-.04em -.04em -.14em}}.m>span{{display:block}}
.leg{{position:absolute;left:50px;right:50px;bottom:108px;text-align:center}}.leg p{{display:inline-block;background:rgba(3,10,28,.86);border-radius:20px;padding:14px 30px 18px;font-weight:800;font-size:56px;line-height:1.14;letter-spacing:-.02em;white-space:nowrap}}
.leg .w{{color:#b9c4dc}}.leg .w.on{{color:#fff}}
#nota{{position:absolute;left:0;right:0;bottom:58px;text-align:center;font-weight:600;font-size:25px;color:#d5def0}}
#cartao{{position:absolute;inset:0;background:#fbf8ef;color:#0b1b3f;text-align:center}}#folha{{position:absolute;left:290px;top:270px;width:500px;height:500px;object-fit:contain}}
#nome{{position:absolute;left:0;right:0;top:830px;font-weight:850;font-size:146px;letter-spacing:-.05em;color:#001f5c}}#sub{{position:absolute;left:0;right:0;top:1015px;font-weight:650;font-size:54px;letter-spacing:-.02em;color:#33456d}}
#zap{{position:absolute;left:130px;width:820px;top:1190px;background:#001f5c;color:#fff;border-radius:34px;padding:34px 0 38px;font-weight:800;font-size:62px;letter-spacing:-.02em}}#zap small{{display:block;font-size:38px;font-weight:650;color:#fecb00;letter-spacing:0;margin-bottom:6px}}
#site{{position:absolute;left:0;right:0;top:1440px;font-weight:750;font-size:46px;color:#001f5c}}
</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920" data-fps="30">
<video id="sala" class="clip" src="assets/sala.mp4" data-start="0" data-duration="{n/30:.3f}" data-track-index="1" muted playsinline></video>
<div id="veu" class="clip" data-start="0" data-duration="{CARTAO+.2:.3f}" data-track-index="2"></div>
<div id="veu2" class="clip" data-start="21.433" data-duration="6.567" data-track-index="4"></div>
<p id="nota" class="clip" data-start="0" data-duration="28" data-track-index="3">Dados ilustrativos</p>
{tits}
{chr(10).join(legs)}
<div id="cartao" class="clip" data-start="{CARTAO}" data-duration="{DUR-CARTAO:.3f}" data-track-index="9"><img id="folha" src="assets/folinha.png" alt="Cerrado Tech"><p id="nome">Cerrado Tech</p><p id="sub">Painéis de BI sob medida</p>
<div id="zap"><small>Fale pelo WhatsApp</small>(67) 99351-5206</div><p id="site">cerradofinancas.com.br/tech</p></div></div>
<script>const tl=gsap.timeline({{paused:true}});window.__timelines={{main:tl}};
document.querySelectorAll(".tit").forEach((h,i)=>{{const s=+h.dataset.start,d=+h.dataset.duration,m=h.querySelectorAll(".m>span");if(i)tl.fromTo(m,{{yPercent:112}},{{yPercent:0,duration:.5,stagger:.09,ease:"power4.out"}},s);tl.to(m,{{yPercent:-112,duration:.22,stagger:.03,ease:"power2.in"}},s+d-.26)}});
tl.to("#veu",{{opacity:0,duration:.5}},31.25);const c={CARTAO};
tl.fromTo("#cartao",{{opacity:0}},{{opacity:1,duration:.2}},c);tl.fromTo("#folha",{{scale:.62,y:60,opacity:0}},{{scale:1,y:0,opacity:1,duration:.65,ease:"back.out(1.5)"}},c+.08);
tl.fromTo("#nome",{{y:70,opacity:0}},{{y:0,opacity:1,duration:.5,ease:"power3.out"}},c+.26);tl.fromTo("#sub",{{y:40,opacity:0}},{{y:0,opacity:1,duration:.45,ease:"power3.out"}},c+.42);
tl.fromTo("#zap",{{y:80,opacity:0}},{{y:0,opacity:1,duration:.5,ease:"back.out(1.4)"}},c+.6);tl.fromTo("#site",{{y:30,opacity:0}},{{y:0,opacity:1,duration:.45,ease:"power3.out"}},c+.78);
tl.to("#folha",{{scale:1.05,duration:{DUR-CARTAO-.8:.2f},ease:"sine.inOut"}},c+.76);tl.to("#zap",{{scale:1.03,duration:.45,yoyo:true,repeat:3,ease:"sine.inOut"}},c+1.5);tl.set({{}},{{}},{DUR});
window.addEventListener("hf-seek",e=>{{const s=e.detail.time;tl.seek(s,false);document.querySelectorAll(".leg .w").forEach(w=>w.classList.toggle("on",s>=+w.dataset.a))}});</script></body></html>'''
    (PROJ/"index.html").write_text(doc, encoding="utf8")

def entregar():
    bruto = PROJ/"bruto.mp4"; rodar([HF, "render", "--crf", "16", "--quiet", "--gpu", "--browser-gpu", "--frames-cache-dir", r"D:\cache\hf-frames", "-o", bruto, "."], cwd=PROJ)
    F = BASE/"finalizado"; alvo = F/"T7-dashboards-reel3d.mp4"; ant = F/"_anteriores"; ant.mkdir(exist_ok=True)
    velho = ant/"T7-dashboards-reel3d-v1.mp4"
    if alvo.exists() and not velho.exists(): shutil.copy2(alvo, velho)
    rodar(["ffmpeg", "-v", "error", "-y", "-i", bruto, "-i", CACHE/"mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "19", "-preset", "slow", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", alvo])
    ts = lambda s: f"{int(s//3600):02d}:{int(s%3600//60):02d}:{int(s%60):02d},{int(s*1000)%1000:03d}"; bl, at = [], []
    for w in PAL:
        at.append(w)
        if w["w"][-1] in ".?!" or len(at) >= 7 or len(" ".join(x["w"] for x in at)) >= 38: bl.append(at); at = []
    if at: bl.append(at)
    (F/"T7-dashboards-reel3d.srt").write_text("\n".join(f"{i}\n{ts(b[0]['a'])} --> {ts(b[-1]['b'])}\n{' '.join(x['w'] for x in b)}\n" for i, b in enumerate(bl, 1)), encoding="utf8")
    (F/"capas").mkdir(exist_ok=True); rodar(["ffmpeg", "-v", "error", "-y", "-ss", "0.3", "-i", alvo, "-frames:v", "1", F/"capas/T7-capa-9x16.png"]); print("ok", alvo)

if __name__ == "__main__":
    if "--audio" in sys.argv: audio()
    elif "--render" in sys.argv: audio(); montar(); entregar()
    else: montar()
