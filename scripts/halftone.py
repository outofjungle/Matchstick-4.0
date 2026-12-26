#!/usr/bin/env python3
"""Silkscreen-safe AM halftone of the cat cut-out (white ink on dark solder mask).

Ink density follows brightness: bright fur -> big dots / solid ink, dark fur -> small
dots / no ink. The screen is the classic cosine spot function on a 45 degree grid, so
dots grow, touch and invert smoothly with no mode-switch artefacts. Afterwards every ink
dot, bare hole and gap is forced to be >= MIN_FEATURE mm (JLC and PCBWay both print
about 0.15 mm; 0.2 mm leaves margin).

usage: halftone.py IMAGE.png OUT_PREFIX --height-mm 29.05 --pitch 0.7
"""
import argparse, math
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--height-mm", type=float, default=29.05)
ap.add_argument("--pitch", type=float, default=0.7, help="dot-grid spacing in mm (45 degree grid)")
ap.add_argument("--min-feature", type=float, default=0.2, help="smallest ink dot / hole / gap in mm")
ap.add_argument("--outline", type=float, default=0.25, help="silhouette outline width in mm (0 = none)")
ap.add_argument("--local-contrast", type=float, default=1.6)
ap.add_argument("--gamma", type=float, default=1.0)
ap.add_argument("--px-per-mm", type=float, default=80.0)
ap.add_argument("--rotate-ccw", action="store_true", help="also write a copy rotated 90 degrees counter-clockwise (image base on the right)")
a = ap.parse_args()
s, m, ppm = a.pitch, a.min_feature, a.px_per_mm
blur = lambda arr, rmm: np.asarray(Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8)).filter(
    ImageFilter.GaussianBlur(radius=max(rmm * ppm, 0.5)))).astype(np.float32) / 255.0

im = Image.open(a.src).convert("RGBA")
bbox = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
im = im.crop(bbox)
H = round(a.height_mm * ppm); W = round(im.width * H / im.height)
im = im.resize((W, H), Image.LANCZOS)
rgba = np.asarray(im).astype(np.float32) / 255.0
mask = blur(rgba[..., 3], 0.08) > 0.5                      # smooth silhouette, drops stray hairs
lum = 0.2126 * rgba[..., 0] + 0.7152 * rgba[..., 1] + 0.0722 * rgba[..., 2]

# fill outside with the cat's mean so the blur does not darken the edge, then boost local contrast
mean = lum[mask].mean(); work = np.where(mask, lum, mean)
tone = work + a.local_contrast * (work - blur(work, 2.5))
v = tone[mask]; lo, hi = np.percentile(v, 2), np.percentile(v, 98)
tone = np.clip((tone - lo) / (hi - lo), 0, 1) ** a.gamma
tone = blur(tone, s * 0.35)

# cosine spot function on a 45 degree lattice: T=0 at dot centres, 1 at cell corners
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
xm, ym = xx / ppm, yy / ppm
c = sn = math.sqrt(0.5)
u = (xm * c + ym * sn) / s; w = (-xm * sn + ym * c) / s
spot = 0.5 - 0.25 * (np.cos(2 * math.pi * u) + np.cos(2 * math.pi * w))
ink = (tone > spot) & mask

def disk(d_mm):
    r = max(1, int(round(d_mm * ppm / 2)))
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return (x * x + y * y) <= r * r
def opening(arr, d_mm): return ndi.binary_opening(arr, structure=disk(d_mm))
# enforce minimum ink feature (opening removes ink specks and necks < m) and minimum gap
# (closing fills bare slivers < m), using round structuring elements
ink = opening(ink, m) & mask
ink = ~opening(~ink, m) & mask

if a.outline > 0:
    inner = ndi.binary_erosion(mask, structure=disk(2 * a.outline))   # disk() takes a diameter, so 2x gives a ring a.outline wide
    ink |= mask & ~inner

out = Image.fromarray((ink * 255).astype(np.uint8), "L").convert("1")
dpi = ppm * 25.4
out.save(a.out + "_ink-white-on-black.png", dpi=(dpi, dpi))
Image.fromarray(((~ink) * 255).astype(np.uint8), "L").convert("1").save(a.out + "_ink-black-on-white.png", dpi=(dpi, dpi))
if a.rotate_ccw:
    r = np.rot90(ink, 1)                                   # 90 degrees counter-clockwise
    Image.fromarray((r * 255).astype(np.uint8), "L").convert("1").save(a.out + "_rot90ccw_ink-white-on-black.png", dpi=(dpi, dpi))
    Image.fromarray(((~r) * 255).astype(np.uint8), "L").convert("1").save(a.out + "_rot90ccw_ink-black-on-white.png", dpi=(dpi, dpi))
# what the eye sees at actual size: average the 1-bit art down to ~12 px/mm
prev = Image.fromarray((ink * 255).astype(np.uint8)).resize((round(W / ppm * 14), round(H / ppm * 14)), Image.BOX)
prev.save(a.out + "_preview-perceived.png")
print(f"{a.out}: {W/ppm:.2f} x {H/ppm:.2f} mm, pitch {s} mm, min feature {m} mm, ink coverage {ink[mask].mean()*100:.0f}% of the cat")
