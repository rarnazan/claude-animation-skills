# Analyse reference videos

```
Run tools/analyze_refs.py on <path/to/videos/*.mp4>, writing to knowledge/references/<batch>/.
Then open each contact sheet and describe, per video:
1. Visual grammar: ground, palette roles, how shapes are built, outline policy, character proportions,
   type faces and sizes, layout and the editorial furniture (tags, numbers, footnotes).
2. Animation mechanics: curves (overshoot or none), stagger in frames, cel cadence (use the on_twos
   number), idle motion, morphs, draw-ons.
3. Editing patterns: shot lengths (from the JSON), transition types, where the hero moment falls,
   how sound hits picture.
Add rows to knowledge/reference-analysis.md and update the visual-grammar, animation-mechanics and
editing-patterns files only where a new finding changes a rule. Record numbers and observations only:
never commit the reference frames or contact sheets, and never copy a reference's characters, scripts
or layouts.
```
