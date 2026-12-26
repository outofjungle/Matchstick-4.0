#!/usr/bin/env python3
"""Add a footprint from a .pretty library to a copy of a board (KiCad's python):
   place_footprint.py BOARD_IN.kicad_pcb LIB.pretty FOOTPRINT_NAME X_MM Y_MM BOARD_OUT.kicad_pcb
Used to drop the temporary cat-only footprint onto a scratch copy of the board for make_sunburst.py."""
import sys, pcbnew
src, lib, name, x, y, dst = sys.argv[1:7]
b = pcbnew.LoadBoard(src)
fp = pcbnew.PCB_IO_KICAD_SEXPR().FootprintLoad(lib, name)
fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(float(x)), pcbnew.FromMM(float(y))))
b.Add(fp); b.Save(dst); print("saved", dst)
