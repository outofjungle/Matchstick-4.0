#!/usr/bin/env python3
"""Retro 3D title lettering as silkscreen art, built as exact vector geometry (sharp corners, straight sweeps).

usage (venv python with fontTools, shapely, numpy):
  make_wordmark.py FONT.ttf OUT_TRACE.json [--text CALLISTO] [--infill none|fill] [--shadow bands|solid|dots]

Writes a contour JSON for trace_to_footprint.py (KiCad's python):
  trace_to_footprint.py OUT_TRACE.json libs/Logo.pretty NAME CX CY "description"
The canvas (default 17.8 x 5.0 mm) is the back-silk strip beside the mounting hole. The art is drawn as it reads from the
side it is printed on; put the footprint on B.Cu (scripts/swap_title.py) so KiCad mirrors it.

Layers (as in the reference): a solid outline around the whole group; a solid outline around each letter; the face
(bare, solid or dots); a bare keyline; the extrusion, the letters swept toward the lower right, drawn as bands (stripes
following the letter outline, like the stacked colours of the reference), solid or dots.
All ink and gap features are >= 0.15 mm, JLCPCB's standard silkscreen limit.
"""
import argparse, json, math
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, Point, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity

ap = argparse.ArgumentParser()
ap.add_argument("font"); ap.add_argument("out")
ap.add_argument("--text", default="CALLISTO")
ap.add_argument("--infill", choices=["none", "fill"], default="fill")
ap.add_argument("--shadow", choices=["bands", "solid", "dots"], default="bands")
ap.add_argument("--width", type=float, default=17.8); ap.add_argument("--height", type=float, default=5.0)
ap.add_argument("--border", type=float, default=0.15); ap.add_argument("--keyline", type=float, default=0.20)
ap.add_argument("--extrude-x", type=float, default=1.1); ap.add_argument("--extrude-y", type=float, default=1.5)
ap.add_argument("--band", type=float, default=0.2, help="ink stripe width (gap = --keyline)")
ap.add_argument("--tracking", type=float, default=0.03, help="extra letter spacing in em")
ap.add_argument("--pitch", type=float, default=0.35); ap.add_argument("--dot", type=float, default=0.20)
ap.add_argument("--ppm", type=float, default=160.0)
ap.add_argument("--min", type=float, default=0.15, dest="minf")
a = ap.parse_args()

# --- glyph outlines -> polygons (font units, y up)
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

font = TTFont(a.font); gs = font.getGlyphSet(); cmap = font.getBestCmap(); upm = font["head"].unitsPerEm
x = 0.0; parts = []
for ch in a.text:
    gn = cmap[ord(ch)]; p = Flat(gs); gs[gn].draw(p)
    g = None
    for r in p.rings:                                   # even-odd: counters cut out of outers
        pg = Polygon(r).buffer(0)
        g = pg if g is None else g.symmetric_difference(pg)
    if g is not None: parts.append(affinity.translate(g, x, 0))
    x += font["hmtx"][gn][0] + a.tracking * upm
F0 = unary_union(parts)
minx, miny, maxx, maxy = F0.bounds
b, key = a.border, a.keyline
dx, dy = a.extrude_x, a.extrude_y                       # extrusion vector in mm, toward lower right (y down in art space)
lw = a.width - dx - 2 * b
sc = lw / (maxx - minx)
lh = (maxy - miny) * sc
if lh + dy + 2 * b > a.height:
    sc = (a.height - dy - 2 * b) / (maxy - miny); lw = (maxx - minx) * sc; lh = (maxy - miny) * sc
# to art space: mm, y down, letters' top-left at (b, b); canvas top-left is (0, 0)
F = affinity.scale(affinity.translate(F0, -minx, -maxy), sc, -sc, origin=(0, 0))
F = affinity.translate(F, b, b).buffer(0)
gw, gh = lw + dx + 2 * b, lh + dy + 2 * b
print(f"letters {lw:.2f} x {lh:.2f} mm, group {gw:.2f} x {gh:.2f} mm")

def sweep(geom, vx, vy):
    """Minkowski sum of geom with the segment (0,0)-(vx,vy): exact, sharp corners."""
    polys = [geom, affinity.translate(geom, vx, vy)]
    gl = geom.geoms if hasattr(geom, "geoms") else [geom]
    for pg in gl:
        for ring in [pg.exterior, *pg.interiors]:
            c = list(ring.coords)
            for p, q in zip(c, c[1:]):
                polys.append(Polygon([p, q, (q[0]+vx, q[1]+vy), (p[0]+vx, p[1]+vy)]).buffer(0))
    return unary_union(polys)

G = sweep(F, dx, dy)                                    # letters plus extrusion
mit = dict(join_style=2, mitre_limit=3)
Gin = G.buffer(-b, **mit)
ring_G = G.difference(Gin).difference(F.buffer(key, **mit))   # solid outline around the group, kept a keyline away from every letter face
                                                        # so an extrusion outline never runs into the next letter (no fused corners)
ring_F = F.difference(F.buffer(-b, **mit))              # solid outline around each letter
face_zone = F.buffer(-(b + key), **mit)
ext_zone = G.buffer(-(b + key), **mit).difference(F.buffer(key, **mit))
# dot lattice at 45 degrees
def lattice(zone):
    minx_, miny_, maxx_, maxy_ = zone.bounds
    pts = []
    n = int(max(gw, gh) / a.pitch) + 4
    c = s = math.sqrt(0.5)
    for i in range(-n, n):
        for j in range(-n, n):
            u, v = i * a.pitch, j * a.pitch
            px_, py_ = u * c - v * s + gw / 2, u * s + v * c + gh / 2
            if minx_ - 1 < px_ < maxx_ + 1 and miny_ - 1 < py_ < maxy_ + 1:
                pt = Point(px_, py_)
                if zone.buffer(-a.dot / 2).contains(pt): pts.append(pt.buffer(a.dot / 2, 12))
    return unary_union(pts) if pts else Polygon()
face = F if a.infill == "fill" else Polygon()       # fill: the whole letter is ink; none: outline only
if a.shadow == "solid": ext = ext_zone
elif a.shadow == "dots": ext = lattice(ext_zone)
else:                                                   # bands: stripes of depth along the sweep
    L = math.hypot(dx, dy); period = a.band + key; stripes = []
    k = 0
    while k * period < 1.0 + 1e-9:
        t0 = k * period / (1.0); t1 = min(t0 + a.band, 1.0)
        if t0 >= 1.0: break
        stripes.append(sweep(F, dx * t1, dy * t1).difference(sweep(F, dx * t0, dy * t0) if t0 > 0 else Polygon()))
        k += 1
    # depth is measured along the sweep in units of the sweep length; scale the period to mm of travel
    stripes = []
    k = 0
    while True:
        d0 = k * period; d1 = d0 + a.band
        if d0 >= L: break
        t0, t1 = d0 / L, min(d1 / L, 1.0)
        outer = sweep(F, dx * t1, dy * t1)
        inner = sweep(F, dx * t0, dy * t0) if t0 > 0 else F
        stripes.append(outer.difference(inner)); k += 1
    ext = unary_union(stripes).intersection(ext_zone)
ink = unary_union([ring_G, ring_F, face, ext])
# drop slivers under the print limit (opening), keep corners sharp
r = a.minf / 2 - 0.005
ink = ink.buffer(r, **mit).buffer(-r, **mit)       # close gaps narrower than the limit
ink = ink.buffer(-r, **mit).buffer(r, **mit)       # then open
ink = ink.intersection(box(0, 0, a.width, a.height))
def fill_pockets(g, amax=0.09):                          # bare pockets under 0.09 mm2 cannot print: fill them
    out = []
    for pg in (g.geoms if hasattr(g, "geoms") else [g]):
        out.append(Polygon(pg.exterior, [i for i in pg.interiors if Polygon(i).area >= amax]))
    return unary_union(out)
ink = fill_pockets(ink)
def drop_fragments(g, lo=0.045, hi=0.4):                 # loose slivers left where an outline was cut (dots are ~0.03 mm2)
    return unary_union([pg for pg in (g.geoms if hasattr(g, "geoms") else [g]) if not (lo < pg.area < hi)])
ink = drop_fragments(ink)

polys = []
for pg in (ink.geoms if hasattr(ink, "geoms") else [ink]):
    if pg.is_empty or pg.area < 0.02: continue
    sc_ = lambda ring: [[x_ * a.ppm, y_ * a.ppm] for x_, y_ in list(ring.coords)[:-1]]
    polys.append({"o": sc_(pg.exterior), "h": [sc_(i) for i in pg.interiors]})
# center the group in the canvas
json.dump({"size": [round(a.width * a.ppm), round(a.height * a.ppm)], "ppm": a.ppm, "polys": polys}, open(a.out, "w"))
print(f"{a.text} infill={a.infill} shadow={a.shadow}: {len(polys)} polygons, ink {ink.area:.1f} mm2")
