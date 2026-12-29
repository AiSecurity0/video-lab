#!/usr/bin/env python3
"""neon_kit — motor de vídeo "dark neon tech explainer" (16:9, 1920x1080, 30 fps).

Tipografia cinética + cards com glow + ícones vetoriais + HUD (bolinhas de cena e barra de progresso)
+ render direto para ffmpeg (libx264 CRF 16) + mux da trilha mix_final.wav.

Uso mínimo num episódio (arquivo `episodio.py` na mesma pasta do projeto):

    from neon_kit import *
    import neon_kit as K
    PROJ = Path(__file__).resolve().parent
    T = [0.0, 2.06, ..., 20.0]            # fronteiras dos beats (n+1 tempos = n cenas)
    ACC = [PINK, PINK, CYAN, ..., GREEN]   # cor de destaque de cada cena (HUD/barra)
    GLOWS = [[(0.22, 0.64, 0.34, 0.42, PINK, 0.16), ...], ...]  # blobs de fundo por cena
    K.configure(PROJ, T, ACC, GLOWS)
    WT = K.WT; WD = K.WD; WE = K.WE       # tempos das palavras (audio/palavras.json)
    def draw_b1(fr, t): ...
    DRAW = [draw_b1, ...]
    if __name__ == '__main__':
        K.run(DRAW, final_name='meu_video.mp4')

CLI do episódio: `mvpy episodio.py` renderiza tudo; `mvpy episodio.py --prev 1.2,3.4,8.5 p1` gera prévias.
"""
import json, math, os, subprocess, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30

# ---------- palette ----------
BG = (8, 9, 16); PANEL = (15, 18, 31); PANEL2 = (23, 27, 45); WHITE = (244, 246, 252)
MUTED = (142, 150, 174); DIM = (98, 106, 132); PINK = (255, 59, 92); RED = (255, 74, 74)
CYAN = (53, 214, 255); GREEN = (62, 224, 143); YELLOW = (255, 200, 87); PURPLE = (167, 139, 250); ORANGE = (255, 138, 76)

def A(c, a=255):
    return (c[0], c[1], c[2], int(max(0, min(255, a))))

def mixp(c1, c2, p):
    p = clamp(p)
    return (int(c1[0] + (c2[0] - c1[0]) * p), int(c1[1] + (c2[1] - c1[1]) * p), int(c1[2] + (c2[2] - c1[2]) * p))

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ramp(t, t0, d):
    return clamp((t - t0) / d)

def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_in(x):
    x = clamp(x); return x ** 3

def ease_io(x):
    x = clamp(x); return 3 * x * x - 2 * x * x * x

def lerp(a, b, p):
    return a + (b - a) * p

# ---------- fonts ----------
_fc = {}
def F(name, size):
    key = (name, int(size))
    if key not in _fc:
        _fc[key] = ImageFont.truetype(str(FONTS / name), int(size))
    return _fc[key]

def FB(s): return F('Poppins-Bold.ttf', s)
def FE(s): return F('Poppins-ExtraBold.ttf', s)
def FK(s): return F('Poppins-Black.ttf', s)
def FS(s): return F('Poppins-SemiBold.ttf', s)
def FMd(s): return F('Poppins-Medium.ttf', s)
def FM(s): return F('JetBrainsMono-Bold.ttf', s)
def FMM(s): return F('JetBrainsMono-Medium.ttf', s)
HF = None  # definido em configure()

NAMED = {'pink': PINK, 'red': RED, 'cyan': CYAN, 'green': GREEN, 'yellow': YELLOW, 'purple': PURPLE,
         'orange': ORANGE, 'white': WHITE, 'muted': MUTED, 'dim': DIM}

# ---------- configuração do projeto ----------
P = None; OUT = None; FONTS = None
DUR = 20.0; NF = 600
T = [0.0, 20.0]; ACC = [WHITE]; GLOWS = []; BGS = []; BAR = None
EV = []; WT = []; WD = []; WE = []

def configure(project_dir, T_, ACC_, glows, dur=None):
    """Liga o kit a uma pasta de projeto (fontes/, audio/palavras.json) e às cenas."""
    global P, OUT, FONTS, T, ACC, DUR, NF, EV, WT, WD, WE, GLOWS, BGS, BAR, HF
    P = Path(project_dir); OUT = P / 'saida'; FONTS = P / 'fonts'
    EV = json.loads((P / 'audio' / 'palavras.json').read_text())
    WT = [e['t'] for e in EV]; WD = [e['d'] for e in EV]; WE = [e['t'] + e['d'] for e in EV]
    T = [float(x) for x in T_]
    ACC = [NAMED[a] if isinstance(a, str) else a for a in ACC_]
    assert len(T) == len(ACC) + 1, 'T tem len(ACC)+1 fronteiras'
    if dur is None:
        dur = T[-1]
    DUR = float(dur); NF = int(round(DUR * FPS))
    GLOWS = glows
    BGS = [make_bg(g) for g in glows]
    BAR = make_bar()
    HF = FE(54)
    return {'T': T, 'ACC': ACC, 'WT': WT, 'WE': WE, 'DUR': DUR, 'NF': NF}

def beat_of(t):
    for i in range(len(ACC) - 1, -1, -1):
        if t >= T[i]:
            return i
    return 0

# ---------- compositing helpers ----------
def paste_clipped(frame, patch, x, y):
    x = int(round(x)); y = int(round(y)); pw, ph = patch.size
    sx = max(0, -x); sy = max(0, -y); ex = min(pw, W - x); ey = min(ph, H - y)
    if ex <= sx or ey <= sy:
        return
    if sx or sy or ex < pw or ey < ph:
        patch = patch.crop((sx, sy, ex, ey))
    frame.alpha_composite(patch, (x + sx, y + sy))

def card(frame, box, radius=22, border=None, fill=PANEL, fa=245, bw=2, glow=0, gs=0.0, glow_color=None, alpha=1.0):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    if x1 <= x0 or y1 <= y0 or alpha <= 0.004:
        return
    w = x1 - x0; h = y1 - y0
    if glow > 0 and gs > 0 and border is not None:
        gc = glow_color or border
        pad = int(glow * 2.4)
        patch = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        dp = ImageDraw.Draw(patch)
        dp.rounded_rectangle((pad, pad, pad + w - 1, pad + h - 1), radius=radius, fill=A(gc, 255 * gs * alpha))
        patch = patch.filter(ImageFilter.GaussianBlur(glow))
        paste_clipped(frame, patch, x0 - pad, y0 - pad)
    d = ImageDraw.Draw(frame, 'RGBA')
    fcol = A(fill, fa * alpha)
    ocol = A(border, 255 * alpha) if border is not None else None
    d.rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=fcol, outline=ocol, width=bw)

def glow_text(frame, xy, s, f, color, anchor='mm', glow=28, gs=0.8, alpha=255):
    x, y = xy
    d = ImageDraw.Draw(frame)
    bb = d.textbbox((x, y), s, font=f, anchor=anchor)
    pad = int(glow * 2.2)
    pw = int(bb[2] - bb[0]) + 2 * pad; ph = int(bb[3] - bb[1]) + 2 * pad
    if pw <= 0 or ph <= 0 or alpha <= 2:
        return
    patch = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); dp = ImageDraw.Draw(patch)
    dp.text((x - bb[0] + pad, y - bb[1] + pad), s, font=f, fill=A(color, 255 * gs), anchor='mm' if anchor == 'mm' else 'la')
    patch = patch.filter(ImageFilter.GaussianBlur(glow))
    paste_clipped(frame, patch, bb[0] - pad, bb[1] - pad)
    d2 = ImageDraw.Draw(frame, 'RGBA')
    d2.text((x, y), s, font=f, fill=A(color, alpha), anchor=anchor)

def headline(frame, t, t0, lines):
    d = ImageDraw.Draw(frame, 'RGBA')
    for li, segs in enumerate(lines):
        p = ease_out(ramp(t, t0 + 0.04 + li * 0.07, 0.26))
        if p <= 0:
            continue
        x = 110; y = 56 + li * 72 + int(16 * (1 - p))
        al = 255 * p
        for s, c in segs:
            d.text((x, y), s, font=HF, fill=A(c, al), anchor='la')
            x += d.textlength(s, font=HF)

def neon_poly(d, pts, col, w=6, a=255, glow=1.0):
    if glow > 0:
        for gw, ga in ((w + 16, int(42 * glow)), (w + 8, int(82 * glow))):
            d.line(pts, fill=A(col, min(a, ga)), width=gw, joint='curve')
    d.line(pts, fill=A(col, a), width=w, joint='curve')

def arrow_head(d, tip, ang, col, size=24, a=255, glow=1.0):
    x, y = tip; ca, sa = math.cos(ang), math.sin(ang)
    pts = [(x, y), (x - size * ca + size * 0.55 * sa, y - size * sa - size * 0.55 * ca),
           (x - size * ca - size * 0.55 * sa, y - size * sa + size * 0.55 * ca)]
    if glow > 0:
        d.polygon(pts, fill=A(col, int(90 * glow)))
    d.polygon(pts, fill=A(col, a))

def beam(d, xa, ya, xb, yb, col, w=7, a=230, p=1.0, head=True, glow=1.0, jitter=0.0):
    if p <= 0:
        return
    p = clamp(p)
    x = lerp(xa, xb, p); y = lerp(ya, yb, p)
    ang = math.atan2(yb - ya, xb - xa)
    neon_poly(d, [(xa, ya), (x, y)], col, w=w, a=a, glow=glow)
    if head and p > 0.08:
        arrow_head(d, (x, y), ang, col, size=16 + w, a=a, glow=glow)

def particle(d, x, y, col, r=9, a=255):
    d.ellipse((x - r - 7, y - r - 7, x + r + 7, y + r + 7), fill=A(col, a * 0.25))
    d.ellipse((x - r, y - r, x + r, y + r), fill=A(WHITE, a))

# ---------- icons ----------
def icon_robot(d, cx, cy, s, col, eye=None, alpha=255, angry=False, w=None, fill=None):
    eye = eye or col; w = int(w or max(3, round(s * 0.06))); a = alpha
    d.line((cx, cy - 0.55 * s, cx, cy - 0.86 * s), fill=A(col, a), width=w)
    rr = 0.09 * s
    d.ellipse((cx - rr, cy - 0.86 * s - rr, cx + rr, cy - 0.86 * s + rr), fill=A(col, a))
    box = (cx - 0.78 * s, cy - 0.55 * s, cx + 0.78 * s, cy + 0.55 * s)
    if fill is not None:
        d.rounded_rectangle(box, radius=0.26 * s, fill=A(fill, a * 0.92), outline=A(col, a), width=w)
    else:
        d.rounded_rectangle(box, radius=0.26 * s, outline=A(col, a), width=w)
    for sx in (-1, 1):
        d.rounded_rectangle((cx + sx * 0.78 * s - 0.08 * s, cy - 0.14 * s, cx + sx * 0.78 * s + 0.08 * s, cy + 0.14 * s), radius=0.05 * s, fill=A(col, a))
    ex = 0.30 * s; ey = cy - 0.10 * s
    if angry:
        for sx in (-1, 1):
            pts = [(cx + sx * ex - 0.15 * s, ey - 0.04 * s), (cx + sx * ex + 0.15 * s, ey - 0.12 * s),
                   (cx + sx * ex + 0.13 * s, ey + 0.05 * s), (cx + sx * ex - 0.12 * s, ey + 0.10 * s)]
            d.polygon(pts, fill=A(eye, a))
    else:
        er = 0.105 * s
        for sx in (-1, 1):
            d.ellipse((cx + sx * ex - er, ey - er, cx + sx * ex + er, ey + er), fill=A(eye, a))
    ym = cy + 0.27 * s
    d.line((cx - 0.24 * s, ym, cx + 0.24 * s, ym), fill=A(col, a), width=w)

def icon_bug(d, cx, cy, r, col, alpha=255, w=None, fill=None):
    a = alpha; w = int(w or max(3, round(r * 0.08)))
    for sx in (-1, 1):
        for k, (oy, dx, dy) in enumerate([(-0.24, 0.42, -0.28), (0.04, 0.50, 0.0), (0.30, 0.44, 0.28)]):
            x1 = cx + sx * 0.36 * r; y1 = cy + oy * r
            xm = cx + sx * (0.36 + dx * 0.55) * r; ym = cy + (oy + dy * 0.25) * r
            x2 = cx + sx * (0.36 + dx) * r; y2 = cy + (oy + dy) * r
            neon_poly(d, [(x1, y1), (xm, ym), (x2, y2)], col, w=w, a=a, glow=0.6)
    # antennae
    for sx in (-1, 1):
        neon_poly(d, [(cx + sx * 0.10 * r, cy - 0.48 * r), (cx + sx * 0.30 * r, cy - 0.80 * r)], col, w=w, a=a, glow=0.6)
        rr = 0.07 * r
        d.ellipse((cx + sx * 0.30 * r - rr, cy - 0.80 * r - rr, cx + sx * 0.30 * r + rr, cy - 0.80 * r + rr), fill=A(col, a))
    # body
    body = (cx - 0.42 * r, cy - 0.14 * r, cx + 0.42 * r, cy + 0.78 * r)
    if fill is not None:
        d.ellipse(body, fill=A(fill, a * 0.92), outline=A(col, a), width=w)
    else:
        d.ellipse(body, outline=A(col, a), width=w)
    d.line((cx, cy - 0.10 * r, cx, cy + 0.70 * r), fill=A(col, a), width=max(2, w - 2))
    # head
    hr = 0.25 * r
    head = (cx - hr, cy - 0.44 * r - hr, cx + hr, cy - 0.44 * r + hr)
    if fill is not None:
        d.ellipse(head, fill=A(fill, a * 0.92), outline=A(col, a), width=w)
    else:
        d.ellipse(head, outline=A(col, a), width=w)
    for sx in (-1, 1):
        er = 0.045 * r
        d.ellipse((cx + sx * 0.10 * r - er, cy - 0.44 * r - er, cx + sx * 0.10 * r + er, cy - 0.44 * r + er), fill=A(col, a))

def icon_doc(d, cx, cy, r, col, alpha=255, lines=True, w=None, fill=None):
    a = alpha; w = int(w or max(3, round(r * 0.09)))
    box = (cx - 0.40 * r, cy - 0.52 * r, cx + 0.40 * r, cy + 0.52 * r)
    if fill is not None:
        d.rounded_rectangle(box, radius=0.09 * r, fill=A(fill, a * 0.92), outline=A(col, a), width=w)
    else:
        d.rounded_rectangle(box, radius=0.09 * r, outline=A(col, a), width=w)
    if lines:
        for k, ln in enumerate((0.52, 0.44, 0.34)):
            yy = cy - 0.18 * r + k * 0.20 * r
            d.line((cx - 0.24 * r, yy, cx - 0.24 * r + ln * r, yy), fill=A(col, a), width=max(2, w - 1))

def icon_shield(d, cx, cy, r, col, alpha=255, check=True, w=None, fill=None):
    a = alpha; w = int(w or max(3, round(r * 0.11)))
    pts = [(cx - 0.66 * r, cy - 0.62 * r), (cx, cy - 0.84 * r), (cx + 0.66 * r, cy - 0.62 * r),
           (cx + 0.62 * r, cy + 0.10 * r), (cx, cy + 0.84 * r), (cx - 0.62 * r, cy + 0.10 * r)]
    if fill is not None:
        d.polygon(pts, fill=A(fill, a * 0.92))
    # outline glow
    neon_poly(d, pts + [pts[0]], col, w=w, a=a, glow=0.8)
    if check:
        cw = int(w * 1.25)
        neon_poly(d, [(cx - 0.28 * r, cy + 0.02 * r), (cx - 0.06 * r, cy + 0.24 * r), (cx + 0.32 * r, cy - 0.22 * r)], col, w=cw, a=a, glow=0.6)

def icon_lock(d, cx, cy, r, col, alpha=255, opened=False, w=None):
    a = alpha; w = int(w or max(3, round(r * 0.12)))
    # shackle
    if opened:
        d.arc((cx - 0.28 * r, cy - 0.95 * r, cx + 0.34 * r, cy - 0.20 * r), 180, 350, fill=A(col, a), width=w)
    else:
        d.arc((cx - 0.32 * r, cy - 0.62 * r, cx + 0.32 * r, cy + 0.06 * r), 180, 360, fill=A(col, a), width=w)
        d.line((cx - 0.32 * r, cy - 0.28 * r, cx - 0.32 * r, cy - 0.05 * r), fill=A(col, a), width=w)
        d.line((cx + 0.32 * r, cy - 0.28 * r, cx + 0.32 * r, cy - 0.05 * r), fill=A(col, a), width=w)
    d.rounded_rectangle((cx - 0.46 * r, cy - 0.06 * r, cx + 0.46 * r, cy + 0.62 * r), radius=0.12 * r, fill=A(col, a))
    d.ellipse((cx - 0.09 * r, cy + 0.14 * r, cx + 0.09 * r, cy + 0.32 * r), fill=A(BG, a))
    d.line((cx, cy + 0.28 * r, cx, cy + 0.44 * r), fill=A(BG, a), width=max(2, w - 2))

def icon_warning(d, cx, cy, r, col, alpha=255, w=None, fill=None):
    a = alpha; w = int(w or max(3, round(r * 0.12)))
    pts = [(cx, cy - 0.72 * r), (cx + 0.78 * r, cy + 0.62 * r), (cx - 0.78 * r, cy + 0.62 * r)]
    if fill is not None:
        d.polygon(pts, fill=A(fill, a * 0.92))
    neon_poly(d, pts + [pts[0]], col, w=w, a=a, glow=0.7)
    d.line((cx, cy - 0.34 * r, cx, cy + 0.16 * r), fill=A(col, a), width=w)
    rr = 0.075 * r
    d.ellipse((cx - rr, cy + 0.32 * r - rr, cx + rr, cy + 0.32 * r + rr), fill=A(col, a))

def icon_check(d, cx, cy, r, col, alpha=255, w=None):
    w = int(w or max(3, round(r * 0.18)))
    neon_poly(d, [(cx - 0.42 * r, cy + 0.02 * r), (cx - 0.10 * r, cy + 0.34 * r), (cx + 0.46 * r, cy - 0.32 * r)], col, w=w, a=alpha, glow=0.7)

def icon_cross(d, cx, cy, r, col, alpha=255, w=None):
    w = int(w or max(3, round(r * 0.16)))
    neon_poly(d, [(cx - 0.34 * r, cy - 0.34 * r), (cx + 0.34 * r, cy + 0.34 * r)], col, w=w, a=alpha, glow=0.7)
    neon_poly(d, [(cx + 0.34 * r, cy - 0.34 * r), (cx - 0.34 * r, cy + 0.34 * r)], col, w=w, a=alpha, glow=0.7)

def icon_chat(d, cx, cy, r, col, alpha=255, w=None, fill=None):
    a = alpha; w = int(w or max(3, round(r * 0.1)))
    box = (cx - 0.72 * r, cy - 0.52 * r, cx + 0.72 * r, cy + 0.28 * r)
    if fill is not None:
        d.rounded_rectangle(box, radius=0.22 * r, fill=A(fill, a * 0.92), outline=A(col, a), width=w)
    else:
        d.rounded_rectangle(box, radius=0.22 * r, outline=A(col, a), width=w)
    d.polygon([(cx - 0.30 * r, cy + 0.26 * r), (cx - 0.44 * r, cy + 0.56 * r), (cx - 0.04 * r, cy + 0.26 * r)], fill=A(col, a))
    for k in range(3):
        rr = 0.07 * r; xx = cx + (k - 1) * 0.28 * r; yy = cy - 0.12 * r
        d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=A(col, a))

def stamp(frame, center, text, col, size=104, angle=-7, scale=1.0, alpha=255):
    if alpha <= 2:
        return
    f = FK(size)
    tmp = Image.new('RGBA', (10, 10)); dt = ImageDraw.Draw(tmp)
    bb = dt.textbbox((0, 0), text, font=f); tw_ = bb[2] - bb[0]; th_ = bb[3] - bb[1]
    pad = 46; pw = tw_ + 2 * pad; ph = th_ + 2 * pad
    patch = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); dp = ImageDraw.Draw(patch)
    dp.rounded_rectangle((8, 8, pw - 8, ph - 8), radius=20, fill=A((24, 8, 15), 190 * alpha / 255), outline=A(col, alpha), width=8)
    dp.text((pw / 2, ph / 2 + bb[1] * 0 + 2), text, font=f, fill=A(col, alpha), anchor='mm')
    patch = patch.rotate(angle, expand=True, resample=Image.BICUBIC)
    if scale != 1.0:
        patch = patch.resize((max(1, int(patch.width * scale)), max(1, int(patch.height * scale))), Image.LANCZOS)
    paste_clipped(frame, patch, center[0] - patch.width / 2, center[1] - patch.height / 2)

# ---------- backgrounds ----------
_xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
_ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]

def make_bg(glows):
    r = np.sqrt(((_xs - 0.5) * 1.15) ** 2 + ((_ys - 0.52) * 0.95) ** 2)
    base = np.zeros((H, W, 3), np.float32)
    c_center = np.array([16, 19, 34], np.float32); c_edge = np.array([5, 6, 11], np.float32)
    m = np.clip(r / 0.72, 0, 1)[..., None] ** 1.25
    base[:] = c_center * (1 - m) + c_edge * m
    for (cx, cy, rx, ry, col, inten) in glows:
        g = np.exp(-(((_xs - cx) / rx) ** 2 + ((_ys - cy) / ry) ** 2)) * inten
        base += g[..., None] * np.array(col, np.float32)
    vg = (np.clip((r - 0.46) / 0.55, 0, 1)[..., None] ** 1.3) * 0.55
    base *= (1 - vg)
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    d = ImageDraw.Draw(img, 'RGBA')
    for gy in range(58, H, 64):
        for gx in range(44, W, 64):
            d.ellipse((gx - 1, gy - 1, gx + 1, gy + 1), fill=(255, 255, 255, 11))
    return img

# barra de progresso (gradiente pelas cores ACC das cenas)
def make_bar():
    n = len(ACC)
    stops_p = [0.0] + [((T[i] + T[i + 1]) / 2) / DUR for i in range(n)] + [1.0]
    cols = [ACC[0]] + ACC + [ACC[-1]]
    stops_c = np.array(cols, np.float32)
    xs = np.linspace(0, 1, W)
    arr = np.zeros((10, W, 4), np.uint8)
    for ch in range(3):
        arr[:, :, ch] = np.interp(xs, stops_p, stops_c[:, ch]).astype(np.uint8)[None, :]
    arr[:, :, 3] = 235
    return Image.fromarray(arr, 'RGBA')

def hud(fr, t):
    """Bolinhas de cena no topo (uma por cena, preenche com o progresso) + barra de progresso embaixo."""
    d = ImageDraw.Draw(fr, 'RGBA')
    b = beat_of(t)
    n = len(ACC)
    x0 = W // 2 - (n * 56 - 12) // 2
    for i in range(n):
        x = x0 + i * 56; y = 28
        d.rounded_rectangle((x, y, x + 44, y + 8), radius=4, fill=(38, 44, 70, 255))
        if i < b:
            d.rounded_rectangle((x, y, x + 44, y + 8), radius=4, fill=A(ACC[i], 235))
        elif i == b:
            w = max(4, int(44 * clamp((t - T[i]) / (T[i + 1] - T[i]))))
            d.rounded_rectangle((x, y, x + w, y + 8), radius=4, fill=A(ACC[i], 235))
    wpx = int(W * clamp(t / DUR))
    if wpx > 0:
        fr.paste(BAR.crop((0, 0, wpx, 10)), (0, H - 10))

def darken(fr, k):
    k = clamp(k)
    if k > 0.002:
        ImageDraw.Draw(fr, 'RGBA').rectangle((0, 0, W, H), fill=(0, 0, 0, int(255 * k)))

# ---------- render ----------
def render_frame(i, draw):
    t = i / FPS
    b = beat_of(t)
    fr = BGS[b].copy()
    draw[b](fr, t)
    hud(fr, t)
    if t < 0.10:
        darken(fr, 1 - t / 0.10)
    if t > DUR - 0.28:
        darken(fr, (t - (DUR - 0.28)) / 0.28)
    return fr.convert('RGB')

def preview(ts, tag='p', draw=None):
    outdir = OUT / 'prev'; outdir.mkdir(parents=True, exist_ok=True)
    imgs = []
    for t in ts:
        i = min(NF - 1, int(round(t * FPS)))
        im = render_frame(i, draw)
        im.save(outdir / f'{tag}_{t:05.2f}.jpg', quality=90)
        imgs.append(im.resize((480, 270), Image.LANCZOS))
    cols = 4; rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 480, rows * 270), (0, 0, 0))
    for k, im in enumerate(imgs):
        sheet.paste(im, ((k % cols) * 480, (k // cols) * 270))
    sheet.save(outdir / f'{tag}_sheet.jpg', quality=90)
    print('preview sheet', outdir / f'{tag}_sheet.jpg')

def render_all(draw, final_name='video_final.mp4'):
    OUT.mkdir(parents=True, exist_ok=True)
    silent = OUT / 'video_silent.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(silent)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(NF):
        fr = render_frame(i, draw)
        proc.stdin.write(fr.tobytes())
        if i % 60 == 0:
            print(f'frame {i}/{NF}  {time.time() - t0:.1f}s', flush=True)
    proc.stdin.close(); proc.wait()
    print('silent done', silent, 'rc', proc.returncode, 't', round(time.time() - t0, 1))
    if proc.returncode != 0:
        raise SystemExit('ffmpeg (silent) falhou')
    final = OUT / final_name
    cmd2 = ['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(P / 'audio' / 'mix_final.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
            '-ar', '48000', '-shortest', '-movflags', '+faststart', str(final)]
    r = subprocess.run(cmd2, capture_output=True, text=True)
    print('mux rc', r.returncode, r.stderr[-300:], final, final.stat().st_size if final.exists() else 0)
    return final

def run(draw, final_name='video_final.mp4'):
    """CLI do episódio: `--prev t1,t2,... [tag]` ou render completo."""
    if len(sys.argv) > 1 and sys.argv[1] == '--prev':
        ts = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [0.9, 1.9, 2.9, 3.7, 5.0, 6.5, 8.0, 8.6, 10.1, 11.7, 12.3, 13.5, 14.3, 15.5, 17.3, 18.3, 19.2]
        tag = sys.argv[3] if len(sys.argv) > 3 else 'p'
        preview(ts, tag, draw)
    else:
        render_all(draw, final_name)
