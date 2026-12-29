#!/usr/bin/env python3
"""sync_skills.py — traz/atualiza as skills do plugin edit-labs-ai (GitHub) para a pasta de skills do OpenCode.

Roda no celular com python3 (usa `git clone --depth 1`; se não houver git, cai para o zip do codeload).

Uso:
  python3 sync_skills.py                         # baixa do repo padrão e instala em ~/.config/opencode/skills
  python3 sync_skills.py --listar                # só lista as skills do repo (não instala)
  python3 sync_skills.py --repo https://github.com/USUARIO/REPO.git
  python3 sync_skills.py --ref main              # branch/tag/commit
  python3 sync_skills.py --so colagem-historia,motion-arquivo    # instala só as citadas
  python3 sync_skills.py --destino /caminho/skills
  python3 sync_skills.py --zip /sdcard/Download/skills-editlabs.zip   # instala e zipa as instaladas
  python3 sync_skills.py --sem-instalar --zip /sdcard/Download/x.zip  # não instala, só zipa as do repo
"""
import argparse, os, shutil, subprocess, sys, tempfile, time, urllib.request, zipfile
from pathlib import Path

REPO_PADRAO = 'https://github.com/paullabs/edit-labs-ai.git'
REF_PADRAO = 'main'

def dest_padrao():
    return Path(os.path.expanduser('~')) / '.config' / 'opencode' / 'skills'

def log(*a):
    print(*a, flush=True)

def tamanho(p):
    return sum(f.stat().st_size for f in Path(p).rglob('*') if f.is_file())

def baixar_git(repo, ref, tmp):
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0')
    dest = tmp / 'repo'
    t0 = time.time()
    r = subprocess.run(['git', 'clone', '--depth', '1', '--branch', ref, '--single-branch', repo, str(dest)], env=env, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError('git clone falhou: ' + (r.stderr or r.stdout)[-400:])
    log(f'git clone ok ({time.time() - t0:.0f}s)')
    return dest

def baixar_zip(repo, ref, tmp):
    repo = repo.rstrip('/')
    if repo.endswith('.git'):
        repo = repo[:-4]
    partes = repo.split('/')
    owner, nome = partes[-2], partes[-1]
    url = f'https://codeload.github.com/{owner}/{nome}/zip/refs/heads/{ref}'
    zpath = tmp / 'repo.zip'
    log('baixando', url)
    t0 = time.time()
    urllib.request.urlretrieve(url, zpath)
    log(f'zip {zpath.stat().st_size // 1024} KiB em {time.time() - t0:.0f}s')
    with zipfile.ZipFile(zpath) as z:
        z.extractall(tmp / 'x')
    raizes = [p for p in (tmp / 'x').iterdir() if p.is_dir()]
    return raizes[0] if len(raizes) == 1 else tmp / 'x'

def achar_skills(raiz):
    """Retorna {nome: caminho_da_skill} para todo diretório que tem SKILL.md (até 5 níveis)."""
    raiz = Path(raiz); achadas = {}
    for md in raiz.rglob('SKILL.md'):
        d = md.parent
        if len(d.relative_to(raiz).parts) > 5:
            continue
        achadas[d.name] = d
    return dict(sorted(achadas.items()))

def copiar_skill(src, dst):
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git'))

def zipar(skills, zip_path, leia=None):
    zip_path = Path(zip_path); zip_path.parent.mkdir(parents=True, exist_ok=True)
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for nome, p in skills.items():
            for f in sorted(Path(p).rglob('*')):
                if f.is_file():
                    z.write(f, f'{nome}/{f.relative_to(p).as_posix()}')
        if leia:
            z.writestr('LEIA.txt', leia)
    log('zip pronto:', zip_path, f'{zip_path.stat().st_size / 1e6:.1f} MB')
    return zip_path

def main():
    ap = argparse.ArgumentParser(description='Traz as skills do edit-labs-ai (GitHub) para o OpenCode')
    ap.add_argument('--repo', default=REPO_PADRAO)
    ap.add_argument('--ref', default=REF_PADRAO)
    ap.add_argument('--destino', default=str(dest_padrao()))
    ap.add_argument('--so', default='', help='nomes separados por vírgula (default: todas)')
    ap.add_argument('--listar', action='store_true')
    ap.add_argument('--sem-instalar', action='store_true')
    ap.add_argument('--zip', default='', help='zipa as skills (instaladas, ou do repo com --sem-instalar)')
    ap.add_argument('--manter', action='store_true', help='não apaga a pasta temporária de download')
    a = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix='skills_sync_'))
    try:
        try:
            raiz = baixar_git(a.repo, a.ref, tmp)
        except Exception as e:
            log('aviso:', e); log('tentando pelo zip do codeload...')
            raiz = baixar_zip(a.repo, a.ref, tmp)
        todas = achar_skills(raiz)
        if not todas:
            raise SystemExit('nenhuma skill (SKILL.md) encontrada no repo')
        quer = [s.strip() for s in a.so.split(',') if s.strip()]
        if quer:
            faltam = [s for s in quer if s not in todas]
            if faltam:
                raise SystemExit(f'skills não encontradas no repo: {faltam}; disponíveis: {list(todas)}')
            todas = {k: todas[k] for k in quer}
        log(f'{len(todas)} skills no repo:')
        for n, p in todas.items():
            log(f'  {n:28s} {tamanho(p) / 1e6:7.2f} MB')
        if a.listar:
            return
        destino = Path(a.destino).expanduser(); instaladas = {}
        if not a.sem_instalar:
            destino.mkdir(parents=True, exist_ok=True)
            for n, p in todas.items():
                copiar_skill(p, destino / n)
                instaladas[n] = destino / n
                log('instalada:', destino / n)
            log(f'{len(instaladas)} skills instaladas em {destino}')
        if a.zip:
            base = todas if a.sem_instalar else {n: instaladas[n] for n in todas}
            leia = ('Skills do plugin edit-labs-ai (github.com/paullabs/edit-labs-ai)\n'
                    'Para instalar: descompacte esta pasta dentro de ~/.config/opencode/skills/\n'
                    'ou rode: python3 sync_skills.py  (skill skills-github)\n')
            zipar(base, a.zip, leia)
    finally:
        if not a.manter:
            shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    main()
