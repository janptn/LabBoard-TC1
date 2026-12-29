# Flash the TC1’s LGT8F328P with an Arduino Uno

English · [Deutsch](uno.de.md)

**Flashing the TC1 erases its factory firmware, any bootloader and all calibration data.** The tested unit had read protection enabled, so there is no backup of its factory firmware. Step 3 reads the chip ID without changing the flash. Stop there if you want to keep your tester in its original state.

This guide covers the [blue board with P1 and a 16 MHz crystal](platine.md). Other TC1 variants use different controllers. Check the traces and connector orientation on your own board. Even a matching chip ID cannot confirm that the display and measurement circuits are compatible.

## 1. Prepare the Uno

You need a classic **5 V, 16 MHz Arduino Uno with an ATmega328P**, a USB data cable, three 1 kΩ resistors and a jumper wire. The sketch uses AVR registers and will not work on an Uno R4. The PC script accepts Uno USB IDs with VID 2341 or 2A03 and PID 0001 or 0043. It does not accept other USB bridges such as the CH340.

Run all commands from the root of the extracted project. These examples use Windows, Python 3.10, [Arduino CLI](https://docs.arduino.cc/arduino-cli/installation/) 0.35.3 on your PATH and Arduino AVR Boards 1.8.8. You only need these tools for the conversion. The Windows measurement app never opens a programming port. The programming script prints its messages in German, so this guide quotes the prompts you’ll see.

```powershell
python -m pip install pyserial==3.5
arduino-cli core update-index
arduino-cli core install arduino:avr@1.8.8
python firmware/uno/build.py
python firmware/uno/test_host.py
```

The build downloads three ISP files from a pinned revision, checks their SHA-256 hashes and creates the sketch in `firmware/uno/build/TC1Uno`. Use `--cli` to specify the Arduino CLI executable. If you already have the three original, unmodified files, pass their directory with `--source-dir`. The offline test simulates the programmer. These steps leave all serial ports closed.

**Connect only the Uno for now.** Leave all P1 wires and the D2–GND jumper disconnected. Uploading the sketch replaces the one on your Uno. Use a spare board or back up your project first. Unplug and reconnect the Uno to identify its port. Replace `COM7` in every example with the port you found. Close the serial monitor before uploading.

```powershell
arduino-cli board list
arduino-cli upload --fqbn arduino:avr:uno --port COM7 --verify --input-file firmware/uno/build/output/TC1Uno.ino.hex firmware/uno/build/TC1Uno
```

The [upload and verification command](https://docs.arduino.cc/arduino-cli/commands-reference/arduino-cli_upload/) uses the standard Uno bootloader. The tested build contains 6,904 bytes of program code. The SHA-256 of the reference HEX file is `66070d69e417d6b5a2872b1baa862c770b040bdc93f5193851069e85dff0efec`.

## 2. Wire P1

Unplug the Uno from USB, switch off the tester, unplug its Micro-USB cable and disconnect its battery. Disconnect the ESP32-C3 from P1 completely, including its voltage divider and power supply. Leave the test socket empty. **Never connect the TC1’s 5 V rail to the Uno during this procedure.**

![P1 with the 5 on the left and the square pad on the right](images/tc1-p1.png)

| P1 from left to right as pictured | Uno connection |
| --- | --- |
| 5 | Leave open |
| G | Directly to GND |
| Center, RESET | To D10 through 1 kΩ |
| PE2, data | To D12 through 1 kΩ |
| Square pad, PE0, clock | To **D11** through 1 kΩ |

Use a separate series resistor on each signal line. **Leave D13 open.** It can produce pulses when the Uno starts. D2 selects the operating mode and connects only to the Uno’s own ground when instructed. The programmer relies on the Uno resetting automatically when the serial port opens. Leave the Uno’s RESET pin open.

For the final programming run on the reference unit, the TC1 had a stable, independent supply through its Micro-USB socket with the battery disconnected. This socket supplies power only on the board shown here. Before erasing anything, confirm that your unit runs reliably in this configuration. Stop if your board revision differs or power is unstable.

## 3. Read the chip ID

Leave D2 open. Connect the Uno to USB first. Then power the TC1 through its own socket, switch it on and release the Start button. Run this command in diagnostic mode to read the chip ID once.

```powershell
python firmware/uno/tc1.py --port COM7 --probe
```

Expect `3E A2 50 E9`. This ID indicates that read protection is active. The probe leaves the original firmware unread. Stop if you get a different response. Double-check that D11 goes to the square pad and D12 to the pad next to it.

## 4. Check the two firmware files

The HEX file from step 1 is for the Uno only. Build the [StockSPI firmware](tester.md) for the **tester** with the first command below. The second command checks the file locally.

```powershell
python firmware/tester/build.py
python firmware/uno/tc1.py
```

The host script expects `firmware/tester/build/TC1-v02-StockSPI.hex` with SHA-256 `1e351bbb752991690eb6b6c1f27107137300e570a2f36407644833264413daba`. It also checks the Intel HEX checksums, the contiguous address range and the contents of all 30,454 program bytes. Use `--image` for a different file location. The same checks still apply.

## 5. Enter programming mode and flash once

1. Switch off the TC1 and unplug its power supply. Then unplug the Uno from USB. Connect D2 to a spare **GND pin on the Uno**. Leave the four wires to P1 in place.
2. Reconnect only the Uno. Keep the TC1 off. Check the programmer with this command.

```powershell
python firmware/uno/tc1.py --port COM7 --check-uno
```

You must see `TC1ISP2, D2 aktiv, Eingänge 00` (D2 active, inputs 00). If the levels differ, disconnect power and check the wiring. Confirm that the test socket is empty and the C3 is disconnected.

**The next command automatically erases the entire TC1 flash once the host confirms the chip ID twice.** This destroys the original software and calibration data. Only proceed if you accept that loss.

```powershell
python firmware/uno/tc1.py --port COM7 --program --erase-tc1
```

3. Wait for **Bereit** (ready). Connect power to the TC1 through its own Micro-USB socket, then press and hold its Start button. The host waits up to three minutes for stable signal levels. Programming starts after two matching IDs. Leave the D2–GND jumper, wires and power supply in place. The display may go dark temporarily.
4. The Uno holds the tester in reset via D10 and writes 238 blocks of 128 bytes each. The host compares every block, including all ten padding bytes. Writing and verification took about 16 seconds on the reference unit. **Keep holding Start until you see “Reset frei”** (reset released). Then release the button. The new firmware may take about 15 more seconds to start after an external reset.
5. The first checksum warning may be due to the erased calibration data. Check the display and menu. Switch off the TC1, disconnect its power, unplug the Uno from USB and remove the Uno and D2 jumper. Leave the battery disconnected while soldering the C3. Follow the [tester guide](tester.md) to calibrate the unit.

**If programming stops early,** release the Start button and disconnect power before checking the wiring, connectors and supply. Once the first write packet has been sent, the firmware may be incomplete. The host rereads a mismatched block at most once. It never retries an erase or write automatically. After a communication failure, the host may also be unable to confirm that RESET was released. This project provides no way to restore the factory firmware.

## Credits and limitations

The generator uses the [dbuezas/lgt8fx ISP example at a pinned commit](https://github.com/dbuezas/lgt8fx/tree/0a84e83102c9dc3d2d8483643bcdfe4b2d131f88/lgt8f/libraries/ISP/examples/ISP). The original sketch credits David Buezas, brother_yan, SuperUserNameMan and Randall Bohn. The local build preserves all comments and copyright notices. The original ISP files and the generated Uno binary stay outside this repository.

LabBoard adds D11 as the clock pin, diagnostic mode, the D2 jumper, chip ID and signal checks, and reset control. Use the host script described here for the tester. A generic ISP utility may issue its own erase commands. The new firmware reuses the PE0 clock line to send measurements, so the pin is available for programming only briefly during startup.
