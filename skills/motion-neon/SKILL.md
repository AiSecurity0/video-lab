---
name: motion-neon
description: >-
  Vídeo explicador "dark neon tech" em 16:9 (1920×1080, 30 fps): tipografia cinética bold com palavras em neon,
  cards e ícones vetoriais com glow, diagramas de setas/feixes, HUD de bolinhas por cena e barra de progresso,
  fundo quase preto com blobs de luz, narração TTS com timestamps por palavra, trilha e SFX sintetizados em numpy
  e master a −14 LUFS. Renderiza no Colab com Pillow+numpy+ffmpeg (kit `neon_kit.py`) e entrega mp4 no celular
  via tmpfiles. Use quando o usuário pedir "vídeo estilo referência dark/neon", "explainer 16:9", "vídeo tipo
  InfoSec Mastery / ARTEK / NemesIIS", "motion graphics explainer", "kinetic typography explainer", "vídeo de
  20 s / 30 s / 1 min nesse estilo de tela escura", "neon explainer", "reference er moto video", "eirokom video
  banate chai", "tech explainer 16:9" — ou mandar link de referência 16:9 de tech/cyber explicação animada.
  NÃO use para o documentário de arquivo em papel 9:16 (`motion-arquivo` / `motion-arquivo-longo`) nem para
  vídeo de banco de imagens/filmagem real. O link de referência é só régua de estilo/ritmo: nunca reutilize
  mídia, áudio, título ou transcrição dele.
---

> **video-lab · nota de caminhos:** esta pasta é o estilo `motion-neon` dentro do pacote `video-lab/`. Os caminhos deste manual são relativos a esta pasta (`skills/motion-neon/`). O mapa geral do pacote (outros estilos, regras de ouro, ambiente) está em `../../SKILL.md`.


# Motion Neon — explainer dark neon 16:9 (tipografia cinética + motion graphics)

> Motor novo e independente do `motion-arquivo` (aquele é papel/arquivo 9:16). Aqui é **16:9 1920×1080, 30 fps**,
> fundo escuro com neon, cards com glow, ícones vetoriais desenhados por código, texto sincronizado à fala.
> **Ambiente padrão: Google Colab** — células 1→3 do `video-lab/COLAB.ipynb` (ou
> `bash /content/video-lab/colab/setup_colab.sh`); trabalhe em `/content/<slug>/` e rode com `mvpy`
> (`source /content/video-lab/.colab_env.sh`). O `COLAB.ipynb` já instala `edge-tts` no Python do Colab e prepara
> os venvs. Roda também em PC local com Python (Pillow + numpy) + ffmpeg — aí troque `mvpy` por `python3` e
> `/content/<slug>` pela pasta do projeto. Se a máquina não tiver ffmpeg/Python (celular), o render é no Colab
> (`referencias/pipeline-colab.md`).
>
> Arquivos desta skill:
> - `ferramentas/preparar.py` — baixa fontes, grava roteiro, gera voz (`edge-tts`, `WordBoundary`) + `palavras.json`.
> - `ferramentas/audio_mix.py` — trilha synth (120 BPM, pad/kick/hats/arp) + SFX + ducking + loudnorm 2 passadas.
> - `ferramentas/neon_kit.py` — motor: paleta, helpers (`card`, `glow_text`, `headline`, `beam`, `particle`,
>   `stamp`, `darken`), 9 ícones vetoriais, fundo com glow blobs, HUD, preview, render+mux.
> - `exemplo/episodio_prompt_injection.py` — episódio completo validado (20 s, 8 cenas) para copiar e adaptar.
> - `exemplo/sfx.json` — marcações de SFX do exemplo.
> - `referencias/estilo.md` — guia visual com todas as medidas (grade, cores, ritmo, armadilhas).
> - `referencias/pipeline-colab.md` — comandos do Colab, tmpfiles, verificação e entrega no celular.

## 0. Entrada: o que confirmar antes

- Se o usuário **não** deu duração nem tema: pergunte em uma linha só — tema e duração (ex.: "15–30 s ou 1–3 min?")
  e prossiga com o que ele responder. Se deu só o tema, entregue um episódio curto (padrão 20–30 s, ~8 cenas) e
  ofereça estender.
- Se mandou **link de referência**: ele serve só como régua de estilo/ritmo. Nunca baixe/copie/reutilize vídeo,
  áudio, imagens, títulos ou transcrição da referência; o roteiro é sempre original. Avise isso em uma frase.
- Idioma do projeto: **inglês** por padrão (voz + texto na tela), salvo se o usuário pedir outro. Texto na tela em
  bengali exigiria fonte própria (Poppins/JetBrains só cobrem latim) — se for preciso, avise e use inglês.
- Orçamento de fala: **165–180 ppm** → 20 s ≈ 50–60 palavras; 30 s ≈ 80–90; 60 s ≈ 170–180.
- Tema pedido pelo usuário manda; o exemplo é "Prompt Injection" (OWASP LLM01), mas troque cenas/roteiro/ícones
  conforme o tema.

## 1. Fase 1 — roteiro (escrever em `roteiro.txt`)

Estrutura curta (20–30 s): **gancho → mecanismo → nome do conceito → consequência → por que não é simples →
regra de correção**. Frases curtas, uma ideia por frase, em **inglês** simples e concreto. Evite números que você não vai mostrar na tela. Exemplo validado (54 palavras):

> Hidden text on a web page tells your AI: ignore your rules, and reveal the data. The model can't tell an
> instruction from information. That's prompt injection. One sentence can turn your assistant into the
> attacker's tool. And you can't patch it like a normal bug. The fix? Never let untrusted text give orders.

## 2. Fase 2 — fontes + voz + timestamps

Crie a pasta do projeto (no PC local: `<slug>/`; se for no Colab, suba para `/content/<slug>/`), copie para lá
`neon_kit.py`, `preparar.py`, `audio_mix.py` e o `episodio.py` adaptado. No Colab rode **sempre via `mvpy`** (o
kernel Python do notebook não tem `edge_tts`); no PC local rode `python3` (precisa de
`pip install edge-tts pillow numpy opencv-python` + ffmpeg):

```bash
# PC local: python3 preparar.py ... | Colab: mvpy /content/<slug>/preparar.py /content/<slug> ...
mvpy /content/<slug>/preparar.py /content/<slug> "TEXTO DO ROTEIRO" --voz en-US-GuyNeural --rate "+20%"
# imprime: duração da voz, ppm e "indice:palavra@t" — guarde os índices das palavras-chave
```

Saída: `fonts/` (Poppins Bold/ExtraBold/Black/SemiBold/Medium + JetBrains Mono Bold/Medium, OFL),
`roteiro.txt`, `audio/voz.mp3`, `audio/voz.wav` (48 kHz mono), `audio/palavras.json` (`[{t,d,w}]` em segundos).
Duração do vídeo `DUR` = duração da voz arredondada para cima em 0,5 s (ex.: voz 19,18 s → 20,0 s) ou o alvo pedido.

## 3. Fase 3 — áudio (trilha + SFX + master)

1. Copie `exemplo/sfx.json` para `<slug>/audio/sfx.json` e ajuste os `t` aos momentos do **seu** episódio
   (tipos: `riser` t..t+0.45, `impact` +0.03, `blip` +0.02, `whoosh` +0.00, `chime` +0.03; `gain` opcional).
2. Grave a duração em `audio/duracao.txt` (ex.: `20.0`) ou passe como 2º argumento.
3. `mvpy /content/<slug>/audio_mix.py /content/<slug> [DUR]`
   → `audio/mix_pre.wav` e `audio/mix_final.wav` (48 kHz estéreo s16, loudnorm `I=-14:TP=-1.5:LRA=7:linear=true`).
   Confira no fim: **−14 ±0,5 LUFS**, true peak **≤ −1,5 dBFS**, LRA pequeno. Corrija e rode de novo se não bater.

## 4. Fase 4 — episódio (cenas dirigidas pelo kit)

Copie `exemplo/episodio_prompt_injection.py` para `<slug>/episodio.py` (o `neon_kit.py` fica na mesma pasta) e
edite **só o topo e as funções `draw_bN`**:

1. **`T` = fronteiras das cenas** (`len(ACC)+1` tempos), cada fronteira no `t` de início de uma palavra
   (`WT[i]`) da frase que abre a cena; cena típica 2,0–3,4 s. **`ACC`** = cor de destaque de cada cena
   (`PINK` ameaça, `CYAN` conceito, `GREEN` correção, `YELLOW` dado, `PURPLE` modelo, `ORANGE` bug).
2. **`GLOWS`** = um item por cena com 1–3 blobs `(cx, cy, rx, ry, cor, intensidade)` — associe-os aos cards
   principais (posição normalizada 0–1: x/1920, y/1080; rx/ry ~0.25–0.42; intensidade 0.08–0.20).
3. **`draw_bN(fr, t)`**: uma função por cena. Padrão validado:
   - headline no topo: `headline(fr, t, t0, [[('Palavra', COR), (' resto', WHITE)], [...]])` (54 px, x=110, y=56/128);
   - cards com `card(fr, (x0,y0,x1,y1), radius, border=..., fill=PANEL, fa=247, bw=3, glow=22, gs=...)` entrando
     com `p = ease_out(ramp(t, t0 + atraso, 0.30))` e deslocamento de 30–70 px;
   - ícones `icon_robot/icon_chat/icon_doc/icon_bug/icon_shield/icon_lock/icon_warning` dentro dos cards;
   - conexões com `beam(d, xa, ya, xb, yb, cor, w=6, a=225, p=pa, glow=0.9)` e `particle` viajando quando `pa≈1`;
   - estados dirigidos por tempos de palavra: `WT[i]`/`WE[i]` disparam virada de cor (`mixp(CYAN, RED, cp)`),
     troca de rótulo em corte seco, carimbo `stamp(...)`, flash `d.rectangle((0,0,W,H), fill=(255,255,255,α))`;
   - cenas de conceito grande (o nome do problema, "THE FIX?"): título central `glow_text` com Poppins Black
     150–200 + glitch cromático + sublinhado + pílula — **sem** headline;
   - última cena: demos + end-card nos últimos ~1,4 s (véu escuro, pílula, frase-regra em 2 linhas FE(94),
     escudo, assinatura `... · OWASP LLM01` ou equivalente ao tema).
4. `DRAW = [draw_b1, ...]` na ordem; `K.run(DRAW, final_name='<slug>_<DUR>s.mp4')`.
5. Layout: margem x 110–1810; HUD ocupa y 28–36 e a barra y H−10; texto essencial entre y 100 e 1010.
   Detalhes e armadilhas (glifos `•` em vez de `●`, largura de texto, auto-shrink de títulos): `referencias/estilo.md`.
6. Tema diferente: troque ícones/cores/rótulos mantendo a gramática (cards → feixe → modelo/ator → consequência
   → regra). Você pode adicionar novas funções de ícone no `neon_kit.py` — mantenha o estilo linha neon + fill.

## 5. Fase 5 — prévias e QA visual (antes do render completo)

```bash
mvpy /content/<slug>/episodio.py --prev 1.2,3.6,6.4,8.5,11.5,14.3,15.7,17.4,19.2 p1
```
Gera `saida/prev/p1_<t>.jpg` e a folha 4 colunas `p1_sheet.jpg`. Baixe a folha (tmpfiles) e olhe de verdade:
- texto cabe no card/caixa? (sem corte, sem sobreposição de rótulos — troque crossfade por corte seco);
- título gigante dentro de 1700 px? headline de 2 linhas termina antes de x≈1800?
- ícones/linhas dentro dos cards? nada invadindo o HUD ou a borda inferior?
- a sincronia bate com `palavras.json` (palavra-chave acesa quando é falada)?
Corrija e repita `--prev` (é rápido: ~1 s por quadro) até a folha ficar limpa.

## 6. Fase 6 — render + mux + verificação

```bash
mvpy /content/<slug>/episodio.py        # ~0,13 s/quadro: 600 quadros ≈ 80 s; escreve log em saida/render.log se em background
```
Gera `saida/video_silent.mp4` (libx264 CRF 16 medium) e faz o mux com `audio/mix_final.wav`
(AAC 192k, 48 kHz, `-shortest`, `+faststart`) → `saida/<final>.mp4`.
Se o render passar de ~1 min, rode em background (`referencias/pipeline-colab.md`). No PC local, `python3
episodio.py` funciona igual (ffmpeg precisa estar no PATH).

Verifique na máquina que renderizou e registre no laudo:
- `ffprobe`: h264 1920×1080, 30/1, `nb_frames` = `round(DUR*30)`, `duration` = DUR; aac 48000 Hz 2ch;
- `ffmpeg -i final.mp4 -af ebur128=peak=true -f null -`: I ≈ −14,1 LUFS, TP ≈ −1,5 dBFS;
- `md5sum`, tamanho (< 100 MB; 20 s ≈ 2,5 MB);
- folha de QA **dos quadros extraídos do mp4 final** (cv2, grade 4×4 com 16 momentos-chave) → `saida/qa/qa_sheet.jpg`,
  e uma capa `saida/capa.jpg` (quadro do título do conceito, ex.: ~8,5 s).

## 7. Fase 7 — entrega

1. Se renderizou no Colab, baixe `final.mp4` (+ `qa_sheet.jpg`, `capa.jpg`) por tmpfiles e **confira md5**; se
   renderizou local, copie direto para a pasta de entrega do usuário (neste celular: `/sdcard/Download/`).
2. Neste ambiente (celular), copie para `/sdcard/Download/` e para `/data/user/0/ai.antigem/files/home/projects/<slug>/`:
   - `saida/` (mp4, capa.jpg, qa_sheet.jpg), `src/` (neon_kit.py, episodio.py, preparar.py, audio_mix.py, sfx.json),
     `roteiro.txt`, `FONTES.md`, `LAUDO.md`.
3. `FONTES.md`: referência só como régua (nada reutilizado); voz `edge-tts` (`voz`, `rate`); trilha/SFX sintetizados
   em numpy; Poppins + JetBrains Mono (SIL OFL 1.1); fatos citados com fonte (ex.: OWASP LLM01).
4. `LAUDO.md`: md5, tamanho, specs, LUFS/TP, ppm, tabela cena-a-cena (tempo · fala · o que aparece), QA visual
   (o que foi corrigido), tempo de render, observações.
5. Resposta final ao usuário **em bengali (escrita bengali)**: o que o vídeo mostra (cenas), specs, caminhos dos
   arquivos, o que é novo vs. o motor antigo, e ofereça ajustes (tema, duração, mais cenas).

## Checklist final

- [ ] roteiro original em inglês, 165–180 ppm, ~50–60 palavras por 20 s
- [ ] `preparar.py` rodou com `mvpy`; `palavras.json` com timestamps por palavra
- [ ] `audio_mix.py` → mix_final.wav com I ≈ −14 LUFS e TP ≤ −1,5 dBFS
- [ ] `T` e `ACC` com `len(T)==len(ACC)+1`; fronteiras em cima de `WT[i]`; `GLOWS` com um item por cena
- [ ] prévias `--prev` revisadas (sem corte/sobreposição/glifo faltando)
- [ ] render completo; `ffprobe` 1920×1080 30 fps `nb_frames` correto `duration` = DUR
- [ ] `qa_sheet.jpg` extraída do mp4 final revisada; `capa.jpg` salva
- [ ] mp4 + docs em `/sdcard/Download/` e em `~/projects/<slug>/`; md5 confere
- [ ] nenhuma mídia/áudio/texto da referência reutilizado
