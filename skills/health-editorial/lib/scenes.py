"""Reusable shots. Each is scene(t, dur, P) -> SVG body, where P is the manifest's `params` dict.

Shared params every scene reads:
  bg            background colour          (default PAPER)
  ink           text colour                (default INK)
  tag           issue tag, top left        ("HEALTH, ILLUSTRATED · No.01")
  captions      [{at, text, size?, highlight?, y?, out?, face?}] kinetic headlines
  notes         [{at, text}] small mono footnotes (the honest small print)
  source        a source chip shown under the captions
Layout keeps type inside the 9:16 reel safe area (y 220..1500, x 100..980).
"""
import math

from characters import Person, germ, hand
from look import (BLUSH, COBALT, CORAL, CRIMSON, INK, LIME, MINT, PAPER, SKIN, SKY, SUN, WHITE, PLUM,
                  confetti_shapes, dots_field, grid, paper, sunburst, wipe_bar)
from motion import ARRIVE, EASES, OVERSHOOT, TRAVEL, bell, clamp, flow, lerp, seg, stagger, track, wave, on_ns, boil_seed
from organs import alveoli_cluster, exchange, heart, lungs, micelle, soap_molecule, cycle, rbc
from svg import H, W, circle, ellipse, f, g, path, rect, smooth_d, partial, boil, wobbly_line, poly_d, tf, sticker
from typeset import kinetic, static, tag, width

CAP_Y = 400


# ---------- shared layers ----------

def chrome(t, dur, P):
    out = []
    ink = P.get('ink', INK)
    if P.get('tag'):
        a = ARRIVE(seg(t, 0.05, 0.4))
        out.append(g([tag(100, 300, P['tag'], size=26, fill=P.get('bg', PAPER), bg=ink)], opacity=a, tf=f'translate({f(-30 * (1 - a))} 0)'))
    for c in P.get('captions', []):
        out.append(kinetic(t, c['at'], c['text'], W / 2, c.get('y', CAP_Y), size=c.get('size', 82), face=c.get('face', 'headline'),
                           fill=c.get('fill', ink), highlight=c.get('highlight'), hl_color=c.get('hl', SUN),
                           out_at=c.get('out'), max_w=c.get('max_w', 880)))
    for n in P.get('notes', []):
        a = clamp(seg(t, n['at'], 0.4)) * (1 - clamp(seg(t, n.get('out', 99), 0.2)))
        y = n.get('y', 1440)
        out.append(static(W / 2, y, n['text'], n.get('size', 30), 'mono', fill=ink, opacity=0.75 * a))
    if P.get('source'):
        s = P['source']
        a = clamp(seg(t, s.get('at', 0.6), 0.35))
        out.append(tag(W / 2, s.get('y', 1480), 'SOURCE · ' + s['text'], size=24, fill=ink, bg=P.get('chip', 'rgba(0,0,0,0.08)'), anchor='middle', opacity=a))
    return ''.join(out)


def camera(t, dur, P, body):
    """slow push-in ("living hold"): the frame never sits dead, measured in the references as ~3-8 % over a shot"""
    c = P.get('camera', {})
    push = c.get('push', 0.04)
    s = 1 + push * TRAVEL(clamp(t / dur))
    cx, cy = c.get('cx', W / 2), c.get('cy', H / 2)
    return f'<g transform="translate({f(cx)} {f(cy)}) scale({f(s)}) translate({f(-cx)} {f(-cy)})">{body}</g>'


# ---------- scenes ----------

def title(t, dur, P):
    bg = P.get('bg', COBALT)
    out = [sunburst(W / 2, 1000, WHITE, rays=20, rot=t * 6, opacity=0.07)]
    out.append(confetti_shapes(P.get('seed', 3), P.get('confetti', [CORAL, SUN, MINT, WHITE]), n=12, t=t, area=(60, 560, 960, 860)))
    hero = P.get('hero', 'heart')
    pop = OVERSHOOT(seg(t, 0.25, 0.6))
    if hero == 'heart':
        h = heart(t, 0, 0, 1.0, bpm=P.get('bpm', 70))
    elif hero == 'lungs':
        h = lungs(t, 0, 80, 0.9, breath=0.5 + 0.5 * wave(t, 4.0, -0.25))
    else:
        rub = wave(t, 0.5) * 24
        h = hand(-120 + rub, 330, 18, 1.1, SKIN[1]) + hand(120 - rub, 330, -18, 1.1, SKIN[0], flip=True) + \
            ''.join(germ(-200 + 150 * i, -180 + 40 * math.sin(i * 2 + t * 2), 46, i + 2, t, [MINT, LIME][i % 2]) for i in range(4))
    out.append(g([h], tf=f'translate({W / 2} 1020) scale({f(0.86 * pop)})'))
    out.append(chrome(t, dur, P))
    return ''.join(out)


def counter(t, dur, P):
    """a big number counting up: the reference stat beat (19-paperclip: "70 / 118" counts in, then sits)"""
    ink = P.get('ink', INK)
    out = [dots_field(P.get('seed', 5), P.get('dots', CORAL), n=26, t=t, opacity=0.12)]
    p = ARRIVE(seg(t, P.get('count_at', 0.3), P.get('count_dur', 1.6)))
    v = lerp(P.get('from', 0), P['to'], p)
    fmt = P.get('format', '{:,.0f}')
    s = P.get('prefix', '') + fmt.format(v) + P.get('suffix', '')
    size = P.get('size', 200)
    land = OVERSHOOT(seg(t, P.get('count_at', 0.3) + P.get('count_dur', 1.6) - 0.15, 0.4))
    sc = 1 + 0.06 * math.sin(math.pi * clamp(land))
    out.append(g([static(0, 0, s, size, 'display', fill=P.get('num_color', ink))], tf=f'translate({W / 2} {P.get("num_y", 900)}) scale({f(sc)})'))
    icon = P.get('icon')
    if icon == 'heart':
        out.append(heart(t, W / 2, 1180, 0.45, bpm=P.get('bpm', 70), hatch_on=False))
    elif icon == 'alveoli':
        out.append(alveoli_cluster(W / 2, 1150, 52, t, breath=0.5 + 0.5 * wave(t, 4)))
    out.append(chrome(t, dur, P))
    return ''.join(out)


def heart_open(t, dur, P):
    """the heart zooms in, then its front opens to show four chambers, valves and flow"""
    z = lerp(P.get('s0', 0.9), P.get('s1', 1.45), TRAVEL(seg(t, 0, P.get('zoom', 1.2))))
    cut = ARRIVE(seg(t, P.get('cut_at', 0.9), 0.6))
    fl = clamp(seg(t, P.get('flow_at', 1.6), 0.5))
    lab = clamp(seg(t, P.get('labels_at', 2.0), 0.4)) * (1 - clamp(seg(t, P.get('labels_out', 99), 0.3)))
    out = [grid(90, P.get('ink', INK), 0.05)]
    out.append(heart(t, W / 2 + P.get('dx', 0), P.get('y', 1040), z, cutaway=cut, flow=fl * P.get('flow', 1.0), labels=lab, bpm=P.get('bpm', 70)))
    # lub / dub marks on valve closures
    if P.get('lubdub'):
        ph, k, T = cycle(t, P.get('bpm', 70))
        for name, at, x in (('lub', 0.15, 330), ('dub', 0.45, 760)):
            u = (ph - at) % 1.0
            if u < 0.35 and t > P.get('lubdub_at', 1.0):
                a = bell(u / 0.35)
                out.append(g([static(0, 0, name, 72, 'serif', fill=CRIMSON)], opacity=a, tf=f'translate({x} {1380 - 30 * u}) rotate({-8 if name == "lub" else 8})'))
    out.append(chrome(t, dur, P))
    return ''.join(out)


def circuit(t, dur, P):
    """two loops through one heart: right side to the lungs, left side to the body (a figure of eight)"""
    out = []
    cx, cy = W / 2, 1000
    lung_y, body_y = cy - 330, cy + 300
    a = ARRIVE(seg(t, 0.2, 0.8))
    # lung and body stations as flat icons
    out.append(g([lungs(t, 0, 0, 0.36, breath=0.5 + 0.5 * wave(t, 4, -0.25))], tf=f'translate({cx} {lung_y + 40})', opacity=a))
    body = Person(skin=SKIN[1], hair_style='bob', shirt=MINT, hair='#3a2416').draw(0, 0, 0.42, {'blink': 1.0 if (t % 3.2) < 0.12 else 0.0, 'mouth': 'smile', 'breathe': 4 * wave(t, 4)})
    out.append(g([body], tf=f'translate({cx} {body_y + 150})', opacity=a))
    # loops drawn on
    draw = TRAVEL(seg(t, 0.4, 1.4))
    right_loop = [(cx - 60, cy - 40), (cx - 330, cy - 160), (cx - 300, lung_y + 60), (cx - 120, lung_y - 10)]
    to_left = [(cx + 120, lung_y - 10), (cx + 300, lung_y + 60), (cx + 330, cy - 160), (cx + 60, cy - 40)]
    left_loop = [(cx + 60, cy + 60), (cx + 330, cy + 200), (cx + 300, body_y - 40), (cx + 130, body_y + 10)]
    to_right = [(cx - 130, body_y + 10), (cx - 300, body_y - 40), (cx - 330, cy + 200), (cx - 60, cy + 60)]
    loops = [(right_loop, COBALT), (to_left, CRIMSON), (left_loop, CRIMSON), (to_right, COBALT)]
    from svg import resample
    dense = []
    for pts, col in loops:
        sm = _spline(pts, 40)
        dense.append((sm, col))
        out.append(path(poly_d(partial(sm, draw), closed=False), stroke=col, sw=30, opacity=0.25))
        out.append(path(poly_d(partial(sm, draw), closed=False), stroke=col, sw=8))
    # travelling cells: one continuous route, colour flips at the lungs and at the body
    route = []
    for sm, col in dense:
        route += [(x, y, col) for x, y in sm]
    if t > 1.6:
        for i in range(14):
            u = ((t - 1.6) * P.get('speed', 0.09) + i / 14) % 1.0
            x, y, col = route[int(u * (len(route) - 1))]
            out.append(ellipse(x, y, 20, 14, fill=col, stroke=WHITE, stroke_width=4))
    out.append(heart(t, cx, cy, 0.48, hatch_on=False))
    for lbl, x, y, col, at in P.get('labels', []):
        la = OVERSHOOT(seg(t, at, 0.45))
        out.append(g([tag(0, 0, lbl, 28, WHITE, col, anchor='middle')], tf=f'translate({x} {y}) scale({f(la)})', opacity=clamp(la)))
    out.append(chrome(t, dur, P))
    return ''.join(out)


def _spline(pts, n):
    out = []
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        for k in range(n // (len(pts) - 1)):
            u = k / (n // (len(pts) - 1))
            u2, u3 = u * u, u * u * u
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def germs_on_hands(t, dur, P):
    """a character looks at their hands; germs pop on with a stagger (one main action, idle elsewhere)"""
    out = [confetti_shapes(9, [MINT, SKY], n=8, t=t, area=(80, 600, 920, 900), scale=0.8)]
    look = flow(t, [(0, 0.0), (1.0, 0.0), (1.4, 0.6), (3.0, 0.6), (3.4, 0.0)])
    pose = {'armL': (track(t, [(0, 112), (0.6, 60)]), track(t, [(0, -14), (0.6, -120)])),
            'armR': (track(t, [(0, 68), (0.6, 120)]), track(t, [(0, 14), (0.6, 120)])),
            'look': (0, look), 'head': 6 * look, 'blink': 1.0 if 1.9 < t < 2.02 else 0.0,
            'mouth': 'o' if t > 1.6 else 'smile', 'brow': 0.8 if t > 1.6 else 0, 'breathe': 3 * wave(t, 3.6)}
    out.append(Person(skin=SKIN[2], hair_style='curls', shirt=CORAL).draw(W / 2, 1480, 1.25, pose))
    for i in range(P.get('n', 7)):
        a = stagger(t, 1.2, i, 0.13, 0.4)
        if a <= 0:
            continue
        ang = 200 - i * (220 / max(1, P.get('n', 7) - 1))   # around the hands, never over the face
        gx = W / 2 + 250 * math.cos(math.radians(ang))
        gy = 1060 + 170 * math.sin(math.radians(ang)) + 14 * wave(t, 1.3, i * 0.3)
        out.append(g([germ(0, 0, 40 + 10 * (i % 3), i + 11, t, [MINT, LIME][i % 2])], tf=f'translate({f(gx)} {f(gy)}) scale({f(a)})'))
    out.append(chrome(t, dur, P))
    return ''.join(out)


def micelle_scene(t, dur, P):
    """soap molecules fly in on a stagger, close into a pocket around a germ, then rinse away"""
    cx, cy = W / 2, 980
    out = []
    intro = ARRIVE(seg(t, 0.1, 0.5))
    # one molecule explained, large
    one = clamp(1 - seg(t, P.get('ring_at', 2.2) - 0.3, 0.3))
    if one > 0:
        out.append(g([soap_molecule(0, 0, 0, 6.0, t)], tf=f'translate({cx - 260} 1000)', opacity=one * intro))
        out.append(static(cx - 260, 860, 'water-loving head', 32, 'mono', fill=INK, opacity=one * 0.8 * clamp(seg(t, 0.6, 0.3))))
        out.append(static(cx + 160, 1150, 'oil-loving tail', 32, 'mono', fill=INK, opacity=one * 0.8 * clamp(seg(t, 0.9, 0.3))))
    close = TRAVEL(seg(t, P.get('ring_at', 2.2), 1.0))
    rinse = EASES['leave'](seg(t, P.get('rinse_at', 4.2), 0.9))
    gx, gy = cx, cy - 1200 * 0 + 1400 * rinse
    core = germ(gx, gy, 70, 21, t, MINT, mood='o') if t > 1.6 or close > 0 else ''
    if t > 1.6:
        out.append(micelle(gx, gy, 120, t, close, n=18, core=core))
    # water stream on rinse
    if rinse > 0:
        for i in range(9):
            x = cx - 260 + i * 65
            y0 = -200 + 2400 * ((t * 1.1 + i * 0.13) % 1.0)
            out.append(path(f'M{f(x)} {f(y0)} l0 160', stroke=SKY, sw=18, opacity=0.6 * clamp(rinse * 3)))
    out.append(chrome(t, dur, P))
    return ''.join(out)


def scrub(t, dur, P):
    """two hands rub (on twos, for a hand-made cadence), suds swell, a 20-second ring fills"""
    tt = on_ns(t, 30, 2)
    out = []
    rub = wave(tt, 0.42) * 46
    cx, cy = W / 2, 1060
    out.append(hand(cx - 110 + rub, cy + 330, 16 + rub * 0.12, 1.25, SKIN[1]))
    out.append(hand(cx + 110 - rub, cy + 330, -16 + rub * 0.12, 1.25, SKIN[0], flip=True))
    # suds: circles that grow with time, boiling slightly
    suds = clamp(seg(t, 0.4, 2.0))
    for i in range(22):
        sx = cx + 300 * math.sin(i * 2.4) * (0.4 + 0.6 * ((i * 37) % 10) / 10)
        sy = cy + 80 - 260 * ((i * 53) % 10) / 10
        r = (14 + (i % 5) * 9) * suds * (1 + 0.08 * wave(tt, 0.8, i * 0.17))
        jx, jy = boil([(0, 0)], boil_seed(t, 30, 3, i), 2.0)[0]
        out.append(circle(sx + jx, sy + jy, r, fill=WHITE, stroke=SKY, stroke_width=4))
    # germs knocked off and fading
    for i in range(5):
        p = seg(t, 0.8 + i * 0.5, 1.2)
        if 0 < p < 1:
            out.append(germ(cx - 260 + i * 130, cy - 40 - 240 * TRAVEL(p), 34, 40 + i, t, [MINT, LIME][i % 2], 'o', alpha=1 - p))
    # timer ring
    rx, ry, rr = W / 2, 760, 110
    ring = clamp(seg(t, 0.3, dur - 1.2))
    secs = int(round(20 * ring))
    out.append(circle(rx, ry, rr, fill=WHITE))
    out.append(circle(rx, ry, rr, stroke='rgba(0,0,0,0.094)', stroke_width=22))
    if ring > 0:
        a1 = math.radians(-90 + 359.9 * ring)
        large = 1 if ring > 0.5 else 0
        out.append(path(f'M{rx} {ry - rr} A{rr} {rr} 0 {large} 1 {f(rx + rr * math.cos(a1))} {f(ry + rr * math.sin(a1))}', stroke=MINT, sw=22))
    out.append(static(rx, ry + 30, f'{secs}', 92, 'display', fill=INK))
    out.append(static(rx, ry + 76, 'SECONDS', 22, 'mono', fill=INK, opacity=0.7))
    out.append(chrome(t, dur, P))
    return ''.join(out)


def checklist(t, dur, P):
    """steps land on a grid one per beat (Bauhaus/flat cadence), each with a check that draws on"""
    steps = P['steps']
    out = [grid(90, INK, 0.05)]
    y0, gap = P.get('y0', 640), P.get('gap', 160)
    for i, (word, sub, col) in enumerate(steps):
        a = stagger(t, 0.4, i, P.get('step', 0.45), 0.5)
        if a <= 0:
            continue
        y = y0 + i * gap
        chk = TRAVEL(seg(t, 0.4 + i * P.get('step', 0.45) + 0.3, 0.3))
        row = [rect(140, y - 62, 800, 124, fill=col, rx=62),
               circle(210, y, 42, fill=WHITE),
               static(210, y + 20, str(i + 1), 54, 'display', fill=col),
               static(290, y + 4, word, 62, 'display', fill=WHITE, anchor='start'),
               static(290, y + 44, sub, 26, 'mono', fill=WHITE, anchor='start', opacity=0.9)]
        ck = partial([(840, y), (868, y + 28), (912, y - 26)], chk)
        if chk > 0:
            row.append(path(poly_d(ck, closed=False), stroke=WHITE, sw=14))
        out.append(g(row, tf=f'translate({f(-60 * (1 - a))} 0)', opacity=clamp(a)))
    out.append(chrome(t, dur, P))
    return ''.join(out)


def breathe(t, dur, P):
    """lungs breathe with the diaphragm; the airway tree draws itself on; in/out labels follow the breath"""
    period = P.get('period', 4.0)
    br = 0.5 - 0.5 * math.cos(2 * math.pi * t / period)
    tree = clamp(seg(t, P.get('tree_at', 0.2), P.get('tree_dur', 1.8)))
    out = [grid(90, INK, 0.04)]
    out.append(lungs(t, W / 2, P.get('y', 1020), P.get('s', 1.2), breath=br, tree=tree, lobes=P.get('lobes', 0.0)))
    inhale = math.sin(2 * math.pi * t / period) > 0
    if P.get('arrows', True) and t > 0.6:
        ay = P.get('y', 1020) + (330 + 44 * br) * P.get('s', 1.2) + 40
        d = 1 if inhale else -1
        for x in (W / 2 - 200, W / 2 + 200):
            out.append(path(f'M{x} {f(ay - 40 * d)} l0 {80 * d} m-26 {-26 * d} l26 {26 * d} l26 {-26 * d}', stroke=CRIMSON, sw=12))
        out.append(tag(W / 2, ay + 95, 'DIAPHRAGM DOWN · AIR IN' if inhale else 'DIAPHRAGM UP · AIR OUT', 28, WHITE, CRIMSON, anchor='middle'))
    out.append(chrome(t, dur, P))
    return ''.join(out)


def zoom_through(t, dur, P):
    """zoom-through into the alveoli: the cluster scales past the camera and the next shot cuts on its peak speed"""
    z = math.exp(lerp(math.log(0.4), math.log(P.get('z1', 4.2)), EASES['morph'](seg(t, 0.2, dur - 0.2))))
    br = 0.5 + 0.5 * wave(t, 4.0, -0.25)
    out = [g([alveoli_cluster(0, 0, 70, t, br)], tf=f'translate({W / 2} 960) scale({f(z)})')]
    out.append(chrome(t, dur, P))
    return ''.join(out)


def gas_exchange(t, dur, P):
    out = [exchange(t, W / 2, 980, P.get('s', 1.05), progress=seg(t, 0.4, 1.0))]
    key = [('O₂ IN', CRIMSON, 760, 1.2), ('CO₂ OUT', INK, 1240, 1.6)]
    for s_, col, y, at in key:
        a = OVERSHOOT(seg(t, at, 0.4))
        out.append(g([tag(0, 0, s_, 30, WHITE, col, anchor='middle')], tf=f'translate({W - 190} {y}) scale({f(a)})', opacity=clamp(a)))
    out.append(chrome(t, dur, P))
    return ''.join(out)


def end_card(t, dur, P):
    out = [sunburst(W / 2, 960, WHITE, rays=24, rot=-t * 4, opacity=0.06)]
    hero = P.get('hero')
    if hero == 'heart':
        out.append(heart(t, W / 2, 1000, 0.7, hatch_on=False))
    elif hero == 'lungs':
        out.append(lungs(t, W / 2, 1060, 0.7, breath=0.5 - 0.5 * math.cos(2 * math.pi * t / 4)))
    elif hero == 'hands':
        rub = wave(t, 0.6) * 20
        out.append(hand(W / 2 - 100 + rub, 1200, 14, 0.9, SKIN[1]) + hand(W / 2 + 100 - rub, 1200, -14, 0.9, SKIN[0], flip=True))
    srcs = P.get('sources', [])
    for i, s_ in enumerate(srcs):
        a = clamp(seg(t, P.get('src_at', 1.0) + i * 0.12, 0.3))
        out.append(static(W / 2, 1320 + i * 40, s_, 26, 'mono', fill=P.get('ink', WHITE), opacity=0.8 * a))
    out.append(chrome(t, dur, P))
    return ''.join(out)


SCENES = {'title': title, 'counter': counter, 'heart_open': heart_open, 'circuit': circuit,
          'germs_on_hands': germs_on_hands, 'micelle': micelle_scene, 'scrub': scrub, 'checklist': checklist,
          'breathe': breathe, 'zoom_through': zoom_through, 'gas_exchange': gas_exchange, 'end_card': end_card}


def frame_svg(kind, t, dur, P, seed=1):
    from svg import document
    bg = P.get('bg', PAPER)
    body = SCENES[kind](t, dur, P)
    grain = paper(seed, color=P.get('grain', 'rgba(0,0,0,0.094)' if bg != PAPER else '#d9cfb8'), opacity=P.get('grain_a', 0.6))
    return document(grain + camera(t, dur, P, body), bg=bg)
