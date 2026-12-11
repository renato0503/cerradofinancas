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
  Instagram da marca, um por dia de post ao lado de um post da fila, e num TikTok (Cerrado Tech ou Guia Acadêmico),
  1 vídeo ter, qui e sáb, sem repetição. Ordem em ORDEM_COMERCIAIS e ORDEM_TIKTOK.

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
                  "2026-11-renato-rosa", "2026-11-camila-anjos"}

CARROSSEL = "Carrossel + story"
AGENDA = ENTREGAS / "agenda.json"

# Ritmo novo (pedido do Renato em 11/12): a partir de segunda, 14/12, cada Instagram posta 2 vezes a cada 2 dias
# (seg, qua e sex) e nada no domingo, a não ser data comemorativa. O que vinha antes fica como foi publicado.
RITMO_DESDE = date(2026, 12, 14)
DIAS_INSTAGRAM = {0, 2, 4}  # seg, qua, sex
DIAS_TIKTOK = {1, 3, 5}  # ter, qui, sáb: o TikTok sai nos dias em que o Instagram descansa
POR_DIA_NOVO = 2
RITMO_TEXTO = ("Agenda de 11/12: a partir de 14/12 cada Instagram posta 2 vezes seg, qua e sex, e o TikTok 1 vídeo ter, "
               "qui e sáb; domingo só data comemorativa.")

# Comerciais em vídeo (finalizado/ das gravações): Reel + story no Instagram da marca e um TikTok por marca-mãe.
SERIE_COMERCIAL = "Comerciais em vídeo"
PECA_IG = "Comercial: Reel + story"
PECA_TT = "TikTok: comercial"
TIKTOKS = [
    dict(id="tiktok-cerradotech", nome="TikTok Cerrado Tech", arroba="TikTok Cerrado Tech", cor="#111111",
         frentes=["tech", "contabilidade", "cerraai", "cerraclass"], contas=["cerradofinancas", "cerraai", "cerraclass"]),
    dict(id="tiktok-guiacademico", nome="TikTok Guia Acadêmico", arroba="TikTok Guia Acadêmico", cor="#4b5563",
         frentes=["guiacademico"], contas=["guiacademico"]),
]
TIKTOK_IDS = {t["id"] for t in TIKTOKS}
# ordem de saída: no Instagram vale a ordem dentro de cada conta; no TikTok, as marcas se alternam
ORDEM_COMERCIAIS = ["C10", "T5", "C1", "C4", "T3", "C2", "C9", "T8", "C3", "C6", "TB1", "C7", "C8", "T2", "C5",
                    "CA1", "CA2", "CA3", "CC4", "CC2", "GA1"]
ORDEM_TIKTOK = ["C10", "CA1", "T5", "CC4", "C1", "CA2", "T3", "C4", "TB1", "CA3", "C2", "T8", "CC2", "C9", "C3",
                "C6", "T2", "C7", "C8", "C5", "GA1"]

# Frentes que estrearam com a agenda já em andamento (10/11: CerraFood). Entram na fila da conta a partir da data,
# um dia sim e outro não, sem mudar nada do que já foi postado antes dela.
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
                            id=info.get("id"), arquivos={f.name for f in p.iterdir()}))
    return out


def data_fixa(pasta):
    return json.loads((ENTREGAS / pasta / "info.json").read_text(encoding="utf-8")).get("data_fixa")


def post(c, peca=CARROSSEL, arquivo=None):
    return dict(pasta=c["pasta"], frente=c["frente"], titulo=c["titulo"], peca=peca, arquivo=arquivo)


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
    datas = {p.name: json.loads((p / "info.json").read_text(encoding="utf-8"))["data"] for p in ENTREGAS.iterdir() if (p / "info.json").exists()}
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
    datas = {p.name: json.loads((p / "info.json").read_text(encoding="utf-8"))["data"] for p in ENTREGAS.iterdir() if (p / "info.json").exists()}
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
    datas = {p.name: json.loads((p / "info.json").read_text(encoding="utf-8"))["data"] for p in ENTREGAS.iterdir() if (p / "info.json").exists()}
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
    datas = {p.name: json.loads((p / "info.json").read_text(encoding="utf-8"))["data"] for p in ENTREGAS.iterdir() if (p / "info.json").exists()}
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
    """Dias de post a partir de `desde` no ritmo novo: Instagram seg/qua/sex com 2 posts; TikTok ter/qui/sáb com 1."""
    dias, n = (DIAS_TIKTOK, 1) if conta in TIKTOK_IDS else (DIAS_INSTAGRAM, POR_DIA_NOVO)
    d = desde
    while True:
        if d.weekday() in dias:
            for _ in range(n):
                yield d
        d += timedelta(days=1)


def ordenar_comerciais(cs, ordem):
    pos = {v: i for i, v in enumerate(ordem)}
    return sorted(cs, key=lambda c: pos.get(c["id"], len(ordem)))


def main():
    anterior = json.loads(AGENDA.read_text(encoding="utf-8")) if AGENDA.exists() else {"posts": []}
    inicio = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.fromisoformat(anterior.get("inicio", "2026-10-31"))
    todas = campanhas()
    estreantes = {f: [c for c in todas if c["frente"] == f] for f in ESTREIAS}
    todas = [c for c in todas if c["frente"] not in ESTREIAS]
    comerciais = [c for c in todas if c["serie"] == SERIE_COMERCIAL]
    todas = [c for c in todas if c["serie"] != SERIE_COMERCIAL]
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
    congelados = [p for p in anterior["posts"] if p["data"] < corte and p["conta"] not in TIKTOK_IDS]
    if not congelados and inicio < RITMO_DESDE:
        sys.exit("agenda.json sem os posts anteriores a 14/12: recupere-o do git antes de rodar")

    # comerciais em vídeo: um por dia de post no Instagram da marca (ao lado de um post da fila) e no TikTok
    com_ig = {conta: ordenar_comerciais([c for c in comerciais if conta_de(c["frente"]) == conta], ORDEM_COMERCIAIS)
              for conta in filas}
    com_tt = {t["id"]: ordenar_comerciais([c for c in comerciais if conta_de(c["frente"]) in t["contas"]], ORDEM_TIKTOK)
              for t in TIKTOKS}

    def fluxo(conta):
        """Posts da conta a partir de 14/12: comercial e post da fila alternados; acabou a fila, repete desde o início."""
        fila = filas[conta]
        feitos = {(p["pasta"], p["peca"]) for p in congelados
                  if p["conta"] == conta and not p.get("repeticao") and not p.get("fixa")}
        resto = [p for p in fila if (p["pasta"], p["peca"]) not in feitos]

        # a repetição continua de onde parou antes de 14/12, sem voltar ao primeiro post
        ja_repetidos = sum(1 for p in congelados if p["conta"] == conta and p.get("repeticao"))

        def cauda():
            for p in resto:
                yield p, False
            i = ja_repetidos
            while fila:
                p = fila[i % len(fila)]
                yield {**p, "peca": p["peca"] + " (repetição)", "repeticao": True}, True
                i += 1
        tail = cauda()
        for c in com_ig[conta]:
            yield post(c, PECA_IG, "video-vertical.mp4"), False
            yield next(tail, (None, True))
        yield from tail

    # primeiro passo: até quando cada conta tem post novo
    novos_ate = {}
    for conta in filas:
        ultimo = max((p["data"] for p in congelados if p["conta"] == conta and not p.get("repeticao") and not p.get("fixa")), default=None)
        for d, (p, rep) in zip(vagas(conta, RITMO_DESDE), fluxo(conta)):
            if p is None or rep:
                break
            ultimo = d.isoformat()
        novos_ate[conta] = ultimo
    tiktok = []
    for t in TIKTOKS:
        for d, c in zip(vagas(t["id"], RITMO_DESDE), com_tt[t["id"]]):
            tiktok.append({**post(c, PECA_TT, "video-vertical.mp4"), "data": d.isoformat(), "conta": t["id"]})
        novos_ate[t["id"]] = max((p["data"] for p in tiktok if p["conta"] == t["id"]), default=None)
    fim = max([d for d in novos_ate.values() if d] + [data_fixa(c["pasta"]) for c in fixas] + [anterior.get("fim", corte)])

    posts = list(congelados) + tiktok
    for conta in filas:
        for d, (p, rep) in zip(vagas(conta, RITMO_DESDE), fluxo(conta)):
            if d.isoformat() > fim:
                break
            if p is not None:
                posts.append({**p, "data": d.isoformat(), "conta": conta})
    # datas comemorativas: no dia fixo (domingo inclusive), além dos posts normais da conta
    for c in fixas:
        if data_fixa(c["pasta"]) >= corte:
            posts.append({**post(c, "Data comemorativa: post + story"), "data": data_fixa(c["pasta"]),
                          "conta": conta_de(c["frente"]), "fixa": True})

    # cada campanha: data da primeira postagem, conta e a orientação de quando postar
    nomes = {c["id"]: c["arroba"] for c in CONTAS + TIKTOKS}
    por_pasta = {}
    for p in sorted(posts, key=lambda p: p["data"]):
        if not p.get("repeticao") and not p.get("fixa"):
            por_pasta.setdefault(p["pasta"], []).append(p)
    for pasta, ps in por_pasta.items():
        arq = ENTREGAS / pasta / "info.json"
        if not arq.exists():
            continue
        info = json.loads(arq.read_text(encoding="utf-8"))
        ig = [p for p in ps if p["conta"] not in TIKTOK_IDS]
        conta = next(c for c in CONTAS if c["id"] == (ig or ps)[0]["conta"])
        if any(p["data"] >= corte for p in ps):
            quando = "; ".join(f"{date.fromisoformat(p['data']).strftime('%d/%m')} no {nomes[p['conta']]} ({p['peca'].lower()})" for p in ps)
            texto = f"Postar em {quando}. {RITMO_TEXTO}"
        else:
            quando = "; ".join(f"{date.fromisoformat(p['data']).strftime('%d/%m')} ({p['peca'].lower()})" for p in ps) if len(ps) > 1 \
                else date.fromisoformat(ps[0]["data"]).strftime("%d/%m")
            texto = f"Postar em {quando} no {conta['arroba']} (agenda de 30/10, a partir de 31/10: de 1 a 2 posts por dia em cada conta)."
        info["data"] = ps[0]["data"]
        info["conta"] = conta["arroba"]
        info["orientacoes"] = [texto] + [o for o in info.get("orientacoes", []) if not o.startswith("Postar em")]
        arq.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    contas = CONTAS + [{k: t[k] for k in ("id", "nome", "arroba", "cor", "frentes")} for t in TIKTOKS]
    agenda = {
        "inicio": inicio.isoformat(), "fim": fim, "por_dia": {**POR_DIA, **{t["id"]: 1 for t in TIKTOKS}},
        "ritmo": {
            "desde": corte,
            "dias": {c["id"]: sorted((DIAS_TIKTOK if c["id"] in TIKTOK_IDS else DIAS_INSTAGRAM)) for c in contas},
            "texto": {c["id"]: ("1 vídeo ter, qui e sáb" if c["id"] in TIKTOK_IDS else f"{POR_DIA_NOVO} posts seg, qua e sex")
                      for c in contas},
        },
        "contas": [{k: c[k] for k in ("id", "nome", "arroba", "cor", "frentes")} for c in contas],
        "futuras": FUTURAS,
        "novos_ate": {c: d for c, d in novos_ate.items() if d},
        "posts": sorted(posts, key=lambda p: (p["data"], p["conta"])),
    }
    AGENDA.write_text(json.dumps(agenda, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for conta, d in novos_ate.items():
        print(f"{conta}: conteúdo novo até {date.fromisoformat(d).strftime('%d/%m') if d else '-'}")
    print(f"comerciais: {len(comerciais)}; TikTok: " + ", ".join(f"{t['id']} {len(com_tt[t['id']])}" for t in TIKTOKS))
    print(f"agenda até {date.fromisoformat(fim).strftime('%d/%m/%Y')}")


if __name__ == "__main__":
    main()
