#!/usr/bin/env python3
"""
Analisa um plano.json de vídeo LONGO no motor motion-arquivo (Família A, vertical 1080x1920, 30 qps, grade de 10 qps).

    python3 analisar_plano.py <projeto_ou_plano.json> [--json relatorio.json]

Confere:
  - grade e continuidade dos planos: 1º plano em 0, demais inicio % 3 == 2, sem buracos nem sobreposição;
  - eventos com "quadro" (palavras, palavras_grandes, texto, legenda...) na grade (quadro % 3 == 2) e dentro do plano;
  - ritmo: plano médio (alvo longo 1,9–3,2 s; aviso se < 1,5 s ou > 3,6 s), mediana, mínimos e máximos;
  - gancho: 3–4 planos (2–3 cortes) nos primeiros 5 s;
  - corridas de 4+ planos do mesmo tipo;
  - planos longos sem evento interno;
  - capítulos (longo.capitulos): alinhados a inícios de plano, 45–160 s quando o vídeo tem >= 3 min;
  - âncoras/respiros (longo.ancoras): na grade, de preferência em início de plano, interv. máx. ~30 s.

Blocos bloqueadores (ERRO -> saída 1): grade quebrada, buraco/sobreposição entre planos, capítulo fora de início de
plano. Todo o resto é AVISO (saída 0). O bloco "longo" é opcional: sem ele o script avisa e mede só o que dá.

Sem dependências externas (só stdlib). Rode com python3 no celular ou com mvpy no Colab.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
from pathlib import Path

FPS = 30
GRADE = 3                      # passos da grade: 10 qps de conteúdo sobre 30 qps
ALVO_MEDIA = (1.9, 3.2)        # s por plano (alvo longo)
MEDIA_MIN = 1.5                # abaixo disto: ritmo de reel curto
MEDIA_MAX = 3.6                # acima disto: arrastado
PLANO_LONGO_S = 8.0            # plano acima disto vira alerta
RESPIRO_MAX_S = 30.0           # intervalo máximo entre âncoras (alvo 15–25 s)
CAP_MIN_S = 45.0               # capítulos (quando dur >= 180 s)
CAP_MAX_S = 160.0
# Tipos que por natureza não têm evento de palavra por quadro (cartela, contagem, fecho).
ISENTOS_SEM_EVENTO = {"cartao_rotulo", "gancho_digitado", "odometro", "moldura_legenda"}
# Tipos que funcionam como plano de respiro/âncora quando duram 3–5 s.
TIPOS_ANCORA = {"moldura_legenda", "cartao_rotulo", "foto_pullout", "palavra_no_papel"}


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _quadros(obj):
    """Todos os valores de 'quadro' dentro de um objeto (recursivo)."""
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            # "quadro" e chaves derivadas (quadro_digitar, quadro_selecao, quadro_zoom, quadro_figura,
            # quadro_troca, quadro_carimbo...): o documento_digitado, por exemplo, so tem as derivadas.
            if (k == "quadro" or k.startswith("quadro_")) and _num(v):
                out.append(v)
            else:
                out.extend(_quadros(v))
    elif isinstance(obj, list):
        for v in obj:
            out.extend(_quadros(v))
    return out


def _arred(v, n=2):
    return None if v is None else round(float(v), n)


def _percentil(valores, p):
    if not valores:
        return None
    s = sorted(valores)
    if len(s) == 1:
        return s[0]
    pos = (len(s) - 1) * p
    lo = int(pos)
    hi = min(lo + 1, len(s) - 1)
    frac = pos - lo
    return s[lo] * (1 - frac) + s[hi] * frac


def analisar(plano, origem="plano.json"):
    alertas = []

    def add(nivel, codigo, msg):
        alertas.append({"nivel": nivel, "codigo": codigo, "msg": msg})

    if not isinstance(plano, dict):
        raise ValueError("o plano.json precisa ser um objeto JSON")
    brutos = plano.get("planos")
    if not isinstance(brutos, list) or not brutos:
        raise ValueError("plano.json sem 'planos' (lista) — nada para analisar")

    # ---- leitura e ordenação dos planos ----
    planos = []
    for i, p in enumerate(brutos):
        if not isinstance(p, dict):
            add("ERRO", "PLANO_INVALIDO", f"plano #{i + 1} não é objeto")
            continue
        ini, fim = p.get("inicio"), p.get("fim")
        if not (isinstance(ini, int) and isinstance(fim, int) and not isinstance(ini, bool) and not isinstance(fim, bool)):
            add("ERRO", "PLANO_SEM_TEMPOS", f"plano #{i + 1} ({p.get('tipo')}) sem 'inicio'/'fim' inteiros")
            continue
        if fim <= ini:
            add("ERRO", "PLANO_VAZIO", f"plano #{i + 1} ({p.get('tipo')}) com fim <= inicio [{ini}, {fim})")
            continue
        planos.append(p)
    if not planos:
        raise ValueError("nenhum plano válido com 'inicio'/'fim'")
    planos.sort(key=lambda p: (p["inicio"], p["fim"]))

    # ---- 1. grade e continuidade ----
    if planos[0]["inicio"] != 0:
        add("ERRO", "INICIO_NAO_ZERO", f"o 1º plano começa em {planos[0]['inicio']}, devia começar em 0")
    anterior = None
    for idx, p in enumerate(planos, 1):
        ini, fim, tipo = p["inicio"], p["fim"], p.get("tipo", "?")
        if idx > 1:
            if ini % GRADE != 2:
                add("ERRO", "GRADE_INICIO", f"plano {idx} ({tipo}) inicio={ini}: inicio % 3 == {ini % GRADE} (precisa ser 2)")
            if anterior is not None:
                if ini > anterior:
                    add("ERRO", "BURACO", f"buraco de {ini - anterior} quadros entre plano {idx - 1} (fim {anterior}) e plano {idx} (inicio {ini})")
                elif ini < anterior:
                    add("ERRO", "SOBREPOSICAO", f"sobreposição: plano {idx} ({tipo}) começa em {ini}, antes do fim {anterior} do plano {idx - 1}")
        anterior = fim
    total = planos[-1]["fim"]
    dur_total = total / FPS
    inicio_para_indice = {}
    for i, p in enumerate(planos, 1):
        inicio_para_indice.setdefault(p["inicio"], []).append(i)

    durs_f = [p["fim"] - p["inicio"] for p in planos]
    durs_s = [d / FPS for d in durs_f]
    media = statistics.mean(durs_s)
    mediana = statistics.median(durs_s)
    i_min = min(range(len(durs_s)), key=lambda k: durs_s[k])
    i_max = max(range(len(durs_s)), key=lambda k: durs_s[k])

    # ---- 2. eventos de palavra (quadro) ----
    eventos_planos = []
    fora_de_plano = []
    fora_da_grade = []
    for i, p in enumerate(planos, 1):
        qs = _quadros(p)
        eventos_planos.append(qs)
        ruins = [q for q in qs if int(q) % GRADE != 2]
        if ruins:
            fora_da_grade.extend((i, q) for q in ruins[:6])
        fora_de_plano.extend((i, q) for q in qs if q < p["inicio"] or q >= p["fim"])
    total_eventos = sum(len(q) for q in eventos_planos)

    legenda = plano.get("legenda")
    legenda_qs = _quadros(legenda) if legenda else []
    if legenda_qs:
        ruins = [q for q in legenda_qs if int(q) % GRADE != 2]
        if ruins:
            fora_da_grade.append(("legenda", ruins[0]))
        for q in legenda_qs:
            if not any(p["inicio"] <= q < p["fim"] for p in planos):
                fora_de_plano.append(("legenda", q))
    total_eventos += len(legenda_qs)

    if fora_da_grade:
        amostra = ", ".join(f"plano {i}: {q}" for i, q in fora_da_grade[:6])
        add("ERRO", "EVENTO_FORA_DA_GRADE",
            f"{len(fora_da_grade)} evento(s) com 'quadro' fora da grade (quadro % 3 precisa ser 2): {amostra}")
    if fora_de_plano:
        amostra = ", ".join(f"plano {i}: quadro {q}" for i, q in fora_de_plano[:6])
        add("AVISO", "EVENTO_FORA_DO_PLANO",
            f"{len(fora_de_plano)} evento(s) com 'quadro' fora do intervalo do próprio plano: {amostra}")

    # ---- 3. ritmo ----
    ritmo_ok = True
    if len(planos) >= 2:
        if media < MEDIA_MIN:
            ritmo_ok = False
            add("AVISO", "RITMO_REEL", f"plano médio {media:.2f} s < {MEDIA_MIN} s: ritmo de reel curto (alvo longo {ALVO_MEDIA[0]}–{ALVO_MEDIA[1]} s)")
        elif media < ALVO_MEDIA[0]:
            ritmo_ok = False
            add("AVISO", "RITMO_ABAIXO", f"plano médio {media:.2f} s abaixo do alvo longo {ALVO_MEDIA[0]}–{ALVO_MEDIA[1]} s (mais cortes que o necessário)")
        elif media > MEDIA_MAX:
            ritmo_ok = False
            add("AVISO", "RITMO_ARRASTADO", f"plano médio {media:.2f} s > {MEDIA_MAX} s: arrastado (alvo longo {ALVO_MEDIA[0]}–{ALVO_MEDIA[1]} s)")
        elif media > ALVO_MEDIA[1]:
            ritmo_ok = False
            add("AVISO", "RITMO_ACIMA", f"plano médio {media:.2f} s acima do alvo longo {ALVO_MEDIA[0]}–{ALVO_MEDIA[1]} s")
    for i, p in enumerate(planos, 1):
        d = durs_s[i - 1]
        tipo = p.get("tipo", "?")
        qs = eventos_planos[i - 1]
        dens = len(qs) / d if d > 0 else 0.0
        if d > PLANO_LONGO_S:
            add("AVISO", "PLANO_MUITO_LONGO", f"plano {i} ({tipo}) dura {d:.1f} s (> {PLANO_LONGO_S:.0f} s): confira eventos internos ou divida")
        if tipo not in ISENTOS_SEM_EVENTO:
            if d >= 3.0 and len(qs) == 0:
                add("AVISO", "PLANO_PARADO", f"plano {i} ({tipo}) de {d:.1f} s sem nenhum evento de palavra (quadro) — risco de plano parado")
            elif d >= 4.0 and dens < 0.25:
                add("AVISO", "POUCOS_EVENTOS", f"plano {i} ({tipo}) de {d:.1f} s com só {len(qs)} evento(s) (~1 a cada {1 / dens:.1f} s; alvo 0,5–1,0 s em plano longo)")

    # ---- 4. corridas do mesmo tipo ----
    corridas = []
    if planos:
        ini_run = 0
        for k in range(1, len(planos) + 1):
            if k == len(planos) or planos[k].get("tipo") != planos[ini_run].get("tipo"):
                n = k - ini_run
                if n >= 4:
                    corridas.append({"tipo": planos[ini_run].get("tipo"), "planos": [ini_run + 1, k],
                                     "n": n, "inicio_s": _arred(planos[ini_run]["inicio"] / FPS, 2)})
                ini_run = k
    for c in corridas:
        add("AVISO", "CORRIDA_MESMO_TIPO",
            f"{c['n']} planos seguidos do tipo '{c['tipo']}' (planos {c['planos'][0]}–{c['planos'][1]}, a partir de {c['inicio_s']} s)")

    # ---- 5. gancho ----
    gancho = {"janela_s": 5, "planos_5s": None, "cortes_5s": None, "ok": None}
    if total >= 5 * FPS:
        no_gancho = [p for p in planos if p["inicio"] < 5 * FPS]
        gancho["planos_5s"] = len(no_gancho)
        gancho["cortes_5s"] = max(0, len(no_gancho) - 1)
        gancho["ok"] = len(no_gancho) >= 3
        if len(no_gancho) < 3:
            add("AVISO", "GANCHO_LENTO",
                f"gancho com {len(no_gancho)} plano(s) nos primeiros 5 s (alvo 3–4 planos, 2–3 cortes; 1º plano costuma ter ~0,5 s)")
    else:
        gancho["nota"] = "vídeo com menos de 5 s: régua de gancho não se aplica"

    # ---- 6. distribuição por quartos da duração ----
    quartos = []
    for q in range(4):
        a = dur_total * q / 4
        b = dur_total * (q + 1) / 4
        n = sum(1 for p in planos if a <= p["inicio"] / FPS < b)
        quartos.append({"quarto": q + 1, "de_s": _arred(a), "ate_s": _arred(b), "planos": n})
    for q in quartos:
        if q["planos"] == 0 and dur_total >= 20:
            add("AVISO", "QUARTO_VAZIO", f"nenhum plano começa no quarto {q['quarto']} ({q['de_s']}–{q['ate_s']} s): plano longo demais?")

    # ---- 7. bloco "longo": capítulos e âncoras ----
    longo = plano.get("longo")
    capitulos_rel = None
    ancoras_rel = None
    if not isinstance(longo, dict):
        add("AVISO", "SEM_BLOCO_LONGO", "plano sem bloco 'longo' (capitulos/ancoras): capítulos e respiros não conferidos")
    else:
        caps = longo.get("capitulos")
        if isinstance(caps, list) and caps:
            caps_validos = []
            for i, c in enumerate(caps):
                if not isinstance(c, dict) or not isinstance(c.get("inicio"), int) or isinstance(c.get("inicio"), bool):
                    add("ERRO", "CAPITULO_INVALIDO", f"capítulo #{i + 1} sem 'titulo'/'inicio' inteiro")
                    continue
                caps_validos.append({"titulo": str(c.get("titulo", f"Capítulo {i + 1}")), "inicio": c["inicio"], "fim_declarado": c.get("fim")})
            caps_validos.sort(key=lambda c: c["inicio"])
            if caps_validos:
                if caps_validos[0]["inicio"] != 0:
                    add("ERRO", "CAPITULO_NAO_ZERO", f"o 1º capítulo começa em {caps_validos[0]['inicio']} (precisa ser 0)")
                for i, c in enumerate(caps_validos):
                    ini = c["inicio"]
                    if ini != 0 and ini % GRADE != 2:
                        add("ERRO", "CAPITULO_FORA_DA_GRADE", f"capítulo '{c['titulo']}' inicio={ini}: inicio % 3 == {ini % GRADE} (precisa ser 2)")
                    if ini not in inicio_para_indice:
                        add("ERRO", "CAPITULO_NAO_ALINHADO", f"capítulo '{c['titulo']}' começa em {ini}, que não é início de plano (corte precisa cair em início de plano)")
                    if i + 1 < len(caps_validos):
                        fim = caps_validos[i + 1]["inicio"]
                    else:
                        fim = total
                    if c.get("fim_declarado") is not None and c["fim_declarado"] != fim:
                        add("ERRO", "CAPITULO_FIM", f"capítulo '{c['titulo']}' declara fim {c['fim_declarado']}, mas o próximo começa em {fim}")
                    c["fim"] = fim
                    c["dur_s"] = (fim - ini) / FPS
                capitulos_rel = []
                for i, c in enumerate(caps_validos):
                    ini, fim = c["inicio"], c["fim"]
                    if fim <= ini:
                        add("ERRO", "CAPITULO_VAZIO", f"capítulo '{c['titulo']}' com duração <= 0")
                        continue
                    planos_cap = [k for k, p in enumerate(planos) if ini <= p["inicio"] < fim]
                    dur_cap = c["dur_s"]
                    med_cap = statistics.mean(durs_s[k] for k in planos_cap) if planos_cap else None
                    ev_cap = sum(len(eventos_planos[k]) for k in planos_cap)
                    capitulos_rel.append({"n": i + 1, "titulo": c["titulo"], "inicio_s": _arred(ini / FPS),
                                          "fim_s": _arred(fim / FPS), "dur_s": _arred(dur_cap), "planos": len(planos_cap),
                                          "plano_medio_s": _arred(med_cap), "eventos": ev_cap})
                    if dur_total >= 180.0 and (dur_cap < CAP_MIN_S or dur_cap > CAP_MAX_S):
                        add("AVISO", "CAPITULO_DURACAO",
                            f"capítulo {i + 1} '{c['titulo']}' com {dur_cap:.1f} s (faixa de referência {CAP_MIN_S:.0f}–{CAP_MAX_S:.0f} s)")
                    if med_cap is not None and len(planos_cap) >= 3 and (med_cap < 1.5 or med_cap > 4.0):
                        add("AVISO", "CAPITULO_RITMO",
                            f"capítulo {i + 1} '{c['titulo']}' com plano médio {med_cap:.2f} s (fora de 1,5–4,0 s)")
                if len(caps_validos) > 18:
                    add("AVISO", "MUITOS_CAPITULOS", f"{len(caps_validos)} capítulos: as referências usam 16; acima de 18 vira fragmentado")
                # capa no meio do vídeo em tipo de cartela? (informativo)
                nao_cartela = []
                for i, c in enumerate(caps_validos):
                    if c["inicio"] == 0:
                        continue
                    inds = inicio_para_indice.get(c["inicio"], [])
                    if inds and planos[inds[0] - 1].get("tipo") not in ("cartao_rotulo", "palavra_no_papel", "gancho_digitado"):
                        nao_cartela.append(f"cap {i + 1} ({planos[inds[0] - 1].get('tipo')})")
                if nao_cartela:
                    add("INFO", "CAPITULO_SEM_CARTELA",
                        "capítulos que começam sem cartela/cartão de título: " + ", ".join(nao_cartela[:6]))
        else:
            add("AVISO", "SEM_CAPITULOS", "bloco 'longo' sem 'capitulos': capítulos não conferidos")

        ancoras = longo.get("ancoras")
        if isinstance(ancoras, list) and ancoras:
            validas = []
            for i, a in enumerate(ancoras):
                if not isinstance(a, int) or isinstance(a, bool) or a < 0 or a >= total:
                    add("ERRO", "ANCORA_INVALIDA", f"âncora #{i + 1} inválida: {a!r} (precisa ser quadro inteiro entre 0 e {total - 1})")
                    continue
                if a % GRADE != 2:
                    add("ERRO", "ANCORA_FORA_DA_GRADE", f"âncora {a} fora da grade (quadro % 3 precisa ser 2)")
                if a not in inicio_para_indice:
                    add("AVISO", "ANCORA_NO_MEIO", f"âncora {a} ({a / FPS:.1f} s) não está em início de plano: o respiro deve começar num plano")
                validas.append(a)
            validas = sorted(set(validas))
            gaps = []
            ant = 0
            for a in validas:
                gaps.append({"de_s": _arred(ant / FPS), "ate_s": _arred(a / FPS), "s": _arred((a - ant) / FPS)})
                if (a - ant) / FPS > RESPIRO_MAX_S:
                    add("AVISO", "SEM_RESPIRO",
                        f"{((a - ant) / FPS):.1f} s sem âncora entre {ant / FPS:.1f} s e {a / FPS:.1f} s (alvo: respiro a cada 15–25 s; máx. ~30 s)")
                ant = a
            gaps.append({"de_s": _arred(ant / FPS), "ate_s": _arred(total / FPS), "s": _arred((total - ant) / FPS)})
            if (total - ant) / FPS > RESPIRO_MAX_S:
                add("AVISO", "SEM_RESPIRO",
                    f"{((total - ant) / FPS):.1f} s sem âncora no fim, de {ant / FPS:.1f} s até {total / FPS:.1f} s")
            ancoras_rel = {"quadros": validas, "maior_intervalo_s": _arred(max(g["s"] for g in gaps)), "intervalos": gaps}
            # âncora declarada em plano curto e de tipo que não é de respiro
            for a in validas:
                inds = inicio_para_indice.get(a)
                if inds:
                    k = inds[0] - 1
                    if durs_s[k] < 2.0 or planos[k].get("tipo") not in TIPOS_ANCORA:
                        add("INFO", "ANCORA_FRACA",
                            f"âncora em {a / FPS:.1f} s cai em plano {inds[0]} ({planos[k].get('tipo')}, {durs_s[k]:.1f} s): prefira 3–5 s de cartela, moldura_legenda ou foto_pullout calmo")
        else:
            add("AVISO", "SEM_ANCORAS", "bloco 'longo' sem 'ancoras': respiros visuais (a cada 15–25 s) não conferidos")

    erros = sum(1 for a in alertas if a["nivel"] == "ERRO")
    avisos = sum(1 for a in alertas if a["nivel"] == "AVISO")

    rel = {
        "arquivo": str(origem),
        "assinatura": hashlib.sha1(json.dumps(brutos, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12],
        "fps": FPS, "grade": GRADE,
        "total_quadros": total, "duracao_s": _arred(dur_total, 3),
        "planos": len(planos),
        "ritmo": {
            "alvo_s": list(ALVO_MEDIA),
            "media_s": _arred(media, 3), "mediana_s": _arred(mediana, 3),
            "min_s": _arred(durs_s[i_min], 3), "min_plano": i_min + 1,
            "max_s": _arred(durs_s[i_max], 3), "max_plano": i_max + 1,
            "p10_s": _arred(_percentil(durs_s, 0.10), 3), "p90_s": _arred(_percentil(durs_s, 0.90), 3),
            "ok": ritmo_ok if len(planos) >= 2 else None,
            "planos_por_duracao_s": {str(k): sum(1 for d in durs_s if round(d) == k) for k in sorted({round(d) for d in durs_s})},
        },
        "eventos": {"total": total_eventos, "fora_da_grade": len(fora_da_grade), "fora_do_plano": len(fora_de_plano)},
        "gancho": gancho,
        "corridas_mesmo_tipo": corridas,
        "quartos": quartos,
        "capitulos": capitulos_rel,
        "ancoras": ancoras_rel,
        "alertas": alertas,
        "erros": erros, "avisos": avisos,
    }
    return rel


def imprimir(rel):
    r = rel
    print("=== ANÁLISE DE PLANO LONGO (motion-arquivo-longo) ===")
    print(f"arquivo: {r['arquivo']}")
    print(f"duração: {r['duracao_s']:.2f} s ({r['total_quadros']} quadros @ {r['fps']} qps; {r['planos']} planos)")
    ri = r["ritmo"]
    if ri["media_s"] is not None:
        alvo = f"alvo {ri['alvo_s'][0]}–{ri['alvo_s'][1]} s"
        estado = "OK" if ri["ok"] else "FORA DO ALVO"
        print(f"ritmo: média {ri['media_s']:.2f} s | mediana {ri['mediana_s']:.2f} s | mín {ri['min_s']:.2f} s (plano {ri['min_plano']}) | "
              f"máx {ri['max_s']:.2f} s (plano {ri['max_plano']}) | p10 {ri['p10_s']:.2f} | p90 {ri['p90_s']:.2f} | {alvo}: {estado}")
    print(f"eventos com 'quadro': {r['eventos']['total']} (fora da grade: {r['eventos']['fora_da_grade']}; fora do plano: {r['eventos']['fora_do_plano']})")
    g = r["gancho"]
    if g.get("planos_5s") is not None:
        print(f"gancho (0–5 s): {g['planos_5s']} planos, {g['cortes_5s']} corte(s) — {'OK' if g['ok'] else 'LENTO'}")
    if r["corridas_mesmo_tipo"]:
        print("corridas de 4+ planos do mesmo tipo: " + "; ".join(
            f"'{c['tipo']}' x{c['n']} (planos {c['planos'][0]}–{c['planos'][1]})" for c in r["corridas_mesmo_tipo"]))
    else:
        print("corridas de 4+ planos do mesmo tipo: nenhuma")
    print("quartos da duração (planos que começam em cada um): " + " | ".join(
        f"Q{q['quarto']} {q['de_s']:.0f}–{q['ate_s']:.0f} s: {q['planos']}" for q in r["quartos"]))
    if r["capitulos"]:
        print(f"capítulos: {len(r['capitulos'])}")
        print("  # | início | dur_s | planos | plano_médio_s | título")
        for c in r["capitulos"]:
            mm, ss = divmod(int(round(c["inicio_s"])), 60)
            print(f"  {c['n']:2d} | {mm:02d}:{ss:02d} | {c['dur_s']:6.1f} | {c['planos']:4d} | {c['plano_medio_s'] or 0:6.2f} | {c['titulo']}")
    elif r["capitulos"] is not None:
        print("capítulos: nenhum")
    if r["ancoras"]:
        print(f"âncoras: {len(r['ancoras']['quadros'])} | maior intervalo sem âncora: {r['ancoras']['maior_intervalo_s']:.1f} s (alvo <= {RESPIRO_MAX_S:.0f} s)")
    print()
    erros = [a for a in r["alertas"] if a["nivel"] == "ERRO"]
    avisos = [a for a in r["alertas"] if a["nivel"] == "AVISO"]
    infos = [a for a in r["alertas"] if a["nivel"] == "INFO"]
    if not r["alertas"]:
        print("Alertas: nenhum — plano dentro da régua longa.")
    for a in erros + avisos + infos:
        print(f"[{a['nivel']}] {a['codigo']}: {a['msg']}")
    print(f"\nResumo: {len(erros)} erro(s) bloqueador(es), {len(avisos)} aviso(s). "
          + ("REPROVADO: corrija os erros antes de renderizar." if erros else "Pode seguir (avisos não bloqueiam)."))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Analisa plano.json de vídeo longo (motion-arquivo-longo).")
    ap.add_argument("plano", help="pasta do projeto (com plano.json) ou caminho do plano.json")
    ap.add_argument("--json", dest="json_out", default=None, help="grava o relatório completo em JSON neste caminho")
    ap.add_argument("--silencioso", action="store_true", help="não imprime o relatório legível")
    a = ap.parse_args(argv)
    alvo = Path(a.plano).expanduser()
    arq = alvo / "plano.json" if alvo.is_dir() else alvo
    if not arq.is_file():
        print(f"ERRO: plano não encontrado: {arq}", file=sys.stderr)
        return 2
    try:
        plano = json.loads(arq.read_text(encoding="utf-8"))
        rel = analisar(plano, origem=str(arq))
    except Exception as e:  # JSON inválido, sem planos...
        print(f"ERRO: não consegui analisar {arq}: {e}", file=sys.stderr)
        return 2
    if not a.silencioso:
        imprimir(rel)
    if a.json_out:
        p = Path(a.json_out).expanduser()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
        if not a.silencioso:
            print(f"relatório JSON: {p}")
    return 1 if rel["erros"] else 0


if __name__ == "__main__":
    sys.exit(main())
