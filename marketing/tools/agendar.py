"""Monta a agenda de postagens por conta de Instagram e grava as datas nas campanhas.

Regras (pedido do Renato em 28/10):
- **Contas:** @cerradofinancas (Cerrado Tech, Contabilidade, Crédito, Consultorias e Institucional), @cerra.ai,
  @cerraclass e, desde 30/10, @guiacademico (a consultoria acadêmica).
- **Início:** o Felipe começa a postar em 31/10/2026; rode com essa data para manter a ordem.
- **Repetição (30/10):** quando uma conta fica sem post novo, a agenda repete os posts dela desde o mais antigo,
  na mesma ordem, até o fim da agenda. As datas comemorativas nunca se repetem.
- **Apresentação institucional (31/10):** o "Prazer, ..." de cada marca (pastas com `-apresentacao-`) é o primeiro
  post da conta, e o carrossel animado dele sai como Reel uma semana depois.
- **Datas comemorativas (30/10):** só as nacionais, com post estático e story, sem vídeo (tools/gerar_datas.py).
  Saem no dia fixo (campo "data_fixa" do info.json), ao lado do post normal da conta.
- **Ritmo:** cada conta posta pelo menos 1 vez por dia e no máximo 2 (POR_DIA), enquanto houver conteúdo. Quando o
  conteúdo de uma conta acaba, a agenda mostra o dia como "falta conteúdo".
- **Ordem:** no @cerradofinancas, o lançamento e as campanhas de cada frente saem primeiro. Depois as séries se
  intercalam, sem repetir a mesma frente em dois dias seguidos sempre que der.
- **Vídeos:** no @cerra.ai e no @cerraclass, os vídeos próprios (comercial, lançamento, Reel do curso) viram
  postagens separadas do carrossel.
- **Ritmo novo (11/12):** a partir de 14/12 cada Instagram posta 2 vezes na seg, qua e sex (nada no domingo, a não
  ser data comemorativa). Os posts até 13/12 ficam congelados como foram publicados (lidos do agenda.json anterior);
  o que ainda não saiu continua na fila.
- **Comerciais em vídeo (11/12):** as pastas `comercial-*` (vídeos prontos das gravações) saem como Reel + story no
  Instagram da marca, um por dia de post ao lado de um post da fila, e no mesmo dia, com o mesmo vídeo, no TikTok
  (Cerrado Tech ou Guia Acadêmico). O carrossel com as cenas do vídeo entra depois na fila do Instagram, como post.
  Ordem em ORDEM_COMERCIAIS.
- **Facebook (11/12):** só o Guia Acadêmico, 1 post por dia, todos os dias, a partir de 14/12: os comerciais e depois
  toda a fila do @guiacademico, em ciclo.
- **Série do Facebook (11/12):** as pastas `facebook-guiacademico-*` (tools/gerar_guiacademico_facebook.py) saem só
  no Facebook, logo depois dos comerciais: cada tema primeiro como post único e, seis dias depois, como carrossel.
- **Vídeo + carrossel (12/12, vale sobre as regras acima):** a partir de 14/12 o dia de post do Instagram tem sempre um
  carrossel estático e, ao lado, um vídeo de verdade: comercial gravado ou 3D, comercial em cartoon 2D (pastas
  `comercial-*-2d`), chamada de 15 s ou Reel do curso, na ordem de ORDEM_VIDEOS (2D e 3D intercalados; o mesmo tema nas
  duas versões fica a pelo menos uma semana de distância). O `carrossel-animado.mp4` saiu da agenda (Instagram e
  Facebook). Sem vídeo novo, repete um que tenha saído há 28 dias ou mais; se não houver, o dia leva dois carrosséis.
  O carrossel não precisa ter o layout do vídeo: o feito com as cenas só entra nas contas sem carrossel novo.

Grava a data da primeira postagem, a conta e a orientação "Postar em..." no info.json de cada campanha, e escreve
entregas/agenda.json (lido pela aba Agenda da Central). Rode depois dos geradores de série (eles regravam o
info.json com as datas antigas) e antes do publicar.py.

Uso:
    python tools/agendar.py [AAAA-MM-DD]     # início da agenda; padrão: o do agenda.json (31/10)
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from publicar import classificar  # noqa: E402

ENTREGAS = Path(__file__).resolve().parent.parent / "entregas"

CONTAS = [
    dict(id="cerradofinancas", nome="Cerrado Finanças", arroba="@cerradofinancas", cor="#001f5c",
         frentes=["institucional", "tech", "contabilidade", "credito", "consultorias", "cerrafood"]),
    dict(id="cerraai", nome="Cerra.AI", arroba="@cerra.ai", cor="#e2873b", frentes=["cerraai"]),
    dict(id="cerraclass", nome="CerraClass", arroba="@cerraclass", cor="#ffc83d", frentes=["cerraclass"]),
    dict(id="guiacademico", nome="Guia Acadêmico", arroba="@guiacademico", cor="#1e2a44", frentes=["guiacademico"]),
]
FUTURAS = []
POR_DIA = {"cerradofinancas": 1, "cerraai": 1, "cerraclass": 1, "guiacademico": 1}  # mínimo 1, máximo 2
FORA_DA_AGENDA = {"folinha-animada", "2026-11-cerraai-material-kit-vendas",  # material de apoio, não é postagem
                  "2026-11-talita-consultora", "2026-11-felipe-marketing",  # equipe: postadas quando a equipe decidir
                  "2026-11-renato-rosa", "2026-11-camila-anjos",
                  # Tabellia: volta quando o Instagram dela existir (decisão do Renato em 12/12)
                  "2026-12-comercial-tabellia-tb1-apresentacao-tabellia",
                  "2026-12-comercial-tabellia-tb2-cartorioforms",
                  "2026-12-comercial-tabellia-tb1-apresentacao-tabellia-2d",
                  "2026-12-comercial-tabellia-tb2-cartorioforms-2d"}

CARROSSEL = "Carrossel + story"
AGENDA = ENTREGAS / "agenda.json"

# Ritmo novo (pedido do Renato em 11/12): a partir de segunda, 14/12, cada Instagram posta 2 vezes a cada 2 dias
# (seg, qua e sex) e nada no domingo, a não ser data comemorativa. O que vinha antes fica como foi publicado.
RITMO_DESDE = date(2026, 12, 14)
DIAS_INSTAGRAM = {0, 2, 4}  # seg, qua, sex
TODOS_OS_DIAS = set(range(7))
POR_DIA_NOVO = 2
RITMO_TEXTO = ("Agenda de 12/12: a partir de 14/12 cada Instagram posta seg, qua e sex um carrossel e, ao lado, um vídeo; o "
               "TikTok repete no mesmo dia o vídeo do Reel; o Facebook do Guia Acadêmico posta todo dia; domingo no "
               "Instagram só data comemorativa.")

# Comerciais em vídeo (finalizado/ das gravações): Reel + story no Instagram da marca, o mesmo vídeo no TikTok no
# mesmo dia e, depois, o carrossel com as cenas do vídeo como post.
SERIE_COMERCIAL = "Comerciais em vídeo"
SERIE_FACEBOOK = "Facebook do Guia Acadêmico"  # série que sai só no Facebook
PECA_IG = "Comercial: Reel + story"
PECA_POST = "Post: carrossel do comercial"
PECA_TT = "TikTok: comercial"
TIKTOKS = [
    dict(id="tiktok-cerradotech", nome="TikTok @cerradotech", arroba="@cerradotech", cor="#111111", rede="tiktok",
         frentes=["tech", "contabilidade", "cerraai", "cerraclass"], contas=["cerradofinancas", "cerraai", "cerraclass"]),
    dict(id="tiktok-guiacademico", nome="TikTok @guiacademico_mentor", arroba="@guiacademico_mentor", cor="#4b5563", rede="tiktok",
         frentes=["guiacademico"], contas=["guiacademico"]),
]
TIKTOK_IDS = {t["id"] for t in TIKTOKS}
# Estreia dos dois perfis (23/12: estavam vazios). Daqui em diante, seg, qua e sex o TikTok posta o vídeo do Reel do dia;
# os vídeos que já tinham saído só no Instagram entram um por dia na ter, qui e sáb, até acabarem.
TIKTOK_DESDE = date(2026, 12, 28)
DIAS_ESTREIA = {1, 3, 5}
# Carrosséis animados do Guia em 9:16 com trilha (video-tiktok.mp4), só no TikTok, enquanto não há vídeo novo (23/12):
# na qua e na sex, ao lado do comercial da segunda. A ordem começa pelos temas que mais interessam a quem está no TCC.
TIKTOK_ANIMADO = "video-tiktok.mp4"
TIKTOK_ANIMADO_DESDE = date(2027, 1, 6)
ORDEM_ANIMADOS = ["cronograma", "abnt", "ia-academica", "problema-de-pesquisa", "banca", "questionario", "tamanho-da-amostra",
                  "revisao-sistematica", "comite-de-etica", "qualitativa", "web-scraping", "etica", "lancamento",
                  "como-funciona", "apresentacao-guiacademico"]
FACEBOOK = dict(id="facebook-guiacademico", nome="Facebook Guia Acadêmico", arroba="Guia Acadêmico", cor="#1877f2",
                rede="facebook", frentes=["guiacademico"])
EXTRAS = {t["id"] for t in TIKTOKS} | {FACEBOOK["id"]}
SERIE_CHAMADA = "Chamada 15s"  # só vídeo (video-9x16.mp4), sem carrossel
PECA_CHAMADA = "Chamada de 15 s: Reel + story"
ANIMADO = "carrossel-animado.mp4"  # fora da agenda desde 14/12
# ordem dos vídeos novos no Instagram de cada conta; o TikTok segue o Instagram. Id do comercial ("-2D" = cartoon)
# ou o final do nome da pasta. A CerraClass segue a data da Turma 1 de 2027 de cada curso.
ORDEM_VIDEOS = {
    "cerradofinancas": ["C10", "T7", "C2", "T8", "C4", "AC1", "C3", "C1", "T2", "AC2", "AC3", "T3", "AC4", "T5", "AC5", "T6", "AC6", "C5", "C8", "T7-2D",
                        "chamada-credito", "C9-2D", "C6-2D", "chamada-consultoria", "T5-2D", "C9",
                        "chamada-cerrafood", "C7-2D", "C6", "chamada-institucional", "T3-2D", "C7", "T6-2D",
                        "chamada-tech", "chamada-contabilidade", "T1", "C11", "T4", "C12"],
    "cerraai": ["CA1", "CA4", "CA2", "CA3", "CA5", "CA6", "CA7", "CA8", "CA3-2D", "chamada-cerraai"],
    # CC9 (IA na Farma) por último: o vídeo fala com propagandistas e a página do curso ainda precisa ser publicada assim
    "cerraclass": ["CC4", "CC8-2D", "CC2", "CC5-2D", "chamada-cerraclass", "CC3-2D", "CC4-2D", "CC1-2D",
                   "filme-videocomia", "CC2-2D", "CC6-2D", "CC10-2D", "CC7-2D", "CC12-2D", "CC11-2D", "CC9-2D"],
    "guiacademico": ["GA1", "chamada-guiacademico", "GA2", "GA4", "GA3", "GA5", "GA6"],
}
# contas com poucos vídeos: distância mínima, em dias, entre um vídeo e outro (nos outros dias saem dois carrosséis)
ESPACO_VIDEO = {"cerraai": 4, "guiacademico": 7}
REPETE_VIDEO = 28  # um vídeo só repete depois de 28 dias
# Carrosséis próprios dos comerciais gravados (17/12): saem como post separado do vídeo, em dia escolhido; os outros
# carrosséis da fila andam uma vaga. O vídeo do mesmo tema sai 4 dias ou mais antes.
CARROSSEL_DIA = {"CA1": date(2026, 12, 23), "CA4": date(2026, 12, 28), "CA2": date(2027, 1, 4),
                 "C2": date(2026, 12, 28), "T8": date(2026, 12, 30), "C4": date(2027, 1, 4),
                 "C3": date(2027, 1, 8), "C1": date(2027, 1, 13),
                 "AC1": date(2027, 1, 6), "CA3": date(2027, 1, 8), "CA5": date(2027, 1, 13), "T2": date(2027, 1, 15),
                 "CA6": date(2027, 1, 18), "AC2": date(2027, 1, 20), "T3": date(2027, 1, 25), "AC3": date(2027, 1, 29)}
# Facebook: comerciais que chegaram com a agenda andando entram num dia certo, sem mudar o que já saiu.
# id: (dia do vídeo, dia do carrossel), em geral um dia e cinco dias depois do Instagram
FACEBOOK_NOVOS = {"GA2": (date(2026, 12, 29), date(2027, 1, 2)), "GA4": (date(2027, 1, 5), date(2027, 1, 9)),
                  "GA3": (date(2027, 1, 12), date(2027, 1, 16)),
                  "GA5": (date(2027, 1, 19), None), "GA6": (date(2027, 1, 26), None)}  # sem carrossel ainda
# não repetir: o carrossel antigo do IA na Farma fala com donos de farmácia, e o curso é para propagandistas (12/12)
# nem o C10, que fala da virada de dezembro para janeiro
NAO_REPETIR = {"2026-10-curso-ia-na-farma", "2026-12-comercial-contabil-c10-proposta-na-virada"}

# Frentes que estrearam com a agenda já em andamento (10/11: CerraFood). Entram na fila da conta a partir da data,
# um dia sim e outro não, sem mudar nada do que já foi postado antes dela.
# Voos por Cuiabá e institucionais na vertical (pedido do Renato em 27/12): só no TikTok da Cerrado, na ter, qui e sáb, ao
# lado do vídeo da estreia. O vídeo não fica na pasta: o info.json aponta para onde ele já está (video_url).
SERIE_INSTITUCIONAL = "Vídeos institucionais"
PECA_TT_INSTITUCIONAL = "TikTok: vídeo institucional"
TIKTOK_INSTITUCIONAIS = {
    "2026-12-voo-cuiaba-3d": date(2026, 12, 29), "2026-12-voo-igrejas": date(2026, 12, 31),
    "2026-12-voo-culinaria": date(2027, 1, 2), "2026-12-institucional-tem-um-minutinho": date(2027, 1, 5),
    "2026-12-voo-cuiaba-shopping": date(2027, 1, 7), "2026-12-voo-tcha-com-bolo": date(2027, 1, 9),
}
ESTREIAS = {"cerrafood": date(2026, 11, 11)}


def conta_de(frente):
    return next(c["id"] for c in CONTAS if frente in c["frentes"])


def campanhas():
    out = []
    for p in sorted(ENTREGAS.iterdir()):
        if p.is_dir() and (p / "info.json").exists() and p.name not in FORA_DA_AGENDA:
            frente, serie = classificar(p.name)
            info = json.loads((p / "info.json").read_text(encoding="utf-8"))
            out.append(dict(pasta=p.name, frente=frente, serie=info.get("serie") or serie, titulo=info["titulo"],
                            id=info.get("id"), formato=info.get("formato"), arquivos={f.name for f in p.iterdir()}))
    return out


def data_fixa(pasta):
    return json.loads((ENTREGAS / pasta / "info.json").read_text(encoding="utf-8")).get("data_fixa")


def post(c, peca=CARROSSEL, arquivo=None):
    p = dict(pasta=c["pasta"], frente=c["frente"], titulo=c["titulo"], peca=peca, arquivo=arquivo)
    return {**p, "formato": c["formato"]} if c.get("formato") and arquivo else p


def fila_financas(cs):
    """Lançamento e campanhas de frente primeiro; depois as séries intercaladas por proporção."""
    por = lambda serie, frente=None: [c for c in cs if c["serie"] == serie and (frente is None or c["frente"] == frente)]
    abertura = por("Lançamento", "institucional") + [c for f in ("tech", "contabilidade", "credito")
                                                     for c in por("Campanha da frente", f)]
    grupos = {
        "tech": por("O que a Cerrado Tech constrói"),
        "contabil": por("Para quem atendemos e o que fazemos"),
        "sabia": por("Você sabia?"),
        "credito": por("Produto a produto"),
        "entenda": por("Antes de assinar, entenda"),
        "consultoria": por("Pranchas das consultorias"),
    }
    # as séries já saem na ordem pensada nos geradores (pela data antiga)
    datas = {p.name: json.loads((p / "info.json").read_text(encoding="utf-8")).get("data", "9999-99-99") for p in ENTREGAS.iterdir() if (p / "info.json").exists()}
    for g in grupos.values():
        g.sort(key=lambda c: datas[c["pasta"]])
    fila = [post(c) for c in abertura]
    feitos = {g: 0 for g in grupos}
    anterior = fila[-1]["frente"] if fila else None
    while any(feitos[g] < len(grupos[g]) for g in grupos):
        livres = [g for g in grupos if feitos[g] < len(grupos[g]) and not (g == "entenda" and feitos["credito"] < 6)]
        if not livres:
            livres = [g for g in grupos if feitos[g] < len(grupos[g])]
        # o grupo mais "atrasado" em relação ao seu tamanho vai primeiro; evita repetir a frente do dia anterior
        livres.sort(key=lambda g: ((feitos[g] + 0.5) / len(grupos[g]), g))
        escolha = next((g for g in livres if grupos[g][feitos[g]]["frente"] != anterior), livres[0])
        c = grupos[escolha][feitos[escolha]]
        feitos[escolha] += 1
        fila.append(post(c))
        anterior = c["frente"]
    return fila


def fila_cerraai(cs):
    """A campanha de lançamento (carrossel e os 2 comerciais) e depois a série de conteúdo, na ordem do gerador.
    O carrossel animado de cada campanha da série sai como Reel separado, quatro posts depois do carrossel."""
    datas = {p.name: json.loads((p / "info.json").read_text(encoding="utf-8")).get("data", "9999-99-99") for p in ENTREGAS.iterdir() if (p / "info.json").exists()}
    lancamento = [c for c in cs if c["serie"] == "Lançamento"]
    serie = sorted((c for c in cs if c["serie"] != "Lançamento"), key=lambda c: datas[c["pasta"]])
    fila = []
    for c in lancamento:
        fila.append(post(c))
        for peca, arq in (("Reel: comercial", "video-vertical.mp4"), ("Reel: lançamento", "video-lancamento-vertical.mp4")):
            if arq in c["arquivos"]:
                fila.append(post(c, peca, arq))
    reels = [post(c, "Reel: carrossel animado", "carrossel-animado.mp4") for c in serie if "carrossel-animado.mp4" in c["arquivos"]]
    atraso = 4
    for i, c in enumerate(serie):
        fila.append(post(c, "Stories interativos (1 por dia)") if "-stories-" in c["pasta"] else post(c))
        if i >= atraso and i - atraso < len(reels):
            fila.append(reels[i - atraso])
    fila += reels[max(0, len(serie) - atraso):]
    return fila


def fila_cerraclass(cs):
    geral = [c for c in cs if c["serie"] == "Campanha da frente"]
    ordem = ["ia-na-pratica", "ia-farma", "ia-na-gestao", "excel-com-ia", "consultoria-contabil-ia", "consultoria-financeira-ia",
             "analise-de-dados", "bpmn-com-ia", "automacao-com-ia", "ciencia-de-dados", "ia-na-farma", "bi-dashboards-ia",
             "prototipacao-apps-ia"]
    pos = lambda c: next((i for i, s in enumerate(ordem) if c["pasta"].endswith("curso-" + s)), len(ordem))
    cursos = sorted((c for c in cs if c["serie"] != "Campanha da frente"), key=pos)
    fila = [post(c) for c in geral]
    for c in geral:
        if "video-extra-app-vertical.mp4" in c["arquivos"]:
            fila.append(post(c, "Reel: o app da CerraClass", "video-extra-app-vertical.mp4"))
    # carrossel do curso num dia, o Reel do mesmo curso dois dias depois
    reels = [post(c, "Reel do curso", "video-vertical.mp4") for c in cursos if "video-vertical.mp4" in c["arquivos"]]
    carrosseis = [post(c) for c in cursos]
    for i, p in enumerate(carrosseis):
        fila.append(p)
        if i >= 1 and i - 1 < len(reels):
            fila.append(reels[i - 1])
    fila += reels[max(0, len(carrosseis) - 1):]
    return fila


def fila_guiacademico(cs):
    """A apresentação primeiro e depois os temas, na ordem do gerador. O carrossel animado de cada tema sai como Reel
    separado, quatro posts depois do carrossel."""
    datas = {p.name: json.loads((p / "info.json").read_text(encoding="utf-8")).get("data", "9999-99-99") for p in ENTREGAS.iterdir() if (p / "info.json").exists()}
    ordem = sorted(cs, key=lambda c: (not c["pasta"].endswith("-lancamento"), datas[c["pasta"]]))
    reels = [post(c, "Reel: carrossel animado", "carrossel-animado.mp4") for c in ordem if "carrossel-animado.mp4" in c["arquivos"]]
    fila, atraso = [], 4
    for i, c in enumerate(ordem):
        fila.append(post(c))
        if i >= atraso and i - atraso < len(reels):
            fila.append(reels[i - atraso])
    return fila + reels[max(0, len(ordem) - atraso):]


def fila_estreia(cs):
    """A apresentação primeiro, depois a série na ordem do gerador; o carrossel animado de cada um sai como Reel
    separado, quatro posts depois."""
    datas = {p.name: json.loads((p / "info.json").read_text(encoding="utf-8")).get("data", "9999-99-99") for p in ENTREGAS.iterdir() if (p / "info.json").exists()}
    ordem = sorted(cs, key=lambda c: ("-apresentacao-" not in c["pasta"], datas[c["pasta"]]))
    reels = [post(c, "Reel: carrossel animado", "carrossel-animado.mp4") for c in ordem if "carrossel-animado.mp4" in c["arquivos"]]
    fila, atraso = [], 4
    for i, c in enumerate(ordem):
        fila.append(post(c, "Apresentação: carrossel + story (fixar no perfil)") if "-apresentacao-" in c["pasta"] else post(c))
        if i >= atraso and i - atraso < len(reels):
            fila.append(reels[i - atraso])
    return fila + reels[max(0, len(ordem) - atraso):]


def encaixar(fila, extra, desde):
    """Mantém fila[:desde] e, dali em diante, alterna um post de `extra` com um da fila."""
    out, extra, resto = fila[:desde], list(extra), fila[desde:]
    while extra or resto:
        if extra:
            out.append(extra.pop(0))
        if resto:
            out.append(resto.pop(0))
    return out


def distribuir(fila, inicio, por_dia):
    out, d = [], inicio
    for i in range(0, len(fila), por_dia):
        for p in fila[i:i + por_dia]:
            out.append({**p, "data": d.isoformat()})
        d += timedelta(days=1)
    return out


def vagas(conta, desde):
    """Dias de post a partir de `desde`: Instagram seg/qua/sex com 2 posts; Facebook todo dia com 1."""
    dias, n = (TODOS_OS_DIAS, 1) if conta == FACEBOOK["id"] else (DIAS_INSTAGRAM, POR_DIA_NOVO)
    d = desde
    while True:
        if d.weekday() in dias:
            for _ in range(n):
                yield d
        d += timedelta(days=1)


def fila_so_facebook(cs):
    """Série própria do Facebook: o post único de cada tema e, seis posts depois, o carrossel do mesmo tema."""
    datas = {c["pasta"]: json.loads((ENTREGAS / c["pasta"] / "info.json").read_text(encoding="utf-8"))["data"] for c in cs}
    cs = sorted(cs, key=lambda c: datas[c["pasta"]])
    unicos = [post(c, "Facebook: post único", None) for c in cs if "facebook.png" in c["arquivos"]]
    carrosseis = [post(c, "Facebook: carrossel", None) for c in cs if "carrossel-01.png" in c["arquivos"]]
    fila, atraso = [], 6
    for i, p in enumerate(unicos):
        fila.append(p)
        if i >= atraso and i - atraso < len(carrosseis):
            fila.append(carrosseis[i - atraso])
    return fila + carrosseis[max(0, len(unicos) - atraso):]


def ordenar_videos(videos, conta):
    """videos: pares (chave, post). Quem não está em ORDEM_VIDEOS vai para o fim, e o script avisa."""
    ordem = ORDEM_VIDEOS.get(conta, [])
    pos = lambda chave: next((i for i, v in enumerate(ordem) if v == chave or (v.islower() and chave.endswith(v))), len(ordem))
    for chave, _ in videos:
        if pos(chave) == len(ordem):
            print(f"aviso: {chave} não está em ORDEM_VIDEOS[{conta!r}]; ficou no fim")
    return [p for _, p in sorted(videos, key=lambda v: pos(v[0]))]


def main():
    anterior = json.loads(AGENDA.read_text(encoding="utf-8")) if AGENDA.exists() else {"posts": []}
    inicio = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.fromisoformat(anterior.get("inicio", "2026-10-31"))
    todas = campanhas()
    estreantes = {f: [c for c in todas if c["frente"] == f] for f in ESTREIAS}
    todas = [c for c in todas if c["frente"] not in ESTREIAS]
    comerciais = [c for c in todas if c["serie"] == SERIE_COMERCIAL]
    so_facebook = [c for c in todas if c["serie"] == SERIE_FACEBOOK]
    so_tiktok = [c for c in todas if c["serie"] == SERIE_INSTITUCIONAL]
    todas = [c for c in todas if c["serie"] not in (SERIE_COMERCIAL, SERIE_FACEBOOK, SERIE_INSTITUCIONAL)]
    fixas = [c for c in todas if data_fixa(c["pasta"])]
    apresentacoes = [c for c in todas if "-apresentacao-" in c["pasta"] and not data_fixa(c["pasta"])]
    cs = [c for c in todas if not data_fixa(c["pasta"]) and c not in apresentacoes]
    filas = {
        "cerradofinancas": fila_financas([c for c in cs if conta_de(c["frente"]) == "cerradofinancas"]),
        "cerraai": fila_cerraai([c for c in cs if conta_de(c["frente"]) == "cerraai"]),
        "cerraclass": fila_cerraclass([c for c in cs if conta_de(c["frente"]) == "cerraclass"]),
        "guiacademico": fila_guiacademico([c for c in cs if conta_de(c["frente"]) == "guiacademico"]),
    }
    # a apresentação institucional abre a fila da conta; o Reel dela sai uma semana depois
    for c in apresentacoes:
        fila = filas[conta_de(c["frente"])]
        fila.insert(0, post(c, "Apresentação: carrossel + story (fixar no perfil)"))
        if "carrossel-animado.mp4" in c["arquivos"]:
            fila.insert(min(7 * POR_DIA[conta_de(c["frente"])], len(fila)), post(c, "Reel: apresentação animada", "carrossel-animado.mp4"))
    for frente, cs_f in estreantes.items():
        if cs_f:
            conta = conta_de(frente)
            desde = max(0, (ESTREIAS[frente] - inicio).days) * POR_DIA[conta]
            filas[conta] = encaixar(filas[conta], fila_estreia(cs_f), desde)

    # até 13/12 a agenda fica como foi publicada (o Felipe já postou por ela)
    corte = RITMO_DESDE.isoformat()
    congelados = [p for p in anterior["posts"] if p["data"] < corte and p["conta"] not in EXTRAS]
    if not congelados and inicio < RITMO_DESDE:
        sys.exit("agenda.json sem os posts anteriores a 14/12: recupere-o do git antes de rodar")

    com_ig = {conta: [c for c in comerciais if conta_de(c["frente"]) == conta] for conta in filas}
    chamadas = [c for c in cs + [c for l in estreantes.values() for c in l] if c["serie"] == SERIE_CHAMADA]
    so_video = {c["pasta"] for c in chamadas}

    # ---- a partir de 14/12: em cada dia de post, um vídeo e um carrossel estático ----
    def estoque(conta):
        """(vídeos, carrosséis, última data de cada um) da conta; a última data vem dos posts congelados."""
        tem_imagem = {c["pasta"] for c in campanhas() if any(a.startswith(("carrossel-01", "stories-01")) for a in c["arquivos"])}
        carrosseis = [p for p in filas[conta] if not p["arquivo"] and p["pasta"] in tem_imagem]
        outros = [p for p in filas[conta] if p["arquivo"] and p["arquivo"] != ANIMADO]
        ultima = {}
        for p in congelados:
            if p["conta"] == conta and not p.get("fixa"):
                k = (p["pasta"], "chamada" if p["pasta"] in so_video else p["peca"].replace(" (repetição)", ""))
                ultima[k] = max(p["data"], ultima.get(k, ""))
        novos = [(c["id"], post(c, PECA_IG, "video-vertical.mp4")) for c in com_ig[conta]] + \
            [(c["pasta"], post(c, PECA_CHAMADA, "video-9x16.mp4")) for c in chamadas if conta_de(c["frente"]) == conta] + \
            [(p["pasta"], p) for p in outros if (p["pasta"], p["peca"]) not in ultima]
        videos = ordenar_videos(novos, conta) + [p for p in outros if (p["pasta"], p["peca"]) in ultima]
        # sem carrossel novo na fila, o das cenas do comercial entra como novidade
        if sum((p["pasta"], p["peca"]) not in ultima for p in carrosseis) < 10:
            carrosseis = carrosseis + [post(c, PECA_POST) for c in com_ig[conta] if "carrossel-01.png" in c["arquivos"]]
        return videos, carrosseis, ultima

    def montar(conta, ate):
        """Posts da conta de 14/12 até `ate`, e a data do último post novo."""
        videos, carrosseis, ultima = estoque(conta)
        chave = lambda p: (p["pasta"], "chamada" if p["pasta"] in so_video else p["peca"])
        out, ultimo_video, novo_ate = [], date(2000, 1, 1), max((v for v in ultima.values()), default=None)

        def depois_do_video(p, d):
            """O carrossel com as cenas do comercial só sai 4 dias ou mais depois do próprio vídeo."""
            v = ultima.get((p["pasta"], PECA_IG))
            return bool(v) and (d - date.fromisoformat(v)).days >= 4

        com_dia = {CARROSSEL_DIA[c["id"]]: post(c, PECA_POST) for c in com_ig[conta]
                   if c["id"] in CARROSSEL_DIA and "carrossel-01.png" in c["arquivos"]}
        antes = {p["pasta"]: dia for dia, p in com_dia.items()}  # não sai antes do dia escolhido

        def escolher(lista, d, minimo, dia):
            nonlocal novo_ate
            livres = [p for p in lista if p["pasta"] not in dia and (p["peca"] != PECA_POST or (depois_do_video(p, d) and d >= antes.get(p["pasta"], d)))]
            p = next((p for p in livres if chave(p) not in ultima), None)
            rep = p is None
            if rep:
                # o que saiu há mais tempo volta primeiro
                velhos = [p for p in livres if p["pasta"] not in NAO_REPETIR
                          and (d - date.fromisoformat(ultima[chave(p)])).days >= minimo]
                if not velhos:
                    return
                p = min(velhos, key=lambda p: ultima[chave(p)])
            else:
                novo_ate = d.isoformat()
            ultima[chave(p)] = d.isoformat()
            dia.add(p["pasta"])
            out.append({**p, "peca": p["peca"] + (" (repetição)" if rep else ""), "data": d.isoformat(), "conta": conta,
                        **({"repeticao": True} if rep else {})})
            return True

        d = RITMO_DESDE
        while d <= ate:
            if d.weekday() in DIAS_INSTAGRAM:
                dia, saiu = set(), False
                if (d - ultimo_video).days >= ESPACO_VIDEO.get(conta, 0):
                    saiu = escolher(videos, d, REPETE_VIDEO, dia)
                    if saiu:
                        ultimo_video = d
                for n in range(POR_DIA_NOVO - bool(saiu)):
                    escolher([com_dia[d]] if n == 0 and d in com_dia else carrosseis, d, 0, dia)
            d += timedelta(days=1)
        return out, novo_ate

    # primeiro passo: até quando cada conta tem post novo (olha um ano à frente)
    novos_ate = {conta: montar(conta, RITMO_DESDE + timedelta(days=365))[1] for conta in filas}
    fim = max([d for d in novos_ate.values() if d] + [data_fixa(c["pasta"]) for c in fixas] + [anterior.get("fim", corte)])

    # Facebook do Guia Acadêmico: todo dia, os comerciais e depois a fila inteira da conta, em ciclo
    fb_video = lambda c: post(c, PECA_IG.replace("Reel + story", "vídeo"), "video-vertical.mp4")
    fb_antigos = [c for c in com_ig["guiacademico"] if c["id"] not in FACEBOOK_NOVOS]
    fb_fila = [fb_video(c) for c in fb_antigos] + \
        [post(c, PECA_POST) for c in fb_antigos if "carrossel-01.png" in c["arquivos"]] + \
        fila_so_facebook(so_facebook) + \
        [post(c, "Chamada de 15 s: vídeo", "video-9x16.mp4") for c in chamadas if c["frente"] == "guiacademico"] + \
        [{**p, "peca": p["peca"].replace(" + story", "")} for p in filas["guiacademico"]
         if p["arquivo"] != ANIMADO and p["pasta"] not in so_video]
    novos_fb = {c["id"]: c for c in com_ig["guiacademico"] if c["id"] in FACEBOOK_NOVOS}
    encaixes = sorted([(FACEBOOK_NOVOS[k][0], fb_video(c)) for k, c in novos_fb.items()] +
                      [(FACEBOOK_NOVOS[k][1], post(c, PECA_POST)) for k, c in novos_fb.items() if FACEBOOK_NOVOS[k][1]], key=lambda x: x[0])
    for d, p in encaixes:  # um post por dia: a posição na fila é o número de dias desde o começo
        fb_fila.insert((d - RITMO_DESDE).days, p)
    facebook = []
    for i, d in enumerate(vagas(FACEBOOK["id"], RITMO_DESDE)):
        if d.isoformat() > fim or not fb_fila:
            break
        p = fb_fila[i % len(fb_fila)]
        rep = i >= len(fb_fila)
        facebook.append({**p, "peca": p["peca"] + (" (repetição)" if rep else ""), "data": d.isoformat(),
                         "conta": FACEBOOK["id"], **({"repeticao": True} if rep else {})})
    novos_ate[FACEBOOK["id"]] = max((p["data"] for p in facebook if not p.get("repeticao")), default=None)


    posts = list(congelados) + facebook
    tt_de = {c: t["id"] for t in TIKTOKS for c in t["contas"]}
    atrasados = {t["id"]: [] for t in TIKTOKS}
    for conta in filas:
        for p in montar(conta, date.fromisoformat(fim))[0]:
            posts.append(p)
            # o TikTok posta no mesmo dia o mesmo vídeo do Reel
            if p["peca"] in (PECA_IG, PECA_CHAMADA):
                tt = {**p, "peca": PECA_TT if p["peca"] == PECA_IG else "TikTok: chamada de 15 s", "conta": tt_de[conta]}
                (posts if p["data"] >= TIKTOK_DESDE.isoformat() else atrasados[tt_de[conta]]).append(tt)
    for fila in atrasados.values():
        d = TIKTOK_DESDE
        for p in sorted(fila, key=lambda p: p["data"]):
            while d.weekday() not in DIAS_ESTREIA:
                d += timedelta(days=1)
            posts.append({**p, "data": d.isoformat()})
            d += timedelta(days=1)
    animados = [c for c in campanhas() if TIKTOK_ANIMADO in c["arquivos"]]
    d = TIKTOK_ANIMADO_DESDE
    for c in sorted(animados, key=lambda c: next(i for i, s in enumerate(ORDEM_ANIMADOS) if c["pasta"].endswith("-" + s))):
        while d.weekday() not in {2, 4}:
            d += timedelta(days=1)
        posts.append({**post(c, "TikTok: carrossel animado com trilha", TIKTOK_ANIMADO), "data": d.isoformat(), "conta": tt_de[conta_de(c["frente"])]})
        d += timedelta(days=1)
    for c in so_tiktok:
        if c["pasta"] not in TIKTOK_INSTITUCIONAIS:
            print(f"aviso: {c['pasta']} sem data em TIKTOK_INSTITUCIONAIS; ficou fora da agenda")
            continue
        posts.append({**post(c, PECA_TT_INSTITUCIONAL, "video-vertical.mp4"), "data": TIKTOK_INSTITUCIONAIS[c["pasta"]].isoformat(),
                      "conta": tt_de["cerradofinancas"]})
    for t in TIKTOKS:
        novos_ate[t["id"]] = max((p["data"] for p in posts if p["conta"] == t["id"]), default=None)
    # datas comemorativas: no dia fixo (domingo inclusive), além dos posts normais da conta
    for c in fixas:
        if data_fixa(c["pasta"]) >= corte:
            posts.append({**post(c, "Data comemorativa: post + story"), "data": data_fixa(c["pasta"]),
                          "conta": conta_de(c["frente"]), "fixa": True})

    # cada campanha: data da primeira postagem, conta e a orientação de quando postar
    nomes = {**{c["id"]: c["arroba"] for c in CONTAS}, **{c["id"]: c["nome"] for c in TIKTOKS + [FACEBOOK]}}
    por_pasta = {}
    for p in sorted(posts, key=lambda p: p["data"]):
        if not p.get("repeticao") and not p.get("fixa"):
            por_pasta.setdefault(p["pasta"], []).append(p)
    for pasta, ps in por_pasta.items():
        arq = ENTREGAS / pasta / "info.json"
        if not arq.exists():
            continue
        info = json.loads(arq.read_text(encoding="utf-8"))
        ig = [p for p in ps if p["conta"] not in EXTRAS]
        conta = next(c for c in CONTAS + TIKTOKS + [FACEBOOK] if c["id"] == (ig or ps)[0]["conta"])  # a série do Facebook só tem Facebook
        if any(p["data"] >= corte for p in ps):
            quando = "; ".join(f"{date.fromisoformat(p['data']).strftime('%d/%m')} no {nomes[p['conta']]} ({p['peca'].lower()})" for p in ps)
            texto = f"Postar em {quando}. {RITMO_TEXTO}"
        else:
            quando = "; ".join(f"{date.fromisoformat(p['data']).strftime('%d/%m')} ({p['peca'].lower()})" for p in ps) if len(ps) > 1 \
                else date.fromisoformat(ps[0]["data"]).strftime("%d/%m")
            texto = f"Postar em {quando} no {nomes[conta['id']]} (agenda de 30/10, a partir de 31/10: de 1 a 2 posts por dia em cada conta)."
        info["data"] = ps[0]["data"]
        info["conta"] = nomes[conta["id"]]
        info["orientacoes"] = [texto] + [o for o in info.get("orientacoes", []) if not o.startswith("Postar em")]
        arq.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    contas = [{**c, "rede": "instagram"} for c in CONTAS] + TIKTOKS + [FACEBOOK]
    agenda = {
        "inicio": inicio.isoformat(), "fim": fim,
        "por_dia": {**POR_DIA, **{c["id"]: 1 for c in TIKTOKS + [FACEBOOK]}},
        "ritmo": {
            "desde": corte,
            "dias": {c["id"]: sorted(TODOS_OS_DIAS if c["id"] == FACEBOOK["id"] else
                                     DIAS_INSTAGRAM | DIAS_ESTREIA if c["id"] in TIKTOK_IDS else DIAS_INSTAGRAM) for c in contas},
            "texto": {c["id"]: ("1 post por dia" if c["id"] == FACEBOOK["id"] else
                                "o comercial na seg e, na qua e na sex, um tema animado com trilha" if c["id"] == "tiktok-guiacademico" else
                                "o vídeo do Reel, no mesmo dia, e um da estreia na ter, qui e sáb" if c["id"] in TIKTOK_IDS else
                                "vídeo + carrossel seg, qua e sex") for c in contas},
        },
        "redes": [
            dict(id="instagram", nome="Instagram", texto="Um carrossel e um vídeo por conta na segunda, quarta e sexta"),
            dict(id="tiktok", nome="TikTok", texto="O vídeo do Reel, no mesmo dia, em @cerradotech e @guiacademico_mentor"),
            dict(id="facebook", nome="Facebook", texto="Guia Acadêmico, 1 post por dia"),
        ],
        "contas": [{k: c[k] for k in ("id", "nome", "arroba", "cor", "frentes", "rede")} for c in contas],
        "futuras": FUTURAS,
        "novos_ate": {c: d for c, d in novos_ate.items() if d},
        "posts": sorted(posts, key=lambda p: (p["data"], p["conta"])),
    }
    AGENDA.write_text(json.dumps(agenda, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for conta, d in novos_ate.items():
        print(f"{conta}: conteúdo novo até {date.fromisoformat(d).strftime('%d/%m') if d else '-'}")
    print(f"comerciais: {len(comerciais)}; Facebook: {len(facebook)} posts")
    print(f"agenda até {date.fromisoformat(fim).strftime('%d/%m/%Y')}")


if __name__ == "__main__":
    main()
