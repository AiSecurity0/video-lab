---
name: greg-action-short
description: >-
  Greg Video Lab · 3D Shorts (`action-short`): Short vertical 9:16 (1080×1920, 30 fps) com objeto 3D em
  palco de estúdio (bolas, dominós, bicicleta), close na causa escondida e replay; voz offline Kokoro +
  SFX + música opcionais. Use para short 3D, vídeo vertical 3D, "por que a bola…", "como funciona…" em 3D,
  estilo Zack D Films, 3D explainer, "3D short". Motor Greg (Node + Three.js + Chrome), só 9:16.
  NÃO use para explainer 16:9 (motion-neon) nem colagem 2D.
---

# Greg Video Lab · 3D Shorts (`action-short`)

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

1. **Escolher** (se estilo, legendas ou som ainda em aberto): no Colab não há navegador gráfico para `npm run choose` — mostre a galeria `/content/video-lab/greg-video-lab/assets/styles.jpg` (copie para o PC e abra, se puder; ou passe o caminho de `STYLES.html`) e pergunte com a ferramenta `question`: legendas (`off|on|srt|both`)? som (`voice`, `effects`, `music`, combinações, ou silêncio)? tema? Nunca escolha sozinho. (O estilo já está fixado neste SKILL: `action-short`.)
2. **Criar**: `npm run lab -- new action-short <slug>` (copia o template para `examples/<slug>.js`; nunca edite os demos) e `npm run lab -- captions <slug> <modo>`.
3. **Roteiro**: como se fala — frase curta, uma ideia por respiração, comece pelo que se vê, diga o que se move, por que e o que acontece depois. Sem hype nem palavras difíceis. Confira fatos/números. `timeline.events` são os mesmos tempos da animação e do som.
4. **Animar**: edite `examples/<slug>.js`. Cada pose depende só de `t` em segundos (nunca delta nem relógio); desenhe o fundo sempre; 1080×1920 lógicos, 30 fps, quadro 0 incluído, último quadro em `duration - 1/30`. Helpers de `../components/` (assinaturas em `references/runtime.md`): `motion.js` (`ramp`, `gate`, `track`, `seed`), `lighting/studio.js` (`studio(c,{exposure})`, `s.draw({height,yaw,pitch,y}, {focus,blur})`), `geometry/parts.js` (`group`, `material`, `box`, `cyl`, `profile`), `typography/draw.js` (`type`, `layer`; fontes DM, Outfit, Mono, SerifLab), `transitions/masks.js` (`rise`, `iris`), `maps/route.js` (`itinerary(stops,legs).at(t)`).
5. **Som** (só as camadas escolhidas): `npm run sound -- init <slug> --layers voice,effects,music` (UMA vez, só as camadas escolhidas), edite `audio/projects/<slug>.json`, rode `npm run sound -- voice <slug> --offline` e leia `renders/audio/<slug>/timing.json`; encurte a fala ou mova eventos se não couber (nunca corte a fala para caber). Vozes Kokoro: `educational` (US mulher), `documentary` (UK homem), `energetic` (US homem; comece em 1.08), `commercial` (US mulher), `technical` (UK mulher). Comece efeitos em −16 dB; um impacto por contato. Detalhes em `references/audio.md`; `npm run sound -- suggest <slug>` sugere cues. Sem som → pule os comandos de som.
6. **Conferir**: `npm run lab -- still <slug> 0,2,5 --width 540 --cpu` (tempos válidos), `npm run lab -- check <slug> --width 540 --cpu`; renderize `npm run lab -- render <slug> --width 720 --cpu` e `npm run lab -- sheet <slug> --width 720`; olhe a folha, corrija colisões/legibilidade. Para entrega, repita com `--width 1080 --cpu`.
7. **Master com som**: `npm run sound -- build <slug> --width 1080 --offline` e `npm run sound -- verify <slug> --width 1080 --offline`. Saídas em `renders/`: `<slug>-narrated.mp4` (com voz), `<slug>-scored.mp4` (música sem voz), `<slug>-design.mp4` (só efeitos); sem som → `<slug>-1080.mp4`.
8. **Entregar**: copie o mp4 final, uma capa (`still` em 1080 com `--cpu`), a folha de QA (`sheet`), `FONTES.md` e `LAUDO.md` para `/content/<slug>/saida/` e **salve fora do `/content`** (Google Drive em `/content/drive/MyDrive/video-lab_saidas/<slug>/` ou download/`files.download`); se o agente tiver acesso ao PC do usuário (OpenCode + colab-mcp), copie também para `/home/haxshadow/Desktop/Ai-test/projects/<slug>/saida/`. Créditos: engine e assets Greg Video Lab (fontes @fontsource OFL; dados Natural Earth domínio público; voz Kokoro local; SFX/música gerados localmente) — ver `/content/video-lab/greg-video-lab/THIRD-PARTY-NOTICES.md`. Responda ao usuário em **bengali** com caminhos, formato, duração e camadas de som.

## Referência oficial — 3D Shorts (`action-short`)

`npm run lab -- new action-short NAME` gives a complete domino chain. For stacked balls see `examples/bounce.js`. Use an object the viewer already knows. Show the surprising question immediately, move in for the hidden cause, then replay the same action quickly.

- Rewrite `build(scene)` to make the subject using groups, boxes, cylinders and curved surfaces. Put each origin on its hinge, edge or contact point. Model a real set with a bright cyan background, a floor, shadows and a few scale cues.
- Rewrite `pose(parts,u)`. Compute both sides of contact from the same parameter. A moving part should touch the other before it starts moving. Assign the full state for any u.
- Map the event times in `timeline.events` onto u with `track`. Change the normal and replay rows together. `s.draw` accepts a camera pose with height, yaw, pitch and target x/y/z. Follow the action with one close-up and one wider angle. Use a short arrow only when direction is hard to see.
- Say what hits, bends, slides or stops in everyday words. Let sound give contact its weight. Reuse `mechanical_click`, `felt_tap` or `rubber_bounce` on the actual impact. Verify one frame before, at and after contact.
- For a completely different interaction keep the camera and renderer, replace the model, motion and shot events. Avoid transplanting ball or domino physics to another subject. See `styles/action-short/GUIDE.md`.
- For a move from an object into its mechanism, look at `examples/freehub.js`. Start with the timeline and select only the relevant modeling or cutaway function. Coasting clicks in `audio/projects/freehub.json` use the same tooth events.

## Exemplos e guia

- `examples/bounce.js` (bolas que quicam), `examples/freehub.js` (mecanismo de catraca dentro do cubo); template `new action-short` (dominós).
- Guia visual: `styles/action-short/GUIDE.md` + imagens `.jpg` da pasta.
