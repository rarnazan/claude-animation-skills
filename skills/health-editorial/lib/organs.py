"""Original organ illustrations drawn from geometry, each with its physiology built into the motion.

Conventions (knowledge/medical/*.md has the sources):
- Front (anterior) view: the patient's right is the viewer's LEFT. Labels say "right"/"left" from the patient.
- Colour: oxygen-rich = CRIMSON, oxygen-poor = COBALT. Blue is a diagram convention: real oxygen-poor
  blood is dark red. Any episode that uses blue says so on screen once.
- Heart cycle (one beat, phase 0..1): atrial systole 0-0.15, ventricular systole 0.15-0.45 (AV valves shut =
  "lub" at 0.15, semilunar valves shut = "dub" at 0.45), diastole 0.45-1.
"""
import math

from look import BLUSH, CORAL, CRIMSON, COBALT, INK, PAPER, WHITE, SKY
from motion import TRAVEL, clamp, seg
from svg import circle, ellipse, f, g, hatch, path, rect, smooth_d, poly_d, partial, clip_path

# ---------------- heart ----------------

HEART_OUTLINE = [(-200, -70), (-120, -120), (-20, -112), (90, -132), (190, -100), (244, -10), (232, 110), (170, 210),
                 (80, 292), (20, 270), (-80, 210), (-180, 120), (-236, 20)]
CHAMBERS = {  # centre, radii: drawn in the cutaway
    'RA': ((-140, -20), (64, 70)), 'RV': ((-60, 140), (88, 92)),
    'LA': ((130, -40), (64, 56)), 'LV': ((110, 150), (82, 104)),
}
VALVES = {  # position, angle of the leaflet hinge line, which phase opens it
    'tricuspid': ((-108, 56), 20, 'av'), 'mitral': ((126, 52), -20, 'av'),
    'pulmonary': ((-6, -96), -60, 'sl'), 'aortic': ((54, -104), 60, 'sl'),
}
RIGHT_PATH = [(-170, -330), (-160, -160), (-140, -30), (-110, 60), (-70, 160), (-40, 90), (-10, -60), (-6, -120), (40, -200), (150, -230), (300, -240)]
LEFT_PATH = [(320, -40), (220, -40), (130, -40), (124, 60), (110, 170), (80, 80), (54, -60), (40, -180), (40, -300), (120, -330), (190, -280), (200, -140)]


def cycle(t, bpm=70):
    T = 60 / bpm
    beats = t / T
    return beats % 1.0, int(beats), T


def heart_state(phase):
    atria = 1 - 0.08 * math.sin(math.pi * clamp(phase / 0.15))
    vent = 1 - 0.1 * math.sin(math.pi * clamp((phase - 0.15) / 0.3))
    av_open = phase < 0.15 or phase > 0.5
    sl_open = 0.17 < phase < 0.45
    return atria, vent, av_open, sl_open


def _openness(phase, kind):
    """0 shut .. 1 open, with quick 0.03-phase swings so a valve visibly snaps"""
    if kind == 'av':      # open in atrial systole and diastole, shut 0.15-0.48
        return 1 - clamp((phase - 0.12) / 0.03) + clamp((phase - 0.48) / 0.03)
    return clamp((phase - 0.17) / 0.03) - clamp((phase - 0.42) / 0.03)   # outflow: open 0.17-0.45


def flow_pos(t, bpm=70, offset=0.0):
    """cumulative blood travel: surges each ventricular systole, drifts in diastole (pure function of t)"""
    ph, k, _ = cycle(t, bpm)
    surge = TRAVEL(clamp((ph - 0.15) / 0.3))
    return (k + 0.25 * ph + 0.75 * surge) / 1.0 + offset


def _along(pts, u):
    segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    total = sum(segs)
    target = (u % 1.0) * total
    for (a, b), s in zip(zip(pts, pts[1:]), segs):
        if target <= s:
            k = target / s
            return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        target -= s
    return pts[-1]


def heart(t, x, y, s=1.0, cutaway=0.0, bpm=70, flow=0.0, labels=0.0, hatch_on=True, show_valves=True):
    """the heart, beating at `bpm`. cutaway 0..1 opens the four chambers; flow 0..1 shows blood cells moving."""
    ph, _, _ = cycle(t, bpm)
    atria, vent, av_open, sl_open = heart_state(ph)
    sx = 0.5 * (atria + vent)
    out = []
    # great vessels behind the heart
    out.append(path('M-160 -100 L-170 -330', stroke=COBALT, sw=62, cap='round'))                 # superior vena cava
    out.append(path('M-150 180 L-150 262', stroke=COBALT, sw=58, cap='round'))                   # inferior vena cava
    out.append(path('M30 -100 C30 -300 60 -340 120 -340 C190 -340 210 -290 210 -130', stroke=CRIMSON, sw=72, cap='butt'))  # aorta arch
    out.append(path('M-10 -90 C0 -190 60 -230 160 -236 L300 -244', stroke=COBALT, sw=64, cap='butt'))  # pulmonary trunk to lungs
    out.append(path('M320 -40 L200 -46', stroke=CRIMSON, sw=40, cap='butt'))                    # pulmonary veins from lungs
    # body: top half follows the atria, bottom half the ventricles
    pts = [(px * (atria if py < 30 else vent), py * (atria if py < 30 else vent) + (0 if py < 30 else 30 * (1 - vent))) for px, py in HEART_OUTLINE]
    body = smooth_d(pts)
    out.append(path(body, fill=CORAL))
    if hatch_on:
        out.append(clip_path('hclip', path(body)))
        out.append(g([hatch(150, 140, 260, 300, 35, 18, '#8e1f2e', 3, seed=4)], opacity=0.35 * (1 - cutaway), clip='hclip'))
    out.append(path('M-150 -60 C-120 -96 -60 -100 -30 -80', stroke=WHITE, sw=14, opacity=0.6 * (1 - cutaway)))  # highlight
    out.append(path('M-12 -100 C10 40 0 160 40 268', stroke='#a8243a', sw=7, opacity=0.6 * (1 - cutaway)))       # interventricular groove
    if cutaway > 0:
        cw = []
        for name, ((cx, cy), (rx, ry)) in CHAMBERS.items():
            k = atria if name in ('RA', 'LA') else vent
            col = COBALT if name in ('RA', 'RV') else CRIMSON
            cw.append(ellipse(cx * k, cy * k + (0 if name in ('RA', 'LA') else 30 * (1 - vent)), rx * k, ry * k, fill=PAPER))
            cw.append(ellipse(cx * k, cy * k + (0 if name in ('RA', 'LA') else 30 * (1 - vent)), rx * k * 0.86, ry * k * 0.86, fill=col, opacity=0.85))
        cw.append(path('M10 -60 C0 60 10 160 40 250', stroke=CORAL, sw=26))      # septum
        out.append(g(cw, opacity=cutaway))
        if show_valves:
            vs = []
            av_amt = _openness(ph, 'av')
            sl_amt = _openness(ph, 'sl')
            for name, ((vx, vy), ang, kind) in VALVES.items():
                op = av_amt if kind == 'av' else sl_amt
                ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                nd = 1 if kind == 'av' else -1          # inflow valves open downward, outflow valves upward
                nx, ny = -uy * nd, ux * nd
                if ny * nd < 0:
                    nx, ny = -nx, -ny
                for side in (-1, 1):
                    hx, hy = vx + side * 28 * ux, vy + side * 28 * uy
                    closed = (vx + side * 2 * ux, vy + side * 2 * uy)
                    opened = (hx + nx * 30, hy + ny * 30)
                    tx, ty = closed[0] + (opened[0] - closed[0]) * op, closed[1] + (opened[1] - closed[1]) * op
                    vs.append(path(f'M{f(hx)} {f(hy)} L{f(tx)} {f(ty)}', stroke=WHITE, sw=10))
                vs.append(circle(vx - 28 * ux, vy - 28 * uy, 7, fill=WHITE))
                vs.append(circle(vx + 28 * ux, vy + 28 * uy, 7, fill=WHITE))
            out.append(g(vs, opacity=cutaway))
    if flow > 0:
        cells = []
        for pts_, col, n in ((RIGHT_PATH, COBALT, 9), (LEFT_PATH, CRIMSON, 9)):
            for i in range(n):
                u = flow_pos(t, bpm, i / n) / 2.0
                px, py = _along(pts_, u)
                cells.append(ellipse(px, py, 15, 11, fill=col if col == CRIMSON else '#5a6cf0', stroke=WHITE, stroke_width=4))
        out.append(g(cells, opacity=flow))
    if labels > 0:
        from svg import text
        lab = []
        for name, (lx, ly), full in (('RA', (-150, -24), 'right atrium'), ('RV', (-64, 150), 'right ventricle'),
                                      ('LA', (132, -34), 'left atrium'), ('LV', (112, 160), 'left ventricle')):
            lab.append(rect(lx - 42, ly - 26, 84, 50, fill=INK, rx=25))
            lab.append(text(lx, ly + 12, name, size=32, fill=WHITE, family='JetBrains Mono', weight=700))
        out.append(g(lab, opacity=labels))
    return g(out, tf=f'translate({f(x)} {f(y)}) scale({f(s * (0.98 + 0.02 * sx))})')


# ---------------- lungs ----------------

def bronchi(x, y, ang, L, depth, p, color, sw, out, seed=0):
    """recursive bronchial tree; p 0..1 draws it on from the trachea outward"""
    if depth == 0 or L < 8:
        return
    p_here = clamp(p * 5 - (5 - depth))
    if p_here <= 0:
        return
    x2 = x + L * math.cos(math.radians(ang)) * p_here
    y2 = y + L * math.sin(math.radians(ang)) * p_here
    out.append(path(f'M{f(x)} {f(y)} L{f(x2)} {f(y2)}', stroke=color, sw=sw))
    if p_here >= 1:
        spread = 26 + 6 * ((seed * 7 + depth) % 3)
        bronchi(x2, y2, ang - spread, L * 0.74, depth - 1, p, color, sw * 0.68, out, seed + 1)
        bronchi(x2, y2, ang + spread * 0.8, L * 0.7, depth - 1, p, color, sw * 0.68, out, seed + 2)


R_LUNG = [(-40, -260), (-110, -230), (-190, -120), (-240, 40), (-260, 200), (-200, 260), (-90, 250), (-40, 200), (-30, -100)]
L_LUNG = [(40, -260), (110, -230), (180, -120), (220, 40), (240, 200), (190, 262), (100, 250), (60, 150), (90, 90), (40, 40), (30, -100)]


def lungs(t, x, y, s=1.0, breath=0.0, tree=1.0, lobes=0.0, period=4.0):
    """front view. breath: 0 exhaled .. 1 inhaled (lungs widen, diaphragm flattens and drops)."""
    ex = 1.12 * (1 + 0.06 * breath)
    ey = 1 + 0.08 * breath
    out = []
    # trachea with cartilage rings
    out.append(path('M0 -470 L0 -250', stroke='#e9a596', sw=56, cap='butt'))
    out += [path(f'M-28 {y_} h56', stroke=WHITE, sw=7, opacity=0.7) for y_ in range(-460, -260, 30)]
    for side, pts in ((-1, R_LUNG), (1, L_LUNG)):
        sp = [(px * ex, py * ey + 20 * breath * (py > 0)) for px, py in pts]
        out.append(path(smooth_d(sp), fill=BLUSH))
        out.append(path(smooth_d([(px * 0.82, py * 0.8 - 10) for px, py in sp]), fill=WHITE, opacity=0.18))
    if lobes > 0:
        fiss = [path('M-60 -60 C-120 -40 -180 0 -240 30', stroke=CORAL, sw=6),       # right horizontal fissure
                path('M-60 230 C-110 120 -160 -40 -150 -170', stroke=CORAL, sw=6),   # right oblique fissure
                path('M60 230 C120 120 160 0 150 -170', stroke=CORAL, sw=6)]          # left oblique fissure
        out.append(g(fiss, opacity=lobes))
    tr = []
    bronchi(0, -250, 128, 92, 5, tree, '#d9665a', 24, tr, 1)
    bronchi(0, -250, 52, 88, 5, tree, '#d9665a', 24, tr, 4)
    out.append(g(tr))
    # diaphragm: a dome that drops and flattens on inhale
    dy = 290 + 44 * breath
    dome = 70 * (1 - 0.55 * breath)
    out.append(path(f'M-300 {f(dy + 30)} C-200 {f(dy - dome)} 200 {f(dy - dome)} 300 {f(dy + 30)}', stroke='#b4473c', sw=22))
    return g(out, tf=f'translate({f(x)} {f(y)}) scale({f(s)})')


def alveoli_cluster(cx, cy, r, t, breath=0.0, n=7):
    out = [path(f'M{f(cx)} {f(cy + r * 2.6)} L{f(cx)} {f(cy + r * 0.8)}', stroke='#d9665a', sw=r * 0.5)]
    k = 1 + 0.08 * breath
    spots = [(0, 0)] + [(math.cos(i * math.pi / 3) * r * 1.35, math.sin(i * math.pi / 3) * r * 1.35) for i in range(n - 1)]
    for i, (dx, dy) in enumerate(spots):
        out.append(circle(cx + dx * k, cy + dy * k, r * k, fill=BLUSH, stroke=WHITE, stroke_width=r * 0.12))
    # capillary net wrapping the sacs: blue in, red out
    out.append(path(f'M{f(cx - r * 2.6)} {f(cy + r * 1.6)} C{f(cx - r * 2)} {f(cy - r * 2)} {f(cx)} {f(cy - r * 2.2)} {f(cx + 0.3 * r)} {f(cy - 0.4 * r)}', stroke=COBALT, sw=r * 0.16, opacity=0.85))
    out.append(path(f'M{f(cx + 0.3 * r)} {f(cy - 0.4 * r)} C{f(cx + r)} {f(cy + r * 0.6)} {f(cx + r * 2.4)} {f(cy - r * 0.6)} {f(cx + r * 2.8)} {f(cy + r * 1.8)}', stroke=CRIMSON, sw=r * 0.16, opacity=0.85))
    return ''.join(out)


def rbc(x, y, r, color, rot=0, oxy=1.0):
    """red blood cell: a biconcave disc seen at an angle"""
    return g([ellipse(0, 0, r, r * 0.62, fill=color), ellipse(0, 0, r * 0.52, r * 0.28, fill='rgba(0,0,0,0.133)')],
             tf=f'translate({f(x)} {f(y)}) rotate({f(rot)})')


def exchange(t, x, y, s=1.0, progress=0.0):
    """alveolus wall and a capillary in section. O2 crosses into blood, CO2 crosses out (diffusion)."""
    from svg import text
    out = []
    out.append(path('M-420 -120 C-200 -330 200 -330 420 -120 L420 -40 C200 -250 -200 -250 -420 -40 Z', fill=BLUSH))  # alveolar wall (thin)
    out.append(text(0, -330, 'AIR SAC', size=30, fill=INK, family='JetBrains Mono', weight=500, opacity=0.7))
    out.append(path('M-460 120 C-200 -60 200 -60 460 120 L460 230 C200 50 -200 50 -460 230 Z', fill='#f7d3cb'))     # capillary
    out.append(text(0, 250, 'CAPILLARY', size=30, fill=INK, family='JetBrains Mono', weight=500, opacity=0.7))
    # red cells travel left to right and redden as they load oxygen
    for i in range(6):
        u = ((t * 0.12 + i / 6) % 1.0)
        px = -480 + 960 * u
        py = 120 - 170 * math.sin(math.pi * u) * 0.55 + 30
        mix = clamp((u - 0.25) / 0.5)
        col = _mix('#4a5bd9', CRIMSON, mix)
        out.append(rbc(px, py, 46, col, rot=-20 + 40 * u))
    # gas molecules
    for i in range(7):
        ph = (t * 0.35 + i / 7) % 1.0
        ox = -260 + i * 86
        o_y = -230 + 300 * TRAVEL(ph)
        c_y = 110 - 330 * TRAVEL((ph + 0.5) % 1.0)
        a = clamp(progress * 3 - 0.2)
        out.append(g([circle(ox, o_y, 16, fill=WHITE, stroke=CRIMSON, stroke_width=5), circle(ox + 20, o_y, 16, fill=WHITE, stroke=CRIMSON, stroke_width=5)], opacity=a))
        out.append(g([circle(ox + 40, c_y, 13, fill=INK), circle(ox + 18, c_y, 15, fill=SKY), circle(ox + 62, c_y, 15, fill=SKY)], opacity=a * 0.9))
    return g(out, tf=f'translate({f(x)} {f(y)}) scale({f(s)})')


def _mix(a, b, p):
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(int(x + (y - x) * p) for x, y in zip(ca, cb))


# ---------------- soap ----------------

def soap_molecule(x, y, ang, s=1.0, t=0.0):
    """a head that likes water (circle) and a tail that likes oil (wiggle)"""
    a = math.radians(ang)
    pts = [(x + (24 + i * 9) * s * math.cos(a) + 5 * s * math.sin(i * 1.3 + t * 6) * -math.sin(a),
            y + (24 + i * 9) * s * math.sin(a) + 5 * s * math.sin(i * 1.3 + t * 6) * math.cos(a)) for i in range(8)]
    return path(smooth_d(pts, closed=False), stroke=INK, sw=5 * s) + circle(x, y, 18 * s, fill=SKY, stroke=INK, stroke_width=4 * s)


def micelle(cx, cy, r, t, p=1.0, n=16, core=''):
    """soap molecules close into a ring, tails inward, around whatever they trapped (core)"""
    out = [core]
    for i in range(n):
        a = 2 * math.pi * i / n + t * 0.3
        rr = r + (1 - p) * 220 * (0.6 + 0.4 * math.sin(i * 2.1))
        out.append(soap_molecule(cx + rr * math.cos(a), cy + rr * math.sin(a), math.degrees(a) + 180, 1.0, t + i))
    return ''.join(out)
