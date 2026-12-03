# Episode manifest

```
Using knowledge/medical/<topic>.md, write manifests/<topic>.json following knowledge/editing-patterns.md:
six scenes: cover (3.4 s), number or problem (4.4-4.8 s), inside (6-6.6 s), mechanism (6-7.2 s),
rule or detail (5-6.8 s), sign-off with sources (4.2-4.4 s). Use existing scene kinds from
lib/scenes.py (SCENES) and pick the cover field colour from knowledge/visual-grammar.md.
- Headlines: at most two lines at 64-80 px, one highlighted word, one caption on screen at a time,
  changing about every 3 s (use "out").
- Footnotes: the disclosures from the fact sheet.
- Sound: a cue for every visual hit (pops on stagger times, ticks on counters, whoosh on wipes),
  "heartbeat" for any beating heart.
- Transitions from the table in editing-patterns.md.
Then run: python3 render.py manifests/<topic>.json --stills and python3 tools/tile.py out/sheet.png 3
out/<id>_s*.png, look at the sheet, fix any collisions with the safe area (y 220-1500), then render.
```
