# TC1-Firmware mit dem Arduino Uno auf den LGT8F328P flashen

[English](uno.md) · Deutsch

**Dieser Umbau löscht die Werksfirmware, einen eventuell vorhandenen Bootloader und die Kalibrierung des TC1.** Für das getestete Gerät gibt es kein Backup der gesperrten Werkssoftware. Die Kennungsabfrage in Schritt 3 ändert den Flash nicht. Wer den Originalzustand behalten möchte, hört dort auf.

Die Anleitung gilt für die [blaue Platine mit P1 und 16-MHz-Quarz](platine.de.md). Unter dem Namen TC1 gibt es auch Geräte mit anderen Controllern. Prüfe die Leiterbahnen und die Orientierung selbst. Die Chipkennung allein belegt keine passende Display- oder Messschaltung.

## 1. Den Uno vorbereiten

Du brauchst einen klassischen **Arduino Uno mit ATmega328P, 5 V und 16 MHz**, ein USB-Datenkabel, drei Widerstände mit je 1 kΩ und eine Drahtbrücke. Der Sketch verwendet AVR-Register. Ein Uno R4 ist dafür ungeeignet. Das PC-Skript akzeptiert die Uno-USB-Kennungen mit VID 2341 oder 2A03 und PID 0001 oder 0043. Andere USB-Brücken wie CH340 sind in dieser Anleitung nicht freigegeben.

Führe alle Befehle im Hauptverzeichnis des entpackten Projekts aus. Die Beispiele verwenden Windows, Python 3.10, [Arduino CLI](https://docs.arduino.cc/arduino-cli/installation/) 0.35.3 im Suchpfad und Arduino AVR Boards 1.8.8. Die Windows-Messanwendung öffnet keine Programmierschnittstelle. Für den Umbau brauchst du die folgenden Werkzeuge nur einmal.

```powershell
python -m pip install pyserial==3.5
arduino-cli core update-index
arduino-cli core install arduino:avr@1.8.8
python firmware/uno/build.py
python firmware/uno/test_host.py
```

Der Build lädt drei festgelegte ISP-Dateien herunter, prüft deren SHA-256 und erzeugt den Sketch in `firmware/uno/build/TC1Uno`. Die Option `--cli` akzeptiert auch den Pfad zur ausführbaren Arduino CLI. Bei vorhandenem Quellstand lässt sich mit `--source-dir` der unveränderte Ordner mit den drei Originaldateien angeben. Der Offline-Test simuliert den Programmer. Keiner dieser Schritte öffnet einen seriellen Port.

**Jetzt nur den Uno anschließen.** Alle Kabel zu P1 und die Brücke D2–GND bleiben ab. Der Upload ersetzt den bisherigen Uno-Sketch. Verwende einen freien Uno oder sichere vorher dein bisheriges Projekt. Finde den richtigen Port durch Abziehen und Wiederanstecken. Ersetze in allen Beispielen `COM7` durch deinen Port. Schließe vor dem Upload den seriellen Monitor.

```powershell
arduino-cli board list
arduino-cli upload --fqbn arduino:avr:uno --port COM7 --verify --input-file firmware/uno/build/output/TC1Uno.ino.hex firmware/uno/build/TC1Uno
```

Der [Upload mit anschließender Prüfung](https://docs.arduino.cc/arduino-cli/commands-reference/arduino-cli_upload/) verwendet den normalen Uno-Bootloader. Die getestete Datei enthält 6.904 Programmbytes. Ihre HEX-Datei hat im Referenzaufbau die SHA-256 `66070d69e417d6b5a2872b1baa862c770b040bdc93f5193851069e85dff0efec`.

## 2. P1 verdrahten

Vor dem Verdrahten den Uno vom USB trennen, den Tester ausschalten, Micro-USB abziehen und den Akku abstecken. Den ESP32-C3 samt Spannungsteiler und Versorgung vollständig von P1 trennen. Den Prüfsockel leer lassen. Der Uno bekommt während des gesamten Vorgangs **keine Versorgungsleitung** vom TC1.

![P1 mit der 5 links und dem Quadrat rechts](images/tc1-p1.png)

| P1 von links nach rechts wie im Foto | Anschluss am Uno |
| --- | --- |
| 5 | Frei lassen |
| G | Direkt an GND |
| Mitte, RESET | Über 1 kΩ an D10 |
| PE2, Daten | Über 1 kΩ an D12 |
| Quadrat, PE0, Takt | Über 1 kΩ an **D11** |

Jede Signalleitung hat einen eigenen Serienwiderstand. **D13 bleibt frei**. Der Pin kann beim Start des Uno Impulse erzeugen. D2 wählt den Betriebsmodus und geht ausschließlich an den Uno selbst. Der Programmierablauf nutzt den automatischen Neustart des Uno beim Öffnen des seriellen Ports. Lass den RESET-Pin des Uno frei.

Am Referenzgerät lief die abschließende Programmierung mit einer eigenen, stabilen Versorgung über die Micro-USB-Buchse des TC1 bei abgestecktem Akku. Diese Buchse dient auf der fotografierten Platine nur der Stromversorgung. Bestätige vor dem Löschen, dass dein Gerät in dieser Konfiguration zuverlässig läuft. Bei einer anderen Revision oder instabiler Versorgung aufhören.

## 3. Kennung abfragen

D2 offen lassen. Erst den Uno an USB anschließen, dann den TC1 über seine eigene Buchse versorgen, einschalten und die Starttaste loslassen. Im Diagnosemodus führt der folgende Befehl eine Kennungsabfrage aus.

```powershell
python firmware/uno/tc1.py --port COM7 --probe
```

Erwartet wird `3E A2 50 E9`. Die Kennung zeigt den Leseschutz an. Es erfolgt kein Auslesen der Originalfirmware. Bei einer abweichenden Antwort nicht fortfahren. Doppelt prüfen, ob D11 zum Quadrat und D12 zum benachbarten Pad führt.

## 4. Die beiden Firmwaredateien auseinanderhalten

Die HEX-Datei aus Schritt 1 gehört nur auf den Uno. Erzeuge für den **Tester** die [StockSPI-Fassung](tester.de.md). Prüfe sie lokal mit dem zweiten Befehl.

```powershell
python firmware/tester/build.py
python firmware/uno/tc1.py
```

Der Host erwartet `firmware/tester/build/TC1-v02-StockSPI.hex` mit SHA-256 `1e351bbb752991690eb6b6c1f27107137300e570a2f36407644833264413daba`. Er prüft zusätzlich die Intel-HEX-Prüfsummen, den zusammenhängenden Adressbereich und den Inhalt der 30.454 Programmbytes. Ein anderer Speicherort ist mit `--image` möglich. Die Prüfsummen bleiben verbindlich.

## 5. Programmiermodus und einmaliger Schreibvorgang

1. TC1 ausschalten und seine Versorgung abziehen. Dann den Uno vom USB trennen. D2 am Uno mit einem freien **Uno-GND** verbinden. Die vier Leitungen zu P1 bleiben unverändert.
2. Nur den Uno wieder anschließen. Der TC1 bleibt aus. Kontrolliere den Programmer mit dem folgenden Befehl.

```powershell
python firmware/uno/tc1.py --port COM7 --check-uno
```

Es muss `TC1ISP2, D2 aktiv, Eingänge 00` erscheinen. Bei anderen Pegeln den Aufbau stromlos prüfen. Spätestens jetzt sicherstellen, dass der Prüfsockel leer und der C3 abgetrennt ist.

**Ab hier wird der TC1 nach zweimal passender Kennung automatisch vollständig gelöscht.** Die Originalsoftware und Kalibrierung gehen verloren. Gib den folgenden Befehl nur ein, wenn du das ausdrücklich möchtest.

```powershell
python firmware/uno/tc1.py --port COM7 --program --erase-tc1
```

3. Warte auf **Bereit**. Versorge den TC1 über seine eigene Micro-USB-Buchse und halte seine Starttaste gedrückt. Der Host wartet bis zu drei Minuten auf stabile Pegel. Nach zwei gültigen Kennungen startet die Übertragung. Die Brücke D2–GND, alle Leitungen und die Versorgung unverändert lassen. Das Display kann vorübergehend dunkel sein.
4. Der Uno hält den Tester über D10 im Reset und schreibt 238 Blöcke zu je 128 Byte. Der Host vergleicht jeden Block einschließlich der zehn Füllbytes. Beim Referenzgerät dauerte Schreiben und Prüfen zusammen rund 16 Sekunden. Erst bei **Reset frei** die Taste loslassen. Nach einem externen Reset kann der Start der neuen Firmware zusätzlich rund 15 Sekunden dauern.
5. Die erste Prüfsummenmeldung kann von der gelöschten Kalibrierung stammen. Prüfe Display und Menü. Schalte danach den TC1 aus, trenne seine Versorgung, ziehe Uno-USB ab und entferne den Uno samt D2-Brücke. Vor dem Anlöten des C3 den Akku abgesteckt lassen. Führe die Kalibrierung nach [der Tester-Anleitung](tester.de.md) aus.

**Bei einem Abbruch** die Starttaste loslassen und stromlos Verkabelung, Steckkontakte und Versorgung prüfen. Ab dem ersten Schreibpaket kann das Programm unvollständig sein. Ein abweichender Block wird höchstens ein zweites Mal gelesen. Es gibt keinen automatischen erneuten Lösch- oder Schreibversuch. Nach einem Übertragungsfehler ist auch die Freigabe von RESET unter Umständen unbestätigt. Eine Wiederherstellung der Werkssoftware ist hier nicht enthalten.

## Herkunft und Grenzen

Der Generator verwendet [dbuezas/lgt8fx, ISP-Beispiel am festgelegten Commit](https://github.com/dbuezas/lgt8fx/tree/0a84e83102c9dc3d2d8483643bcdfe4b2d131f88/lgt8f/libraries/ISP/examples/ISP). Der Originalsketch nennt David Buezas, brother_yan, SuperUserNameMan und Randall Bohn. Die Anmerkungen und Urhebervermerke bleiben beim lokalen Bau erhalten. Die ISP-Originaldateien und das erzeugte Uno-Binärprogramm sind in diesem Repository nicht enthalten.

LabBoard ergänzt D11 als Takt, den Diagnosemodus, die D2-Brücke, Kennungs- und Pegelprüfungen sowie die Reset-Steuerung. Verwende für den Tester den hier beschriebenen Host. Ein allgemeines ISP-Programm kann eigene Löschaufträge senden. Die Taktleitung auf PE0 dient später als Messwertausgang. Nach dem Start der neuen Firmware steht sie daher nur vorübergehend als Programmierleitung zur Verfügung.
