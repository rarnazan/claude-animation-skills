#!/usr/bin/env python3
"""Measure the visual grammar of reference videos with FFmpeg and numpy.

    python3 tools/analyze_refs.py OUT_DIR video1.mp4 [video2.mp4 ...]

For each video it writes OUT_DIR/<name>.json and OUT_DIR/<name>_sheet.jpg (12-frame
contact sheet), then OUT_DIR/SUMMARY.md with one row per video. Measurements:

- cuts:           hard cuts from a luma-histogram distance spike (seconds)
- shot_lengths:   seconds between cuts (ASL = average shot length)
- hold_ratio:     share of frames identical to the previous one (held poses)
- on_twos:        share of motion frames that sit in a 2-frame or 3-frame hold
                  pattern (cel animation "on twos/threes" instead of every frame)
- motion_energy:  mean absolute frame difference (0-255), plus its peak count per
                  second (how often a move lands: the edit's beat rate)
- palette:        8 dominant colours with their share of the frame
- flatness:       share of pixels within 18 RGB units of a palette colour
                  (flat-fill illustration scores high, photo/3D scores low)
- edge_density:   share of pixels on a strong luma edge (outlined line art scores high)
- luma/sat:       mean brightness and saturation, and their spread
The numbers describe a look; they never copy it. Nothing here keeps frames beyond the
contact sheet, which is for private study.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

AW = 192  # analysis width


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=width,height,r_frame_rate:format=duration', '-of', 'json', str(path)],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j['streams'][0]
    num, den = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(num) / float(den), float(j['format']['duration'])


def frames(path, w, h):
    ah = int(round(AW * h / w / 2)) * 2
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vf', f'scale={AW}:{ah}:flags=area',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True)
    a = np.frombuffer(p.stdout, np.uint8)
    return a.reshape(-1, ah, AW, 3)


def palette(sample, k=8):
    img = Image.fromarray(sample)
    q = img.quantize(colors=k, method=Image.Quantize.MEDIANCUT)
    pal = np.array(q.getpalette()[:k * 3]).reshape(-1, 3)
    counts = np.bincount(np.array(q).ravel(), minlength=k)[:len(pal)]
    order = np.argsort(-counts)
    tot = counts.sum()
    return [{'hex': '#%02x%02x%02x' % tuple(pal[i]), 'share': round(float(counts[i] / tot), 3)} for i in order if counts[i]]


def analyze(path, out_dir):
    path = Path(path)
    w, h, fps, dur = probe(path)
    F = frames(path, w, h).astype(np.int16)
    n = len(F)
    luma = (F[..., 0] * 0.299 + F[..., 1] * 0.587 + F[..., 2] * 0.114)
    diff = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2, 3))           # per frame transition
    # hard cuts: histogram distance spike well above local motion
    hists = np.stack([np.histogram(l, bins=32, range=(0, 255))[0] for l in luma]).astype(float)
    hists /= hists.sum(1, keepdims=True)
    hd = 0.5 * np.abs(np.diff(hists, axis=0)).sum(1)
    med = np.median(hd) + 1e-6
    cuts = [i + 1 for i in range(len(hd)) if hd[i] > max(0.25, 6 * med) and diff[i] > 12]
    merged = []
    for c in cuts:  # one cut per 6 frames at most
        if not merged or c - merged[-1] > 6:
            merged.append(c)
    bounds = [0] + merged + [n]
    shots = [round((b - a) / fps, 2) for a, b in zip(bounds, bounds[1:])]
    held = diff < 0.35
    hold_ratio = float(held.mean())
    # on twos/threes: motion frames followed by 1-2 held frames, repeated
    moving = ~held
    pattern = 0
    for i in range(len(moving) - 2):
        if moving[i] and held[i + 1] and (moving[i + 2] or (i + 3 < len(moving) and held[i + 2] and moving[i + 3])):
            pattern += 1
    on_twos = float(pattern / max(1, moving.sum()))
    # beat rate: local maxima of motion energy above its 75th percentile
    sm = np.convolve(diff, np.ones(3) / 3, mode='same')
    thr = np.percentile(sm, 75)
    peaks = [i for i in range(1, len(sm) - 1) if sm[i] > thr and sm[i] >= sm[i - 1] and sm[i] > sm[i + 1]]
    idx = np.linspace(0, n - 1, 16).astype(int)
    mosaic = np.concatenate([F[i] for i in idx], axis=1).astype(np.uint8)
    pal = palette(mosaic)
    pc = np.array([[int(p['hex'][j:j + 2], 16) for j in (1, 3, 5)] for p in pal])
    px = mosaic.reshape(-1, 3).astype(int)
    dmin = np.sqrt(((px[:, None, :] - pc[None]) ** 2).sum(-1)).min(1)
    flatness = float((dmin < 18).mean())
    gl = luma[idx]
    gx = np.abs(np.diff(gl, axis=2))[:, :-1, :]
    gy = np.abs(np.diff(gl, axis=1))[:, :, :-1]
    edge = float(((gx + gy) > 60).mean())
    mx = F[idx].max(-1).astype(float); mn = F[idx].min(-1).astype(float)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    res = {
        'file': path.name, 'width': w, 'height': h, 'fps': round(fps, 3), 'duration': round(dur, 2),
        'aspect': '9:16' if h > w else ('1:1' if h == w else '16:9'),
        'cuts_s': [round(c / fps, 2) for c in merged], 'shot_lengths_s': shots,
        'asl_s': round(float(np.mean(shots)), 2),
        'hold_ratio': round(hold_ratio, 3), 'on_twos': round(on_twos, 3),
        'motion_energy': round(float(diff.mean()), 2), 'motion_peak_per_s': round(len(peaks) / dur, 2),
        'palette': pal, 'flatness': round(flatness, 3), 'edge_density': round(edge, 3),
        'luma_mean': round(float(luma.mean()), 1), 'luma_sd': round(float(luma.std()), 1),
        'sat_mean': round(float(sat.mean()), 3),
        'energy_curve': [round(float(x), 1) for x in np.interp(np.linspace(0, len(diff) - 1, 40), np.arange(len(diff)), sm)],
    }
    stem = path.stem
    (out_dir / f'{stem}.json').write_text(json.dumps(res, indent=1))
    tw = 480 if w >= h else 270
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(path), '-vf',
                    f"fps={12 / dur:.5f},scale={tw}:-2,tile=4x3:padding=4:color=white", '-frames:v', '1',
                    '-q:v', '3', str(out_dir / f'{stem}_sheet.jpg')], check=True)
    return res


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    rows = [analyze(v, out) for v in sys.argv[2:]]
    lines = ['# Reference measurements', '',
             '| file | aspect | fps | ASL s | cuts | hold | on 2s/3s | energy | beats/s | flat | edges | luma | sat | palette |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        pal = ' '.join(p['hex'] for p in r['palette'][:5])
        lines.append(f"| {r['file']} | {r['aspect']} | {r['fps']:g} | {r['asl_s']} | {len(r['cuts_s'])} | {r['hold_ratio']} | "
                     f"{r['on_twos']} | {r['motion_energy']} | {r['motion_peak_per_s']} | {r['flatness']} | {r['edge_density']} | "
                     f"{r['luma_mean']} | {r['sat_mean']} | {pal} |")
    (out / 'SUMMARY.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
