# Matchstick 4.0

A small USB-C powered controller board for driving addressable LED lighting. A Seeed Studio **XIAO ESP32-C6** (Wi-Fi 6, Bluetooth 5 LE, Thread/Zigbee) generates the signals, a **74HCT125D** quad buffer level-shifts them from 3.3 V to 5 V, and an **8-pin screw terminal** connects them to the lights. Two push buttons and two status LEDs are on the board.

Matchstick 4.0 is the successor to [Matchstick 3.0](https://github.com/outofjungle/Matchstick-3.0), which used an M5Stack StampS3 and a barrel jack. The XIAO replaces the StampS3 and its USB-C replaces the barrel jack as the only power input.

## Preview

3D renders from KiCad (front and back). The XIAO module and the two push buttons have no 3D models yet, so they appear as bare pads.

| Front | Back |
|---|---|
| ![Matchstick 4.0, front: halftone cat and sunburst silkscreen, terminal block and 1000 uF capacitor](docs/img/3d-top.png) | ![Matchstick 4.0, back: pin labels, 74HCT125D, CALISTO title, MATCH / STICK / 4.0 logo, the 0x76 / LABS / 2026 maker mark and the XIAO module](docs/img/3d-bottom.png) |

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
- C2 (1000 µF) exceeds the USB plug-in capacitance guideline, so some hosts may brown out or shut the port. Rationale and the decisions behind the power design: [`docs/xiao-power-path.md`](docs/xiao-power-path.md).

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

**The net names `C1`, `C2`, `D1` and `D2` are signals (clock 1, clock 2, data 1, data 2) and are not the parts C1, C2, D1 and D2.**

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
| H1, H2 | MountingHole M1 | `MountingHole:MountingHole_1.2mm_M1` | 2 | Unplated 1.2 mm mounting holes for M1 screws, ungrounded |
| H3 | MountingHole M1 | `MountingHole:MountingHole_1.2mm_M1` | 1 | Third M1 hole, board-only (no schematic symbol, not in the BOM) |

### PCB

- 2 layers, 1.6 mm, 40 × 34 mm.
- **Back side (B.Cu):** U1 (XIAO), U2 (74HCT125D), C1. **Front side (F.Cu):** J4, C2, SW1, SW2, D1, D2, R1, R2.
- Three unplated M1 mounting holes (1.2 mm drill): H1 at x = 204.0, y = 89.65 mm and H3 at x = 204.0, y = 119.35 mm (top and bottom right, beside the terminal block, mirrored about the board's horizontal centre line at y = 104.5), and H2 at x = 180.0, y = 117.0 mm (bottom, left of the antenna). H1 and H2 are on a diagonal, and three points hold the board flat without pivoting. The old centre holes no longer narrow the top and bottom necks. H3 is a board-only footprint, so the schematic has no symbol for it. M1 footprint: `libs/MountingHole.pretty` (not in the stock library).
- U1's footprint carries an **antenna keepout** (no copper on any layer at the antenna end) and a **keepout under the module's bottom test pads** on its own side. See [`docs/xiao-esp32c6.md`](docs/xiao-esp32c6.md).
- Routed: the +5V trunk is 2.0 mm wide (0.8 mm for the branch to U2/C1); signals are 0.4 mm; vias are 0.8/0.4 mm (1.2/0.6 mm for +5V). Ground is a copper pour on both layers, stitched with 17 vias.
- **Silkscreen art (front):** the generated footprint `Logo:callisto-rays` (a halftone cat with a straight sunburst across the board). The source photo is [`docs/img/callisto.png`](docs/img/callisto.png); the steps to regenerate it, and the other styles, are in [`scripts/README.md`](scripts/README.md).
- **Silkscreen (back):** the CALISTO title and the stacked MATCH / STICK / 4.0 lettering below U2 are generated retro 3D art (`Logo:callisto-title`, `Logo:matchstick-4.0`: filled letters, dotted extrusion; recipe in [`scripts/README.md`](scripts/README.md))). The maker mark at the bottom left is a square 4 x 4 monospaced block (`Logo:labs-2026`: `0x76` / `6563` / LABS on a solid bar / `2026`, in a rounded frame; IBM Plex Mono Bold). A solid 5 × 5 mm square under the XIAO is reserved for JLCPCB's serial-number barcode. When ordering, choose 5 × 5 mm and "Specify Position".

## Repository layout

```
.
├── Matchstick-4.0.kicad_pro      KiCad project
├── Matchstick-4.0.kicad_sch      Schematic
├── Matchstick-4.0.kicad_pcb      PCB layout
├── Matchstick-4.0.kicad_dru      Custom design rules (fab limits)
├── sym-lib-table                 Project symbol libraries (point into libs/)
├── fp-lib-table                  Project footprint libraries (point into libs/)
│
├── libs/                         Project-local symbols and footprints
│   ├── Seeed.kicad_sym           XIAO ESP32-C6 symbol (U1)
│   ├── Seeed_SMD.pretty/         XIAO ESP32-C6 footprint with antenna and test-pad keepouts
│   ├── Custom.kicad_sym          74HCT125D symbol (U2)
│   ├── SparkFun.kicad_sym        COM-08720 button symbol (SW1, SW2)
│   ├── SparkFun.pretty/          COM-08720 button footprint
│   └── Logo.pretty/              callisto-* front silkscreen art (rays is on the board)
│
├── docs/
│   ├── xiao-esp32c6.md           XIAO research: pinout, special pins, mechanical, sources
│   ├── pin-mapping.md            Matchstick 3.0 (StampS3) to 4.0 (XIAO) mapping and changes
│   ├── xiao-power-path.md        How much current the XIAO's 5V pad can pass
│   ├── routing.md                Routing constraints, widths and the route summary
│   ├── gpio-boot-states.md       GPIO reset and boot behaviour of the pins in use
│   ├── design-review.md          Open improvements from an outside review (backlog)
│   └── img/                      3D previews (3d-top, 3d-bottom) and the source photo for the art
│
├── scripts/                      Silkscreen-art generators (see scripts/README.md), render_3d.sh (+ render-config/, the 3D preview look)
├── .githooks/pre-commit          Rejects a PCB change committed without fresh 3D previews
├── AGENTS.md                     Working rules and design constraints (CLAUDE.md imports it)
└── LICENSE                       MIT
```

## Building

### Requirements

- **KiCad 10.** Nothing else is needed: the project is self-contained.
- The custom symbols and footprints are copied into [`libs/`](libs/) and the project library tables use `${KIPRJMOD}/libs/...`.

| Library | Contents | Used for |
|---------|----------|----------|
| `libs/Seeed.kicad_sym`, `libs/Seeed_SMD.pretty` | `XIAO_ESP32C6` symbol and footprint | U1 |
| `libs/3d` | Simplified 3D models of the XIAO ESP32-C6 and the SparkFun button, generated by `scripts/make_xiao_model.py` and `scripts/make_button_model.py` (see [`libs/3d/README.md`](libs/3d/README.md)) | U1, SW1, SW2 (3D previews only) |
| `libs/Custom.kicad_sym` | `74HCT125D` symbol | U2 |
| `libs/SparkFun.kicad_sym`, `libs/SparkFun.pretty` | `SparkFun_COM-08720` symbol and footprint | SW1, SW2 |
| `libs/Logo.pretty` | `callisto-rays` (plus alternative styles), `callisto-title`, `matchstick-4.0`, `labs-2026` | Front silkscreen art (halftone cat and sunburst); back silkscreen lettering |
| `libs/MountingHole.pretty` | `MountingHole_1.2mm_M1` | H1, H2 (an M1 hole is not in KiCad's stock library) |

The same parts also live in the author's [outofjungle-kicad-library](https://github.com/outofjungle/outofjungle-kicad-library). That repo is the master copy for new parts, and the copies in `libs/` are a snapshot taken at this commit. Standard KiCad libraries (`Device`, `Connector`, `power`, `Resistor_SMD`, and so on) come with KiCad.

### Opening

1. Clone this repository.
2. Open `Matchstick-4.0.kicad_pro` in KiCad.
3. Check with `kicad-cli sch erc` and `kicad-cli pcb drc --schematic-parity` (run Fill All Zones in the PCB editor first).

## Contributing

Working rules (ERC/DRC checks, the required 3D preview images and the pre-commit hook, doc upkeep) are in [`AGENTS.md`](AGENTS.md). Open improvement ideas for this and future revisions are in [`docs/design-review.md`](docs/design-review.md).

## License

[MIT](LICENSE). The XIAO ESP32-C6 pad geometry is taken from Seeed Studio's published footprint dimensions; the symbol and footprint in `libs/` are independent drawings.
