"""Synthesised sound: a soft score plus SFX on the manifest's cues. numpy only, no samples.

The references hit picture on audio onsets (01-flat-vector, 09-bauhaus "beat-driven"): every pop,
wipe and landing has a sound within 0-2 frames of its picture cue. Mix: score -20 dBFS-ish bed,
SFX on top, master peak-normalised to -1 dBFS. Loudness is finished with ffmpeg loudnorm at mux.
"""
import math
import wave

import numpy as np

SR = 48000


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def tone(freq, dur, a=0.005, r=0.2, kind='sine', sweep=0.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq * (1 + sweep * t / max(dur, 1e-3))
    ph = 2 * np.pi * np.cumsum(f) / SR
    if kind == 'sine':
        w = np.sin(ph)
    elif kind == 'tri':
        w = 2 / np.pi * np.arcsin(np.sin(ph))
    else:
        w = np.sign(np.sin(ph)) * 0.5
    return w * env(n, a, r)


def noise(dur, seed=0, lp=0.15):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(int(dur * SR))
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):  # one-pole low-pass
        acc += lp * (x[i] - acc)
        y[i] = acc
    return y / (np.abs(y).max() + 1e-9)


def add(*layers):
    """sum sound layers of different lengths: (gain, array) pairs"""
    n = max(len(a) for _, a in layers)
    out = np.zeros(n)
    for k, a in layers:
        out[:len(a)] += k * a
    return out


SFX = {
    'pop': lambda: tone(880, 0.12, 0.002, 0.05, 'sine', sweep=-0.45) * 0.6,
    'pop_lo': lambda: tone(520, 0.14, 0.002, 0.06, 'sine', sweep=-0.4) * 0.6,
    'tick': lambda: tone(2400, 0.03, 0.001, 0.008, 'sine') * 0.35,
    'whoosh': lambda: noise(0.45, 3, 0.08) * np.sin(np.linspace(0, np.pi, int(0.45 * SR))) ** 2 * 0.5,
    'lub': lambda: add((0.9, tone(58, 0.16, 0.004, 0.07)), (0.45, tone(90, 0.12, 0.003, 0.05))),
    'dub': lambda: add((0.75, tone(74, 0.12, 0.003, 0.05)), (0.38, tone(120, 0.1, 0.002, 0.04))),
    'chime': lambda: add((0.35, tone(1318.5, 0.9, 0.003, 0.35)), (0.18, tone(1975.5, 0.7, 0.003, 0.25))),
    'bubble': lambda: _bubbles(),
    'thud': lambda: tone(110, 0.25, 0.002, 0.09, sweep=-0.5) * 0.8,
    'swish': lambda: noise(0.25, 7, 0.3) * np.sin(np.linspace(0, np.pi, int(0.25 * SR))) * 0.35,
}


def _bubbles():
    out = np.zeros(int(0.35 * SR))
    for k in range(4):
        b = tone(600 + 260 * k, 0.07, 0.002, 0.03, sweep=0.8) * 0.3
        s = int(k * 0.07 * SR)
        out[s:s + len(b)] += b[:len(out) - s]
    return out


def score(dur, bpm=96, key=0, mood='bright'):
    """a soft pulse bed: a four-chord loop of triangle pads with a felt-piano pluck on the beat"""
    n = int(dur * SR)
    out = np.zeros(n)
    base = 220 * 2 ** (key / 12)
    prog = [[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]] if mood == 'bright' else [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -2, 2]]
    beat = 60 / bpm
    bar = beat * 4
    t = 0.0
    i = 0
    while t < dur:
        chord = prog[i % 4]
        seglen = min(bar, dur - t)
        s = int(t * SR)
        for semi in chord:
            fr = base * 2 ** (semi / 12)
            pad = tone(fr, seglen + 0.4, 0.4, 2.0, 'tri') * 0.05
            e = min(len(pad), n - s)
            out[s:s + e] += pad[:e]
        for b in range(4):
            bt = t + b * beat
            if bt >= dur:
                break
            fr = base * 2 ** (chord[b % 3] / 12) * 2
            pl = tone(fr, 0.6, 0.003, 0.18, 'sine') * (0.06 if b % 2 == 0 else 0.04)
            s2 = int(bt * SR)
            e = min(len(pl), n - s2)
            out[s2:s2 + e] += pl[:e]
        t += bar
        i += 1
    fade = int(min(1.0, dur / 4) * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out


def mix(dur, cues, music=None, path='mix.wav'):
    """cues: [(time_s, sfx_name, gain)]; music: dict for score()"""
    n = int(dur * SR)
    out = np.zeros(n)
    if music is not None:
        out += score(dur, **music)
    for at, name, gain in cues:
        s = SFX[name]()
        i = int(at * SR)
        if i >= n:
            continue
        e = min(len(s), n - i)
        out[i:i + e] += s[:e] * gain
    peak = np.abs(out).max() or 1
    out = out / peak * 10 ** (-1 / 20)
    pcm = (np.stack([out, out], 1) * 32767).astype(np.int16)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path
