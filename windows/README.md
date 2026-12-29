# LabBoard TC1 for Windows

English · [Deutsch](README.de.md)

The app runs on x64 PCs with Windows 10 (version 2004 or later) or Windows 11. The local WebView2 Runtime displays the interface. C++/WinRT connects directly to the C3’s GATT service. The app runs without a web server or administrator privileges.

## Choose a language and receive readings

1. Download and run [LabBoard-TC1.exe v1.1.0](https://github.com/janptn/LabBoard-TC1/releases/download/v1.1.0/LabBoard-TC1.exe). The app opens in English the first time. Choose **Deutsch** or **English** in the header. The change takes effect immediately and preserves the connection, history, note, unit choices and selected reading.
2. Enable Bluetooth and switch on just one [modified TC1](../README.md). The app connects automatically. Select **Disconnect** to release the Bluetooth connection. To try **Demo**, first save the current session and select **Clear**. Open **?** for help and licenses.
3. **History** shows the time each reading reached the PC. **C3 memory** marks a cached reading with an unknown measurement time. Select an earlier reading to hold it on screen. **Show latest** returns to the newest result. The app displays up to 100 entries and exports the entire session of up to 10,000 readings.

The app saves your language choice in `%LOCALAPPDATA%\LabBoard-TC1\language.txt`. The WebView2 Runtime keeps its profile in `%LOCALAPPDATA%\LabBoard-TC1\WebView`. The language selector applies to the Windows app. Menus on the tester remain in English.

## Save a session

Select CSV or JSON and click **Save …** before closing the app. The app only writes measurements to disk when you confirm a file name. System buttons in the file dialog follow your Windows language.

| File format | Field separator | Decimal separator |
|---|---|---|
| CSV · English | Comma | Point |
| CSV · Deutsch | Semicolon | Comma |

CSV uses UTF-8 and stores readings in base units. The displayed unit may differ. JSON keeps the same structure in both languages and also includes the source and original 20-byte packet of each reading, including its CRC byte. Component names and error messages follow the selected language. The last reading cached on the C3 is marked `read`.

## Build from source

You’ll need Python 3.10 or later, Visual Studio 2022 or newer with the “Desktop development with C++” workload, a current Windows 10 or 11 SDK including C++/WinRT, and the [WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).

Run these commands from the project root.

```powershell
python windows/build.py
.\windows\build\LabBoard-TC1.exe --demo
```

The build script downloads Microsoft.Web.WebView2 1.0.4443.33 from NuGet and verifies its SHA-256 checksum. It links the loader statically, embeds HTML, CSS, JavaScript and license texts, and runs a self-test. You only need to distribute `windows/build/LabBoard-TC1.exe`. The target PC must have the WebView2 Runtime. The EXE is unsigned.

## Tests

```powershell
$app = ".\windows\build\LabBoard-TC1.exe"
(Start-Process -FilePath $app -ArgumentList "--self-test" -WindowStyle Hidden -Wait -PassThru).ExitCode
python -m pip install playwright
python windows/test_ui.py
```

The self-test checks the embedded interface in both languages using sample readings. The separate UI test uses a local installation of Microsoft Edge and simulates the Windows host. It also checks language switching, exports, circuit symbols, units, history and malformed packets.

For a hardware test, close other receivers first. Within the next two minutes, use the modified tester to measure an unpowered component.

```powershell
(Start-Process -FilePath $app -ArgumentList "--check-ble" -WindowStyle Hidden -Wait -PassThru).ExitCode
```

| Exit code | Bluetooth test result |
|---|---|
| 0 | Received a new BLE notification with a valid format and checksum |
| 3 | Could not initialize the interface |
| 6 | Received only a valid cached reading |
| 7 | Connected without receiving a valid reading |
| 8 | No connection within two minutes |

[Microsoft · WebView2 in a single EXE](https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/static) · [SDK license](licenses/WebView2-LICENSE.txt) · [Notices](licenses/WebView2-NOTICE.txt)
