---
name: motion-arquivo-longo
description: >-
  Vídeo LONGO (1–5+ min; até ~10–20 min em blocos) no motor motion-arquivo (documentário de arquivo, Família A,
  vertical 1080×1920, 30 qps, grade de 10 qps): arco em atos/capítulos com cartela, gancho frio de 5 s e cena de
  abertura de ~30 s, plano médio de 1,9–3,2 s (não ritmo de reel), respiros visuais a cada 15–25 s, narração
  ~173 palavras/min (inglês por padrão do projeto), render em blocos resumível no Colab (janela ~4 h, /content
  efêmero) e medição de link do YouTube (metadados, capítulos, transcrição, ritmo) sem reutilizar mídia. Use para
  "vídeo longo", "long video", "lambe video" (longo), "vídeo de 3 minutos", "vídeo de 10 minutos", "documentário
  longo", "explicador longo com capítulos", ou quando, depois de perguntar "curto ou longo?", a resposta for longo.
  NÃO use para reels de 15–45 s (motion-arquivo). O motor é só 9:16; referência 16:9 serve de régua de
  estrutura/ritmo/narração, não de enquadramento — não prometa 16:9.
---

> **video-lab · nota de caminhos:** esta pasta é o estilo `motion-arquivo-longo` dentro do pacote `video-lab/`. Os caminhos deste manual são relativos a esta pasta (`skills/motion-arquivo-longo/`). O mapa geral do pacote (outros estilos, regras de ouro, ambiente) está em `../../SKILL.md`.


# Motion Arquivo Longo — documentário em papel para 1–5+ minutos

> Extensão do **motion-arquivo** (Família A). Tudo do motion-arquivo continua valendo: motor, catálogo de planos
> (`referencias/planos.md`), gramática (`gramatica.md`), armadilhas, assets reais primeiro, texto na grade, som,
> trípticos e laudo do Diretor. Este arquivo diz só **o que muda no vídeo longo** e o que entra no lugar.
> O motor e as referências da Família A ficam na skill `motion-arquivo` — nesta pasta: pasta irmã
> `../motion-arquivo` (no Colab antigo também em `/content/edit-labs-ai/plugins/edit-labs-ai/skills/motion-arquivo`;
> no pacote `video-lab/` é `video-lab/skills/motion-arquivo`).
>
> **Ambiente padrão: Google Colab** — `video-lab/COLAB.ipynb` (células 1→3) ou
> `bash /content/video-lab/colab/setup_colab.sh`; trabalhe em `/content/<slug>/` com `mvpy`/`python3` do Colab
> (`source /content/video-lab/.colab_env.sh`). Os scripts também rodam em PC local com Python (Pillow+numpy) e
> ffmpeg — nesse caso troque `mvpy` por `python3` e `/content/<slug>` pela pasta do projeto.

## 0. Antes de qualquer vídeo: curto ou longo?

Se o pedido **não** diz o formato, pergunte primeiro, numa linha só:

> **"Curto (15–45 s, reel 9:16) ou longo (1–5+ min, 9:16)?"**

- Resposta curto/reel → skill `motion-arquivo` (média ~1,3 s por plano, gancho 2–3 cortes em ~1,6 s).
- Resposta longo → esta skill. Se o usuário já disse "longo", "3 minutos", "10 min", não pergunte de novo.
- Se veio **link de referência**, ele ajuda e não precisa ser copiado: meça (seção 4) e use só os números de
  ritmo/estrutura/narração. Nunca baixe, copie nem reutilize mídia da referência. Avise isso em uma frase.
- Frase que já foi prometida ao usuário e deve aparecer na oferta: o link de referência é opcional; dá para fazer
  sem ele pelas regras desta skill.

### Limites reais do motor (diga antes de aceitar o trabalho)

| item | realidade | consequência prática |
| --- | --- | --- |
| canvas | **1080×1920 (9:16) fixo** em `familia_a.W, H` | referência 16:9 (YouTube) não é reproduzida no enquadramento; só estrutura, ritmo e voz. Para 16:9 de verdade seria preciso um motor horizontal novo (fora desta skill) — não prometa |
| fps / grade | 30 qps entregue, 10 qps de conteúdo (estado muda a cada 3 quadros) | corte e palavra seguem `% 3` (1º plano em 0, depois `inicio % 3 == 2`); `analisar_plano.py` confere |
| duração | sem limite de código; dura = a da narração | cabeça: 1–5 min é o formato de trabalho; 10–20 min só em blocos e com planejamento (tabela de tempo abaixo) |
| fontes do kit | Instrument Serif + Inter = **só latim** | inglês/português/espanhol ok; bengali, hindi, árabe, cirílico… precisam de fonte própria no kit (`motor/fontes/` + `c2_letras`) — avise e só faça se der para testar |
| voz | TTS (`edge-tts`, grátis) ou gravação do usuário | TTS resolve o rascunho e o piloto; a escuta final é do usuário. Alvo ~173 palavras/min (seção 2) |
| tempo de render | Colab CPU ≈ **0,46 s/quadro** (1080×1920, medido no demo de 791 quadros) | 1 min ≈ 14 min; 3 min ≈ 41 min; 5 min ≈ 1 h 10 min; 10 min ≈ 2 h 20 min; 20 min ≈ 4 h 40 min (não cabe na janela de 4 h) |
| persistência | `/content` do Colab apaga quando a sessão cai ou é reciclada | projeto e blocos no Google Drive ou download imediato para o celular; nunca deixe só em `/content` |

> Se o usuário pedir 16:9 ou "igual ao vídeo do YouTube" no enquadramento: diga com clareza que o motor atual
> só renderiza 9:16 e entregue 9:16 (ou proponha um projeto separado de motor horizontal). Não faça pillarbox,
> recorte ou "esticar" para fingir 16:9.

## 1. As regras do longo em uma tela

Números medidos em duas referências de 21–25 min do mesmo canal (detalhe em `referencias/formato-longo.md` e
`referencias/medicao-referencias.json`):

| regra | alvo | por quê |
| --- | --- | --- |
| 1. Arquitetura em atos/capítulos | 1–5 min → 3–5 atos; 10 min → 8–10; 15–20 min → 12–16. Cartela de capítulo no início de cada ato (2–3 s) | as referências têm 16 capítulos de 56–141 s (média 81–93 s, mediana 81–94 s) |
| 2. Gancho frio | primeiros 5 s: 3–4 planos (2–3 cortes, média 0,5–1,5 s), `gancho_digitado` + 2 cortes rápidos; **sem** definição nem "hoje eu vou falar" | prende antes do primeiro capítulo |
| 3. Cena de abertura | ~30 s (85–100 palavras em inglês) com uma situação concreta (cena/anedota) e a promessa do vídeo | refs: 94–97 palavras nos primeiros 30 s; 182–184 nos primeiros 60 s |
| 4. Ritmo de plano | média **1,9–3,2 s** (alvo 2,3–2,5 s), mediana 2–3 s; 0,5–1,0 s só no gancho; 6–8 s só em respiro | o reel curto usa ~1,3 s; num vídeo de 5 min isso cansa e atropela a explicação |
| 5. Evento interno | em plano ≥ 3 s: palavra, caixa, seta ou revelação nova a cada 0,5–1,0 s; plano ≥ 4 s nunca fica só na câmera | regra da Família A adaptada: câmera anda sempre, evento preso à fala |
| 6. Respiro/âncora | a cada 15–25 s (máx. ~30 s): plano calmo de 3–5 s — `cartao_rotulo`, `moldura_legenda` ou `foto_pullout` com revelação lenta; declarar em `longo.ancoras` | cartela também conta; evita fadiga visual |
| 7. Variedade | nunca 4+ planos seguidos do mesmo tipo; alternar foto, papel, cartela, odômetro, moldura; uma cor de acento por plano | `analisar_plano.py` acusa corridas |
| 8. Capítulos | começar em início de plano (grade), alinhados a uma cartela; 45–160 s quando o vídeo tem ≥ 3 min | refs: 56–141 s; capítulos > 160 s ou < 45 s viram alerta |
| 9. Fala | ~165–180 palavras/min (refs 172,4 e 172,9); frases curtas; palavra concreta; números e nomes; pergunta retórica no fim do ato que o próximo paga | o texto é original; a transcrição da referência serve só para medir ritmo |
| 10. Assets | 6–12 imagens únicas por minuto (piloto 3–5 min: 20–50), cada uma em `FONTES.md`; reusar a mesma foto com outro enquadramento, nunca a mesma cena | imagens de acervo/PD/CC/do usuário primeiro; IA só onde faltar e autorizada |
| 11. Fecho | último ato = lição maior + passos práticos na fala; lista de fontes no texto de descrição do post | ref1 fecha com 7 passos; ref2 com "The bigger lesson" |
| 12. Entrega em blocos | `render_longo.py` (blocos de 30 s + manifesto); nunca `render.py` inteiro num vídeo de 5+ min | sessão do Colab pode cair no meio |

## 2. Narração: TTS em inglês (~173 palavras/min)

- Idioma padrão do projeto longo (preferência registrada do usuário, refs em inglês): **narração e texto na tela em
  inglês**. Se o usuário disser outro idioma, seguir o dele (e checar fontes).
- Vozes `edge-tts` para testar (escolha por escuta, 2–3 opções): `en-US-GuyNeural` (documental, calmo),
  `en-GB-RyanNeural` (sóbrio), `en-US-ChristopherNeural` (grave), `en-GB-SoniaNeural` / `en-US-AriaNeural` (femininas).
- A fala padrão do `edge-tts` costuma sair em ~150–160 palavras/min; use `--rate=+8%` a `+15%` e confira com
  `transcricao.json`: `palavras ÷ duração(em min)`. Alvo 165–180. (O `--rate` não é exato; meça, não confie.)
- Gere a narração por blocos (um por ato/capítulo, ou uma frase longa por bloco), com 0,25–0,45 s de silêncio
  entre blocos, e concatene num único `audio/narracao.wav` (16 kHz, mono, 16 bits) — ver receita em
  `referencias/assets-e-som.md` §2.
- O tempo vem SEMPRE do áudio: `transcrever.py` (faster-whisper large-v3-turbo) → `batidas.py` → `plano.json`.
  Nunca use o tempo do roteiro.
- Roteiro: escreva primeiro em `roteiro.md` com a estrutura de atos e o número de palavras por ato (≈173 ×
  minutos do ato). O gancho (0–30 s) tem 85–100 palavras; a última frase de cada ato abre a pergunta que o próximo
  responde.
- **Plágio nunca**: a transcrição de uma referência é só régua. Não copie frases, paráfrase colada, estrutura de
  argumento inteira nem títulos. O conteúdo do vídeo é do usuário (ou escrito de forma original a partir do tema dele).

## 3. Pipeline (6 fases)

| # | fase | entrega | 👤 portão? | ferramenta |
| --- | --- | --- | --- | --- |
| 0 | Briefing & referência | `brief.md` com tema, língua, duração, atos, assets autorizados, link de referência (se houver) e as medições dele | sim | `extrair_referencia.py` (link) · `medir_referencia.py` (mp4 local, no Colab) |
| 1 | Roteiro & voz | `roteiro.md` (atos + palavras por ato), `audio/narracao.wav`, `transcricao.json`, `batidas.md`, `plano_rascunho.json` | não (mas mostre palavras/min) | `edge-tts` · `transcrever.py` · `batidas.py` (da skill base) |
| 2 | Plano | `plano.json` com bloco `longo {capitulos, ancoras}` + planos; relatório de `analisar_plano.py` sem ERRO | sim (lista de assets e custo antes de baixar/gerar) | `analisar_plano.py` (desta skill) |
| 3 | Assets | arquivos em `assets/prontos|reais/` + `assets/FONTES.md` | — | ferramentas da skill base (`buscar_assets.py`, `baixar_asset.py`, `assets_locais.py`) |
| 4 | Cenas | trípticos por ato + `saida/LAUDO_fase4.md` (rubrica da base + `referencias/laudo-longo.md`) | sim | `triptico.py` (base) — em lotes, por ato |
| 5 | Render longo & entrega | `saida/longo_final.mp4`, `saida/relatorio_render_longo.json`, laudo final, `FONTES.md`; cópias no celular | sim (mostrar duração, tamanho, loudness) | `render_longo.py` (desta skill) · `mixar.py` (base) |

### Fase 0 — briefing mínimo (só o que faltar)

1. **Assunto/roteiro**: tema + ângulo; o usuário tem roteiro/voz ou quer que você escreva? (Se escrever, veja o
   esqueleto de atos em `referencias/formato-longo.md`.)
2. **Duração**: 1–5 min (piloto recomendado: 2–3 min) ou 10–20 min (só em blocos, avise o tempo de Colab).
3. **Língua** da narração e do texto na tela (padrão do projeto longo: inglês; confirme se mudou).
4. **Assets**: pode usar acervo/PD/CC? pode gerar imagem (só se houver gerador; mostre custo)? só material do usuário?
5. **Link de referência** (opcional): se vier, rode `extrair_referencia.py` e registre os números em `brief.md`.
6. Formato: 9:16 é o único do motor (sem pergunta); diga isso quando o usuário mencionar 16:9.

Não pergunte o que já foi decidido em conversa; registre decisões em `brief.md`.

### Fase 1 — roteiro e voz

```bash
# 1) escreva roteiro.md e gere a narração (ver assets-e-som.md §2 para o script de blocos + silêncio)
# 2) transcrição alinhada ao áudio (modelo grande; baixa ~1,6 GB na primeira vez)
mvpy <motor_motion_arquivo>/ferramentas/transcrever.py <projeto>/audio/narracao.wav <projeto>/transcricao.json en
# 3) batidas e rascunho de planos
mvpy <motor_motion_arquivo>/ferramentas/batidas.py <projeto>
```

Confira: `palavras ÷ (duração/60)` entre 165 e 180; números e nomes próprios na transcrição (corrija o texto em
`transcricao.json` sem mexer nos tempos). `batidas.py` sugere tipos — no longo, o tipo de cada plano é escolhido
por ato (seção 2 de `referencias/formato-longo.md`).

### Fase 2 — plano longo

- `plano.json`: formato da Família A + bloco opcional `longo`:

```json
"longo": {
  "capitulos": [
    {"titulo": "1 · O pedido que ninguém viu", "inicio": 0},
    {"titulo": "2 · O que é o ARTEX", "inicio": 2042}
  ],
  "ancoras": [0, 692, 1412]
}
```

  `inicio` de capítulo e `ancoras` são **quadros globais** (não segundos), na grade: `inicio % 3 == 2` (0 no
  primeiro) e, de preferência, iguais a um `inicio` de plano. Capítulo sem `fim`: o fim é o início do próximo (ou
  o fim do vídeo). Se declarar `fim`, tem de bater.
- Cada capítulo começa num plano de cartela (`cartao_rotulo` com `rotulo` = título do capítulo, ou
  `palavra_no_papel`/`gancho_digitado` de título) — 2–3 s. O 1º capítulo já é o gancho frio.
- Âncoras: planos de 3–5 s (`cartao_rotulo`, `moldura_legenda`, `foto_pullout` calmo, `palavra_no_papel`), a
  cada 15–25 s. A cartela de capítulo conta como âncora.
- **Ritmo**: alvo 2,4 s/plano. No rascunho, planos abaixo de 1,9 s podem ser fundidos (duas batidas num plano com
  dois eventos) e acima de 3,2 s podem ganhar um plano de apoio (foto/detalhe/contagem) ou virar respiro de propósito.
- **Eventos**: palavras com `quadro` global `% 3 == 2` e dentro de `[inicio, fim)`; em plano ≥ 3 s, 3–5 eventos
  (não deixe um plano de 4 s só com a câmera).
- Declare 1 cor de acento por plano e use os tipos do catálogo da base; não invente tipo novo sem o motor.
- Rode e zere os ERROs:

```bash
python3 <skill>/ferramentas/analisar_plano.py <projeto> --json <projeto>/saida/analise_plano.json
# (no Colab, troque python3 por mvpy se quiser; o script é só stdlib)
```

`ERRO` bloqueia (grade, buraco/sobreposição, capítulo fora de início de plano, evento fora da grade, âncora fora
da grade). `AVISO` é conselho: corrija ou registre no laudo por que mantém.

### Fase 3 — assets

- Plano de assets por ato no portão (tabela plano → asset → origem → licença → custo, como na base).
- Ordem: material do usuário / real local → acervo (Commons, PD, CC) → gerar só se autorizado → motor desenha.
- Baixe em lote no Colab, redimensione (lado maior ≤ 2400 px), confira recorte sobre magenta. Cada arquivo em
  `assets/FONTES.md` (origem, licença, custo, página). Nunca rosto gerado de pessoa real; sem mídia da referência.
- 6–12 imagens únicas por minuto; se faltar, reutilize com outro `ponto`/`zoom`/`cartao_rotulo` — não repita a
  mesma cena.

### Fase 4 — cenas (trípticos) e laudo

```bash
# por ato, para não estourar tempo/memória do Colab (ex.: planos 1–14, 15–31, ...)
mvpy <motor_motion_arquivo>/ferramentas/triptico.py <projeto> 1,2,3,4,5,6,7,8,9,10,11,12,13,14
```

Veja as pranchas (`saida/tripticos/prancha.jpg`), escreva `saida/LAUDO_fase4.md` com a rubrica da base
(D1–D4) **mais** o bloco longo de `referencias/laudo-longo.md` (arco, ritmo, respiros, variedade, gancho,
capítulos). Defeito localizado → corrija o plano, não refaça o vídeo.

### Fase 5 — render longo, mixagem e entrega

```bash
# 1) simular (mostra blocos, comandos e ETA; não renderiza)
mvpy <skill>/ferramentas/render_longo.py <projeto> --chunk-s 30 --simular
# 2) renderizar em blocos + concatenar + casar narração + mixar (padrão trilha pad_documental)
mvpy <skill>/ferramentas/render_longo.py <projeto> --chunk-s 30 --trilha pad_documental
#    no Colab, com blocos no Drive:   --blocos-dir /content/drive/MyDrive/editlabs_blocos/<slug>
# 3) pré-visualizar só um trecho (rápido; sem mixagem): --ate-quadro 900
# 4) saída: saida/longo_final.mp4 + saida/relatorio_render_longo.json
# 5) conferir loudness/estabilidade do final (no Colab):
python3 <skill>/ferramentas/medir_referencia.py <projeto>/saida/longo_final.mp4 -o <projeto>/saida/medicao_final.json
```

- O `render_longo.py` chama `render.py` do motor por bloco (`--de/--ate`), sempre em início de plano; manifesto em
  `<blocos>/manifest.json`; se cair, rode o mesmo comando de novo (reaproveita blocos prontos). `--forcar` refaz
  todos. Se `plano.json` mudar, o manifesto reinicia (os blocos antigos ficam órfãos na pasta e podem ser apagados).
- `--sem-mix` entrega o vídeo com a narração original (sem trilha/efeitos). O padrão mixa com `mixar.py
  --trilha pad_documental`; outras trilhas/`nenhuma` seguem a skill base (`referencias/som.md`).
- Render **parcial** (`--ate-quadro N`) não passa pelo `mixar.py` (o plano inteiro mede outra duração) — é só
  pré-visualização.
- No fim, baixe para o celular: `<projeto>/saida/longo_final.mp4` (ou o piloto), `LAUDO_fase4.md`,
  `relatorio_render_longo.json`, `FONTES.md` e 2–3 pranchas de tríptico. Destino: `/sdcard/Download/` e
  `~/projects/<slug>/`. Colab não é armazenamento.
- QA final: duração do mp4 ≈ `total_quadros/30`; 1080×1920 @30; h264 + AAC 192k; loudness alvo −14 LUFS
  (aceitável −16 a −13; pico < −1 dBFS); nenhum bloco faltando; `FONTES.md` completo; texto de descrição do post
  com as fontes e a lição final. `cenas_iguais.py` (base) se o projeto gerar vários episódios.

## 4. Referência do YouTube (link) — medir, nunca reutilizar

```bash
python3 <skill>/ferramentas/extrair_referencia.py "https://youtu.be/XXXX" -o <projeto>/referencia --lang en
# opcional: --guardar-transcricao (arquivo local só para análise; nunca redistribua nem copie frases)
# se youtube-transcript-api não estiver instalado: pip install youtube-transcript-api  (ou --pylib <pasta>)
```

- Saída: `referencia_<id>.json` + `.md` com duração, capítulos (tempos, durações, palavras por capítulo),
  palavras/min, palavras nos primeiros 15/30/60 s.
- Se o usuário fornecer o arquivo `.mp4` da referência, rode `medir_referencia.py <mp4>` no Colab para cortes
  (scene detection) e loudness. No celular não há ffmpeg/ffprobe.
- Como interpretar e o que as duas referências já medidas ensinam: `referencias/referencia-link.md`.
- Política: o vídeo, o áudio, as imagens e a transcrição da referência **não entram na entrega**; o roteiro é
  original. A referência é régua de ritmo, estrutura e voz.

**As duas referências fornecidas (medidas em 27/12/2026; só para régua — são 16:9, o motor é 9:16):**

| | ARTEX Explained (2RFRbROLYE8) | NemesIIS (JA3AUebaKKM) |
| --- | --- | --- |
| duração | 21:34 (1294 s) | 24:46 (1486 s) |
| capítulos | 16 (média 80,9 s; 61–128 s) | 16 (média 92,9 s; 56–141 s) |
| palavras / ritmo | 3718 / 172,4 ppm | 4281 / 172,9 ppm |
| gancho (30 s / 60 s) | 97 / 184 palavras | 94 / 182 palavras |
| leitura | 16:9, gráficos neon em fundo escuro, ~173 ppm, 16 capítulos | idem, mesmo canal, 22% mais longo |

Os dois são do canal **InfoSec Mastery | Cybersecurity For Beginners** (dez/2026). O que foi adotado desta
medição está em `referencias/formato-longo.md`; o que é do estilo visual deles (fundo escuro, neon) **não** é do
motor Família A (papel/arquivo) e não foi prometido.

## 5. Colab (janela de 4 h) — o que fazer para não perder trabalho

- O runtime do Colab dura ~4 h e `/content` é apagado quando a sessão cai. **Salve o projeto no Google Drive**
  (`/content/drive/MyDrive/editlabs_projetos/<slug>`) e rode com o projeto lá (ou copie para `/content` e de volta).
  Blocos: `--blocos-dir /content/drive/MyDrive/editlabs_blocos/<slug>`.
- Setup do ambiente (uma vez por runtime; receita resumida em `referencias/assets-e-som.md` §5): clonar
  `https://github.com/paullabs/edit-labs-ai`, criar `venv-motion` em `/content/editlabs-data`, instalar
  `requirements.txt` da skill motion-arquivo + `edge-tts` + `youtube-transcript-api`, definir `EDITLABS_DATA` e o
  wrapper `mvpy`, e `MOTION_ARQUIVO_SKILL=/content/edit-labs-ai/plugins/edit-labs-ai/skills/motion-arquivo`.
- Ordem prática num piloto de 2–3 min: setup + assets (~15–25 min) → voz/transcrição (~5–10 min) → plano e
  trípticos (~15–20 min) → render (~35–45 min para 3 min) → verificação e download (~5 min). Cabe em 2 h de
  janela se o projeto já estiver montado; 10 min de vídeo (~2,3 h de render puro) precisa de blocos salvos no
  Drive e, se possível, duas sessões.
- `python3` no celular serve para `analisar_plano.py`, `extrair_referencia.py` e `render_longo.py --simular` (stdlib).
  `medir_referencia.py`, `triptico.py`, `render.py` e `mixar.py` precisam de Colab/desktop (ffmpeg + OpenCV).

## 6. Portões e laudos

1. **Fase 0**: brief e (se houver) medição da referência antes de escrever/baixar.
2. **Fase 2**: plano com `analisar_plano.py` sem ERRO + lista de assets com origem e custo.
3. **Fase 4**: trípticos + `LAUDO_fase4.md`; mostre as pranchas e espere o "pode" para o render final.
4. **Fase 5**: mp4 + relatório + laudo final + `FONTES.md` + fontes para a descrição do post.

## 7. Armadilhas que custam tempo no longo

- Usar ritmo de reel (média 1,3 s) num vídeo de 3+ min: cansa e some a explicação. Alvo 1,9–3,2 s.
- 4+ planos seguidos do mesmo tipo (foto, foto, foto, foto) ou plano de 4 s só com câmera.
- Esquecer cartelas/âncoras: o vídeo fica "liso" e o espectador não sabe onde está.
- Capítulo que não começa em início de plano ou que começa sem cartela; capítulos < 45 s ou > 160 s sem motivo.
- Duas `palavras_grandes` no mesmo `foto_pullout` sem `ate` na primeira: as duas aparecem sobrepostas no ar
  (ver `referencias/formato-longo.md` §4b).
- `cartao_rotulo` com rótulo longo no lado `dir`, `documento_digitado` com faixa vazia no rodapé ou
  `moldura_legenda` com faixa preta na base da foto (mesma referência, §4b).
- No Colab, `python3 -m venv` falha no Python 3.13 sem `ensurepip`: use `--without-pip` + `pip --python` (§5 de
  `referencias/assets-e-som.md`). O runtime também pode reciclar e apagar `/content` no meio da sessão.
- Gancho que gasta 15 s para chegar ao assunto; o 1º corte precisa vir já nos primeiros 1–2 s.
- Escrever o roteiro em cima da transcrição da referência (plágio) ou baixar o vídeo dela para "usar um pedaço".
- Rodar `render.py` inteiro num vídeo de 10 min e perder tudo quando o Colab reciclar; esquecer de baixar do
  `/content`; deixar `FONTES.md` para depois.
- Prometer 16:9 ou fonte bengali sem ter o motor/fonte testados.

## 8. Onde está cada coisa

```
motion-arquivo-longo/
  SKILL.md                         este arquivo
  README.md                        visão geral, instalação, testes rápidos
  referencias/
    formato-longo.md               arquitetura de atos, esqueleto de 16 capítulos, números e mapa de planos
    referencia-link.md             como medir um link, o que as 2 referências ensinaram, política de mídia
    medicao-referencias.json       números medidos (sem transcrição nem mídia)
    assets-e-som.md                assets/FONTES.md, TTS edge-tts, som, setup do Colab, tempos
    laudo-longo.md                 bloco longo da rubrica do Diretor + QA de entrega
  ferramentas/
    analisar_plano.py              valida grade, ritmo, gancho, corridas, capítulos e âncoras (stdlib)
    render_longo.py                render em blocos resumível + concat + narração original + mixar.py
    extrair_referencia.py          YouTube: metadados, capítulos, transcrição (opcional) -> JSON/MD
    medir_referencia.py            mp4 local: duração/fps/aspecto, cortes (scene), loudness (ebur128)
  exemplo/
    plano_longo_exemplo.json       plano de 30 s (14 planos, 2 capítulos, 3 âncoras) para testar as ferramentas
    LEIA.md
```

Skill base (motor, catálogo de planos, `transcrever.py`, `batidas.py`, `triptico.py`, `mixar.py`, `zona_segura.py`):
pasta irmã `motion-arquivo` (no Colab, dentro de `edit-labs-ai/plugins/edit-labs-ai/skills/motion-arquivo`).
