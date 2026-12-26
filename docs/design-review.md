# Design review: open improvements

Outside-reviewer pass over the schematic, PCB, project settings, docs and 3D renders, 2026-12-25 (KiCad 10.0.9, ERC 0 and DRC with schematic parity 0 at the time). Not reviewed: the board in the KiCad GUI, Gerbers, a physical XIAO module.

**How this file works.** It lists only improvements that are still open. Not all of them will be done in 4.0; the rest are carried to future designs. When an item is addressed in this design, **delete it from this file** in the same commit (see `AGENTS.md`). An item that is consciously rejected is also removed, with the reason recorded in the relevant doc under `docs/`. Whatever remains here is the backlog for the next revision.

**The 4.0 schematic is frozen.** Items that need a schematic change (the electrical items E1 to E10 and the BOM item L3) are for the next revision, not this design.

Priority: **A** fix before fabrication if at all possible, **B** worth doing, **C** polish or process.

What the review found correct (not to be re-litigated): 74HCT125 pinout and OE pins tied to GND, channel mapping, J4 pin order (GND, DATA, CLK, +5V per channel), HCT input thresholds with 3.3 V logic.

## Electrical and protection

| ID | Pri | Item |
|----|-----|------|
| E1 | A | **+5V can be back-fed.** J4 pins 4 and 8 are bidirectional and the XIAO 5V pad is raw VBUS with no diode. An external 5 V supply on J4 plus USB plugged in puts two supplies in parallel and can push current into the host. Fix: Schottky or ideal diode from VBUS to the rail (about 0.3 V drop, HCT tolerates it), or a 0 Ω link / solder jumper. At minimum label J4 pins 4 and 8 "5 V out only". |
| E2 | A | **Floating buffer inputs.** D4, D5, D7, D8 float at reset and boot, so J4 outputs glitch and can latch random colours on WS2812-type LEDs. Four 10 kΩ pull-downs on the buffer inputs fix it (no pin choice can). Already noted in `gpio-boot-states.md`; listed here because it is cheap and high value. |
| E3 | A | **No series resistors on the four buffer outputs.** Fast 5 V edges into long unterminated cables ring and overshoot, which can corrupt data or damage the first pixel. Add 33 to 100 Ω per output, close to U2. |
| E4 | A | **No protection on J4 or the supply path.** Field connector, hot-plugged, nothing on it. Add a TVS on +5V (SMF5.0A or similar). Consider a resettable fuse on the +5V pins: the XIAO's 5V pad copper is unrated (about 0.4 A estimated in `xiao-power-path.md`). This contradicts the 2026-12-25 "no fuse" decision, so if it stays, say plainly in the README that the module's own copper is the fuse. |
| E5 | A | **C2 is under-specified and oversized.** Schematic value is just "1000uF": no voltage (need 10 V minimum, 16 V preferred), no ESR, no MPN. Plug-in inrush also exceeds the USB guideline and can trip current-limited hosts and hubs. About 100 to 220 µF plus a 10 µF ceramic is usually enough. |
| E6 | B | **Decoupling.** C1 is about 3.5 mm from U2's VCC pin: acceptable, could be closer. Add a ceramic near J4's +5V pins for cable load. |
| E7 | B | **LED current depends on colour.** 330 Ω from 3.3 V is about 4 mA for red/green but about 1 mA for blue/white. Note it in the BOM or choose R per colour. |
| E8 | B | **Buttons.** No external pull-up, no hardware debounce (firmware only). The 3V3 pad is free for pull-ups, plus 100 nF. The 12 mm through-hole SparkFun switch is large; an SMD tactile switch would also remove through-hole work. |
| E9 | B | **Unused pads go nowhere.** GPIO0, GPIO1, GPIO16 and 3V3 are no-connects. A small header would allow expansion without a re-spin. |
| E10 | C | **GPIO17 (D7) is UART0 RX** and carries Data 1. Fine unless firmware uses `Serial0`. Note it for firmware authors. |

## Mechanical

| ID | Pri | Item |
|----|-----|------|
| M1 | A | **Mounting holes are on the centreline only** (H1, H2 at x = 186, near top and bottom edges). The board pivots on that axis, with C2 and the XIAO on one side and the terminal block on the other, so terminal-screw torque and wire pull rock it. Use four corner holes, or put holes on both sides of the heavy parts. Likely needs some re-routing near the necks. |
| M2 | A | **Standoff height.** The XIAO is on the back, so module plus connector stand about 3.5 mm proud and the board rests on it. Specify standoffs of 5 mm or more, or add bumpers. Also check a real USB-C plug with a fat overmould seats fully (the connector protrudes about 1.35 mm past the left edge). |
| M3 | B | **Missing 3D models** for the XIAO and the switches. Without them the height and collision check (C2 versus module on opposite sides) is not meaningful. |

## Layout and fabrication

| ID | Pri | Item |
|----|-----|------|
| L1 | B | **Copper finish is "None"** in the board setup. Choose HASL or ENIG. ENIG suits the castellated pads and the fine-pitch SOIC. |
| L2 | B | **Two-sided assembly.** U1, U2, C1 are on the back; C2, R, LED on the front; J4 and switches are through-hole. Moving every SMD part to the back reduces assembly passes and cost. |
| L3 | B | **BOM is not orderable.** U2 value is `~`; no manufacturer, MPN or LCSC fields; SW1/SW2 use the footprint name as the value; no tolerance or voltage ratings (C1 should be 0.1 µF X7R 50 V). |
| L4 | B | **Part-label silkscreen.** KiCad DRC with the silk checks on and JLCPCB's standard limits (0.15 mm clearance, 1.0 mm text) reports, apart from deliberate art-under-label overlap: five label/outline clashes at 0 to 0.095 mm (C2 outline against R1 and D1 labels, D2 label against SW2 outline, SW2 label against its outline, D1 label against its outline); the SW1 label over the R1/D1 pads, which JLCPCB will clip; and the J4 front outline and U1 back outline touching the board edge (clipped). Cosmetic: move or shrink the labels. |
| L5 | B | **Ground pour.** The area around U2 needed extra GND vias and solid pad connections. Confirm in the GUI that no isolated islands remain and the stitching is balanced around the antenna keepout. |
| L6 | C | **No fiducials or tooling holes.** Add a pair per assembled side if assembling by machine. |
| L7 | C | **Return paths.** The +5V trunk is 2 mm (far more than 0.5 A needs) while GND relies on pours. Check each signal has a nearby ground return through the neck regions. |

## Documentation and process

| ID | Pri | Item |
|----|-----|------|
| D1 | B | **DRC "clean" is partly by configuration.** `silk_overlap`, `silk_over_copper`, `silk_edge_clearance`, `missing_courtyard` and `track_not_centered_on_via` are set to ignore in `Matchstick-4.0.kicad_pro`. Re-enable at least the silk checks and fix what they report, then state in the README which checks are off. |
| D2 | C | **`Matchstick-4.0.kicad_dru` is headed "PCBWay"** while the docs discuss JLCPCB. Pick the fab and use its rules. |
| D3 | C | **Run DRC in the pre-commit hook** (`kicad-cli pcb drc --schematic-parity`), not only the 3D-image check. |
