# Multi-Function Tester TC1 (LCR-TC1) – Bluetooth mod with ESP32-C3 and Windows app

English · [Deutsch](README.de.md)

**LabBoard TC1** sends measurements from your component tester to a Windows PC over Bluetooth LE. Press Start on the tester as usual. An ESP32-C3 Super Mini inside the original case sends each result and its pin assignments to the app. You can compare components and save the readings as CSV or JSON. The built-in display and battery still work.

[**Download the Windows app · x64**](https://github.com/janptn/LabBoard-TC1/releases/download/v1.1.0/LabBoard-TC1.exe) · [Firmware and checksums](https://github.com/janptn/LabBoard-TC1/releases/tag/v1.1.0) · [Board photos](docs/platine.md) · [Quick start](docs/english.md)

![LabBoard TC1 in demo mode showing a resistor, its value, circuit symbol, test pins and measurement history](docs/images/windows-app.png)

*Try **Demo** to explore the app with sample readings before you modify any hardware. The app opens in English. Choose **Deutsch** in the header to switch languages at any time.*

## Will this Bluetooth mod work with my component tester?

**Does your label look like “Multifunction Tester TCI”?** The [photo in the manual](https://dosya.motorobit.com/pdf/lcr-tc1.pdf#page=1) shows “Multi-function Tester - TC1”. The digit **1** can look like a capital **I**. Several different boards also share the name **LCR-TC1**. [Compare your board with the microscope photos](docs/platine.md) before you start.

We tested one **blue board with an LGT8F328P, a 16 MHz crystal and a five-pin P1 connector**.

> [!WARNING]
> Flashing the tester erases the factory firmware and calibration. We have no verified way to restore the original software on our unit. The stock firmware cannot send readings to the app.

| Before the mod | ESP32-C3 installed |
|---|---|
| [![Blue TC1 board with its five-pin P1 programming connector](docs/images/tc1-platine.jpg)](docs/platine.md) | [![ESP32-C3 Super Mini in the white TC1 case with the battery connected](docs/images/tc1-einbau.jpg)](docs/images/tc1-einbau-p1.jpg) |

## How does the TC1 send readings to the PC?

The Micro-USB socket on this board only supplies power and charges the battery. To send readings to the PC, you need the [modified TC1 firmware](docs/tester.md) and an [ESP32-C3 inside the case](docs/c3.md).

The key is **P1**. During programming, the square pad carries the clock signal. After startup, the modified firmware uses the same pad to send measurements. The Super Mini reads the signal through a voltage divider and forwards each result as a 20-byte Bluetooth LE packet.

<p align="center"><a href="docs/platine.md"><img src="docs/images/tc1-p1.png" width="600" alt="Microscope photo of P1 with the 5 on the left and the square pad on the right."></a></p>

## What can I see in the Windows app?

- Check the component type, values, units and test pins. A circuit symbol appears for single resistors, capacitors, inductors and simple diodes.
- Switch between Ω, kΩ and MΩ or between nF and µF, for example. For a single resistor, the app shows the nearest E24 value and the percentage difference.
- Depending on the component, see additional values such as ESR, forward voltage or current gain. The app receives completed automatic component tests. The tester’s separate tool menus stay on the device.
- Select an earlier reading while new results keep arriving. Add a note and save the session locally as CSV or JSON.

## Connect the TC1 to Windows over Bluetooth

1. Download and run [LabBoard-TC1.exe](https://github.com/janptn/LabBoard-TC1/releases/download/v1.1.0/LabBoard-TC1.exe) on Windows 10 (version 2004 or later) or Windows 11 **x64**. Select **Demo** to try it without a device. The EXE is unsigned. The [release](https://github.com/janptn/LabBoard-TC1/releases/tag/v1.1.0) includes checksums.
2. Enable Bluetooth, close any other TC1 receivers and turn on the modified tester. The app connects automatically to the first compatible receiver in range. No manual pairing is required.
3. Once the app shows **Connected**, test an unpowered component. **C3 memory** marks a cached reading with an unknown measurement time. New readings show the time they reached the PC.

The app uses the [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/), already present on many PCs. The interface and data processing run locally inside the app. You don’t need an account, a cloud service, Python or a separate LabBoard installation.

## Flash the TC1 with an Arduino Uno and install the ESP32-C3

You’ll need a compatible TC1, a classic Arduino Uno with an ATmega328P, an ESP32-C3 Super Mini, three 1 kΩ resistors for the programmer, one 10 kΩ and one 15 kΩ resistor for the data line, thin wire and insulation. Have a multimeter and a USB data cable ready.

| Step | Guide |
|---|---|
| 1 · Identify your board | [Compare photos and traces](docs/platine.md) before soldering. |
| 2 · Get the source and tester HEX | Extract the [v1.1.0 project](https://github.com/janptn/LabBoard-TC1/archive/refs/tags/v1.1.0.zip). [Build StockSPI](docs/tester.md) or use the [verified v1.0.0 firmware package](https://github.com/janptn/LabBoard-TC1/releases/download/v1.1.0/LabBoard-TC1-StockSPI-v1.0.0.zip). |
| 3 · Use the Uno as a programmer | [Set up the Uno, wire P1 and read the chip ID](docs/uno.md). Writing requires a separate command and the D2 jumper. |
| 4 · Test the TC1 | [Check the display, calibrate the tester and select units](docs/tester.md#3-start-and-calibrate-the-tester). |
| 5 · Add Bluetooth | [Program the C3 separately, wire the voltage divider and check battery operation](docs/c3.md). |

> [!IMPORTANT]
> Disconnect the battery and both USB cables before soldering. Disconnect the C3 and its voltage divider when programming the TC1. While P1 “5” is wired to the Super Mini’s 5V pin, leave its USB-C socket unplugged. Never apply 5 V to GPIO4 or 3V3. Only test unpowered components and discharged capacitors.

## What have we tested?

On the unit shown here, we verified all 238 flash pages after programming. We tested the C and R menus, Bluetooth reception on Windows and Linux, and battery operation with the C3 installed. The Windows app received a fresh measurement from the device. We haven’t measured battery life or systematically checked accuracy across all ranges.

[Build the Windows app](windows/README.md) · [Open data format and Linux test](docs/protokoll.md) · [Tester source and changes](firmware/tester/NOTICE.md)

## Credits and licenses

The measurement functions build on Markus Reschke’s m-firmware and the [CompuKit TC1 port](https://github.com/compukit007/CompuKit-TC1-m157). The Uno build uses the [dbuezas/lgt8fx ISP example](https://github.com/dbuezas/lgt8fx) locally. Thank you to the developers of these projects.

- The Windows app, C3 receiver and original supporting code use the [MIT license](LICENSE). See [windows/licenses](windows/licenses) for WebView2Loader notices.
- The tester firmware and derivative changes use the [EUPL-1.2](firmware/tester/LICENSE). The firmware package includes the corresponding source.
- The build downloads the original Uno ISP example files locally. The MIT grant excludes those files. See [credits and limitations](docs/uno.md#credits-and-limitations).
- Build photos and microscope images © 2026 janptn. The MIT license for the code excludes these photos.
