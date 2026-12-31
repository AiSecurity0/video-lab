---
name: greg-technical-3d
description: >-
  Greg Video Lab · Technical 3D (`technical-3d`): Short vertical 9:16 (1080×1920, 30 fps) com corte
  técnico em 3D — corpo fixo, peça móvel, contato e causa (switch de teclado, turbina, válvula, mola),
  câmera de estúdio, chamadas e setas; voz offline Kokoro + SFX + música opcionais. Use para "como
  funciona por dentro" em 3D, cutaway 3D, mecanismo técnico, switch/turbina/motor/mola, "technical 3D
  short", "vista explodida 3D". Só 9:16; motor Greg (Node). NÃO use para colagem 2D (colagem-camadas)
  nem 16:9 (motion-neon).
---

# Greg Video Lab · Technical 3D (`technical-3d`)

Motor **Greg Video Lab V2**: Node.js + Three.js (WebGL) + Chrome headless (`puppeteer-core`) + ffmpeg, com áudio local em Python (Kokoro ONNX offline, SFX e música sintetizados). **Rode dentro do Google Colab**, como os outros estilos do pacote.

```bash
# 1ª vez na sessão do Colab (instala Node 22, Chrome, deps JS e Kokoro ~354 MB; leva alguns minutos)
bash /content/video-lab/colab/setup_greg_colab.sh
# em toda sessão, antes de trabalhar:
source /content/video-lab/.colab_env.sh
cd "$GREG_ROOT"     # /content/video-lab/greg-video-lab — todos os comandos npm/sound rodam daqui
```

- Se o setup já rodou nesta sessão (existem `node_modules/three` e `.venv/bin/python` em `/content/video-lab/greg-video-lab`), pule o `setup` e faça só `source` + `cd`.
- **No Colab use sempre `--cpu` em `still`, `check` e `render`** (ex.: `npm run lab -- render <slug> --width 1080 --cpu`): o Colab não tem GPU e o Chrome usa WebGL por software (SwiftShader).
- **Só 9:16** (1080×1920, 30 fps; duração = `timeline.duration`, tipicamente 15–20 s). Para 16:9 use os estilos Python (`motion-neon`, `motion-arquivo-longo`…).
- Conferir: `bash /content/video-lab/colab/verificar_greg_colab.sh` ou `npm run lab -- doctor && npm run sound -- doctor --offline`.
- Manual oficial completo: `.opencode/skills/greg-video-lab/SKILL.md` e `references/{runtime,audio}.md` (na mesma pasta). Este arquivo resume o fluxo; siga-o.

## Fluxo

1. **Escolher** (se estilo, legendas ou som ainda em aberto): no Colab não há navegador gráfico para `npm run choose` — mostre a galeria `/content/video-lab/greg-video-lab/assets/styles.jpg` (copie para o PC e abra, se puder; ou passe o caminho de `STYLES.html`) e pergunte com a ferramenta `question`: legendas (`off|on|srt|both`)? som (`voice`, `effects`, `music`, combinações, ou silêncio)? tema? Nunca escolha sozinho. (O estilo já está fixado neste SKILL: `technical-3d`.)
2. **Criar**: `npm run lab -- new technical-3d <slug>` (copia o template para `examples/<slug>.js`; nunca edite os demos) e `npm run lab -- captions <slug> <modo>`.
3. **Roteiro**: como se fala — frase curta, uma ideia por respiração, comece pelo que se vê, diga o que se move, por que e o que acontece depois. Sem hype nem palavras difíceis. Confira fatos/números. `timeline.events` são os mesmos tempos da animação e do som.
4. **Animar**: edite `examples/<slug>.js`. Cada pose depende só de `t` em segundos (nunca delta nem relógio); desenhe o fundo sempre; 1080×1920 lógicos, 30 fps, quadro 0 incluído, último quadro em `duration - 1/30`. Helpers de `../components/` (assinaturas em `references/runtime.md`): `motion.js` (`ramp`, `gate`, `track`, `seed`), `lighting/studio.js` (`studio(c,{exposure})`, `s.draw({height,yaw,pitch,y}, {focus,blur})`), `geometry/parts.js` (`group`, `material`, `box`, `cyl`, `profile`), `typography/draw.js` (`type`, `layer`; fontes DM, Outfit, Mono, SerifLab), `transitions/masks.js` (`rise`, `iris`), `maps/route.js` (`itinerary(stops,legs).at(t)`).
5. **Som** (só as camadas escolhidas): `npm run sound -- init <slug> --layers voice,effects,music` (UMA vez, só as camadas escolhidas), edite `audio/projects/<slug>.json`, rode `npm run sound -- voice <slug> --offline` e leia `renders/audio/<slug>/timing.json`; encurte a fala ou mova eventos se não couber (nunca corte a fala para caber). Vozes Kokoro: `educational` (US mulher), `documentary` (UK homem), `energetic` (US homem; comece em 1.08), `commercial` (US mulher), `technical` (UK mulher). Comece efeitos em −16 dB; um impacto por contato. Detalhes em `references/audio.md`; `npm run sound -- suggest <slug>` sugere cues. Sem som → pule os comandos de som.
6. **Conferir**: `npm run lab -- still <slug> 0,2,5 --width 540 --cpu` (tempos válidos), `npm run lab -- check <slug> --width 540 --cpu`; renderize `npm run lab -- render <slug> --width 720 --cpu` e `npm run lab -- sheet <slug> --width 720`; olhe a folha, corrija colisões/legibilidade. Para entrega, repita com `--width 1080 --cpu`.
7. **Master com som**: `npm run sound -- build <slug> --width 1080 --offline` e `npm run sound -- verify <slug> --width 1080 --offline`. Saídas em `renders/`: `<slug>-narrated.mp4` (com voz), `<slug>-scored.mp4` (música sem voz), `<slug>-design.mp4` (só efeitos); sem som → `<slug>-1080.mp4`.
8. **Entregar**: copie o mp4 final, uma capa (`still` em 1080 com `--cpu`), a folha de QA (`sheet`), `FONTES.md` e `LAUDO.md` para `/content/<slug>/saida/` e **salve fora do `/content`** (Google Drive em `/content/drive/MyDrive/video-lab_saidas/<slug>/` ou download/`files.download`); se o agente tiver acesso ao PC do usuário (OpenCode + colab-mcp), copie também para `/home/haxshadow/Desktop/Ai-test/projects/<slug>/saida/`. Créditos: engine e assets Greg Video Lab (fontes @fontsource OFL; dados Natural Earth domínio público; voz Kokoro local; SFX/música gerados localmente) — ver `/content/video-lab/greg-video-lab/THIRD-PARTY-NOTICES.md`. Responda ao usuário em **bengali** com caminhos, formato, duração e camadas de som.

## Referência oficial — Technical 3D (`technical-3d`)

Style ID `technical-3d`. Example command `npm run lab -- new technical-3d valve`. The generated file contains a complete telescoping strut. Keep the studio and replace the two parts and their motion together.

- Sketch the fixed body, moving driver, follower and exact contact position. Use one travel variable and a separate temporary spread. Seat the parts before showing cause and effect.
- Put the hinge at the group origin. Cut away only foreground panels. Call `s.draw(pose)` before `s.project(part,[x,y,z])`. Leader anchors should be visible on the near face. Keep the action in focus.
- For a keyboard variant start with a copy of `examples/switch.js`. Change the cap color, legend, number of turns, headline and camera yaw there. Adjust part shape in `styles/technical-3d/switch.js` or shot beats in `styles/technical-3d/scene.js`. For a new design use a local copy or your own factory.
- Verify fit at rest, half and full travel. Look at `styles/technical-3d/stack.jpg` for label spacing or `contact.jpg` in that folder for the close-up. More in that style’s `GUIDE.md`.
- For a rotating assembly, study `examples/turbofan.js` and just the relevant `styles/technical-3d/turbofan-*.js` file. The four files split the geometry, motion, callouts and airflow. `audio/projects/turbofan.json` links each effect to a beat and keeps the narrator clear. Copy any file you change for a new topic.

## Exemplos e guia

- `examples/switch.js` (switch de teclado), `examples/turbofan.js` (turbina); template `new technical-3d` (válvula/estruta telescópica).
- Guia visual: `styles/technical-3d/GUIDE.md`, `styles/technical-3d/switch.js`, `scene.js`, `turbofan-*.js`; imagens `stack.jpg`, `contact.jpg`; `audio/projects/turbofan.json`.
