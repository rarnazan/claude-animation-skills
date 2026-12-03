"""Motion primitives. Every function is a pure function of time, so any frame renders alone.

Curves come from the reference measurements (knowledge/animation-mechanics.md):
- OVERSHOOT  cubic-bezier(0.34, 1.56, 0.64, 1)  flat-vector pops, stickers, labels landing
- TRAVEL     cubic-bezier(0.77, 0, 0.175, 1)    a thing crossing the frame, camera pushes
- ARRIVE     cubic-bezier(0.23, 1, 0.32, 1)     opens, reveals, draw-ons
- MORPH      cubic-bezier(0.7, 0, 0.3, 1)       shape morphs: fastest in the middle
- LEAVE      ease-in (0.55, 0, 1, 0.45)         exits are quicker than entrances
"""
import math
import random


def bezier(x1, y1, x2, y2):
    """CSS cubic-bezier as a function of progress 0..1 (Newton + bisection on x)."""
    def bx(t):
        return 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t ** 2 * x2 + t ** 3

    def by(t):
        return 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t ** 2 * y2 + t ** 3

    def f(p):
        if p <= 0:
            return 0.0
        if p >= 1:
            return 1.0
        lo, hi, t = 0.0, 1.0, p
        for _ in range(24):
            x = bx(t)
            if abs(x - p) < 1e-5:
                break
            if x < p:
                lo = t
            else:
                hi = t
            t = (lo + hi) / 2
        return by(t)
    return f


OVERSHOOT = bezier(0.34, 1.56, 0.64, 1)
TRAVEL = bezier(0.77, 0, 0.175, 1)
ARRIVE = bezier(0.23, 1, 0.32, 1)
MORPH = bezier(0.7, 0, 0.3, 1)
LEAVE = bezier(0.55, 0, 1, 0.45)
LINEAR = lambda p: max(0.0, min(1.0, p))  # noqa: E731
EASES = {'overshoot': OVERSHOOT, 'travel': TRAVEL, 'arrive': ARRIVE, 'morph': MORPH, 'leave': LEAVE, 'linear': LINEAR}


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, p):
    return a + (b - a) * p


def seg(t, start, dur):
    """progress 0..1 of one beat that starts at `start` and lasts `dur` seconds"""
    return clamp((t - start) / dur) if dur > 0 else float(t >= start)


def tween(t, start, dur, a, b, ease='arrive'):
    return lerp(a, b, EASES[ease](seg(t, start, dur)))


def track(t, keys, ease='travel'):
    """keys: [(time, value), ...]; eases into and out of every key (a move that stops)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, EASES[ease](seg(t, t0, t1 - t0)))
    return keys[-1][1]


def flow(t, keys):
    """passes through the keys without stopping (Catmull-Rom, clamped so it never overshoots)"""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        t0, v1 = keys[i]
        t1, v2 = keys[i + 1]
        if t0 <= t <= t1:
            v0 = keys[i - 1][1] if i > 0 else v1
            v3 = keys[i + 2][1] if i + 2 < len(keys) else v2
            u = (t - t0) / (t1 - t0)
            u2, u3 = u * u, u * u * u
            v = 0.5 * ((2 * v1) + (-v0 + v2) * u + (2 * v0 - 5 * v1 + 4 * v2 - v3) * u2 + (-v0 + 3 * v1 - 3 * v2 + v3) * u3)
            return clamp(v, min(v1, v2), max(v1, v2))
    return keys[-1][1]


def wave(t, period, phase=0.0):
    """-1..1 sine for breathing and sway"""
    return math.sin(2 * math.pi * (t / period + phase))


def loop(t, period, phase=0.0):
    """0..1 sawtooth for drift and falling things"""
    return (t / period + phase) % 1.0


def bell(p):
    """0 -> 1 -> 0 over p in 0..1 (fade in and out)"""
    p = clamp(p)
    return math.sin(math.pi * p) ** 2


def seeded(i, salt=0):
    """stable per-item random in 0..1"""
    return random.Random(i * 7919 + salt * 104729).random()


def stagger(t, start, i, step=0.1, dur=0.5, ease='overshoot'):
    """the i-th item of a cascade (reference: 2-4 frames apart at 30 fps -> 0.07-0.13 s)"""
    return EASES[ease](seg(t, start + i * step, dur))


def on_ns(t, fps, n=2):
    """posterize time to animate on twos/threes (cel feel). Measured: 05-cel-boil 33 % of motion frames,
    06-collage 99 % (stop-motion)."""
    frame = int(round(t * fps))
    return (frame - frame % n) / fps


def boil_seed(t, fps, every=3, salt=0):
    """an integer that changes every `every` frames: feed it to jitter for line boil (3-4 drawings looped)."""
    return int(round(t * fps)) // every % 4 + salt * 17


def jitter(seed, amp):
    r = random.Random(seed)
    return (r.uniform(-amp, amp), r.uniform(-amp, amp))


def squash(p_speed, amount=0.12):
    """volume-keeping squash & stretch from a normalised speed 0..1: returns (sx, sy)"""
    sy = 1 + amount * p_speed
    return (1 / sy ** 0.6, sy)


def pulse(t, period, duty=0.35):
    """a heartbeat-like 0..1 pulse: fast rise, slower fall, rest for the remainder"""
    u = loop(t, period)
    if u > duty:
        return 0.0
    v = u / duty
    return math.sin(math.pi * v) ** 0.6 * (1 - v) ** 0.3
