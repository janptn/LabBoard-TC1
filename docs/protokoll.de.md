# Messprotokoll v1

[English](protokoll.md) · Deutsch

Der ESP32-C3 empfängt pro abgeschlossenem automatischem Test einen binären Datensatz auf GPIO4 mit 9.600 Baud, 8N1. Der [Parser](../firmware/C3Receiver/Tc1Frame.h) prüft Länge, Signatur, Version und CRC. Bei ungültigen Daten verschiebt er das Empfangsfenster um ein Byte. Er sendet keine Befehle zum TC1.

| Bluetooth LE | Wert |
|---|---|
| Name | `LabBoard-TC1` |
| Dienst | `46c1f400-6e86-4f5c-bf4d-6d3dcd19cd51` |
| Merkmal | `46c1f401-6e86-4f5c-bf4d-6d3dcd19cd51` |
| Zugriff | Read und Notify, maximal 20 Byte pro gültigem Ergebnis |

Zuerst Benachrichtigungen abonnieren, danach einmal lesen. Vor der ersten Messung ist das Merkmal leer. Der C3 speichert den letzten gültigen Datensatz bis zum Abschalten im RAM. Identische Messungen können nacheinander auftreten. Nach einem Neustart kann der Zähler wieder bei 1 beginnen. Das Gerät erfordert keine Kopplung. Andere Empfänger in Reichweite können die Messwerte lesen. Die App wählt den ersten passenden Dienst. Nur einen Tester in Reichweite einschalten.

## Telegramm

| Byte ab 0 | Inhalt |
|---|---|
| 0–2 | `54 43 01` in Hex, Kennung TC und Version |
| 3 | Laufnummer modulo 256 |
| 4–5 | Bauteiltyp, Zusatzflags |
| 6–8 | Kontakte 1–3, 0 bedeutet unbelegt |
| 9–12 | Erste Mantisse, Int32, Little Endian |
| 13 | Erster Zehnerexponent, Int8 |
| 14–17 | Zweite Mantisse, Int32, Little Endian |
| 18 | Zweiter Zehnerexponent, Int8 |
| 19 | CRC-8 über Byte 0–18, Polynom 0x07, Initialwert 0, MSB zuerst, keine Spiegelung oder Schlussverknüpfung |

Jeder Wert ist Mantisse × 10 hoch Exponent. Exponent 127 kennzeichnet ein fehlendes Feld. Beispiel einer Messung am Prototyp mit 10.039 × 10⁻¹ Ω = 1.003,9 Ω zwischen 1 und 2.

```text
54 43 01 03 0A 00 01 02 00 37 27 00 00 FF 00 00 00 00 7F 37
```

| Typ dezimal | Werte |
|---|---|
| 0 / 1 | Kein Bauteil / Messfehler |
| 10 | Widerstand R₁ und optional R₂ in Ω, bei zwei Werten ist der zweite Kontakt gemeinsam |
| 11 | Kapazität in F und optional ESR in Ω |
| 12 | Wicklungswiderstand in Ω und Induktivität in H |
| 20 / 21 | Durchlassspannung der ersten Diode bzw. Zenerspannung in V |
| 30 | Bipolartransistor, hFE und Ube in V |
| 31 | FET, Schwell- oder Abschnürspannung und optional Rds |
| 32 / 33 / 34 | IGBT / Triac / Thyristor mit Schwell- oder Zündspannung |

[Ausgabe in der Tester-Firmware](../firmware/tester/patches/tc1_frame.h) · [Decoder der Windows-App](../windows/ui/protocol.js)

## Empfang unter Linux

Mit BlueZ, laufendem Bluetooth-Dienst und Python mit Bleak ist die Ausgabe auch im Terminal möglich. Unter Debian 13 genügen für den folgenden Empfängertest die Pakete `bluez` und `python3-bleak`. Schließe vorher andere TC1-Ansichten.

```bash
python3 firmware/C3Receiver/tests/ble_probe.py --seconds 60
```

Das Skript meldet `read` für den Speicher und `notify` für Meldungen. Bei BlueZ kann ein Lesevorgang zusätzlich eine gleichlautende Meldung erzeugen. Das Skript ist eine Diagnosehilfe und zeigt beide Ereignisse. Eine neue Messung am TC1 bestätigt den Empfang.
