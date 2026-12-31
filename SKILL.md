---
name: video-lab
description: >-
  Pacote único (all-in-one) com 17 estilos de produção de vídeo + guia de escolha. Motor Python/Colab (10 estilos + guia):
  (1) motion-neon — explainer dark neon tech 16:9 (1920×1080, 30 fps), tipografia cinética + cards/ícones glow, 15–60 s+;
  (2) motion-arquivo — documentário de arquivo em papel 9:16, reel 15–45 s; (3) motion-arquivo-longo — o mesmo em
  1–5+ min com capítulos; (4) explicador-vox — explicador Vox 30/45/60 s 9:16 com voz; (5) colagem-camadas — "por
  dentro" em camadas de papel; (6) colagem-historia — reel de curiosidade histórica em colagem antiga (sem voz);
  (7) corte-viral — vídeo longo bruto → clipes 9:16 para Shorts/Reels/TikTok; (8) decupagem-inteligente — edição
  completa do bruto ao master; (9) motion-vox — motion graphics + legenda queimada em clipe vertical já cortado;
  (10) time-motion — time de 4 agentes de motion para vídeo já cortado; + edit-labs-ai (guia). Motor Greg Video Lab
  (6 estilos verticais 9:16, Node + Three.js + Chrome, voz offline Kokoro + SFX + música): (11) greg-relief-map —
  mapas 3D de relevo, países e rotas; (12) greg-action-short — 3D Shorts de causa visível (bolas, dominós, mecanismo);
  (13) greg-technical-3d — corte técnico 3D (switch de teclado, turbina, válvula); (14) greg-product-motion — filme
  de produto 3D em estúdio (earbuds, caixa de som); (15) greg-documentary-map — rota esquemática estilo documentário
  (entrega, logística); (16) greg-geo-short — globo e voos (rota mais curta, latitude/longitude). Inclui motor,
  ferramentas, regras compartilhadas (REGRAS.md), referências e assets. Use quando o usuário pedir QUALQUER vídeo,
  "faz um vídeo", "vídeo de 20 s / 30 s / 1 min", "reel", "shorts", "explainer", "documentário de arquivo", "estilo
  Vox", "colagem", "corta esse podcast", "edita esse vídeo", "motion nesse clipe", "dark neon", "vídeo tipo InfoSec
  Mastery", "video banao", "ei style er video", "konta style ache", "qual estilo de vídeo dá para fazer", "short 3D",
  "mapa 3D", "relevo", "globo", "voos", "rota de entrega", "anúncio de produto 3D", "cutaway 3D", "3D explainer",
  "relief map", "geo short", "product motion", ou mandar link de referência. NÃO use para filmagem real de banco de
  imagens nem para tarefas fora de produção de vídeo.
---

# VIDEO LAB — um pacote só, dezessete estilos de vídeo

> **Para qualquer IA (agente ou chat):** este arquivo é o mapa. Ele diz **o que dá para produzir**, **qual estilo
> escolher** e **onde está o manual de cada estilo**. Não tente decorar: use a tabela (§2) e a árvore de decisão (§3),
> escolha **UM** estilo, leia `skills/<estilo>/SKILL.md` inteiro e siga as fases dele.
>
> O pacote reúne duas origens: os estilos do antigo plugin `edit-labs-ai` (github.com/paullabs/edit-labs-ai), com as
> regras compartilhadas e motores, e dois estilos locais novos (`motion-neon`, `motion-arquivo-longo`). A esses
> somam-se os **6 estilos do Greg Video Lab V2** (`skills/greg-*`), que usam um segundo motor próprio (Node.js +
> Three.js + Chrome headless + ffmpeg + voz offline Kokoro), guardado em `greg-video-lab/`. Tudo já está dentro desta
> pasta e roda no Google Colab (veja §0 e `COLAB.ipynb`).

## 0. Ambiente padrão: GOOGLE COLAB (regra deste usuário)

> **Faça TODO o trabalho de vídeo dentro do Google Colab** (`/content/`), salvo pedido explícito de "local".
> - Pacote no Colab: `/content/video-lab/` (descompacte `video-lab.zip` em `/content/`; o notebook **`COLAB.ipynb`**
>   faz isso pela célula "1) Preparar pacote + deps rápidas").
> - Setup uma vez por sessão: célula "2) Ambientes completos" (`bash /content/video-lab/colab/setup_colab.sh`) para os
>   estilos Python 1–10; célula **"2b) Greg Video Lab"** (`bash /content/video-lab/colab/setup_greg_colab.sh`) para os
>   6 estilos `greg-*`. A célula 3 (`verificar_colab.sh` + `verificar_greg_colab.sh`) confere tudo.
> - Trabalhe em `/content/<slug>/`; use `mvpy`/`clpy`/`di` com `EDITLABS_DATA=/content/editlabs-data`
>   (`source /content/video-lab/.colab_env.sh` define tudo, inclusive `GREG_ROOT`, `CHROME_PATH`, `GREG_PYTHON`).
> - No fim, baixe/leve os entregáveis para fora do Colab (Drive em `/content/drive/MyDrive/video-lab_saidas/<slug>/`,
>   download, tmpfiles → `/sdcard/Download/`, ou cópia local via agente): `/content` é efêmero e apaga quando a sessão cai.
> - Só saia do Colab se ele não estiver disponível na sessão **e** a máquina local tiver ffmpeg + Python.
> - **Não instale nada no PC do usuário** (regra dele): tudo roda no Colab. O único caso local é o agente abrir o
>   arquivo final/`STYLES.html` já gerado para visualização no PC, via OpenCode/browser.
> - Os 6 estilos **`greg-*` também rodam no Colab**: motor Node.js + Three.js + Chrome headless + ffmpeg + Kokoro
>   offline em `/content/video-lab/greg-video-lab/`, preparado pela célula 2b. No Colab use `--cpu` nos renders
>   (WebGL por software).

## 1. Convenção de caminhos (leia antes de rodar qualquer script)

No Colab o pacote fica em `/content/video-lab`. Dois nomes aparecem nos manuais dos estilos:

| no texto dos estilos | leia como |
| --- | --- |
| `${CLAUDE_PLUGIN_ROOT}` (ou "raiz do plugin") | **a pasta `video-lab/`** (esta pasta) |
| `${CLAUDE_SKILL_DIR}` | **`video-lab/skills/<estilo>/`** (a subpasta do estilo escolhido, ex.: `skills/motion-vox`) |

Antes de rodar scripts de um estilo, exporte as variáveis (troque `<caminho>` e `<estilo>`):

```bash
export VIDEO_LAB_ROOT="/caminho/para/video-lab"
export CLAUDE_PLUGIN_ROOT="$VIDEO_LAB_ROOT"
export CLAUDE_SKILL_DIR="$VIDEO_LAB_ROOT/skills/<estilo>"
cd "$VIDEO_LAB_ROOT"        # a maioria dos comandos dos manuais é relativa à raiz
```

- Na raiz ficam as pastas/arquivos compartilhados herdados do plugin: `REGRAS.md`, `motor/`, `bin/`, `scripts/`,
  `referencias/`, `agents/`, `docs/`.
- Cada estilo fica em `skills/<nome>/` (com o `SKILL.md` dele e as pastas próprias `ferramentas/`, `referencias/`,
  `lib/`, `assets/`, `exemplo/`, etc.).
- `extras/skills-github/` é só o utilitário que rebaixa/atualiza os estilos GitHub do repo original (não é estilo).
- Se um manual disser "rode `mvpy ...`" / `clpy ...` / `di ...` / `editlabs-setup`: veja §5 (ambiente). Se o comando
  não existir na máquina, rode o script Python correspondente do venv/`bin/` diretamente, ou leve o trabalho ao Colab.

## 2. Mapa rápido — tudo o que dá para produzir com este pacote

| # | estilo (pasta em `skills/`) | o que produz | formato · duração típica | o que você precisa receber | como roda |
| --- | --- | --- | --- | --- | --- |
| 1 | **motion-neon** | Explainer **dark neon tech**: tipografia cinética, palavras em neon, cards e ícones vetoriais com glow, diagramas de feixe, HUD (bolinhas por cena + barra), narração TTS com timings, trilha/SFX sintetizados, master −14 LUFS | **16:9** 1920×1080 · 30 fps · 15–60 s+ (padrão 20 s ≈ 8 cenas · 50–60 palavras) | tema/assunto (ou roteiro); inglês padrão | **Motor próprio** (`skills/motion-neon/ferramentas/neon_kit.py`, `preparar.py`, `audio_mix.py`): só Python + ffmpeg. O mais portátil; não precisa do plugin |
| 2 | **motion-arquivo** | **Documentário de arquivo em papel** (Família A): câmera sempre andando, 10 qps, cada palavra vira evento na tela, assets reais, trípticos com laudo, som | **9:16** 1080×1920 · reel **15–45 s** | tema/roteiro + (opcional) link de referência como régua | motor `motion-arquivo` (`skills/motion-arquivo/`), render no Colab |
| 3 | **motion-arquivo-longo** | O mesmo estilo em **vídeo longo**: atos/capítulos com cartela, gancho de 5 s, cena de abertura ~30 s, planos 1,9–3,2 s, respiros, narração ~173 ppm | **9:16** · **1–5+ min** (até ~10–20 min em blocos) | tema/roteiro; link de referência opcional | `skills/motion-arquivo-longo/ferramentas/` (`analisar_plano.py`, `render_longo.py`, `extrair_referencia.py`), Colab em blocos de ~4 h |
| 4 | **explicador-vox** | **Explicador Vox**: uma pergunta, um mecanismo — "por que/como acontece", colagem de papel, mundo maior que a tela, 12 qps em relógio 24, um acento saturado, legenda nativa | **9:16** · **30, 45 ou 60 s** | pergunta ou tema (ex.: "por que um soco no queixo derruba?") | motor colagem + timeline invideo / render local (Colab) |
| 5 | **colagem-camadas** | **"Por dentro / em partes"**: camadas de papel registradas que levantam, mostram o que há embaixo e voltam (corpo humano, máquinas, Terra, geologia…) no padrão do manequim de 1890 | **9:16** · curto (conferir fases) | assunto "por dentro" + material (objeto real/3D próprio) | motor colagem + preparo 3D (Colab, `clpy`) |
| 6 | **colagem-historia** | **Reel de curiosidade histórica** em colagem de papel antigo: fotos reais de época recortadas, caneta vermelha que mede/traça, cartões que viram; **sem voz** por padrão | **9:16** · **20–32 s** | fato histórico com 2 fontes | motor colagem (Colab, `clpy`) |
| 7 | **corte-viral** | **Vídeo longo bruto → clipes 9:16** para Shorts/Reels/TikTok: decupagem com timing por palavra, escolha dos melhores momentos, corte preciso, enquadramento no locutor ativo | 9:16 · clipes de ~15–60 s | **vídeo longo bruto** (podcast, entrevista, live, aula) | ambiente `venv-corte` + ffmpeg (Colab/desktop); entrega pasta pronta para motion-vox |
| 8 | **decupagem-inteligente** | **Edição completa do bruto ao master** (portões F0–F7): tira retakes/falsos começos/bastidores, corta no silêncio, audita frase a frase, planeja o motion, anima com motion-vox, legenda por último, master V e H | vertical + horizontal | **vídeo bruto solo/podcast** | ambiente do plugin (`di`, `venv-corte` + `venv-motion`) |
| 9 | **motion-vox** | **Motion graphics editoriais Vox + legenda queimada** dentro de um clipe vertical já cortado (talking head, podcast, entrevista); ilustra palavras-chave, B-roll, insets, SFX | 9:16 · sobre clipe existente | **clipe vertical limpo** (ex.: saída da corte-viral) | kit `motion-vox` (~105 MB de PNGs inclusos) + `venv-motion` |
| 10 | **time-motion** | **Time de Motion**: 4 agentes em paralelo (Referências, Diretor de Motion, Caçador de Insets, Som) preparam a edição de um vídeo já cortado; você monta e o Analista revisa contra a régua | 9:16 ou 16:9 · sobre vídeo já cortado | vídeo cortado (talking head, live, anúncio) | planos/arquivos gerados localmente; montagem no **invideo** (exige conector) |
| 11 | **greg-relief-map** | **Mapas 3D de relevo**: países/fronteiras, comparação de território, rota de viagem, inset, câmera por coordenadas | **9:16** 1080×1920 · 30 fps · ~15–20 s | tema geográfico + fontes | motor **Greg** (`greg-video-lab/`, Node) + voz offline Kokoro/SFX/música |
| 12 | **greg-action-short** | **3D Shorts**: objeto 3D em palco de estúdio, causa visível, close no contato e replay (bolas, dominós, catraca) | 9:16 · ~15 s | tema "por que…/como…" | motor Greg + som offline |
| 13 | **greg-technical-3d** | **Corte técnico 3D**: corpo fixo + peça móvel + contato + causa (switch de teclado, turbina, válvula, mola), chamadas | 9:16 · ~15 s | tema de mecanismo | motor Greg + som offline |
| 14 | **greg-product-motion** | **Filme de produto 3D**: estúdio, luz de contorno, macro da marca, lockup final (earbuds, caixa de som) | 9:16 · ~15 s | produto/marca | motor Greg + som offline |
| 15 | **greg-documentary-map** | **Rota estilo documentário**: mapa esquemático, paradas (armazém/hub/casa), caminho desenhado, pausas | 9:16 · ~15–20 s | rota/entrega/logística (coordenadas esquemáticas) | motor Greg + som offline |
| 16 | **greg-geo-short** | **Globo e voos**: Terra 3D, arcos de voo, troca de projeção, distância entre cidades | 9:16 · ~15 s | par de cidades/claim geográfico | motor Greg + som offline |
| — | **edit-labs-ai** | Guia de entrada original do plugin: faz no máximo 3 perguntas, escolhe o estilo e passa a bola (alternativa a esta tabela) | — | — | leitura |

Resumo para dizer ao usuário: **dá para fazer de tudo um pouco** — explainer tech 16:9, documentário em papel (curto
ou longo), Vox 30–60 s, colagem histórica, colagem em camadas, cortes virais de podcast, edição completa de bruto,
motion+legenda em talking head, pacote de motion com insets e, agora, **6 estilos de Shorts verticais 9:16 em 3D/estúdio/mapa/globo**
(mapas de relevo, 3D Shorts, corte técnico, produto, rota documentária, globo/voos) com voz offline, SFX e música.

## 3. Qual estilo escolher? (árvore de decisão)

1. **O usuário só tem um tema/assunto/pergunta** (vai nascer do zero):
   - quer tela escura/neon, **16:9**, tech/IA/cyber/ciência, texto animado → **motion-neon**
   - quer **papel/arquivo/narrado** 9:16: até ~45 s → **motion-arquivo**; 1–5+ min ou capítulos → **motion-arquivo-longo**
   - quer explicar **"por que / como acontece"** com voz, 30–60 s → **explicador-vox**
   - quer mostrar **"por dentro / em camadas / vista explodida"** → **colagem-camadas**
   - quer **curiosidade histórica** sem voz, com fotos antigas → **colagem-historia**
2. **O usuário tem um vídeo longo bruto** (podcast, entrevista, live, aula):
   - quer **vários clipes curtos** → **corte-viral**; depois, se quiser motion + legenda → **motion-vox**
   - quer o **vídeo inteiro editado até o master** → **decupagem-inteligente**
3. **O usuário tem um clipe vertical já cortado**:
   - quer motion/legenda/B-roll → **motion-vox**
   - quer pacote profissional de motion com insets e som (montagem invideo) → **time-motion**
4. **O usuário quer um Short vertical (9:16) visual em 3D/estúdio/mapa/globo/produto, com voz bonita e offline** →
   estilos **Greg** (`skills/greg-*`, motor `greg-video-lab/`, rodam no Colab após a célula 2b do `COLAB.ipynb`):
   - mapa 3D de relevo, país, território, viagem geográfica → **greg-relief-map**
   - objeto 3D fazendo algo (bola, dominó, catraca) com close e replay → **greg-action-short**
   - "como funciona por dentro" um mecanismo (switch, turbina, válvula) em corte 3D → **greg-technical-3d**
   - anúncio/filme de produto 3D (earbuds, caixa de som, gadget) → **greg-product-motion**
   - rota/entrega/logística em mapa esquemático estilo documentário → **greg-documentary-map**
   - globo, voos, "rota mais curta", latitude/longitude → **greg-geo-short**
   - em dúvida, abra a galeria: `assets/styles.jpg` ou `STYLES.html` (dentro de `greg-video-lab/`) e rode
     `npm run choose` (ou use a ferramenta `question`).
5. **Indeciso ou pedido genérico ("faz um vídeo", "qual estilo dá?")** → mostre o mapa do §2 (em linguagem simples),
   faça no máximo 3 perguntas de múltipla escolha (o que você tem? formato? duração?) e siga o estilo escolhido —
   ou leia `skills/edit-labs-ai/SKILL.md`.

## 4. Regras de ouro (valem para todos os estilos)

- Leia **`REGRAS.md`** (na raiz) antes do primeiro projeto com estilos do plugin (2–10). Ele manda em: perguntas
  fáceis de múltipla escolha (poucas, padrão recomendado em primeiro), ordem de produção, margem do Reels, material
  real primeiro, "pode" antes de gastar crédito, som, créditos.
- **Referência = régua, nunca matéria-prima.** Não baixe, copie nem reutilize vídeo, áudio, imagens, títulos ou
  transcrição de um link de referência; o roteiro é sempre original. Avise isso ao usuário em uma frase.
- **Material real primeiro** (foto/objeto/documento licenciado, arquivos do usuário); gerador de imagem/vídeo só se
  houver conector e com custo aprovado; sem gerador, siga com o que existe + lista "o que falta".
- **Portões:** mostre prévia/plano e pare para o "pode" nos pontos que o manual do estilo indicar; nunca emende tudo
  sem pedido explícito ("vai até o fim").
- **Verificação antes de entregar:** `ffprobe` (resolução, fps, duração, nº de quadros), loudness quando houver
  voz/trilha (ex.: −14 LUFS, TP −1,5 dBFS no motion-neon), folha de QA visual (quadros do mp4 final).
- **Entrega:** todo entregável (mp4, capa, QA, laudos) vai para a pasta de entrega pedida pelo usuário; neste
  ambiente (celular) é `/sdcard/Download/` **e** `~/projects/<slug>/` (`saida/`, `src/`, `roteiro`, `FONTES.md`,
  `LAUDO.md`). `/content` do Colab é efêmero — nunca deixe o final só lá.
- **Idioma:** responda ao usuário em **bengali (escrita bengali)** neste ambiente; texto/voz do vídeo em inglês por
  padrão (ou o idioma pedido). Poppins/JetBrains Mono só cobrem latim — bengali na tela exigiria fonte própria.
- **Créditos e licenças** sempre documentados (`FONTES.md`): fontes de imagens, fontes tipográficas (OFL), voz,
  trilha/SFX, fatos citados.

## 5. Ambiente — Colab primeiro, depois PC local

**Regra deste usuário:** execute **dentro do Google Colab** (`/content/`). O pacote funciona também em PC local
(com ffmpeg + Python), mas só use o PC local se o usuário pedir ou se não houver Colab na sessão.

| onde | como | o que roda |
| --- | --- | --- |
| **Google Colab (padrão)** | descompacte `video-lab/` em `/content/video-lab`; rode `COLAB.ipynb` (células 1→2→2b→3): `setup_colab.sh` (estilos 1–10) + `setup_greg_colab.sh` (estilos `greg-*`); `source /content/video-lab/.colab_env.sh`; trabalhe em `/content/<slug>/` (motor Greg em `/content/video-lab/greg-video-lab/`) | **tudo** (1–10 + `greg-*`; exceto montagem no invideo, que exige conector) |
| **PC / notebook (alternativa)** | `python3` + `ffmpeg/ffprobe`; `pip install edge-tts pillow numpy opencv-python` (motion-neon) ou `bash <video-lab>/colab/setup_colab.sh` para os venvs do plugin | tudo (exceto montagem no invideo) |
| **Celular** (este) | `python3` sem PIL/ffmpeg | só edição de arquivos, zip, sync; **não renderiza** — o render vai para o Colab |

- No Colab, `EDITLABS_DATA=/content/editlabs-data`, `VIDEO_LAB_ROOT=/content/video-lab`,
  `CLAUDE_PLUGIN_ROOT=/content/video-lab`; `source /content/video-lab/.colab_env.sh` exporta isso e põe `bin/` no PATH.
  Os venvs ficam em `/content/editlabs-data/venv-{motion,corte,colagem}` — `mvpy`, `clpy`, `di`, `vch` usam esses venvs.
- **Setup do Colab** (`colab/setup_colab.sh`): usa `virtualenv` com Python 3.12 (o do Colab tem `/usr/bin/python3.12`,
  mas sem `ensurepip`, por isso não usamos `python -m venv`), instala `requirements.txt` de motion-vox/motion-arquivo,
  corte-viral/decupagem, motor/colagem + `edge-tts` + `faster-whisper`, e copia a biblioteca da motion-vox para
  `$EDITLABS_DATA/motion-vox/biblioteca`. Leva alguns minutos na primeira vez; nas próximas a sessão do Colab
  recomeça vazia (refaça o setup — ou salve `editlabs-data` no Drive se quiser persistir).
- **Dependências rápidas só do motion-neon:** `python3 -m pip install -q edge-tts` (Pillow, numpy, cv2 já vêm no Colab).
- No PC local, o script `bin/editlabs-setup` (original) também funciona se `ffmpeg/ffprobe/yt-dlp/deno` existirem e
  houver Python 3.10–3.12; o `colab/setup_colab.sh` é a alternativa portátil que não depende desses extras.
- Alguns estilos usam comandos do `bin/` (`mvpy`, `clpy`, `di`, `vch`, `editlabs-setup`, `editlabs-verificar`). Se não
  estiverem no PATH, chame `bash <video-lab>/bin/<comando>` ou faça `export PATH="<video-lab>/bin:$PATH"`.
- **Antes de começar:** rode `bash /content/video-lab/colab/verificar_colab.sh` (ou cheque `ffmpeg`,
  `python3 -c "import PIL, numpy"`). Se algo faltar, rode o setup do Colab; não invente que "não dá".

### Estilos Greg (`greg-*`) — 9:16, rodam no Colab pela célula 2b

Os 6 estilos `greg-*` usam o motor **`greg-video-lab/`** (Node.js 22 + Three.js + Chrome headless + ffmpeg + Python
venv com Kokoro offline). O pacote já traz o motor e as skills; o Colab instala as dependências na célula **2b**
(`setup_greg_colab.sh`: Node 22.14, Chrome/Chromium, `npm ci` ~80 MB, `.venv` + Kokoro + modelos ~354 MB) e exporta
as variáveis em `.colab_env.sh`. Como `/content` é efêmero, a célula 2b roda de novo a cada sessão do Colab.

| o quê | no Colab |
| --- | --- |
| pasta do motor | `/content/video-lab/greg-video-lab` (`cd "$GREG_ROOT"`) |
| setup (1x por sessão) | `bash /content/video-lab/colab/setup_greg_colab.sh` (célula 2b do `COLAB.ipynb`) |
| ambiente | `source /content/video-lab/.colab_env.sh` (exporta `GREG_ROOT`, `GREG_PYTHON`, `CHROME_PATH`) |
| conferir | `bash /content/video-lab/colab/verificar_greg_colab.sh` ou `npm run lab -- doctor && npm run sound -- doctor --offline` |
| galeria de estilos | `/content/video-lab/greg-video-lab/assets/styles.jpg` e `STYLES.html` (sem navegador no Colab: mostre a imagem/pergunte com `question`) |
| render no Colab | **sempre `--cpu`** em `still`, `check` e `render` (ex.: `render <slug> --width 1080 --cpu`), pois não há GPU |

- **Fluxo de um Greg** (detalhes em `skills/greg-*/SKILL.md`): `question`/galeria → `npm run lab -- new <estilo> <slug>`
  → `npm run lab -- captions <slug> <modo>` → editar `examples/<slug>.js` → `npm run sound -- init <slug> --layers
  voice,effects,music` (só as camadas escolhidas) + `npm run sound -- voice <slug> --offline` → `still`/`check`
  (`--cpu`) → `render --width 1080 --cpu` → `npm run sound -- build <slug> --width 1080 --offline` + `verify <slug>
  --width 1080 --offline` → copiar entregáveis para `/content/<slug>/saida/` e salvar fora do `/content`.
- **Saídas** em `/content/video-lab/greg-video-lab/renders/`: `<slug>-<width>.mp4` (silencioso); com som em 1080:
  `<slug>-narrated.mp4` (voz), `<slug>-scored.mp4` (música sem voz), `<slug>-design.mp4` (só efeitos); em outras
  larguras: `<slug>-<width>-<cut>.mp4`.
- **Créditos/licenças do Greg:** `greg-video-lab/THIRD-PARTY-NOTICES.md` (dados Natural Earth domínio público; fontes
  DM Sans/Outfit/DM Mono/Instrument Serif OFL via @fontsource; voz Kokoro local; SFX/música gerados localmente). O
  engine não inclui nenhum clipe, áudio ou roteiro de terceiros — exemplos são demos originais, não reutilize como
  conteúdo final.
- **Se um dia precisar depurar o setup do Greg no Colab:** `setup_greg_colab.sh` instala Node 22.14 em
  `/content/greg-tools/node` (se faltar), Chrome for Testing em `/content/greg-tools/chrome` (se não houver
  Chrome/Chromium), roda `npm ci --ignore-scripts`, cria `.venv` (Python 3.11–3.14 via `virtualenv`) e roda `npm run
  sound -- setup --voice`. O `tools/lab.mjs` recebeu suporte a `--no-sandbox` automático quando uid=0 (root do Colab).

## 6. Como usar este pacote em qualquer IA

- **IA com agente** (lê arquivos e roda comandos — OpenCode, Claude Code, Codex, Cursor, Gemini CLI...): entregue a
  pasta `video-lab/` (ou o zip descompactado) e diga o que quer. Ela lê este `SKILL.md`, escolhe o estilo, lê
  `skills/<estilo>/SKILL.md` e executa as fases — **no Colab** (`/content/video-lab/COLAB.ipynb` ou os scripts em
  `colab/`). Se o agente tiver controle de navegador/Colab (MCP do Colab, browser), ele mesmo abre o notebook, sobe
  `video-lab.zip` para `/content/`, roda as células (1→2→2b→3) e renderiza; se não tiver, peça ao usuário para abrir o
  `COLAB.ipynb` no Colab, subir o zip e rodar as células 1→2→2b→3 — depois o agente segue pelos comandos/arquivos.
- **IA só de chat** (sem arquivos/terminal): cole este `SKILL.md` + o `SKILL.md` do estilo escolhido e peça roteiro,
  plano de cenas e código; a execução (voz, render, mux) fica com você ou com um agente/Colab. Chat sozinho **não
  renderiza** mp4.
- **Roteiro de uma sessão (faça sempre assim):**
  1. Descubra o que o usuário tem (só um tema? vídeo bruto? clipe já cortado?) e o que quer (formato, duração, idioma).
  2. Escolha **um** estilo pelo §3 (ou pergunte, no máximo 3 opções, padrão recomendado primeiro).
  3. Exporte as variáveis de caminho do §1 e leia `skills/<estilo>/SKILL.md` **inteiro** antes de agir.
  4. Execute as fases do estilo (roteiro → voz/áudio ou decupagem → plano/cenas → prévia → render → QA → entrega).
     Nos estilos `greg-*`, rode os comandos dentro de `/content/video-lab/greg-video-lab/` (após `source
     /content/video-lab/.colab_env.sh`), use `--cpu` nos renders e escolha legendas/som/tema com a ferramenta
     `question` + `assets/styles.jpg`.
  5. Entregue em `/content/<slug>/saida/` **e salve fora do `/content`** (Drive/download/tmpfiles → `/sdcard/Download/`
     + `~/projects/<slug>/`; se o agente tiver acesso ao PC do usuário, copie também para `~/Desktop/Ai-test/projects/<slug>/saida/`),
     com `FONTES.md` e `LAUDO.md`, e responda em bengali.

## 7. Estrutura da pasta

```
video-lab/
├── SKILL.md                 ← este mapa (leia primeiro)
├── LEIA.md                  ← guia curto em bengali para o usuário
├── COLAB.ipynb              ← notebook pronto do Google Colab (células 1 → 2 → 2b → 3)
├── colab/
│   ├── setup_colab.sh       ← prepara os 3 venvs + biblioteca dentro do Colab (estilos Python 1–10)
│   ├── setup_greg_colab.sh  ← prepara o motor Greg no Colab (Node 22, Chrome, npm ci, .venv+Kokoro ~354 MB)
│   ├── verificar_colab.sh   ← confere ffmpeg/venvs/imports dos estilos Python e diz o que falta
│   └── verificar_greg_colab.sh ← confere Node/Chrome/node_modules/.venv/modelos do Greg
├── REGRAS.md                ← regras comuns dos estilos do plugin (leia antes de usar estilos 2–10)
├── agents/                  ← subagentes do plugin original (quando usados por time-motion etc.)
├── bin/ · scripts/          ← lançadores do plugin (mvpy, clpy, di, vch, editlabs-setup…) — resolvem caminhos pela própria pasta
├── docs/                    ← documentação do plugin original (docs/README-plugin.md = README original)
├── motor/                   ← motores do plugin (ex.: motor/colagem)
├── referencias/             ← banco de referências de estilo do plugin
├── .claude-plugin/          ← metadado (plugin.json) para carregar a pasta como plugin do Claude Code, se quiser
├── skills/
│   ├── motion-neon/               (16:9 dark neon — motor próprio, sem plugin)
│   ├── motion-arquivo/            (9:16 arquivo em papel, reel)
│   ├── motion-arquivo-longo/      (9:16 arquivo em papel, 1–5+ min)
│   ├── explicador-vox/            (9:16 Vox 30/45/60 s)
│   ├── colagem-camadas/           (9:16 "por dentro")
│   ├── colagem-historia/          (9:16 história em colagem)
│   ├── corte-viral/               (bruto → clipes 9:16)
│   ├── decupagem-inteligente/     (bruto → master)
│   ├── motion-vox/                (motion + legenda em clipe vertical)
│   ├── time-motion/               (time de motion p/ vídeo já cortado)
│   ├── edit-labs-ai/              (guia de entrada original)
│   ├── greg-relief-map/           (9:16 mapa 3D de relevo — motor Greg)
│   ├── greg-action-short/         (9:16 3D Shorts — motor Greg)
│   ├── greg-technical-3d/         (9:16 corte técnico 3D — motor Greg)
│   ├── greg-product-motion/       (9:16 filme de produto 3D — motor Greg)
│   ├── greg-documentary-map/      (9:16 rota estilo documentário — motor Greg)
│   └── greg-geo-short/            (9:16 globo e voos — motor Greg)
├── greg-video-lab/          ← motor Greg Video Lab V2 (fonte, ~46 MB): examples/, styles/, components/, tools/,
│                              audio/, assets/, renders/, .opencode/ — manual em .opencode/skills/greg-video-lab/SKILL.md
│                              (node_modules/, .venv/, .models/ são criados no Colab pela célula 2b)
└── extras/
    └── skills-github/       ← utilitário opcional: rebaixa/atualiza os estilos do repo paullabs/edit-labs-ai
```

## 8. Checklist final (qualquer estilo)

- [ ] estilo escolhido bate com o que o usuário tem (tema / bruto / clipe) e com formato + duração pedidos
- [ ] manual do estilo lido inteiro; `REGRAS.md` lido se for estilo do plugin (2–10)
- [ ] nenhuma mídia/áudio/texto de referência reutilizado; créditos e licenças em `FONTES.md`
- [ ] prévia/QA visual revisada antes do render completo; `ffprobe` e loudness conferem
- [ ] estilos `greg-*`: estilo/legendas/som escolhidos pelo usuário; `verify` do som sem erros; largura 1080 na entrega;
      créditos do Greg em `FONTES.md`; render + voz + mix conferidos
- [ ] entregáveis em `/content/<slug>/saida/` **e salvos fora do `/content`** (Drive/download/tmpfiles →
      `/sdcard/Download/` + `~/projects/<slug>/`; se houver acesso ao PC do usuário, também
      `~/Desktop/Ai-test/projects/<slug>/saida/`) — mp4, capa, QA, `FONTES.md`, `LAUDO.md`, `roteiro`/fontes
- [ ] resposta final em bengali: o que foi feito, especificações, caminhos e o que dá para ajustar
