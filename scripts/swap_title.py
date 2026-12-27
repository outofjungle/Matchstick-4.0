#!/usr/bin/env python3
"""Put a generated back-silkscreen art footprint on a board (KiCad's python):
   swap_title.py BOARD.kicad_pcb libs/Logo.pretty callisto-title [CX CY] [--out OUT.kicad_pcb]
Removes the old title text (CALLISTO or CALISTO, MATCHSTICK, 0x04 on B.SilkS) and any earlier footprint of the same name, adds the
new one centred at (CX, CY) (default 175.8, 91.0: the title) on the back copper side (KiCad mirrors it, so it reads
correctly from the back), and saves (in place unless --out is given). Close KiCad first."""
import sys, pcbnew
args = sys.argv[1:]
dst = None
if "--out" in args: i = args.index("--out"); dst = args[i + 1]; del args[i:i + 2]
src, lib, name = args[:3]
CX, CY = (float(args[3]), float(args[4])) if len(args) >= 5 else (175.8, 91.0)
dst = dst or src
b = pcbnew.LoadBoard(src)
fp = pcbnew.PCB_IO_KICAD_SEXPR().FootprintLoad(lib, name)
fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(CX), pcbnew.FromMM(CY)))
old_fp = [f for f in b.GetFootprints() if str(f.GetFPID().GetLibItemName()).lower() == name.lower()]
old_tx = [d for d in b.GetDrawings() if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.B_SilkS
          and d.GetText().strip() in ("CALLISTO", "CALISTO", "MATCHSTICK", "0x04")]
b.Add(fp)
fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)       # to B.Cu: F.SilkS shapes become B.SilkS, mirrored
for x in old_fp + old_tx: b.Remove(x)
b.Save(dst)
print(f"{name}: layer {b.GetLayerName(fp.GetLayer())}; removed {len(old_tx)} text item(s) and {len(old_fp)} old title footprint(s)")
