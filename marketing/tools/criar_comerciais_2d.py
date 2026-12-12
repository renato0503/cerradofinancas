"""Cria em entregas/ a campanha de cada comercial em cartoon 2D (gravacaoes-.../finalizados_2d).

Cada pasta `2026-12-comercial-<marca>-<id>-<tema>-2d` recebe o vídeo, a capa 9:16, a legenda .srt e os textos de
Reel e TikTok. Não há carrossel próprio: no dia do vídeo, a agenda põe ao lado um carrossel estático da marca.
A ordem de saída fica em ORDEM_VIDEOS, no agendar.py.

Uso:
    python tools/criar_comerciais_2d.py <pasta finalizados_2d> <pasta com os .mp4 comprimidos>
Compressão usada (metade do peso, SSIM 0,996):
    ffmpeg -i X.mp4 -c:v libx264 -preset slow -crf 26 -tune animation -pix_fmt yuv420p -c:a copy -movflags +faststart Y.mp4
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ENTREGAS = Path(__file__).resolve().parent.parent / "entregas"
ZAP = "WhatsApp (67) 99351-5206"
CTA = {
    "contabil": f"Converse com a Cerrado Contabilidade no {ZAP} · cerradofinancas.com.br/contabilidade\nRenato Rosa · CRC-MT 021719/O-5",
    "tech": f"Converse com a Cerrado Tech no {ZAP} · cerradofinancas.com.br/tech",
    "tabellia": f"Fale com a Tabellia no {ZAP} · tabellia.com.br",
    "cerraai": f"Peça uma demonstração local no {ZAP} · cerradofinancas.com.br/cerraai",
    "cerraclass": f"Turmas presenciais em Cuiabá (até 10 alunos · prática no notebook).\nConsulte a próxima turma: {ZAP} · cerraclass.com.br",
}
# id: (marca, título, gancho do Reel, texto, frase do TikTok, hashtags)
PECAS = {
    "C6": ("contabil", "Trocar de contador sem virar mudança de casa",
           "Trocar de contador parece mudança de casa: empresa encaixotada, folha na cabeça e o imposto correndo atrás. 📦",
           "Na Cerrado Contabilidade, a migração é digital e tem um responsável acompanhando cada etapa. Primeiro marcamos os prazos críticos (folha, guias e obrigações). Depois conferimos o que você já tem e montamos a lista do que pedir ao escritório anterior. A operação continua rodando.",
           "Trocar de contador não precisa virar mudança de casa. 📦",
           "#CerradoContabilidade #TrocaDeContador #Contabilidade #GestaoFinanceira #Empreendedorismo #Cuiaba"),
    "C7": ("contabil", "O boleto foi para a gaveta",
           "O dinheiro sai do banco, o boleto vai para a gaveta e o lançamento fica para a semana que vem, junto com os outros cinquenta. 🗄️",
           "Assim a empresa anda olhando só pelo retrovisor. No BPO financeiro e controladoria da Cerrado Contabilidade, cada pagamento é localizado no banco, conferido em data e valor e classificado na categoria certa. Você recebe o resultado do mês e o fluxo de caixa prontos para decidir.",
           "O boleto foi para a gaveta, e o furo de caixa apareceu no fim do mês. 🗄️",
           "#CerradoContabilidade #BPOFinanceiro #Controladoria #FluxoDeCaixa #GestaoFinanceira #Cuiaba"),
    "C9": ("contabil", "A venda fatiada igual pizza",
           "Você vende mil reais no cartão, e o dinheiro chega ao caixa já fatiado, igual pizza em festa de família. 🍕",
           "Quando o split payment se aplica, a parcela de IBS e CBS sai direto para o recolhimento, a operadora tira a taxa e o restante cai na conta. Sem conciliar nota, repasse e taxa, ninguém explica a diferença. A implantação é gradual: traga uma venda de exemplo e mapeie com a gente como ela chega no extrato.",
           "Vendeu mil, e caiu menos na conta. A pizza veio fatiada. 🍕",
           "#CerradoContabilidade #SplitPayment #ReformaTributaria #IBS #CBS #FluxoDeCaixa"),
    "T3": ("tech", "A proposta esfriou",
           "A proposta saiu, o retorno ficou para depois, e o cliente esperou até esfriar. 🧊",
           "O CRM da Cerrado Tech organiza o histórico e mostra quem precisa retornar, quando e com qual informação. O vendedor abre a fila, encontra a proposta, confere o combinado e faz o próximo contato.",
           "A proposta esfriou porque ninguém retornou na hora certa. 🧊",
           "#CerradoTech #CRM #Vendas #SoftwareSobMedida #TransformacaoDigital"),
    "T5": ("tech", "Uma caneca, dois clientes",
           "Vendeu a última caneca no balcão. Só que o site não ficou sabendo, e vendeu a mesma caneca de novo. ☕",
           "A caneca não tem culpa: o problema é a loja, o site e o marketplace, cada um falando sozinho. Na Cerrado Tech, integramos todos os canais ao mesmo estoque, em tempo real. Vendeu no caixa, o sistema dá baixa e o site atualiza. Até devolução e cancelamento entram na conta.",
           "Dois clientes, uma caneca só. ☕",
           "#CerradoTech #Ecommerce #Marketplace #ControleDeEstoque #TransformacaoDigital"),
    "T6": ("tech", "A aprovação perdida no grupo de mensagens",
           "O auditor pede uma aprovação antiga, e a equipe mergulha no grupo de mensagens, rolando print, figurinha e bom dia com florzinha. 🌼",
           "Na Cerrado Tech, a trilha de auditoria fica dentro do próprio sistema da sua operação. Cada pedido grava quem pediu, quem aprovou, a hora e o documento anexado. Para conferir uma decisão antiga, é só abrir o histórico.",
           "A aprovação estava no grupo, entre a figurinha e o bom dia. 🌼",
           "#CerradoTech #Compliance #TrilhaDeAuditoria #SoftwareSobMedida #TransformacaoDigital"),
    "T7": ("tech", "Três planilhas, três números",
           "Reunião de diretoria: três planilhas na mesa, três números diferentes, e cada um jurando que a sua é a certa. 📊",
           "Na Cerrado Tech, construímos painéis de BI sob medida, com os indicadores da gestão numa única tela. Você abre o resultado, compara com a meta e filtra por unidade. Cada número mostra a fonte oficial e a hora da última atualização.",
           "Três planilhas, três números, e ninguém decide nada. 📊",
           "#CerradoTech #Dashboards #BI #SoftwareSobMedida #GestaoEmpresarial"),
    "TB1": ("tabellia", "O balcão volta a respirar",
            "Balcão cheio, telefone tocando, e o escrevente digitando pela terceira vez o mesmo nome. A certidão do livro antigo? Sumiu igual meia na máquina de lavar. 🧦",
            "A Tabellia nasceu dentro da Cerrado Tech para unir software e consultoria na rotina dos cartórios: formulário digital, dúvidas de prazo respondidas com as regras da serventia e busca no acervo, com implantação, treinamento e suporte.",
            "A certidão sumiu igual meia na máquina de lavar. 🧦",
            "#Tabellia #Cartorios #Serventias #CartorioDigital #Digitalizacao"),
    "TB2": ("tabellia", "CartorioForms: chega de digitar de novo",
            "O cliente já preencheu o pedido, e mesmo assim o escrevente digita tudo de novo, igual copiar a lição do quadro. ✏️",
            "O CartorioForms da Tabellia organiza essa entrada com formulários digitais sob medida para cada tipo de ato. O cliente preenche no celular, anexa os documentos, e o pedido chega no mesmo protocolo. Faltou documento, o sistema mostra.",
            "Digitar de novo o que o cliente já preencheu? Aqui não. ✏️",
            "#Tabellia #CartorioForms #Cartorios #Serventias #CartorioDigital"),
    "CA3": ("cerraai", "Dados do cliente de brinde no chamado",
            "Chega um chamado e, na pressa, alguém encaminha tudo, com nome, e-mail e telefone do cliente de brinde. 🎁",
            "Na Cerra.AI, a anonimização roda na sua máquina: os dados pessoais viram etiquetas neutras e o problema técnico continua lá. Depois vem a revisão humana, com original e cópia lado a lado. O suporte recebe só a cópia limpa.",
            "Foi o relatório, e os dados do cliente foram de brinde. 🎁",
            "#CerraAI #LGPD #Anonimizacao #PrivacidadeDeDados #IAOffline"),
    "CC1": ("cerraclass", "IA na Gestão: a reunião que marcou outra reunião",
            "A reunião durou duas horas, todo mundo concordou com tudo, e a única decisão foi marcar outra reunião. 🧯",
            "No curso IA na Gestão da CerraClass, a conversa vira plano de ação, com tarefa, responsável e prazo. Você aprende a pedir direito para a IA, compara prioridades, revisa o resultado e leva modelo de relatório e mais de 30 comandos de gestão. É um sábado inteiro.",
            "A única decisão da reunião foi marcar outra reunião. 🧯",
            "#CerraClass #IAnaGestao #Lideranca #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC2": ("cerraclass", "Excel com IA: o fantasma da planilha",
            "Você apaga uma coluna inocente, e o total das vendas some, deixando um erro com cara de assombração. 👻",
            "No curso Excel com IA da CerraClass, você pede a fórmula em português e confere de onde saiu cada número. Depois limpa a base, monta tabela dinâmica e gráficos, e leva um painel de vendas pronto para reutilizar. É um sábado inteiro.",
            "O total sumiu, e a planilha ficou mal-assombrada. 👻",
            "#CerraClass #ExcelComIA #Excel #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC3": ("cerraclass", "Consultoria Contábil com IA: a DRE que virou leque",
            "O contador caprichou na DRE, e o cliente usou o relatório para se abanar no calor de Cuiabá. 🪭",
            "Na Consultoria Contábil com IA da CerraClass, você aprende a transformar demonstrativo em conversa que o dono entende. A IA ajuda nos indicadores e na primeira explicação, você confere tudo, e leva modelo de relatório e proposta de consultoria. É um sábado inteiro.",
            "A DRE virou leque no calor de Cuiabá. 🪭",
            "#CerraClass #ConsultoriaContabil #Contabilidade #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC4": ("cerraclass", "Consultoria Financeira com IA: a bola de cristal do caixa",
            "Muito consultor ainda prevê o caixa do cliente olhando o extrato, como quem lê a sorte numa bola de cristal. 🔮",
            "Na Consultoria Financeira com IA da CerraClass, você aprende a montar o caixa projetado e a simular cenários otimista, base e crítico. A IA acelera a organização dos números, e você confere cada premissa e explica tudo em linguagem de gente. É um sábado inteiro.",
            "Prever o caixa pelo extrato é ler bola de cristal. 🔮",
            "#CerraClass #ConsultoriaFinanceira #FluxoDeCaixa #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC5": ("cerraclass", "Análise de Dados: os trigêmeos da planilha",
            "A planilha tem dez mil linhas, e o cliente João aparece três vezes: com til, sem til e em letra maiúscula, gritando. 📢",
            "Na Introdução à Análise de Dados da CerraClass, você começa pela pergunta, limpa a base e só depois desenha o gráfico. A IA acelera a exploração, você confere a conclusão, e leva a base documentada e um painel pronto para apresentar. É um sábado inteiro.",
            "João, Joao e JOÃO: a empresa comemorou a venda dos trigêmeos. 📢",
            "#CerraClass #AnaliseDeDados #Dados #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC6": ("cerraclass", "Processos com IA: o Seu Osvaldo está de férias",
            "O pedido do cliente parou, e só uma pessoa sabe em qual etapa: o Seu Osvaldo, que está de férias, de boia, na praia. 🏖️",
            "No curso de Processos com IA da CerraClass, você desenha o fluxo em BPMN, com raias, etapas e um responsável em cada ponto. Acha o gargalo, monta a versão melhorada, a IA ajuda a escrever o procedimento e a equipe revisa. É um sábado inteiro.",
            "O processo da empresa mora na cabeça do Seu Osvaldo, e ele está de férias. 🏖️",
            "#CerraClass #BPMN #Processos #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC7": ("cerraclass", "Automação com IA: o dedo musculoso",
            "Abre o formulário, copia, cola na planilha, manda o e-mail. De tanto copiar e colar, o dedo já ficou musculoso. 💪",
            "Na Introdução à Automação com IA da CerraClass, você liga o formulário, a planilha e o e-mail, sem programar. Aprende gatilho, filtro e ação, coloca a IA para classificar os pedidos e sai com três automações funcionando na sua conta. É um sábado inteiro.",
            "De tanto copiar e colar, o dedo ficou musculoso. 💪",
            "#CerraClass #Automacao #Produtividade #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC8": ("cerraclass", "Ciência de Dados: o modelo que decorou o gabarito",
            "O modelo tirou dez na prova, e todo mundo aplaudiu, até descobrir que ele tinha decorado o gabarito. 🍦",
            "Na Ciência de Dados Aplicada da CerraClass, você aprende Python desde o início, separa treino e teste e mede o erro de verdade. A IA apoia no código, você avalia o resultado, e leva um projeto completo para o portfólio. É uma imersão em quatro encontros.",
            "O modelo tirou dez porque decorou o gabarito. 🍦",
            "#CerraClass #CienciaDeDados #Python #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC9": ("cerraclass", "IA na Farma: três horas de espera, trinta segundos com o médico",
            "Três horas de espera para trinta segundos com o médico. O propagandista já chama a samambaia pelo nome. 🪴",
            "Na imersão IA na Farma da CerraClass, você treina com um médico virtual, do apressado ao analítico, antes da visita de verdade. A IA também organiza os estudos e rascunha o comentário da visita. Você revisa, e leva aplicativos de campo criados sem programar. São quatro encontros.",
            "Três horas de espera, trinta segundos com o médico. 🪴",
            "#CerraClass #PropagandistaFarmaceutico #IndustriaFarmaceutica #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC10": ("cerraclass", "BI e Dashboards com IA: a cabine de avião",
             "O painel tem quarenta gráficos, doze cores e três pizzas, e parece cabine de avião decorada para o Natal. ✈️",
             "Na imersão BI e Dashboards com IA da CerraClass, você trata os dados, monta o modelo e só então desenha a tela. A IA ajuda a escrever as medidas, você confere o número, e leva um painel completo, publicado no Power BI. São quatro encontros.",
             "Quarenta gráficos, e a diretoria só queria o total do mês. ✈️",
             "#CerraClass #PowerBI #Dashboards #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC11": ("cerraclass", "Prototipação de Apps com IA: a ideia no guardanapo",
             "A ideia do aplicativo nasceu num guardanapo de pastelaria, há três anos, e continua lá, com mancha de molho. 🥟",
             "Na imersão Prototipação de Apps com IA da CerraClass, você escolhe um problema, corta o excesso e desenha o caminho principal. A IA ajuda a construir as telas, gente de verdade testa, você ajusta, e leva um protótipo funcional publicado na internet. São quatro encontros.",
             "A ideia do app está num guardanapo há três anos. 🥟",
             "#CerraClass #Prototipacao #Aplicativos #CursosCuiaba #IAnaPratica #Capacitacao"),
    "CC12": ("cerraclass", "Vídeos com IA na Prática: a tomada trinta e sete",
             "Na tomada trinta e sete, finalmente saiu perfeito, e o cachorro do vizinho resolveu fazer participação especial. 🐶",
             "Em Vídeos com IA na Prática, da CerraClass, você cria roteiro, apresentador virtual e cenas realistas com apoio da IA. Aprende também a gravar bem com o celular, faz o corte final e sai com vídeos prontos, sem estúdio e sem programar. É um sábado inteiro.",
             "Tomada 37, perfeita, até o cachorro do vizinho entrar em cena. 🐶",
             "#CerraClass #VideosComIA #CriacaoDeVideos #CursosCuiaba #IAnaPratica #Capacitacao"),
}


def main(origem: Path, videos: Path):
    for id_, (marca, titulo, gancho, texto, tiktok, tags) in PECAS.items():
        mp4 = next(videos.glob(f"{id_}-*-cartoon.mp4"))
        tema = mp4.stem.removeprefix(id_ + "-").removesuffix("-cartoon")
        pasta = ENTREGAS / f"2026-12-comercial-{marca}-{id_.lower()}-{tema}-2d"
        pasta.mkdir(exist_ok=True)
        shutil.copyfile(mp4, pasta / "video-vertical.mp4")
        shutil.copyfile(origem / f"{mp4.stem}.srt", pasta / "legenda-video.srt")
        shutil.copyfile(origem / "capas" / f"{id_}-capa-9x16.png", pasta / "capa-9x16.png")
        (pasta / "legenda-reel.txt").write_text(f"{gancho}\n\n{texto}\n\n{CTA[marca]}\n\n{tags}\n", encoding="utf-8", newline="\n")
        curtas = " ".join(tags.split()[:5])
        (pasta / "legenda-tiktok.txt").write_text(f"{tiktok}\n\n{ZAP}\n\n{curtas}\n", encoding="utf-8", newline="\n")
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                                   capture_output=True, text=True, check=True).stdout)
        info = {
            "id": f"{id_}-2D", "formato": "2D", "titulo": titulo, "data": "2026-12-14",
            "descricao": f"Comercial {id_} em cartoon 2D, vertical 9:16 ({dur:.0f} s), com locução e legenda no vídeo. Sai como Reel, story e TikTok.",
            "orientacoes": [
                "O mesmo vídeo sai como Reel e como story no Instagram da marca e, no mesmo dia, no TikTok.",
                "Use a capa-9x16.png como capa do Reel e do TikTok.",
                "O arquivo legenda-video.srt é opcional (o texto já aparece no vídeo).",
            ],
        }
        (pasta / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(pasta.name, f"{dur:.1f}s", round(mp4.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
