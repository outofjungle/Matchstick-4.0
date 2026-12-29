#!/usr/bin/env python3
"""Slanted label plate with a 4-row monospaced logo for the back silkscreen (venv python: shapely, fontTools):
  make_datablock.py MONO_BOLD.ttf OUT_TRACE.json [--rows 0x76 6563 LABS 2026] [--height 5.5] [--label 5.4] [--logo 5.0] [--slant 7] [--hole X Y R]
A parallelogram (leaning right like the CALISTO italic, 7 degrees): on the left a solid white label area to write on, on the
right the logo in a frame that shares the label's edge: rows 1-2 plain (the hex), row 3 a solid bar with the letters knocked out,
row 4 plain. Text and frame are sheared with the plate. Feed OUT_TRACE.json to trace_to_footprint.py.
Every feature is checked against the 0.15 mm limit by check_min_feature.py."""
import argparse, json, math
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity

ap = argparse.ArgumentParser(); ap.add_argument("font"); ap.add_argument("out")
ap.add_argument("--rows", nargs=4, default=["0x76", "6563", "LABS", "2026"])
ap.add_argument("--height", type=float, default=5.5, help="plate height, mm")
ap.add_argument("--label", type=float, default=5.4, help="width of the solid label area, mm (before the slant)")
ap.add_argument("--logo", type=float, default=5.0, help="width of the framed logo area, mm (before the slant)")
ap.add_argument("--hole", nargs=3, type=float, metavar=("X", "Y", "R"), action="append", default=[],
                help="cut a round clearance (centre X, Y from the canvas top-left after the slant, radius R, mm) out of the plate, e.g. around a mounting hole")
ap.add_argument("--slant", type=float, default=7.0, help="slant angle in degrees (Barlow Italic is 7)")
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
    if g.geom_type == "MultiPolygon":                           # Sono's zero has a dot in its counter: too fine for silk, keep the body only
        g = max(g.geoms, key=lambda q: q.area)
    return affinity.scale(g, k, k, origin=(0, 0))
H, fw = a.height, a.frame
Lw, Rw = a.label, a.logo; W = Lw + Rw
tn = math.tan(math.radians(a.slant)); sh = H * tn               # horizontal shift between the bottom and the top edge
adv = font["hmtx"][cmap[ord("0")]][0] * k
pad = 0.25                                                      # text inset from the frame / label edge
pitch_x = (Rw - fw - pad - 0.0 - pad) / 4                       # 4 columns between the label edge and the right frame
pitch_y = (H - 2 * fw) / 4
R = a.radius; r2 = max(R - fw, 0.0)
rr = lambda x0, y0, x1, y1, r: box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=8) if r > 0 else box(x0, y0, x1, y1)
outer = rr(0, 0, W, H, R)
ring = outer.difference(rr(fw, fw, W - fw, H - fw, r2))          # frame ring around the whole plate
label = outer.intersection(box(-1, -1, Lw, H + 1))               # solid label area, attached to the logo frame
faces = []
x0 = Lw + pad
for r, row in enumerate(a.rows):
    assert len(row) == 4
    cy = fw + (r + 0.5) * pitch_y
    for c, ch in enumerate(row):
        g = affinity.scale(glyph(ch), 1, -1, origin=(0, 0))      # y down
        g = affinity.translate(g, x0 + (c + 0.5) * pitch_x - adv / 2, cy + a.cap / 2)   # baseline cap/2 below the row centre
        faces.append((r, g))
bar = box(Lw, fw + 2 * pitch_y, W - fw, fw + 3 * pitch_y)       # row 3: solid bar, letters knocked out
body = unary_union([ring, label] + [g for r, g in faces if r != 2])
bar = bar.difference(unary_union([g for r, g in faces if r == 2]))
ink = unary_union([body, bar]).buffer(0)
ink = affinity.affine_transform(ink, [1, -tn, 0, 1, tn * H, 0]) # lean right: the top edge moves right by H * tan(slant)
cw = W + sh
for hx, hy, hr in a.hole:
    ink = ink.difference(Point(hx, hy).buffer(hr, quad_segs=32))
polys = []
for pg in (ink.geoms if hasattr(ink, "geoms") else [ink]):
    sc = lambda ring_: [[x * a.ppm, y * a.ppm] for x, y in list(ring_.coords)[:-1]]
    polys.append({"o": sc(pg.exterior), "h": [sc(i) for i in pg.interiors]})
json.dump({"size": [round(cw * a.ppm), round(H * a.ppm)], "ppm": a.ppm, "polys": polys}, open(a.out, "w"))
print(f"plate {cw:.2f} x {H} mm (label {Lw}, logo {Rw}, slant {a.slant} deg), pitch {pitch_x:.3f} x {pitch_y:.3f}, cap {a.cap}, {len(polys)} polygons, ink {ink.area:.1f} mm2")
