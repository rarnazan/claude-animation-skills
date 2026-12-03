# New scene, organ or character

```
Add <a kidney nephron / a white blood cell / a scene where X happens> to the code library.
Rules:
- Pure function of time: no state, no unseeded random (use motion.seeded or a fixed seed).
- Build from lib/svg.py primitives only: paths, circles, ellipses, groups, gradients and clip paths.
  No filters, no raster images, no external assets.
- Drive the motion from the physiology: write one function for the process (like organs.cycle for the
  heart) and make the shapes, labels and sound cues read it.
- Colours from lib/look.py, keeping the colour code in knowledge/visual-grammar.md.
- Front view for anatomy: the patient's right on the viewer's left.
- Register a new scene in scenes.SCENES and document its params in the function docstring.
Render a test frame with cairosvg at 540 px and look at it before using it in a manifest.
```
