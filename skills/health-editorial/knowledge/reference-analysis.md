# Reference analysis

## What was analysed

No videos were in the upload folder when this library was built, so the corpus is the 21 reference
films already in the workspace. All of them were made with code, which makes their mechanics easy to
measure and to rebuild from scratch:

| Group | Files | Why it is relevant to editorial health animation |
|---|---|---|
| `mg-styles-15/videos/` | 15 films, 10 s each: flat vector, line art, isometric, 3D, cel boil, collage, liquid, morph, Bauhaus, synthwave, aurora glass, variety captions (9:16), sticker explainer, pixel, HUD | Flat vector, cel boil, collage, morph, Bauhaus and the sticker explainer are the editorial illustration styles. The others set the outer bounds of the measurements. |
| `rossark-motion-skill/demo/` | chef, garden, orbit, reveal | Calm "living illustration" idle motion for characters |
| `anidoodle/assets/` | lesson (94 s, 9:16), mechanical-lepidoptera (47 s) | Step-by-step drawing lessons, hatching that builds up over time |

To analyse new uploads, run the same tool on them:

```bash
python3 tools/analyze_refs.py knowledge/references/<batch> /mnt/user-data/uploads/*.mp4
```

It writes one JSON file per video, a 12-frame contact sheet and `SUMMARY.md`. Keep the contact sheets
private: they are someone else's frames. Only the numbers and the written observations go in the repo.

## Method

`tools/analyze_refs.py` decodes every frame at 192 px wide with FFmpeg and measures it with numpy:

- **Hard cuts**: a luma-histogram distance spike (more than 6 times the median and at least 0.25)
  plus a mean pixel change above 12. Soft dissolves and wipes are not counted as cuts. Shot lengths
  are the gaps between cuts.
- **Hold ratio**: the share of frames identical to the one before (held poses).
- **On twos/threes**: how often a moving frame is followed by one or two held frames and then movement
  again. This is the signature of cel timing.
- **Motion energy and beats per second**: the mean absolute frame difference, and the peaks of its
  smoothed curve per second. Peaks are the moments where a move lands.
- **Palette, flatness, edge density, brightness, saturation**: from 16 frames sampled evenly through
  the film.

Known limits, found by running the tool on this library's own renders:
1. xfade transitions are soft, so they don't register as cuts. Shot counts for films that dissolve
   come out low.
2. Film grain changes every frame, so a grained film reports a hold ratio of 0. Measure holds before
   the grain pass.

## Measurements

Full table: `references/SUMMARY.md`. Per-film JSON (cuts, shot lengths, palette, energy curve):
`references/*.json`.

| Film | ASL s | Hold | On 2s/3s | Beats/s | Flat | Edges | Reading |
|---|---|---|---|---|---|---|---|
| 01 flat vector | 2.0 | 0.07 | 0.03 | 1.5 | 0.63 | 0.04 | Fast cuts, every frame animated, saturated flat fills |
| 05 cel boil | 1.43 | 0.27 | **0.33** | 1.6 | 0.71 | 0.10 | A third of the motion is on twos, ink lines, paper ground |
| 06 collage | 3.33 | **0.60** | **0.99** | **3.7** | 0.50 | 0.12 | Stop-motion: nearly every move is on twos or threes, many small hits |
| 08 morph | 1.67 | 0.00 | 0.00 | 1.0 | 0.74 | 0.01 | Smooth, no outlines, one shape on screen at a time |
| 09 Bauhaus | 2.5 | 0.37 | 0.03 | 1.4 | 0.76 | 0.05 | Moves land on beats, then hold still |
| 18 variety (9:16) | **1.25** | 0.00 | 0.00 | 2.0 | 0.18 | 0.08 | The fastest edit: shots as short as 0.23 s |
| 19 sticker explainer | 5.0 | 0.03 | 0.01 | 0.9 | 0.82 | 0.10 | One long camera move across a canvas |
| rossark reveal / chef / garden | 9-10 | 0.7-0.8 | 0.0 | 1.8-2.0 | 0.6-0.8 | 0.07 | One shot, a calm idle loop, very low energy (0.2-0.4) |
| anidoodle lesson | 94.5 | 0.996 | 0.0 | 1.8 | 0.91 | 0.08 | One drawing builds up stroke by stroke |

Measured on this library's renders: ep01 ASL 4.9 s over 6 scenes, motion energy 2.0, flatness 0.67,
saturation 0.33. That puts the episodes between the sticker explainer (long camera moves) and flat
vector (fast pops), which is the target for a teaching film: slow enough to read, never static.

## Observations by style (from the contact sheets)

- **Flat vector (01)**: two colours that clash (cobalt vs coral) on large flat fields. Geometric
  people with round heads, dot eyes and glasses. City and desk scenes are built from rectangles.
  Panels split the frame 2x2 for a list of benefits. A wordmark resolves at the end.
- **Cel boil (05)**: a cream paper ground, a warm sun disc behind the subject, red/yellow/ink only.
  The mascot has tiny arms. A spin is shown with smear lines. Smoke curls and a scene number are
  written in the corner like a production sheet.
- **Collage (06)**: torn paper edges, halftone photos, tape, a big red disc behind the head. The head
  opens like a lid to show the "inside", and type is set on a slanted black band. Nothing has to be
  photographic to borrow the grammar: cut-out shapes, white die-cut outlines and a slanted band.
- **Morph (08)**: one icon per beat on a field that changes colour. Each icon becomes the next (cup to
  sun to horizon to bird to plane to pin to heart). A progress row of dots sits at the bottom right and
  a chapter label at the bottom left.
- **Bauhaus (09)**: a strict grid and primary colours. Shapes land on the grid one beat at a time,
  then break into a tiled pattern.
- **Sticker explainer (19)**: a cool grey-white board, objects with thick white outlines, mono labels
  joined by leader lines, a periodic table that fills in, a big number over a total ("70 / 118"), a
  zoom-out to a phone that holds the whole board.
- **Living illustration (rossark)**: a ghost silhouette first, then the character appears, and after
  that only small breathing, blinking and one action.
- **Drawing lesson (anidoodle)**: construction circles in blue first, then the ink outline, then
  hatching built up in layers, with a caption band for each step.
