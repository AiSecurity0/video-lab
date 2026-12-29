# motion-arquivo-longo

Skill irmã da `motion-arquivo` para **vídeo longo** (1–5+ min, até 10–20 min em blocos) no mesmo motor de
documentário em papel da Família A (1080×1920, 30 qps, grade de 10 qps). Ela não troca o motor: acrescenta régua
de ritmo longo, arquitetura em atos, validador de plano, render em blocos resumível, medição de referência do
YouTube e documentação de língua/voz/Colab.

> **Limite principal:** o motor `motion-arquivo` é **9:16 vertical**. As duas referências fornecidas são 16:9 de
> YouTube (21–25 min, gráficos neon em fundo escuro). Esta skill usa delas só a régua de **estrutura, ritmo e
> narração** — não o enquadramento nem o visual. Para 16:9 de verdade seria preciso um motor horizontal novo.

## O que vem aqui

| arquivo | o que faz | roda onde |
| --- | --- | --- |
| `SKILL.md` | guia principal (gatilhos, regras do longo, pipeline 0–5, Colab, portões) | leitura |
| `ferramentas/analisar_plano.py` | valida grade, buracos, ritmo, eventos, corridas de tipo, capítulos, âncoras | qualquer Python 3 (stdlib) |
| `ferramentas/render_longo.py` | render em blocos de `render.py`, concat, narração original, `mixar.py` | Colab/desktop com o motor + ffmpeg/ffprobe |
| `ferramentas/extrair_referencia.py` | link do YouTube → duração, capítulos, transcrição, palavras/min, gancho | qualquer Python 3 + internet |
| `ferramentas/medir_referencia.py` | mp4 local → resolução/fps/aspecto, cortes (scene), loudness | Colab/desktop (ffmpeg + ffprobe) |
| `exemplo/plano_longo_exemplo.json` | plano de 30 s (14 planos, 2 capítulos, 3 âncoras) | teste |
| `referencias/formato-longo.md` | arquitetura de atos, esqueleto de 16 capítulos, números de ritmo, roteiro | leitura |
| `referencias/referencia-link.md` | como medir um link, o que as 2 referências ensinaram, política de mídia | leitura |
| `referencias/medicao-referencias.json` | números das 2 referências (sem transcrição nem mídia) | leitura |
| `referencias/assets-e-som.md` | `FONTES.md`, `edge-tts` por parágrafo, som, setup do Colab, tempos | leitura |
| `referencias/laudo-longo.md` | bloco L1–L6 do laudo do Diretor + QA de entrega | leitura |

## As duas referências medidas (régua)

| | ARTEX Explained (2RFRbROLYE8) | NemesIIS (JA3AUebaKKM) |
| --- | --- | --- |
| duração | 21:34 (1294 s) | 24:46 (1486 s) |
| capítulos | 16 · média 80,9 s (61–128) | 16 · média 92,9 s (56–141) |
| palavras / ppm | 3718 · 172,4 | 4281 · 172,9 |
| gancho (30 s / 60 s) | 97 / 184 palavras | 94 / 182 palavras |
| formato | 16:9, gráficos neon em fundo escuro | idem, mesmo canal |

Números completos e títulos (para lembrar as funções, **não copiar**) em `referencias/referencia-link.md`.

## Uso rápido

### 1. Analisar um plano

```bash
python3 ferramentas/analisar_plano.py exemplo/plano_longo_exemplo.json
python3 ferramentas/analisar_plano.py <projeto>/plano.json --json <projeto>/saida/analise_plano.json
```

`ERRO` → exit 1 (grade, buraco/sobreposição, capítulo/evento/âncora fora da grade). `AVISO` → exit 0; leia e
conserte ou justifique no laudo. O bloco `longo` esperado no `plano.json`:

```json
"longo": {
  "capitulos": [{"titulo": "1 · …", "inicio": 0}, {"titulo": "2 · …", "inicio": 2042}],
  "ancoras": [0, 692, 1412]
}
```

(quadros globais; `inicio % 3 == 2`, 0 no primeiro).

### 2. Render longo em blocos (Colab)

```bash
mvpy <skill>/ferramentas/render_longo.py <projeto> --chunk-s 30 --simular
mvpy <skill>/ferramentas/render_longo.py <projeto> --chunk-s 30 --trilha pad_documental \
     --blocos-dir /content/drive/MyDrive/editlabs_blocos/<slug>
```

- Divide em blocos de ~30 s **em início de plano**; chama o `render.py` do motor com `--de/--ate` por bloco;
  manifesto em `<blocos>/manifest.json`. Se a sessão cair, repita o comando: blocos prontos são reaproveitados.
- `--forcar` refaz todos; `--apagar-blocos` limpa no fim; `--sem-mix` não chama o `mixar.py`; `--nome X.mp4`
  escolhe o nome final; `--ate-quadro N` faz pré-visualização parcial (sem mixagem); `--motor DIR` aponta a
  skill `motion-arquivo` (senão procura em `MOTION_ARQUIVO_SKILL`, no caminho do Colab e na pasta irmã).
- Saída: `saida/longo_final.mp4` + `saida/relatorio_render_longo.json`.
- Tempo: ~0,46 s/quadro no Colab CPU → 3 min ≈ 41 min, 5 min ≈ 1 h 10, 10 min ≈ 2 h 20, 20 min ≈ 4 h 35 (não
  cabe em uma janela de 4 h; use blocos no Drive e mais de uma sessão).

### 3. Medir um link de referência

```bash
python3 ferramentas/extrair_referencia.py "https://youtu.be/XXXX" -o <projeto>/referencia --lang en
# transcrição: pip install youtube-transcript-api  (ou --pylib <pasta>; opcional --guardar-transcricao)
# mp4 local (no Colab): python3 ferramentas/medir_referencia.py <projeto>/referencia.mp4 --limiar 0.20
```

Política: link é régua. Nunca baixe/copie mídia, título ou trecho de transcrição para o roteiro/entrega.

## Instalar no Colab (uma vez por runtime)

```bash
git clone --depth 1 https://github.com/paullabs/edit-labs-ai /content/edit-labs-ai
mkdir -p /content/editlabs-data
python3 -m venv /content/editlabs-data/venv-motion
V=/content/editlabs-data/venv-motion/bin
$V/pip install -q --upgrade pip
$V/pip install -q "numpy>=1.24,<2.3" "opencv-python>=4.8" "Pillow>=10.0" "faster-whisper>=1.1" "av<19" edge-tts youtube-transcript-api
printf '#!/bin/sh\nexec /content/editlabs-data/venv-motion/bin/python "$@"\n' > /usr/local/bin/mvpy
chmod +x /usr/local/bin/mvpy
```

Copie esta pasta de skill para o Drive (`MyDrive/editlabs_skills/motion-arquivo-longo`) e rode com
`mvpy /content/drive/MyDrive/.../ferramentas/render_longo.py ...`. Detalhes e script de voz em
`referencias/assets-e-som.md` §2 e §5.

## Testes rápidos (o que foi verificado ao empacotar)

- `python3 -m py_compile ferramentas/*.py` → ok (4 scripts).
- `analisar_plano.py exemplo/plano_longo_exemplo.json` → 0 erro(s), 0 aviso(s); 14 planos, 900 quadros, média
  2,14 s, 2 capítulos, 3 âncoras, gancho com 5 planos em 5 s.
- `analisar_plano.py` em um plano com defeitos plantados → ERROs de grade, buraco, evento e capítulo/âncora fora
  da grade (exit 1).
- `analisar_plano.py` no `plano.json` do demo 1826 (reel, sem `longo`) → exit 0 com avisos de ritmo de reel,
  corrida de `foto_pullout` e ausência de `longo`.
- `render_longo.py` com motor e ffmpeg/ffprobe **simulados por stubs** no celular: simulação; render completo;
  repetição reaproveitando os 3 blocos; parcial `--ate-quadro 300`; `--sem-mix`; `--forcar --apagar-blocos`; e
  caminhos de erro (sem motor, sem áudio). Ainda **não** foi rodado com o motor real (o Colab está sem setup).
- `extrair_referencia.py` nas duas referências (com `youtube_transcript_api` de `--pylib`): JA3AUebaKKM → 1486 s,
  16 capítulos, 4281 palavras, 172,9 ppm, gancho 47/94/182; 2RFRbROLYE8 → 1294 s, 16 capítulos, 3718 palavras,
  172,4 ppm, 51/97/184. Com `--sem-transcricao`: só metadados e capítulos.
- `medir_referencia.py`: --help, arquivo inexistente e ausência de ffprobe tratados; **não** testado com um mp4
  real (sem ffmpeg no celular; rodar no Colab).

## Limitações conhecidas

- Só 9:16 (1080×1920). 16:9 não é suportado por este motor.
- Fontes do kit (Instrument Serif + Inter) = só latim. Bengali/hindi/árabe etc. exigem fonte própria no kit do
  motor; sem isso, o padrão do projeto longo é **inglês** (ou português/espanhol).
- `medir_referencia.py` e os renderes reais precisam de Colab/desktop; o celular não tem ffmpeg/ffprobe/OpenCV.
- O tempo de render é do Colab CPU; `--s-por-quadro` permite recalibrar.
