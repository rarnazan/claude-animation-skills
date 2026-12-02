# QA review

```
Review out/<id>.mp4.
1. Make a contact sheet: ffmpeg -i out/<id>.mp4 -vf "fps=16/<duration>,scale=270:-2,tile=8x2" -frames:v 1 out/qa.jpg
   and look at it.
2. Check: every caption is in the safe area (y 220-1500) and collides with nothing; one caption at a
   time; the highlight sits on the right word; no blank frame longer than 0.3 s; the hero moment is at
   60-75 % of the runtime; the sign-off holds about 1 s after its last element lands.
3. Facts: every on-screen line appears in knowledge/medical/<topic>.md with a "Confirmed" verdict, and
   every disclosure footnote is on screen.
4. Sound: ffmpeg -i out/<id>.mp4 -af ebur128 -f null - reports I = -14 ± 1 LUFS.
5. Run tools/analyze_refs.py on the render and compare ASL, energy and flatness with
   knowledge/reference-analysis.md (target: ASL 4-6 s, energy 1.5-2.5, flatness above 0.6).
List the problems in order of how much a viewer would notice them, then fix them in the manifest or
the library and re-render with --only <scene>.
```
