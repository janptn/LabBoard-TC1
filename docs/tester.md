# Tester-Firmware für die blaue TC1-Platine

**StockSPI v1.0.0** ist die auf dem Prototyp geprüfte Fassung mit englischer Anzeige. Sie basiert auf dem [CompuKit-Port v0.2 der m-Firmware 1.57m](https://github.com/compukit007/CompuKit-TC1-m157/tree/472a338b8db92f9738ce3bc644582aee563e1c2b). Die Bezeichnung StockSPI bezieht sich auf die beibehaltene SPI-Übertragung dieses Ports. Die originale Werkssoftware des Testers ist im Paket nicht enthalten.

> **Vor dem Programmieren die Platine prüfen.** Die hier getestete blaue Platine hat einen LGT8F328P, einen 16-MHz-Quarz, ein ST7735-Display und fünf P1-Kontakte. Andere TC1-Versionen können völlig andere Chips und Anschlüsse haben. Die Gehäuseform reicht zur Identifikation nicht aus. Der Programmiervorgang löscht die vorhandene Software und die Kalibrierung. Ein Rückweg zur Werkssoftware ist bei gesperrtem Speicher nicht gesichert.

## 1. HEX-Datei beziehen

Am einfachsten ist das Archiv `LabBoard-TC1-StockSPI-v1.0.0.zip` aus den [Releases](https://github.com/janptn/LabBoard-TC1/releases). Es enthält die geprüfte HEX-Datei und den vollständigen Quellstand für diese Fassung. Die HEX-Datei muss im entpackten Hauptprojekt unter `firmware/tester/build/TC1-v02-StockSPI.hex` liegen. Wer selbst baut, benötigt das fertige Firmware-Paket nicht.

### Selbst bauen unter Windows

Voraussetzungen sind Python 3.10 oder höher und die Arduino-AVR-Werkzeuge. Getestet wurde Arduino AVR Boards 1.8.8 mit AVR-GCC `7.3.0-atmel3.6.1-arduino7`. In der Arduino IDE lässt sich „Arduino AVR Boards“ über den Boardverwalter installieren. Die Befehle für die Arduino CLI und den anschließenden Build stehen hier.

```powershell
arduino-cli core update-index
arduino-cli core install arduino:avr@1.8.8
python firmware/tester/build.py
```

Der Befehl läuft im Hauptordner des entpackten Projekts. Das Skript arbeitet ohne angeschlossene Geräte. Es liest das [festgelegte Quellarchiv](https://raw.githubusercontent.com/compukit007/CompuKit-TC1-m157/472a338b8db92f9738ce3bc644582aee563e1c2b/m-firmware_1.57m_TC1_LGT8F328P_broncode.zip), prüft dessen SHA-256 und ändert eine temporäre Kopie. Nur ein mit dem geprüften Prototyp übereinstimmendes HEX wird ausgegeben. Ein abweichendes Ergebnis beendet den Build. Eine vorhandene Ausgabedatei bleibt dabei unverändert.

Für einen Offline-Build genügt es, das unveränderte Quellarchiv neben `build.py` zu legen. Der Firmware-Download enthält es bereits. Für andere Speicherorte akzeptiert der Builder die folgenden Optionen. Die Beispielpfade sind durch die eigenen Verzeichnisse zu ersetzen.

```powershell
python firmware/tester/build.py --archive ".\quellen.zip" --tools ".\avr-gcc\bin"
```

### Prüfsummen

| Datei | SHA-256 |
| --- | --- |
| CompuKit-Quellarchiv | `f6e0f41a0dfabe8b705261fb77752ffac1b9b5c4c693468fef15665c50e47503` |
| TC1-v02-StockSPI.hex | `1e351bbb752991690eb6b6c1f27107137300e570a2f36407644833264413daba` |

```powershell
Get-FileHash -Algorithm SHA256 firmware/tester/build/TC1-v02-StockSPI.hex
```

## 2. Mit dem Uno aufspielen

Die [Uno-Anleitung](https://github.com/janptn/LabBoard-TC1/blob/main/docs/uno.md) beschreibt Leitungen, Kennungsprüfung und den gesonderten Schreibbefehl. **Während der Programmierung den ESP32-C3 samt Spannungsteiler vom Tester trennen.** PE0 wird beim Schreiben als Taktleitung gebraucht. Die HEX-Datei gehört auf den LGT8F328P im Tester. Der Uno dient als Programmieradapter.

Im Prototyp wurden 238 Seiten mit je 128 Byte geschrieben und zurückgelesen. Alle 30.454 Programmbytes und zehn Füllbytes stimmten überein. Das prüft den Flashinhalt. Für genaue Messwerte ist ein Abgleich notwendig.

## 3. Starten und kalibrieren

1. Den Programmer bei ausgeschalteten Geräten trennen. Den TC1 mit leerem Prüfsockel starten. Nach einem externen Reset beträgt die vorgesehene Startpause etwa 15 Sekunden, sonst etwa 1,5 Sekunden. Beim ersten Start kann ein Hinweis zur Prüfsumme der Kalibrierung erscheinen.
2. Nach dem Ergebnis die Taste lange drücken und loslassen. Im Menü bewegt ein kurzer Druck den Pfeil, ein langer Druck mit anschließendem Loslassen bestätigt.
3. Vom Eintrag **C** zweimal kurz weiter zu **Calibration** gehen und bestätigen. Nur auf Aufforderung die drei nummerierten Messkontakte 1, 2 und 3 am Prüfsockel miteinander verbinden. Bei der nächsten entsprechenden Anzeige die Brücke wieder entfernen. P1 und die K/A-Kontakte bleiben frei.
4. Einen bekannten Widerstand prüfen. Danach den Funkempfänger nach Anleitung anschließen und Anzeige, Einheit und Kontakte am Tester mit dem PC vergleichen.

## Was ändert sich am Tester?

- **C** bietet Auto, nF, µF und pF. **R** bietet Auto, Ω, kΩ und MΩ. Die Auswahl gilt bis zum Ausschalten. **HOLD** kennzeichnet die umgerechnete letzte Messung.
- Das Display behält die SPI-Routinen des CompuKit-Ports. Längere Startpausen und gezieltes Aktualisieren geänderter Bildbereiche verringern Flackern.
- PE0 sendet nach einem abgeschlossenen automatischen Bauteiltest einen 20-Byte-Datensatz mit 9.600 Baud, 8N1. Ein reiner Einheitenwechsel sendet keinen neuen Messwert. Die separaten Werkzeugmenüs werden nicht übertragen.
- Zum Ausschalten im Menü **Power off** bestätigen. Vom Eintrag **C** aus ist das der sechste kurze Tastendruck.

[Quellennachweis und Lizenz der Tester-Firmware](../firmware/tester/NOTICE.md)
