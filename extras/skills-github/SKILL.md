---
name: skills-github
description: >-
  Traz e atualiza no celular as skills do plugin "edit-labs-ai" publicadas no GitHub
  (github.com/paullabs/edit-labs-ai): colagem-camadas, colagem-historia, corte-viral, decupagem-inteligente,
  edit-labs-ai, explicador-vox, motion-arquivo, motion-vox, time-motion. Clona o repo (ou baixa o zip do
  codeload se não houver git), instala cada skill em ~/.config/opencode/skills/ e opcionalmente gera um zip
  único. Use quando o usuário pedir "baixar as skills do GitHub", "trazer as skills do edit-labs-ai de novo",
  "atualizar as skills do GitHub", "instalar skills do repositório", "github theke skill download koro",
  "skills gulu update koro", "konta skill ache GitHub e", "zipa todas as skills", ou quando alguma skill do
  plugin editar-vídeo (motion-arquivo, explicador-vox, corte-viral...) não estiver instalada.
  NÃO é o motor de vídeo em si — é o sincronizador das skills do repo.
---

> **video-lab · nota:** utilitário opcional do pacote `video-lab/` (não é estilo de vídeo). Pasta deste utilitário: `extras/skills-github/`. Mapa geral do pacote: `../../SKILL.md`.


# skills-github — sincronizar as skills do edit-labs-ai (GitHub)

Script: `ferramentas/sync_skills.py` (Python 3 puro; usa `git clone --depth 1 --branch main` e, se o git
falhar, baixa `codeload.github.com/.../zip/refs/heads/main` e extrai com `zipfile`).
Destino padrão: `~/.config/opencode/skills/` (neste celular:
`/data/user/0/ai.antigem/files/home/.config/opencode/skills/`).

## O que o repo traz (9 skills)

| skill | pasta no repo |
| --- | --- |
| `edit-labs-ai` | `plugins/edit-labs-ai/skills/edit-labs-ai` (porta de entrada) |
| `motion-arquivo` | `plugins/edit-labs-ai/skills/motion-arquivo` (documentário de arquivo 9:16) |
| `explicador-vox` | `plugins/edit-labs-ai/skills/explicador-vox` |
| `motion-vox` | `plugins/edit-labs-ai/skills/motion-vox` (~105 MB de assets PNG — o grosso do download) |
| `time-motion` | `plugins/edit-labs-ai/skills/time-motion` |
| `corte-viral` | `plugins/edit-labs-ai/skills/corte-viral` |
| `decupagem-inteligente` | `plugins/edit-labs-ai/skills/decupagem-inteligente` |
| `colagem-camadas` | `plugins/edit-labs-ai/skills/colagem-camadas` |
| `colagem-historia` | `plugins/edit-labs-ai/skills/colagem-historia` |

## Comandos (rodar no celular, sem Colab)

```bash
S=~/.config/opencode/skills/skills-github/ferramentas/sync_skills.py
python3 $S --listar                    # só mostra as skills do repo e o tamanho de cada uma
python3 $S                             # baixa e instala TODAS em ~/.config/opencode/skills/
python3 $S --so motion-arquivo,explicador-vox   # instala só algumas
python3 $S --ref main                  # branch/tag/commit (o repo também tem branch "sem-higgsfield-e-windows")
python3 $S --zip /sdcard/Download/skills-editlabs.zip   # instala e zipa as instaladas
python3 $S --sem-instalar --zip /sdcard/Download/skills-editlabs.zip   # só zipa (sem instalar)
```

- `--repo https://github.com/USUARIO/REPO.git` troca o repositório; `--destino /caminho` troca o destino.
- O clone inteiro (com `.git`) passa de 250 MB; usar `--depth 1` (o default do script) e apagar a pasta
  temporária no fim (também default). O binário não é baixado de novo: o script só re-copia as skills.
- Cada skill é substituída inteira (rm + copytree) — não mistura arquivos velhos.
- Após instalar, as skills ficam visíveis ao OpenCode na próxima sessão; para conferir:
  `ls ~/.config/opencode/skills`.

## Observações

- As skills do repo foram escritas para o plugin Claude Code (`paullabs/edit-labs-ai`); o conteúdo de cada
  `SKILL.md` continua legível e utilizável aqui. Ferramentas pesadas delas (render, ffmpeg, motores) rodam no
  Colab, como descrito dentro de cada skill — o celular só guarda os arquivos.
- `motion-neon` (dark neon 16:9) NÃO vem do GitHub: é a skill local irmã desta pasta, feita neste projeto.
- Medido neste celular (wi-fi normal): `git clone --depth 1` leva **~3 min 15 s** e o repo raso ocupa ~190 MB
  em `/data/.../tmp` (apagado no fim); as 9 skills somam ~135 MB (só `motion-vox` tem ~110 MB de PNGs).
  O `zip --zip` das 9 fica em ~131 MB. Se o clone estourar tempo limite, rode pelo terminal/background ou
  use o fallback codeload (`--sem-instalar` não ajuda aqui; o fallback entra sozinho se o git falhar).
- Para gerar um zip único com TODAS as skills instaladas (GitHub + locais), zipar
  `~/.config/opencode/skills/` inteiro como pasta raiz: `cd ~/.config/opencode && zip -rq skills.zip skills`.
  O zip "tudo junto" entregue ao usuário fica em `/sdcard/Download/opencode-skills-all.zip` (e cópia em
  `~/projects/opencode-skills-all.zip`), com raiz `skills/` (extrair em `~/.config/opencode/`).
