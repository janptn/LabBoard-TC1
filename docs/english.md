# LCR-TC1 Multifunction Tester – Bluetooth LE mod and Windows app

**LabBoard TC1** adds Bluetooth LE to the **Multi-Function Tester TC1**. An ESP32-C3 Super Mini inside the original case sends component values and pin assignments to a standalone Windows app. Compare readings, change units and export a measurement series as CSV or JSON. The app has a German interface. The tester firmware uses English.

**Does the label look like “Multifunction Tester TCI”?** The last character in TC1 is the digit 1. Check the [PCB photos and P1 pinout](platine.md) before flashing. This guide covers the blue LGT8F328P board with a 16 MHz crystal and a five-pin P1 header.

1. Download [LabBoard-TC1.exe](https://github.com/janptn/LabBoard-TC1/releases/latest/download/LabBoard-TC1.exe) for Windows 10/11 x64. The app uses the [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/). No Python installation is needed for the app. It is unsigned. Checksums are included with the [release](https://github.com/janptn/LabBoard-TC1/releases/latest).
2. Try **Demo** before modifying any hardware. For real readings, close other receivers, enable Bluetooth and turn on the modified TC1. **Verbunden** means connected. **C3-Speicher** marks a cached reading with an unknown measurement time.
3. Start a test on the TC1. Tap an earlier entry in **Verlauf** to hold it while receiving new readings. **Speichern** exports your session to CSV or JSON.

## LCR-TC1 firmware, Arduino Uno programmer and ESP32-C3 wiring

**The stock firmware does not send measurements.** Compare [both sides of the connector and the microscope photos](platine.md) with your own board. There are several incompatible TC1 revisions. Writing the new tester firmware erases the original program and calibration. There is no verified way back to the factory image on our sample.

- [Prepare the Arduino Uno](uno.md) and [build or download the tester firmware](tester.md). Use a classic ATmega328P Uno. The chip ID check is separate from the destructive programming step. The Uno and tester use different HEX files.
- Disconnect the programmer, start the TC1 and calibrate it. Then [program the C3 separately](c3.md) before installation.
- The square P1 pad carries 9600 baud, 8N1 data after boot. Wire it through 10 kΩ to GPIO4, with 15 kΩ from GPIO4 to GND and a common ground. Do not feed a 5 V logic signal directly into the C3.
- Before soldering, disconnect the battery and both USB cables. While the switched supply is wired to the C3's 5V input, keep the C3's USB-C connector unplugged even when the tester is off. Isolate that supply before using USB-C. Test only unpowered components with capacitors discharged.
- [BLE packet layout](protokoll.md) · [App source and build](../windows/README.md) · [Licenses and attribution](../README.md#herkunft-und-lizenzen)

The [German guide](../README.md) has the complete build sequence and photos. Review all steps and double-check your board before flashing.
