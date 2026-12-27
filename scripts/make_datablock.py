#!/usr/bin/env python3
"""Square 4 x 4 monospaced text block for the back silkscreen (venv python: shapely, fontTools):
  make_datablock.py MONO_BOLD.ttf OUT_TRACE.json [--rows 0x76 6563 LABS 2026] [--size 6.2]
Frame around the whole block, rows 1-2 plain (the hex), row 3 a solid bar with the letters knocked out, row 4 plain.
Feed OUT_TRACE.json to trace_to_footprint.py. Every feature is checked against the 0.15 mm limit by check_min_feature.py."""
import argparse, json
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity

ap = argparse.ArgumentParser(); ap.add_argument("font"); ap.add_argument("out")
ap.add_argument("--rows", nargs=4, default=["0x76", "6563", "LABS", "2026"])
ap.add_argument("--size", type=float, default=5.5, help="outer square side, mm")
ap.add_argument("--frame", type=float, default=0.15); ap.add_argument("--cap", type=float, default=1.0, help="cap height, mm")
ap.add_argument("--radius", type=float, default=0.3, help="outer corner radius, mm (inner corner = radius - frame)")
ap.add_argument("--ppm", type=float, default=160.0)
a = ap.parse_args()

class Flat(BasePen):
    def __init__(s, gs): super().__init__(gs); s.rings = []; s.cur = []
    def _moveTo(s, p): s.cur = [p]
    def _lineTo(s, p): s.cur.append(p)
    def _curveToOne(s, p1, p2, p3):
        p0 = s.cur[-1]
        for i in range(1, 13):
            t = i / 12; u = 1 - t
            s.cur.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    def _qCurveToOne(s, p1, p2):
        p0 = s.cur[-1]
        for i in range(1, 9):
            t = i / 8; u = 1 - t
            s.cur.append((u*u*p0[0]+2*u*t*p1[0]+t*t*p2[0], u*u*p0[1]+2*u*t*p1[1]+t*t*p2[1]))
    def _closePath(s):
        if len(s.cur) > 2: s.rings.append(s.cur)
        s.cur = []
    _endPath = _closePath

font = TTFont(a.font); gs = font.getGlyphSet(); cmap = font.getBestCmap()
cap = font["OS/2"].sCapHeight; k = a.cap / cap                  # font units -> mm
def glyph(ch):                                                  # polygon in mm, origin at the glyph's left baseline, y up
    p = Flat(gs); gs[cmap[ord(ch)]].draw(p)
    rings = [Polygon(r).buffer(0) for r in p.rings]
    g = None
    for r in sorted(rings, key=lambda r: -r.area):              # even-odd: nested rings are holes
        g = r if g is None else (g.difference(r) if g.contains(r.representative_point()) else g.union(r))
    return affinity.scale(g, k, k, origin=(0, 0))
S, fw = a.size, a.frame
pitch = (S - 2 * fw) / 4                                        # square cells inside the frame
adv = font["hmtx"][cmap[ord("0")]][0] * k
R = a.radius; r2 = max(R - fw, 0.0)
rr = lambda x0, y0, x1, y1, r: box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=8) if r > 0 else box(x0, y0, x1, y1)
inner = rr(0, 0, S, S, R).difference(rr(fw, fw, S - fw, S - fw, r2))   # frame ring with tiny rounded corners
ink = [inner]; faces = []
for r, row in enumerate(a.rows):
    assert len(row) == 4
    cy = fw + (r + 0.5) * pitch                                 # row centre, y down
    for c, ch in enumerate(row):
        g = glyph(ch)
        g = affinity.scale(g, 1, -1, origin=(0, 0))             # y down
        gx = fw + (c + 0.5) * pitch - adv / 2
        g = affinity.translate(g, gx, cy + a.cap / 2)           # baseline sits cap/2 below the row centre
        faces.append((r, g))
bar = box(fw, fw + 2 * pitch, S - fw, fw + 3 * pitch)           # row 3: solid bar, letters knocked out
body = unary_union([inner] + [g for r, g in faces if r != 2])
bar = bar.difference(unary_union([g for r, g in faces if r == 2]))
ink = unary_union([body, bar]).buffer(0)
polys = []
for pg in (ink.geoms if hasattr(ink, "geoms") else [ink]):
    sc = lambda ring: [[x * a.ppm, y * a.ppm] for x, y in list(ring.coords)[:-1]]
    polys.append({"o": sc(pg.exterior), "h": [sc(i) for i in pg.interiors]})
json.dump({"size": [round(S * a.ppm), round(S * a.ppm)], "ppm": a.ppm, "polys": polys}, open(a.out, "w"))
print(f"block {S} x {S} mm, pitch {pitch:.3f}, cap {a.cap}, {len(polys)} polygons, ink {ink.area:.1f} mm2")
