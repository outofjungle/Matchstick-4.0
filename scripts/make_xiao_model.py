#!/usr/bin/env python3
"""Generate the simplified 3D model of the Seeed Studio XIAO ESP32-C6 module used for the 3D previews (CadQuery):
  make_xiao_model.py OUT.step

Original work for this project, not derived from any third-party CAD file. It uses only
  - the geometry of this project's own footprint (libs/Seeed_SMD.pretty/XIAO_ESP32C6): 17.8 x 21 mm body, 14 castellated
    pads on a 2.54 mm pitch at x = +/-8.9, USB-C envelope 9.0 mm wide that overhangs the body by 1.55 mm at -Y,
  - the outline of a USB Type-C receptacle (about 8.94 mm wide, 3.2 mm high),
  - the layout read off Seeed's public top-view product image (scaled from the known 17.8 mm board width): RF shield about
    12.6 x 10.4 mm, centred across the board and shifted 1.5 mm toward the antenna end; u.FL connector at the antenna end,
    left of centre; ceramic antenna about 6.3 x 1.9 mm to the right of it; two small buttons at the USB-C end corners;
    and, from Seeed's back-side product photo, the test-point grid, square pad and BAT pads on the face that sits on the board.
    Positions and sizes are APPROXIMATE (enough to show the module in a preview and check clearances); heights are guesses.
    Do not take mechanical dimensions from this model.
Frame = the footprint's: origin at the module centre, USB-C toward -Y, antenna end toward +Y, board face at z = 0,
components toward +z (KiCad flips the model for a footprint on B.Cu)."""
import sys, cadquery as cq

W, L, T = 17.8, 21.0, 1.0                     # body width (x), length (y), PCB thickness (z)
PITCH, NPADS = 2.54, 7

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

pcb = cq.Workplane("XY").box(W, L, T, centered=(True, True, False)).edges("|Z").fillet(1.2)
gold = None
for sx in (-1, 1):
    for i in range(NPADS):
        y = (i - 3) * PITCH
        hole = cq.Workplane("XY").circle(0.55).extrude(T).translate((sx * W / 2, y, 0))
        sleeve = (cq.Workplane("XY").circle(0.55).circle(0.48).extrude(T).translate((sx * W / 2, y, 0))
                  .intersect(box(-W / 2, W / 2, -L / 2, L / 2, 0, T)))
        land = box(min(sx * (W / 2 - 2.2), sx * W / 2), max(sx * (W / 2 - 2.2), sx * W / 2), y - 0.85, y + 0.85, T, T + 0.04)
        land = land.edges("|Z").edges(cq.selectors.BoxSelector((sx * (W / 2 - 2.4), y - 2, T - 1), (sx * (W / 2 - 2.0), y + 2, T + 1))).fillet(0.8)
        land = land.cut(cq.Workplane("XY").circle(0.55).extrude(T + 1).translate((sx * W / 2, y, -0.5)))   # keep the half-hole open
        pcb = pcb.cut(hole)
        piece = sleeve.union(land)
        gold = piece if gold is None else gold.union(piece)

shield = box(-6.35, 6.35, -3.5, 6.5, T, T + 1.7).edges("|Z").fillet(0.3)
usb = box(-4.5, 4.5, -12.05, -4.75, T, T + 3.2).edges("|Y").fillet(1.5)   # stadium profile seen along the insertion axis (Y)
cavity = box(-3.7, 3.7, -12.05, -9.0, T + 0.55, T + 2.65).edges("|Y").fillet(0.5)
usb = usb.cut(cavity)
tongue = box(-3.0, 3.0, -11.4, -9.2, T + 1.35, T + 1.85)
ufl = box(-5.8, -3.0, 7.4, 10.2, T, T + 1.25)
antenna = box(0.45, 6.05, 8.1, 10.0, T, T + 0.9)
antenna_caps = box(-0.15, 0.45, 8.1, 10.0, T, T + 0.9).union(box(6.05, 6.65, 8.1, 10.0, T, T + 0.9))
buttons = box(-7.35, -5.65, -10.4, -8.9, T, T + 0.6).union(box(5.65, 7.35, -10.4, -8.9, T, T + 0.6))

# Back face (the one that sits on the board), after Seeed's back-side photo: 2 x 4 test points, one square pad, two BAT pads.
back = None
for cx in (-1.03, 1.03):
    for k in range(4):
        d = cq.Workplane("XY").circle(0.5).extrude(0.03).translate((cx, -6.6 + k * 2.6, 0))
        back = d if back is None else back.union(d)
back = back.union(box(-5.4, -4.4, 0.6, 1.6, 0, 0.03)).union(box(-2.0, -1.0, 3.7, 5.5, 0, 0.03)).union(box(1.0, 2.0, 3.7, 5.5, 0, 0.03))
asm = cq.Assembly(name="XIAO_ESP32C6")
PARTS = (("pcb", pcb, (0.004, 0.004, 0.006)), ("pads", gold, (0.42, 0.28, 0.04)), ("back_pads", back, (0.42, 0.28, 0.04)),
         ("shield", shield, (0.52, 0.52, 0.52)), ("usb_c", usb, (0.36, 0.36, 0.42)), ("usb_c_tongue", tongue, (0.03, 0.03, 0.03)),
         ("ufl", ufl, (0.2, 0.2, 0.22)), ("antenna", antenna, (0.34, 0.34, 0.32)), ("antenna_caps", antenna_caps, (0.2, 0.2, 0.22)),
         ("buttons", buttons, (0.22, 0.22, 0.24)))
for name, shape, rgb in PARTS:
    asm.add(shape, name=name, color=cq.Color(*rgb))   # KiCad's viewer lifts STEP colours (metals especially), so they are stored dark
asm.save(sys.argv[1], "STEP")
print("wrote", sys.argv[1])
