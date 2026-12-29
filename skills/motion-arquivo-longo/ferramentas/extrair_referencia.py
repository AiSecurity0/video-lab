#!/usr/bin/env python3
"""
Lê um link de vídeo do YouTube e extrai SÓ o que serve de régua de vídeo longo:
metadados públicos, capítulos (marcadores do vídeo), transcrição (via youtube-transcript-api, opcional) e
estatísticas de ritmo (palavras, palavras/min, gancho dos primeiros 15/30/60 s, duração dos capítulos).

    python3 extrair_referencia.py <url-ou-id> [-o pasta_saida] [--lang en] [--sem-transcricao]
                                  [--guardar-transcricao] [--pylib pasta]

Saída:
  <pasta>/referencia_<id>.json   (números + capítulos; não guarda a transcrição por padrão)
  <pasta>/referencia_<id>.md     (tabela legível)
  <pasta>/transcricao_<id>.txt   (só com --guardar-transcricao; arquivo local para análise, nunca redistribuir)

NÃO baixa o vídeo, NÃO baixa áudio/imagem. A transcrição é texto de terceiro: use apenas para medir ritmo e
estrutura; nunca copie trechos para o roteiro nem para a entrega.

Dependência opcional: youtube-transcript-api (`pip install youtube-transcript-api`, ou aponte --pylib para a
pasta onde ela foi instalada com `pip install --target`). Sem ela, o script ainda mede metadados e capítulos.
Precisa de internet (roda no celular ou no Colab).
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")


def extrair_id(url):
    s = url.strip()
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|embed/|live/|v/))([A-Za-z0-9_-]{11})", s)
    if not m:
        m = re.search(r"^([A-Za-z0-9_-]{11})$", s)
    if not m:
        raise SystemExit("ERRO: URL/ID do YouTube não reconhecido. Ex.: https://youtu.be/XXXXXXXXXXX")
    return m.group(1)


def baixar(url, timeout=30, cabecalhos=None):
    h = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"}
    if cabecalhos:
        h.update(cabecalhos)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        charset = r.headers.get_content_charset() or "utf-8"
        return r.read().decode(charset, errors="replace")


def segs_para_s(txt):
    p = [int(x) for x in txt.split(":")]
    if len(p) == 2:
        return p[0] * 60 + p[1]
    if len(p) == 3:
        return p[0] * 3600 + p[1] * 60 + p[2]
    return None


def achar_player_response(html):
    i = html.find("ytInitialPlayerResponse")
    if i < 0:
        return None
    j = html.find("{", i)
    if j < 0:
        return None
    try:
        d, _ = json.JSONDecoder().raw_decode(html[j:])
        return d if isinstance(d, dict) else None
    except Exception:
        return None


def parse_capitulos(html, dur):
    """Marcadores de capítulo do player (YouTube). Devolve [(inicio_s, titulo)] ordenado."""
    padroes = [
        r'"macroMarkersListItemRenderer":\{"title":\{"simpleText":"((?:[^"\\]|\\.)*)"\},"timeDescription":\{[^{}]*"simpleText":"([0-9:]+)"',
        r'"title":\{"simpleText":"((?:[^"\\]|\\.)*)"\},"timeDescription":\{.{0,220}?"simpleText":"([0-9:]+)"',
    ]
    achados = []
    for pat in padroes:
        for m in re.finditer(pat, html):
            titulo = m.group(1).replace('\\"', '"').replace("\\u0026", "&").replace("\\\\", "\\").strip()
            ts = m.group(2)
            if not re.match(r"^[0-9]+:[0-9]{2}(:[0-9]{2})?$", ts):
                continue
            t = segs_para_s(ts)
            if t is None or t < 0 or (dur and t > dur):
                continue
            item = (t, titulo)
            if all(x[0] != t for x in achados):
                achados.append(item)
        if achados:
            break
    achados.sort(key=lambda x: x[0])
    return achados


def buscar_transcricao(vid, lang, pylib):
    if pylib:
        sys.path.insert(0, str(Path(pylib).expanduser()))
    try:
        from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore
    except Exception:
        return None, ("youtube-transcript-api não instalado — rode `pip install youtube-transcript-api` "
                      "(ou --pylib <pasta>). Sem transcrição, metadados e capítulos continuam valendo.")
    try:
        if hasattr(YouTubeTranscriptApi, "fetch"):
            tr = YouTubeTranscriptApi().fetch(vid, languages=[lang])
            segs = []
            for x in tr:
                start = float(getattr(x, "start", 0.0))
                dur = float(getattr(x, "duration", 0.0))
                text = getattr(x, "text", "") or ""
                segs.append({"start": start, "duration": dur, "text": " ".join(text.split())})
        else:  # API antiga
            tr = YouTubeTranscriptApi.get_transcript(vid, languages=[lang])
            segs = [{"start": float(x.get("start", 0.0)), "duration": float(x.get("duration", 0.0)),
                     "text": " ".join((x.get("text") or "").split())} for x in tr]
        if not segs:
            return None, "transcrição vazia"
        return segs, None
    except Exception as e:
        msg = f"{type(e).__name__}: {str(e)[:300]}"
        return None, msg


def hms(seg):
    seg = int(round(seg or 0))
    h, r = divmod(seg, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mede um vídeo do YouTube (metadados, capítulos, transcrição) como referência de vídeo longo.")
    ap.add_argument("url", help="URL do YouTube ou ID de 11 caracteres")
    ap.add_argument("-o", "--saida-dir", default=".", help="pasta de saída (padrão: pasta atual)")
    ap.add_argument("--lang", default="en", help="idioma da transcrição/legenda (padrão: en)")
    ap.add_argument("--sem-transcricao", action="store_true", help="não tenta baixar a transcrição")
    ap.add_argument("--guardar-transcricao", action="store_true", help="grava também transcricao_<id>.txt localmente (não redistribua)")
    ap.add_argument("--pylib", default=None, help="pasta extra para importar youtube_transcript_api (pip install --target)")
    ap.add_argument("--timeout", type=float, default=30.0, help="timeout de rede em segundos (padrão 30)")
    a = ap.parse_args(argv)

    vid = extrair_id(a.url)
    url_watch = f"https://www.youtube.com/watch?v={vid}&hl=en"
    oembed, html = None, None
    erros_rede = []
    try:
        oembed = json.loads(baixar(f"https://www.youtube.com/oembed?url=https://youtu.be/{vid}&format=json", timeout=a.timeout))
    except Exception as e:
        erros_rede.append(f"oembed: {type(e).__name__}: {e}")
    try:
        html = baixar(url_watch, timeout=a.timeout)
    except Exception as e:
        erros_rede.append(f"watch: {type(e).__name__}: {e}")
    if html is None and oembed is None:
        raise SystemExit("ERRO: não consegui acessar o YouTube: " + "; ".join(erros_rede))

    player = achar_player_response(html) if html else None
    vd = (player or {}).get("videoDetails", {}) or {}
    micro = ((player or {}).get("microformat", {}) or {}).get("playerMicroformatRenderer", {}) or {}
    titulo = vd.get("title") or (oembed or {}).get("title") or "?"
    canal = vd.get("author") or (oembed or {}).get("author_name") or "?"
    dur = int(vd.get("lengthSeconds") or 0)
    if not dur and micro.get("lengthSeconds"):
        try:
            dur = int(micro["lengthSeconds"])
        except Exception:
            dur = 0
    views = int(vd.get("viewCount") or 0)
    publish = micro.get("publishDate")
    categoria = micro.get("category")
    caps = parse_capitulos(html, dur) if html else []
    if caps and dur and caps[0][0] > 0:
        caps.insert(0, (0, "Abertura"))
    if html is not None and not caps:
        print("aviso: nenhum marcador de capítulo encontrado nesta página (o vídeo pode não ter capítulos).", flush=True)

    # ---- transcrição ----
    segs, erro_tr = None, None
    if a.sem_transcricao:
        erro_tr = "desligada (--sem-transcricao)"
    else:
        segs, erro_tr = buscar_transcricao(vid, a.lang, a.pylib)

    palavras, wpm, gancho = None, None, {}
    if segs:
        texto_seg = [s["text"] for s in segs]
        palavras = sum(len(t.split()) for t in texto_seg)
        wpm = round(palavras / (dur / 60), 1) if dur else None
        for jan in (15, 30, 60):
            gancho[f"primeiros_{jan}s_palavras"] = len(" ".join(s["text"] for s in segs if s["start"] < jan).split())
        fim_tr = max((s["start"] + s["duration"]) for s in segs)
        if dur and fim_tr < dur * 0.85:
            gancho["observacao"] = f"a transcrição termina em {fim_tr:.0f} s de {dur} s — pode estar incompleta"
    elif erro_tr and not a.sem_transcricao:
        print(f"aviso: transcrição não obtida ({erro_tr})", flush=True)

    # ---- capítulos com duração ----
    cap_rel = []
    if caps and dur:
        for i, (ini, tit) in enumerate(caps):
            fim = caps[i + 1][0] if i + 1 < len(caps) else dur
            reg = {"n": i + 1, "titulo": tit, "inicio_s": ini, "fim_s": fim, "dur_s": fim - ini}
            if segs:
                pcap = sum(len(s["text"].split()) for s in segs if ini <= s["start"] < fim)
                reg["palavras"] = pcap
                reg["palavras_por_min"] = round(pcap / ((fim - ini) / 60), 1) if fim > ini else None
            cap_rel.append(reg)
    durs = [c["dur_s"] for c in cap_rel]

    rel = {
        "id": vid, "url": f"https://www.youtube.com/watch?v={vid}",
        "titulo": titulo, "canal": canal, "medido_em": datetime.now().isoformat(timespec="seconds"),
        "duracao_s": dur, "duracao": hms(dur), "views": views, "publicado": publish, "categoria": categoria,
        "transcricao": {"idioma": a.lang, "segmentos": len(segs) if segs else 0, "erro": erro_tr},
        "palavras": palavras, "palavras_por_min": wpm, "gancho": gancho,
        "capitulos": cap_rel,
        "capitulos_resumo": None,
        "avisos": [],
    }
    if durs:
        rel["capitulos_resumo"] = {
            "n": len(durs), "media_s": round(statistics.mean(durs), 1), "mediana_s": round(statistics.median(durs), 1),
            "min_s": min(durs), "max_s": max(durs),
        }
        if any(d <= 0 for d in durs):
            rel["avisos"].append("há capítulos com duração <= 0 (marcadores fora de ordem?)")
        if statistics.mean(durs) > 160 or statistics.mean(durs) < 45:
            rel["avisos"].append(f"capítulo médio {statistics.mean(durs):.0f} s: fora da faixa das referências (média 81–93 s)")
    if wpm:
        if wpm < 140:
            rel["avisos"].append(f"narração lenta: {wpm} palavras/min (referências ~172–173)")
        elif wpm > 195:
            rel["avisos"].append(f"narração muito rápida: {wpm} palavras/min (referências ~172–173)")
        elif not (160 <= wpm <= 185):
            rel["avisos"].append(f"narração em {wpm} palavras/min (referências ~172–173)")
    if erros_rede:
        rel["avisos"].extend(erros_rede)

    outdir = Path(a.saida_dir).expanduser()
    outdir.mkdir(parents=True, exist_ok=True)
    jp = outdir / f"referencia_{vid}.json"
    mp = outdir / f"referencia_{vid}.md"

    # ---- markdown legível ----
    L = [f"# Referência — {titulo}", "",
         f"- **URL:** {rel['url']}",
         f"- **Canal:** {canal}",
         f"- **Duração:** {hms(dur)} ({dur} s)",
         f"- **Publicado:** {publish or '?'} | **Categoria:** {categoria or '?'} | **Views:** {views}",
         ]
    if palavras:
        L.append(f"- **Narração:** {palavras} palavras | {wpm} palavras/min | gancho: "
                 + ", ".join(f"{v} palavras em {k.replace('primeiros_', '').replace('_palavras', '')}"
                             for k, v in gancho.items() if k.startswith("primeiros_")))
    elif erro_tr:
        L.append(f"- **Transcrição:** não medida ({erro_tr})")
    if rel["capitulos_resumo"]:
        cr = rel["capitulos_resumo"]
        L.append(f"- **Capítulos:** {cr['n']} | duração média {cr['media_s']} s | mediana {cr['mediana_s']} s | "
                 f"mín {cr['min_s']} s | máx {cr['max_s']} s")
    L.append("")
    if cap_rel:
        L += ["| # | início | dur (s) | palavras | pal/min | título |", "| --- | --- | --- | --- | --- | --- |"]
        for c in cap_rel:
            L.append(f"| {c['n']} | {hms(c['inicio_s'])} | {c['dur_s']} | {c.get('palavras', '—')} | "
                     f"{c.get('palavras_por_min', '—')} | {c['titulo'].replace('|', '/')} |")
        L.append("")
    else:
        L += ["_Sem marcadores de capítulo na página._", ""]
    if rel["avisos"]:
        L += ["## Avisos", ""] + [f"- {x}" for x in rel["avisos"]] + [""]
    L += ["---", "",
          "_Uso: régua de estrutura e ritmo. A mídia (vídeo, áudio, imagens) da referência não é baixada nem entra na "
          "entrega; a transcrição, quando guardada, é para análise local — não copie trechos para roteiro nem redistribua._", ""]
    jp.write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
    mp.write_text("\n".join(L), encoding="utf-8")
    if segs and a.guardar_transcricao:
        tp = outdir / f"transcricao_{vid}.txt"
        with open(tp, "w", encoding="utf-8") as f:
            for s in segs:
                f.write(f"[{s['start']:7.2f}] {s['text']}\n")
        print(f"transcrição local (não redistribua): {tp}")

    # ---- terminal ----
    print(f"== REFERÊNCIA {vid} ==")
    print(f"{titulo} — {canal}")
    print(f"duração {hms(dur)} ({dur} s) | {views} views | publicado {publish or '?'}")
    if palavras:
        print(f"narração: {palavras} palavras | {wpm} palavras/min | "
              + ", ".join(f"{v} palavras/{k.split('_')[1].rstrip('s')}" for k, v in gancho.items() if k.startswith("primeiros_")))
    elif erro_tr:
        print(f"transcrição: {erro_tr}")
    if cap_rel:
        cr = rel["capitulos_resumo"]
        print(f"capítulos: {cr['n']} | média {cr['media_s']} s | mediana {cr['mediana_s']} s | faixa {cr['min_s']}–{cr['max_s']} s")
        for c in cap_rel:
            pal = f"  {c['palavras']:>4} palavras" if "palavras" in c else ""
            print(f"  {hms(c['inicio_s']):>6}  {c['dur_s']:>4} s{pal}  {c['titulo']}")
    else:
        print("capítulos: nenhum encontrado")
    for x in rel["avisos"]:
        print(f"aviso: {x}")
    print(f"JSON: {jp}")
    print(f"MD:   {mp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
