"""Editorial typography: measured layout and word-by-word kinetic captions.

cairo's toy font API knows only normal/bold, so a heavy weight is selected by its family name
("Inter Display Black"). Widths are measured with PIL on the same font files, so spacing is exact.
Fonts (all OFL): Inter Display for headlines, Inter for body, JetBrains Mono for labels and sources,
Caladea italic for the editorial pull-quote.
"""
import functools
import subprocess

from PIL import ImageFont

from look import INK, SUN
from motion import EASES, clamp, seg
from svg import f, g, rect, text

FACES = {
    'display': ('Inter Display Black', 'Inter Display:black'),
    'headline': ('Inter Display ExtraBold', 'Inter Display:extrabold'),
    'body': ('Inter', 'Inter:medium'),
    'bodybold': ('Inter', 'Inter:bold'),
    'mono': ('JetBrains Mono', 'JetBrains Mono:medium'),
    'serif': ('Caladea', 'Caladea:bold:italic'),
}


@functools.lru_cache(None)
def _font(face, size):
    pattern = FACES[face][1]
    path = subprocess.run(['fc-match', pattern, '-f', '%{file}'], capture_output=True, text=True).stdout.strip()
    return ImageFont.truetype(path, int(size))


def width(s, size, face='headline'):
    return _font(face, 100).getlength(s) * size / 100


def _attr(face):
    fam = FACES[face][0]
    weight = 700 if face in ('bodybold',) else 400
    style = 'italic' if face == 'serif' else None
    if face == 'serif':
        weight = 700
    return fam, weight, style


def wrap(s, size, max_w, face='headline'):
    words, lines, cur = s.split(), [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if cur and width(trial, size, face) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def static(x, y, s, size, face='body', fill=INK, anchor='middle', opacity=None, ls=0):
    fam, weight, style = _attr(face)
    return text(x, y, s, size=size, fill=fill, family=fam, weight=weight, anchor=anchor, ls=ls, opacity=opacity, style=style)


def kinetic(t, start, s, cx, y, size=84, face='headline', fill=INK, max_w=900, step=0.07, dur=0.42,
            highlight=None, hl_color=SUN, lead=1.12, out_at=None, out_dur=0.25, align='center'):
    """word-by-word pop-in: each word rises 30 px and lands with OVERSHOOT, 2 frames apart.
    `highlight` is a word (or list of words) that gets a marker bar drawn under it as it lands.
    Exit (`out_at`) is quicker than the entrance and moves the block up, all words together."""
    if t < start:
        return ''
    hl = set([highlight] if isinstance(highlight, str) else (highlight or []))
    lines = wrap(s, size, max_w, face)
    fam, weight, style = _attr(face)
    out = []
    space = width(' ', size, face) * 1.2 + size * 0.04
    k = 0
    exit_p = EASES['leave'](seg(t, out_at, out_dur)) if out_at is not None else 0
    if exit_p >= 1:
        return ''
    for li, line in enumerate(lines):
        words = line.split()
        lw = width(line, size, face)
        x = cx - lw / 2 if align == 'center' else cx
        ly = y + li * size * lead
        for w in words:
            ww = width(w, size, face)
            p = EASES['overshoot'](seg(t, start + k * step, dur))
            a = clamp(seg(t, start + k * step, dur * 0.5))
            dy = (1 - p) * 30
            pieces = []
            if w.strip('.,!?:;') in hl:
                hp = EASES['arrive'](seg(t, start + k * step + 0.12, 0.35))
                pieces.append(rect(x - 10, ly - size * 0.34, (ww + 20) * hp, size * 0.44, fill=hl_color))
            pieces.append(text(x, ly + dy, w, size=size, fill=fill, family=fam, weight=weight, anchor='start', style=style))
            out.append(g(pieces, opacity=a))
            x += ww + space
            k += 1
    return g(out, tf=f'translate(0 {f(-60 * exit_p)})', opacity=1 - exit_p)


def tag(x, y, s, size=28, fill='#ffffff', bg=INK, pad=16, opacity=1.0, anchor='start'):
    """a mono label in a solid pill: issue numbers, units, source chips"""
    w = width(s, size, 'mono') + pad * 2
    x0 = x if anchor == 'start' else x - w / 2
    return g([rect(x0, y - size * 1.05, w, size * 1.5, fill=bg, rx=size * 0.3),
              static(x0 + pad, y, s, size, 'mono', fill=fill, anchor='start')], opacity=opacity)
