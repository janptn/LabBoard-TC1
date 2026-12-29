# Measurement protocol v1

English · [Deutsch](protokoll.de.md)

The ESP32-C3 receives one binary frame on GPIO4 after each completed automatic test at 9,600 baud, 8N1. The [parser](../firmware/C3Receiver/Tc1Frame.h) checks the length, signature, version and CRC. If a frame is invalid, the parser shifts its receive window by one byte. It sends no commands to the TC1.

| Bluetooth LE | Value |
|---|---|
| Name | `LabBoard-TC1` |
| Service | `46c1f400-6e86-4f5c-bf4d-6d3dcd19cd51` |
| Characteristic | `46c1f401-6e86-4f5c-bf4d-6d3dcd19cd51` |
| Access | Read and Notify, up to 20 bytes per valid result |

Subscribe to notifications first, then read the characteristic once. It is empty before the first measurement. The C3 keeps the last valid frame in RAM until it powers off. Consecutive readings can be identical. After a restart the sequence number may start at 1 again.

The device requires no pairing. Other receivers within range can read the measurements. The app selects the first matching service, so keep only one tester powered on within range.

## Frame layout

| Byte offset (zero-based) | Contents |
|---|---|
| 0–2 | `54 43 01` in hex, the TC signature and protocol version |
| 3 | Sequence number modulo 256 |
| 4–5 | Component type and additional flags |
| 6–8 | Test contacts 1–3, with 0 for an unused contact |
| 9–12 | First mantissa, signed 32-bit integer, little-endian |
| 13 | First base-10 exponent, signed 8-bit integer |
| 14–17 | Second mantissa, signed 32-bit integer, little-endian |
| 18 | Second base-10 exponent, signed 8-bit integer |
| 19 | CRC-8 over bytes 0–18, polynomial 0x07, initial value 0, MSB first, no reflection or final XOR |

Each value equals the mantissa multiplied by 10 raised to the exponent. An exponent of 127 marks a missing field. The following frame from the prototype reports 10,039 × 10⁻¹ Ω = 1,003.9 Ω between contacts 1 and 2.

```text
54 43 01 03 0A 00 01 02 00 37 27 00 00 FF 00 00 00 00 7F 37
```

| Type (decimal) | Values |
|---|---|
| 0 / 1 | No component / measurement error |
| 10 | Resistance R₁ and optional R₂ in Ω. If both are present, the second contact is shared. |
| 11 | Capacitance in F and optional ESR in Ω |
| 12 | Winding resistance in Ω and inductance in H |
| 20 / 21 | Forward voltage of the first diode / Zener voltage, in V |
| 30 | Bipolar transistor, hFE and Ube in V |
| 31 | FET, threshold or pinch-off voltage and optional Rds |
| 32 / 33 / 34 | IGBT / triac / thyristor with threshold or trigger voltage |

[Tester firmware output](../firmware/tester/patches/tc1_frame.h) · [Windows app decoder](../windows/ui/protocol.js)

## Receive measurements on Linux

You can also view readings in a terminal with BlueZ, a running Bluetooth service and Python with Bleak. On Debian 13, install `bluez` and `python3-bleak` for this receiver test. Close other TC1 viewers first.

```bash
python3 firmware/C3Receiver/tests/ble_probe.py --seconds 60
```

The script reports `read` for the stored result and `notify` for notifications. With BlueZ, a read may trigger a notification with the same contents. This diagnostic script shows both events. Run a fresh measurement on the TC1 to confirm reception.
