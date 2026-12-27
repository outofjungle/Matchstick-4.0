#!/usr/bin/env python3
"""Replace the back-silkscreen title on a board with a callisto-title-* footprint (KiCad's python):
   swap_title.py BOARD.kicad_pcb libs/Logo.pretty callisto-title [OUT.kicad_pcb]
Removes the old title text (CALLISTO, MATCHSTICK, 0x04 on B.SilkS) and any earlier callisto-title-* footprint, adds the
new one centred at (175.8, 91.0) on the back copper side (KiCad mirrors it, so it reads correctly from the back),
and saves (in place unless OUT is given). Close KiCad first."""
import sys, pcbnew
src, lib, name = sys.argv[1:4]
dst = sys.argv[4] if len(sys.argv) > 4 else src
CX, CY = 175.8, 91.0
b = pcbnew.LoadBoard(src)
fp = pcbnew.PCB_IO_KICAD_SEXPR().FootprintLoad(lib, name)
fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(CX), pcbnew.FromMM(CY)))
old_fp = [f for f in b.GetFootprints() if "callisto-title" in str(f.GetFPID().GetLibItemName()).lower()]
old_tx = [d for d in b.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.B_SilkS
          and d.GetText().strip() in ("CALLISTO", "MATCHSTICK", "0x04")]
b.Add(fp)
fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)       # to B.Cu: F.SilkS shapes become B.SilkS, mirrored
for x in old_fp + old_tx: b.Remove(x)
b.Save(dst)
print(f"{name}: layer {b.GetLayerName(fp.GetLayer())}; removed {len(old_tx)} text item(s) and {len(old_fp)} old title footprint(s)")
