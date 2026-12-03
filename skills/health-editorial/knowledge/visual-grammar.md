# Visual grammar: editorial health illustration

The look in one sentence: **a magazine spread that moves.** Flat shapes on paper, one clashing accent
pair, one ink, mono footnotes, and an issue tag in the corner.

## Ground
- Warm paper `#f4efe4` for explaining. A saturated field (cobalt, mint, coral) for the cover and the
  sign-off of an episode. Every episode has its own field colour: heart cobalt, hands mint, lungs coral.
- Texture is drawn as vector specks and fibres (`look.paper`), plus FFmpeg grain at the end
  (`noise=alls=4:allf=t`). The cel-boil and collage references both put grain over the whole frame
  to give it a hand-made feel.
- A grid at 5 % opacity under diagrams (`look.grid`). It comes from the Bauhaus reference and tells
  the viewer they are looking at a diagram, not a scene.

## Colour
| Role | Hex | Rule |
|---|---|---|
| Ink | `#1d1b2f` | All type and features. Never pure black. |
| Cobalt | `#2b3fd6` | Oxygen-poor blood. Cover field for the heart. |
| Crimson | `#c8283c` | Oxygen-rich blood. |
| Coral | `#ef5b43` | Organ flesh (heart). Cover field for the lungs. |
| Mint / Lime | `#37d39b` / `#b6e04a` | Germs. Cover field for the hands episode. |
| Sky | `#9fd0f5` | Soap, water, CO₂ atoms. |
| Blush | `#f4b4a6` | Lungs, alveoli, the body's own tissue. |
| Sun | `#f6c344` | The marker highlight under one key word. |

Colour is a teaching code. A colour keeps its meaning across every episode, and when the code is a
convention rather than the truth (blue blood) the film says so on screen.

## Shapes
- Organs are simplified but anatomically ordered. The front view puts the patient's right on the
  viewer's left, and a footnote says so the first time.
- Each organ is flat-filled, with one white highlight stroke and hatching on its shadow side only. The
  hatching is the editorial cue (from the drawing-lesson reference): it says "illustration", not
  "icon".
- Cutaways open chambers as paper-coloured windows with the content inside. This is the collage
  reference's "open the head" move, done with flat shapes.
- No outlines on people or organs. Ink lines are kept for features, leader lines and diagrams.

## Characters
- The head is about a third of the height. Faces are dot eyes, a brow line, a blush oval and a one-line
  mouth (smile, open, o, flat).
- Limbs are tubes with round caps. Arms have two segments with a shared elbow and never mirror each
  other.
- Cast across skin tones (`look.SKIN`) and hair styles. The person is a viewer stand-in, never a
  patient being diagnosed.
- Germs are cheeky mascots (blob body, pili, a face), never frightening. A health film that scares
  people teaches less.

## Type
| Use | Face | Size at 1080 wide |
|---|---|---|
| Cover headline | Inter Display ExtraBold | 96-110 |
| Scene headline | Inter Display ExtraBold | 64-80, at most two lines |
| Big number | Inter Display Black | 150-210 |
| Labels, sources, footnotes | JetBrains Mono | 24-32 |
| Sound words (lub, dub) | Caladea Bold Italic | 72 |

- One key word per headline gets a marker bar (sun yellow, or white/plum on coloured fields).
- Caladea has no subscript glyphs. Never set O₂ or CO₂ in it.
- Footnotes are the honest small print: units, conventions, ranges and "clock sped up".

## Layout (9:16 reel)
- Safe area y 220-1500, x 100-980. Issue tag at y 300, headline at y 400-460, the subject in the middle
  (y 600-1300), footnote at y 1400-1480, source chip at y 1460-1530.
- One subject per frame. Supporting shapes (confetti rings, plus signs, pills) sit at 15-35 % of the
  subject's size and drift slowly.
