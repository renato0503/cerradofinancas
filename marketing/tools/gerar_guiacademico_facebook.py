"""Série de Facebook do Guia Acadêmico (pedido em 11/12/2026): 12 temas novos, só para o Facebook.

Cada tema sai em duas versões, em dias diferentes da agenda do Facebook:
- **post único** (facebook.png, 1080x1350): o gancho, o resumo e a chamada;
- **carrossel** (carrossel-01 a 06.png, 1080x1350): o caderno completo, como os da série do Instagram.

Toda peça traz o WhatsApp (67) 99351-5206 e o Instagram @guiacademico escritos na arte. A legenda do Facebook leva
o link inteiro do WhatsApp (o Facebook transforma em clique) e o link do Instagram.

Reaproveita a diagramação "Artigo" de tools/gerar_guiacademico.py; os cadernos continuam a numeração (nº 16 em diante).
As regras de conteúdo são as mesmas: sem preço, sem os números do site e a ética em toda peça.

Uso:
    python tools/gerar_guiacademico_facebook.py
    python tools/exportar.py conteudo/2026-12-facebook-guiacademico-*/facebook.html conteudo/2026-12-facebook-guiacademico-*/carrossel.html
"""
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_guiacademico as ga  # noqa: E402

RAIZ = ga.RAIZ
INSTA = "@guiacademico"
LINK_INSTA = "https://instagram.com/guiacademico"
PRIMEIRO = 16  # continua a numeração dos 15 cadernos da série do Instagram

TEMAS = [
    dict(slug="referencial-teorico", nome="Referencial teórico", rubrica="Revisão de literatura",
         gancho="Referencial teórico não é *resumo de livro*.",
         resumo="O referencial organiza os conceitos e os estudos que sustentam a sua pergunta. Quando vira uma sequência de resumos, um autor por parágrafo, a banca não enxerga o argumento.",
         chaves=["referencial teórico", "conceitos", "diálogo entre autores", "argumento"],
         t_lista="Sinais de um referencial *em fila*",
         lista=["Um autor por parágrafo, sem conversa entre eles", "Conceitos que nunca voltam na análise",
                "Citações longas no lugar da explicação", "Nenhuma ligação com a pergunta de pesquisa"],
         t_rev="Os autores *em diálogo*",
         rot=("Em fila", "Em diálogo"),
         antes="Segundo Autor A, a motivação é interna. Segundo Autor B, a motivação é externa.",
         depois="Autor A e Autor B divergem sobre a origem da motivação; esta pesquisa adota a visão de A porque mede fatores internos.",
         explica="O referencial toma posição e diz por que ela serve à sua pesquisa.",
         t_quadro="Como montar o referencial",
         quadro=[("Conceitos-chave", "Os que aparecem na pergunta"), ("Autores de base", "Os clássicos da área"),
                 ("Estudos recentes", "O que já se descobriu sobre o tema"), ("Lacuna", "O que ainda falta e a sua pesquisa responde")],
         ajuda=["Mapear os conceitos e os autores com você", "Montar o roteiro do capítulo", "Revisar a ligação com a análise"],
         cta="Autores que *conversam* com a sua pergunta.",
         tags="#ReferencialTeorico #RevisaoDeLiteratura #TCC"),
    dict(slug="citacoes", nome="Citação e paráfrase", rubrica="Escrita acadêmica",
         gancho="Citar bem *protege* o seu trabalho.",
         resumo="Toda ideia que não é sua precisa de fonte, mesmo quando você reescreve com as suas palavras. Citação direta, indireta e paráfrase têm regras próprias.",
         chaves=["citação direta", "citação indireta", "paráfrase", "NBR 10520"],
         t_lista="Deslizes *mais comuns*",
         lista=["Trocar sinônimos e achar que virou paráfrase", "Citação de segunda mão sem o “apud”",
                "Ideia de outro autor sem fonte nenhuma", "Citação direta sem a página"],
         t_rev="Da cópia à *paráfrase*",
         rot=("Troca de palavras", "Paráfrase com fonte"),
         antes="A educação é o processo mais importante para mudar a sociedade.",
         depois="Para Autor (ano)¹, mudanças sociais duradouras dependem, antes de tudo, do acesso à educação.",
         explica="A paráfrase reescreve a ideia com a sua estrutura e sempre indica de onde ela veio.",
         nota="Exemplo ilustrativo. Na citação direta, a NBR 10520 pede também a página.",
         t_quadro="Os três jeitos de citar",
         quadro=[("Direta curta", "Até 3 linhas, entre aspas, com página"), ("Direta longa", "Mais de 3 linhas, com recuo e letra menor"),
                 ("Indireta", "A ideia com as suas palavras, com a fonte"), ("Apud", "Quando você leu o autor citado por outro")],
         ajuda=["Revisar as citações do trabalho", "Ensinar a parafrasear com segurança", "Organizar as fontes num gerenciador"],
         cta="Ideia com fonte é *ideia protegida*.",
         tags="#Citacao #ABNT #EscritaAcademica #IntegridadeAcademica"),
    dict(slug="objetivos", nome="Objetivos da pesquisa", rubrica="Projeto",
         gancho="Objetivo de pesquisa começa com *um verbo*.",
         resumo="Objetivo geral e específicos dizem o que a pesquisa vai fazer, e cada um precisa caber num resultado. Verbos vagos como “estudar” ou “conhecer” não mostram o que será entregue.",
         chaves=["objetivo geral", "objetivos específicos", "verbos", "projeto"],
         t_lista="Objetivos que *não se cumprem*",
         lista=["Verbos vagos: estudar, conhecer, abordar", "Um específico maior que o geral",
                "Objetivos que são etapas burocráticas", "Nenhum objetivo ligado ao método"],
         t_rev="O verbo que *mostra a entrega*",
         rot=("Vago", "Verificável"),
         antes="Estudar a evasão no ensino superior.",
         depois="Identificar os fatores associados à evasão de calouros dos cursos noturnos de uma universidade pública.",
         explica="Com o verbo certo, dá para saber, no fim, se o objetivo foi cumprido.",
         t_quadro="Verbos por intenção",
         quadro=[("Descrever", "Caracterizar, mapear, identificar"), ("Comparar", "Diferenciar, contrastar"),
                 ("Explicar", "Analisar, verificar, avaliar"), ("Propor", "Desenvolver, elaborar")],
         ajuda=["Revisar objetivo geral e específicos", "Alinhar cada objetivo a um método", "Conferir a coerência com o título"],
         cta="Objetivo claro, *resultado à vista*.",
         tags="#ObjetivosDaPesquisa #ProjetoDePesquisa #Metodologia"),
    dict(slug="capitulo-de-metodo", nome="Capítulo de método", rubrica="Metodologia",
         gancho="O capítulo de método *responde perguntas*.",
         resumo="Que tipo de pesquisa é, com quem, onde, com qual instrumento e como os dados serão analisados. Se o leitor não consegue repetir o estudo, o método está incompleto.",
         chaves=["delineamento", "população", "instrumento", "análise"],
         t_lista="O que costuma *faltar*",
         lista=["A abordagem: qualitativa, quantitativa ou mista", "Como os participantes foram escolhidos",
                "O instrumento e como ele foi testado", "Como os dados foram analisados"],
         t_rev="O método *que se repete*",
         rot=("Versão 1", "Versão revisada"),
         antes="Foi feita uma pesquisa com professores da região.",
         depois="Pesquisa quantitativa, transversal, com 210 professores da rede estadual, por questionário validado, analisada por regressão¹.",
         explica="Abordagem, população, instrumento e análise: outra pessoa consegue refazer.",
         nota="Exemplo ilustrativo.",
         t_quadro="As perguntas do método",
         quadro=[("Que tipo?", "Abordagem e delineamento"), ("Com quem?", "População, amostra e critérios"),
                 ("Como coletar?", "Instrumento e procedimento"), ("Como analisar?", "Técnica e software"),
                 ("E a ética?", "Comitê e consentimento, quando há pessoas")],
         ajuda=["Escolher o delineamento com você", "Revisar o capítulo pergunta por pergunta", "Ajustar método e objetivos"],
         cta="Método que *qualquer um refaz*.",
         tags="#Metodologia #MetodoCientifico #Dissertacao"),
    dict(slug="artigo-cientifico", nome="Do TCC ao artigo", rubrica="Publicação",
         gancho="Do TCC ao *artigo publicado*.",
         resumo="O trabalho pronto pode virar artigo, mas não basta cortar páginas: é preciso escolher o periódico, seguir as normas dele e recontar a pesquisa no formato de artigo.",
         chaves=["artigo científico", "periódico", "submissão", "normas"],
         t_lista="Por que o artigo *volta*",
         lista=["Periódico fora do escopo da pesquisa", "Normas da revista ignoradas",
                "Texto de TCC só encurtado", "Resumo que não mostra o resultado"],
         t_rev="O mesmo estudo, *em formato de artigo*",
         rot=("TCC encurtado", "Artigo"),
         antes="Capítulo 1, capítulo 2 e capítulo 3, com 25 páginas de referencial.",
         depois="Introdução com a lacuna, método enxuto, resultados e discussão: no tamanho e nas normas do periódico.",
         explica="O artigo conta a pesquisa inteira, mas com foco no achado.",
         t_quadro="O caminho da submissão",
         quadro=[("Escolha", "Periódico com escopo e qualificação adequados"), ("Normas", "As instruções aos autores"),
                 ("Texto", "Estrutura de artigo, não de monografia"), ("Submissão", "Carta ao editor e documentos"),
                 ("Revisão", "Responder aos pareceristas")],
         ajuda=["Escolher o periódico com você", "Reestruturar o texto em formato de artigo", "Revisar normas e carta ao editor"],
         cta="A sua pesquisa *merece ser lida*.",
         tags="#ArtigoCientifico #Publicacao #Periodicos #PosGraduacao"),
    dict(slug="resumo", nome="Resumo e abstract", rubrica="Escrita acadêmica",
         gancho="O resumo é lido *antes de tudo*.",
         resumo="Banca, avaliador e leitor decidem pelo resumo se vão ler o resto. Ele precisa trazer objetivo, método, resultados e conclusão, sem citar autores nem prometer o que o trabalho não faz.",
         chaves=["resumo", "abstract", "NBR 6028", "palavras-chave"],
         t_lista="Resumos que *não contam nada*",
         lista=["Só a introdução do tema", "Sem os resultados", "Citações e siglas sem explicação", "Palavras-chave repetindo o título"],
         t_rev="O resumo *que informa*",
         rot=("Versão 1", "Versão revisada"),
         antes="Este trabalho aborda a importância da gestão financeira nas pequenas empresas.",
         depois="Este estudo analisou 40 pequenas empresas e verificou que o controle de fluxo de caixa reduziu o uso de crédito emergencial¹.",
         explica="Objetivo, método e resultado já aparecem na primeira leitura.",
         nota="Exemplo ilustrativo. A NBR 6028 orienta de 150 a 500 palavras em trabalhos acadêmicos.",
         t_quadro="O que vai no resumo",
         quadro=[("Objetivo", "O que a pesquisa buscou"), ("Método", "Como foi feita"),
                 ("Resultados", "O principal achado"), ("Conclusão", "O que isso significa"),
                 ("Palavras-chave", "Termos que ajudam a achar o trabalho")],
         ajuda=["Revisar resumo e abstract", "Escolher as palavras-chave", "Conferir a coerência com o trabalho"],
         cta="Um resumo que *faz ler o resto*.",
         tags="#Resumo #Abstract #ABNT #EscritaAcademica"),
    dict(slug="selecao-mestrado", nome="Projeto para o mestrado", rubrica="Seleção da pós",
         gancho="O projeto da seleção do *mestrado*.",
         resumo="Na seleção, o projeto mostra se você sabe pesquisar e se o tema conversa com a linha e com o orientador. Um bom tema não basta: a banca quer ver pergunta, método e viabilidade.",
         chaves=["seleção", "mestrado", "linha de pesquisa", "pré-projeto"],
         t_lista="O que *reprova* um pré-projeto",
         lista=["Tema fora da linha de pesquisa", "Pergunta ampla demais para dois anos",
                "Método genérico ou ausente", "Nenhuma referência recente da área"],
         t_rev="O tema que *cabe em dois anos*",
         rot=("Ideia ampla", "Pré-projeto"),
         antes="Quero pesquisar a saúde mental dos professores no Brasil.",
         depois="Fatores associados ao esgotamento de professores da rede estadual de um município, com escala validada e análise estatística.",
         explica="Recorte, método e viabilidade mostram que a pesquisa cabe no prazo.",
         t_quadro="Partes do pré-projeto",
         quadro=[("Tema e problema", "Com recorte"), ("Justificativa", "Por que importa e para quem"),
                 ("Objetivos", "Geral e específicos"), ("Método", "Como responder"), ("Aderência", "A linha e o orientador")],
         ajuda=["Lapidar o tema com você", "Revisar a aderência à linha", "Treinar a entrevista da seleção"],
         cta="Chegue à seleção *com um projeto de verdade*.",
         tags="#Mestrado #SelecaoMestrado #PreProjeto #PosGraduacao"),
    dict(slug="tabelas-e-graficos", nome="Tabelas e gráficos", rubrica="Apresentação de dados",
         gancho="Tabela boa se lê *sem o texto*.",
         resumo="Título, fonte, unidade e números alinhados: tabela e gráfico precisam se explicar sozinhos. Quando o leitor tem de procurar no texto o que a figura mostra, ela não cumpriu o papel.",
         chaves=["tabelas", "gráficos", "normas IBGE", "visualização"],
         t_lista="Erros que *confundem* o leitor",
         lista=["Tabela sem título ou sem fonte", "Gráfico de pizza com dez fatias",
                "Casas decimais diferentes na mesma coluna", "Cor como única diferença entre séries"],
         t_rev="O mesmo dado, *mais claro*",
         rot=("Versão 1", "Versão revisada"),
         antes="Gráfico de pizza com 9 categorias e uma legenda separada.",
         depois="Barras horizontais ordenadas da maior para a menor, com o valor escrito em cada barra.",
         explica="O leitor compara comprimentos com mais precisão do que ângulos.",
         t_quadro="Antes de inserir uma figura",
         quadro=[("Título", "O que, onde e quando"), ("Fonte", "De onde veio o dado"), ("Unidade", "%, R$, pessoas…"),
                 ("Padrão", "Mesmas casas decimais"), ("Tabela", "Normas de apresentação tabular do IBGE")],
         ajuda=["Escolher o gráfico certo para o dado", "Padronizar tabelas e figuras", "Ensinar a gerar no R, Python ou Excel"],
         cta="Dados que *se explicam sozinhos*.",
         tags="#VisualizacaoDeDados #Graficos #Tabelas #AnaliseDeDados"),
    dict(slug="fichamento", nome="Leitura e fichamento", rubrica="Organização",
         gancho="Ler 50 artigos *sem perder nenhum*.",
         resumo="Sem um sistema, a leitura vira uma pasta de PDFs e um monte de anotações soltas. Fichar e usar um gerenciador de referências economiza semanas na hora de escrever.",
         chaves=["fichamento", "Zotero", "Mendeley", "leitura"],
         t_lista="Onde a leitura *se perde*",
         lista=["PDFs com nomes como “artigo final 2”", "Anotações sem a página",
                "Referências digitadas à mão no fim", "Reler o artigo para achar uma ideia"],
         t_rev="Da pasta ao *sistema*",
         rot=("Sem sistema", "Com sistema"),
         antes="Uma pasta com 50 PDFs e um caderno de anotações.",
         depois="Zotero com os 50 artigos, etiquetas por tema e uma ficha com objetivo, método, achado e página.",
         explica="Na hora de escrever, a citação e a referência saem prontas.",
         t_quadro="O que vai na ficha",
         quadro=[("Referência", "Completa, direto do gerenciador"), ("Objetivo e método", "Do estudo lido"),
                 ("Achado", "O resultado principal"), ("Trecho", "Com a página"), ("Uso", "Onde entra no seu trabalho")],
         ajuda=["Configurar o Zotero com você", "Montar o modelo de ficha", "Ligar o gerenciador ao Word"],
         cta="Leitura organizada, *escrita mais rápida*.",
         tags="#Fichamento #Zotero #Mendeley #VidaAcademica"),
    dict(slug="hipoteses", nome="Hipóteses", rubrica="Desenho da pesquisa",
         gancho="Hipótese é uma *resposta testável*.",
         resumo="A hipótese antecipa uma resposta para a pergunta de pesquisa e precisa poder ser confirmada ou refutada pelos dados. Opinião e certeza não são hipóteses.",
         chaves=["hipótese", "H0 e H1", "variáveis", "teste"],
         t_lista="Hipóteses que *não se testam*",
         lista=["Uma opinião: “a gestão é ruim”", "Uma certeza: “vai comprovar que…”",
                "Variáveis que não serão medidas", "Hipótese em pesquisa que não pede uma"],
         t_rev="A opinião que *vira teste*",
         rot=("Opinião", "Hipótese"),
         antes="O home office é melhor para os funcionários.",
         depois="H1: funcionários em home office relatam menos intenção de deixar a empresa do que os presenciais.",
         explica="Com as variáveis definidas, os dados podem confirmar ou não.",
         t_quadro="Elementos da hipótese",
         quadro=[("Variáveis", "O que será medido"), ("Relação", "Maior, menor, associado a…"),
                 ("H0 e H1", "Nula e alternativa"), ("Teste", "Como os dados vão responder"),
                 ("Quando usar", "Pesquisas explicativas e quantitativas")],
         ajuda=["Formular as hipóteses com você", "Ligar cada hipótese a um teste", "Interpretar os resultados"],
         cta="Hipótese clara, *teste possível*.",
         tags="#Hipotese #Estatistica #Metodologia #PesquisaQuantitativa"),
    dict(slug="conclusao", nome="Conclusão", rubrica="Escrita acadêmica",
         gancho="Conclusão não é *resumo dos capítulos*.",
         resumo="A conclusão responde à pergunta de pesquisa, retoma os objetivos, reconhece os limites e aponta caminhos. Repetir o que cada capítulo disse não fecha o trabalho.",
         chaves=["conclusão", "objetivos", "limitações", "estudos futuros"],
         t_lista="Conclusões que *não concluem*",
         lista=["Um resumo de cada capítulo", "Nenhuma resposta à pergunta de pesquisa",
                "Ideias novas que não foram analisadas", "Limitações escondidas"],
         t_rev="A conclusão *que responde*",
         rot=("Versão 1", "Versão revisada"),
         antes="No capítulo 2 vimos os conceitos; no capítulo 3, o método; no capítulo 4, os resultados.",
         depois="A pergunta foi respondida: o controle de caixa reduziu o crédito emergencial, com o limite de uma amostra regional¹.",
         explica="Resposta, contribuição e limites: a banca sabe o que a pesquisa entregou.",
         nota="Exemplo ilustrativo.",
         t_quadro="O roteiro da conclusão",
         quadro=[("Resposta", "À pergunta de pesquisa"), ("Objetivos", "Cumpridos, um a um"),
                 ("Contribuição", "O que muda com o estudo"), ("Limitações", "O que ficou de fora"),
                 ("Estudos futuros", "O próximo passo")],
         ajuda=["Revisar a conclusão com você", "Conferir a ligação com os objetivos", "Preparar as limitações para a banca"],
         cta="Feche o trabalho *respondendo à pergunta*.",
         tags="#Conclusao #TCC #Dissertacao #EscritaAcademica"),
    dict(slug="orientador", nome="Reunião com o orientador", rubrica="Rotina da pesquisa",
         gancho="Reunião com o orientador *rende mais* com pauta.",
         resumo="O tempo do orientador é curto. Chegar com o que avançou, as dúvidas por escrito e uma proposta de próximo passo transforma a reunião numa decisão, não numa conversa solta.",
         chaves=["orientador", "reunião", "pauta", "rotina"],
         t_lista="O que *trava* a orientação",
         lista=["Mandar o arquivo inteiro sem dizer o que mudou", "Chegar sem nenhuma dúvida concreta",
                "Não anotar o que foi combinado", "Sumir por semanas e voltar com tudo"],
         t_rev="A mensagem *que ajuda*",
         rot=("Vaga", "Com pauta"),
         antes="Professor, segue o meu trabalho. O que acha?",
         depois="Professor, revisei o método (págs. 20 a 24). Duas dúvidas: o tamanho da amostra e o teste. Proponho seguir com regressão.",
         explica="Com o que mudou, as dúvidas e uma proposta, o orientador responde rápido.",
         t_quadro="A pauta de uma reunião",
         quadro=[("Avanço", "O que foi feito desde a última"), ("Dúvidas", "Por escrito e específicas"),
                 ("Proposta", "O que você pretende fazer"), ("Combinados", "Anotados e enviados depois")],
         ajuda=["Preparar as dúvidas técnicas antes da reunião", "Revisar o trecho que vai ser discutido", "Organizar o cronograma combinado"],
         cta="Orientação que *vira avanço*.",
         tags="#Orientador #VidaAcademica #Mestrado #TCC"),
]


def contatos_html(tamanho=34):
    return (f'<span class="contato principal" style="font-size: {tamanho}px">WhatsApp {ga.WHATS}</span>\n'
            f'      <span class="contato" style="font-size: {tamanho - 2}px">Instagram {INSTA}</span>')


def carrossel(t, n, entrega):
    html = ga.carrossel(t, n, entrega)
    antigo = f"""      <span class="contato principal">Agendar diagnóstico</span>
      <span class="contato">{ga.SITE}</span>
      <span class="contato">WhatsApp {ga.WHATS}</span>"""
    novo = f"""      <span class="contato principal">WhatsApp {ga.WHATS}</span>
      <span class="contato">Instagram {INSTA}</span>
      <span class="contato">{ga.SITE}</span>"""
    assert antigo in html
    html = html.replace(antigo, novo)
    # no rodapé dos slides internos, o Instagram no lugar do número da página
    html = html.replace('<span>p. <span data-pagina></span></span>', f'<span>{INSTA}</span>')
    return html.replace("Carrossel: Guia Acadêmico", "Carrossel (Facebook): Guia Acadêmico")


def facebook(t, n, entrega):
    g = len(ga.plano(t["gancho"]))
    tamanho = 104 if g <= 30 else 92 if g <= 40 else 80 if g <= 50 else 70
    return ga.CAB.format(entrega=entrega, formato="1080x1350",
                         titulo=f"Facebook: Guia Acadêmico, {escape(t['nome'])}") + f"""  <section class="slide fb">
{ga.cabeca(n)}
    <p class="rubrica">§ {n} · {escape(t['rubrica'])}</p>
    <h1 class="mega" style="font-size: {tamanho}px">{ga.destacar(t['gancho'])}</h1>
    <div class="resumo"><span class="lbl">Resumo</span><p style="font-size: 36px">{escape(t['resumo'])}</p></div>
    <div class="fb-cta">
      <span class="selo">Diagnóstico da pesquisa</span>
      {contatos_html()}
    </div>
    <p class="etica">{ga.ETICA}</p>
    <div class="rodape">
      <span class="marca"><img src="{ga.ICONE}" alt=""> Guia Acadêmico <small>Seu mentor</small></span>
      <span>{ga.SITE}</span>
    </div>
  </section>
""" + ga.FIM


def legenda(t):
    lista = "\n".join(f"• {x}" for x in t["lista"])
    return f"""{ga.plano(t['gancho'])}

{t['resumo']}

{ga.plano(t['t_lista'])}:
{lista}

Não executamos trabalhos por terceiros: atuamos em orientação metodológica, capacitação técnica, análise de dados e revisão. O autor da pesquisa é você.

{ga.plano(t['cta'])}
📲 Agende o diagnóstico pelo WhatsApp {ga.WHATS}: {ga.LINK_WHATS}
📷 Siga no Instagram {INSTA}: {LINK_INSTA}
🌐 https://{ga.SITE}

{t['tags']} {ga.TAGS_BASE}
"""


def main():
    for i, t in enumerate(TEMAS):
        n = PRIMEIRO + i
        entrega = f"2026-12-facebook-guiacademico-{t['slug']}"
        fonte, ent = RAIZ / "conteudo" / entrega, RAIZ / "entregas" / entrega
        fonte.mkdir(parents=True, exist_ok=True)
        ent.mkdir(parents=True, exist_ok=True)
        (fonte / "facebook.html").write_text(facebook(t, n, entrega), encoding="utf-8")
        (fonte / "carrossel.html").write_text(carrossel(t, n, entrega), encoding="utf-8")
        (ent / "legenda-facebook.txt").write_text(legenda(t), encoding="utf-8")
        arq = ent / "info.json"
        antigo = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
        info = {
            "titulo": f"Guia Acadêmico · {t['nome']} (Facebook)",
            "data": antigo.get("data", f"2026-12-{14 + i:02d}"),
            "descricao": f"Série de Facebook do Guia Acadêmico (caderno {n}), na identidade \"Artigo\": a mesma ideia em post único e em carrossel, em dias diferentes.",
            "orientacoes": [o for o in antigo.get("orientacoes", []) if o.startswith("Postar em")] + [
                "Só no Facebook do Guia Acadêmico. Post único: facebook.png. Carrossel: carrossel-01 a 06, na ordem, como álbum de fotos.",
                f"A arte já traz o WhatsApp {ga.WHATS} e o Instagram {INSTA}; a legenda leva o link do WhatsApp, que vira clique no Facebook.",
                "Use a mesma legenda nas duas versões. Nada de preço nem dos números do site nas respostas aos comentários.",
            ],
            "conta": "Facebook Guia Acadêmico",
        }
        arq.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{n}. {entrega}")


if __name__ == "__main__":
    main()
