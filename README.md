# video-lab

Pacote único com **17 skills de produção de vídeo** (16 estilos + 1 guia) para agentes de IA (OpenCode, Claude Code, Codex…). **Tudo roda no Google Colab** — o PC do usuário não precisa de instalação.

## Comece por aqui

| Arquivo | Para quê |
| --- | --- |
| **`COLAB.ipynb`** | Notebook pronto do Colab: rode as células **1 → 2 → 2b → 3**. |
| **`LEIA.md`** | Guia completo em **bengali**: mapa da pasta, os 17 skills, qual estilo faz qual vídeo e como pedir. |
| **`SKILL.md`** | Mapa do agente (português): tabela dos estilos, árvore de decisão, regras, ambiente, checklist. |
| **`skills/<estilo>/SKILL.md`** | Manual de cada estilo (leia o escolhido inteiro). |
| `colab/setup_colab.sh` | Célula 2: 3 venvs Python (`venv-motion`, `venv-corte`, `venv-colagem`) para os estilos Python. |
| `colab/setup_greg_colab.sh` | Célula 2b: motor **Greg Video Lab** no Colab (Node 22.14, Chrome, `npm ci`, `.venv` + Kokoro offline ~354 MB). |
| `colab/verificar_colab.sh` + `colab/verificar_greg_colab.sh` | Célula 3: confere tudo (**TUDO PRONTO** + **GREG PRONTO**). |

## Os 17 skills

- **Python/Colab (10 estilos + guia):** `motion-neon` (16:9 dark neon), `motion-arquivo`, `motion-arquivo-longo`, `explicador-vox`, `colagem-camadas`, `colagem-historia`, `corte-viral`, `decupagem-inteligente`, `motion-vox`, `time-motion` + `edit-labs-ai`.
- **Greg Video Lab (6 estilos, 9:16 1080×1920, motor em `greg-video-lab/`):** `greg-relief-map` (mapas 3D de relevo), `greg-action-short` (3D Shorts), `greg-technical-3d` (corte técnico 3D), `greg-product-motion` (filme de produto), `greg-documentary-map` (rota documentária), `greg-geo-short` (globo e voos).

## Fluxo de uma sessão (Colab)

1. Suba `video-lab.zip` para `/content/` (ou `MyDrive/`).
2. Rode `COLAB.ipynb`: células **1 → 2 → 2b → 3**.
3. Peça ao agente: *"Leia `/content/video-lab/LEIA.md`/`SKILL.md` e faça…"* — ele escolhe o estilo, pergunta o que falta, renderiza e valida.
4. Guarde os entregáveis **fora do `/content`** (Drive/download): em `/content/<slug>/saida/` ficam mp4, capa, QA, `FONTES.md`, `LAUDO.md`.

Detalhes de cada estilo e exemplos de pedido: **`LEIA.md`**.
