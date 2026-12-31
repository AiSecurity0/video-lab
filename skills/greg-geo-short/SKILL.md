---
name: greg-geo-short
description: >-
  Greg Video Lab · Globe & flights (`geo-short`): Short vertical 9:16 (1080×1920, 30 fps) sobre a forma
  da Terra — globo 3D, arcos de voo, troca de projeção, distância entre cidades, "por que o voo parece
  curto"; voz offline Kokoro + SFX + música opcionais. Use para "linha reta no mapa", "rota mais curta",
  "voos", "globo", "lat/long", "distância entre cidades", "geo short". Use distância esférica aproximada;
  nunca milhagem real. Só 9:16; motor Greg (Node). NÃO use para relevo/países (greg-relief-map) nem 16:9
  (motion-neon).
---

# Greg Video Lab · Globe & flights (`geo-short`)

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

1. **Escolher** (se estilo, legendas ou som ainda em aberto): no Colab não há navegador gráfico para `npm run choose` — mostre a galeria `/content/video-lab/greg-video-lab/assets/styles.jpg` (copie para o PC e abra, se puder; ou passe o caminho de `STYLES.html`) e pergunte com a ferramenta `question`: legendas (`off|on|srt|both`)? som (`voice`, `effects`, `music`, combinações, ou silêncio)? tema? Nunca escolha sozinho. (O estilo já está fixado neste SKILL: `geo-short`.)
2. **Criar**: `npm run lab -- new geo-short <slug>` (copia o template para `examples/<slug>.js`; nunca edite os demos) e `npm run lab -- captions <slug> <modo>`.
3. **Roteiro**: como se fala — frase curta, uma ideia por respiração, comece pelo que se vê, diga o que se move, por que e o que acontece depois. Sem hype nem palavras difíceis. Confira fatos/números. `timeline.events` são os mesmos tempos da animação e do som.
4. **Animar**: edite `examples/<slug>.js`. Cada pose depende só de `t` em segundos (nunca delta nem relógio); desenhe o fundo sempre; 1080×1920 lógicos, 30 fps, quadro 0 incluído, último quadro em `duration - 1/30`. Helpers de `../components/` (assinaturas em `references/runtime.md`): `motion.js` (`ramp`, `gate`, `track`, `seed`), `lighting/studio.js` (`studio(c,{exposure})`, `s.draw({height,yaw,pitch,y}, {focus,blur})`), `geometry/parts.js` (`group`, `material`, `box`, `cyl`, `profile`), `typography/draw.js` (`type`, `layer`; fontes DM, Outfit, Mono, SerifLab), `transitions/masks.js` (`rise`, `iris`), `maps/route.js` (`itinerary(stops,legs).at(t)`).
5. **Som** (só as camadas escolhidas): `npm run sound -- init <slug> --layers voice,effects,music` (UMA vez, só as camadas escolhidas), edite `audio/projects/<slug>.json`, rode `npm run sound -- voice <slug> --offline` e leia `renders/audio/<slug>/timing.json`; encurte a fala ou mova eventos se não couber (nunca corte a fala para caber). Vozes Kokoro: `educational` (US mulher), `documentary` (UK homem), `energetic` (US homem; comece em 1.08), `commercial` (US mulher), `technical` (UK mulher). Comece efeitos em −16 dB; um impacto por contato. Detalhes em `references/audio.md`; `npm run sound -- suggest <slug>` sugere cues. Sem som → pule os comandos de som.
6. **Conferir**: `npm run lab -- still <slug> 0,2,5 --width 540 --cpu` (tempos válidos), `npm run lab -- check <slug> --width 540 --cpu`; renderize `npm run lab -- render <slug> --width 720 --cpu` e `npm run lab -- sheet <slug> --width 720`; olhe a folha, corrija colisões/legibilidade. Para entrega, repita com `--width 1080 --cpu`.
7. **Master com som**: `npm run sound -- build <slug> --width 1080 --offline` e `npm run sound -- verify <slug> --width 1080 --offline`. Saídas em `renders/`: `<slug>-narrated.mp4` (com voz), `<slug>-scored.mp4` (música sem voz), `<slug>-design.mp4` (só efeitos); sem som → `<slug>-1080.mp4`.
8. **Entregar**: copie o mp4 final, uma capa (`still` em 1080 com `--cpu`), a folha de QA (`sheet`), `FONTES.md` e `LAUDO.md` para `/content/<slug>/saida/` e **salve fora do `/content`** (Google Drive em `/content/drive/MyDrive/video-lab_saidas/<slug>/` ou download/`files.download`); se o agente tiver acesso ao PC do usuário (OpenCode + colab-mcp), copie também para `/home/haxshadow/Desktop/Ai-test/projects/<slug>/saida/`. Créditos: engine e assets Greg Video Lab (fontes @fontsource OFL; dados Natural Earth domínio público; voz Kokoro local; SFX/música gerados localmente) — ver `/content/video-lab/greg-video-lab/THIRD-PARTY-NOTICES.md`. Responda ao usuário em **bengali** com caminhos, formato, duração e camadas de som.

## Referência oficial — Globe & flights (`geo-short`)

`npm run lab -- new geo-short NAME` starts with Cape Town to Perth. See `examples/pacific.js` for a date-line crossing. This style is for the shape of the Earth or city pairs. For colored countries and tilted terrain use relief-map.

- Use `[label, latitude, longitude]` endpoints. Keep geographic names short. Replace both endpoints and the hook, comparison, explanation, baseline, highlight and legend. Check the claim for these endpoints before writing it. A straight map segment can also be shortest on some routes.
- Keep `pin < route < compare < spin < zoom < arrival < duration`. Allow more than 1 s for the map draw before comparison, 2 s for the change of projection and 1.5 s for the answer. The mask hides the projection switch.
- `components/maps/earth.js` provides `arc(from,to).at(u)` and `.km`. Coordinates are geographic, shading is illustrative. Report rounded spherical distance, never real flight mileage or duration. Use the example’s draw loop as a starting point for a different story about the Earth.
- Keep the caption short. “That curve is the shortest way” is often enough. Verify both markers and the trace through a spin. For very near, polar, or opposite cities change the shot design. See `styles/geo-short/GUIDE.md`.

## Exemplos e guia

- `examples/pacific.js` (cruzamento da linha de data); template `new geo-short` (Cape Town → Perth).
- Guia visual: `styles/geo-short/GUIDE.md`; helper `components/maps/earth.js` (`arc(from,to).at(u)`, `.km`).
