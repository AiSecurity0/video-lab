#!/usr/bin/env python3
"""audio_mix.py — trilha synth + SFX + ducking + master para o episódio motion-neon.

Uso (no Colab, com o venv que tem numpy):
    mvpy audio_mix.py <projeto_dir> [duracao_s]

Lê:
  audio/voz.wav        (de preparar.py, 48 kHz mono)
  audio/sfx.json       (opcional) lista de eventos: [{"tipo": "riser|impact|blip|whoosh|chime", "t": 7.0, ...}]
                       default por tipo: riser usa t..t+0.45; impact +0.03; blip +0.02; whoosh +0.0; chime +0.03
  audio/duracao.txt    (opcional) duração em s; senão usa o argumento; senão 20.0

Gera:
  audio/mix_pre.wav    (pré-master)
  audio/mix_final.wav  (48 kHz estéreo 16-bit, loudnorm I=-14 LUFS TP=-1.5 dBFS, 2 passadas)
Imprime o loudness final (ebur128) — busque ≈ -14 LUFS e true peak ≈ -1.5 dBFS.
"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np

P = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/content/neon_demo'); A = P / 'audio'
if len(sys.argv) > 2:
    D = float(sys.argv[2])
elif (A / 'duracao.txt').exists():
    D = float((A / 'duracao.txt').read_text().strip())
else:
    D = 20.0
BPM = 120.0; BEAT = 60.0 / BPM
sfx_events = json.loads((A / 'sfx.json').read_text()) if (A / 'sfx.json').exists() else []

w = wave.open(str(A / 'voz.wav')); sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
voice = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
print('voz', sr, ch, sw, len(voice) / sr)
N = int(sr * D); v = np.zeros(N, np.float32); v[:min(len(voice), N)] = voice[:N]
# small fade in/out for voice
v[:int(0.01 * sr)] *= np.linspace(0, 1, int(0.01 * sr), dtype=np.float32)
v /= max(1e-6, np.abs(v).max()); v *= 0.9
# envelope
env = np.abs(v); k = int(sr * 0.04); env = np.convolve(env, np.ones(k, dtype=np.float32) / k, mode='same'); env = np.clip(env / (env.max() + 1e-9), 0, 1)
tt = np.arange(N, dtype=np.float32) / sr
bed = np.zeros(N, np.float32)
# warm pad drone
for f, a in [(55.0, 0.42), (82.4, 0.22), (110.0, 0.18), (164.8, 0.10)]:
    lfo = 0.72 + 0.28 * np.sin(2 * np.pi * (0.055 + 0.02 * f / 110) * tt + 0.37 * f)
    bed += a * lfo * np.sin(2 * np.pi * f * tt + 0.2 * f).astype(np.float32)
# airy noise pad
rng = np.random.default_rng(11); nz = rng.standard_normal(N).astype(np.float32)
b1 = np.convolve(nz, np.ones(160, dtype=np.float32) / 160, 'same'); b2 = np.convolve(b1, np.ones(160, dtype=np.float32) / 160, 'same'); npad = b2 - b1
npad /= np.abs(npad).max() + 1e-9; npad *= 0.22 * (0.55 + 0.45 * np.sin(2 * np.pi * 0.05 * tt + 1.0))
bed += npad.astype(np.float32)
# kicks every beat (0.5 s), soft
for b in np.arange(0, D - 0.1, BEAT):
    i0 = int(b * sr); L = min(int(0.24 * sr), N - i0); t2 = np.arange(L, dtype=np.float32) / sr
    fi = 110 * np.exp(-t2 * 20) + 44; ph = 2 * np.pi * np.cumsum(fi) / sr
    bed[i0:i0 + L] += (np.sin(ph) * np.exp(-t2 * 15) * 0.5).astype(np.float32)
# hats on off-beats + 16ths lightly
for j, b in enumerate(np.arange(0.125, D - 0.05, 0.25)):
    if j % 4 == 3:
        continue
    i0 = int(b * sr); L = int(0.045 * sr); t2 = np.arange(L, dtype=np.float32) / sr
    hn = rng.standard_normal(L).astype(np.float32) * np.exp(-t2 * 95); hn = np.diff(hn, prepend=np.float32(0)) * 0.10
    bed[i0:i0 + L] += hn
# arp pluck (minor feel): 8th-note pattern
pattern = [220.0, 0.0, 329.63, 261.63, 0.0, 220.0, 392.0, 246.94, 220.0, 0.0, 329.63, 293.66, 0.0, 261.63, 392.0, 329.63]
for i, b in enumerate(np.arange(0.0, D - 0.05, 0.25)):
    f = pattern[i % len(pattern)]
    if f == 0:
        continue
    i0 = int(b * sr); L = min(int(0.30 * sr), N - i0); t2 = np.arange(L, dtype=np.float32) / sr
    tone = (np.sin(2 * np.pi * f * t2) + 0.45 * np.sin(2 * np.pi * 2 * f * t2) + 0.2 * np.sin(2 * np.pi * 3 * f * t2)) * np.exp(-t2 * 12) * 0.17
    tone *= np.minimum(1.0, t2 / 0.006); bed[i0:i0 + L] += tone.astype(np.float32)
# duck bed under voice
duck = 1.0 - 0.50 * np.clip(env * 1.7, 0, 1); duck = np.convolve(duck, np.ones(int(sr * 0.08), dtype=np.float32) / int(sr * 0.08), 'same')
bed *= duck.astype(np.float32)
# level bed relative to voice speech RMS
act = env > 0.08; vrms = np.sqrt(np.mean(v[act] ** 2) + 1e-12); brms = np.sqrt(np.mean(bed ** 2) + 1e-12)
bed *= (vrms * 10 ** (-15.5 / 20)) / brms

# ---- SFX sintetizados ----
def synth(kind):
    if kind == 'riser':
        L = int(0.45 * sr); t2 = np.arange(L, dtype=np.float32) / sr; rz = rng.standard_normal(L).astype(np.float32) * 0.25
        rz = np.convolve(rz, np.ones(6, dtype=np.float32) / 6, 'same'); rz = np.diff(rz, prepend=np.float32(0)); rz *= (t2 / 0.45) ** 2 * 0.55
        return rz, 1.0
    if kind == 'impact':
        L = int(0.75 * sr); t2 = np.arange(L, dtype=np.float32) / sr; fi = 70 * np.exp(-t2 * 2.2) + 36; ph = 2 * np.pi * np.cumsum(fi) / sr
        return (np.sin(ph) * np.exp(-t2 * 5.0) * 0.85).astype(np.float32), 1.0
    if kind == 'blip':
        L = int(0.28 * sr); t2 = np.arange(L, dtype=np.float32) / sr; fi = 300 + 900 * np.exp(-t2 * 8); ph = 2 * np.pi * np.cumsum(fi) / sr
        return (np.sin(ph) * np.exp(-t2 * 10) * 0.16).astype(np.float32), 1.0
    if kind == 'whoosh':
        L = int(0.30 * sr); t2 = np.arange(L, dtype=np.float32) / sr; wh = rng.standard_normal(L).astype(np.float32)
        wh = np.convolve(wh, np.ones(10, dtype=np.float32) / 10, 'same') * np.sin(np.pi * t2 / 0.30) * 0.12
        return wh.astype(np.float32), 1.0
    if kind == 'chime':
        L = int(0.9 * sr); t2 = np.arange(L, dtype=np.float32) / sr; out = np.zeros(L, np.float32)
        for f, g in [(880.0, 0.12), (1318.5, 0.09), (1760.0, 0.05)]:
            out += (np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 5.0) * np.minimum(1, t2 / 0.004) * g).astype(np.float32)
        return out, 1.0
    raise ValueError('sfx desconhecido: ' + kind)

sfx = np.zeros(N, np.float32)
DELAY = {'riser': 0.0, 'impact': 0.03, 'blip': 0.02, 'whoosh': 0.0, 'chime': 0.03}
for e in sfx_events:
    sig, g = synth(e['tipo']); i0 = int((e['t'] + e.get('off', DELAY.get(e['tipo'], 0.0))) * sr); L = min(len(sig), N - i0)
    if L > 0:
        sfx[i0:i0 + L] += sig[:L] * e.get('gain', g)
# slight plate-ish echo on sfx
d1 = int(0.18 * sr)
if N > d1:
    sfx[d1:] += sfx[:-d1] * 0.25
mix = v + bed + sfx
mix = np.clip(mix, -0.98, 0.98)
print('mix peak', np.abs(mix).max(), 'bed rel dB', 20 * np.log10((np.sqrt(np.mean(bed ** 2)) + 1e-9) / vrms))

def write_wav(path, arr, channels=2):
    dt = np.int16(np.clip(arr, -1, 1) * 32767)
    if channels == 2:
        dt = np.repeat(dt[:, None], 2, axis=1).reshape(-1)
    w = wave.open(str(path), 'wb'); w.setnchannels(channels); w.setsampwidth(2); w.setframerate(sr); w.writeframes(dt.tobytes()); w.close()

write_wav(A / 'mix_pre.wav', mix, 2)
# two-pass loudnorm
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(A / 'mix_pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
txt = r.stderr; j = json.loads(txt[txt.rfind('{'):txt.rfind('}') + 1])
print({k: j[k] for k in ('input_i', 'input_tp', 'input_lra', 'input_thresh', 'target_offset')})
af = (f"loudnorm=I=-14:TP=-1.5:LRA=7:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(A / 'mix_pre.wav'), '-af', af, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', str(A / 'mix_final.wav')], capture_output=True, text=True)
print('master rc', r.returncode, r.stderr[-300:])
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(A / 'mix_final.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
print(r.stderr[-700:])
