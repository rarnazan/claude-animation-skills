---
name: health-editorial
description: Makes a 25-30 s vertical educational health animation in an editorial illustration style (flat organs and characters on warm paper, a cobalt and coral colour code, kinetic headlines with one highlighted word, mono footnotes and source chips), drawn entirely in Python + SVG and edited from a JSON manifest with FFmpeg. Every on-screen medical claim is checked against primary sources first. Ships three verified episodes (the heart's two pumps, why to scrub hands for 20 seconds, where a breath goes). Use when the user runs /health-editorial or asks for a health, anatomy, physiology or hygiene explainer animation, a medical illustration reel, or "an editorial-style health animation".
---

# /health-editorial

```
┌──────────────────────┐
│ [HEALTH, ILLUSTRATED]│  issue tag
│ Four valves keep it  │  kinetic headline, one ▆highlighted▆ word
│  moving ▆one▆ way    │
│     ╭──╮ ╭───╮       │
│   ▐ │RA│ │ LA│ ▌     │  flat organ, cutaway, physiology-driven motion
│     ╰──╯ ╰───╯       │
│   lub     dub        │  sound words on valve closures
│ lub: inflow valves…  │  mono footnote: the honest small print
│ [SOURCE · AHA]       │  source chip
└──────────────────────┘
```

Everything in the picture is drawn by code in `lib/`: no AI images, stock footage, raster reference
frames, photos or 3D assets. Sound is synthesised in `lib/audio.py`.

## Hard rules
1. **Facts first.** Follow `knowledge/medical/README.md`. Every on-screen line goes in a fact sheet
   with a verdict and at least two primary sources, checked on the web, never from memory. Show
   conflicts and ranges on screen. Label every convention (blue blood, sped-up clocks, the viewer's
   left being the patient's right). No diagnosis, treatment or advice beyond the source.
2. **Code only.** Shapes come from `lib/svg.py`. No filters, images or external assets. Each frame is
   a pure function of time; use seeded randomness only.
3. **References are for study.** Commit measurements and written observations, never someone else's
   frames, and never copy their characters, scripts or layouts.

## Pipeline
1. **Topic and facts**: `prompts/02-topic-and-facts.md` writes `knowledge/medical/<topic>.md`.
2. **Manifest**: `prompts/03-episode-manifest.md` writes `manifests/<topic>.json` using the six-beat
   structure in `knowledge/editing-patterns.md`.
3. **Stills**: `python3 render.py manifests/<topic>.json --stills`, then
   `python3 tools/tile.py out/sheet.png 3 out/<id>_s*.png`. Look at the sheet and fix collisions.
4. **Render**: `python3 render.py manifests/<topic>.json` (about 2 min per episode on 4 cores).
   `--preview` gives 540 px at 15 fps. `--only <scene>` re-renders one scene; the others come from
   the hash cache.
5. **QA**: `prompts/05-qa-review.md` (contact sheet, safe area, fact match, -14 LUFS, measurements).

## Needs
Python 3.9+ with `cairosvg`, `numpy` and `Pillow` (`pip install cairosvg numpy pillow`; cairosvg
needs the system cairo library), plus FFmpeg, and the OFL fonts Inter, Inter Display, JetBrains Mono
and Caladea installed system-wide (`fc-list | grep -E "Inter|JetBrains|Caladea"`).

## Library map
| Path | What it is |
|---|---|
| `lib/motion.py` | Curves (overshoot, travel, arrive, morph, leave), track/flow keys, wave, stagger, cel timing on twos, line boil, heartbeat pulse |
| `lib/svg.py` | SVG builder, smooth paths, arc-length resample, morph (A, circle, B), boil, blobs, draw-on, hatching, halftone, sticker outline |
| `lib/look.py` | Palette and colour code, paper texture, sunburst, grid, drifting shapes, wipes |
| `lib/typeset.py` | Measured type (PIL on the same font files), word-by-word kinetic headlines with marker highlight, mono tags |
| `lib/characters.py` | Rigged flat person (two-segment arms, blink, mouths, head turns), stylised hands, germ mascots |
| `lib/organs.py` | Heart (four chambers, four valves, cardiac cycle, blood flow), lungs (lobes, bronchial tree, diaphragm), alveoli, gas exchange, red cells, soap molecules and micelles |
| `lib/scenes.py` | 12 reusable shots: title, counter, heart_open, circuit, germs_on_hands, micelle, scrub, checklist, breathe, zoom_through, gas_exchange, end_card |
| `lib/audio.py` | Score and SFX (pop, tick, whoosh, swish, lub, dub, chime, bubble, thud), mixed on cue |
| `render.py` | Manifest to frames (parallel cairosvg), per-scene clips, xfade edit, cue sheet, two-pass loudness |
| `tools/analyze_refs.py` | Measures reference videos: cuts, shot lengths, holds, on-twos, beats/s, palette, flatness, edges |
| `knowledge/` | Reference analysis, visual grammar, animation mechanics, editing patterns, medical fact sheets |
| `prompts/` | Prompts for every stage |
| `manifests/` | The three shipped episodes |
| `examples/` | Compressed renders of the three episodes and a poster sheet |
