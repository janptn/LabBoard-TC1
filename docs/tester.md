# Tester firmware for the blue TC1 board

English · [Deutsch](tester.de.md)

**StockSPI v1.0.0** is the version tested on the prototype. Its display uses English. It builds on the [CompuKit v0.2 port of m-Firmware 1.57m](https://github.com/compukit007/CompuKit-TC1-m157/tree/472a338b8db92f9738ce3bc644582aee563e1c2b). The name StockSPI refers to the SPI transfer routines retained from that port. The package does not include the tester’s original factory firmware.

> **Check the board before programming.** The blue board tested here has an LGT8F328P, a 16 MHz crystal, an ST7735 display and five P1 pads. TC1 units in identical cases can have completely different chips and connectors. Programming erases the existing software and calibration data. If read protection is active, you may be unable to restore the factory software.

## 1. Get the HEX file

The easiest option is to download `LabBoard-TC1-StockSPI-v1.0.0.zip` from [Releases](https://github.com/janptn/LabBoard-TC1/releases). It includes the verified HEX file and the complete source for this version. Place the HEX file at `firmware/tester/build/TC1-v02-StockSPI.hex` in the extracted main project. If you build from source, you can skip the firmware download.

### Build from source on Windows

You need Python 3.10 or later and the Arduino AVR tools. The tested toolchain was Arduino AVR Boards 1.8.8 with AVR-GCC `7.3.0-atmel3.6.1-arduino7`. In the Arduino IDE, install “Arduino AVR Boards” via Boards Manager. To install the tools with Arduino CLI and build the firmware, run these commands from the root of the extracted project.

```powershell
arduino-cli core update-index
arduino-cli core install arduino:avr@1.8.8
python firmware/tester/build.py
```

The build runs without any hardware connected. It reads the [pinned source archive](https://raw.githubusercontent.com/compukit007/CompuKit-TC1-m157/472a338b8db92f9738ce3bc644582aee563e1c2b/m-firmware_1.57m_TC1_LGT8F328P_broncode.zip), checks its SHA-256 and applies changes to a temporary copy. It writes the HEX file only if it matches the build verified on the prototype. A mismatch stops the build and leaves any existing output file untouched.

To build offline, place the unmodified source archive next to `build.py`. The firmware download already includes it. To use different locations, replace the example paths below with your own.

```powershell
python firmware/tester/build.py --archive ".\quellen.zip" --tools ".\avr-gcc\bin"
```

### Checksums

| File | SHA-256 |
| --- | --- |
| CompuKit source archive | `f6e0f41a0dfabe8b705261fb77752ffac1b9b5c4c693468fef15665c50e47503` |
| TC1-v02-StockSPI.hex | `1e351bbb752991690eb6b6c1f27107137300e570a2f36407644833264413daba` |

```powershell
Get-FileHash -Algorithm SHA256 firmware/tester/build/TC1-v02-StockSPI.hex
```

## 2. Flash the tester with the Uno

The [Uno guide](uno.md) covers wiring, checking the chip ID and the separate command that writes the firmware. **Disconnect the ESP32-C3 and its voltage divider from the tester during programming.** The programmer needs PE0 as its clock line. The HEX file goes on the LGT8F328P inside the tester. The Uno acts as the programmer.

On the prototype, the programmer wrote and read back 238 pages of 128 bytes each. All 30,454 program bytes and ten padding bytes matched. This verifies the contents of the flash. Accurate measurements still require calibration.

## 3. Start and calibrate the tester

1. Turn off both devices and disconnect the programmer. Start the TC1 with the test socket empty. Expect a startup delay of about 15 seconds after an external reset or about 1.5 seconds otherwise. The first startup may show a calibration checksum warning.
2. Once the result appears, hold the button and release it to open the menu. A short press moves the arrow. A long press followed by release confirms the selection.
3. Starting at **C**, press twice briefly to reach **Calibration** and confirm. Only when prompted, connect the three numbered test contacts 1, 2 and 3 together at the test socket. Remove the jumper when the display asks you to. Leave P1 and the K/A contacts open.
4. Test a resistor of known value. Then connect the wireless receiver as instructed and compare the reading, unit and pin numbers on the tester with those on the PC.

## What changes on the tester?

- **C** offers Auto, nF, µF and pF. **R** offers Auto, Ω, kΩ and MΩ. The selections last until power-off. **HOLD** marks the last reading converted to the selected unit.
- The display retains the CompuKit port’s SPI routines. Longer startup delays and updates limited to changed areas of the screen reduce flicker.
- After each completed automatic component test, PE0 sends one 20-byte frame at 9,600 baud, 8N1. Changing units alone sends no new reading. The separate tool menus produce no transmitted data.
- To switch off, select **Power off** in the menu and confirm. From **C**, six short presses take you there.

[Tester firmware credits and license](../firmware/tester/NOTICE.md)
