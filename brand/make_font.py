#!/usr/bin/env python3
"""Draws Terraium's own display typeface from strokes and writes site/font/terraium.woff2.

Every letter is a path of one even stroke. Two details make it ours: the e's bar leans by 23.4 degrees, the
tilt of the Earth's axis, and the T's bar bends like a horizon seen from orbit.
Usage: make_font.py [folder] [stroke width]. Needs: pip install shapely fonttools brotli
"""
import math, sys
from pathlib import Path
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

W = int(sys.argv[2]) if len(sys.argv) > 2 else 46          # a light, even stroke
X, CAP, ASC, DESC, OV = 452, 700, 760, -210, 7   # x-height, capitals, ascender, descender, overshoot
H, TILT = W / 2, 23.4
R, RY = 218, (X + 2 * OV - W) / 2                        # the round letters' middle line
CY = X / 2
COS, SIN = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))

def arc(cx, cy, rx, ry, a, b, n=120):
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def st(*paths, join=2):
    return unary_union([LineString(p).buffer(H, cap_style=2, join_style=join, mitre_limit=8, quad_segs=48) for p in paths])
def ring(cx, cy, rx, ry): return st(arc(cx, cy, rx, ry, 0, 360, 240) + arc(cx, cy, rx, ry, 0, 8, 2))
def cut(g, lo, hi): return g.intersection(box(-900, lo, 2000, hi))
def dot(x, y, r=40): return Point(x, y).buffer(r, quad_segs=24)
def dia(*p, lo=0, hi=X):                                  # slanted strokes: run on past the lines, then cut level
    out = []
    for (x0, y0), (x1, y1) in p:
        d = math.hypot(x1 - x0, y1 - y0); ex, ey = (x1 - x0) / d * 90, (y1 - y0) / d * 90
        out.append([(x0 - ex, y0 - ey), (x1 + ex, y1 + ey)])
    return cut(st(*out), lo, hi)
U = unary_union
B = H + R                                                 # centre of a bowl beside a stem at H
def arch(x, w, top=X, foot=0):                            # n's arch from a stem at x, w wide
    r = w / 2; ry = min(r, 200); c = top + OV - H - ry
    return arc(x + r, c, r, ry, 180, 0) + [(x + w, foot)]
def ess(cx, top, r1, r2, mid=None):
    t, b = top + OV - H, -OV + H; m = mid or (t + b) / 2 + 6
    return arc(cx, (t + m) / 2, r1, (t - m) / 2, 38, 270) + arc(cx, (m + b) / 2, r2, (m - b) / 2, 90, -145)

BM, BR = (CAP - H + 309) / 2, (CAP - H - 309) / 2         # the bowl of P and R
CR, CRY = 310, (CAP + 2 * OV - W) / 2
G = {
 'a': U([ring(B, CY, R, RY), st([(H + 2 * R, 0), (H + 2 * R, X)])]),
 'b': U([ring(B, CY, R, RY), st([(H, 0), (H, ASC)])]),
 'c': st(arc(B, CY, R, RY, 46, 314)),
 'd': U([ring(B, CY, R, RY), st([(H + 2 * R, 0), (H + 2 * R, ASC)])]),
 'e': U([st(arc(B, CY, R, RY, TILT, 320)), st([(B - R * COS, CY - RY * SIN), (B + (R + H) * COS, CY + (RY + H) * SIN)]).intersection(ring(B, CY, R, RY).convex_hull)]),
 'f': st([(130, 0)] + arc(130 + 135, ASC + OV - H - 140, 135, 140, 180, 72), [(20, X - H), (290, X - H)]),
 'g': U([ring(B, CY, R, RY), st([(H + 2 * R, X)] + arc(B, -20, R, 160, 0, -138))]),
 'h': st([(H, 0), (H, ASC)], arch(H, 372)),
 'i': U([st([(52, 0), (52, X)]), dot(52, 655)]),
 'j': U([st([(150, X)] + arc(30, -60, 120, 112, 0, -80)), dot(150, 655)]),
 'k': U([st([(H, 0), (H, ASC)]), dia(((H, 170), (385, X))).intersection(box(0, 0, 900, X)), cut(st([(172, 298), (440, -60)]), 0, X)]),
 'l': st([(H, 0), (H, ASC)]),
 'm': st([(H, 0), (H, X)], arch(H, 320), arch(H + 320, 320)),
 'n': st([(H, 0), (H, X)], arch(H, 372)),
 'o': ring(B, CY, R, RY),
 'p': U([ring(B, CY, R, RY), st([(H, DESC), (H, X)])]),
 'q': U([ring(B, CY, R, RY), st([(H + 2 * R, DESC), (H + 2 * R, X)])]),
 'r': st([(H, 0), (H, X)], arc(H + 180, X + OV - H - 186, 180, 186, 180, 62)),
 's': st(ess(190, X, 142, 152)),
 't': st([(130, 655)] + arc(130 + 120, H - OV + 125, 120, 125, 180, 285), [(20, X - H), (300, X - H)]),
 'u': st([(H, X)] + arc(H + 186, H - OV + 190, 186, 190, 180, 360), [(H + 372, X), (H + 372, 0)]),
 'v': dia(((40, X), (222, 0)), ((404, X), (222, 0))),
 'w': dia(((40, X), (185, 0)), ((330, X), (185, 0)), ((330, X), (475, 0)), ((620, X), (475, 0))),
 'x': dia(((45, X), (400, 0)), ((400, X), (45, 0))),
 'y': U([dia(((40, X), (226, 20)), lo=0), dia(((412, X), (146, DESC)), lo=DESC)]),
 'z': st([(20, X - H), (372, X - H), (52, H), (400, H)]),
 'A': U([dia(((45, 0), (305, CAP)), ((565, 0), (305, CAP)), hi=CAP), st([(140, 218), (470, 218)])]),
 'B': U([st([(H, 0), (H, CAP)]), st([(H, CAP - H), (255, CAP - H)] + arc(255, (CAP - H + 363) / 2, 140, (CAP - H - 363) / 2, 90, -90) + [(H, 363)]), st([(H, 363), (275, 363)] + arc(275, (363 + H) / 2, 165, (363 - H) / 2, 90, -90) + [(H, H)])]),
 'C': st(arc(H + CR, CAP / 2, CR, CRY, 44, 316)),
 'D': st([(H, H), (H, CAP - H), (240, CAP - H)] + arc(240, CAP / 2, 285, CAP / 2 - H, 90, -90) + [(H, H), (H, 200)]),
 'E': st([(430, CAP - H), (H, CAP - H), (H, H), (440, H)], [(H, 362), (390, 362)]),
 'F': st([(425, CAP - H), (H, CAP - H), (H, 0)], [(H, 350), (380, 350)]),
 'G': st(arc(H + CR, CAP / 2, CR, CRY, 44, 340), [(380, 330), (H + 2 * CR + 8, 330)], [(H + 2 * CR - 26, 330), (H + 2 * CR - 26, 190)]),
 'H': st([(H, 0), (H, CAP)], [(530, 0), (530, CAP)], [(H, 362), (530, 362)]),
 'I': st([(H, 0), (H, CAP)]),
 'J': st([(330, CAP)] + arc(170, H - OV + 170, 160, 170, 0, -160)),
 'K': U([st([(H, 0), (H, CAP)]), dia(((H, 250), (490, CAP)), hi=CAP).intersection(box(0, 0, 900, CAP)), cut(st([(205, 418), (560, -60)]), 0, CAP)]),
 'L': st([(H, CAP), (H, H), (410, H)]),
 'M': U([st([(H, 0), (H, CAP)], [(662, 0), (662, CAP)]), st([(-15, 798), (350, 135), (715, 798)]).intersection(box(0, 0, 701, CAP))]),
 'N': U([st([(H, 0), (H, CAP)], [(560, 0), (560, CAP)]), dia(((H, CAP), (560, 0)), hi=CAP).intersection(box(0, 0, 599, CAP))]),
 'O': ring(H + CR, CAP / 2, CR, CRY),
 'P': st([(H, 0), (H, CAP - H), (270, CAP - H)] + arc(270, BM, 170, BR, 90, -90) + [(H, 309)]),
 'Q': U([ring(H + CR, CAP / 2, CR, CRY), st([(400, 200), (640, -30)])]),
 'R': U([st([(H, 0), (H, CAP - H), (270, CAP - H)] + arc(270, BM, 170, BR, 90, -90) + [(H, 309)]), cut(st([(255, 330), (490, -60)]), 0, 309)]),
 'S': st(ess(235, CAP, 182, 196)),
 'T': U([st(arc(275, CAP - H - 1454, 1430, 1454, 101, 79)), st([(275, 0), (275, CAP - H)])]),
 'U': st([(H, CAP)] + arc(H + 240, H - OV + 240, 240, 240, 180, 360) + [(H + 480, CAP)]),
 'V': dia(((45, CAP), (300, 0)), ((555, CAP), (300, 0)), hi=CAP),
 'W': dia(((45, CAP), (235, 0)), ((425, CAP), (235, 0)), ((425, CAP), (615, 0)), ((805, CAP), (615, 0)), hi=CAP),
 'X': dia(((50, CAP), (520, 0)), ((520, CAP), (50, 0)), hi=CAP),
 'Y': U([dia(((45, CAP), (290, 320)), ((535, CAP), (290, 320)), lo=290, hi=CAP), st([(290, 0), (290, 345)])]),
 'Z': st([(35, CAP - H), (470, CAP - H), (55, H), (500, H)]),
 '0': ring(H + 215, CAP / 2, 215, CRY), '1': st([(40, 565), (210, CAP - 30), (210, 0)]),
 '2': st(arc(225, CAP + OV - H - 185, 180, 185, 165, -38) + [(60, H), (440, H)]),
 '3': st(arc(215, 520, 160, 150, 150, -90), arc(215, 200, 185, 170, 90, -150)),
 '4': U([st([(345, 0), (345, CAP)], [(30, 175), (465, 175)]), dia(((345, CAP), (55, 175)), lo=136, hi=CAP).intersection(box(0, 0, 384, CAP))]),
 '5': st([(410, CAP - H), (95, CAP - H), (75, 390)] + arc(225, 235, 190, 205, 125, -145)),
 '6': U([ring(245, 222, 205, 192), st(arc(330, 222, 290, 440, 180, 108))]),
 '7': st([(30, CAP - H), (425, CAP - H), (165, 0)]),
 '8': U([ring(225, 527, 155, 143), ring(225, 206, 185, 176)]),
 '9': U([ring(245, 478, 205, 192), st(arc(160, 478, 290, 440, 0, -72))]),
 '.': dot(52, 45), ',': U([dot(62, 45), st([(78, 40), (30, -115)])]), ':': U([dot(52, 45), dot(52, 430)]),
 '-': st([(20, 260), (260, 260)]), '\u2013': st([(20, 260), (440, 260)]), "'": st([(H, 480), (H, ASC)]), '\u2019': U([dot(62, 675), st([(78, 670), (30, 520)])]),
 '!': U([dot(52, 45), st([(52, 190), (52, CAP)])]), '?': U([dot(190, 45), st(arc(190, CAP + OV - H - 160, 155, 160, 160, -60) + [(190, 190)])]),
 '&': U([ring(235, 540, 130, 131), ring(225, 200, 185, 171), st([(300, 330), (560, 0)])]),
 '(': st(arc(330, 270, 290, 560, 125, 235)), ')': st(arc(-150, 270, 290, 560, 55, -55)), '/': dia(((30, -60), (330, ASC)), lo=-60, hi=ASC), '\u00b0': ring(130, 590, 90, 90),
}
ROUND_L, ROUND_R = 'cdegoqCGOQ0689', 'bopecDOQ0689'
SLANT = 'vwxyzAVWXYZTfjt/47'
def sides(ch):
    l = 44 if ch in ROUND_L else 22 if ch in SLANT else 72
    r = 44 if ch in ROUND_R else 22 if ch in SLANT + 'krEFKLPRc' else 72
    return l, r

K = 4                                                     # font units per drawing unit: keeps curves smooth when set large
name = lambda c: f'uni{ord(c):04X}'
order, cmap, glyphs, metrics = ['.notdef', 'space'], {32: 'space'}, {}, {}
def pen_of(g, dx):
    pen = TTGlyphPen(None)
    for poly in ([g] if g.geom_type == 'Polygon' else g.geoms):
        if poly.area < 60: continue
        poly = orient(poly.simplify(0.06), -1)
        for loop in [poly.exterior, *poly.interiors]:
            pts = [(round(K * (x + dx)), round(K * y)) for x, y in loop.coords[:-1]]
            pts = [p for i, p in enumerate(pts) if p != pts[i - 1]]
            pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
    return pen.glyph()
glyphs['.notdef'] = pen_of(box(50, 0, 450, 700).difference(box(110, 60, 390, 640)), 0); metrics['.notdef'] = (500 * K, 50 * K)
glyphs['space'] = TTGlyphPen(None).glyph(); metrics['space'] = (250 * K, 0)
for ch, g in G.items():
    n = name(ch); l, r = sides(ch); x0, _, x1, _ = g.bounds
    order.append(n); cmap[ord(ch)] = n
    glyphs[n] = pen_of(g, l - x0); metrics[n] = (round(K * (x1 - x0 + l + r)), K * l)
fb = FontBuilder(1000 * K, isTTF=True)
fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs); fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=900 * K, descent=-250 * K)
fb.setupNameTable({'familyName': 'Terraium', 'styleName': 'Regular', 'uniqueFontIdentifier': 'Terraium 1.0', 'fullName': 'Terraium', 'psName': 'Terraium-Regular', 'version': 'Version 1.0'})
fb.setupOS2(sTypoAscender=900 * K, sTypoDescender=-250 * K, usWinAscent=900 * K, usWinDescent=250 * K, sxHeight=X * K, sCapHeight=CAP * K); fb.setupPost()
k = lambda a, b, v: f'  pos [{" ".join(map(name, a))}] [{" ".join(map(name, b))}] {v * K};\n'
addOpenTypeFeaturesFromString(fb.font, 'feature kern {\n' + k('T', 'aceomnopqrsuvwyz', -62) + k('VWY', 'aceogqdsu', -40) + k('A', 'TVWYvwy', -48) + k('LP', 'TVWYA', -50) + k('r', 'aceodgq', -18) + k('T', 'h', -4) + k('vwy', 'aceogqd', -10) + '} kern;')
out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / 'site/font'); out.mkdir(parents=True, exist_ok=True)
fb.save(out / 'terraium.ttf'); fb.font.flavor = 'woff2'; fb.font.save(out / 'terraium.woff2')
print(len(G), 'glyphs', (out / 'terraium.woff2').stat().st_size, 'bytes')
