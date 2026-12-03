#!/usr/bin/env python3
"""Manifest-driven render and edit.

    python3 render.py manifests/heart.json            # full 1080x1920, 30 fps
    python3 render.py manifests/heart.json --preview  # 540x960, 15 fps, for quick looks
    python3 render.py manifests/heart.json --stills   # one PNG per scene at its midpoint, no video
    python3 render.py manifests/heart.json --only s3  # re-render one scene (others come from cache)

The manifest is the edit decision list: scene order, durations, the transition into the next scene,
and every sound cue in scene-local time. Each scene renders to its own clip (cached by a hash of its
manifest entry plus the library source), FFmpeg joins the clips with xfade, the cue sheet is shifted
onto the edited timeline, and the synthesised mix is muxed at -14 LUFS.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'lib'))

import audio  # noqa: E402


def lib_hash():
    h = hashlib.sha1()
    for p in sorted((HERE / 'lib').glob('*.py')):
        if p.name == 'audio.py':
            continue
        h.update(p.read_bytes())
    return h.hexdigest()[:10]


def _frame(job):
    sys.path.insert(0, str(HERE / 'lib'))
    import cairosvg
    from scenes import frame_svg
    kind, t, dur, params, seed, out, width = job
    svg = frame_svg(kind, t, dur, params, seed)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(out), output_width=width)
    return out


def run(cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def render_scene(sc, fps, width, work, pool, seed):
    key = hashlib.sha1((json.dumps(sc, sort_keys=True) + lib_hash() + f'{fps}{width}').encode()).hexdigest()[:12]
    clip = work / f'{sc["id"]}.mp4'
    stamp = work / f'{sc["id"]}.hash'
    if clip.exists() and stamp.exists() and stamp.read_text() == key:
        print(f'  {sc["id"]}: cached')
        return clip
    fdir = work / sc['id']
    shutil.rmtree(fdir, ignore_errors=True)
    fdir.mkdir(parents=True)
    n = int(round(sc['dur'] * fps))
    jobs = [(sc['kind'], i / fps, sc['dur'], sc.get('params', {}), seed + i // 3, fdir / f'{i:05d}.png', width) for i in range(n)]
    list(pool.map(_frame, jobs, chunksize=4))
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', fps, '-i', fdir / '%05d.png', '-c:v', 'libx264', '-preset', 'medium',
         '-crf', 16, '-pix_fmt', 'yuv420p', clip])
    shutil.rmtree(fdir)
    stamp.write_text(key)
    print(f'  {sc["id"]}: {n} frames')
    return clip


def edit(clips, scenes, fps, out, post):
    """xfade chain from the manifest; returns scene start times on the edited timeline"""
    starts, t = [], 0.0
    for i, sc in enumerate(scenes):
        starts.append(t)
        if i < len(scenes) - 1:
            tr = sc.get('transition', {'type': 'cut'})
            t += sc['dur'] - (1 / fps if tr['type'] == 'cut' else tr.get('dur', 0.3))
    total = starts[-1] + scenes[-1]['dur']
    inputs, chain, last = [], [], '[0:v]'
    for c in clips:
        inputs += ['-i', c]
    for i in range(1, len(clips)):
        tr = scenes[i - 1].get('transition', {'type': 'cut'})
        kind = 'fade' if tr['type'] == 'cut' else tr['type']
        d = 1 / fps if tr['type'] == 'cut' else tr.get('dur', 0.3)
        lab = f'[v{i}]'
        chain.append(f'{last}[{i}:v]xfade=transition={kind}:duration={d:.4f}:offset={starts[i]:.4f}{lab}')
        last = lab
    g = post.get('grain', 4)
    chain.append(f'{last}noise=alls={g}:allf=t,vignette=angle=0.35,format=yuv420p[vout]')
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(chain), '-map', '[vout]', '-r', fps,
         '-c:v', 'libx264', '-preset', 'medium', '-crf', 17, '-pix_fmt', 'yuv420p', out])
    return starts, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('manifest')
    ap.add_argument('--preview', action='store_true')
    ap.add_argument('--stills', action='store_true')
    ap.add_argument('--only')
    a = ap.parse_args()
    m = json.loads(Path(a.manifest).read_text())
    fps = 15 if a.preview else m.get('fps', 30)
    width = 540 if a.preview else m.get('width', 1080)
    outdir = HERE / 'out'
    work = outdir / 'work' / (m['id'] + ('_preview' if a.preview else ''))
    work.mkdir(parents=True, exist_ok=True)
    scenes = m['scenes']
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        if a.stills:
            jobs = [(sc['kind'], sc['dur'] * sc.get('still_at', 0.6), sc['dur'], sc.get('params', {}), 1,
                     outdir / f'{m["id"]}_{sc["id"]}.png', 540) for sc in scenes]
            for p in pool.map(_frame, jobs):
                print(p)
            return
        print(f'{m["id"]}: rendering {len(scenes)} scenes at {width}px, {fps} fps')
        if a.only:
            (work / f'{a.only}.hash').unlink(missing_ok=True)
        clips = [render_scene(sc, fps, width, work, pool, 100 * k) for k, sc in enumerate(scenes)]
    picture = work / 'picture.mp4'
    starts, total = edit(clips, scenes, fps, picture, m.get('post', {}))
    cues = []
    for st, sc in zip(starts, scenes):
        for at, name, *gain in sc.get('sfx', []):
            cues.append((st + at, name, gain[0] if gain else 1.0))
        hb = sc.get('heartbeat')  # {"bpm": 70, "from": 0.0, "gain": 0.8}: lub at phase 0.15, dub at 0.45
        if hb:
            T = 60 / hb['bpm']
            k = 0
            while k * T < sc['dur']:
                for ph, name in ((0.15, 'lub'), (0.45, 'dub')):
                    at = (k + ph) * T
                    if hb.get('from', 0) <= at < sc['dur']:
                        cues.append((st + at, name, hb.get('gain', 0.8)))
                k += 1
        tr = sc.get('transition', {'type': 'cut'})
        if tr.get('sfx'):
            cues.append((st + sc['dur'] - tr.get('dur', 0.3) * 0.7, tr['sfx'], 0.8))
    mixwav = audio.mix(total, cues, m.get('music'), work / 'mix.wav')
    final = outdir / f'{m["id"]}{"_preview" if a.preview else ""}.mp4'
    comp = 'acompressor=threshold=-20dB:ratio=3:attack=4:release=90:makeup=3'
    meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', mixwav, '-af', comp + ',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
                           '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
    ln = comp + (f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run(['ffmpeg', '-v', 'error', '-y', '-i', picture, '-i', mixwav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
         '-af', ln, '-c:a', 'aac', '-b:a', '192k', '-ar', 48000, '-shortest', final])
    (work / 'timeline.json').write_text(json.dumps({'total': total, 'scenes': [{'id': s['id'], 'start': round(st, 3), 'dur': s['dur']}
                                                     for s, st in zip(scenes, starts)], 'cues': cues}, indent=1))
    print(f'wrote {final} ({total:.2f} s)')


if __name__ == '__main__':
    main()
