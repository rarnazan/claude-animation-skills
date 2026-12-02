# Editing patterns

## Episode structure (25-30 s, six scenes)
| # | Beat | Length | Purpose | Reference pattern |
|---|---|---|---|---|
| 1 | Cover | 3.4 s | A question or a claim, with the hero organ alive | Variety and flat-vector hooks: something moves in the first 0.5 s |
| 2 | The number or the problem | 4.4-4.8 s | A counter that lands, or a character noticing something | Sticker explainer "70 / 118" |
| 3 | Inside | 6-6.6 s | Open it up: cutaway, molecule, airway tree | Collage "open the head" |
| 4 | The mechanism | 6-7.2 s | The process running, with two captions in sequence | Sticker explainer: one shot carries several information points |
| 5 | The rule or the detail | 5-6.8 s | Valves, steps, exchange | Bauhaus beats: one item per beat |
| 6 | Sign-off | 4.2-4.4 s | A short summary line on the cover colour, plus sources | Every reference ends on a composed frame held about 1 s |

The hero moment sits at 60-75 % of the runtime (scene 4 or 5), as the mg-styles brief asks.

## Shot lengths
- Measured editorial references cut every 1.4-3.3 s. A health film carries more reading, so scenes run
  4-7 s and cut **inside** the scene with caption changes about every 3 s (`captions[].out`).
- Never more than one caption on screen at a time. The next one enters 0.2 s after the last one leaves.

## Transitions (FFmpeg `xfade`, set per scene in the manifest)
| Use | xfade | Length |
|---|---|---|
| Cover to content (field colour to paper) | `wipeup` | 0.35 s + whoosh |
| Same topic, next idea | `fade` | 0.25-0.3 s |
| Change of scale or place | `slideleft` | 0.4 s + whoosh |
| Into the sign-off | `circleclose` | 0.45 s + whoosh |
| Zoom-through | `cut` | one frame, on the zoom's peak speed |

The zoom-through cut: the alveoli cluster scales past the camera on the `MORPH` curve, and the cut
lands while it is still moving, so the next shot inherits the motion.

## Sound
- Every visual hit has a sound within 0-2 frames: word pops and counter ticks that slow down as the
  count eases, chimes when a number lands, whooshes on wipes, bubbles on soap.
- Heart scenes generate lub/dub cues from the same `cycle()` as the picture (the manifest's
  `heartbeat` key), so the sound can't drift from the valves.
- The score is a soft triangle pad with a pluck on each beat (92 bpm heart, 104 hands, 80 lungs),
  compressed and loudness-normalised in two passes to -14 LUFS.

## Manifest as edit decision list
The manifest holds the order, durations, transitions, captions, footnotes, sources and every sound cue
in scene-local time. `render.py` shifts the cues onto the edited timeline (with each xfade overlap
taken off) and writes `out/work/<id>/timeline.json`, so the edit can be audited. Change a duration and
both the picture and the sound move together.
