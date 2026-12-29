# LabBoard TC1 für Windows

Die EXE ist eine kleine x64-Desktopanwendung für Windows 10 ab Version 2004 und Windows 11. Die Oberfläche läuft mit der lokalen WebView2 Runtime. C++/WinRT verbindet die Anwendung direkt mit dem GATT-Dienst des C3. Es wird kein Webserver gestartet. Für den Empfang braucht die App keine Administrationsrechte.

**Anwendung** · [EXE herunterladen](https://github.com/janptn/LabBoard-TC1/releases/latest/download/LabBoard-TC1.exe) und öffnen. Bluetooth aktivieren und genau einen umgebauten TC1 einschalten. **Trennen** gibt die Funkverbindung frei. Für **Demo** zuerst die aktuelle Messreihe sichern und leeren. Über **?** sind die Hilfe und die Lizenztexte erreichbar. Einträge im Verlauf zeigen die Uhrzeit des Empfangs am PC. Es werden bis zu 100 Einträge angezeigt und alle Einträge der Reihe bis zur Grenze von 10.000 exportiert.

**Speichern** · CSV ist eine UTF-8-Datei mit Semikolon als Feldtrenner, Dezimalkomma und Werten in Basiseinheiten. Die angezeigte Einheit kann davon abweichen. JSON bewahrt zusätzlich Prüfsummen, Rohdaten und die Herkunft jeder Messung. Die letzte im C3 gepufferte Messung wird als `read` gekennzeichnet. Die App speichert ausschließlich nach Wahl eines Dateinamens. Die WebView2 Runtime verwaltet ihr Profil in `%LOCALAPPDATA%\LabBoard-TC1\WebView`.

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
(Start-Process -FilePath $app -ArgumentList "--self-test" -Wait -PassThru).ExitCode
python -m pip install playwright
python windows/test_ui.py
```

Der Selbsttest prüft die eingebettete Oberfläche mit Beispieldaten. Der separate UI-Test nutzt einen lokal installierten Microsoft Edge und simuliert das Windows-Interface. Er prüft zusätzlich Datenexport, Schaltzeichen, Einheiten, Verlauf und fehlerhafte Telegramme.

Für die Hardwareprüfung zuerst andere Empfänger schließen. Während der folgenden zwei Minuten am echten Tester eine Messung auslösen.

```powershell
(Start-Process -FilePath $app -ArgumentList "--check-ble" -Wait -PassThru).ExitCode
```

| Rückgabewert | Bedeutung des Bluetooth-Tests |
|---|---|
| 0 | Neue BLE-Meldung mit gültigem Datenformat und Prüfsumme empfangen |
| 3 | Oberfläche konnte nicht initialisiert werden |
| 6 | Nur gültigen Speicherwert erhalten |
| 7 | Verbunden, kein gültiger Messwert |
| 8 | Keine Verbindung innerhalb von zwei Minuten |

[Microsoft · WebView2 als einzelne EXE](https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/static) · [SDK-Lizenz](licenses/WebView2-LICENSE.txt) · [Hinweise](licenses/WebView2-NOTICE.txt)
