# Matchstick 4.0

A small USB-C powered controller board for driving addressable LED lighting. A Seeed Studio **XIAO ESP32-C6** (Wi-Fi 6, Bluetooth 5 LE, Thread/Zigbee) generates the signals, a **74HCT125D** quad buffer level-shifts them from 3.3 V to 5 V, and an **8-pin screw terminal** connects them to the lights. Two push buttons and two status LEDs are on the board.

Matchstick 4.0 is the successor to Matchstick 3.0, which used an M5Stack StampS3 and a barrel jack. The XIAO replaces the StampS3 and its USB-C replaces the barrel jack as the only power input.

## Preview

3D renders from KiCad (front and back). The XIAO module and the two push buttons have no 3D models yet, so they appear as bare pads.

| Front | Back |
|---|---|
| ![Matchstick 4.0, front: halftone cat and starburst silkscreen, terminal block and 1000 uF capacitor](docs/img/3d-top.png) | ![Matchstick 4.0, back: pin labels, 74HCT125D, title text and the XIAO's pad rows](docs/img/3d-bottom.png) |

## Status

**Work in progress.** The schematic is complete (ERC clean) and the PCB is placed and fully routed (DRC with schematic parity: 0 violations, 0 unconnected). It still needs a GUI review (silkscreen, pours, 3D view) before fabrication. Nothing has been fabricated.

| Step | State |
|------|-------|
| Reference copy of 3.0 | done |
| Research and pin mapping (`docs/`) | done |
| XIAO ESP32-C6 symbol and footprint | done (`libs/`, also in `outofjungle-kicad-library`) |
| Schematic | done, ERC 0 violations |
| PCB placement | done |
| PCB routing | done, DRC clean (see [`docs/routing.md`](docs/routing.md)) |
| GUI review and fabrication files | not started |

## Hardware overview

```
USB-C (on XIAO)
     |
 XIAO 5V pad --> +5V rail --> 74HCT125D (U2), 1000 uF bulk (C2), terminal block pins 4 and 8
     |
 XIAO GPIO D4, D5, D7, D8 (3.3 V) --> 74HCT125D --> terminal block DATA2/CLK2/DATA1/CLK1 (5 V)
 XIAO GPIO D2, D10      --> LED1, LED2
 XIAO GPIO D3, D9       <-- SW1, SW2 (to GND)
```

### Power

- **The whole board is powered from the XIAO's USB-C port.** There is no barrel jack, no fuse and no reverse-protection diode.
- The XIAO's 5V pad is wired directly to Seeed's USB VBUS net, so it passes whatever the USB source provides. It feeds the +5V rail (the buffer, the 1000 µF capacitor and two pins on the terminal block).
- Seeed publishes no current rating for the 5V pad. Treat **about 0.5 A** as the design budget (a standard USB port gives 500 mA, shared with the radio). Details and the copper analysis: [`docs/xiao-power-path.md`](docs/xiao-power-path.md).
- C2 (1000 µF) is kept for this transitional design. Its plug-in inrush exceeds the USB guideline of about 10 µF, so some hosts may brown out or shut the port. Revisit in a later revision.

### XIAO ESP32-C6 pin usage (U1)

Pad numbers follow Seeed's footprint: 1 to 7 along one edge (the top row on the PCB), 8 to 14 along the other (the bottom row). Each switch and LED cluster uses the two pins on its own side of the module. The XIAO labels (D0 to D10) are not GPIO numbers.

| Pad | Label | GPIO | Net | Function |
|----:|-------|------|-----|----------|
| 1 | D0 | GPIO0 | n/c | Free |
| 2 | D1 | GPIO1 | n/c | Free |
| 3 | D2 | GPIO2 | LED1 | Status LED 1 (D1), active high. Top cluster |
| 4 | D3 | GPIO21 | SW1 | Button 1, active low. Top cluster |
| 5 | D4 | GPIO22 | D2 | Data 2 out, to buffer input U2 pin 5 |
| 6 | D5 | GPIO23 | C2 | Clock 2 out, to buffer input U2 pin 2 |
| 7 | D6 | GPIO16 | n/c | Free (UART0 TX; may print boot messages, so avoided for signals) |
| 8 | D7 | GPIO17 | D1 | Data 1 out, to buffer input U2 pin 9 |
| 9 | D8 | GPIO19 | C1 | Clock 1 out, to buffer input U2 pin 12 |
| 10 | D9 | GPIO20 | SW2 | Button 2, active low. Bottom cluster |
| 11 | D10 | GPIO18 | LED2 | Status LED 2 (D2), active high. Bottom cluster |
| 12 | 3V3 | n/a | n/c | Unused (3.3 V output) |
| 13 | GND | n/a | GND | Ground |
| 14 | 5V | n/a | +5V | USB 5 V, feeds the +5V rail |

**The net names `C1`, `C2`, `D1` and `D2` are signals (clock 1, clock 2, data 1, data 2) and are not the parts C1, C2, D1 and D2.** This is inherited from 3.0 and may be renamed later.

### Signal path: GPIO to terminal block

The four GPIO outputs (channel 2 from the top row, channel 1 from the bottom row, matching the halves of J4) go through the four buffers of **U2 (74HCT125D)**, powered from 5 V. HCT inputs accept 3.3 V logic (V_IH of 2.0 V at 5 V supply) and drive 5 V outputs. The buffers' output-enable pins (1, 4, 10, 13) are tied to GND, so the buffers are always enabled.

| Signal | XIAO pad | U2 input | U2 output | Terminal block (J4) |
|--------|----------|----------|-----------|---------------------|
| Clock 1 (`C1`) | D8 (GPIO19) | pin 12 | pin 11 | pin 3 (`CLK1`) |
| Data 1 (`D1`) | D7 (GPIO17) | pin 9 | pin 8 | pin 2 (`DATA1`) |
| Clock 2 (`C2`) | D5 (GPIO23) | pin 2 | pin 3 | pin 7 (`CLK2`) |
| Data 2 (`D2`) | D4 (GPIO22) | pin 5 | pin 6 | pin 6 (`DATA2`) |

### Terminal block (J4, 8 pins, 3.5 mm pitch)

| Pin | Net | Notes |
|----:|-----|-------|
| 1 | GND | |
| 2 | DATA1 | 5 V buffered output |
| 3 | CLK1 | 5 V buffered output |
| 4 | +5V | From the XIAO USB; shared budget about 0.5 A |
| 5 | GND | |
| 6 | DATA2 | 5 V buffered output |
| 7 | CLK2 | 5 V buffered output |
| 8 | +5V | From the XIAO USB; shared budget about 0.5 A |

Each channel (1 and 2) is a clock and data pair with its own +5V and GND: pins 1 to 4 are channel 1, pins 5 to 8 are channel 2.

### Controls and indicators

| Ref | Part | Pin | Behaviour |
|-----|------|-----|-----------|
| SW1 | SparkFun COM-08720 push button | D3 (GPIO21) | One side to GND. **No external pull-up**: firmware must enable the internal pull-up (`INPUT_PULLUP`) and debounce in software. |
| SW2 | SparkFun COM-08720 push button | D9 (GPIO20) | Same as SW1. |
| D1 + R1 | LED 0805 + 330 Ω | D2 (GPIO2) | GPIO drives the anode, cathode through R1 to GND: **drive high to light**. About 4 mA. |
| D2 + R2 | LED 0805 + 330 Ω | D10 (GPIO18) | Same as D1. |

On the XIAO module itself (not on any pad): the **K1 button resets** the chip (cannot be used for input), and the **K2 button (BOOT, GPIO9)** can be read as a user input after boot, but holding it low at reset or power-up enters serial download mode. The orange user LED (GPIO15) is also on the module. See [`docs/xiao-esp32c6.md`](docs/xiao-esp32c6.md).

### Bill of materials

| Ref | Value | Footprint | Qty | Function |
|-----|-------|-----------|----:|----------|
| U1 | XIAO ESP32-C6 | `Seeed_SMD:XIAO_ESP32C6` | 1 | Controller module (castellated SMD) |
| U2 | 74HCT125D | `Package_SO:SOIC-14_3.9x8.7mm_P1.27mm` | 1 | Quad buffer, level shift to 5 V |
| J4 | Screw terminal, 8 pin | `TerminalBlock_Phoenix_PT-1,5-8-3.5-H_1x08_P3.50mm_Horizontal` | 1 | Connection to the lights |
| SW1, SW2 | SparkFun COM-08720 | `SparkFun:SparkFun_COM-08720` | 2 | User buttons |
| D1, D2 | LED | `LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder` | 2 | Status LEDs |
| R1, R2 | 330 Ω | `Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder` | 2 | LED current limiting |
| C1 | 0.1 µF | `Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder` | 1 | U2 supply decoupling |
| C2 | 1000 µF | `Capacitor_SMD:CP_Elec_10x10.5` | 1 | +5V bulk capacitor |
| H1, H2 | MountingHole M2 | `MountingHole:MountingHole_2.2mm_M2` | 2 | Unplated 2.2 mm mounting holes, ungrounded |

### PCB

- 2 layers, 1.6 mm, 40 × 34 mm.
- **Back side (B.Cu):** U1 (XIAO), U2 (74HCT125D), C1. **Front side (F.Cu):** J4, C2, SW1, SW2, D1, D2, R1, R2.
- Two unplated M2 mounting holes (H1, H2) at x = 186.0 mm, centred between the left and right edges, at y = 90.7 and 118.3 mm (mirrored about the board's horizontal centre line at y = 104.5). The pad rows of the XIAO run along the top and bottom of the board; the switch/LED clusters sit above and below C2.
- U1's footprint carries an **antenna keepout** (no copper on any layer at the antenna end) and a **keepout under the module's bottom test pads** on its own side. See [`docs/xiao-esp32c6.md`](docs/xiao-esp32c6.md).
- Routed: the +5V trunk is 2.0 mm wide (0.8 mm for the branch to U2/C1); signals are 0.4 mm; vias are 0.8/0.4 mm (1.2/0.6 mm for +5V). Ground is a copper pour on both layers, stitched with 17 vias.
- **Silkscreen art (front):** footprint `Logo:callisto-starburst` is a halftone cat with a wavy starburst radiating from its nose across the whole board, with a 1 mm gap around the cat. Every dot, hole and gap is at least 0.2 mm so JLCPCB and PCBWay can print it. The source photo is [`docs/img/callisto.png`](docs/img/callisto.png) and the steps to regenerate the footprint are in [`scripts/README.md`](scripts/README.md). Part labels and outlines print on top of the art.
- **Silkscreen (back):** mirrored net labels beside each J4 pin (`+5V`, `C2`, `D2`, `GND`, `+5V`, `C1`, `D1`, `GND` from pin 8 down to pin 1), `CALLISTO` (large) over `MATCHSTICK` and `0x04`, `0x76656E Labs 2026`, and a solid 5 × 5 mm square centred under the XIAO, where JLCPCB prints its 2D serial-number barcode if you order it (choose 5 × 5 mm and "Specify Position"). The module hides it once soldered.

## Known issues and limitations

- **Needs a GUI review before fabrication:** silkscreen over pads, pour fragments and the 3D view. The route is described in [`docs/routing.md`](docs/routing.md).
- The four buffer inputs (D4, D5, D7, D8) float during reset and boot, so the lights may flicker briefly at power-up (same as 3.0). Four 10 kΩ pull-downs would fix it. See [`docs/gpio-boot-states.md`](docs/gpio-boot-states.md).
- No fuse or current limit on the +5V terminal pins. A shorted wire loads the USB source directly.
- C2 (1000 µF) exceeds the USB plug-in capacitance guideline.

## Repository layout

```
Matchstick-4.0.kicad_pro   KiCad project
Matchstick-4.0.kicad_sch   Schematic
Matchstick-4.0.kicad_pcb   PCB layout
Matchstick-4.0.kicad_dru   Custom design rules
sym-lib-table              Project symbol libraries (point into libs/)
fp-lib-table               Project footprint libraries (point into libs/)
libs/                      Project-local copies of the custom symbols and footprints
docs/                      Research notes and design decisions
docs/img/                  Source image for the silkscreen art
scripts/                   Silkscreen-art generators (see scripts/README.md) and render_3d.sh
.githooks/                 pre-commit hook: a PCB change must come with fresh 3D images
LICENSE                    MIT
```

| Document | Contents |
|----------|----------|
| [`docs/xiao-esp32c6.md`](docs/xiao-esp32c6.md) | XIAO ESP32-C6 research: pinout, special pins, mechanical, sources |
| [`docs/pin-mapping.md`](docs/pin-mapping.md) | Matchstick 3.0 (StampS3) to 4.0 (XIAO) mapping and the changes from 3.0 |
| [`docs/xiao-power-path.md`](docs/xiao-power-path.md) | How much current the XIAO's 5V pad can pass |
| [`docs/routing.md`](docs/routing.md) | PCB routing constraints, widths and the route summary |
| [`docs/gpio-boot-states.md`](docs/gpio-boot-states.md) | GPIO reset and boot behaviour of the pins in use |

## Building

### Requirements

- **KiCad 10.** Nothing else is needed: the project is self-contained.
- The custom symbols and footprints are copied into [`libs/`](libs/) and the project library tables use `${KIPRJMOD}/libs/...`.

| Library | Contents | Used for |
|---------|----------|----------|
| `libs/Seeed.kicad_sym`, `libs/Seeed_SMD.pretty` | `XIAO_ESP32C6` symbol and footprint | U1 |
| `libs/Custom.kicad_sym` | `74HCT125D` symbol | U2 |
| `libs/SparkFun.kicad_sym`, `libs/SparkFun.pretty` | `SparkFun_COM-08720` symbol and footprint | SW1, SW2 |
| `libs/Logo.pretty` | `callisto-starburst` footprint | Front silkscreen art (halftone cat and starburst) |

The same parts also live in the author's [outofjungle-kicad-library](https://github.com/outofjungle/outofjungle-kicad-library). That repo is the master copy for new parts, and the copies in `libs/` are a snapshot taken at this commit. Standard KiCad libraries (`Device`, `Connector`, `power`, `Resistor_SMD`, and so on) come with KiCad.

### Opening

1. Clone this repository.
2. Open `Matchstick-4.0.kicad_pro` in KiCad.
3. Check with `kicad-cli sch erc` and `kicad-cli pcb drc --schematic-parity` (run Fill All Zones in the PCB editor first).

## Contributing

The README's 3D preview (`docs/img/3d-top.png`, `docs/img/3d-bottom.png`) must match the board. After **any** change to `Matchstick-4.0.kicad_pcb`:

```sh
scripts/render_3d.sh            # needs kicad-cli (KiCad 10)
git add docs/img/3d-top.png docs/img/3d-bottom.png
```

A pre-commit hook enforces this: it rejects a commit that stages the PCB without both images. Enable it once per clone (git does not copy hooks automatically):

```sh
git config core.hooksPath .githooks
```

`git commit --no-verify` bypasses the hook, so use it only for a change that cannot affect the render.

## License

[MIT](LICENSE). The XIAO ESP32-C6 pad geometry is taken from Seeed Studio's published footprint dimensions; the symbol and footprint in `libs/` are independent drawings.
