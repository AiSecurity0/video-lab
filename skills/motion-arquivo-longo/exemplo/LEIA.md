# Exemplo — plano longo mínimo (30 s)

`plano_longo_exemplo.json` tem 14 planos (900 quadros = 30 s a 30 qps), 2 capítulos e 3 âncoras. Serve só para
testar as ferramentas sem gastar render:

```bash
python3 ../ferramentas/analisar_plano.py plano_longo_exemplo.json
python3 ../ferramentas/render_longo.py . --simular
```

O que ele demonstra:

- grade: 1º plano em 0, os outros com `inicio % 3 == 2`, planos colados (sem buraco);
- `inicio` que é corte de plano em início de capítulo (`longo.capitulos[].inicio` = 371, que também é início do plano 8);
- `longo.ancoras` em quadros de início de plano (308, 644, 809) — cartela, `palavra_no_papel` e `moldura_legenda`;
- eventos `quadro` sempre `% 3 == 2` e dentro do plano;
- ritmo: média 2,14 s/plano, mediana 2,10 s; gancho com 3 planos nos primeiros 5 s (2 cortes).

Os campos `foto: "placeholder_*.jpg"` e os textos em português são fictícios: num projeto real use assets com
direito em `assets/` e o texto na língua da narração (por padrão do projeto longo em inglês, ver `SKILL.md`).

O teste com um projeto real (formato do `plano.json`) está descrito em `README.md` ("Testes rápidos").
