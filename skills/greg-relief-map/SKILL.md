---
name: greg-relief-map
description: >-
  Greg Video Lab · Relief maps (`relief-map`): Short vertical 9:16 (1080×1920, 30 fps) com mapa 3D de
  relevo, câmera em coordenadas geográficas, fronteiras/países, rota/viagem, ícones e inset; voz offline
  Kokoro + SFX + música opcionais. Use para geografia, país/estado, "onde fica", comparação de território,
  rota de viagem, distância, "mapa 3D", "relevo", "relief map". Confira fronteiras, datas e fontes. Só 9:16;
  motor Greg (Node + Three.js + Chrome). NÃO use para globo/voos (greg-geo-short), rota esquemática
  (greg-documentary-map) nem 16:9 (motion-neon).
---

# Greg Video Lab · Relief maps (`relief-map`)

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

1. **Escolher** (se estilo, legendas ou som ainda em aberto): no Colab não há navegador gráfico para `npm run choose` — mostre a galeria `/content/video-lab/greg-video-lab/assets/styles.jpg` (copie para o PC e abra, se puder; ou passe o caminho de `STYLES.html`) e pergunte com a ferramenta `question`: legendas (`off|on|srt|both`)? som (`voice`, `effects`, `music`, combinações, ou silêncio)? tema? Nunca escolha sozinho. (O estilo já está fixado neste SKILL: `relief-map`.)
2. **Criar**: `npm run lab -- new relief-map <slug>` (copia o template para `examples/<slug>.js`; nunca edite os demos) e `npm run lab -- captions <slug> <modo>`.
3. **Roteiro**: como se fala — frase curta, uma ideia por respiração, comece pelo que se vê, diga o que se move, por que e o que acontece depois. Sem hype nem palavras difíceis. Confira fatos, números, datas e fronteiras. `timeline.events` são os mesmos tempos da animação e do som.
4. **Animar**: edite `examples/<slug>.js`. Cada pose depende só de `t` em segundos (nunca delta nem relógio); desenhe o fundo sempre; 1080×1920 lógicos, 30 fps, quadro 0 incluído, último quadro em `duration - 1/30`. Helpers de `../components/` (assinaturas em `references/runtime.md`): `motion.js` (`ramp`, `gate`, `track`, `seed`), `lighting/studio.js` (`studio(c,{exposure})`, `s.draw({height,yaw,pitch,y}, {focus,blur})`), `geometry/parts.js` (`group`, `material`, `box`, `cyl`, `profile`), `typography/draw.js` (`type`, `layer`; fontes DM, Outfit, Mono, SerifLab), `transitions/masks.js` (`rise`, `iris`), `maps/route.js` (`itinerary(stops,legs).at(t)`).
5. **Som** (só as camadas escolhidas): `npm run sound -- init <slug> --layers voice,effects,music` (UMA vez, só as camadas escolhidas), edite `audio/projects/<slug>.json`, rode `npm run sound -- voice <slug> --offline` e leia `renders/audio/<slug>/timing.json`; encurte a fala ou mova eventos se não couber (nunca corte a fala para caber). Vozes Kokoro: `educational` (US mulher), `documentary` (UK homem), `energetic` (US homem; comece em 1.08), `commercial` (US mulher), `technical` (UK mulher). Comece efeitos em −16 dB; um impacto por contato. Detalhes em `references/audio.md`; `npm run sound -- suggest <slug>` sugere cues. Sem som → pule os comandos de som.
6. **Conferir**: `npm run lab -- still <slug> 0,2,5 --width 540 --cpu` (tempos válidos), `npm run lab -- check <slug> --width 540 --cpu`; renderize `npm run lab -- render <slug> --width 720 --cpu` e `npm run lab -- sheet <slug> --width 720`; olhe a folha, corrija colisões/legibilidade. Para entrega, repita com `--width 1080 --cpu`.
7. **Master com som**: `npm run sound -- build <slug> --width 1080 --offline` e `npm run sound -- verify <slug> --width 1080 --offline`. Saídas em `renders/`: `<slug>-narrated.mp4` (com voz), `<slug>-scored.mp4` (música sem voz), `<slug>-design.mp4` (só efeitos); sem som → `<slug>-1080.mp4`.
8. **Entregar**: copie o mp4 final, uma capa (`still` em 1080 com `--cpu`), a folha de QA (`sheet`), `FONTES.md` e `LAUDO.md` para `/content/<slug>/saida/` e **salve fora do `/content`** (Google Drive em `/content/drive/MyDrive/video-lab_saidas/<slug>/` ou download/`files.download`); se o agente tiver acesso ao PC do usuário (OpenCode + colab-mcp), copie também para `/home/haxshadow/Desktop/Ai-test/projects/<slug>/saida/`. Créditos: engine e assets Greg Video Lab (fontes @fontsource OFL; dados Natural Earth domínio público; voz Kokoro local; SFX/música gerados localmente) — ver `/content/video-lab/greg-video-lab/THIRD-PARTY-NOTICES.md`. Responda ao usuário em **bengali** com caminhos, formato, duração e camadas de som.

## Referência oficial — Relief maps (`relief-map`)

Use `npm run lab -- new relief-map NAME`. Replace the island comparison with the subject’s own geography. For a trip see `examples/channel.js`. For a border or statistic see `examples/kingdom.js`. Keep `timeline.captionLook={style:'map'}`. Phrases should sound like a friend explaining the map.

- `camera` rows are `[seconds, longitude, latitude, pixelsPerLatitudeDegree, rollDegrees]`. Time may also be an event name or `['zoom',0.3]`. Use a 24–45 scale for context, 80–240 for a region, around 4.3 at latitude 0 for the world over a blue grid. Keep deep pushes short. The default detailed patch covers Europe. For southern Africa use `detail:{file:'south',bounds:[8,-48,44,-12]}`. World coverage is built in.
- Set `layers` back to front. Use `at` and `end` to control visibility. `geo:[lon,lat]` follows the terrain. `xy:[x,y]` stays on the screen. Region IDs come from `assets/regions.md`. Draw the outer country first, then the inner one.
- For a hook combine a two-line `ribbon` with a white hex `inset`. Supply an authorized `image:'photo.jpg'` from assets or draw with `paint(ctx,t)` inside ±142 px. Without a replacement the inset shows a train. Omit it if irrelevant. `icons` accepts plane, car, ship, bridge and train. Use only where they make sense.
- One action at a time. A dashed arrow finds the subject. A yellow `route` uses `path:[[lon,lat],…]` and `keys:[['depart',0],['arrival',1]]`. Use two pin labels at most. Don't let them cross subtitles. Check a middle frame in every camera move.
- Cross-check distances, dates and borders. Cite sources in project notes. Keep arrows and conceptual routes clearly illustrative. No channel clips, logos or pasted scripts. Visual guide in `styles/relief-map/GUIDE.md`.
- For scale distortion and a globe reveal, see `examples/greenland.js`. Use `styles/relief-map/mercator.js` for projection or `components/maps/trail.js` for a measured arc. Read the relevant functions only.

## Exemplos e guia

- `examples/channel.js` (viagem), `examples/kingdom.js` (fronteira/estatística), `examples/greenland.js` (escala/globo); template `new relief-map` (comparação de ilhas).
- Guia visual: `styles/relief-map/GUIDE.md` + imagens da pasta; `assets/regions.md` para IDs de regiões; `styles/relief-map/mercator.js`.
