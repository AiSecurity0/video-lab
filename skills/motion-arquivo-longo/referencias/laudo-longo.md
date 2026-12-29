# Laudo do Diretor — bloco longo + QA de entrega

Vale a rubrica da skill base (`referencias/rubricas-diretor.md`, D1–D4) inteira, escrita em `saida/LAUDO_fase4.md`
com `veredito / achados (severidade, item, observação, correção) / próxima etapa`. Para vídeo longo, responda
também os itens L1–L6 abaixo (mesmo aprovando). Severidade: **bloqueador** (não sai) · **média** (corrige antes
do render) · **baixa** (anota). O `analisar_plano.py` cobre a parte mecânica; o laudo cobre o que o script não vê.

## L1 — Arquitetura e capítulos
- O gancho prende em 5 s (3–4 planos, 2–3 cortes) e a cena de abertura cabe em ~30 s (85–100 palavras em inglês)?
- Cada ato/capítulo tem uma função clara (cena fria, definição, origem, mecanismo, por dentro, prova real, virada,
  defesa, lição)? Nenhum ato é só "mais do mesmo"?
- `longo.capitulos`: todos começam em início de plano e (menos o 1º) com cartela legível? Título do capítulo é
  curto e concreto? O capítulo abre pergunta/promessa que o próximo paga?
- Duração de capítulo dentro de 45–160 s (ideal 55–140 s); capítulo de defesa pode ser o mais longo; lição final
  curta (~70–80 s). Total de capítulos ≤ 18 (para 10–20 min: 8–16).
- O fecho entrega lição maior + passos práticos e para; as fontes estão em `saida/FONTES_post.md`/descrição?

## L2 — Ritmo e retenção
- Plano médio 1,9–3,2 s (mediana 2–3 s); nenhum trecho com cara de reel (média < 1,5 s) nem arrastado (> 3,6 s).
- Em plano ≥ 3 s há 3–5 eventos novos (palavra, caixa, seta, revelação) e a câmera anda; nada de 4 s só com zoom.
- Nenhuma corrida de 4+ planos do mesmo tipo; fotos/objetos alternam com papel/cartela/odômetro.
- A pergunta feita no fim de um ato é respondida no começo do próximo (leia a transcrição emendando os atos).

## L3 — Respiros e âncoras
- Há âncora a cada 15–25 s (máx. 30 s), em plano de 3–5 s de tipo calmo (`cartao_rotulo`, `moldura_legenda`,
  `foto_pullout` lento, `palavra_no_papel`). `longo.ancoras` reflete isso.
- As âncoras caem onde a fala respira (fim de ideia/ato), não no meio de uma frase explicativa.
- Depois de um bloco denso de números/caso real, o vídeo dá um respiro antes da virada.

## L4 — Texto, língua e voz
- Texto na tela é o que a voz diz (1–3 palavras por evento), na língua escolhida; nomes, números, siglas e CVE
  batem com a transcrição; nada de erro de TTS virou texto na tela.
- Palavras/min da transcrição 165–180; pausas de 0,25–0,55 s entre parágrafos; nenhum trecho atropelado ou longo
  demais sem respiro.
- Se a língua tem acento/alfabeto não latino, as fontes foram testadas (e o render conferido) — senão é bloqueador.
- TTS: pronúncia de nomes técnicos confere? Se o usuário vai gravar a voz dele depois, o roteiro final acompanha a
  transcrição real.

## L5 — Assets e direitos
- 6–12 imagens únicas por minuto; nenhuma cena repetida igual (reuso com outro enquadramento é ok).
- Cada asset em `FONTES.md` (origem, licença, custo). Reais primeiro; IA só onde faltou e com custo anotado;
  nenhum rosto gerado de pessoa real; nenhuma mídia da referência.
- Recortes limpos sobre magenta; imagem redimensionada (lado maior ≤ 2400 px); uma cor de acento por plano.

## L6 — Entrega (fase 5)
- [ ] `render_longo.py` terminou sem ERRO; `relatorio_render_longo.json` lista todos os blocos e `blocos_renderizados`
      + `blocos_reaproveitados` > 0.
- [ ] Duração do mp4 ≈ `total_quadros/30` (tolerância 1 quadro); 1080×1920 @ 30 fps; h264 + AAC 192k.
- [ ] Loudness −14 LUFS (aceitável −16 a −13), true peak < −1 dBFS (medido com `medir_referencia.py` no final).
- [ ] `analisar_plano.py`: 0 ERRO; avisos restantes explicados no laudo (por que mantidos).
- [ ] Trípticos por ato revisados e `LAUDO_fase4.md` com D1–D4 + L1–L6 preenchidos.
- [ ] `FONTES.md`, `saida/FONTES_post.md` (fontes/dados da descrição), `brief.md`, `roteiro.md` na pasta.
- [ ] Cópias no celular: mp4 + laudos + relatório + FONTES + 2–3 pranchas (em `/sdcard/Download/` e `~/projects/<slug>/`).
- [ ] Se o vídeo gerar episódios/série: `cenas_iguais.py` (base) rodado — nenhuma cena repetida entre episódios.

## Laudo final (modelo curto)

```md
# LAUDO final — <título> (<duração> s)

Veredito: APROVADO | APROVADO COM RESSALVAS | REPROVADO
Arquivo: saida/longo_final.mp4 · md5 <...> · <tamanho> MB · <W>x<H> @30 · h264+aac
Sonda: duração <s>, loudness <LUFS>, pico <dBFS>
Ritmo: <média> s/plano (mediana <s>), <n> planos, <n> capítulos, maior intervalo sem âncora <s>.
Referência (se houve): <link> — <o que foi medido>; mídia não reutilizada.

## Achados (D1–D4 + L1–L6)
| sev. | item | observação | correção |
| --- | --- | --- | --- |
| baixa | L2 | ... | ... |

## Próxima etapa
<entregar / ajustar X e re-renderizar blocos Y–Z>
```
