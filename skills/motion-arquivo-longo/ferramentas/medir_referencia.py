#!/usr/bin/env python3
"""
Mede um vídeo de referência LOCAL (mp4/mov/mkv/webm...) como régua de estilo — sem reutilizar a mídia.

    python3 medir_referencia.py <video.mp4> [-o saida.json] [--limiar 0.30] [--min-corte-s 0.4]
                                [--sem-cenas] [--ffmpeg CAMINHO] [--ffprobe CAMINHO]

O que mede (precisa de ffprobe e ffmpeg no PATH — no celular não tem; rode no Colab, onde já vêm instalados):
  - ffprobe: duração, fps, largura x altura, proporção (9:16, 16:9, ...), codecs, áudio;
  - ffmpeg scene detection (select='gt(scene,λ)', showinfo): tempos de corte -> nº de planos, duração média/mediana,
    p10/p90, faixas (<1 s, 1–3 s, 3–6 s, >6 s) e um palpite de ritmo (reel x explicador longo);
  - ffmpeg ebur128=peak=true: loudness integrado (LUFS), LRA (LU) e true peak (dBFS).

NÃO baixa vídeo, NÃO copia trecho, NÃO guarda transcrição. O vídeo de referência fica na pasta do projeto do
usuário e nunca entra na entrega. Use os números como régua (ver referencias/referencia-link.md).

Saída: relatório legível no terminal + JSON (padrão: ao lado do vídeo, <nome>_medicao.json).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def rodar(cmd, timeout=None):
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout)


def _auto_float(txt):
    try:
        return float(str(txt).split("/")[0])
    except Exception:
        return None


def _fps_ratio(rate):
    if not rate:
        return None
    try:
        if "/" in str(rate):
            a, b = str(rate).split("/", 1)
            b = float(b)
            return float(a) / b if b else None
        return float(rate)
    except Exception:
        return None


def classificar_aspecto(w, h):
    if not w or not h:
        return None
    ar = w / h
    if abs(ar - 9 / 16) < 0.02:
        return "9:16 (vertical)"
    if abs(ar - 16 / 9) < 0.03:
        return "16:9 (horizontal)"
    if abs(ar - 1.0) < 0.02:
        return "1:1 (quadrado)"
    if abs(ar - 4 / 5) < 0.03:
        return "4:5 (vertical)"
    if abs(ar - 4 / 3) < 0.03:
        return "4:3 (horizontal)"
    return f"{w}:{h}"


def percentil(vals, p):
    if not vals:
        return None
    s = sorted(vals)
    if len(s) == 1:
        return s[0]
    pos = (len(s) - 1) * p
    lo = int(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] * (1 - (pos - lo)) + s[hi] * (pos - lo)


def medir(video, limiar=0.30, min_corte_s=0.40, sem_cenas=False, ffmpeg=None, ffprobe=None, timeout=None):
    video = Path(video).expanduser().resolve()
    if not video.is_file():
        raise SystemExit(f"ERRO: vídeo não encontrado: {video}")
    ffprobe = ffprobe or shutil.which("ffprobe")
    ffmpeg = ffmpeg or shutil.which("ffmpeg")
    if not ffprobe:
        raise SystemExit("ERRO: ffprobe não encontrado no PATH (no celular não tem; rode no Colab).")
    alertas = []

    # ---- ffprobe ----
    r = rodar([ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video)], timeout=timeout)
    if r.returncode != 0:
        raise SystemExit(f"ERRO: ffprobe falhou: {r.stderr.strip()[:400]}")
    info = json.loads(r.stdout)
    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    au = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v:
        raise SystemExit("ERRO: o arquivo não tem stream de vídeo")
    fmt = info.get("format", {})
    dur = float(fmt.get("duration") or v.get("duration") or 0) or None
    if not dur:
        raise SystemExit("ERRO: não consegui ler a duração do vídeo")
    w, h = int(v.get("width") or 0), int(v.get("height") or 0)
    fps = _fps_ratio(v.get("avg_frame_rate")) or _fps_ratio(v.get("r_frame_rate"))
    aspecto = classificar_aspecto(w, h)

    rel = {
        "arquivo": str(video),
        "medido_em": datetime.now().isoformat(timespec="seconds"),
        "duracao_s": round(dur, 3),
        "largura": w, "altura": h, "aspecto": aspecto,
        "fps": round(fps, 3) if fps else None,
        "video_codec": v.get("codec_name"),
        "audio": None,
        "cortes": None,
        "loudness": None,
        "alertas": alertas,
    }
    if au:
        rel["audio"] = {"codec": au.get("codec_name"), "canais": au.get("channels"), "taxa_hz": _auto_float(au.get("sample_rate"))}

    # ---- alertas de proporção (contexto do motor) ----
    if aspecto and aspecto.startswith("9:16"):
        alertas.append("referência 9:16 (vertical): mesmo enquadramento do motor motion-arquivo")
    elif aspecto and aspecto.startswith("16:9"):
        alertas.append("referência 16:9 (horizontal): o motor motion-arquivo renderiza 9:16 — use a referência só como régua de "
                       "estrutura/ritmo/narração, não de enquadramento")

    # ---- cenas / cortes ----
    if not sem_cenas:
        if not ffmpeg:
            alertas.append("ffmpeg não encontrado: detecção de cortes e loudness não medidas")
        else:
            filtro = f"select='gt(scene,{limiar})',showinfo"
            rc = rodar([ffmpeg, "-hide_banner", "-nostats", "-i", str(video), "-an", "-vf", filtro, "-f", "null", "-"], timeout=timeout)
            txt = (rc.stderr or "") + "\n" + (rc.stdout or "")
            tempos = []
            for line in txt.splitlines():
                if "Parsed_showinfo" in line or "showinfo" in line:
                    m = re.search(r"pts_time:\s*([0-9]+(?:\.[0-9]+)?)", line)
                    if m:
                        tempos.append(float(m.group(1)))
            tempos = sorted(set(t for t in tempos if 0.05 < t < dur - 0.05))
            # cortes muito colados viram um só (flash/transição rápida)
            cortes = []
            ultimo = 0.0
            for t in tempos:
                if t - ultimo >= min_corte_s:
                    cortes.append(t)
                    ultimo = t
            limites = [0.0] + cortes + [dur]
            planos = [b - a for a, b in zip(limites, limites[1:]) if b - a > 0.01]
            faixas = {"<1s": 0, "1-3s": 0, "3-6s": 0, ">6s": 0}
            for d in planos:
                if d < 1:
                    faixas["<1s"] += 1
                elif d < 3:
                    faixas["1-3s"] += 1
                elif d <= 6:
                    faixas["3-6s"] += 1
                else:
                    faixas[">6s"] += 1
            media = sum(planos) / len(planos) if planos else None
            rel["cortes"] = {
                "metodo": "ffmpeg scene detection (select='gt(scene,λ)', showinfo)",
                "limiar": limiar, "min_corte_s": min_corte_s,
                "n_cortes": len(cortes), "n_planos": len(planos),
                "media_s": round(media, 3) if media else None,
                "mediana_s": round(percentil(planos, 0.5), 3) if planos else None,
                "p10_s": round(percentil(planos, 0.10), 3) if planos else None,
                "p90_s": round(percentil(planos, 0.90), 3) if planos else None,
                "min_s": round(min(planos), 3) if planos else None,
                "max_s": round(max(planos), 3) if planos else None,
                "faixas": faixas,
                "cortes_s": [round(t, 3) for t in cortes],
            }
            if media:
                if media < 1.5:
                    alertas.append(f"plano médio {media:.2f} s (< 1,5 s): ritmo de reel curto; não é ritmo de vídeo longo")
                elif media < 2.0:
                    alertas.append(f"plano médio {media:.2f} s (1,5–2,0 s): corte rápido; confira se cada plano tem evento interno")
                elif media <= 4.5:
                    alertas.append(f"plano médio {media:.2f} s (2,0–4,5 s): ritmo compatível com explicador/documentário longo")
                else:
                    alertas.append(f"plano médio {media:.2f} s (> 4,5 s): planos longos — garanta movimento/evento interno")
                if len(planos) > 1 and faixas["<1s"] / len(planos) > 0.25 and media >= 2.0:
                    alertas.append("mais de 25% dos planos com < 1 s: pode ser flash/transição ou detecção ruidosa; ajuste --limiar")

            # ---- loudness ----
            if au:
                rl = rodar([ffmpeg, "-hide_banner", "-nostats", "-i", str(video), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], timeout=timeout)
                lt = (rl.stderr or "") + "\n" + (rl.stdout or "")
                i_l = re.findall(r"I:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LUFS", lt)
                lra = re.findall(r"LRA:\s*([0-9]+(?:\.[0-9]+)?)\s*LU", lt)
                tp = re.findall(r"Peak:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*dBFS", lt)
                if i_l:
                    rel["loudness"] = {
                        "integrado_lufs": float(i_l[-1]),
                        "lra_lu": float(lra[-1]) if lra else None,
                        "true_peak_dbfs": float(tp[-1]) if tp else None,
                        "metodo": "ffmpeg ebur128=peak=true (resumo no fim da saída)",
                    }
                    integ = rel["loudness"]["integrado_lufs"]
                    if integ > -10:
                        alertas.append(f"loudness {integ:.1f} LUFS: muito alto (acima de -10 LUFS) — referência pode estar comprimida demais")
                    elif integ > -12:
                        alertas.append(f"loudness {integ:.1f} LUFS: alto (alvo típico de entrega -14 LUFS)")
                    elif integ < -20:
                        alertas.append(f"loudness {integ:.1f} LUFS: baixo (alvo típico de entrega -14 LUFS)")
                    else:
                        alertas.append(f"loudness {integ:.1f} LUFS: na faixa usual de entrega (-20 a -12; alvo -14)")
                else:
                    alertas.append("não consegui ler o loudness integrado do ebur128")

    return rel


def _hms(seg):
    seg = int(round(seg or 0))
    h, resto = divmod(seg, 3600)
    m, s = divmod(resto, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def imprimir(rel):
    print("=== MEDIÇÃO DE REFERÊNCIA (motion-arquivo-longo) ===")
    print(f"arquivo: {rel['arquivo']}")
    print(f"duração: {_hms(rel['duracao_s'])} ({rel['duracao_s']:.1f} s) | {rel['largura']}x{rel['altura']} | {rel['fps']} fps | "
          f"{rel['aspecto']} | {rel['video_codec']}")
    if rel["audio"]:
        a = rel["audio"]
        print(f"áudio: {a['codec']}, {a['canais']} canal(is), {int(a['taxa_hz']) if a['taxa_hz'] else '?'} Hz")
    if rel["loudness"]:
        l = rel["loudness"]
        print(f"loudness: {l['integrado_lufs']} LUFS | LRA {l['lra_lu']} LU | true peak {l['true_peak_dbfs']} dBFS")
    c = rel["cortes"]
    if c:
        print(f"cortes: {c['n_cortes']} (limiar {c['limiar']}, mín {c['min_corte_s']} s) -> {c['n_planos']} planos")
        print(f"plano médio: {c['media_s']} s | mediana {c['mediana_s']} s | p10 {c['p10_s']} s | p90 {c['p90_s']} s | "
              f"mín {c['min_s']} s | máx {c['max_s']} s")
        print("faixas: " + " | ".join(f"{k}: {v}" for k, v in c["faixas"].items()))
    if rel["alertas"]:
        print("\nLeitura:")
        for a in rel["alertas"]:
            print(f"  - {a}")
    else:
        print("\n(sem leitura automática — cenas não medidas)")
    print("\nLembrete: a referência serve de régua (ritmo/estrutura/loudness). Nada da mídia dela entra na entrega.")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mede um vídeo de referência local (ffprobe + ffmpeg scene + ebur128).")
    ap.add_argument("video", help="arquivo de vídeo local (ex.: referencia.mp4)")
    ap.add_argument("-o", "--out", default=None, help="JSON de saída (padrão: <vídeo>_medicao.json ao lado do vídeo)")
    ap.add_argument("--limiar", type=float, default=0.30, help="sensibilidade de scene detection (0–1; padrão 0.30; animação costuma pedir 0.15–0.25)")
    ap.add_argument("--min-corte-s", type=float, default=0.40, help="cortes mais próximos que isso viram um só (padrão 0.4 s)")
    ap.add_argument("--sem-cenas", action="store_true", help="não roda scene detection (só metadados)")
    ap.add_argument("--ffmpeg", default=None, help="caminho do ffmpeg (padrão: PATH)")
    ap.add_argument("--ffprobe", default=None, help="caminho do ffprobe (padrão: PATH)")
    ap.add_argument("--silencioso", action="store_true", help="não imprime o relatório legível")
    ap.add_argument("--timeout", type=float, default=None, help="timeout em segundos para cada chamada ffmpeg/ffprobe (padrão: sem limite)")
    a = ap.parse_args(argv)
    rel = medir(a.video, limiar=a.limiar, min_corte_s=a.min_corte_s, sem_cenas=a.sem_cenas,
                ffmpeg=a.ffmpeg, ffprobe=a.ffprobe, timeout=a.timeout)
    out = Path(a.out).expanduser() if a.out else Path(rel["arquivo"]).with_name(Path(rel["arquivo"]).stem + "_medicao.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
    if not a.silencioso:
        imprimir(rel)
        print(f"JSON: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
