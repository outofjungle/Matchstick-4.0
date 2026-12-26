# Pin mapping: StampS3 ([Matchstick 3.0](https://github.com/outofjungle/Matchstick-3.0)) to XIAO ESP32-C6 (4.0)

## What 3.0 connects to the module (U1)

Taken from the netlist of Matchstick 3.0.

| Net | StampS3 pad | StampS3 pin | Other end | Function |
|-----|------------:|-------------|-----------|----------|
| C1 | 7 | G7 | U2 pin 12 (74HCT125 input) | Clock 1 out, via buffer to CLK1 (J4 pin 3) |
| C2 | 8 | G8 | U2 pin 2 (input) | Clock 2 out, via buffer to CLK2 (J4 pin 7) |
| D1 | 9 | G9 | U2 pin 9 (input) | Data 1 out, via buffer to DATA1 (J4 pin 2) |
| D2 | 12 | G11 | U2 pin 5 (input) | Data 2 out, via buffer to DATA2 (J4 pin 6) |
| /LED (renamed LED1 in 4.0) | 25 | G42 | D1 pin 2 (LED, with R1 330 Ω to GND) | Status LED, active high (GPIO drives the LED anode; cathode goes through R1 to GND) |
| /SW1 | 27 | G46 | SW1 pin 1 (switch to GND) | Button. No external pull-up. |
| +5V | 13 | 5V | rail | Power |
| GND | 11, 18 | GND | rail | Power |

All other pins are unconnected. 3.3 V is not used.

## Proposed XIAO ESP32-C6 mapping

| Net | XIAO pad | XIAO label | GPIO | Reason |
|-----|---------:|------------|------|--------|
| /LED1 | 3 | D2 | GPIO2 | Top cluster. Pad 3's x (174.1 mm) is the closest to D1's anode (x 174.7) |
| /SW1 | 4 | D3 | GPIO21 | Top cluster. Pad 4's x (176.65 mm) lines up with SW1's signal pad (x 176.5). Internal pull-up and software debounce (firmware) |
| D2 | 5 | D4 | GPIO22 | Data 2 out (J4 top half), top row, next free pad toward the buffer |
| C2 | 6 | D5 | GPIO23 | Clock 2 out (J4 top half), top row |
| D1 | 8 | D7 | GPIO17 | Data 1 out (J4 bottom half), bottom row. UART0 RX: weak pull-up after reset, so it idles high |
| C1 | 9 | D8 | GPIO19 | Clock 1 out (J4 bottom half), bottom row |
| /SW2 | 10 | D9 | GPIO20 | Bottom cluster, same wiring as SW1: switch to GND, internal pull-up and software debounce |
| /LED2 | 11 | D10 | GPIO18 | Bottom cluster. Pad 11 (176.65 mm) is the closest free pad to D2's anode (x 174.7). Pads 12 to 14 (3V3, GND, 5V) are fixed power pads on that row |
| +5V | 14 | 5V | n/a | Power in (see below) |
| GND | 13 | GND | n/a | |

Unused pads (D0, D1, D6, 3V3) have no-connect flags in the schematic.

Reasoning:
- **No strapping or reserved pins.** None of the chosen GPIOs (2, 21, 22, 23, 17, 19, 20, 18) is a strapping pin, RF-switch pin or the user LED.
- **Cluster pins follow the layout.** The module lies on its side, so pads 1 to 7 run along the top of the board and pads 8 to 14 along the bottom. Each switch and LED cluster takes the two nearest free pads on its own row (top cluster: pads 3 and 4; bottom cluster: pads 11 and 10). The terminal-block signals take the remaining pads nearest the buffer, split by row to match the top and bottom halves of J4.
- **Avoided GPIO16 (D6).** It is the UART0 TX pin and can print boot messages, which would put garbage on a buffer input. D0, D1 and D6 stay free.
- **3.3 V into the 74HCT125 is fine.** At VCC = 5 V an HCT input accepts V_IH ≥ 2.0 V, so 3.3 V logic switches it reliably. This is why 3.0 used HCT parts, and it carries over unchanged.
- **Button uses the internal pull-up.** There is no external resistor or capacitor (same as 3.0), so the firmware must set D3 and D9 to inputs with pull-up and debounce in software.

## Deviations from 3.0 (to follow KiCad and hardware best practices)

The module mapping above is implemented as proposed.

| # | Change | Why |
|---|--------|-----|
| 1 | Power comes only from the XIAO's USB-C. There is no barrel jack and no Schottky diode, and the XIAO 5V pad (a `power_out` pin) feeds the +5V rail directly. (An earlier draft added a Schottky diode to isolate USB from a barrel jack; removed 2026-12-25 when the jack was dropped.) | One supply only, so nothing to isolate. See `docs/xiao-power-path.md` for the current limits. |
| 2 | The button has no external pull-up or debounce capacitor, as in 3.0. (An earlier draft added a 10 kΩ pull-up and a 100 nF capacitor, since removed. The reference R2 is now the second LED's resistor.) Firmware must enable the internal pull-up on D3 (GPIO21) and D9 (GPIO20) and debounce in software. | Fewer parts, same behaviour as the working 3.0 design. |
| 3 | Net names: the GPIO nets are `LED1`/`LED2` and `SW1`/`SW2`. 3.0 called the LED net `LED` and also had a mid-net labelled `LED2` (between the LED and its resistor), which would have been confused with a second LED. The mid-net now takes KiCad's automatic name. | Clearer names. |
| 4 | Mark every unused module pin with a no-connect flag. | ERC cleanliness. 3.0 left them as unconnected pins. |
| 5 | Local library tables (`sym-lib-table`, `fp-lib-table`) in the project. | 3.0 depended on a global table that didn't list every footprint library, so ERC and DRC reported missing libraries. |
| 6 | Symbols and footprints in the project match the library versions. | 3.0 had symbol mismatches against the library. |

The power change and the button change do not affect the module mapping.

## Revision 2026-12-25: pins regrouped by board position

After the PCB placement settled, the pin assignment was reordered so each switch and LED cluster uses the two nearest pads on its own side of the XIAO (see the table above). The earlier mapping had all four terminal-block signals on pads 1 to 4 and all clusters on pads 8 to 11. Signal roles did not change, only which pad carries them. The previous assignment is in git history (initial commit).
