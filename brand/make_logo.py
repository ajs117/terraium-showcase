#!/usr/bin/env python3
"""Writes Terraium's logo: a globe cut along its equator, tilted by 23.4 degrees like the Earth's axis, with the
air as a thin blue line on the sunlit side. Run make_font.py first; the name is set in our own typeface as outlines."""
import math
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

SITE = Path(__file__).resolve().parent.parent / 'site'
OUT = SITE / 'brand'; OUT.mkdir(exist_ok=True)
WHITE, AIR = '#e6edf8', '#5aa2ff'

def on(r, a): return f'{50 + r * math.cos(math.radians(a)):.2f} {50 - r * math.sin(math.radians(a)):.2f}'
def mark(colour=WHITE, air=AIR, cut=6.5):
    return (f'<mask id="equator"><rect width="100" height="100" fill="#fff"/><path d="M0 50Q50 74 100 50" transform="rotate(-23.4 50 50)" fill="none" stroke="#000" stroke-width="{cut}"/></mask>'
            f'<circle cx="50" cy="50" r="35" fill="{colour}" mask="url(#equator)"/>'
            f'<path d="M{on(44, 75)}A44 44 0 0 0 {on(44, 205)}" fill="none" stroke="{air}" stroke-width="4" stroke-linecap="round"/>')
def svg(box, body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}"><title>Terraium</title>{body}</svg>\n'

font = TTFont(SITE / 'font/terraium.ttf'); glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
scale = 100 / font['head'].unitsPerEm
pen, x = SVGPathPen(glyphs, lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')), 0
for ch, after in zip('Terraium', (-6.2, 0, 0, -1.8, 0, 0, 0, 0)):      # the typeface's own kerning
    glyphs[cmap[ord(ch)]].draw(TransformPen(pen, (scale, 0, 0, -scale, 112 + x, 85))); x += glyphs[cmap[ord(ch)]].width * scale + after
name = f'<path d="{pen.getCommands()}" fill="%s"/>'
wide = f'0 0 {112 + x + 4:.0f} 100'
(OUT / 'mark.svg').write_text(svg('0 0 100 100', mark()))
(OUT / 'logo.svg').write_text(svg(wide, mark() + name % WHITE))
(OUT / 'logo-dark.svg').write_text(svg(wide, mark('#0b1626', '#2f6fd0') + name % '#0b1626'))
# In a browser tab the air line would be a smudge: a bigger globe and a wider cut instead.
(OUT / 'favicon.svg').write_text(svg('12 12 76 76', f'<circle cx="50" cy="50" r="38" fill="#000"/>' + mark(cut=9).split('<path d="M%s' % on(44, 75))[0]))
