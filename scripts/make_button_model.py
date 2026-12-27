#!/usr/bin/env python3
"""Generate the simplified 3D model of the SparkFun COM-08720 SMD tact switch (CadQuery):
  make_button_model.py OUT.step

Original work for this project. Dimensions are taken from the manufacturer's public dimensional drawing
(https://cdn.sparkfun.com/assets/2/7/d/f/0/SMD-Button.pdf, KPT-1187B): body 5.2 x 5.2 mm, 6.4 mm across the leads,
body 1.2 mm high, 1.6 mm to the top of the 2.2 mm plunger, 3.7 mm ring around it, four gull-wing leads whose land
pattern (pads at x = +/-3.1, y = +/-1.85) matches libs/SparkFun.pretty/SparkFun_COM-08720. The look (steel cover with chamfered corners, brass plunger,
black plastic base below the cover, side claws, gull-wing leads) follows the manufacturer's product photos. Corner chamfers and lead
sizes are approximate. Frame = the footprint's: origin at the centre, board face at z = 0."""
import sys, cadquery as cq

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

base = box(-2.4, 2.4, -2.4, 2.4, 0.1, 0.75).edges("|Z").chamfer(0.7)       # black plastic base
cover = box(-2.6, 2.6, -2.6, 2.6, 0.75, 1.2).edges("|Z").chamfer(0.7)    # steel cover
claws = box(-2.7, -2.5, -0.5, 0.5, 0.35, 1.0).union(box(2.5, 2.7, -0.5, 0.5, 0.35, 1.0))
body = cover.union(claws)
ring = cq.Workplane("XY").circle(1.85).extrude(0.1).translate((0, 0, 1.2))
cap = cq.Workplane("XY").circle(1.1).extrude(0.3).translate((0, 0, 1.3))
leads = None
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, x1 = sorted((sx * 2.3, sx * 3.2))
        y = sy * 1.85
        foot = box(x0, x1, y - 0.4, y + 0.4, 0.0, 0.2)
        riser = box(*sorted((sx * 2.3, sx * 2.6)), y - 0.4, y + 0.4, 0.0, 0.8)
        piece = foot.union(riser)
        leads = piece if leads is None else leads.union(piece)

asm = cq.Assembly(name="SparkFun_COM-08720")
for name, shape, rgb in (("base", base, (0.015, 0.015, 0.02)), ("cover", body.union(ring), (0.2, 0.2, 0.22)),
                         ("plunger", cap, (0.4, 0.31, 0.03)), ("leads", leads, (0.22, 0.22, 0.24))):
    asm.add(shape, name=name, color=cq.Color(*rgb))   # KiCad's viewer lifts STEP colours (metals especially), so they are stored dark
asm.save(sys.argv[1], "STEP")
print("wrote", sys.argv[1])
