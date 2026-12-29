# Link de referência — como medir e o que as duas referências ensinaram

Um link de referência é **régua, não material**. O que se aproveita: duração, número e tamanho dos capítulos,
palavras por minuto, tamanho do gancho, ordem das funções (abertura → definição → mecanismo → caso → virada →
defesa → lição) e, se houver o arquivo de vídeo, ritmo de corte e loudness. O que **nunca** entra na entrega:
vídeo, áudio, imagens, trechos de transcrição, títulos copiados. O roteiro é sempre original.

## 1. Fluxo quando o usuário manda um link

```bash
# 1) medir o link (funciona no celular; precisa de internet; sem dependência obrigatória)
python3 <skill>/ferramentas/extrair_referencia.py "<url>" -o <projeto>/referencia --lang en
#    transcrição: instale youtube-transcript-api  ->  pip install youtube-transcript-api
#    (ou pip install --target ./pylib youtube-transcript-api e passe --pylib ./pylib)
#    opcional: --guardar-transcricao (só para leitura local; nunca redistribua)

# 2) se o usuário também tiver o mp4 da referência, medir cortes e loudness (no Colab; ffmpeg + ffprobe):
python3 <skill>/ferramentas/medir_referencia.py <projeto>/referencia.mp4 --limiar 0.20
```

O `extrair_referencia.py` grava `referencia_<id>.json` e `.md` com:

- título, canal, duração, data, categoria, views (no momento da medição);
- capítulos (marcadores do YouTube): início, duração, palavras e palavras/min de cada um;
- resumo dos capítulos: nº, média, mediana, mínimo, máximo;
- transcrição: total de palavras, palavras/min, palavras nos primeiros 15/30/60 s (tamanho do gancho);
- avisos automáticos: narração fora de 160–185 ppm, capítulo médio fora de 45–160 s, transcrição ausente.

Se o vídeo não tem capítulos (muitos não têm), o `.md` diz isso; use a transcrição (se houver) para achar as
viradas e anotar os tempos à mão. Se a transcrição não está disponível, o script ainda entrega metadados e
capítulos — não invente números.

### Como transformar a medição em decisões (5 linhas no `brief.md`)

1. **Duração e nº de atos/capítulos**: para um alvo de 3 min, use 4 atos de 40–50 s; para 10 min, 8–10 capítulos
   de 60–80 s; o ritmo de capítulo da referência é ~1 a cada 80–95 s.
2. **Ritmo da fala**: programe o TTS para o ppm medido (ou ~173 se a referência não tiver transcrição); confira
   depois na transcrição real.
3. **Tamanho do gancho**: primeira cena ≈ palavras dos primeiros 30 s; corte de entrada nos primeiros 5 s.
4. **Esqueleto**: liste as funções dos capítulos da referência (abertura, definição, mecanismo, caso, virada,
   defesa, lição) e escolha quais viram atos no vídeo do usuário.
5. **O que descartar**: enquadramento (16:9 ≠ motor 9:16), paleta/gráficos (neon ≠ papel), bordões e frases.

Se o mp4 foi medido, o `medir_referencia.py` acrescenta: plano médio/mediano/p10/p90 e faixas (<1 s, 1–3 s,
3–6 s, >6 s), nº de cortes e loudness integrado/LRA/true peak. Use como ordem de grandeza: scene detection em
animação erra para menos quando a transição é suave (abaixe `--limiar` para 0,15–0,25 nesse caso).

> No celular não há ffmpeg/ffprobe; `medir_referencia.py` só roda no Colab/desktop. `extrair_referencia.py`
> roda em qualquer lugar com Python 3 e internet.

## 2. As duas referências deste projeto (medidas em 27/12/2026)

Números completos em `medicao-referencias.json`. As duas são do canal **InfoSec Mastery | Cybersecurity For
Beginners** (público, ~292 mil e ~560 mil views em 27/12/2026), formato 16:9 de YouTube, 16 capítulos cada.

| | **ARTEX Explained: The AI Hacking Tool** | **NemesIIS (CVE-2026-142748): Everything You Need to Know** |
| --- | --- | --- |
| link | https://youtu.be/2RFRbROLYE8 | https://youtu.be/JA3AUebaKKM |
| duração | 21:34 (1294 s) | 24:46 (1486 s) |
| capítulos | 16 · média 80,9 s · mediana 80,5 s · 61–128 s | 16 · média 92,9 s · mediana 93,5 s · 56–141 s |
| capítulos mais longos | How to defend yourself (128 s, 352 palavras) | How to defend your servers (141 s, 424 palavras) |
| palavras / ppm | 3718 · 172,4 ppm | 4281 · 172,9 ppm |
| gancho (15/30/60 s) | 51 / 97 / 184 palavras | 47 / 94 / 182 palavras |
| 1º capítulo | Intro (68 s, 199 palavras) | One request, no password (56 s, 171 palavras) |

Capítulos em ordem (para lembrar as funções; **não copie estes títulos**):

- **ARTEX:** Intro · What is ARTEX? · How it got out · How a human breaks in · How ARTEX works · What's really
  inside · The South Korean banks · The attacker's mistake · One person, 290 targets · 81 servers in one night ·
  Who else is using it? · What it gets wrong · So why is it dangerous? · The hunter gets hunted · How to defend
  yourself · The bigger lesson.
- **NemesIIS:** One request, no password · What is NemesIIS? · Why it scores 9.8 out of 10 · How it was found
  (with help from AI) · How a normal request works · Weakness 1: The three dots · Weakness 2: The broken
  bookmark · Weakness 3: The file name that becomes code · The full attack, step by step · The first 48 hours ·
  What attackers are doing · The AI attackers · Why patching is not enough · The other two IIS bugs · How to
  defend your servers · The bigger lesson.

**O que o estilo visual deles é (visto só nas miniaturas e cartelas públicas de capítulo):** fundo azul-marinho
quase preto; título principal em sans bold, branco, com uma palavra/sufixo em cor de acento (ARTEX: vermelho no
"X", robô de olhos vermelhos; NemesIIS: azul elétrico no "IIS", logo do Windows ao fundo); subtítulo branco
("THE AI HACKER", "CVE-2026-142748"); cartelas com ícones neon em linha (ciano, rosa, laranja, roxo), cartões de
contorno arredondado, setas tracejadas e diagramas de fluxo; título da cartela em branco com uma palavra em
destaque. É motion design gráfico escuro — **não é o papel/arquivo da Família A** e é 16:9. Nada disso é
reproduzido pelo motor `motion-arquivo`; se o usuário quiser esse look, é um motor horizontal novo (orçamento à
parte), não uma opção do `motion-arquivo-longo`.

## 3. O que foi adotado como regra (resumo)

- 16 capítulos → **atos** no piloto (3–5) e até 8–16 capítulos em vídeos de 10–20 min; duração de capítulo
  55–140 s (aceito 45–160 s); cartela numerada no início.
- **173 ppm** (faixa 165–180) e gancho de **~95 palavras em 30 s**; 15 s ≈ 47–51 palavras.
- **Gancho de 5 s** (3–4 planos) + cena de abertura antes da definição.
- Esqueleto de funções: cena fria → definição → origem/por que importa → como funciona → por dentro/falhas →
  prova real com números → ecossistema → virada → defesa prática → lição maior.
- Capítulo de defesa é o mais longo (pode ter 120–140 s) e a lição final é curta (~70–80 s).
- **Ritmo de plano do motor**: as referências não foram medidas quadro a quadro (não baixamos a mídia); o alvo de
  1,9–3,2 s/plano vem da régua do próprio Família A alongada para vídeo longo (o reel curto usa ~1,3 s). Se o
  usuário fornecer o mp4, `medir_referencia.py` mede os cortes reais e ajusta essa régua.

## 4. Política de mídia e direitos

- Não baixar o vídeo da referência por padrão (só metadados, capítulos e transcrição via API pública). Se o
  usuário entregar um mp4 local, ele fica na pasta do projeto dele e é usado só para medir.
- Nenhum arquivo da referência é copiado para `assets/`, para a skill ou para a entrega; nada de screenshots nem
  de trechos de áudio dela.
- A transcrição é texto de terceiro: com `--guardar-transcricao` fica um arquivo local para leitura; não
  redistribua, não cole em roteiro, não faça paráfrase colada. O teste é simples: se uma frase do roteiro puder
  ser encontrada na transcrição da referência, reescreva.
- Títulos de capítulo do vídeo novo são originais; a estrutura de funções é ideia/formatos, não obra.
- Fontes do vídeo novo (imagens, dados, citações) vão em `assets/FONTES.md` e na descrição do post.
