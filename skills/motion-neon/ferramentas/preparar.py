#!/usr/bin/env python3
"""preparar.py — fase 1 do episódio motion-neon (fontes + roteiro + voz com timestamps por palavra).

Uso (no Colab, com o venv que tem edge_tts):
    mvpy preparar.py <projeto_dir> ["texto do roteiro"] [--voz en-US-GuyNeural] [--rate +20%]

O que faz:
  1. cria <projeto_dir>/{fonts,audio,saida}
  2. baixa Poppins (Bold, ExtraBold, Black, SemiBold, Medium) e JetBrains Mono (Bold, Medium) do GitHub
  3. grava <projeto_dir>/roteiro.txt (se o texto veio por argumento; senão lê o roteiro.txt existente)
  4. edge-tts -> audio/voz.mp3 + audio/palavras.json [{t, d, w}, ...] (WordBoundary, em segundos)
  5. ffmpeg -> audio/voz.wav (48 kHz mono 16-bit)
  6. imprime duração da voz, nº de palavras e ppm — use para decidir a duração e as fronteiras T das cenas.
"""
import asyncio, json, subprocess, sys, urllib.request
from pathlib import Path

FONTS = {
    'Poppins-Bold.ttf': 'https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Bold.ttf',
    'Poppins-ExtraBold.ttf': 'https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-ExtraBold.ttf',
    'Poppins-Black.ttf': 'https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Black.ttf',
    'Poppins-SemiBold.ttf': 'https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-SemiBold.ttf',
    'Poppins-Medium.ttf': 'https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Medium.ttf',
    'JetBrainsMono-Bold.ttf': 'https://github.com/JetBrains/JetBrainsMono/raw/master/fonts/ttf/JetBrainsMono-Bold.ttf',
    'JetBrainsMono-Medium.ttf': 'https://github.com/JetBrains/JetBrainsMono/raw/master/fonts/ttf/JetBrainsMono-Medium.ttf',
}

def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit('uso: preparar.py <projeto_dir> ["texto"] [--voz X] [--rate +20%]')
    proj = Path(args[0]); voz = 'en-US-GuyNeural'; rate = '+20%'; texto = None
    i = 1
    while i < len(args):
        a = args[i]
        if a == '--voz': voz = args[i + 1]; i += 2
        elif a == '--rate': rate = args[i + 1]; i += 2
        else: texto = a; i += 1
    (proj / 'fonts').mkdir(parents=True, exist_ok=True)
    (proj / 'audio').mkdir(exist_ok=True); (proj / 'saida').mkdir(exist_ok=True)
    for n, u in FONTS.items():
        fp = proj / 'fonts' / n
        if not fp.exists():
            try:
                urllib.request.urlretrieve(u, fp)
            except Exception as e:
                print('font fail', n, e)
        print(n, fp.stat().st_size if fp.exists() else 'MISSING')
    rot = proj / 'roteiro.txt'
    if texto:
        rot.write_text(texto, encoding='utf-8')
    if not rot.exists():
        raise SystemExit('sem roteiro: passe o texto ou crie roteiro.txt')
    texto = rot.read_text(encoding='utf-8').strip()
    print('palavras', len(texto.split()))

    import edge_tts
    async def gerar():
        com = edge_tts.Communicate(texto, voz, rate=rate, boundary='WordBoundary')
        ev = []; audio = bytearray()
        async for ch in com.stream():
            if ch['type'] == 'audio':
                audio.extend(ch['data'])
            elif ch['type'] == 'WordBoundary':
                ev.append({'t': ch['offset'] / 1e7, 'd': ch['duration'] / 1e7, 'w': ch['text']})
        (proj / 'audio' / 'voz.mp3').write_bytes(audio)
        (proj / 'audio' / 'palavras.json').write_text(json.dumps(ev, indent=1))
        print('eventos', len(ev), 'ultimo fim', round(ev[-1]['t'] + ev[-1]['d'], 3))
    asyncio.run(gerar())
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(proj / 'audio' / 'voz.mp3'), '-ar', '48000', '-ac', '1', str(proj / 'audio' / 'voz.wav')], capture_output=True, text=True)
    print('ffmpeg', r.returncode, r.stderr[-200:])
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(proj / 'audio' / 'voz.wav')], capture_output=True, text=True)
    dur = float(r.stdout.strip()); print('dur wav', round(dur, 3), 'ppm', round(len(texto.split()) / dur * 60, 1))
    ev = json.loads((proj / 'audio' / 'palavras.json').read_text())
    print('indice:palavra@t')
    print('  ' + '  '.join(f'{k}:{e["w"]}@{e["t"]:.2f}' for k, e in enumerate(ev)))

if __name__ == '__main__':
    main()
