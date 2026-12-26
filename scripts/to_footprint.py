#!/usr/bin/env python3
"""Trace a 1-bit halftone PNG (white = silkscreen ink) into a KiCad footprint of silkscreen polygons.

Run with KiCad's bundled python (for pcbnew) and the venv's cv2/numpy/PIL on PYTHONPATH:
  PYTHONPATH=<venv>/lib/python3.x/site-packages /Applications/KiCad/KiCad.app/.../python3 to_footprint.py IN.png OUT.pretty NAME
Origin of the footprint = centre of the art, 80 px/mm assumed unless the PNG carries dpi.
"""
import sys, numpy as np, cv2
from PIL import Image
import pcbnew

src, lib, name = sys.argv[1:4]
img = Image.open(src); dpi = img.info.get("dpi", (2032, 2032))[0]; ppm = dpi / 25.4
ink = (np.asarray(img.convert("L")) > 127).astype(np.uint8)
h, w = ink.shape
F = pcbnew.FromMM
def chain(cnt):
    pts = cv2.approxPolyDP(cnt, 0.7, True)[:, 0, :]          # 0.7 px = ~0.009 mm
    lc = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in pts:
        lc.Append(F((x + 0.5 - w / 2) / ppm), F((y + 0.5 - h / 2) / ppm))
    lc.SetClosed(True); return lc, len(pts)

cnts, hier = cv2.findContours(ink, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
hier = hier[0]
ps = pcbnew.SHAPE_POLY_SET(); nv = 0; nout = 0; nhole = 0
for i, c in enumerate(cnts):
    if hier[i][3] != -1 or len(c) < 4: continue                 # outer contours only (parent == -1)
    lc, n = chain(c)
    if n < 3: continue
    idx = ps.AddOutline(lc); nv += n; nout += 1
    ch = hier[i][2]
    while ch != -1:                                             # its holes
        if len(cnts[ch]) >= 4:
            hl, n2 = chain(cnts[ch])
            if n2 >= 3: ps.AddHole(hl, idx); nv += n2; nhole += 1
        ch = hier[ch][0]
ps.Fracture()
fp = pcbnew.FOOTPRINT(pcbnew.BOARD())
fp.SetFPID(pcbnew.LIB_ID("Logo", name))
fp.SetReference("REF**"); fp.SetValue(name)
for fld in (fp.Reference(), fp.Value()):
    fld.SetLayer(pcbnew.F_Fab); fld.SetVisible(False)
fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM)
fp.SetLibDescription(f"Halftone silkscreen art {w/ppm:.2f} x {h/ppm:.2f} mm, 0.2 mm minimum feature; see docs/cat-halftone")
for k in range(ps.OutlineCount()):
    one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(ps.Outline(k))
    sh = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_POLY)
    sh.SetPolyShape(one); sh.SetLayer(pcbnew.F_SilkS); sh.SetWidth(0); sh.SetFilled(True)
    fp.Add(sh)
import os; os.makedirs(lib, exist_ok=True)
io = pcbnew.PCB_IO_MGR.PluginFind(pcbnew.PCB_IO_MGR.KICAD_SEXPR)
io.FootprintSave(lib, fp)
print(f"{name}: {w/ppm:.2f} x {h/ppm:.2f} mm, {nout} ink shapes, {nhole} holes, {nv} vertices, {ps.OutlineCount()} fractured polygons")
