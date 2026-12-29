# AGENTS.md

Instructions for AI agents (and humans) working on Matchstick 4.0. The README describes the board; this file says how to work on it.

## Project in one paragraph

Matchstick 4.0 is a 2-layer, 40 x 34 mm KiCad 10 board. A Seeed XIAO ESP32-C6 (castellated SMD module, on the back) drives a 74HCT125D quad buffer that level-shifts four signals (two clock/data pairs) from 3.3 V to 5 V onto an 8-pin screw terminal (J4). It has two buttons and two LEDs. USB-C on the XIAO is the only power input. It succeeds [Matchstick 3.0](https://github.com/outofjungle/Matchstick-3.0) (M5Stack StampS3 and barrel jack). The project is MIT licensed.

## Rules

1. **KiCad best practice over legacy.** Do not preserve Matchstick 3.0 flaws for fidelity (missing library tables, symbol/library mismatches, missing no-connect flags). Record deviations from 3.0 in `docs/pin-mapping.md`.
2. **The 4.0 schematic is frozen.** Make no circuit changes (parts, values, nets, wiring) to `Matchstick-4.0.kicad_sch`; only metadata such as the title block and revision may change. One recorded exception: the Footprint and Value text of the mounting holes H1/H2 (M2 to M1, 2026-12-26, see `docs/pin-mapping.md`). Improvements that need a schematic change are recorded in `docs/design-review.md` for the next revision and are not implemented here. PCB-only work (placement, routing, board setup, silkscreen) is allowed.
3. **Keep ERC and DRC clean.** After any change run:
   ```sh
   K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli   # macOS path; kicad-cli is not on PATH
   $K sch erc Matchstick-4.0.kicad_sch
   $K pcb drc --schematic-parity --severity-all Matchstick-4.0.kicad_pcb   # fill all zones in the GUI first
   ```
   Expected: 0 violations, 0 unconnected, 0 parity issues. Do not loosen rule severities in `Matchstick-4.0.kicad_pro` to get a pass.
4. **Keep `Matchstick-4.0.kicad_pcb` and the rendered images in sync, always.** `docs/img/3d-top.png` and `docs/img/3d-bottom.png` must show the current board. After *any* edit to the PCB (including one made by a script), run `scripts/render_3d.sh` yourself, look at the new images to confirm they render correctly, and stage both images in the same commit as the PCB. Never commit a PCB change with stale images, and never regenerate images without the PCB they belong to. The pre-commit hook (enable once per clone: `git config core.hooksPath .githooks`) rejects a commit that stages the PCB without both images, but it cannot tell whether they are fresh, so the agent is responsible for rendering. Do not use `--no-verify` to get past it.
5. **Docs follow the design.** When a pin, net, part, width or decision changes, update every doc that states it: `README.md` (pin table, BOM, PCB section, known issues), `docs/pin-mapping.md`, `docs/routing.md`, `docs/gpio-boot-states.md`, `docs/xiao-power-path.md`. Docs date their decisions (YYYY-MM-DD).
6. **`docs/design-review.md` is the open-improvements backlog.** When a change addresses an item, delete that item from the file in the same commit. If an item is consciously rejected, delete it and record the reason in the relevant doc. Do not mark items done or keep a history there; git has the history. New findings from a review are added with an ID, priority and a concrete fix.
7. **Do not edit KiCad files while KiCad has the project open.** Close it or reload afterwards. Prefer `kicad-cli` and KiCad's Python (`pcbnew`) over hand-editing s-expressions. Do not hand-edit the generated silkscreen footprint `libs/Logo.pretty/callisto-*.kicad_mod`; regenerate it (below).
8. **Libraries are project-local.** Custom symbols and footprints live in `libs/` and are referenced via `${KIPRJMOD}/libs/...` in `sym-lib-table` and `fp-lib-table`. The master copy of new parts is the author's [outofjungle-kicad-library](https://github.com/outofjungle/outofjungle-kicad-library); `libs/` is a snapshot. Do not rely on global library tables.
9. **Self-contained docs.** Every reference must resolve from GitHub: a file in this repo or an http(s) link. Do not mention local paths, private or unlinked repos, or past conversations. Link an external project at its first mention in a file.
10. **Privacy.** Do not put personal details in requests to outside services.

## Design constraints to respect

**Power**
- Everything runs from the XIAO's USB-C through its 5V pad (raw VBUS, no fuse, no diode, no reverse protection). Budget about 0.5 A total; the radio uses part of it. See `docs/xiao-power-path.md`.
- Power decisions (no fuse, C2 value, separate supply deferred) are recorded in `docs/xiao-power-path.md`. Revisit candidates are in `docs/design-review.md`.
- +5V trunk is net class `Power 2`: 2.0 mm track, 1.2/0.6 mm vias. GND is class `Power`: 1.0 mm.

**Pins** (full table in the README and `docs/pin-mapping.md`)
- Buffer inputs: D4 (GPIO22) to U2 pin 5 (net D2), D5 (GPIO23) to pin 2 (C2), D7 (GPIO17) to pin 9 (D1), D8 (GPIO19) to pin 12 (C1). LEDs on D2 (GPIO2) and D10 (GPIO18), active high. Buttons on D3 (GPIO21) and D9 (GPIO20), active low with internal pull-ups and software debounce.
- Unused and marked no-connect: D0, D1, D6 (GPIO16, UART0 TX, kept clear of signals) and 3V3.
- Do not use GPIO3, GPIO14, GPIO15, GPIO9 or the JTAG/strapping pins (GPIO4 to 9). They are not on the edge pads anyway. Details: `docs/xiao-esp32c6.md`.
- **The net names `C1`, `C2`, `D1`, `D2` are signals (clock/data), not the parts C1, C2, D1, D2.** Take care when searching or renaming.

**Mechanical and layout**
- Board outline x 166.05..206.0, y 87.5..121.5 mm (centre 186.025, 104.5). Edge strips y 87.5..89.0 and 120.0..121.5 carry no tracks, vias or pads.
- XIAO (U1) is on B.Cu, rotated -90, USB-C end at the left edge, antenna at the right. **Antenna keepout** x 185.35..189.15, y 95.6..114.4, no copper on any layer. **Under-module keepout** on B.Cu, x 166.85..183.75, y 102.4..107.6 (no tracks, vias or pour); this is in the U1 footprint.
- Signals from the XIAO to U2 and J4 pass through the top neck (y 89..95.6) or bottom neck (y 114.4..120). The M1 mounting holes H1 (204.0, 89.65), H2 (180.0, 117.0) and H3 (204.0, 119.35) are outside the antenna keepout; H1 and H3 are beside the J4 housing (the M1 footprint has no courtyard for that reason) and as close to the edge strips as they can go. H3 is board-only (no schematic symbol). Full constraint list and route: `docs/routing.md`.
- Front: J4, C2, SW1, SW2, D1, D2, R1, R2. Back: U1, U2, C1.
- Do not add copper or vias in a keepout to fix a DRC or routing problem; re-route instead.

**Fabrication limits** (`Matchstick-4.0.kicad_dru`): tracks at least 0.127 mm, clearance 0.2 mm, vias at least 0.5 mm pad / 0.3 mm drill (design uses 0.8/0.4), trace to edge 0.3 mm, silkscreen text at least 0.8 mm high and 0.15 mm thick (JLCPCB's standard process wants 1.0 mm high; all text on the board is 1.0 mm), pad-to-silk 0.15 mm. All vias are tented on both sides. Silkscreen art (dots, holes, gaps, strokes) must be at least 0.15 mm, JLCPCB's standard-process limit; verify any art footprint with `scripts/check_min_feature.py`.

## Silkscreen art

The front art is the generated footprint `Logo:callisto-rays` (halftone cat plus straight sunburst) placed at X 186.025, Y 104.5, front side, rotation 0, reference hidden, board-only. Three alternative styles (`callisto-wavy`, `-groovy`, `-spiral`, previews in `docs/img/logo-variants/`) are in `libs/Logo.pretty/` but not placed on the board; `scripts/swap_logo.py` swaps one in, which is a PCB change, so render the 3D previews afterwards. Regenerate a footprint only if the art, board outline or pad positions change; the recipe, the styles and the fixed constants are in `scripts/README.md`. Never commit a generated footprint that fails `check_min_feature.py`. The scripts need two Pythons: a normal venv (`scripts/requirements.txt`) and KiCad's bundled Python (`pcbnew`). The back-side CALISTO title is the generated footprint `Logo:callisto-title` (Barlow Black Italic, filled letters, dotted extrusion, solid outlines) spanning the whole top strip, placed at X 183.2, Y 91.1 on B.Cu so it reads correctly from the back (canvas 32.0 x 5.8 mm, x 167.2 to 199.2, clear of J4 pad 8 and the XIAO's pin-1 mark); `scripts/make_wordmark.py` regenerates it and `scripts/swap_title.py` puts it on the board. The same generator makes `Logo:matchstick-4.0` (MATCH / STICK / 4.0, three right-aligned lines) placed at X 194.6, Y 115.4 on B.Cu below U2. The maker mark is the generated footprint `Logo:labs-2026` (a 18.61 x 5.5 mm plate slanted 7 degrees like the CALISTO italic: a 12.93 mm solid label area to write on (it covers the H2 mounting hole; the fab clips silk at the drill), attached on the right to a framed 5.0 mm logo, `0x76` / `6563` / LABS knocked out of a solid bar / `2026`, in the rounded monospaced Sono) placed at X 176.6537, Y 117.9 on B.Cu (x 167.35 to 185.96, y 115.15 to 120.65), just below the XIAO courtyard (y 114.78), 2.2 mm from the MATCH / STICK / 4.0 lettering; both ends sit 1.23 mm inside the XIAO's end silk lines (x 166.15 and 187.15); its x 167.35 edge lines up with the end of the CALISTO title and its bottom edge with the MATCH / STICK / 4.0 logo. The old MATCHSTICK / 0x04 / CALLISTO back text was removed. The other back labels are plain KiCad text (the footprint Reference / Value fields), 1.0 mm high with 0.15 mm strokes; their positions and angles were set by hand in KiCad, and the U1 and U2 labels sit under the module and the chip body, so they are only readable on the bare board. A solid 5 x 5 mm square on the back under the XIAO is reserved for JLCPCB's serial-number barcode; do not put other silk there.

## Repository map

```
Matchstick-4.0.kicad_pro / .kicad_sch / .kicad_pcb / .kicad_dru   KiCad project
sym-lib-table, fp-lib-table                                      project libraries (-> libs/)
libs/                 Seeed (XIAO), Custom (74HCT125D), SparkFun (button), Logo (silk art), MountingHole (M1), 3d (simplified XIAO and button STEP models, generated by scripts/make_xiao_model.py and make_button_model.py)
docs/                 research and decisions; design-review.md is the improvement backlog
docs/img/             3D previews (must match the board), schematic.png (README; re-run scripts/render_schematic.sh after a schematic change), source photo for the art
scripts/              silkscreen-art generators, render_3d.sh (+ render-config/: the 3D preview look, black mask and white silk), render_schematic.sh (docs/img/schematic.png for the README)
.githooks/pre-commit  3D-preview check
```

Ignore `Matchstick-4.0-backups/`, `.obsidian/` and `.DS_Store` (local, not part of the design).

## Commits

Commit only when asked. Keep a change and its doc, preview-image and `design-review.md` updates in the same commit.
