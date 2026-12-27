#!/usr/bin/env python3
"""Generate the half-sunburst silkscreen art as a KiCad footprint (F.SilkS polygons).

Run with KiCad's bundled python:  python3 make_sunburst.py BOARD.kicad_pcb OUT.pretty
Wavy rays swirl out in all directions from the cat's nose, are clipped to the board
(inset), and knocked out around every other footprint (pads, silk, text), the cat and the mounting holes.
Background style is chosen with the STYLE environment variable: wavy (default), rays, groovy, spiral.
Every ink and gap feature is meant to be >= 0.15 mm, the JLCPCB standard silkscreen limit; compose_and_trace.py
enforces it on the final bitmap and check_min_feature.py verifies the finished footprint.
"""
import sys, math, os
import pcbnew
F, mm = pcbnew.FromMM, pcbnew.ToMM
board_path, lib = sys.argv[1:3]
SIDE = sys.argv[3] if len(sys.argv) > 3 else 'F'      # F = front silkscreen, B = back silkscreen (footprint stays on F.Cu, its polygons are drawn on B.SilkS)
PADS_ONLY = bool(os.environ.get('PADS_ONLY'))   # knock out only pads/holes (not whole part outlines/text), for the single-image version
DUMP = os.environ.get('DUMP')                    # write the ink polygons (board mm, with holes) to this JSON file
SIDE_CU = pcbnew.F_Cu if SIDE == 'F' else pcbnew.B_Cu
ORIGIN = (190.30, 100.47)     # ray focus: the cat's nose (from the halftone image; art spans x 180.62..197.17, y 94.34..114.56)
# Background styles. Each is N repeating "arms" around ORIGIN; WEDGES are the ink parts of one period (fractions
# of the period, the rest is bare). The angle of every edge at radius r (mm) is shifted by
#   SWAY*sin(2*pi*r/WAVELEN) + TWIST*r + LOGTWIST*ln(r/R0)      (degrees)
# so arms wiggle (SWAY), spiral linearly (TWIST) or spiral logarithmically (LOGTWIST) but keep constant angular width.
STYLES = {
    "wavy":   dict(n=30, wedges=[(0.0, 0.5)], sway=22.0, wavelen=34.0, twist=0.0, logtwist=0.0),    # wavy starburst (the one on the board)
    "rays":   dict(n=36, wedges=[(0.0, 0.5)], sway=0.0,  wavelen=34.0, twist=0.0, logtwist=0.0),    # straight retro sunburst
    "groovy": dict(n=22, wedges=[(0.0, 0.37), (0.56, 0.69)], sway=20.0, wavelen=16.0, twist=5.0, logtwist=0.0),  # wide arm + thin line, wavy and twisting
    "spiral": dict(n=12, wedges=[(0.0, 0.5)], sway=0.0,  wavelen=34.0, twist=0.0, logtwist=105.0),  # logarithmic spiral
}
STYLE = os.environ.get('STYLE', 'wavy')
ST = STYLES[STYLE]
PHASE = 0.0
R0, R1 = 3.0, 60.0            # ray start radius and overshoot length
EDGE_INSET, KO_MARGIN, CAT_MARGIN = 0.6, 0.5, 1.0
b = pcbnew.LoadBoard(board_path)

def poly(pts):
    lc = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in pts: lc.Append(F(x), F(y))
    lc.SetClosed(True); return lc
def rect(l, t, r, bt, m):
    return poly([(l - m, t - m), (r + m, t - m), (r + m, bt + m), (l - m, bt + m)])

# rays: a full 360 degree fan around ORIGIN (see STYLES above)
rays = pcbnew.SHAPE_POLY_SET()
k = 0
step = 0.1
nr = int((R1 - R0) / step) + 1
period = 360.0 / ST["n"]
def offset(r):
    return (ST["sway"] * math.sin(2 * math.pi * r / ST["wavelen"] + PHASE) + ST["twist"] * r
            + ST["logtwist"] * math.log(r / R0))
for i in range(ST["n"]):
    base = i * period
    for f0, f1 in ST["wedges"]:
        L, Rr = [], []
        for j in range(nr):
            r = R0 + j * step
            d = offset(r)
            for ang, lst in ((base + f0 * period + d, L), (base + f1 * period + d, Rr)):
                t = math.radians(ang); lst.append((ORIGIN[0] + r * math.cos(t), ORIGIN[1] + r * math.sin(t)))
        rays.AddOutline(poly(L + Rr[::-1])); k += 1
rays.Simplify()

# board outline (rectangle with rounded corners, take its bbox) inset
# outline extents from the Edge.Cuts segment endpoints (BOX2I calls on drawings abort in this build)
xs, ys = [], []
for d in b.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts:
        for p in (d.GetStart(), d.GetEnd()): xs.append(mm(p.x)); ys.append(mm(p.y))
el, er, et, eb = min(xs), max(xs), min(ys), max(ys)
clip = pcbnew.SHAPE_POLY_SET(); clip.AddOutline(rect(el, et, er, eb, -EDGE_INSET))
rays.BooleanIntersection(clip)

ko = pcbnew.SHAPE_POLY_SET()
cat = None; cat_sil = None
for f in b.GetFootprints():
    name = str(f.GetFPID().GetLibItemName()).lower()
    if "starburst" in name or "sunburst" in name:    # the finished art itself: ignore it
        continue
    if "callisto" in name or "cat1" in name:         # the cat-only footprint (see scripts/README.md): its silhouette sets the gap
        cat = f
        continue
    if f.GetLayer() != SIDE_CU:              # parts on the other side have nothing on this silk layer
        for p in f.Pads():
            if p.HasHole():
                pb = p.GetBoundingBox(); ko.AddOutline(rect(mm(pb.GetLeft()), mm(pb.GetTop()), mm(pb.GetRight()), mm(pb.GetBottom()), KO_MARGIN))
        continue
    if not PADS_ONLY:
        bb = f.GetBoundingBox(True)
        ko.AddOutline(rect(mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()), KO_MARGIN))
    for p in f.Pads():                      # pads that stick out of the footprint box (castellated, etc.)
        pb = p.GetBoundingBox()
        ko.AddOutline(rect(mm(pb.GetLeft()), mm(pb.GetTop()), mm(pb.GetRight()), mm(pb.GetBottom()), KO_MARGIN))
if cat is not None:                          # solid silhouette of the cat art, grown by CAT_MARGIN
    sil = pcbnew.SHAPE_POLY_SET()
    for g in cat.GraphicalItems():
        if g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_POLY:
            ps = g.GetPolyShape(); ps.Unfracture()
            for i in range(ps.OutlineCount()):
                o = pcbnew.SHAPE_POLY_SET(); o.AddOutline(ps.Outline(i)); sil.BooleanAdd(o)
    # tight silhouette: fuse the art pieces (0.15 mm closing only), keep outer outlines, no hull-like smoothing
    sil.Inflate(F(0.15), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(0.02), False)
    sil.Deflate(F(0.15), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(0.02))
    filled = pcbnew.SHAPE_POLY_SET()
    for i in range(sil.OutlineCount()): filled.AddOutline(sil.Outline(i))
    cat_sil = pcbnew.SHAPE_POLY_SET(filled)             # the cat's true outline
    gap = pcbnew.SHAPE_POLY_SET(filled)                 # clear gap CAT_MARGIN (1 mm) around the outline
    gap.Inflate(F(CAT_MARGIN), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(0.05), False)
    ko.BooleanAdd(gap)
rays.BooleanSubtract(ko)
rays.Simplify()

# drop slivers of solid ray: pieces thinner than 0.5 mm
solid = pcbnew.SHAPE_POLY_SET()
for i in range(rays.OutlineCount()):
    o = pcbnew.SHAPE_POLY_SET(); o.AddOutline(rays.Outline(i))
    for h in range(rays.HoleCount(i)): o.AddHole(rays.Hole(i, h), 0)
    bb = o.BBox()
    if min(mm(bb.GetWidth()), mm(bb.GetHeight())) < 0.5: continue
    solid.BooleanAdd(o)

# ---- halftone transition next to the cat: the rays start as small dots, grow, invert into solid ink with
# shrinking bare holes, and become fully solid HT_BANDS*HT_BAND_W mm away from the cat silhouette.
# Dot lattice: 45 degrees, pitch HT_PITCH; every dot, hole, gap and web stays >= 0.15 mm
# (smallest dot or hole is 2*0.08 = 0.16 mm; largest dot leaves 0.5 - 2*0.175 = 0.15 mm gap; smallest web 0.5 - 2*0.16 = 0.18 mm).
HT_PITCH, HT_BAND_W = 0.5, 0.5
R_DOT = [0.08, 0.105, 0.13, 0.155, 0.175]   # ink-dot radii, band 0 (next to the cat) outward
R_HOLE = [0.16, 0.13, 0.105, 0.08]          # bare-hole radii in solid ink, continuing outward
NB = len(R_DOT) + len(R_HOLE)
def circle(cx, cy, r, n=32):
    return poly([(cx + r * math.cos(2 * math.pi * q / n), cy + r * math.sin(2 * math.pi * q / n)) for q in range(n)])
if cat_sil is not None:
    infl = [pcbnew.SHAPE_POLY_SET(cat_sil)]
    infl[0].Inflate(F(CAT_MARGIN), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(0.05), False)
    for k in range(NB):
        g = pcbnew.SHAPE_POLY_SET(cat_sil); g.Inflate(F(CAT_MARGIN + HT_BAND_W * (k + 1)), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, F(0.05), False)
        infl.append(g)
    near = pcbnew.SHAPE_POLY_SET(solid); near.BooleanIntersection(infl[NB])
    far = pcbnew.SHAPE_POLY_SET(solid); far.BooleanSubtract(infl[NB])
    bands = []
    for k in range(NB):
        bd = pcbnew.SHAPE_POLY_SET(infl[k + 1]); bd.BooleanSubtract(infl[k]); bands.append(bd)
    c45 = s45 = math.sqrt(0.5)
    dots, holes = pcbnew.SHAPE_POLY_SET(), pcbnew.SHAPE_POLY_SET()
    hole_zone = pcbnew.SHAPE_POLY_SET()
    for k in range(len(R_DOT), NB): hole_zone.BooleanAdd(bands[k])
    for i in range(-120, 121):
        for j in range(-120, 121):
            for off, isdot in ((0.0, True), (0.5, False)):
                x = ORIGIN[0] + ((i + off) * c45 - (j + off) * s45) * HT_PITCH
                y = ORIGIN[1] + ((i + off) * s45 + (j + off) * c45) * HT_PITCH
                if not (el < x < er and et < y < eb): continue
                pt = pcbnew.VECTOR2I(F(x), F(y))
                for k in range(NB):
                    if bands[k].Contains(pt):
                        if isdot and k < len(R_DOT): dots.AddOutline(circle(x, y, R_DOT[k]))
                        if (not isdot) and k >= len(R_DOT): holes.AddOutline(circle(x, y, R_HOLE[k - len(R_DOT)]))
                        break
    dots.Simplify(); holes.Simplify()
    part_a = pcbnew.SHAPE_POLY_SET(near); part_a.BooleanIntersection(dots)
    part_b = pcbnew.SHAPE_POLY_SET(near); part_b.BooleanIntersection(hole_zone); part_b.BooleanSubtract(holes)
    out = pcbnew.SHAPE_POLY_SET(far); out.BooleanAdd(part_a); out.BooleanAdd(part_b)
    out.Simplify()
    # drop specks smaller than 0.15 mm in both directions (clipped dot fragments)
    keep = pcbnew.SHAPE_POLY_SET()
    for i in range(out.OutlineCount()):
        o = pcbnew.SHAPE_POLY_SET(); o.AddOutline(out.Outline(i))
        for h in range(out.HoleCount(i)): o.AddHole(out.Hole(i, h), 0)
        bb = o.BBox()
        if max(mm(bb.GetWidth()), mm(bb.GetHeight())) < 0.15: continue
        keep.BooleanAdd(o)
    out = keep
else:
    out = solid
if DUMP:
    import json
    dump = []
    for i in range(out.OutlineCount()):
        dump.append({"o": [[mm(pt.x), mm(pt.y)] for pt in [out.Outline(i).CPoint(q) for q in range(out.Outline(i).PointCount())]],
                     "h": [[[mm(pt.x), mm(pt.y)] for pt in [out.Hole(i, h).CPoint(q) for q in range(out.Hole(i, h).PointCount())]] for h in range(out.HoleCount(i))]})
    json.dump({"board": [el, et, er, eb], "polys": dump}, open(DUMP, "w"))
out.Fracture()

cx, cy = (el + er) / 2, (et + eb) / 2       # footprint origin = board centre, so coordinates stay small
fp = pcbnew.FOOTPRINT(pcbnew.BOARD()); name = "Sunburst_BoardWide_SilkScreen" + ("" if SIDE == "F" else "_Back")
fp.SetFPID(pcbnew.LIB_ID("Logo", name)); fp.SetReference("REF**"); fp.SetValue(name)
for t in (fp.Reference(), fp.Value()): t.SetLayer(pcbnew.F_Fab); t.SetVisible(False)
fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM)
fp.SetLibDescription("Background rays, F.SilkS; generated by scripts/make_sunburst.py for this board only")
n = 0
for i in range(out.OutlineCount()):
    one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(out.Outline(i))
    for h in range(out.HoleCount(i)): one.AddHole(out.Hole(i, h), 0)
    one.Move(pcbnew.VECTOR2I(-F(cx), -F(cy)))
    sh = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_POLY); sh.SetPolyShape(one)
    sh.SetLayer(pcbnew.F_SilkS if SIDE == 'F' else pcbnew.B_SilkS); sh.SetWidth(0); sh.SetFilled(True); fp.Add(sh); n += 1
os.makedirs(lib, exist_ok=True)
pcbnew.PCB_IO_KICAD_SEXPR().FootprintSave(lib, fp)
print(f"{STYLE}: {name}: {ST['n']} arms -> {n} ink pieces, origin offset ({cx:.3f}, {cy:.3f}); board x {el:.2f}..{er:.2f} y {et:.2f}..{eb:.2f}; cat knockout {'yes' if cat else 'NO'}")
