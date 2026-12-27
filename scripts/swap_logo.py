#!/usr/bin/env python3
"""Replace the front silkscreen art on a board with another callisto-* footprint (KiCad's python):
   swap_logo.py BOARD.kicad_pcb libs/Logo.pretty callisto-wavy [OUT.kicad_pcb]
Removes every footprint whose name contains "callisto" or "starburst" (but not the back title, callisto-title), adds the new one at the board centre
(186.025, 104.5), front side, and saves (in place unless OUT is given). Close KiCad first."""
import sys, pcbnew
src, lib, name = sys.argv[1:4]
dst = sys.argv[4] if len(sys.argv) > 4 else src
b = pcbnew.LoadBoard(src)
fp = pcbnew.PCB_IO_KICAD_SEXPR().FootprintLoad(lib, name)
fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(186.025), pcbnew.FromMM(104.5)))
old = [f for f in b.GetFootprints() if any(k in str(f.GetFPID().GetLibItemName()).lower() for k in ("callisto", "starburst")) and "title" not in str(f.GetFPID().GetLibItemName()).lower()]
b.Add(fp)
for f in old: b.Remove(f)
b.Save(dst)
print(f"replaced {len(old)} footprint(s) with {name} in {dst}")
