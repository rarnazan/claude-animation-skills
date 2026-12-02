"""Original flat editorial characters, built from geometry and rigged at their joints.

Proportions (knowledge/visual-grammar.md, "characters"): head ~ 1/3 of total height, tube limbs with
round caps, no outlines on the person (flat fills), one ink line only for the features. Arms never
mirror each other; the forearm angle is shoulder angle + elbow bend.
"""
import math

from look import BLUSH, INK, WHITE
from svg import circle, ellipse, f, g, path, rect, smooth_d, blob, tf

DEFAULT_POSE = dict(head=0.0, lean=0.0, armL=(112.0, -14.0), armR=(68.0, 14.0), legL=4.0, legR=-4.0,
                    blink=0.0, mouth='smile', look=(0.0, 0.0), brow=0.0, breathe=0.0)


def _limb(x, y, a1, l1, a2, l2, color, w):
    r1, r2 = math.radians(a1), math.radians(a1 + a2)
    ex, ey = x + l1 * math.cos(r1), y + l1 * math.sin(r1)
    hx, hy = ex + l2 * math.cos(r2), ey + l2 * math.sin(r2)
    return path(f'M{f(x)} {f(y)} L{f(ex)} {f(ey)} L{f(hx)} {f(hy)}', stroke=color, sw=w), (hx, hy)


class Person:
    def __init__(self, skin='#f2c7a5', hair='#2a1f3d', shirt='#2b3fd6', pants='#1d1b2f', hair_style='crop',
                 glasses=False, coat=False):
        self.skin, self.hair, self.shirt, self.pants = skin, hair, shirt, pants
        self.hair_style, self.glasses, self.coat = hair_style, glasses, coat

    def head(self, p):
        lx, ly = p['look']
        out = []
        # back hair
        if self.hair_style == 'bob':
            out.append(path(smooth_d([(-100, -10), (-104, -90), (-60, -132), (0, -142), (60, -132), (104, -90), (100, -10), (70, 30), (-70, 30)]), fill=self.hair))
        if self.hair_style == 'curls':
            out += [circle(math.cos(a) * 92, -40 + math.sin(a) * 86, 34, fill=self.hair) for a in [i * 0.5 - 3.6 for i in range(9)]]
        out.append(ellipse(-92, 0, 18, 24, fill=self.skin))
        out.append(ellipse(92, 0, 18, 24, fill=self.skin))
        out.append(path(smooth_d([(0, -120), (70, -104), (98, -40), (92, 40), (50, 100), (0, 112), (-50, 100), (-92, 40), (-98, -40), (-70, -104)]), fill=self.skin))
        # front hair
        if self.hair_style == 'crop':
            out.append(path('M-98 -34 C-104 -110 -40 -146 10 -138 C70 -132 106 -96 98 -30 C80 -62 40 -78 -6 -76 C-48 -74 -78 -62 -98 -34 Z', fill=self.hair))
        elif self.hair_style == 'bob':
            out.append(path('M-96 -20 C-100 -100 -40 -140 6 -136 C60 -132 102 -96 96 -20 C70 -70 30 -92 -10 -70 C-40 -56 -70 -50 -96 -20 Z', fill=self.hair))
        elif self.hair_style == 'curls':
            out += [circle(-70 + i * 35, -100 + abs(i - 2) * 10, 30, fill=self.hair) for i in range(5)]
        # face: features drift toward the look direction (head turn cue)
        ex = 34
        eh = 13 * (1 - 0.92 * p['blink'])
        for sx in (-1, 1):
            out.append(ellipse(sx * ex + lx * 10, 6 + ly * 6, 10, max(eh, 1.6), fill=INK))
            out.append(path(f'M{f(sx * ex - 16 + lx * 10)} {f(-22 - p["brow"] * 10)} q16 {f(-8 - p["brow"] * 4)} 32 0', stroke=INK, sw=5))
        if self.glasses:
            for sx in (-1, 1):
                out.append(circle(sx * ex + lx * 10, 6 + ly * 6, 26, stroke=INK, stroke_width=5))
            out.append(path(f'M{f(-ex + 26 + lx * 10)} {f(4 + ly * 6)} h{f(2 * ex - 52)}', stroke=INK, sw=5))
        out.append(ellipse(-58 + lx * 8, 44, 14, 9, fill=BLUSH, opacity=0.8))
        out.append(ellipse(58 + lx * 8, 44, 14, 9, fill=BLUSH, opacity=0.8))
        mx, my = lx * 12, 58 + ly * 6
        m = p['mouth']
        if m == 'smile':
            out.append(path(f'M{f(mx - 20)} {f(my)} q20 18 40 0', stroke=INK, sw=6))
        elif m == 'open':
            out.append(path(f'M{f(mx - 22)} {f(my - 4)} q22 36 44 0 Z', fill=INK))
        elif m == 'o':
            out.append(ellipse(mx, my + 4, 10, 13, fill=INK))
        else:
            out.append(path(f'M{f(mx - 16)} {f(my + 2)} h32', stroke=INK, sw=6))
        return ''.join(out)

    def draw(self, x, y, s=1.0, pose=None, flip=False):
        p = dict(DEFAULT_POSE)
        p.update(pose or {})
        br = p['breathe']
        out = []
        # legs (pivot at the hips)
        for hx, a, in ((-34, p['legL']), (34, p['legR'])):
            leg, foot = _limb(hx, -180, 90 + a, 90, -a * 0.4, 86, self.pants, 46)
            out.append(leg)
            out.append(ellipse(foot[0] + 10, foot[1] + 4, 34, 18, fill=INK))
        body = []
        torso = path(smooth_d([(-70, -380 - br), (70, -380 - br), (92, -260), (84, -170), (-84, -170), (-92, -260)]), fill=self.shirt)
        body.append(torso)
        if self.coat:
            body.append(path('M-70 -380 L-92 -260 L-84 -150 L-30 -150 L-6 -372 Z M70 -380 L92 -260 L84 -150 L30 -150 L6 -372 Z', fill=WHITE))
            body.append(rect(40, -320, 30, 8, fill=INK, rx=4))
        body.append(path(f'M-26 {-378 - br} q26 26 52 0', stroke=INK, sw=5, opacity=0.35))
        # arms (pivot at the shoulders); right arm drawn last so it reads in front
        armL, handL = _limb(-74, -360 - br, p['armL'][0], 96, p['armL'][1], 92, self.skin if not self.coat else WHITE, 34)
        armR, handR = _limb(74, -360 - br, p['armR'][0], 96, p['armR'][1], 92, self.skin if not self.coat else WHITE, 34)
        body.append(armL + circle(handL[0], handL[1], 22, fill=self.skin))
        head = g([self.head(p)], tf=tf(0, -480 - br * 1.4, p['head'], ox=0, oy=100))
        body.append(head)
        body.append(armR + circle(handR[0], handR[1], 22, fill=self.skin))
        out.append(g(body, tf=f'rotate({f(p["lean"])} 0 -180)'))
        flipT = ' scale(-1 1)' if flip else ''
        return g([ellipse(0, 8, 130, 18, fill=INK, opacity=0.12)] + out, tf=f'translate({f(x)} {f(y)}) scale({f(s)}){flipT}')


def hand(x, y, rot, s, skin, flip=False, spread=0.0, nail='#ffffff'):
    """a big stylised hand (palm + four capsule fingers + thumb), origin at the wrist"""
    fingers = []
    lens = [150, 170, 160, 128]
    for i, L in enumerate(lens):
        a = -90 + (i - 1.5) * (9 + spread * 6)
        fx = -48 + i * 32
        r = math.radians(a)
        tip = (fx + L * math.cos(r), -170 + L * math.sin(r))
        fingers.append(path(f'M{f(fx)} -150 L{f(tip[0])} {f(tip[1])}', stroke=skin, sw=40))
        fingers.append(circle(tip[0] + 4 * math.cos(r), tip[1] + 4 * math.sin(r), 7, fill=nail, opacity=0.55))
    palm = path(smooth_d([(-66, 0), (-80, -110), (-70, -186), (66, -186), (80, -100), (60, 0)]), fill=skin)
    thumb = path('M-60 -70 C-100 -96 -126 -126 -138 -168', stroke=skin, sw=42)
    crease = path('M-50 -120 q20 30 10 80', stroke='rgba(0,0,0,0.094)', sw=6)
    flipT = ' scale(-1 1)' if flip else ''
    return g([thumb, palm] + fingers + [crease], tf=f'translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(s)}){flipT}')


def germ(cx, cy, r, seed, t, color, mood='grin', spikes=9, alpha=1.0):
    """a microbe mascot: wobbling body, stubby pili, a face. Germs are cast as cheeky, never scary."""
    body = blob(cx, cy, r, seed, wobble=0.1, n=12, t=t, speed=2.2)
    out = []
    for i in range(spikes):
        a = 2 * math.pi * i / spikes + seed + t * 0.6
        x0, y0 = cx + r * 0.95 * math.cos(a), cy + r * 0.95 * math.sin(a)
        x1, y1 = cx + r * 1.32 * math.cos(a), cy + r * 1.32 * math.sin(a)
        out.append(path(f'M{f(x0)} {f(y0)} L{f(x1)} {f(y1)}', stroke=color, sw=r * 0.13))
        out.append(circle(x1, y1, r * 0.1, fill=color))
    out.append(path(smooth_d(body), fill=color))
    out.append(path(smooth_d(blob(cx - r * 0.25, cy - r * 0.25, r * 0.35, seed + 3, 0.1, 8)), fill=WHITE, opacity=0.25))
    for sx in (-1, 1):
        out.append(ellipse(cx + sx * r * 0.3, cy - r * 0.1, r * 0.16, r * 0.2, fill=WHITE))
        out.append(circle(cx + sx * r * 0.3 + r * 0.04, cy - r * 0.08, r * 0.09, fill=INK))
    if mood == 'grin':
        out.append(path(f'M{f(cx - r * 0.3)} {f(cy + r * 0.25)} q{f(r * 0.3)} {f(r * 0.3)} {f(r * 0.6)} 0', stroke=INK, sw=r * 0.08))
    else:
        out.append(ellipse(cx, cy + r * 0.33, r * 0.14, r * 0.18, fill=INK))
    return g(out, opacity=alpha)
