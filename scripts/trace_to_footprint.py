#!/usr/bin/env python3
"""Build a silkscreen footprint from the contour JSON (KiCad's python):
   trace_to_footprint.py TRACE.json OUT.pretty NAME CX CY [DESCRIPTION]"""
import sys, json, os, pcbnew
tj, lib, name, cx, cy = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
d = json.load(open(tj)); W, H = d["size"]; ppm = d["ppm"]; F = pcbnew.FromMM
def chain(pts):
    lc = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in pts: lc.Append(F((x + 0.5 - W / 2) / ppm), F((y + 0.5 - H / 2) / ppm))
    lc.SetClosed(True); return lc
fp = pcbnew.FOOTPRINT(pcbnew.BOARD()); fp.SetFPID(pcbnew.LIB_ID("Logo", name)); fp.SetReference("REF**"); fp.SetValue(name)
for t in (fp.Reference(), fp.Value()): t.SetLayer(pcbnew.F_Fab); t.SetVisible(False)
fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM)
fp.SetLibDescription(sys.argv[6] if len(sys.argv) > 6 else "Cat halftone + wavy starburst, front silkscreen, whole board; see scripts/")
n = 0
for q in d["polys"]:
    ps = pcbnew.SHAPE_POLY_SET(); i = ps.AddOutline(chain(q["o"]))
    for h in q["h"]: ps.AddHole(chain(h), i)
    ps.Fracture()
    for k in range(ps.OutlineCount()):                  # Fracture can return several outlines; fp_poly holds exactly one each
        one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(ps.Outline(k))
        sh = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_POLY); sh.SetPolyShape(one); sh.SetLayer(pcbnew.F_SilkS); sh.SetWidth(0); sh.SetFilled(True); fp.Add(sh); n += 1
os.makedirs(lib, exist_ok=True); pcbnew.PCB_IO_KICAD_SEXPR().FootprintSave(lib, fp); print(name, n, "polygons")
