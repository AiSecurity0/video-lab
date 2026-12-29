# Assets, voz, som, Colab e tempos

## 1. Assets e `FONTES.md`

Ordem (a mesma da skill base, `referencias/assets.md`): material do usuário / real local → acervo (Wikimedia
Commons, PD, CC, NASA, Smithsonian…) → melhorar (recorte, P&B com uma cor, casar cor, ampliar, grão) → gerar (só
se houver gerador e o usuário autorizar, com custo mostrado antes) → o motor desenha (texto, caixa, seta, anel,
odômetro, papel, onda). Nunca rosto gerado de pessoa real. Nunca mídia baixada da referência.

- Quantidade: **6–12 imagens únicas por minuto** (piloto 3 min: 20–35; 5 min: 35–55; 10 min: 70–100). Reaproveite
  a mesma imagem com outro `ponto`/`zoom`/`cartao_rotulo`, sem repetir a mesma cena.
- Tamanho: lado maior ≤ 2400 px, JPEG/PNG; guarde em `assets/reais/` (do usuário) ou `assets/baixados/` e os
  prontos em `assets/prontos/`. Confira cada recorte sobre fundo magenta (recorte vazando aparece na hora).
- Plano de assets no portão da fase 2: `plano | asset | origem | licença | custo`. Só baixe/garanta depois do
  "pode". Some o custo em crédito e o tamanho dos downloads.
- `assets/FONTES.md` é obrigatório. Modelo:

```md
# Fontes dos assets

| arquivo (em assets/) | plano(s) | origem | licença / direito | página ou autor | custo |
| --- | --- | --- | --- | --- | --- |
| reais/foto_robo.jpg | 3, 9, 14 | foto do usuário | cedida pelo usuário | — | — |
| baixados/ponte_1900.jpg | 6, 11 | Wikimedia Commons (download) | domínio público | https://commons.wikimedia.org/wiki/File:... | — |
| gerados/box_vazio.png | 18 | gerado (gerador conectado) | uso do projeto | — | 0,25 crédito |
```

- A lista de fontes para a descrição do post (dados, estudos, páginas citadas na fala) é outra lista, em
  `saida/FONTES_post.md` — não confunda com a de imagens.

## 2. Voz: `edge-tts` em inglês, ~173 palavras/min

Vozes candidatas (ouça 1 frase de cada; escolha com o usuário ou siga a preferência dele): `en-US-GuyNeural`
(documental, calmo), `en-GB-RyanNeural` (sóbrio), `en-US-ChristopherNeural` (mais grave), `en-GB-SoniaNeural`,
`en-US-AriaNeural`. Para outros idiomas, use a voz do idioma (ex.: `pt-BR-AntonioNeural`) e lembre que o texto na
tela depende de fonte no kit.

Passos no Colab (com `mvpy` apontando para o venv-motion, onde `edge-tts` está instalado):

1. `roteiro.txt`: **uma linha = um parágrafo falado**; linhas em branco são ignoradas; linhas que começam com
   `## ` marcam mudança de ato (não são faladas; viram pausa maior).
2. Gere um mp3 por parágrafo e monte `audio/narracao.wav` com silêncios de 0,25–0,35 s entre parágrafos e
   0,45–0,6 s entre atos (alinha com respiros/cartelas).
3. Meça e ajuste: `transcrever.py` → `palavras ÷ (duração/60)`; alvo **165–180 ppm** (refs 172,4 e 172,9). Se
   estiver baixo, suba `RATE` em +4% (ex.: `+10%` → `+14%`), apague `audio/blocos/` e regenere. O `--rate` do
   edge-tts costuma dar ~150–160 ppm no `+0%`; `+8%` a `+15%` é a faixa prática para chegar a ~170.
4. `audio/narracao.wav`: 16 kHz, mono, 16 bits (o `transcrever.py` converte de novo para 16 kHz de qualquer
   forma).

Script pronto (Colab, salve como `gerar_voz.py` na pasta do projeto; rode com `mvpy gerar_voz.py`):

```python
#!/usr/bin/env python3
"""roteiro.txt -> audio/narracao.wav (edge-tts por parágrafo + silêncios). Ao mudar VOZ/RATE, apague audio/blocos/."""
import asyncio, subprocess, sys
from pathlib import Path
import edge_tts

VOZ = "en-US-GuyNeural"
RATE = "+10%"          # ajuste até a transcrição medir 165–180 palavras/min
PITCH = "+0Hz"
PAUSA = 0.30           # s entre parágrafos
PAUSA_ATO = 0.55       # s em "## ..."
PROJ = Path(sys.argv[1] if len(sys.argv) > 1 else ".")

texto = (PROJ / "roteiro.txt").read_text(encoding="utf-8")
tmp = PROJ / "audio" / "blocos"
tmp.mkdir(parents=True, exist_ok=True)

def ff(args): subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)

sil_cache = {}
def silencio(seg):
    seg = round(seg, 3)
    if seg not in sil_cache:
        f = tmp / f"sil_{int(seg * 1000)}ms.wav"
        ff(["-f", "lavfi", "-i", "anullsrc=r=16000:cl=mono", "-t", f"{seg}", str(f)])
        sil_cache[seg] = f
    return sil_cache[seg]

lista, n = [], 0
for linha in texto.splitlines():
    s = linha.strip()
    if not s:
        continue
    if s.startswith("## "):
        lista.append(silencio(PAUSA_ATO)); continue
    n += 1
    mp3, wav = tmp / f"p{n:03d}.mp3", tmp / f"p{n:03d}.wav"
    if not mp3.exists():
        async def fala(t=s, dest=mp3):
            await edge_tts.Communicate(t, voice=VOZ, rate=RATE, pitch=PITCH).save(str(dest))
        asyncio.run(fala())
    ff(["-i", str(mp3), "-ac", "1", "-ar", "16000", str(wav)])
    lista += [wav.resolve(), silencio(PAUSA)]

lst = tmp / "lista.txt"
lst.write_text("\n".join(f"file '{p}'" for p in lista) + "\n", encoding="utf-8")
(PROJ / "audio").mkdir(exist_ok=True)
ff(["-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le", "-ar", "16000", "-ac", "1",
    str(PROJ / "audio" / "narracao.wav")])
print("ok:", PROJ / "audio" / "narracao.wav")
```

Se o `concat` reclamar de formatos, converta os wav com `-ar 16000 -ac 1 -c:a pcm_s16le` (já feito acima) ou
junte com `sox`/`pydub`; o resultado precisa ser um wav único com a duração total certa.

A fala do usuário (gravada) é sempre melhor que TTS quando existir; o roteiro em `roteiro.md` deve acompanhar a
voz final (o texto na tela sai da transcrição real, nunca do roteiro).

## 3. Som e mixagem

- O `render_longo.py` já chama o `mixar.py` da skill base no fim: narração + efeitos presos aos quadros do plano
  + trilha, com master a −14 LUFS. Padrão: `--trilha pad_documental` (pad sintetizado do plugin, sem crédito).
- Opções: `--sem-mix` (entrega só narração), `--trilha nenhuma` (idem), ou `--trilha "<nome>"` de uma pasta
  própria de músicas cadastrada na base (`EDITLABS_SONS` + `som_biblioteca.py`; ver `referencias/som.md` da
  skill motion-arquivo).
- Se só o áudio precisar de ajuste depois: `mvpy <motor>/ferramentas/mixar.py <projeto> saida/render_longo.mp4
  saida/longo_final.mp4 --trilha pad_documental` (o `render_longo.py` deixa `saida/render_longo.mp4` com a
  narração original já casada no vídeo).
- Trilha de fundo em vídeo longo: volume baixo e constante; nada de música que dispute com a voz. Os respiros e
  cartelas funcionam como "pontuação" também no som (uma pausa/impacto leve na cartela; o `mixar.py`/`som.py` já
  tem os efeitos sintetizados da base).
- Conferir no fim (Colab): `python3 <skill>/ferramentas/medir_referencia.py saida/longo_final.mp4` — ignore a
  parte de cortes (gráfico animado engana scene detection) e olhe `loudness`: alvo −14 LUFS (aceitável −16 a
  −13), true peak < −1 dBFS.

## 4. Tempo de render e orçamento no Colab (janela ~4 h)

Medido no demo de 26,37 s (791 quadros, 1080×1920, x264 preset slow, crf 14) em Colab CPU: 364 s ≈ **0,46 s por
quadro entregue** (≈ 1,4 s por estado da grade de 10 qps). O tempo cresce linear com a duração:

| duração | quadros (30 qps) | render estimado (0,46 s/q) | cauda extra no Colab | cabe em 4 h? |
| --- | --- | --- | --- | --- |
| 1 min | 1800 | ~14 min | setup/voz/trípticos | sim |
| 2 min | 3600 | ~28 min | idem | sim |
| 3 min | 5400 | ~41 min | idem | sim (piloto recomendado) |
| 5 min | 9000 | ~1 h 10 min | idem | sim, com folga |
| 10 min | 18000 | ~2 h 20 min | + 30–60 min | apertado: blocos no Drive, talvez 2 sessões |
| 15 min | 27000 | ~3 h 30 min | + 1 h | não confiável em uma sessão |
| 20 min | 36000 | ~4 h 35 min | + 1 h | não; usar 2+ sessões com blocos no Drive |

O `render_longo.py` mostra a estimativa no `--simular` e o tempo real por bloco; use os números reais do seu
runtime para recalcular (`--s-por-quadro`). Coisas que aumentam o tempo: `--crf` menor, `preset` já é `slow` no
motor, fotos grandes (redimensione antes), tipo de plano com máscaras pesadas. Coisas que não mudam o tempo:
tamanho da narração (o vídeo manda).

## 5. Setup do Colab (receita rápida) e persistência

> Em máquina normal (macOS/Linux/Windows), instale pelo `editlabs-setup` oficial do plugin (precisa de ffmpeg,
> yt-dlp, deno, Python 3.10–3.12). No Colab, a receita abaixo prepara só o necessário para `motion-arquivo` +
> esta skill (não instala os motores de corte/colagem).

```bash
# Célula 1 — motor e ambiente (uma vez por runtime; /content apaga quando a sessão cai; ~50 s)
git clone --depth 1 https://github.com/paullabs/edit-labs-ai /content/edit-labs-ai
mkdir -p /content/editlabs-data
python3 -m venv --without-pip /content/editlabs-data/venv-motion
python3 -m pip --python /content/editlabs-data/venv-motion install -q --upgrade pip
V=/content/editlabs-data/venv-motion/bin
$V/pip install -q "numpy>=1.24,<2.3" "opencv-python>=4.8" "Pillow>=10.0" "faster-whisper>=1.1" "av<19" edge-tts youtube-transcript-api
printf '#!/bin/sh\nexec /content/editlabs-data/venv-motion/bin/python "$@"\n' > /usr/local/bin/mvpy
chmod +x /usr/local/bin/mvpy
ffmpeg -version | head -1
```

- **Python 3.13 no Colab (27/12/2026) não tem `ensurepip`**: `python3 -m venv` sozinho falha ("ensurepip is not
  available"). Por isso a receita acima cria o venv com `--without-pip` e instala o pip com o pip do sistema via
  `--python`. Testado: setup completo em ~50 s; `numpy 2.2.6`, `opencv 5.1.0`, `Pillow 13.0.0`, `edge-tts` e
  `faster-whisper` funcionando.
- `av<19` evita conflito do faster-whisper com versões novas do PyAV; se o pip do Colab reclamar de `numpy` do
  sistema, o venv isola. A transcrição baixa o modelo `faster-whisper-large-v3-turbo` (~1,6 GB) na primeira vez.
- **O runtime pode reciclar e apagar `/content` no meio da sessão** (célula vazia, `mvpy` não encontrado, projeto
  some). Antes de cada etapa, confira `Path('/content/moth_demo').exists()`; se sumiu, refaça a célula 1 e
  re-baixe projeto/assets. O link do tmpfiles expira (~1 h): se o zip da skill não baixar, gere outro upload.
- A skill na Colab: copie a pasta `motion-arquivo-longo` para o Drive (ex.: `MyDrive/editlabs_skills/`) e chame
  `mvpy /content/drive/MyDrive/editlabs_skills/motion-arquivo-longo/ferramentas/render_longo.py ...`; ou clone o
  repositório do projeto se você versionar a skill. O motor é achado sozinho em
  `/content/edit-labs-ai/plugins/edit-labs-ai/skills/motion-arquivo` (ou passe `--motor`).
- **Drive**: `from google.colab import drive; drive.mount('/content/drive')`. Guarde o projeto em
  `/content/drive/MyDrive/editlabs_projetos/<slug>` (ou copie antes/depois de cada etapa) e os blocos com
  `--blocos-dir /content/drive/MyDrive/editlabs_blocos/<slug>`. `/content` não sobrevive ao reset.
- **Celular**: ao terminar, baixe `saida/longo_final.mp4`, `LAUDO_fase4.md`, `relatorio_render_longo.json`,
  `FONTES.md`, `analise_plano.json` e 2–3 pranchas de tríptico para `/sdcard/Download/` e para
  `~/projects/<slug>/`. Arquivos de 10–20 min em 1080p podem ter 100–400 MB — confira o espaço e prefira Wi-Fi.
- Ferramentas que precisam do Colab: `render_longo.py` (render real), `transcrever.py` (faster-whisper),
  `triptico.py` (OpenCV/Pillow), `medir_referencia.py` (ffmpeg/ffprobe). Só stdlib, rodam no celular:
  `analisar_plano.py`, `extrair_referencia.py`, `render_longo.py --simular`.
