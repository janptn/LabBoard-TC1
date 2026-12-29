# LabBoard TC1 für Windows

[English](README.md) · Deutsch

Die App läuft unter Windows 10 ab Version 2004 und Windows 11 auf x64-PCs. Die lokale WebView2 Runtime zeigt die Oberfläche an. C++/WinRT verbindet die App direkt mit dem GATT-Dienst des C3. Die App startet keinen Webserver. Für den Empfang braucht sie keine Administrationsrechte.

## Sprache wählen und Messwerte empfangen

1. Lade [LabBoard-TC1.exe v1.1.0](https://github.com/janptn/LabBoard-TC1/releases/download/v1.1.0/LabBoard-TC1.exe) herunter und öffne sie. Beim ersten Start ist Englisch voreingestellt. Wähle oben **Deutsch** oder **English**. Die Sprache wechselt sofort. Verbindung, Messreihe, Notiz, gewählte Einheiten und ausgewählte Messung bleiben erhalten.
2. Aktiviere Bluetooth und schalte genau einen [umgebauten TC1](../README.de.md) ein. Die App verbindet sich automatisch. **Trennen** gibt die Funkverbindung frei. Für **Demo** zuerst die aktuelle Messreihe speichern und mit **Leeren** entfernen. Über **?** erreichst du Hilfe und Lizenzen.
3. Im **Verlauf** steht die Empfangszeit am PC. **C3-Speicher** kennzeichnet den letzten im C3 gepufferten Wert mit unbekanntem Messzeitpunkt. Um einen früheren Wert festzuhalten, wähle ihn im Verlauf aus. **Zur aktuellen Messung** zeigt wieder das jüngste Ergebnis. Die App zeigt bis zu 100 Einträge an und exportiert die gesamte Messreihe mit bis zu 10.000 Einträgen.

Die App speichert die Sprache in `%LOCALAPPDATA%\LabBoard-TC1\language.txt`. Die WebView2 Runtime verwaltet ihr Profil in `%LOCALAPPDATA%\LabBoard-TC1\WebView`. Die Sprachauswahl gilt für die Windows-App. Das Menü am Tester bleibt englisch.

## Messreihe speichern

Wähle CSV oder JSON und klicke vor dem Schließen auf **Speichern …**. Erst wenn du einen Dateinamen bestätigst, schreibt die App die Messreihe auf die Festplatte. Die Systemschaltflächen im Speicherdialog folgen der Windows-Sprache.

| Dateiformat | Feldtrenner | Dezimalzeichen |
|---|---|---|
| CSV · English | Komma | Punkt |
| CSV · Deutsch | Semikolon | Komma |

CSV enthält die Messwerte in Basiseinheiten und verwendet UTF-8. Die angezeigte Einheit kann davon abweichen. JSON hat in beiden Sprachen dieselbe Struktur und enthält zusätzlich die Herkunft und das ursprüngliche 20-Byte-Paket jeder Messung einschließlich des CRC-Bytes. Bauteilnamen und Fehlermeldungen folgen der gewählten Sprache. Der letzte im C3 gepufferte Wert trägt die Kennzeichnung `read`.

## Aus dem Quellcode bauen

Benötigt werden Python 3.10 oder höher, Visual Studio 2022 oder neuer mit der Workload „Desktopentwicklung mit C++“, einem aktuellen Windows-10/11-SDK inklusive C++/WinRT und [WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).

Aus dem Hauptordner des Projekts ausführen.

```powershell
python windows/build.py
.\windows\build\LabBoard-TC1.exe --demo
```

Der Builder lädt Microsoft.Web.WebView2 1.0.4443.33 von NuGet herunter und prüft das Paket per SHA-256. Er bindet den Loader statisch ein, bettet HTML, CSS, JavaScript und Lizenztexte ein und startet einen Selbsttest. Die einzige zur Weitergabe benötigte Datei ist `windows/build/LabBoard-TC1.exe`. Die WebView2 Runtime muss auf dem Zielgerät vorhanden sein. Das Ergebnis ist nicht digital signiert.

## Tests

```powershell
$app = ".\windows\build\LabBoard-TC1.exe"
(Start-Process -FilePath $app -ArgumentList "--self-test" -WindowStyle Hidden -Wait -PassThru).ExitCode
python -m pip install playwright
python windows/test_ui.py
```

Der Selbsttest prüft die eingebettete Oberfläche in beiden Sprachen mit Beispieldaten. Der separate UI-Test nutzt einen lokal installierten Microsoft Edge und simuliert das Windows-Interface. Er prüft zusätzlich den Sprachwechsel, Datenexport, Schaltzeichen, Einheiten, Verlauf und fehlerhafte Telegramme.

Für die Hardwareprüfung zuerst andere Empfänger schließen. Während der folgenden zwei Minuten am umgebauten Tester ein spannungsfreies Bauteil messen.

```powershell
(Start-Process -FilePath $app -ArgumentList "--check-ble" -WindowStyle Hidden -Wait -PassThru).ExitCode
```

| Rückgabewert | Bedeutung des Bluetooth-Tests |
|---|---|
| 0 | Neue BLE-Meldung mit gültigem Datenformat und Prüfsumme empfangen |
| 3 | Oberfläche konnte nicht initialisiert werden |
| 6 | Nur gültigen Speicherwert erhalten |
| 7 | Verbunden, kein gültiger Messwert |
| 8 | Keine Verbindung innerhalb von zwei Minuten |

[Microsoft · WebView2 als einzelne EXE](https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/static) · [SDK-Lizenz](licenses/WebView2-LICENSE.txt) · [Hinweise](licenses/WebView2-NOTICE.txt)
