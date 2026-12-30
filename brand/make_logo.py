#!/usr/bin/env python3
"""Writes Terraium's logo: the name in our own typeface, in spaced capitals. The T's bar is the horizon seen from
orbit, and the A is a bare peak. Where there is no room for a name, the peak stands under that horizon and its air."""
import math, subprocess, sys, tempfile
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'site/brand'; OUT.mkdir(exist_ok=True)
LIGHT, AIR, STROKE, SPACE = '#eef2f8', '#8dbdf2', 40, 175          # stroke and space in units of the drawing

def arc(cx, cy, r, half, thick, colour, n=80):
    """An arc of a circle, thickest at its top and thinning to nothing at both ends."""
    out, back = [], []
    for k in range(n + 1):
        a, h = math.radians(90 + half - 2 * half * k / n), thick / 2 * math.sin(math.pi * k / n)
        out.append((cx + (r + h) * math.cos(a), cy - (r + h) * math.sin(a))); back.append((cx + (r - h) * math.cos(a), cy - (r - h) * math.sin(a)))
    return '<path d="M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in out + back[::-1]) + f'Z" fill="{colour}"/>'
def peak(x, top, foot, wide, stroke, colour):
    """Two slopes meeting in a point, cut level at the foot."""
    cx, d = x + wide / 2, math.hypot(wide / 2, foot - top)
    w = stroke * d / (foot - top)                                  # the stroke measured along the foot
    inner = top + w / (wide / 2) * (foot - top)
    return f'<path d="M{x:.2f} {foot}L{cx:.2f} {top}L{x + wide:.2f} {foot}H{x + wide - w:.2f}L{cx:.2f} {inner:.2f}L{x + w:.2f} {foot}Z" fill="{colour}"/>'
def svg(box, body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}"><title>Terraium</title>{body}</svg>\n'
def tee(cx, top, foot, half, bar, stem, light):
    """The T: its bar is a horizon of half-width `half`, thinning to nothing at both ends, highest at `top`."""
    a = 17; r = half / math.sin(math.radians(a))
    return (arc(cx, top + bar / 2 + r, r, a, bar, light)
            + f'<path d="M{cx - stem / 2:.2f} {top + bar / 2:.2f}H{cx + stem / 2:.2f}V{foot}H{cx - stem / 2:.2f}Z" fill="{light}"/>')
def mark(stroke, bar, air, light=LIGHT, sky=AIR):
    """A bare peak under the horizon, with the air above it."""
    return peak(25, 42, 90, 50, stroke, light) + arc(50, 88, 62, 45, bar, light) + arc(50, 88, 72, 38, air, sky)

with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, HERE / 'make_font.py', tmp, str(STROKE)], check=True)
    font = TTFont(Path(tmp) / 'terraium.ttf')
glyphs, cmap, unit = font.getGlyphSet(), font.getBestCmap(), 1000 / font['head'].unitsPerEm
def name(colour):
    body, x = tee(330, 0, 700, 330, 52, STROKE, colour), 660 + SPACE - 60
    for ch in 'ERRAIUM':
        if ch == 'A':
            body += peak(x - 45, 0, 700, 570, STROKE, colour); x += 570 - 90 + SPACE; continue
        glyph, pen = glyphs[cmap[ord(ch)]], SVGPathPen(glyphs, lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
        glyph.draw(TransformPen(pen, (unit, 0, 0, -unit, x, 700)))
        body += f'<path d="{pen.getCommands()}" fill="{colour}"/>'; x += glyph.width * unit + SPACE
    return svg(f'0 -20 {x - SPACE:.0f} 740', body)
(OUT / 'logo.svg').write_text(name(LIGHT))
(OUT / 'logo-dark.svg').write_text(name('#0b1626'))
(OUT / 'mark.svg').write_text(svg('0 0 100 100', mark(3.4, 4.6, 2)))
# In a browser tab fine lines would vanish, so there they are heavier.
(OUT / 'favicon.svg').write_text(svg('2 2 96 96', '<rect x="2" y="2" width="96" height="96" rx="20" fill="#05080d"/>' + mark(8, 9, 5)))
