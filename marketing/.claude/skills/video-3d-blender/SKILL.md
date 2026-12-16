---
name: video-3d-blender
description: Padrão oficial de vídeo 3D do estúdio Cerrado desde 12/12/2026 (T7, aprovado pelo Renato como "excelente") — uma cena única e realista em Blender/Cycles na GPU, contada em planos, com títulos, legenda e cartão final em HyperFrames, sempre de 33 a 44 segundos. Use em todo pedido de "vídeo 3D", "Reel 3D", "comercial 3D", "refazer em 3D" ou "no padrão do T7".
---

# Vídeo 3D padrão (Blender + HyperFrames)

Referência aprovada: `marketing/gravacaoes-comerciais-tech-contabilidade/finalizado/T7-dashboards-reel3d.mp4`.
Todo vídeo 3D novo parte daqui. Three.js fica para 3D dentro de página web.

## Regras fixas

1. **Duração de 33 a 44 segundos**, contando o cartão final. Cada segundo de 3D custa uns 3 minutos de render. Se a
   locução não couber, encurte o roteiro antes de modelar; nunca acelere a voz para caber.
2. **Uma cena só, realista, do começo ao fim.** Um lugar de verdade com objetos de verdade. Nada de objetos soltos em
   pedestal, formas abstratas ou um cenário diferente a cada frase.
3. **Os objetos contam a história.** O que aparece no começo muda e causa o final (no T7: planilhas → células voam →
   painel → notebooks fecham → assinatura). Se dá para tirar um objeto e nada muda, tire.
4. **Um momento herói**, perto de 1/4 a 1/3 do vídeo, que a pessoa lembra depois.
5. **A luz marca o tempo**: no T7, tarde → noite → painel iluminando a sala → manhã. A câmera nunca para.
6. **Texto na tela 3D sempre inteiro e legível** no quadro em que é citado. Títulos em cima, legenda embaixo, e nada
   importante atrás deles.
7. **Números de exemplo** levam "Dados ilustrativos" e precisam fechar entre si. Nada inventado sobre a marca.
8. **Marca:** cores da frente; no cartão final, só a folinha oficial (`img/folinha-hero.png`) ou o logo oficial da
   outra marca, grande, sem fundo e sem remodelar.
9. **Render só na GPU NVIDIA** (o kit para se não achar OptiX; na CPU o notebook trava) e uma fila por vez.
10. Tudo grátis e local. Materiais CC0 do Poly Haven em `D:/cache/biblioteca-3d/polyhaven`.

## Passo a passo

1. **Roteiro e voz** primeiro (skills `video-roteiro` e `video-audio`). A locução gera `edicao/show-3d/meta.json`, com
   o tempo de cada palavra; todos os tempos da cena saem dela.
2. **Storyboard** de 7 a 10 planos, de 2 a 7 s cada, com a ação de cada um presa a uma palavra da locução.
3. **Criar o projeto:** `python -X utf8 marketing/.claude/skills/video-3d-blender/scripts/novo.py <pasta do vídeo>`.
   Copia o T7 funcionando para `edicao/blender/`, confere a duração e estima o render.
4. **Reescrever a cena.** Reaproveite `kit3d.py`, a sala, a luz por horário e a estrutura; troque objetos, ações,
   câmera e telas. Não entregue o T7 com outro texto: cada vídeo tem a sua cena.
5. **Telas:** desenhe em `telas.html` e rode `python -X utf8 telas.py`.
6. **Stills antes do render:** `bash stills.sh "A:6,70 D:310,440" 48 40` e abra a prancha em
   `D:/cache/<id>-blender/prancha.jpg`. Confira todos os planos (começo, meio e fim) e corrija até ficar bom; cada
   rodada leva cerca de 1 minuto.
7. **Render** em segundo plano: `bash render.sh`. Deixe também `bash terminar.sh` em segundo plano: ele espera os
   quadros e monta o vídeo sozinho, mesmo se os tokens acabarem. Avise a previsão (uns 6 s por quadro).
8. **Final:** `python -X utf8 finalizar.py` monta para conferir; com `--render` entrega MP4, `.srt` e capa em
   `finalizado/`, guardando a versão anterior em `_anteriores/`.
9. **QA** (skill `video-qa`): −14 LUFS, pico até −1,5 dBTP, nenhum trecho parado, prancha do vídeo final.

## Ajustes que já resolveram problemas

| Problema | Solução (já no modelo) |
|---|---|
| Interface lavada, cinza | gama 1.4 na textura da tela (`GAMA`), emissão 1,35 a 1,6 |
| Barra ou objeto some contra a tela branca | material fosco (rugosidade 0,6, sem verniz) e câmera de lado |
| Manchas no teto em cena escura | céu cortado após rebote difuso e `sample_clamp_indirect` 1,2 |
| Cena noturna preta demais | subir as luzes de fundo e de preenchimento, não a exposição |
| Madeira cinza na luz da manhã | luz da janela levemente quente e saturação 2,0 na textura |
| Título sobre tela branca | véu azul extra (`#veu2`) só naquele trecho |
| Corte com borrão de movimento | cada plano é montado e renderizado separado |
| 128 amostras demoram demais | 72 bastam com o denoiser; não vi diferença em movimento |
| Capa com objeto no meio do movimento | capa no começo, com o título e sem legenda (`-ss 0.3`) |

## Arquivos do modelo

- `kit3d.py`: materiais, geometria, luz, céu e render. Melhorias gerais entram aqui, na skill.
- `cena.py`: a sala do T7 e seus 9 planos (`PLANOS` traz os quadros de cada um; `camera(t)` e `luz_t(t)` mandam no resto).
- `telas.html` e `telas.py`: telas animadas. `finalizar.py`: títulos, legenda, som e cartão. `planos.py`: lê `PLANOS`.
- Ferramenta: Blender 5.0 em `C:/Program Files/Blender Foundation/Blender 5.0/blender.exe`.

## Aprendizados de 12/12/2026

- **Objeto que se move e para de vez escurece** (dados persistentes + desfoque de movimento). Em `animar()`, somar `4e-5*(f % 2)` ao eixo X de `location`/`rotation_euler`: nunca deixa o objeto 100% parado.
- **Trilha:** `the-complex` aprovada no CA4; `move-forward` reprovada na Contabilidade (AC1).
- **Apresentador gravado dentro do 3D:** recorte com Robust Video Matting (`D:/cache/rvm/rvm.torchscript`), plano com alfa atrás de uma moldura da cena que esconde onde a câmera cortou os braços. Modelos: C1 (guichê) e C10 (calendários) em `contabilidade/*/edicao/blender`, com `preparar.py` (voz, palavras e recorte) e `ajuste.py` (posição da cabeça). Títulos só nos closes; com o rosto em cena, legenda no peito.
- **Identidade 3D única por frente (regra de 16/12):** NUNCA reaproveitar o mesmo cenário, mesa ou layout 3D de uma frente em outra. Cada marca tem alma, arquitetura, objetos 3D e linguagem comercial próprios: **Tabellia** (cartório com janela, livros de protocolo, carimbo e arquivos), **Cerrado Contabilidade** (mecanismos físicos próprios por tema: balança, fachada, mesa de luz, estante de estoque, bobinas), **Cerrado Tech** (hubs, trilhos, torres de vidro e painéis tecnológicos), **Cerra.AI** (estúdio escuro de alto contraste com laptop em titânio + UI emulada) e **Guia Acadêmico** (instrumentos acadêmicos, camadas de papel D13 e visualizações estatísticas).
- **Física e zero colisões (regra de 16/12):** nenhum objeto 3D pode atravessar o tampo, outro objeto, cartão ou moldura. Sempre conferir distâncias e stills antes do render completo.
- **Corte de respirações sem comer palavras (regra de 15/12):** guiar o corte de silêncios pelos timestamps reais do Whisper (`pad_fim >= 0.11s`, `min_gap ~ 0.24s`), nunca por limiar de RMS cego.
