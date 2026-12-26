#!/usr/bin/env python3
"""Compose cat bitmap + ray polygons into one board-sized 1-bit image and trace it into contour JSON.
usage (venv python with Pillow/numpy/opencv): compose_and_trace.py RAYS.json CAT_rot90ccw_white-on-black.png OUT_PREFIX
Environment: PPM (pixels per mm, default 80; must equal --px-per-mm used for the cat bitmap in halftone.py),
MIN_MM (default 0: no cleanup; e.g. 0.15 removes ink and gaps narrower than that from the merged image).
Then build the footprint with trace_to_footprint.py (KiCad's python)."""
import json, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageChops
rays_json, cat_png, out = sys.argv[1:4]
# RAYS.json may be "none" to trace the cat alone (used to make the temporary cat footprint make_sunburst.py needs)
d = {"board": [166.05, 87.5, 206.0, 121.5], "polys": []} if rays_json == "none" else json.load(open(rays_json))
import os
el, et, er, eb = d["board"]; PPM = float(os.environ.get("PPM", 80)); MIN_MM = float(os.environ.get("MIN_MM", 0))
W, H = round((er - el) * PPM), round((eb - et) * PPM)
px = lambda p: ((p[0] - el) * PPM, (p[1] - et) * PPM)
SS = 2 if PPM <= 80 else 1; big = Image.new("L", (W * SS, H * SS), 0); g = ImageDraw.Draw(big)
for q in d["polys"]:
    g.polygon([(x * SS, y * SS) for x, y in map(px, q["o"])], fill=255)
    for h in q["h"]: g.polygon([(x * SS, y * SS) for x, y in map(px, h)], fill=0)
canvas = big.resize((W, H), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0)
cat = Image.open(cat_png).convert("L")
layer = Image.new("L", canvas.size, 0)          # lighter(): merge ink only, never paste the cat's black background box over the rays
layer.paste(cat, (round((188.895 - el) * PPM - cat.width / 2), round((104.5 - et) * PPM - cat.height / 2)))
canvas = ImageChops.lighter(canvas, layer)
ink = (np.asarray(canvas) > 127).astype(np.uint8)
if MIN_MM > 0:      # drop ink and close gaps narrower than MIN_MM (2 px tolerance for rasterising)
    kd = max(3, int(round(MIN_MM * PPM)) - 2) | 1      # odd size: an even OpenCV kernel is asymmetric and shifts edges
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kd, kd))
    ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, ker)      # fill gaps that are too narrow first,
    ink = cv2.morphologyEx(ink, cv2.MORPH_OPEN, ker)       # then drop ink that is too narrow (last, so no thin ink cusps survive)
Image.fromarray(ink * 255).save(out + "_composite.png")
cnts, hier = cv2.findContours(ink, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); hier = hier[0]
def simp(c): return [[float(x), float(y)] for x, y in cv2.approxPolyDP(c, 0.009 * PPM, True)[:, 0, :]]
polys = []
for i, c in enumerate(cnts):
    if hier[i][3] != -1 or len(c) < 4: continue
    holes = []; ch = hier[i][2]
    while ch != -1:
        if len(cnts[ch]) >= 4: holes.append(simp(cnts[ch]))
        ch = hier[ch][0]
    polys.append({"o": simp(c), "h": holes})
json.dump({"size": [W, H], "ppm": PPM, "board": d["board"], "polys": polys}, open(out + "_trace.json", "w"))
print(W, H, "ink polys", len(polys))
