# Animation mechanics

Every frame is a pure function of time (`scene(t, dur, params)`). There is no state between frames,
so any frame renders alone and in parallel, and a re-render is identical to the first.

## Curves (`lib/motion.py`)
| Name | Bezier | Use | From |
|---|---|---|---|
| `OVERSHOOT` | 0.34, 1.56, 0.64, 1 | Words, stickers, tags, icons landing | flat vector notes; 3-part enter: anticipate, burst, settle |
| `TRAVEL` | 0.77, 0, 0.175, 1 | Crossing the frame, camera push, blood surges | rossark method |
| `ARRIVE` | 0.23, 1, 0.32, 1 | Opens, reveals, counters | rossark method |
| `MORPH` | 0.7, 0, 0.3, 1 | Shape morphs and zoom-throughs: fastest in the middle | morph notes |
| `LEAVE` | ease-in | Exits, which are quicker than entrances | rossark method |

Bauhaus diagrams use no overshoot: a mechanical move is the point there.

## Timing numbers
- **Stagger** 0.07-0.13 s between items (2-4 frames at 30 fps). Kinetic headlines use 0.07 s per word.
- **Entrance** 0.4-0.6 s, **exit** 0.25 s.
- **One main action at a time**; everything else idles (breathing 1-4 px over 3-4 s, a blink every
  ~3 s lasting 0.12 s).
- **Living hold**: the camera pushes in 3-5 % over every shot (`scenes.camera`), so no frame is dead.
- **Cel cadence**: the hand scrub runs on twos (`on_ns(t, fps, 2)`). The collage reference has 99 %
  of its motion on twos/threes and the cel-boil film 33 %. Use twos for hand-made actions and keep
  diagrams on ones.
- **Line boil**: a jitter seed that changes every 3 frames and cycles 4 drawings (`boil_seed`,
  `svg.boil`). Used on the soap suds.

## Physiology is the animation
The motion is computed from the physiology, so it can't drift from the facts:
- **Heartbeat** (`organs.cycle`, 70 bpm): atria contract in phase 0-0.15, ventricles in 0.15-0.45,
  the AV valves shut at 0.15 (lub) and the outflow valves at 0.45 (dub). The valve leaflets, the
  chamber squeeze, the blood surge (`flow_pos`) and the lub/dub sound cues all read this one function.
- **Breath** (period 4 s): the diaphragm drops and flattens and the lungs widen 6 % and lengthen 8 %.
  The arrow and tag flip with the sign of the breath.
- **Gas exchange**: red cells change colour from blue to crimson along the capillary as they pass the
  air sac. O₂ moves down into the blood and CO₂ moves up out of it.
- **Counters** ease out (`ARRIVE`) and land with a 6 % overshoot pulse.

## Morph (`svg.morph`, `svg.morph_via`)
1. Resample both outlines to the same number of points by arc length.
2. Rotate the second outline's start vertex to the best match, which avoids knots.
3. For complex pairs go A, then a circle, then B (8-12 frames for each half), as the morph reference
   does.

## Draw-on
`svg.partial(points, p)` draws the first fraction p of a polyline by arc length. The bronchial tree
grows outward depth by depth (`organs.bronchi`), and check marks draw on after each list row lands.
