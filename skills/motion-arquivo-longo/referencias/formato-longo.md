# Formato longo — arquitetura, ritmo e voz

Régua medida em duas referências de 21–25 min (canal InfoSec Mastery, dez/2026) e adaptada ao que o motor
`motion-arquivo` faz: vertical 1080×1920, 30 qps, grade de 10 qps, documentário em papel. As referências são 16:9 e
usam gráficos neon; **aqui só os números e a arquitetura são aproveitados** (ver `referencia-link.md`).

## 1. O que as duas referências têm em comum

| métrica | ARTEX (2RFRbROLYE8) | NemesIIS (JA3AUebaKKM) | leitura |
| --- | --- | --- | --- |
| duração | 21:34 = 1294 s | 24:46 = 1486 s | 20–25 min |
| capítulos | 16 | 16 | 1 capítulo a cada 81–93 s |
| duração dos capítulos | média 80,9 s · mediana 80,5 · 61–128 s | média 92,9 s · mediana 93,5 · 56–141 s | faixa prática 55–140 s; nenhum < 56 s, nenhum > 141 s |
| palavras (transcrição) | 3718 | 4281 | — |
| palavras/minuto | 172,4 | 172,9 | fala rápida e constante (~2,9 palavras/s) |
| palavras nos primeiros 15 s | 51 | 47 | entra direto na cena |
| palavras nos primeiros 30 s | 97 | 94 | ~30 s de cena de abertura |
| palavras nos primeiros 60 s | 184 | 182 | o capítulo 1 inteiro tem 171–199 palavras |
| palavras por capítulo | 183–352 | 171–424 | capítulo de defesa é o mais cheio (352/424) |

Capítulos mais longos das duas: "How to defend yourself" (128 s, 352 palavras) e "How to defend your servers"
(141 s, 424) — o clímax prático pode passar de 2 min. Os mais curtos: aberturas (56–68 s) e um capítulo de
transição ("How a human breaks in", 63 s; "Why it scores 9.8 out of 10", 67 s).

## 2. O esqueleto que se repete (16 capítulos)

Ordem observada nos títulos/capítulos das duas referências (não copie os títulos; copie a função de cada bloco):

| função | ARTEX | NemesIIS | o que faz |
| --- | --- | --- | --- |
| 1. Cena fria | Intro (68 s) | One request, no password (56 s) | situação concreta em 2ª pessoa ("imagine…") + a ameaça + a promessa do vídeo |
| 2. Definição | What is ARTEX? | What is NemesIIS? | o que é, em linguagem simples, sem história ainda |
| 3. Origem / por que importa | How it got out | Why it scores 9.8 out of 10 | origem ou número que dimensiona o perigo |
| 4. Como se faz "na mão" | How a human breaks in | How it was found (with help from AI) | analogia ou passo a passo humano antes do mecanismo |
| 5. Mecanismo | How ARTEX works | How a normal request works | como funciona, passo a passo |
| 6. Por dentro / falhas | What's really inside · What it gets wrong | Weakness 1 · Weakness 2 · Weakness 3 | dissecação em 3 partes nomeadas (as duas referências usam 3) |
| 7. Prova real | The South Korean banks · One person, 290 targets · 81 servers in one night | The full attack, step by step · The first 48 hours | caso concreto com números e linha do tempo |
| 8. Quem mais usa / o ecossistema | Who else is using it? | What attackers are doing · The AI attackers | amplia o quadro |
| 9. A virada / o erro | The attacker's mistake · So why is it dangerous? · The hunter gets hunted | Why patching is not enough · The other two IIS bugs | paradoxo, contra-intuição, o que ninguém esperava |
| 10. Defesa prática | How to defend yourself (128 s) | How to defend your servers (141 s) | checklist numerado na fala (5–7 passos) |
| 11. Lição maior | The bigger lesson (76 s) | The bigger lesson (71 s) | generaliza, dá o recado final e para (sem CTA longo) |

Observações de retenção que aparecem nas duas:

- **Cada capítulo abre uma pergunta** que o capítulo seguinte paga (títulos em forma de pergunta ou de afirmação
  incompleta: "What's really inside", "The attacker's mistake", "Why patching is not enough").
- **Números no título** funcionam ("One person, 290 targets", "81 servers in one night", "The first 48 hours").
- **Reveal surpresa no meio** ("What's really inside" → não havia nada de novo; "The hunter gets hunted").
- **Capítulos nomeados**: "Weakness 1/2/3" cria expectativa de série e facilita pular/voltar.
- Ordem emocional: curiosidade → entendimento → espanto (caso real) → tensão (o que está errado) → alívio
  (defesa) → reflexão (lição).
- O fecho é curto (~70 s) e não vende nada; a lista de fontes fica na descrição do post.

## 3. Adaptação ao motion-arquivo (vertical, 1–5+ min)

Um vídeo de 3 min não tem 16 capítulos: tem **atos**, cada um com 2–5 planos de cartela/âncora. O esqueleto de
16 blocos colapsa em 3–5 atos; o de 10–20 min usa 8–16 capítulos.

| duração | atos/capítulos | duração típica | planos (a ~2,4 s) | imagens únicas (6–12/min) |
| --- | --- | --- | --- | --- |
| 1 min (piloto curto) | 2–3 | 20–30 s | 20–30 | 8–12 |
| 2 min | 3 | 35–45 s | 45–55 | 14–24 |
| 3 min (piloto recomendado) | 4 | 40–50 s | 70–80 | 20–35 |
| 5 min | 4–5 | 55–75 s | 120–135 | 35–55 |
| 10 min | 8–10 | 60–80 s | 240–270 | 70–100 |
| 15–20 min | 12–16 | 60–95 s | 360–500 | 100–180 |

Esqueleto para **3–5 min** (4 atos):

| ato | função (do esqueleto de 16) | dura | cartela | respiros |
| --- | --- | --- | --- | --- |
| 1 | cena fria + definição + por que importa | 40–60 s | título do vídeo no gancho; cartela "1 · …" aos ~30 s | 1 respiro aos ~20–25 s |
| 2 | como funciona (analogia + passo a passo) | 50–70 s | "2 · …" | 2 respiros |
| 3 | prova real com números + a virada | 50–70 s | "3 · …" | 2 respiros |
| 4 | defesa prática + lição maior | 40–55 s | "4 · …" | fecho em `moldura_legenda` |

Esqueleto para **10–20 min**: 8–16 capítulos de 55–140 s; cada capítulo começa com cartela numerada de 2–3 s
(plano `cartao_rotulo` com `rotulo` = "3 · O erro do atacante" ou `gancho_digitado`/`palavra_no_papel` de título),
tem 1–2 âncoras internas e fecha com a pergunta que o próximo responde. O capítulo de defesa pode ter 120–140 s;
o de lição, 70–80 s.

### Gancho (0–5 s) e cena de abertura (até ~30 s)

- **0–1,5 s**: `gancho_digitado` (1–2 palavras, número ou afirmação curta) ou `foto_pullout` com revelação
  instantânea. Nada de logo, nada de "olá".
- **1,5–5 s**: 2–3 cortes rápidos (0,5–1,2 s cada) em tipos diferentes — foto, papel, caixa. Total: 3–4 planos
  (2–3 cortes) nos primeiros 150 quadros. O `analisar_plano.py` confere.
- **5–30 s**: a cena concreta em 2ª pessoa, em 3–5 planos de ritmo normal (2–3 s) com uma âncora no fim. Em
  inglês, 85–100 palavras até 30 s (~173 ppm).
- A primeira cartela de capítulo aparece aos 20–35 s, nunca antes da cena de abertura.

Exemplo de abertura **original** (inglês, ~90 palavras; use como molde, não como texto pronto):

> At 2 a.m., a warehouse robot receives an order no human typed. It picks a box, prints a label and sends an
> email that nobody scheduled. The invoice goes out before sunrise. The company that built the robot calls it a
> bug. Security researchers call it a new kind of trust problem. In the next three minutes we'll see exactly how
> it happens, why a normal checklist misses it, and the four settings that stop it today.

### Mapa de tipos de plano por função (catálogo do motion-arquivo)

| função na fala | tipo(s) de plano | observação |
| --- | --- | --- |
| abrir com número/palavra-bomba | `gancho_digitado` | 1–2 palavras; dura 0,5–1,2 s |
| cartela de capítulo | `cartao_rotulo` (ou `palavra_no_papel` / `gancho_digitado` com `rotulo`) | 2–3 s; cor de acento do ato |
| definir, nomear, palavras-chave | `palavra_no_papel` | 2–4 palavras por evento, 2–3 eventos em 2,5–3,5 s |
| mostrar lugar/pessoa/objeto real | `foto_pullout` com `ponto`/`zoom`/`deriva` e 1–3 `palavras_grandes` | 2–4 s; revelação assenta no sujeito |
| retrato com etiqueta | `cartao_rotulo` | 2–3 s; também serve de respiro |
| dimensionar ("oito horas", "290 alvos") | `odometro` | 2–3 s; nunca dois seguidos |
| lista/checklist na fala | `lista_ui` ou `palavra_no_papel` + `foto_pullout` alternados | 1 ideia por plano; passos numerados no texto |
| respiro / citação / fecho | `moldura_legenda` | 3–5 s; 1–2 linhas de legenda |
| explicar mecanismo | `palavra_no_papel` + `foto_pullout`/`cartao_rotulo` alternados (ou plano de desenho/telestração da base, se disponível) | 1 objeto literal por batida |

Regras de catálogo: não invente tipo fora de `referencias/planos.md` da base; uma cor de acento por plano; o
texto é o que a voz está dizendo (1–3 palavras por evento); o corte cai em início de plano na grade.

## 4. Ritmo e grade (números para o `analisar_plano.py`)

- `inicio` em quadros: 1º plano `0`; os demais `inicio % 3 == 2`; planos contíguos (`fim` de um = `inicio` do
  seguinte). Fim do vídeo = `fim` do último plano (a voz dita o total).
- Todo `quadro` de palavra/legenda: `quadro % 3 == 2` e dentro do plano (`inicio <= quadro < fim`).
- Plano médio: alvo 1,9–3,2 s (ideal ~2,4 s); < 1,5 s é ritmo de reel (aviso forte); > 3,6 s é arrastado.
- Máximo de plano: 8 s raro (respiro/fecho); acima disso o analisador avisa.
- Eventos: plano de 3 s pede 3–4 eventos; de 4 s, 4–6; nenhum plano de fotografia com ≥ 3 s sem palavra/evento.
  (Se um tipo não usa `palavra`, ele conta como isento: `cartao_rotulo`, `odometro`, `moldura_legenda`,
  `gancho_digitado`.)
- Corridas: até 3 planos do mesmo tipo; 4+ = aviso. Alterne `foto_pullout` → `palavra_no_papel` → `foto_pullout`
  → `cartao_rotulo` etc.
- Capítulos: `longo.capitulos[].inicio` em início de plano; 45–160 s quando a duração total ≥ 3 min; comece com
  cartela (exceto o 1º, que é o gancho). Entre 3 e 5 capítulos por 5 min (1 a cada ~60–100 s).
- Âncoras: `longo.ancoras` = quadros de início dos planos de respiro; intervalo máximo 30 s (alvo 15–25 s);
  `0` conta como âncora do início. O analisador avisa se faltar, se não estiver na grade ou se cair em plano
  fraco (< 2 s ou tipo que não é de respiro).
- Distribuição: em vídeos ≥ 60 s, nenhum quarto da duração deve ficar sem planos; use o relatório para ver se o
  miolo não ficou espremido.

## 4b. Armadilhas do motor (medidas no demo de 60 s, 27/12/2026)

- **`palavras_grandes` em `foto_pullout`:** cada palavra fica visível até o fim do plano; sem `ate`, duas
  palavras do mesmo plano aparecem **sobrepostas** (ex.: "when something fails," + "you write it down.").
  Ponha `"ate": <quadro da próxima palavra>` em todas, menos na última. (O exemplo didático não mostra `ate`;
  siga esta regra.)
- **`cartao_rotulo`:** o `rotulo` é desenhado em **linha única**; no lado `dir` (centro x=860, corpo 50) cabem
  ~18–20 caracteres. Rótulos longos ("II · The word was not new") precisam de `lado: "esq"` ou de texto curto.
  Com `y_cartao: 470` e `largura: 600` o cartão fica em x=240–840 e o rótulo de cima não colide.
- **`documento_digitado`:** `ponto_doc` desloca o recorte; em foto 2000×1582 com `escala_doc: 1.2`, use
  `ponto_doc[1] <= 0.58` para a foto cobrir a altura toda (senão sobra uma faixa bege no rodapé). Deixe ≥ 30
  quadros entre `quadro_zoom` e o `fim` para o zoom no cursor ser lido. O validador agora conta
  `quadro_digitar`/`quadro_selecao`/`quadro_zoom` como eventos (antes acusava `PLANO_PARADO` à toa).
- **`moldura_legenda`:** com foto horizontal (ex.: logbook 2000×1582) dentro da moldura vertical, use
  `zoom_foto` ≥ 1.25 (ex.: 1.3) e `ponto` dentro dos limites; com `zoom_foto: 1.0` e `ponto` deslocado para
  baixo aparece uma **faixa preta** no pé da foto.
- **`lista_ui`:** as caixas entram pela direita; a última precisa de ~20 quadros para assentar dentro do quadro.
  Em 4,4 s cabem 3 caixas com folga (4ª caixa entrando a 20 quadros do fim ainda fica cortada). Para 4 itens,
  aumente o plano ou antecipe os `quadro`.
- **`foto_pullout` com `rodape`:** em foto clara o crédito sai em tinta escura automaticamente; mesmo assim,
  prefira créditos curtos e verdadeiros ("Harvard Mark I (illustrative, not Mark II)").

## 5. Roteiro: como escrever para ~173 palavras/min

1. Fixe a duração e o número de atos. Distribua as palavras: `palavras do ato ≈ 173 × minutos do ato`. Para 3 min
   (~520 palavras): ato 1 ≈ 130 (0–45 s), ato 2 ≈ 150 (45 s–1:37), ato 3 ≈ 140 (1:37–2:26), ato 4 ≈ 100
   (2:26–3:00).
2. Escreva cada ato como 3–6 batidas (uma ideia por batida). Batida = pausa > 0,25 s, pontuação forte ou ~2,7 s
   de fala (`batidas.py` usa essa régua). Em média 1 batida = 1 plano.
3. Voz ativa, 2ª pessoa, frases de 8–16 palavras. Uma ideia nova por frase. Números e nomes próprios em vez de
   "muitos", "diversos".
4. Abra cada ato com uma pergunta ou promessa e feche com a pergunta que o próximo responde. Nunca resuma o que
   acabou de dizer ("como vimos…") — avance.
5. Checklist de defesa: passos numerados e curtos, um plano por passo, verbo no começo ("1. Turn off…").
6. Lição maior: 2–3 frases, sem moralismo; pare na última frase forte.
7. Leia em voz alta com cronômetro ou gere o TTS e meça. Se der < 165 ppm, acelere o `--rate` em +4% e regenere;
   se > 180, diminua. O número que manda é o da transcrição real, não a estimativa do TTS.
8. Títulos de capítulo (para a cartela e a descrição): 2–6 palavras, concretos; pode ter número ou pergunta.

English defaults for the pilot (user preference): narration and on-screen text in English, voice
`en-US-GuyNeural` or `en-GB-RyanNeural`, rate adjusted to 165–180 wpm. Keep sentences short; avoid idioms that
TTS mangles; write numbers as digits when they will also appear on screen. Never copy sentences from the
reference transcripts.

## 6. Do / don't (longo)

| faça | não faça |
| --- | --- |
| gancho de 3–4 planos em 5 s e cena de abertura de 30 s | 10 s de cartela/logo antes do assunto |
| plano médio 2,4 s, cartelas a cada 40–90 s, âncoras a 15–25 s | ritmo de 1,3 s do começo ao fim, ou 6 s por plano |
| 3 eventos num plano de 3–4 s | foto parada 5 s só com zoom |
| alternar foto, papel, cartela, odômetro | 4 fotos seguidas do mesmo tipo |
| caso real com números e linha do tempo | adjetivos ("é muito perigoso") sem fato |
| checklist final de 4–7 passos | CTA de 20 s ou pedido de like no meio do conteúdo |
| fontes na descrição do post | inventar fonte, número ou citação |
| roteiro original | copiar/parafrasear a transcrição da referência |

## 7. Checklist rápido antes de renderizar (o `analisar_plano.py` cobre a parte mecânica)

- [ ] `analisar_plano.py`: 0 ERRO; avisos lidos e aceitos/consertados.
- [ ] Média de plano 1,9–3,2 s; mediana 2–3 s; sem 4+ planos iguais; sem plano ≥ 4 s mudo de evento.
- [ ] `longo.capitulos` e `longo.ancoras` preenchidos; capítulos em inícios de plano com cartela; maior
      intervalo sem âncora ≤ 30 s.
- [ ] Gancho: 3–4 planos nos primeiros 5 s; cena de abertura ~30 s (85–100 palavras em inglês).
- [ ] Palavras/min 165–180 medido na transcrição.
- [ ] Todo ato tem função (definição, mecanismo, prova, virada, defesa, lição) e abre/pergunta que o próximo paga.
- [ ] `FONTES.md` completo; 6–12 imagens únicas por minuto; nenhuma mídia da referência.
