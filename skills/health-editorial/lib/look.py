"""Palette and backgrounds. All texture is vector geometry drawn from a seed; no raster input.

Palette logic (knowledge/visual-grammar.md): a warm paper ground, one ink, two loud accents that
collide (cobalt vs coral, as in the flat-vector reference), and two support tints. Medical colour
coding is fixed across every episode so a viewer learns it once:
  oxygen-rich blood = CORAL/CRIMSON, oxygen-poor blood = COBALT (diagram convention, stated on screen),
  germs = MINT/LIME, soap = SKY, the body's own cells = BLUSH.
"""
import math
import random

from svg import H, W, circle, f, g, path, rect

PAPER = '#f4efe4'
PAPER_DK = '#e7dfcd'
INK = '#1d1b2f'
COBALT = '#2b3fd6'
CORAL = '#ef5b43'
CRIMSON = '#c8283c'
MINT = '#37d39b'
LIME = '#b6e04a'
SUN = '#f6c344'
BLUSH = '#f4b4a6'
SKY = '#9fd0f5'
WHITE = '#fffdf8'
PLUM = '#5b2a6e'
SKIN = ['#f2c7a5', '#d9a27c', '#a86d4b', '#6e4330']

O2_RICH, O2_POOR = CRIMSON, COBALT


def paper(seed=1, color=PAPER_DK, n=260, fibres=60, opacity=0.55):
    """paper grain as tiny vector specks and fibres (multiply-like tint at low opacity)"""
    r = random.Random(seed)
    specks = ''.join(f'<circle cx="{f(r.uniform(0, W))}" cy="{f(r.uniform(0, H))}" r="{f(r.uniform(0.8, 2.6))}"/>' for _ in range(n))
    fib = []
    for _ in range(fibres):
        x, y, a, L = r.uniform(0, W), r.uniform(0, H), r.uniform(0, math.pi), r.uniform(10, 34)
        fib.append(f'M{f(x)} {f(y)} q{f(L / 2 * math.cos(a) + r.uniform(-4, 4))} {f(L / 2 * math.sin(a) + r.uniform(-4, 4))} {f(L * math.cos(a))} {f(L * math.sin(a))}')
    return g([f'<g fill="{color}">{specks}</g>', path(' '.join(fib), stroke=color, sw=1.4)], opacity=opacity)


def field(color):
    return rect(0, 0, W, H, fill=color)


def sunburst(cx, cy, color, rays=18, rot=0.0, r=2400, opacity=0.18):
    ps = []
    for i in range(rays):
        a0 = math.radians(rot + i * 360 / rays)
        a1 = a0 + math.radians(360 / rays / 2)
        ps.append(f'M{f(cx)} {f(cy)} L{f(cx + r * math.cos(a0))} {f(cy + r * math.sin(a0))} L{f(cx + r * math.cos(a1))} {f(cy + r * math.sin(a1))} Z')
    return path(' '.join(ps), fill=color, opacity=opacity)


def grid(step=90, color=INK, opacity=0.07, sw=1.5):
    d = ' '.join(f'M{x} 0 V{H}' for x in range(0, W + 1, step)) + ' ' + ' '.join(f'M0 {y} H{W}' for y in range(0, H + 1, step))
    return path(d, stroke=color, sw=sw, opacity=opacity, cap='butt')


def dots_field(seed, color, n=40, rmin=4, rmax=12, opacity=0.35, t=0.0, drift=12):
    r = random.Random(seed)
    out = []
    for i in range(n):
        x, y, rr, ph = r.uniform(0, W), r.uniform(0, H), r.uniform(rmin, rmax), r.uniform(0, 6.28)
        out.append(circle(x + drift * math.sin(t * 0.6 + ph), y + drift * math.cos(t * 0.5 + ph), rr, fill=color))
    return g(out, opacity=opacity)


def confetti_shapes(seed, colors, n=14, t=0.0, area=(0, 0, W, H), scale=1.0):
    """geometric decorations (ring, plus, pill, half-disc) that drift: the flat-vector filler vocabulary"""
    r = random.Random(seed)
    x0, y0, w, h = area
    out = []
    for i in range(n):
        x, y = x0 + r.uniform(0, w), y0 + r.uniform(0, h)
        c = colors[i % len(colors)]
        kind = r.choice(['ring', 'plus', 'pill', 'half'])
        rot = r.uniform(0, 360) + t * r.uniform(-12, 12)
        s = r.uniform(16, 34) * scale
        dy = 10 * math.sin(t * 0.8 + i)
        if kind == 'ring':
            el = circle(0, 0, s, stroke=c, stroke_width=s * 0.35)
        elif kind == 'plus':
            el = path(f'M{-s} 0 H{s} M0 {-s} V{s}', stroke=c, sw=s * 0.4)
        elif kind == 'pill':
            el = rect(-s * 1.2, -s * 0.35, s * 2.4, s * 0.7, fill=c, rx=s * 0.35)
        else:
            el = path(f'M{-s} 0 A{s} {s} 0 0 1 {s} 0 Z', fill=c)
        out.append(f'<g transform="translate({f(x)} {f(y + dy)}) rotate({f(rot)})">{el}</g>')
    return ''.join(out)


def wipe_bar(p, color, angle=0):
    """a colour-block wipe that covers the frame at p=0.5 and clears it at p=1 (scene transition inside a scene)"""
    if p <= 0 or p >= 1:
        return ''
    x = -W * 1.5 + 3 * W * p
    return f'<g transform="rotate({angle} {W / 2} {H / 2})">' + rect(x - W * 0.75, -H, W * 1.5, H * 3, fill=color) + '</g>'


def iris(cx, cy, p, color):
    """circle wipe; p 0..1 grows a disc to full cover"""
    return circle(cx, cy, p * math.hypot(W, H), fill=color) if p > 0 else ''


def footer(label, color=INK, opacity=0.6):
    """the editorial furniture seen in the references: issue number top-left, source line bottom"""
    from svg import text
    return text(72, 1560, label, size=26, fill=color, family='JetBrains Mono', weight=500, anchor='start', opacity=opacity)
