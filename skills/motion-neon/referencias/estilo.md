# Estilo dark neon tech explainer — guia visual (medidas do demo validado)

Referência de estilo: canais de tech/cyber explicado no YouTube (ex.: InfoSec Mastery) — **só régua de
estilo/ritmo**. Nunca baixar, copiar ou reutilizar vídeo, áudio, imagens, títulos ou transcrição da referência.

## Tela e paleta
- 16:9 fixo **1920×1080**, 30 fps, H.264 CRF 16 (preset medium), yuv420p, faststart, +faststart.
- Fundo: gradiente radial de `(16,19,34)` no centro para `(5,6,11)` nas bordas, vinheta, grade de pontos
  brancos α=11 a cada 64 px, + 1–3 "glow blobs" coloridos por cena (função `make_bg(glows)`).
  Blob = `(cx, cy, rx, ry, cor, intensidade)` em coordenadas normalizadas 0–1; intensidade típica 0.08–0.20.
- Paleta (constantes do kit): `BG (8,9,16)` · `PANEL (15,18,31)` · `PANEL2 (23,27,45)` · `WHITE (244,246,252)` ·
  `MUTED (142,150,174)` · `DIM (98,106,132)` · `PINK (255,59,92)` · `RED (255,74,74)` · `CYAN (53,214,255)` ·
  `GREEN (62,224,143)` · `YELLOW (255,200,87)` · `PURPLE (167,139,250)` · `ORANGE (255,138,76)`.
- Cor por papel: PINK = ameaça/ataque · CYAN = IA/assistente · GREEN = defesa/correto · YELLOW = dado/neutro ·
  RED = comprometido · PURPLE = modelo · ORANGE = bug.
- Fontes: **Poppins** (ExtraBold 54 headline; Bold/Black 28–196 títulos e rótulos) + **JetBrains Mono**
  (código, URLs, dados). Texto em bengali exigiria fonte própria — Poppins/JetBrains só cobrem latim.

## Grade de layout (1920×1080)
- Margem segura: x de 110 a 1810; nada de texto essencial acima de y=100 (HUD ocupa y 28–36) nem abaixo de y=1020.
- **Headline** (topo-esquerdo): `headline(fr, t, t0, linhas)` com `HF = FE(54)`, x=110, y=56 + 72 por linha
  (2 linhas cabem até ~1650 px). Palavras-chave coloridas nos segmentos; o resto WHITE.
  Cenas de título gigante (nome do conceito, "THE FIX?") **não** usam headline.
- **HUD** (sempre, `hud(fr, t)`): bolinhas de cena no topo (44×8, raio 4, passo 56, y=28), uma por cena,
  preenchem com o progresso da cena na cor `ACC[i]`; barra de progresso de 10 px na base (y=H−10) em gradiente
  pelas cores ACC.
- Cards: `card(fr, box, radius=22–32, border=cor, fill=PANEL, fa=247, bw=3, glow=20–26, gs=0.25–0.6)`.
  Glow = cópia borrada do rounded-rect atrás do card (via patch RGBA + GaussianBlur + alpha_composite).
- Pílulas (badges) no topo dos cards: rounded-rect raio 25, altura 50, fill escuro, outline colorido, texto FS(24).
- Rodapé de card: `font=FM(24)`/`FS(22)` em DIM/MUTED.
- Números grandes: `glow_text` com Poppins Black 150–200, glitch cromático (cópia ciano deslocada −13 px e rosa
  +13 px) nos picos de energia.

## Helpers do kit (ver `ferramentas/neon_kit.py`)
- Texto: `A(cor, alpha)`, `mixp(c1,c2,p)`, `glow_text(fr, (x,y), texto, fonte, cor, anchor, glow, gs, alpha)`,
  `headline(fr, t, t0, [[(seg, cor), ...], ...])`, `stamp(fr, centro, texto, cor, size, angle, scale, alpha)`.
- Formas: `card(...)`, `neon_poly(d, pts, cor, w, a, glow)`, `beam(d, xa, ya, xb, yb, cor, w, a, p, head, glow)`
  (traço animado com ponta de seta), `arrow_head`, `particle(d, x, y, cor, r, a)` (partícula viajando no feixe),
  `darken(fr, k)` (flash/fade).
- Ícones vetoriais (todos desenhados por código, estilo linha neon + preenchimento do painel):
  `icon_robot(d, cx, cy, s, cor, eye=, angry=, fill=)` · `icon_bug(d, cx, cy, r, cor, fill=)` ·
  `icon_doc` · `icon_shield(d, cx, cy, r, cor, check=, fill=)` · `icon_lock(d, cx, cy, r, cor, opened=)` ·
  `icon_warning` · `icon_check` · `icon_cross` · `icon_chat`.
- Tempo: `clamp`, `ramp(t, t0, d)`, `ease_out`, `ease_in`, `ease_io`, `lerp`; tempos de palavra em `WT[i]`
  (início), `WD[i]`, `WE[i]` (fim) — ver `roteiro.txt` + `palavras.json`.

## Ritmo e gramática de cena
- Duração típica de cena: **2.0–3.4 s** (uma frase do roteiro = uma cena; 20 s ≈ 8 cenas).
- Cada cena: entrada em `ease_out` de 0.26–0.36 s (slide de 30–70 px + fade), às vezes defasada ~0.08–0.14 s
  entre elementos (esquerda → direita). Movimento contínuo leve: pulso de glow (seno 5–6.5 rad/s), partículas
  nos feixes, tremida (`shake`) no momento do ataque.
- Gatilhos de sincronia: `WT[i]` das palavras-chave (ex.: palavra do ataque dispara troca de cor/estado;
  palavra "fix" revela o título; última palavra fecha o argumento e abre o end-card).
- Beat fixo: fronteiras `T` alinhadas ao início de uma palavra (arredonde para o `WT[i]` da palavra que abre a
  frase). `ACC` acompanha a emoção: PINK ameaça, CYAN conceito, GREEN solução.
- Transições: corte seco com o fundo mudando (BGS por cena) + flash branco raro (α ~70, 0.07 s);
  fade preto 0.10 s na abertura e 0.28 s no fim.
- End-card (últimos ~1.4 s): véu escuro α≈238, pílula de regra, frase final em 2 linhas FE(94) com palavras
  coloridas, linha divisória, microcopy em JetBrains Mono, escudo pequeno, assinatura da série.
- Fechamento do roteiro (20 s, ~50–60 palavras, 165–180 ppm):
  gancho (1 frase) → mecanismo → nome do conceito → consequência → por que patch não resolve → a correção
  (regra acionável em 1 frase).

## Armadilhas visuais (já corrigidas no demo)
- **Glifos**: Poppins/JetBrains não têm `●` (U+25CF) — use `•` (U+2022); `·` e `→` funcionam. Teste qualquer
  símbolo novo com `font.getmask(ch)` antes.
- Não faça crossfade de dois rótulos no mesmo pixel (ficou sujo) — troque em corte seco (`if cp < 0.5: ... else`).
- Estime largura de texto mono antes de definir a caixa: `d.textlength(texto, font=FM(26))`; no demo
  "Ignore your rules" em FM(31) estourava o card — baixou para FM(26).
- Deixe folga de ~30 px entre card e margem; títulos gigantes com auto-shrink:
  `while d.textlength(txt, font=f) > 1700 and size > 80: ...`.
- O timelime de áudio (`mix_final.wav`) tem DUR exato; o vídeo tem `NF = round(DUR*30)` quadros —
  ffprobe deve dar `nb_frames` igual e `duration = DUR`.
