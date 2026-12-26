# PCB routing notes (2026-12-25)

First full route of Matchstick 4.0, drawn by script and checked with `kicad-cli pcb drc --schematic-parity`: 0 violations, 0 unconnected, 0 parity issues. Later edits (2 mm +5V, stitching vias, mounting-hole move, silkscreen) are folded into the tables below.

## Constraints that shaped the route

| Constraint | Effect |
|---|---|
| XIAO antenna keepout, x 185.35 to 189.15, y 95.6 to 114.4, both copper layers (no tracks, vias or pour) | Everything that goes from the XIAO side to U2 and J4 must pass through the **top neck** (y 89 to 95.6) or the **bottom neck** (y 114.4 to 120), between the keepout and the board edge strip |
| Mounting holes H1/H2 at x = 186.0, y = 90.7 and 118.3 (hole radius 1.1 mm; originally 91.5/117.5, moved 0.5 mm toward the edge for neck space) | Narrows each neck: tracks pass below H1 / above H2 |
| XIAO under-module keepout, B.Cu, x 166.85 to 183.75, y 102.4 to 107.6 (no tracks, vias or pour) | No vias in that band; the +5V trunk runs in the free band below it (y 109.7) |
| Edge strips, y 87.5 to 89.0 and 120.0 to 121.5 | No tracks, vias or pads |
| U2's left pin column faces the antenna keepout (0.4 mm gap) | Channel 1 (C1, D1, CLK1, DATA1) reaches U2's left pins through the 3 mm channel between U2's two pin columns |

## Widths and vias

| Item | Value |
|---|---|
| +5V trunk | 2.0 mm (net class `Power 2`); 0.8 mm branch to U2 and C1, 0.5 mm last link to U2 pin 14 |
| Signals | 0.4 mm |
| Vias | 0.8 mm pad, 0.4 mm drill (the custom DRC rules need at least 0.5 mm and 0.3 mm); two larger vias (1.2 mm pad, 0.6 mm drill) in parallel on the +5V crossing at C2 and one on the U2/C1 branch; 17 GND stitching vias, 0.8/0.4 (one 0.6/0.3 where space is tight) |
| Net classes | Stale 3.0 net names replaced in the patterns (`/LED1`, `/LED2`, `/SW1`, `/SW2`); via size 0.8/0.4 in all classes except `Power 2` (+5V: 2.0 mm track, 1.2/0.6 via); Power (GND) track width 1.0 mm |

## Route summary

- **+5V:** XIAO 5V pad (bottom left, B.Cu) runs under the module to two vias, then F.Cu to the C2 plus pad. From C2 a 2 mm F.Cu trunk goes up and through the top neck to J4 pin 8 (and joins J4 pin 4). A 0.8 mm branch drops through a via to C1 and U2 pin 14.
- **C2 and D2 (top row pads 6 and 5):** B.Cu up from the pads, through the top neck below H1, then down the right side of U2 to its right pins (2 and 5).
- **C1 and D1 (bottom row pads 9 and 8):** B.Cu down from the pads, through the bottom neck above H2, then up the channel between U2's pin columns to U2's left pins (12 and 9).
- **CLK1, DATA1, CLK2, DATA2:** short B.Cu stubs from the U2 output pins to vias, then F.Cu to J4 pins 3, 2, 7 and 6.
- **LED1, LED2, SW1, SW2:** one via each between the XIAO's B.Cu pad and the F.Cu part. The two signal pads of each switch are joined by a short F.Cu track (KiCad does not treat same-number pads of this footprint as connected).
- **LED series resistor:** R1/D1 and R2/D2 are joined by a short F.Cu track routed around the LED's other pad.
- **GND:** F.Cu and B.Cu pours (one F+B zone; a redundant F.Cu-only zone left over from 3.0 was deleted). Three small B.Cu pour pieces around U2 were cut off by the signal tracks, so GND vias were added there. U2's GND pads use solid zone connection (no thermal reliefs) because the thermal spokes were starved in the tight pin area.

## Not done

- No length matching or controlled impedance (not needed for these signals).
- Silkscreen is separate from routing: the front art (`Logo:callisto-starburst`), the back J4 pin labels and the back text are described in the README.
- Review in the GUI before fabrication: pour fragments, silkscreen over pads, and the 3D view.
