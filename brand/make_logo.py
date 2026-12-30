#!/usr/bin/env python3
"""Writes Terraium's logo: a globe caught by a slim edge of sunlight, its axis and equator tilted by 23.4 degrees
like the Earth's. The name stands beside it in our own typeface, in spaced capitals, as outlines."""
import math, subprocess, sys, tempfile
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'site/brand'; OUT.mkdir(exist_ok=True)
LIGHT, AIR = '#eef2f8', '#8dbdf2'

def mark(light=LIGHT, air=AIR, r=42, rim=1.0, shift=52, line=1.6):
    far = math.hypot(r, shift)                            # the edge of night: a wider circle through both poles
    return (f'<circle cx="50" cy="50" r="{r - rim / 2}" fill="none" stroke="{light}" stroke-width="{rim}" opacity=".5"/>'
            f'<path d="M50 {50 - r}A{r} {r} 0 0 0 50 {50 + r}A{far:.2f} {far:.2f} 0 0 1 50 {50 - r}Z" transform="rotate(23.4 50 50)" fill="{light}"/>'
            f'<path d="M8 50Q50 {72 - line} 92 50Q50 {72 + line} 8 50Z" transform="rotate(-23.4 50 50)" fill="{air}"/>')
def svg(box, body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}"><title>Terraium</title>{body}</svg>\n'

with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, HERE / 'make_font.py', tmp, '40'], check=True)
    font = TTFont(Path(tmp) / 'terraium.ttf')
glyphs, cmap, scale, x = font.getGlyphSet(), font.getBestCmap(), 76 / font['head'].unitsPerEm, 126
pen = SVGPathPen(glyphs, lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'))
for ch in 'TERRAIUM':
    glyphs[cmap[ord(ch)]].draw(TransformPen(pen, (scale, 0, 0, -scale, x, 76.6))); x += glyphs[cmap[ord(ch)]].width * scale + 15
name, wide = f'<path d="{pen.getCommands()}" fill="%s"/>', f'0 0 {x - 8:.0f} 100'
(OUT / 'mark.svg').write_text(svg('0 0 100 100', mark()))
(OUT / 'logo.svg').write_text(svg(wide, mark() + name % LIGHT))
(OUT / 'logo-dark.svg').write_text(svg(wide, mark('#0b1626', '#3f78c4') + name % '#0b1626'))
# In a browser tab the fine lines would vanish, so everything there is heavier.
(OUT / 'favicon.svg').write_text(svg('6 6 88 88', '<circle cx="50" cy="50" r="44" fill="#000"/>' + mark(rim=4, shift=30, line=5)))
