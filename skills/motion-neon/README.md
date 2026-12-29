# motion-neon

Skill de vídeo **explainer dark neon 16:9** (1920×1080, 30 fps): tipografia cinética, cards e ícones vetoriais
com glow, diagramas animados, HUD por cenas, narração TTS sincronizada por palavra, trilha/SFX sintetizados e
master a −14 LUFS. Motor próprio em Pillow + numpy + ffmpeg (`neon_kit.py`), separado do motor de arquivo 9:16
(`motion-arquivo` / `motion-arquivo-longo`).

## Conteúdo

| arquivo | para quê |
| --- | --- |
| `SKILL.md` | passo a passo completo (7 fases) + checklist |
| `ferramentas/preparar.py` | fontes + roteiro + voz `edge-tts` + `palavras.json` |
| `ferramentas/audio_mix.py` | trilha synth + SFX + ducking + loudnorm 2 passadas |
| `ferramentas/neon_kit.py` | motor: paleta, helpers, ícones, fundo, HUD, preview, render/mux |
| `exemplo/episodio_prompt_injection.py` | episódio validado (20 s, 8 cenas) para copiar |
| `exemplo/sfx.json` | marcações de SFX do exemplo |
| `referencias/estilo.md` | guia visual: paleta, grade, ritmo, armadilhas |
| `referencias/pipeline-colab.md` | Colab/mvpy, tmpfiles, verificação, entrega no celular |

## Início rápido (Colab)

```bash
# projeto: /content/<slug>/ com roteiro.txt, neon_kit.py, preparar.py, audio_mix.py, episodio.py
mvpy /content/<slug>/preparar.py /content/<slug> "ROTEIRO..." --voz en-US-GuyNeural --rate "+20%"
# editar audio/sfx.json e episodio.py (T, ACC, GLOWS, draw_bN) conforme as palavras.json
echo 20.0 > /content/<slug>/audio/duracao.txt
mvpy /content/<slug>/audio_mix.py /content/<slug>
mvpy /content/<slug>/episodio.py --prev 1.2,3.6,8.5,11.5,14.3,17.4,19.2 p1   # QA visual
mvpy /content/<slug>/episodio.py                                            # render + mux
```

Demo de referência entregue: `/sdcard/Download/prompt_injection_20s.mp4` e
`~/projects/demo_prompt_injection_20s/`.
