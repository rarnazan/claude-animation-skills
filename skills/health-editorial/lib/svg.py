"""A small SVG builder plus the path geometry the editorial look needs.

Only features cairosvg renders reliably are used: paths, circles, groups with transforms and
opacity, linear/radial gradients and clipPaths. No filters, no raster images, no fonts from files.
"""
import math
import random
from xml.sax.saxutils import escape

W, H = 1080, 1920


def f(x):
    return f'{x:.2f}'.rstrip('0').rstrip('.')


def attrs(**kw):
    out = []
    for k, v in kw.items():
        if v is None:
            continue
        k = k.rstrip('_').replace('_', '-')
        out.append(f'{k}="{f(v) if isinstance(v, float) else v}"')
    return ' '.join(out)


def g(children, tf=None, opacity=None, clip=None):
    if opacity is not None and opacity <= 0.001:
        return ''
    a = attrs(transform=tf, opacity=None if opacity is None or opacity >= 0.999 else round(opacity, 3),
              clip_path=f'url(#{clip})' if clip else None)
    return f'<g {a}>' + ''.join(children) + '</g>'


def tf(x=0, y=0, rot=0, sx=1, sy=None, ox=0, oy=0):
    """translate to (x, y), then rotate/scale around the local pivot (ox, oy)"""
    sy = sx if sy is None else sy
    parts = [f'translate({f(x)} {f(y)})']
    if rot:
        parts.append(f'rotate({f(rot)} {f(ox)} {f(oy)})')
    if sx != 1 or sy != 1:
        parts.append(f'translate({f(ox)} {f(oy)}) scale({f(sx)} {f(sy)}) translate({f(-ox)} {f(-oy)})')
    return ' '.join(parts)


def rect(x, y, w, h, fill='none', rx=0, **kw):
    return f'<rect {attrs(x=float(x), y=float(y), width=float(w), height=float(h), rx=float(rx) if rx else None, fill=fill, **kw)}/>'


def circle(cx, cy, r, fill='none', **kw):
    return f'<circle {attrs(cx=float(cx), cy=float(cy), r=float(max(r, 0)), fill=fill, **kw)}/>'


def ellipse(cx, cy, rx, ry, fill='none', **kw):
    return f'<ellipse {attrs(cx=float(cx), cy=float(cy), rx=float(max(rx, 0)), ry=float(max(ry, 0)), fill=fill, **kw)}/>'


def path(d, fill='none', stroke=None, sw=None, cap='round', join='round', **kw):
    return f'<path {attrs(d=d, fill=fill, stroke=stroke, stroke_width=float(sw) if sw else None, stroke_linecap=cap if stroke else None, stroke_linejoin=join if stroke else None, **kw)}/>'


def text(x, y, s, size=48, fill='#111', family='Inter', weight=700, anchor='middle', ls=0, opacity=None, style=None):
    a = attrs(x=float(x), y=float(y), font_family=family, font_size=float(size), font_weight=weight, fill=fill,
              text_anchor=anchor, letter_spacing=float(ls) if ls else None,
              opacity=None if opacity is None else round(clamp01(opacity), 3), font_style=style)
    return f'<text {a}>{escape(s)}</text>'


def clamp01(x):
    return max(0.0, min(1.0, x))


def document(body, bg='#f4efe4', defs='', w=W, h=H):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs>{defs}</defs><rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>')


def linear_grad(id_, stops, x1=0, y1=0, x2=0, y2=1):
    s = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def radial_grad(id_, stops, cx=0.5, cy=0.5, r=0.5):
    s = ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


def clip_path(id_, inner):
    return f'<clipPath id="{id_}">{inner}</clipPath>'


# ---------- geometry ----------

def poly_d(pts, closed=True):
    d = 'M' + ' L'.join(f'{f(x)} {f(y)}' for x, y in pts)
    return d + (' Z' if closed else '')


def smooth_d(pts, closed=True, tension=1.0):
    """Catmull-Rom through the points, written as cubic Beziers"""
    n = len(pts)
    if n < 3:
        return poly_d(pts, closed)
    d = [f'M{f(pts[0][0])} {f(pts[0][1])}']
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[0]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else pts[-1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6 * tension, p1[1] + (p2[1] - p0[1]) / 6 * tension)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6 * tension, p2[1] - (p3[1] - p1[1]) / 6 * tension)
        d.append(f'C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}')
    return ' '.join(d) + (' Z' if closed else '')


def resample(pts, n, closed=True):
    """n points evenly spaced by arc length (the precondition for any morph)"""
    ring = pts + [pts[0]] if closed else pts
    segs = [math.dist(a, b) for a, b in zip(ring, ring[1:])]
    total = sum(segs) or 1
    out, acc, j = [], 0.0, 0
    for k in range(n):
        target = total * k / (n if closed else n - 1)
        while j < len(segs) - 1 and acc + segs[j] < target:
            acc += segs[j]
            j += 1
        u = (target - acc) / segs[j] if segs[j] else 0
        a, b = ring[j], ring[j + 1]
        out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    return out


def align(a, b):
    """rotate b's start vertex to best match a (avoids the knotted morph)"""
    n = len(a)
    best = min(range(n), key=lambda s: sum(math.dist(a[i], b[(i + s) % n]) for i in range(0, n, 4)))
    return b[best:] + b[:best]


def morph(a, b, p, n=96):
    A = resample(a, n)
    B = align(A, resample(b, n))
    return [(x0 + (x1 - x0) * p, y0 + (y1 - y0) * p) for (x0, y0), (x1, y1) in zip(A, B)]


def circle_pts(cx, cy, r, n=64, start=-90):
    return [(cx + r * math.cos(math.radians(start + 360 * i / n)), cy + r * math.sin(math.radians(start + 360 * i / n))) for i in range(n)]


def morph_via(a, b, p, cx, cy, r, n=96):
    """A -> circle -> B in two halves (reference 08-morph: complex shapes pass through a simple bridge)"""
    c = circle_pts(cx, cy, r, n)
    if p < 0.5:
        return morph(a, c, p * 2, n)
    return morph(c, b, (p - 0.5) * 2, n)


def boil(pts, seed, amp=2.5):
    """line boil: jitter every vertex with a seed that changes every few frames"""
    r = random.Random(seed)
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def blob(cx, cy, r, seed, wobble=0.12, n=10, t=0.0, speed=0.0):
    """an organic closed shape (cells, microbes, soap bubbles)"""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + wobble * (math.sin(3 * a + ph[0] + t * speed) * 0.6 + math.sin(5 * a + ph[1] - t * speed * 0.7) * 0.4)
        pts.append((cx + r * k * math.cos(a), cy + r * k * math.sin(a)))
    return pts


def wobbly_line(x0, y0, x1, y1, seed, amp=2.0, n=10):
    r = random.Random(seed)
    pts = []
    for i in range(n + 1):
        u = i / n
        e = math.sin(math.pi * u)
        pts.append((x0 + (x1 - x0) * u + r.uniform(-amp, amp) * e, y0 + (y1 - y0) * u + r.uniform(-amp, amp) * e))
    return pts


def partial(pts, p):
    """the first p (0..1) of an open polyline by arc length: draw-on lines"""
    if p >= 1:
        return pts
    segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    target, acc = sum(segs) * max(p, 0), 0.0
    out = [pts[0]]
    for (a, b), s in zip(zip(pts, pts[1:]), segs):
        if acc + s >= target:
            u = (target - acc) / s if s else 0
            out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
            return out
        out.append(b)
        acc += s
    return out


def hatch(cx, cy, w, h, angle, gap, color, sw=2.0, seed=0, clip=None):
    """parallel hatching lines filling a box (shadow side of an organ)"""
    r = random.Random(seed)
    lines = []
    diag = math.hypot(w, h)
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    k = -diag / 2
    while k < diag / 2:
        ox, oy = cx - sa * k, cy + ca * k
        L = diag / 2 * r.uniform(0.85, 1.0)
        lines.append(path(f'M{f(ox - ca * L)} {f(oy - sa * L)} L{f(ox + ca * L)} {f(oy + sa * L)}', stroke=color, sw=sw))
        k += gap
    return g(lines, clip=clip)


def halftone(x0, y0, w, h, step, rmax, color, fn):
    """halftone dots; fn(u, v) -> 0..1 dot size for a gradient or a tone"""
    dots = []
    y = y0
    row = 0
    while y < y0 + h:
        x = x0 + (step / 2 if row % 2 else 0)
        while x < x0 + w:
            s = fn((x - x0) / w, (y - y0) / h)
            if s > 0.04:
                dots.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rmax * s)}"/>')
            x += step
        y += step * 0.866
        row += 1
    return f'<g fill="{color}">' + ''.join(dots) + '</g>'


def sticker(d, fill, outline='#ffffff', ow=14, shadow='rgba(0,0,0,0.133)', dx=6, dy=8):
    """the sticker treatment: soft offset shadow, thick white die-cut outline, then the fill"""
    return (path(d, fill=shadow, stroke=shadow, sw=ow, transform=f'translate({dx} {dy})') +
            path(d, fill=outline, stroke=outline, sw=ow) + path(d, fill=fill))
