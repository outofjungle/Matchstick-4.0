#!/usr/bin/env python3
"""Measure the narrowest ink and the narrowest bare gap in a silkscreen-art footprint.

usage (venv python with Pillow/numpy/opencv): check_min_feature.py FOOTPRINT.kicad_mod [LIMIT_MM] [PPM]

Rasterises every F.SilkS polygon of the footprint at PPM pixels/mm (default 160), then removes ink narrower than
LIMIT_MM (morphological opening) and fills gaps narrower than LIMIT_MM (closing). What changes is a violation.
LIMIT_MM defaults to 0.15 (JLCPCB standard silkscreen line width / spacing). The test uses a disk 0.01 mm smaller than
the limit so rasterising and polygon simplification do not raise false alarms.
Where two round dots or holes nearly touch, the pinch point itself is always narrower than any limit (a cusp or a
wedge-shaped crevice); these are tiny and harmless, because printed ink bleeds shut there. So a spot only counts as a
violation when it is at least MIN_SPOT_MM2 (0.03 mm^2, about 1.7 x limit^2) in area, i.e. a real narrow strip or channel.
Exit code 1 if any such violation is found.
"""
import re, sys
import numpy as np, cv2
from PIL import Image, ImageDraw

path = sys.argv[1]
limit = float(sys.argv[2]) if len(sys.argv) > 2 else 0.15
ppm = float(sys.argv[3]) if len(sys.argv) > 3 else 160.0
TOL = 0.01
MIN_SPOT_MM2 = 0.03
text = open(path).read()
polys = re.findall(r"\(fp_poly\s+\(pts\s+((?:\(xy [-\d.e]+ [-\d.e]+\)\s*)+)\)", text)
allpts = [[(float(x), float(y)) for x, y in re.findall(r"\(xy ([-\d.e]+) ([-\d.e]+)\)", p)] for p in polys]
xs = [x for pts in allpts for x, _ in pts]; ys = [y for pts in allpts for _, y in pts]
X0, Y0 = min(xs) - 0.5, min(ys) - 0.5                   # canvas = footprint bounding box plus a margin
W, H = round((max(xs) - X0 + 0.5) * ppm), round((max(ys) - Y0 + 0.5) * ppm)
img = Image.new("L", (W, H), 0); g = ImageDraw.Draw(img)
for pts in allpts:
    g.polygon([((x - X0) * ppm, (y - Y0) * ppm) for x, y in pts], fill=255)
ink = (np.asarray(img) > 127).astype(np.uint8)

d = max(3, int(round((limit - TOL) * ppm))) | 1   # odd size: an even OpenCV kernel is asymmetric and shifts edges
ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d))
pad = d
ink_p = np.pad(ink, pad)                                # pad so features at the image edge are not cut
thin_ink = ink_p & (1 - cv2.morphologyEx(ink_p, cv2.MORPH_OPEN, ker))
thin_gap = cv2.morphologyEx(ink_p, cv2.MORPH_CLOSE, ker) & (1 - ink_p)
bad = 0
for name, m in (("ink narrower than limit", thin_ink), ("gap narrower than limit", thin_gap)):
    n, _, stats, cent = cv2.connectedComponentsWithStats(m, connectivity=8)
    areas = [s[cv2.CC_STAT_AREA] / ppm ** 2 for s in stats[1:]]
    real = [a for a in areas if a >= MIN_SPOT_MM2]
    print(f"{name}: {len(real)} violations (spots >= {MIN_SPOT_MM2} mm2); {len(areas)} pinch points, largest {max(areas, default=0):.4f} mm2")
    for s, c in zip(stats[1:], cent[1:]):                # say where each real violation is (footprint coordinates, mm)
        if s[cv2.CC_STAT_AREA] / ppm ** 2 >= MIN_SPOT_MM2:
            print(f"  at ({(c[0] - pad) / ppm + X0:.2f}, {(c[1] - pad) / ppm + Y0:.2f}) mm, {s[cv2.CC_STAT_AREA] / ppm ** 2:.3f} mm2")
    if real: bad = 1
print(f"{path}: {len(polys)} polygons, ink {ink.sum() / ppm ** 2:.1f} mm2, limit {limit} mm -> {'FAIL' if bad else 'PASS'}")
sys.exit(bad)
