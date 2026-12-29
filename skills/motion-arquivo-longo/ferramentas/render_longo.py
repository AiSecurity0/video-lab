#!/usr/bin/env python3
"""
Render de vídeo LONGO no motor motion-arquivo, em blocos (resumível) + concat + mixagem.

    mvpy render_longo.py <projeto> [--chunk-s 30] [--crf 14] [--nome longo_final.mp4]
                         [--trilha pad_documental] [--sem-mix] [--forcar] [--simular]
                         [--ate-quadro N] [--blocos-dir DIR] [--motor DIR] [--apagar-blocos]

Por que existe: `render.py` do motor faz a peça inteira num processo só. Num vídeo de 5–20 min no Colab
(CPU, ~0,46 s/quadro) isso leva de 1 a 4+ horas e, se a sessão cair, perde-se tudo. Aqui o vídeo é cortado em
blocos de ~30 s (sempre em início de plano), cada bloco é renderizado pelo render.py do motor em um arquivo
separado e anotado num manifesto; ao rodar de novo, blocos já prontos são reaproveitados. No fim:
  1) concatena os vídeos (cópia de stream, sem recodificar);
  2) casa o vídeo com a narração ORIGINAL inteira (o áudio de cada bloco é descartado; evita emenda de AAC);
  3) chama mixar.py do motor com a trilha pedida (padrão: pad_documental);
  4) grava saida/<nome> e saida/relatorio_render_longo.json.

O motor é achado em --motor, na variável MOTION_ARQUIVO_SKILL, em
/content/edit-labs-ai/plugins/edit-labs-ai/skills/motion-arquivo (Colab) ou na skill motion-arquivo irmã.

Blocos: por padrão em <projeto>/saida/longo_blocos/. No Colab, /content é apagado quando a sessão cai:
monte o Google Drive e aponte --blocos-dir para lá (e guarde o projeto lá também).

--simular: só mostra o plano de blocos, comandos e estimativa de tempo (não renderiza nada).
--forcar: refaz todos os blocos (use depois de mudar assets/ ou o motor sem mudar o plano.json).
--ate-quadro N: render parcial (pré-visualização); ignora a mixagem.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

FPS = 30
S_POR_QUADRO_COLAB = 0.46          # medido no Colab CPU (1080x1920, 30 qps); só para estimativa
ENGINE_PADRAO_COLAB = "/content/edit-labs-ai/plugins/edit-labs-ai/skills/motion-arquivo"


def achar_motor(explicito):
    cands = []
    if explicito:
        cands.append(Path(explicito))
    env = os.environ.get("MOTION_ARQUIVO_SKILL")
    if env:
        cands.append(Path(env))
    cands.append(Path(ENGINE_PADRAO_COLAB))
    cands.append(Path.home() / ".claude" / "skills" / "motion-arquivo")
    cands.append(Path(__file__).resolve().parent.parent.parent / "motion-arquivo")
    for c in cands:
        try:
            c = c.expanduser().resolve()
        except OSError:
            continue
        if (c / "ferramentas" / "render.py").is_file() and (c / "motor" / "projeto.py").is_file():
            return c
    return None


def carregar_projeto(proj):
    pj = proj / "plano.json"
    if not pj.is_file():
        raise SystemExit(f"ERRO: não achei {pj}")
    bruto = pj.read_bytes()
    try:
        plano = json.loads(bruto.decode("utf-8"))
    except Exception as e:
        raise SystemExit(f"ERRO: plano.json inválido: {e}")
    brutos = plano.get("planos")
    if not isinstance(brutos, list) or not brutos:
        raise SystemExit("ERRO: plano.json sem 'planos'")
    planos = []
    for i, p in enumerate(brutos):
        ini, fim = p.get("inicio"), p.get("fim")
        if not (isinstance(ini, int) and isinstance(fim, int) and not isinstance(ini, bool) and not isinstance(fim, bool)) or fim <= ini:
            raise SystemExit(f"ERRO: plano #{i + 1} com 'inicio'/'fim' inválidos ({ini!r}, {fim!r})")
        planos.append(p)
    planos.sort(key=lambda p: (p["inicio"], p["fim"]))
    if planos[0]["inicio"] != 0:
        raise SystemExit(f"ERRO: o 1º plano tem de começar em 0 (está em {planos[0]['inicio']})")
    for a, b in zip(planos, planos[1:]):
        if a["fim"] != b["inicio"]:
            raise SystemExit(f"ERRO: planos não contíguos: fim {a['fim']} != início {b['inicio']}")
        if b["inicio"] % 3 != 2:
            print(f"AVISO: plano em {b['inicio']} fora da grade (inicio % 3 != 2) — o motor ainda renderiza, mas confira", flush=True)
    total = planos[-1]["fim"]
    audio = (proj / plano.get("audio", "audio/narracao.wav")).resolve()
    assinatura = hashlib.sha1(bruto).hexdigest()[:16]
    return plano, planos, total, audio, assinatura


def montar_blocos(planos, limite, chunk_s, min_cauda_s=8.0):
    """Corta em inícios de plano; fecha um bloco quando passa de chunk_s. Junta cauda < min_cauda_s ao anterior."""
    alvo = int(round(chunk_s * FPS))
    blocos, de = [], 0
    for i, p in enumerate(planos):
        fim = min(p["fim"], limite)
        ultimo = i == len(planos) - 1
        if fim <= de:
            continue
        if ultimo or (fim - de) >= alvo:
            blocos.append((de, fim))
            de = fim
    if de < limite:
        blocos.append((de, limite))
    if len(blocos) > 1 and (blocos[-1][1] - blocos[-1][0]) < min_cauda_s * FPS:
        a, _ = blocos[-2]
        _, d = blocos[-1]
        blocos[-2:] = [(a, d)]
    return blocos


def _manifest_path(blocos_dir):
    return blocos_dir / "manifest.json"


def carregar_manifest(blocos_dir, assinatura):
    mp = _manifest_path(blocos_dir)
    if mp.is_file():
        try:
            m = json.loads(mp.read_text(encoding="utf-8"))
        except Exception:
            m = {}
        if isinstance(m, dict) and m.get("assinatura") == assinatura and isinstance(m.get("blocos"), dict):
            return m
        print("aviso: plano.json mudou desde o último render — manifesto de blocos será reiniciado", flush=True)
    return {"assinatura": assinatura, "blocos": {}}


def salvar_manifest(blocos_dir, m):
    blocos_dir.mkdir(parents=True, exist_ok=True)
    mp = _manifest_path(blocos_dir)
    tmp = mp.with_suffix(".tmp")
    tmp.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, mp)


def contar_quadros(arquivo):
    """Nº de pacotes de vídeo via ffprobe; None se ffprobe não existir ou falhar."""
    fp = shutil.which("ffprobe")
    if not fp:
        return None
    try:
        r = subprocess.run([fp, "-v", "error", "-select_streams", "v:0", "-count_packets",
                            "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(arquivo)],
                           capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            return None
        txt = r.stdout.strip().splitlines()[0].split(",")[0].strip()
        return int(txt)
    except Exception:
        return None


def sonda_video(arquivo):
    fp = shutil.which("ffprobe")
    if not fp:
        return None
    try:
        r = subprocess.run([fp, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(arquivo)],
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            return None
        d = json.loads(r.stdout)
        v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
        a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), {})
        fmt = d.get("format", {})
        return {
            "duracao_s": float(fmt.get("duration") or v.get("duration") or 0),
            "largura": v.get("width"), "altura": v.get("height"),
            "video_codec": v.get("codec_name"), "fps": v.get("avg_frame_rate") or v.get("r_frame_rate"),
            "audio_codec": a.get("codec_name"), "canais": a.get("channels"),
            "tamanho_bytes": int(fmt.get("size") or Path(arquivo).stat().st_size),
            "bit_rate": int(fmt.get("bit_rate") or 0),
        }
    except Exception:
        return None


def md5(arquivo, passo=4 * 1024 * 1024):
    h = hashlib.md5()
    with open(arquivo, "rb") as f:
        while True:
            b = f.read(passo)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def fmt_duracao(seg):
    seg = int(round(seg))
    h, resto = divmod(seg, 3600)
    m, s = divmod(resto, 60)
    return f"{h}h{m:02d}min" if h else (f"{m}min{s:02d}s" if m else f"{s}s")


def _quote_concat(p):
    return str(p).replace("'", "'\\''")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Render de vídeo longo (motion-arquivo) em blocos resumíveis + mixagem.")
    ap.add_argument("projeto", help="pasta do projeto (com plano.json)")
    ap.add_argument("--chunk-s", type=float, default=30.0, help="tamanho-alvo de cada bloco em segundos (padrão 30)")
    ap.add_argument("--crf", default="14", help="CRF do x264 repassado ao render.py (padrão 14)")
    ap.add_argument("--nome", default=None, help="nome do mp4 final em saida/ (padrão longo_final.mp4)")
    ap.add_argument("--trilha", default="pad_documental", help="trilha repassada ao mixar.py (padrão pad_documental; 'nenhuma' = não mixa)")
    ap.add_argument("--sem-mix", action="store_true", help="não chama o mixar.py (entrega o render com a narração original)")
    ap.add_argument("--forcar", action="store_true", help="refaz todos os blocos, ignorando o manifesto")
    ap.add_argument("--simular", action="store_true", help="mostra o plano de blocos e comandos sem renderizar")
    ap.add_argument("--ate-quadro", type=int, default=None, help="render parcial até o quadro N (pré-visualização; sem mixagem)")
    ap.add_argument("--blocos-dir", default=None, help="pasta dos blocos (padrão <projeto>/saida/longo_blocos)")
    ap.add_argument("--motor", default=None, help="pasta da skill motion-arquivo (motor)")
    ap.add_argument("--apagar-blocos", action="store_true", help="apaga a pasta de blocos depois do sucesso")
    ap.add_argument("--s-por-quadro", type=float, default=S_POR_QUADRO_COLAB, help="estimativa s/quadro (padrão 0.46 = Colab CPU)")
    a = ap.parse_args(argv)

    proj = Path(a.projeto).expanduser().resolve()
    if not proj.is_dir():
        raise SystemExit(f"ERRO: pasta do projeto não existe: {proj}")
    plano, planos, total, audio, assinatura = carregar_projeto(proj)
    if a.chunk_s < 1:
        raise SystemExit("ERRO: --chunk-s precisa ser >= 1")

    limite = total
    parcial = False
    if a.ate_quadro is not None:
        if a.ate_quadro <= 0:
            raise SystemExit("ERRO: --ate-quadro precisa ser > 0")
        if a.ate_quadro < total:
            limite = a.ate_quadro
            parcial = True
        planos_efe = [p for p in planos if p["inicio"] < limite]
    else:
        planos_efe = planos
    if not planos_efe:
        raise SystemExit("ERRO: nenhum plano dentro do limite pedido")

    blocos = montar_blocos(planos_efe, limite, a.chunk_s)
    quadros_novos = limite
    saida = proj / "saida"
    blocos_dir = Path(a.blocos_dir).expanduser().resolve() if a.blocos_dir else (saida / "longo_blocos")
    if a.nome:
        nome_p = Path(a.nome).expanduser()
        final = nome_p if nome_p.is_absolute() else (saida / nome_p)
    else:
        final = saida / (f"longo_parcial_q{limite}.mp4" if parcial else "longo_final.mp4")
    final.parent.mkdir(parents=True, exist_ok=True)
    intermediario = saida / ("render_longo_parcial.mp4" if parcial else "render_longo.mp4")
    video_sem_audio = saida / ("longo_parcial_video.mp4" if parcial else "longo_video.mp4")

    motor = achar_motor(a.motor)
    mixar = None
    if a.sem_mix or parcial or str(a.trilha).lower() in ("nenhuma", "none", ""):
        mixar = False
    else:
        mixar = True

    print("=== RENDER LONGO (motion-arquivo-longo) ===")
    print(f"projeto: {proj}")
    print(f"duração: {total / FPS:.2f} s ({total} quadros) | faixa a renderizar: 0–{limite} ({limite / FPS:.2f} s"
          + (", PARCIAL" if parcial else "") + ")")
    print(f"motor: {motor if motor else 'NÃO ENCONTRADO'}")
    print(f"blocos: {len(blocos)} x ~{a.chunk_s:g} s em {blocos_dir}")
    print(f"áudio: {audio if audio.is_file() else str(audio) + '  (AUSENTE)'}")
    print(f"mixagem: {'mixar.py --trilha ' + a.trilha if mixar else 'desligada'}")
    est_s = quadros_novos * a.s_por_quadro
    print(f"estimativa (se todos os blocos renderizarem, {a.s_por_quadro:g} s/quadro): ~{fmt_duracao(est_s)}")
    print()
    for i, (de, ate) in enumerate(blocos, 1):
        print(f"  bloco {i:02d}/{len(blocos):02d}: q{de:06d}–{ate:06d}  {(ate - de) / FPS:6.2f} s  ({ate - de} quadros)")

    cmd_render = (lambda de, ate, tmp: [sys.executable, str(motor / "ferramentas" / "render.py"), str(proj), str(tmp),
                                        "--de", str(de), "--ate", str(ate), "--crf", str(a.crf)]) if motor else None

    if a.simular:
        print("\n--- SIMULAÇÃO (nada será renderizado) ---")
        if motor:
            print("exemplo de comando de bloco:")
            print("  " + " ".join(f'"{x}"' if " " in x else x for x in cmd_render(blocos[0][0], blocos[0][1], blocos_dir / "bloco.tmp.mp4")))
        else:
            print("motor não encontrado: passe --motor <skill motion-arquivo> ou exporte MOTION_ARQUIVO_SKILL")
        if mixar:
            print("mixagem final:")
            print(f'  "{sys.executable}" "{motor / "ferramentas" / "mixar.py" if motor else "<motor>/ferramentas/mixar.py"}" "{proj}" "{intermediario}" "{final}" --trilha "{a.trilha}"')
        print(f"saída final: {final}")
        print(f"tempo estimado: ~{fmt_duracao(est_s)} ({quadros_novos} quadros x {a.s_por_quadro:g} s)")
        return 0

    # ---------- validações para renderir de verdade ----------
    if not motor:
        raise SystemExit("ERRO: motor motion-arquivo não encontrado. Passe --motor <pasta da skill motion-arquivo> ou "
                         f"defina MOTION_ARQUIVO_SKILL (Colab: {ENGINE_PADRAO_COLAB}).")
    if not (motor / "ferramentas" / "mixar.py").is_file() and mixar:
        raise SystemExit(f"ERRO: mixar.py não existe em {motor / 'ferramentas'} — use --sem-mix")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ERRO: ffmpeg não está no PATH")
    if not audio.is_file():
        raise SystemExit(f"ERRO: narração não encontrada: {audio} (campo 'audio' do plano.json)")

    blocos_dir.mkdir(parents=True, exist_ok=True)
    manifest = carregar_manifest(blocos_dir, assinatura)
    if not parcial:
        manifest["total_quadros"] = total
    salvar_manifest(blocos_dir, manifest)

    t_geral = time.time()
    feitos, reaproveitados = 0, 0
    for i, (de, ate) in enumerate(blocos, 1):
        chave = f"{de}-{ate}"
        arq = blocos_dir / f"bloco_{de:06d}_{ate:06d}.mp4"
        reg = manifest["blocos"].get(chave)
        if (not a.forcar and isinstance(reg, dict) and reg.get("ok") and arq.is_file()
                and arq.stat().st_size == reg.get("tamanho")):
            reaproveitados += 1
            print(f"[bloco {i:02d}/{len(blocos):02d}] q{de}–q{ate} reaproveitado ({arq.name}, {reg.get('segundos', '?')} s)", flush=True)
            continue
        tmp = arq.with_name(arq.stem + ".tmp.mp4")
        if tmp.exists():
            tmp.unlink()
        cmd = cmd_render(de, ate, tmp)
        print(f"[bloco {i:02d}/{len(blocos):02d}] q{de}–q{ate} ({(ate - de) / FPS:.1f} s) renderizando...", flush=True)
        t0 = time.time()
        r = subprocess.run(cmd)
        dt = time.time() - t0
        if r.returncode != 0 or not tmp.is_file():
            if tmp.exists():
                tmp.unlink()
            raise SystemExit(f"ERRO: render.py falhou no bloco {i} (q{de}–q{ate}), código {r.returncode}. "
                             "Rode de novo: os blocos já prontos serão reaproveitados.")
        esperado = ate - de
        nb = contar_quadros(tmp)
        if nb is not None and nb != esperado:
            tmp.unlink(missing_ok=True)
            raise SystemExit(f"ERRO: bloco {i} saiu com {nb} quadros, esperado {esperado} — bloco descartado, rode de novo.")
        os.replace(tmp, arq)
        manifest["blocos"][chave] = {"ok": True, "de": de, "ate": ate, "arquivo": arq.name,
                                     "tamanho": arq.stat().st_size, "quadros": nb or esperado, "segundos": round(dt, 1)}
        salvar_manifest(blocos_dir, manifest)
        feitos += 1
        print(f"           ok em {dt:.1f} s ({dt / (ate - de):.2f} s/quadro) -> {arq.name}", flush=True)

    # confere que todos os blocos existem
    for i, (de, ate) in enumerate(blocos, 1):
        arq = blocos_dir / f"bloco_{de:06d}_{ate:06d}.mp4"
        if not arq.is_file():
            raise SystemExit(f"ERRO: bloco {i} ausente no fim ({arq})")

    # ---------- concatenação (cópia de stream) ----------
    lista = saida / ("longo_parcial_concat.txt" if parcial else "longo_concat.txt")
    with open(lista, "w", encoding="utf-8") as f:
        for de, ate in blocos:
            arq = blocos_dir / f"bloco_{de:06d}_{ate:06d}.mp4"
            f.write(f"file '{_quote_concat(arq)}'\n")
    print(f"\n[concat] {len(blocos)} blocos -> vídeo sem áudio...", flush=True)
    r = subprocess.run([ffmpeg, "-hide_banner", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
                        "-map", "0:v:0", "-c:v", "copy", "-an", str(video_sem_audio)])
    if r.returncode != 0 or not video_sem_audio.is_file():
        raise SystemExit("ERRO: ffmpeg falhou ao concatenar os blocos")
    duracao_pedida = limite / FPS
    nb_video = contar_quadros(video_sem_audio)
    if nb_video is not None and nb_video != limite:
        print(f"AVISO: vídeo concatenado tem {nb_video} quadros, esperado {limite}", flush=True)

    # ---------- casa com a narração ORIGINAL inteira ----------
    print("[mux] casando vídeo com a narração original...", flush=True)
    r = subprocess.run([ffmpeg, "-hide_banner", "-v", "error", "-y", "-i", str(video_sem_audio), "-i", str(audio),
                        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-t", f"{duracao_pedida:.6f}", "-movflags", "+faststart", str(intermediario)])
    if r.returncode != 0 or not intermediario.is_file():
        raise SystemExit("ERRO: ffmpeg falhou ao casar vídeo e narração")
    if parcial or mixar is False:
        if not parcial:
            print("  (mixagem desligada: entrega com narração + trilha nenhuma)")
        else:
            print("  (render parcial: mixagem não é aplicada)")
        if final.resolve() != intermediario.resolve():
            shutil.copy2(intermediario, final)
    else:
        print(f"[mix] mixar.py --trilha {a.trilha} -> {final.name}...", flush=True)
        cmd = [sys.executable, str(motor / "ferramentas" / "mixar.py"), str(proj), str(intermediario), str(final)]
        if a.trilha:
            cmd += ["--trilha", str(a.trilha)]
        r = subprocess.run(cmd)
        if r.returncode != 0 or not final.is_file():
            raise SystemExit(f"ERRO: mixar.py falhou (código {r.returncode}). O vídeo sem mixagem está em {intermediario}; "
                             "rode o mixar.py à mão ou use --sem-mix.")

    # ---------- relatório ----------
    dt_total = time.time() - t_geral
    sonda = sonda_video(final)
    tam = final.stat().st_size
    resumo_md5 = md5(final)
    rel = {
        "gerado_em": datetime.now().isoformat(timespec="seconds"),
        "projeto": str(proj), "assinatura_plano": assinatura, "motor": str(motor),
        "parcial": parcial, "limite_quadros": limite, "duracao_s": round(limite / FPS, 3),
        "crf": a.crf, "trilha": None if not mixar else a.trilha,
        "blocos": [{"de": de, "ate": ate, "arquivo": f"bloco_{de:06d}_{ate:06d}.mp4"} for de, ate in blocos],
        "blocos_renderizados": feitos, "blocos_reaproveitados": reaproveitados,
        "segundos_totais": round(dt_total, 1),
        "final": str(final), "tamanho_bytes": tam, "md5": resumo_md5, "sonda": sonda,
    }
    rel_path = saida / ("relatorio_render_longo_parcial.json" if parcial else "relatorio_render_longo.json")
    rel_path.write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")

    if a.apagar_blocos:
        shutil.rmtree(blocos_dir, ignore_errors=True)
        print(f"[limpeza] blocos apagados: {blocos_dir}")

    print("\n=== FIM ===")
    print(f"final: {final} ({tam / 1e6:.1f} MB) md5 {resumo_md5}")
    if sonda:
        print(f"vídeo: {sonda.get('largura')}x{sonda.get('altura')} @ {sonda.get('fps')} | {sonda.get('video_codec')} + {sonda.get('audio_codec')} "
              f"| {sonda.get('duracao_s', 0):.2f} s")
    print(f"blocos: {feitos} renderizado(s), {reaproveitados} reaproveitado(s) | tempo total {fmt_duracao(dt_total)}")
    print(f"relatório: {rel_path}")
    print(f"blocos em: {blocos_dir}  (use --apagar-blocos na próxima, se quiser limpar)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
