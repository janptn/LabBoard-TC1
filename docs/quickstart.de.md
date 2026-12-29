# Multi-Function Tester TC1 (LCR-TC1) – Bluetooth-Schnellstart

[English](english.md) · Deutsch

**LabBoard TC1** überträgt Messwerte und Pinbelegung per Bluetooth LE an einen Windows-PC. Ein ESP32-C3 Super Mini passt ins Originalgehäuse. Die App spricht Englisch und Deutsch. Die Anzeige am Tester bleibt englisch.

## App ausprobieren oder einen umgebauten Tester verbinden

1. Lade [LabBoard-TC1.exe](https://github.com/janptn/LabBoard-TC1/releases/download/v1.1.0/LabBoard-TC1.exe) für Windows 10 (ab Version 2004) oder Windows 11 x64 herunter. Du brauchst die [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/). Die App läuft ohne Python. Sie ist nicht digital signiert. Die Prüfsummen stehen im [Release](https://github.com/janptn/LabBoard-TC1/releases/tag/v1.1.0).
2. Wähle **Demo**, um die App ohne Gerät mit Beispieldaten auszuprobieren. Oben im Fenster kannst du zwischen **English** und **Deutsch** wechseln. Die App merkt sich deine Wahl. Mit **Verbinden** verlässt du die Demo und aktivierst den Bluetooth-Empfang.
3. Für echte Messwerte schließt du andere Empfangsprogramme, aktivierst Bluetooth und schaltest den umgebauten TC1 ein. Warte auf **Verbunden**. **C3-Speicher** kennzeichnet einen zwischengespeicherten Wert mit unbekanntem Messzeitpunkt.
4. Prüfe ein spannungsfreies Bauteil. Im **Verlauf** kannst du eine frühere Messung auswählen, während neue Werte eingehen. Mit **Zur aktuellen Messung** kehrst du zur Live-Anzeige zurück. Wähle CSV oder JSON und klicke vor dem Schließen auf **Speichern …**.

## Vor dem TC1-Umbau

**Steht auf deinem Gerät „Multifunction Tester TCI“?** Das letzte Zeichen in TC1 ist die Ziffer 1. Vergleiche die [Platinenfotos und die P1-Belegung](platine.de.md). Diese Anleitung gilt nur für die blaue LGT8F328P-Platine mit 16-MHz-Quarz und fünfpoligem P1.

> [!WARNING]
> Die Werksfirmware überträgt keine Messwerte. Beim Flashen des Testers gehen die Originalsoftware und die Kalibrierung verloren. Für unser Gerät gibt es keinen gesicherten Rückweg zur Werkssoftware. Lies vor dem Flashen die [vollständige Anleitung](../README.de.md).

1. [Bereite einen klassischen Arduino Uno mit ATmega328P vor](uno.de.md) und [baue die Tester-Firmware oder lade sie herunter](tester.de.md). Die Kennungsabfrage ist vom löschenden Schreibvorgang getrennt. Uno und Tester benötigen unterschiedliche HEX-Dateien.
2. Trenne den Programmer nach dem Flashen bei ausgeschalteten Geräten. Starte den TC1 und kalibriere ihn. [Programmiere den C3 danach einzeln](c3.de.md).
3. Ziehe vor dem Löten den Akku und beide USB-Kabel ab. Nach dem Start sendet das quadratische P1-Pad mit 9.600 Baud, 8N1. Verbinde es über 10 kΩ mit GPIO4 und GPIO4 über 15 kΩ mit GND. Verbinde die Masse beider Platinen direkt. Lege niemals 5 V direkt an einen GPIO des C3.
4. Solange P1 „5“ mit dem 5V-Eingang des C3 verbunden ist, bleibt dessen USB-C-Buchse auch bei ausgeschaltetem Tester frei. Trenne vor der Nutzung von USB-C diese Versorgung. Prüfe nur spannungsfreie Bauteile und entladene Kondensatoren.

[BLE-Datenformat](protokoll.de.md) · [Windows-App und Bauanleitung](../windows/README.de.md) · [Herkunft und Lizenzen](../README.de.md#herkunft-und-lizenzen)
