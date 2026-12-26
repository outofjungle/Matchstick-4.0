# GPIO states at reset and boot (ESP32-C6FH4 on the XIAO)

Source: ESP32-C6 datasheet v1.1, Table 2-2 (QFN32 pin overview, "Pin Settings"), https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32C6/res/esp32-c6_datasheet_en.pdf. The XIAO uses the ESP32-C6FH4 in a QFN32 package. Checked 2026-12-25.

IE = input enabled, WPU = internal weak pull-up enabled. "At reset" is while the reset signal is asserted. "After reset" is from reset release until firmware configures the pin.

| XIAO pad | GPIO | At reset | After reset | Used for in Matchstick 4.0 |
|----------|------|----------|-------------|----------------------------|
| D0 | GPIO0 (XTAL_32K_P) | none | none (high impedance) | not connected |
| D1 | GPIO1 (XTAL_32K_N) | none | none (high impedance) | not connected |
| D2 | GPIO2 | IE | IE (floating input) | LED1 (output to LED D1) |
| D3 | GPIO21 (SDIO_DATA1) | WPU | IE | SW1 (button input) |
| D4 | GPIO22 (SDIO_DATA2) | WPU | IE | buffer input, net D2 (data 2) |
| D5 | GPIO23 (SDIO_DATA3) | WPU | IE | buffer input, net C2 (clock 2) |
| D6 | GPIO16 (U0TXD) | none | WPU | not connected |
| D7 | GPIO17 (U0RXD) | none | IE, WPU | buffer input, net D1 (data 1) |
| D8 | GPIO19 (SDIO_CLK) | WPU | IE | buffer input, net C1 (clock 1) |
| D9 | GPIO20 (SDIO_DATA0) | WPU | IE | SW2 (button input) |
| D10 | GPIO18 (SDIO_CMD) | WPU | IE | LED2 (output to LED D2) |

## Findings

- None of the used pins is a strapping pin (those are GPIO4, 5, 8, 9 and 15).
- **After reset, only GPIO16 and GPIO17 have a defined level** (weak pull-up). Every other pad floats until firmware configures it. The SDIO pins (GPIO18 to 23) have a weak pull-up only while reset is asserted, so they give no help after reset.
- GPIO16 is the UART0 transmit pin. It may print boot messages at reset (not confirmed from the datasheet table, which only lists pin settings). That makes it a poor choice for a clock or data line going to the 74HCT125 buffers.
- Therefore moving the four buffer inputs (D4, D5, D7 and D8) to other pins cannot remove the boot-time flicker on the J4 outputs: they float whichever pin is used, with only GPIO17 as a partial exception. The fix is a resistor on each buffer input (pull-down so the lights see idle low, or pull-up for idle high), not a different pin.
- Switches and LEDs are unaffected by the floating state, so their pin choice is free. The current assignment keeps the UART TX pin (D6) and D0/D1 free; D4/D5 (I2C) are used by buffer inputs.

## Decision (2026-12-25)

Keep the current pin assignment and add no pull-downs. The buffer inputs (D4, D5, D7 and D8) float at boot, except D7 (GPIO17), which has a weak pull-up after reset, so the lights on J4 may flicker briefly at power-up. Revisit with four 10 kΩ pull-downs in a later hardware revision if it proves to be a problem.
