# Pipeline no Colab e entrega no celular (motion-neon)

## Ambiente (o mesmo do motor motion-arquivo)
- Colab em `colab.google.com`; venv que tem `edge_tts`, `numpy`, `Pillow`, `cv2`: `/content/editlabs-data/venv-motion`
  com atalho `mvpy` (`/usr/local/bin/mvpy`). **O kernel Python do notebook não é o do venv** →
  rode scripts assim: `subprocess.run(['mvpy', '/content/<proj>/script.py', ...])`.
- `ffmpeg`/`ffprobe` em `/usr/bin`. Sem `scipy` no venv (use numpy + `wave`).
- `/content` é efêmero: projeto e entregáveis devem ser copiados para o celular (ver abaixo).
- O celular não tem ffmpeg: prévias (PIL) rodam no Colab; `py_compile` roda no celular.

## Subir arquivos para o Colab
- Do celular: `curl -sS --max-time 60 -F "file=@/caminho/arquivo" https://tmpfiles.org/api/v1/upload` →
  `{"status":"success","data":{"url":"https://tmpfiles.org/<id>/<nome>"}}`.
- No Colab: baixar a página com UA de navegador, extrair o link `/dl/` e baixar:
  ```python
  import subprocess, re
  h = subprocess.run("curl -sS -L --max-time 40 -A 'Mozilla/5.0' https://tmpfiles.org/<id>/<nome>", shell=True, capture_output=True, text=True).stdout
  m = re.search(r'https://tmpfiles\.org/dl/[^"<> ]+', h)
  subprocess.run(f"curl -sS -L --max-time 120 -A 'Mozilla/5.0' -o /content/<proj>/<nome> '{m.group(0)}'", shell=True)
  ```
  (links `/dl/` expiram; se der 403/404, re-upload.)
- Zip de pasta: `cd /content && zip -rq skill.zip pasta/` e enviar o zip; no Colab `unzip -oq`.
- Limite: uploads **> ~100 MB** dão erro 413 do Cloudflare — divida em partes e junte no celular (`cat p1 p2 > f`,
  conferindo md5).

## Baixar do Colab para o celular
- No Colab: `curl -sS --max-time 120 -F file=@/content/<proj>/saida/video.mp4 https://tmpfiles.org/api/v1/upload`.
- No celular (shell): buscar a página com UA, pegar o href `/dl/...` e `curl -L -o destino`; conferir tamanho e
  `md5sum` (o mesmo do Colab: `md5sum arquivo.mp4`).
- Entregar **sempre** em dois lugares:
  - `/sdcard/Download/<arquivo>.mp4` (mais capa `.jpg` e `qa_sheet.jpg` se houver)
  - `/data/user/0/ai.antigem/files/home/projects/<slug>/` com `saida/`, `src/` (cópia do kit + episódio),
    `roteiro.txt`, `FONTES.md`, `LAUDO.md`.

## Rodar o render em background (não perder se o kernel ocupar)
- `render_all` de 600 quadros leva ~80 s; para mais de 1 min, rode como processo destacado e leia o log:
  ```python
  import subprocess, time
  log = open('/content/<proj>/saida/render.log', 'w')
  proc = subprocess.Popen(['mvpy', '/content/<proj>/episodio.py'], stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
  open('/content/<proj>/saida/render.pid', 'w').write(str(proc.pid))
  ```
- Depois cheque `render.log` e `ls -la saida/*.mp4`.

## Verificação obrigatória (ffprobe / ebur128 / cv2)
```bash
ffprobe -v error -show_entries format=duration,size,bit_rate:stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels -of json saida/video.mp4
ffmpeg -hide_banner -i saida/video.mp4 -af ebur128=peak=true -f null -   # pegar I, LRA e True peak no fim do stderr
md5sum saida/video.mp4
```
- Esperado (demo referência): h264 1920×1080 30/1, `nb_frames` = `round(DUR*30)`, `duration` = DUR (20.000000),
  aac 48000 Hz 2ch, loudness ≈ −14.1 LUFS, True peak ≈ −1.5 dBFS.
- Folha de QA: extrair ~16 quadros com cv2 (um por momento-chave + meio de cada cena), montar grade 4×4
  (tiles 480×270) e salvar `saida/qa/qa_sheet.jpg`; abrir no celular e inspecionar.

## Estrutura de pastas do projeto (no Colab e no celular)
```
/content/<slug>/
  fonts/            Poppins-*.ttf, JetBrainsMono-*.ttf (baixadas por preparar.py)
  audio/            voz.mp3, voz.wav, palavras.json, sfx.json, mix_pre.wav, mix_final.wav
  roteiro.txt
  neon_kit.py       cópia de ferramentas/neon_kit.py
  episodio.py       cópia adaptada de exemplo/episodio_prompt_injection.py
  saida/            video_silent.mp4, <final>.mp4, prev/, qa/, render.log
```
