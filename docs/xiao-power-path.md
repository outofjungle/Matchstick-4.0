# XIAO ESP32-C6 power path and current capability

Researched 2026-12-25 from Seeed's published v1.0 schematic and PCB (`XIAO_ESP32_C6_v1.0_SCH&PCB_260114.zip`, KiCad 9). Netlist and PCB were parsed directly. See the sources table in `xiao-esp32c6.md`.

## Question

Matchstick 4.0 has no separate power input. Everything, including the lights on the J4 terminal, is powered from the XIAO's USB-C. How much current can the 5V pad supply?

## What the schematic shows

The XIAO's **5V pad is the raw USB VBUS net**, with nothing in series:

```
USB-C A4/B9 + B4/A9 (VBUS) --- VBUS net --- 5V pad (module pad 14)
```

Parts on the VBUS net:

| Part | Role |
|------|------|
| D2 ESDPSA0402V05 | ESD protection (to GND) |
| D3 LNZ8F5V6T5G, Q2 LN237N3T5G | 5.6 V zener drives a MOSFET gate; VBUS detect / battery-path switching, not in the 5V pad's current path |
| D1 LMBR4010BST5G (40 V, 1 A, 600 mV @ 1 A) | Schottky from VBUS to the module's internal +5V rail, which feeds the 3.3 V buck regulator (U1). Not in the 5V pad's path. |
| U3 SGM40567 + R10/R11 | LiPo charger, input from VBUS. Charge current 24000 / 200 kΩ = 120 mA when a battery is attached. |
| C2, C8, C9 | Bulk and decoupling capacitors on VBUS |
| R9 | Pull-down on VBUS |

There is **no fuse, no current-limit switch and no series diode** between the USB-C connector and the 5V pad. The pad can therefore pass whatever the USB source supplies, limited by the connector, the board copper and the module's own load.

## Limit set by the USB source

The XIAO presents 5.1 kΩ pull-downs (R3, R6) on both CC pins, so it is a plain USB-C sink. What it may draw is decided by the source's CC advertisement:

| Source | Available current |
|--------|-------------------|
| USB-A port or legacy cable (default USB power) | 500 mA (USB 2.0) |
| USB-C source advertising 1.5 A | 1.5 A |
| USB-C source advertising 3 A | 3 A |

The module never negotiates (no USB-PD), so anything above the source's advertised current can trip the source's protection.

## Copper limit on Seeed's board

Seeed publishes **no current rating for the 5V pad**. From the PCB file (4 layers, 1 oz outer copper):

- VBUS tracks on F.Cu: 0.127 mm (3 short segments, 0.8 mm total) and 0.254 mm (5 segments, 1.4 mm total). On B.Cu: 0.381 mm (2 segments, 1.8 mm total).
- Two F.Cu copper zones also carry VBUS, so the narrow segments are short necks, not the whole path.
- A 0.127 mm (5 mil) neck on an outer layer carries roughly 0.4 A at a 10 °C rise by IPC-2221. This is an estimate from the trace geometry, not a Seeed specification. The zones add margin, but Seeed doesn't say how much.

Treat **about 0.5 A** as the safe design budget for the 5V pad. Pulling 1 A or more through it is out of spec territory.

## Budget for Matchstick 4.0

| Item | Current (typical) |
|------|-------------------|
| ESP32-C6 with Wi-Fi (3.3 V rail, through the buck) | peaks of a few hundred mA at 5V-equivalent; check the ESP32-C6 datasheet figures |
| Battery charging (only if a LiPo is attached) | up to 120 mA |
| 74HCT125D quad buffer | negligible |
| Lights on J4 | what's left |

On a standard 500 mA USB port, that leaves roughly **150–250 mA for the lights** once the radio is active. A 5V addressable LED draws up to about 60 mA at full white per pixel, so that's only a few pixels at full brightness.

## Recommendations for Matchstick 4.0

Decisions made 2026-12-25:

1. **Resettable fuse: not used.** The board relies on the USB source's own protection.
2. **C2 stays 1000 µF** for this transitional revision. The parts are on hand, and the same capacitor has worked when powered from USB on an earlier design. Known risk: plug-in inrush exceeds the USB guideline of about 10 µF, so some hosts may brown out or shut the port. Revisit (about 100 µF or a soft-start) in a later hardware revision.
3. **PCB traces from the XIAO 5V pad to J4:** at least 0.5 mm wide (1 mm preferred), with an equally wide GND return. Implemented: the +5V trunk is 2.0 mm and GND is a pour on both layers (see `docs/routing.md`).
4. **Separate supply for larger loads:** deferred to a future hardware revision.

## Unverified

- The USB-C receptacle's contact rating (Seeed lists no part datasheet).
- The ESP32-C6 module's real current draw in the final firmware (measure it).
- Whether any real-world XIAO units have thicker copper than the published file.
