# Multi-Function Tester TC1 (LCR-TC1) – Bluetooth quick start

English · [Deutsch](quickstart.de.md)

**LabBoard TC1** sends component values and pin assignments to a Windows PC over Bluetooth LE. An ESP32-C3 Super Mini fits inside the original case. The app works in English and German. The tester firmware uses English.

## Try the app or connect a modified tester

1. Download [LabBoard-TC1.exe](https://github.com/janptn/LabBoard-TC1/releases/download/v1.1.0/LabBoard-TC1.exe) for Windows 10 (version 2004 or later) or Windows 11 x64. You’ll need the [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/). The app runs without Python. It’s unsigned, and the [release](https://github.com/janptn/LabBoard-TC1/releases/tag/v1.1.0) includes checksums.
2. Select **Demo** to try sample readings without a device. Choose **English** or **Deutsch** in the header. The app remembers your choice. Select **Connect** to leave the demo and use Bluetooth.
3. For live readings, close other receivers, enable Bluetooth and turn on the modified TC1. Wait for **Connected**. **C3 memory** means the receiver supplied a cached value with an unknown measurement time.
4. Test an unpowered component. Select an earlier reading in **History** while new readings keep arriving. **Show latest** resumes the live display. Choose CSV or JSON and click **Save …** before closing the app.

## Before you modify a TC1

**Does the label look like “Multifunction Tester TCI”?** The last character in TC1 is the digit 1. Check the [board photos and P1 pinout](platine.md). This guide only covers the blue LGT8F328P board with a 16 MHz crystal and a five-pin P1 connector.

> [!WARNING]
> The stock firmware cannot send measurements. Writing the new tester firmware erases the original program and calibration. We have no verified way to restore the factory image on our unit. Read the [full guide](../README.md) before flashing.

1. [Prepare a classic ATmega328P Arduino Uno](uno.md) and [build or download the tester firmware](tester.md). The chip ID check is separate from the destructive programming step. The Uno and tester use different HEX files.
2. After flashing, disconnect the programmer with both devices powered off. Start the TC1 and calibrate it. Then [program the C3 separately](c3.md).
3. Disconnect the battery and both USB cables before soldering. After startup, the square P1 pad carries data at 9600 baud, 8N1. Wire it through 10 kΩ to GPIO4, with 15 kΩ from GPIO4 to GND and a common ground. Never apply 5 V directly to a C3 GPIO.
4. While P1 “5” is wired to the C3’s 5V input, leave its USB-C socket unplugged even when the TC1 is off. Disconnect that supply before using USB-C. Test only unpowered components and discharged capacitors.

[BLE packet layout](protokoll.md) · [Windows app and build](../windows/README.md) · [Credits and licenses](../README.md#credits-and-licenses)
