# Multi-Function Tester TC1 (LCR-TC1) – Bluetooth-Umbau mit ESP32-C3 und Windows-App

[English](README.md) · Deutsch

**LabBoard TC1** verbindet den Transistortester per Bluetooth LE mit dem PC. Du misst wie gewohnt auf Knopfdruck. Ein ESP32-C3 Super Mini im Gehäuse überträgt Messwerte und Pinbelegung an die Windows-App. Dort kannst du Bauteile vergleichen und Messreihen als CSV oder JSON speichern. Display und Akkubetrieb bleiben erhalten.

[**Windows-App herunterladen · x64**](https://github.com/janptn/LabBoard-TC1/releases/download/v1.1.0/LabBoard-TC1.exe) · [Firmware und Prüfsummen](https://github.com/janptn/LabBoard-TC1/releases/tag/v1.1.0) · [Platinenfotos](docs/platine.de.md) · [Schnellstart](docs/quickstart.de.md)

![Windows-App für den LCR-TC1 mit Widerstandswert, Schaltzeichen, Pinbelegung und Messverlauf im Demo-Modus](docs/images/windows-app-de.png)

*Mit **Demo** kannst du die App vor dem Umbau mit Beispieldaten ausprobieren. Beim ersten Start ist Englisch voreingestellt. Wähle oben **Deutsch**, um die Sprache jederzeit zu wechseln.*

## Passt der Bluetooth-Umbau zu meinem Bauteiltester?

**„Multifunction Tester TCI“ oder „TC1“?** Auf dem [Gerätefoto in der Anleitung](https://dosya.motorobit.com/pdf/lcr-tc1.pdf#page=1) steht „Multi-function Tester - TC1“ mit der Ziffer **1**. Sie kann wie ein großes **I** aussehen. Auch unter der Bezeichnung **LCR-TC1** gibt es unterschiedliche Platinen. Vergleiche deshalb vor dem Umbau [deine Platine mit den Mikroskopfotos](docs/platine.de.md).

Getestet wurde die **blaue Platine mit LGT8F328P, 16-MHz-Quarz und fünfpoligem P1**.

> [!WARNING]
> Das Flashen des Testers löscht die Originalsoftware und Kalibrierung. Für das Referenzgerät gibt es keinen gesicherten Rückweg. Mit der unveränderten Werksfirmware liefert die App keine Messwerte.

| Vor dem Umbau | Eingebauter ESP32-C3 |
|---|---|
| [![Blaue TC1-Platine mit dem fünfpoligen Programmieranschluss P1](docs/images/tc1-platine.jpg)](docs/platine.de.md) | [![ESP32-C3 Super Mini im weißen Gehäuse des TC1 mit angeschlossenem Akku](docs/images/tc1-einbau.jpg)](docs/images/tc1-einbau-p1.jpg) |

## Wie kommen die Messwerte vom TC1 auf den PC?

Die Micro-USB-Buchse versorgt bei diesem Gerät den Tester mit Strom und lädt den Akku. Für die Datenübertragung zum PC brauchst du die [angepasste TC1-Firmware](docs/tester.de.md) und den [Bluetooth-Empfänger im Gehäuse](docs/c3.de.md).

Der entscheidende Anschluss ist **P1**. Während des Programmierens liegt am quadratischen Pad der Takt an. Nach der Startphase verwendet die angepasste Tester-Firmware dieselbe Leitung für die Messdaten. Der Super Mini hört über einen Spannungsteiler mit und sendet jedes Ergebnis als 20 Byte über Bluetooth LE.

<p align="center"><a href="docs/platine.de.md"><img src="docs/images/tc1-p1.png" width="600" alt="Mikroskopaufnahme von P1. Die 5 steht links, das quadratische Pad ist rechts."></a></p>

## Was zeigt die LabBoard-TC1-App an?

- Bauteil, Messwerte, Einheiten und belegte Prüfkontakte auf einen Blick. Für einzelne Widerstände, Kondensatoren, Spulen und einfache Dioden erscheint ein Schaltzeichen.
- Umschalten zwischen Ω, kΩ und MΩ oder beispielsweise zwischen nF und µF. Bei Einzelwiderständen zeigt die App den nächsten E24-Wert und die prozentuale Abweichung.
- Je nach Bauteil zusätzliche Werte wie ESR, Durchlassspannung oder Stromverstärkung. Die App bekommt die abgeschlossenen automatischen Bauteiltests. Spezialmenüs werden nicht gespiegelt.
- Eine Messung im Verlauf anklicken, während neue Ergebnisse weiter eingehen. Die Messreihe lässt sich mit einer Notiz als CSV oder JSON lokal speichern.

## Windows-App starten und den TC1 per Bluetooth verbinden

1. [LabBoard-TC1.exe](https://github.com/janptn/LabBoard-TC1/releases/download/v1.1.0/LabBoard-TC1.exe) auf Windows 10 (ab Version 2004) oder Windows 11 **x64** herunterladen und öffnen. Zum Ausprobieren ohne Gerät **Demo** wählen. Die EXE ist nicht digital signiert. Prüfsummen liegen im [Release](https://github.com/janptn/LabBoard-TC1/releases/tag/v1.1.0).
2. Für den Empfang Bluetooth einschalten, andere TC1-Empfängerprogramme schließen und den umgebauten Tester starten. Die App verbindet sich automatisch mit dem ersten passenden Empfänger. Eine manuelle Kopplung entfällt.
3. Sobald **Verbunden** erscheint, ein spannungsfreies Bauteil testen. **C3-Speicher** kennzeichnet den letzten gespeicherten Wert. Neue Messungen tragen die Empfangszeit.

Die App nutzt die [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/), die auf vielen Windows-PCs vorhanden ist. Die Oberfläche und die Auswertung sind eingebettet. Es gibt kein Konto, keinen Cloud-Dienst und keine Installation von Python für die Mess-App. Eine andere LabBoard-Installation ist ebenfalls nicht erforderlich.

## TC1-Firmware mit dem Arduino Uno flashen und den ESP32-C3 einbauen

Benötigt werden ein passender TC1, ein klassischer Arduino Uno mit ATmega328P, ein ESP32-C3 Super Mini, dreimal 1 kΩ für den Programmer, je einmal 10 kΩ und 15 kΩ für die Datenleitung, dünne Leitungen und Isoliermaterial. Halte ein Multimeter und ein USB-Datenkabel bereit.

| Schritt | Anleitung |
|---|---|
| 1 · Modell bestimmen | [Fotos und Leiterbahnen vergleichen](docs/platine.de.md). Erst prüfen, dann löten. |
| 2 · Quellen und Tester-HEX | [Quellcode v1.1.0](https://github.com/janptn/LabBoard-TC1/archive/refs/tags/v1.1.0.zip) entpacken. [StockSPI-Firmware](docs/tester.de.md) selbst bauen oder das geprüfte [Firmwarepaket v1.0.0](https://github.com/janptn/LabBoard-TC1/releases/download/v1.1.0/LabBoard-TC1-StockSPI-v1.0.0.zip) verwenden. |
| 3 · Uno als Programmer | [Uno vorbereiten, P1 verdrahten und Kennung abfragen](docs/uno.de.md). Der Schreibvorgang braucht einen eigenen Befehl und die D2-Brücke. |
| 4 · TC1 testen | [Display prüfen, kalibrieren und Einheiten wählen](docs/tester.de.md#3-starten-und-kalibrieren). |
| 5 · Bluetooth einbauen | [C3 einzeln programmieren, Spannungsteiler aufbauen und Akkubetrieb prüfen](docs/c3.de.md). |

> [!IMPORTANT]
> Vor dem Löten Akku und USB-Kabel abziehen. Beim Programmieren des TC1 den C3 samt Teiler abtrennen. Bei fester Verbindung von P1 „5“ zum 5V-Pin des Super Mini bleibt dessen USB-C-Buchse frei. Keine 5 V an GPIO4 oder 3V3 legen. Nur spannungsfreie Bauteile und entladene Kondensatoren testen.

## Was ist geprüft?

Am gezeigten Einzelgerät wurden alle 238 Flash-Seiten nach dem Schreiben verglichen. Getestet wurden außerdem die Anzeige mit C- und R-Auswahl, der Funkempfang unter Windows und Linux sowie der Akkubetrieb mit eingebautem C3. Die Windows-EXE hat eine neue Messung vom echten Gerät empfangen. Die Laufzeit und die Genauigkeit aller Messbereiche wurden nicht systematisch vermessen.

[Windows-App selbst bauen](windows/README.de.md) · [Offenes Datenformat und Linux-Test](docs/protokoll.de.md) · [Tester-Quellen und Änderungen](firmware/tester/NOTICE.de.md)

## Herkunft und Lizenzen

Die Messfunktionen beruhen auf der m-Firmware von Markus Reschke und dem [CompuKit-Port für den TC1](https://github.com/compukit007/CompuKit-TC1-m157). Der Uno-Generator nutzt lokal das [ISP-Beispiel von dbuezas/lgt8fx](https://github.com/dbuezas/lgt8fx). Vielen Dank an die Entwickler dieser Projekte.

- Eigene Windows-Anwendung und C3-Empfänger sowie eigener Begleitcode unter [MIT](LICENSE). Hinweise zum WebView2Loader unter [windows/licenses](windows/licenses).
- Tester-Firmware samt abgeleiteten Änderungen unter [EUPL-1.2](firmware/tester/LICENSE). Das Firmwarepaket enthält den dazugehörigen Quellstand.
- Die Originaldateien des Uno-ISP-Beispiels werden erst lokal beim Bauen bezogen. Sie sind von der MIT-Freigabe ausgenommen. [Herkunft und Details](docs/uno.de.md#herkunft-und-grenzen).
- Fotos des Aufbaus und Mikroskopaufnahmen © 2026 janptn. Die MIT-Freigabe für den Code umfasst diese Fotos nicht.
