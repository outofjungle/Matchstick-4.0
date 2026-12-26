# Seeed Studio XIAO ESP32-C6: research notes

Researched 2026-12-23 for Matchstick 4.0. Primary source: the [Seeed wiki](https://wiki.seeedstudio.com/xiao_esp32c6_getting_started/) (page last updated 2024-08-05), plus Seeed's official KiCad footprint/symbol libraries and v1.0 schematic.

## Sources

| Item | URL |
|------|-----|
| Wiki | https://wiki.seeedstudio.com/xiao_esp32c6_getting_started/ |
| ESP32-C6 datasheet | https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32C6/res/esp32-c6_datasheet_en.pdf |
| XIAO C6 schematic v1.0 (PDF) | https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32C6/XIAO_ESP32_C6_v1.0_SCH_260114.pdf |
| XIAO C6 KiCad project (SCH+PCB) | https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32C6/XIAO_ESP32_C6_v1.0_SCH&PCB_260114.zip |
| Seeed XIAO KiCad footprints | https://files.seeedstudio.com/wiki/XIAO-KiCad-Library/New_XIAO_Series_Footprints.zip |
| Seeed XIAO KiCad symbols | https://files.seeedstudio.com/wiki/XIAO-KiCad-Library/XIAO_Series_SCH_Symbols.zip |
| Pinout spreadsheet | https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32C6/res/XIAO_ESP32C6_Pinout.xlsx |

## Edge pinout (14 castellated pads, 2.54 mm pitch)

Viewed from the top with the USB-C connector at the top. Pad 1 is top left. The numbering follows Seeed's own footprint and schematic.

| Pad | Label | GPIO | Notes |
|----:|-------|------|-------|
| 1 | D0 | GPIO0 | ADC1_CH0, 32 kHz XTAL_P |
| 2 | D1 | GPIO1 | ADC1_CH1, 32 kHz XTAL_N |
| 3 | D2 | GPIO2 | ADC1_CH2 |
| 4 | D3 | GPIO21 | SDIO_D1 |
| 5 | D4 | GPIO22 | SDA (I2C), SDIO_D2 |
| 6 | D5 | GPIO23 | SCL (I2C), SDIO_D3 |
| 7 | D6 | GPIO16 | TX (UART0 console) |
| 8 | D7 | GPIO17 | RX (UART0 console) |
| 9 | D8 | GPIO19 | SCK (SPI), SDIO_CLK |
| 10 | D9 | GPIO20 | MISO (SPI), SDIO_D0 |
| 11 | D10 | GPIO18 | MOSI (SPI), SDIO_CMD |
| 12 | 3V3 | n/a | 3V3 output |
| 13 | GND | n/a | |
| 14 | 5V (VBUS) | n/a | USB 5V in or out. No voltage when running from battery. |

Note that **XIAO labels are not GPIO numbers.** For example, XIAO `D9` is GPIO20 and GPIO9 is the BOOT strapping pin, which is not on an edge pad.

## Pins to treat with care

None of these are on the 14 edge pads, except where noted.

| GPIO | Function | Guidance |
|------|----------|----------|
| GPIO3 | RF switch power | Must be LOW to use the RF switch. Don't use. |
| GPIO14 | RF switch select | LOW = onboard ceramic antenna (default), HIGH = external u.FL. Don't use. |
| GPIO15 | User LED, and an ESP32-C6 strapping pin | Don't use. |
| GPIO9 | BOOT button (K2) and strapping pin | Not on an edge pad. Usable as a read-only user button after boot (external pull-up R17 and debounce C22 on the module). Never hold it low at reset or power-up unless you want serial download mode. Never drive it. |
| GPIO4–7 | JTAG (MTMS/MTDI/MTCK/MTDO) | Bottom test pads only. |
| GPIO16, GPIO17 | UART0 console (D6/D7) | Avoid for general I/O so serial logging stays available. |
| GPIO22, GPIO23 | I2C (D4/D5) | Keep free for future sensors if possible. |
| GPIO0, GPIO1 | 32 kHz crystal pins | Safe as plain GPIO. |

The wiki does not publish a list of pins to avoid. The table above combines the wiki's labels with the ESP32-C6 datasheet. ESP32-C6 strapping pins are GPIO4, 5, 8, 9 and 15. Of those, only GPIO4 and GPIO5 (JTAG pads) are wired out, and not to edge pads.

## Bottom pads and battery pads

Seeed's footprint includes extra pads beyond the 14 edge pads:

- Pads 15–22: 8 circular test pads of 1.7 mm diameter on a 2.54 mm grid (MTDI, MTDO, EN, GND, MTMS, MTCK, BOOT, 3V3). Don't put exposed copper under them, to avoid shorts.
- Pads 23–24: VBAT (+) and GND for a LiPo cell, 2.5 × 1.1 mm. Not used in Matchstick.

The footprint keeps these as optional pads. Matchstick 4.0 only needs the 14 edge pads, so the library footprint draws the other pads as a keep-clear area under the module, not as soldered pads.

## Mechanical

| Item | Value |
|------|-------|
| Module body | 17.8 × 21 mm (the wiki says "21 × 17.8 mm") |
| USB-C | Protrudes about 1.5 mm beyond the 21 mm edge (top silk reaches y = −22.5) |
| Edge pads | 2.75 × 2.0 mm, 2.54 mm pitch, 7 per side |
| Pad centres | 16.165 mm apart (x = 0.835 and 17.0 in Seeed's footprint) |
| Antenna | Ceramic chip antenna at the end opposite USB-C, plus u.FL connector |
| Antenna keepout | The wiki gives no guidance. Use the usual rule: no copper, traces or pours on any layer in the antenna-end zone, and no metal near the ceramic antenna. |

Pad pitch and pad size are not on the wiki page. They come from Seeed's own KiCad footprint (`XIAO-ESP32-C6-SMD`, version 20241229, KiCad 9). Seeed publishes no mechanical drawing or STEP file. The 3D model is a GrabCAD upload: https://grabcad.com/library/seeed-studio-xiao-esp32-c6-1.

## Power

- 5V pin (VBUS): the wiki says "Input voltage (Type-C): 5V" and that with battery power no voltage is present on this pin. Whether it can supply current when powered from USB is not stated on the page.
- Seeed's schematic shows VBUS going straight to the USB-C connector, an ESD diode and the LiPo charger input. There is no diode or switch on VBUS.
- The wiki gives no 3V3 output current limit and no GPIO voltage or current limits. The ESP32-C6 datasheet applies: GPIOs are 3.3 V only and not 5 V tolerant.
- Matchstick 4.0 uses the pad as a power output only (USB-C is its sole supply), so nothing is fed into it. Current limits: `docs/xiao-power-path.md`. A second 5V source into this pad, with USB also plugged in, would connect the two supplies.

## Open questions

- Pad 1 orientation and the exact module outline should be checked against a physical module before fabrication.
- 3V3 output current is not published. Matchstick 4.0 doesn't load it, so this has no effect on the design.
- The Seeed footprint licence is not stated. The Matchstick library footprint is drawn from the same dimensions and credits the source. The Seeed schematic carries CC BY-SA 4.0.

## Decision: own symbol and footprint instead of Seeed's

Seeed publishes `XIAO-ESP32-C6-SMD` symbol and footprint (see Sources). Matchstick 4.0 uses its own `Seeed:XIAO_ESP32C6` and `Seeed_SMD:XIAO_ESP32C6` in [outofjungle-kicad-library](https://github.com/outofjungle/outofjungle-kicad-library) (decided 2026-12-23) because:

- Seeed's symbol has all 24 pins as `passive`, so ERC can't check power or driver conflicts. Ours has 14 pins with real electrical types.
- Seeed's footprint draws silkscreen over its own pads and has no antenna or test-pad keepouts.
- The licence of Seeed's library files is not stated.

Only the pad geometry (a fact about the module) is taken from Seeed's footprint.

## Verification of the Matchstick symbol and footprint against Seeed (2026-12-23)

Compared programmatically against Seeed's published `XIAO-ESP32-C6-SMD` footprint and symbol, and against Seeed's own module PCB (`XIAO_ESP32_C6_v1.0_SCH&PCB_260114.zip`):

| Check | Result |
|-------|--------|
| Pad count, numbering and order (1–7 left top to bottom, 8–14 right bottom to top) | Match |
| Pad size (2.75 × 2.0 mm), pitch (2.54 mm), Y positions | Match, 0.000 mm difference |
| Pad X positions, right column | Match |
| Pad X positions, left column | Ours is 0.035 mm further out than Seeed's. Seeed's footprint is asymmetric (0.835 mm from the left edge, 0.8 mm from the right). The module's own PCB has its castellated holes symmetric at ±8.89 mm from the centre, so ours (±8.1 mm pad centres) is the correct one. |
| Symbol pin numbers and D0–D10 labels, 5V (VBUS), 3V3, GND | Match. Ours adds the GPIO number to each name. |
