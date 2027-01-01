import math, numpy as np, skia
from engine import *

# ---------------- B01_en ----------------
def normal_path(x0, x1, base, height, mu, sd, n=200):
    p = skia.Path()
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        z = (x - mu) / sd
        y = base - height * math.exp(-0.5 * z * z)
        (p.moveTo if k == 0 else p.lineTo)(x, y)
    return p

def b01_curve(c, t, d):
    x0, x1, base, hgt, mu, sd = 60, 1020, 1100, 520, 470, 150
    draw_path(c, line(40, base, 1040, base), ease(t / 0.6), INK, 4)
    draw_path(c, normal_path(x0, x1, base, hgt, mu, sd), ease((t - 0.3) / 1.4), BLUE, 5)
    if t > 1.6: text(c, 'no effect', mu, base - hgt - 30, 54, BLUE, alpha=ease((t - 1.6) / 0.5))
    if t > 2.4:
        a = ease((t - 2.4) / 0.6)
        xc = 790
        tail = normal_path(xc, x1, base, hgt, mu, sd, 60)
        tail.lineTo(x1, base); tail.lineTo(xc, base); tail.close()
        wash(c, tail, CORAL, 0.55 * a)
        draw_path(c, line(xc, base, xc, base - 150), a, CORAL, 4)
        text(c, 'what you saw', xc - 20, base - 175, 46, CORAL, 'right', alpha=a)
        text(c, 'p', xc + 45, base - 70, 60, CORAL, alpha=a)

def b01_dance(c, t, d):
    # eixo log de 0,001 a 1
    X = lambda p: 120 + (math.log10(p) + 3) / 3 * 840
    for lab, p in (('0.001', .001), ('0.01', .01), ('0.1', .1), ('1', 1)):
        text(c, lab, X(p), 360, 40, GREY)
    dashed(c, X(.05), 390, X(.05), 1400, CORAL, 3, ease(t / 0.8))
    text(c, '0.05', X(.05), 1450, 44, CORAL, alpha=ease(t / 0.8))
    r = np.random.default_rng(3)
    ps = 10 ** r.uniform(-3, -0.5, 20)
    for k, p in enumerate(ps):
        tk = 0.6 + k * 0.17
        if t > tk:
            y = 430 + k * 47
            dot(c, X(p), y, 11, BLUE if p < .05 else GREY, ease((t - tk) / 0.3))

def b01_two(c, t, d):
    x_null = 200
    dashed(c, x_null, 420, x_null, 1350, GREY, 3, ease(t / 0.6))
    a = ease((t - 0.5) / 0.6)
    ci_bar(c, x_null + 8, x_null + 30, 640, x_null + 19, BLUE, a, cap=12, sq=11)
    text(c, 'n = 50,000 · p < 0.001', x_null + 40, 590, 46, BLUE, 'left', alpha=a)
    text(c, 'tiny effect', x_null + 40, 715, 46, BLUE, 'left', alpha=a)
    b = ease((t - 1.8) / 0.8)
    ci_bar(c, x_null - 60, 960, 1030, 460, AMBER, b, sq=12)
    text(c, 'n = 30 · p = 0.08', 460, 975, 46, AMBER, alpha=b)
    text(c, 'large effect, uncertain', 460, 1110, 46, AMBER, alpha=b)

def b01_ci(c, t, d):
    xn = 860
    dashed(c, xn, 600, xn, 1300, GREY, 3, ease(t / 0.6))
    text(c, 'no effect', xn, 570, 44, GREY, alpha=ease(t / 0.6))
    a = ease((t - 0.5) / 0.9)
    ci_bar(c, 160, 640, 950, 400, BLUE, a, sq=14)
    if t > 1.4:
        text(c, 'effect', 400, 900, 50, BLUE, alpha=ease((t - 1.4) / 0.4))
    if t > 2.0:
        text(c, 'smallest', 160, 1030, 44, BLUE, alpha=ease((t - 2.0) / 0.4))
        text(c, 'largest', 640, 1030, 44, BLUE, alpha=ease((t - 2.0) / 0.4))

# ---------------- B02_en ----------------
TRUE_X = 540

def intervals(seed=11, n=20):
    r = np.random.default_rng(seed)
    out = []
    for k in range(n):
        m = TRUE_X + r.normal(0, 70)
        half = r.uniform(110, 150)
        out.append((m, half))
    # dois que erram
    out[14] = (TRUE_X + 230, 120); out[16] = (TRUE_X + 200, 110)
    return out

IVS = intervals()

def b02_many(c, t, d, fade=False, mine=None):
    draw_path(c, line(TRUE_X, 300, TRUE_X, 1420), ease(t / 0.6), AMBER, 4)
    text(c, 'true value', TRUE_X, 270, 48, AMBER, alpha=ease(t / 0.6))
    for k, (m, h) in enumerate(IVS):
        tk = 0.3 + k * 0.12 if not fade else 0
        miss = abs(m - TRUE_X) > h
        col = CORAL if miss else BLUE
        al = 1.0
        if fade: al = 0.18
        if mine is not None and k == mine: al = 1.0
        a = ease((t - tk) / 0.35) if not fade else 1
        if a > 0:
            ci_bar(c, m - h, m + h, 340 + k * 52, m, col, a, alpha=al, cap=10, w=4, sq=8)
    if mine is not None and t > 0.5:
        m, h = IVS[mine]
        text(c, 'yours: did it hit?', m + h + 20, 340 + mine * 52 + 14, 44, INK, 'left', alpha=ease((t - 0.5) / 0.5))

def b02_hits(c, t, d): b02_many(c, t, d)
def b02_mine(c, t, d): b02_many(c, t, d, fade=True, mine=5)

def b02_n(c, t, d):
    draw_path(c, line(TRUE_X, 420, TRUE_X, 1350), ease(t / 0.5), AMBER, 4)
    for k, (n, h) in enumerate(((30, 260), (120, 130), (480, 65))):
        tk = 0.4 + k * 0.9
        a = ease((t - tk) / 0.6)
        y = 600 + k * 260
        if a > 0:
            ci_bar(c, TRUE_X - h, TRUE_X + h, y, TRUE_X, BLUE, a)
            text(c, f'n = {n}', 140, y - 30, 48, INK, alpha=a)

def b02_one(c, t, d):
    x1 = 620
    draw_path(c, line(x1, 420, x1, 1380), ease(t / 0.5), INK, 4)
    text(c, '1', x1, 390, 56, INK, alpha=ease(t / 0.5))
    a = ease((t - 0.6) / 0.6)
    ci_bar(c, 230, 470, 760, 350, BLUE, a)
    text(c, 'does not cross', 350, 710, 46, BLUE, alpha=a)
    b = ease((t - 1.8) / 0.7)
    ci_bar(c, 320, 860, 1060, 520, CORAL, b)
    text(c, 'crosses 1', 760, 1010, 46, CORAL, alpha=b)

REELS = {
 'B01_en': [
  dict(img='il_B1_1.5.png', cap='p = 0.04: does it work?'),
  dict(draw=b01_curve, cap='p assumes nothing works'),
  dict(draw=b01_dance, cap='p dances (Cumming, 2014)'),
  dict(draw=b01_two, cap='a small p is not a big effect'),
  dict(img='il_B1_33.png', cap='look at the effect size'),
  dict(draw=b01_ci, cap='read the confidence interval'),
  dict(img='il_B1_46.png', cap='0.05 is a convention'),
  dict(img='il_B1_54.png', cap='how much, and how sure?'),
 ],
 'B02_en': [
  dict(img='il_B2_1.5.png', cap='95% CI: what is it?'),
  dict(draw=b02_hits, cap='95 in 100 hit'),
  dict(draw=b02_mine, cap='the 95% belongs to the method'),
  dict(draw=b02_n, cap='more patients, narrower interval'),
  dict(img='il_B2_33.png', cap='more confidence, bigger net'),
  dict(draw=b02_one, cap='crosses 1: compatible with no effect'),
  dict(img='il_B2_41.png', cap='wide: information is missing'),
  dict(img='il_B2_50.png', cap='read both ends'),
 ],
}
