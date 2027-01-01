"""Motor de render dos reels (lapis e aquarela) - 1080x1920, 30 fps.
Uso: python3 engine.py B01_en  (le reels_def.py, audio em audio/<id>/raw_s*.wav)"""
import sys, os, json, math, subprocess
import numpy as np, skia
from PIL import Image

W, H, FPS = 1080, 1920, 30
XF = 0.28
HERE = os.path.dirname(os.path.abspath(__file__))
INK = skia.Color(0x3D, 0x3D, 0x3D)
BLUE = skia.Color(0x24, 0x50, 0x9B)
AMBER = skia.Color(0xB4, 0x69, 0x1A)
CORAL = skia.Color(0xD9, 0x53, 0x4F)
GREY = skia.Color(0x8A, 0x8A, 0x8A)
CAVEAT = skia.Typeface.MakeFromFile(os.path.join(HERE, "Caveat.ttf"))
SANS = skia.Typeface('Inter', skia.FontStyle.Normal())

rng = np.random.default_rng(7)

def paper(base=(0xF4, 0xEF, 0xE4)):
    n = rng.normal(0, 4.0, (H, W))
    n = (n + np.roll(n, 1, 0) + np.roll(n, 1, 1)) / 3
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.035 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    img = np.stack([np.clip((b + n) * v, 0, 255) for b in base], -1).astype(np.uint8)
    return img

PAPER = paper((248, 238, 220))

def to_skimg(arr):
    a = np.dstack([arr, np.full(arr.shape[:2], 255, np.uint8)])
    return skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType)

PAPER_IMG = to_skimg(PAPER)

def font(size, face=None):
    f = skia.Font(face or CAVEAT, size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f

def text(c, s, x, y, size=46, color=BLUE, align='center', face=None, alpha=1.0):
    f = font(size, face)
    w = f.measureText(s)
    if align == 'center': x -= w / 2
    elif align == 'right': x -= w
    p = skia.Paint(AntiAlias=True, Color=color)
    p.setAlphaf(alpha)
    c.drawString(s, x, y, f, p)

def pencil(color=INK, width=4.5):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=width, Color=color,
                   StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    return p

def draw_path(c, path, frac=1.0, color=INK, width=4.5, alpha=1.0):
    frac = max(0.0, min(1.0, frac))
    if frac <= 0: return
    pm = skia.PathMeasure(path, False)
    total = 0.0
    segs = []
    while True:
        L = pm.getLength(); segs.append(L); total += L
        if not pm.nextContour(): break
    want = total * frac
    pm = skia.PathMeasure(path, False)
    for L in segs:
        d = skia.Path()
        take = min(L, want)
        if take > 0:
            pm.getSegment(0, take, d, True)
            p = pencil(color, width); p.setAlphaf(alpha); c.drawPath(d, p)
            p2 = pencil(color, width); p2.setAlphaf(0.35 * alpha)
            c.save(); c.translate(1.4, 1.0); c.drawPath(d, p2); c.restore()
        want -= L
        if want <= 0: break
        pm.nextContour()

def wash(c, path, color, alpha=0.35):
    p = skia.Paint(AntiAlias=True, Color=color)
    p.setAlphaf(alpha)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5))
    c.drawPath(path, p)

def line(x0, y0, x1, y1):
    p = skia.Path(); p.moveTo(x0, y0); p.lineTo(x1, y1); return p

def dashed(c, x0, y0, x1, y1, color=GREY, width=3, frac=1.0, alpha=1.0):
    p = pencil(color, width); p.setAlphaf(alpha)
    p.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
    c.drawLine(x0, y0, x0 + (x1 - x0) * frac, y0 + (y1 - y0) * frac, p)

def dot(c, x, y, r=12, color=BLUE, alpha=1.0, square=False):
    p = skia.Paint(AntiAlias=True, Color=color); p.setAlphaf(alpha)
    if square: c.drawRect(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), p)
    else: c.drawCircle(x, y, r, p)

def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def ci_bar(c, x0, x1, y, xm, color=BLUE, frac=1.0, alpha=1.0, cap=16, w=4.5, sq=12):
    draw_path(c, line(x0, y, x1, y), frac, color, w, alpha)
    if frac >= 1:
        draw_path(c, line(x0, y - cap, x0, y + cap), 1, color, w, alpha)
        draw_path(c, line(x1, y - cap, x1, y + cap), 1, color, w, alpha)
        dot(c, xm, y, sq, color, alpha, square=True)

# ---------- imagem de ilustracao (quadro tirado do reel em portugues, sem a legenda) ----------
def load_illus(path):
    a = np.asarray(Image.open(path).convert('RGB')).copy()
    ref = a[1490:1515].mean(0)  # cor do papel por coluna logo acima da faixa
    noise = rng.normal(0, 2.0, (H - 1520, W, 1))
    a[1520:] = np.clip(ref[None, :, :] + noise, 0, 255).astype(np.uint8)
    return to_skimg(a)

def draw_illus(c, img, t, dur, mode='zoom'):
    k = t / max(dur, 0.1)
    c.save()
    if mode == 'zoom':
        s = 1.0 + 0.08 * k
        c.translate(W / 2, H * 0.4); c.scale(s, s); c.translate(-W / 2, -H * 0.4)
    else:
        c.translate(-30 + 60 * k, 0); c.scale(1.06, 1.06)
    c.drawImage(img, 0, 0)
    c.restore()

# ---------- legenda ----------
def caption(c, s, t, top=1560, bottom=1730, handle=False):
    if s:
        band = skia.Paint(AntiAlias=True, Color=skia.Color(0xF4, 0xF1, 0xE9))
        band.setAlphaf(0.93)
        band.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10))
        c.drawRect(skia.Rect.MakeLTRB(-20, top, W + 20, bottom), band)
        f = font(76)
        words = s.split(' '); lines = ['']
        for wd in words:
            trial = (lines[-1] + ' ' + wd).strip()
            if f.measureText(trial) > 940 and lines[-1]: lines.append(wd)
            else: lines[-1] = trial
        k = ease(t / 0.8)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, 70 + (W - 70) * k, H))
        y0 = (top + bottom) / 2 + 24 - (len(lines) - 1) * 40
        for i, ln in enumerate(lines):
            text(c, ln, W / 2, y0 + i * 80, 76, INK)
        c.restore()
    if handle:
        text(c, '@dr.arnaldo.shiomi', W / 2, 1810, 30, INK, face=SANS, alpha=0.85)

# ---------- montagem ----------
def render(reel, out_noaudio):
    scenes = reel['scenes']
    starts, t = [], 0.0
    for s in scenes:
        starts.append(t); t += s['dur']
    total = t
    imgs = {i: load_illus(s['img']) for i, s in enumerate(scenes) if s.get('img')}
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out_noaudio]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = skia.Surface(W, H)
    def frame_of(i, tl):
        s = scenes[i]
        c = surf.getCanvas()
        c.drawImage(PAPER_IMG, 0, 0)
        if i in imgs: draw_illus(c, imgs[i], tl, s['dur'], s.get('move', 'zoom'))
        if s.get('draw'): s['draw'](c, tl, s['dur'])
        caption(c, s.get('cap', ''), tl - 0.15, handle=(i == len(scenes) - 1))
        return np.asarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)).copy()
    n = int(round(total * FPS))
    for fi in range(n):
        tt = fi / FPS
        i = max(k for k in range(len(scenes)) if starts[k] <= tt + 1e-9)
        tl = tt - starts[i]
        fr = frame_of(i, tl)
        if i + 1 < len(scenes) and starts[i + 1] - tt < XF:
            a = 1 - (starts[i + 1] - tt) / XF
            fr2 = frame_of(i + 1, 0.0)
            fr = (fr.astype(np.float32) * (1 - a) + fr2.astype(np.float32) * a).astype(np.uint8)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    return total
