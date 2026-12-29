# LabBoard-TC1 · StockSPI

[English](NOTICE.md) · Deutsch

**Geänderte Firmware · 2026-12-29 · EUPL-1.2**

LabBoard-TC1 ist eine veränderte Fassung des CompuKit-Ports v0.2 für die blaue LGT8F328P-Platine. Die Änderungen vom 29. Dezember 2026 betreffen die PE0-Messwertausgabe, die Startpause für den Programmierzugang, die Display-Initialisierung, das Löschen geänderter Zeilen und die Einheitenwahl für Kapazitäten und Widerstände.

## Urheber und Herkunft

- Component Tester, m-Firmware 1.57m, © 2012–2026 Markus Reschke. Sie basiert auf Arbeiten von Markus Frejek und Karl-Heinz Kübbeler.
- LGT8F328P-Port der m-Firmware 1.42m, © 2021 Arnaud Durand. Daraus stammen Teile des Taktstarts, der EEPROM-Emulation und der Zeitsteuerung.
- Port auf den TC1 mit LGT8F328P, TC1-Oberfläche und niederländische Übersetzung, CompuKit, September 2026. Russische Übersetzung von indman@EEVblog.
- [Originalprojekt und Quellenstand von CompuKit](https://github.com/compukit007/CompuKit-TC1-m157/tree/472a338b8db92f9738ce3bc644582aee563e1c2b) mit den [ursprünglichen Lizenzhinweisen](https://github.com/compukit007/CompuKit-TC1-m157/blob/472a338b8db92f9738ce3bc644582aee563e1c2b/README.md#credits-and-license).
- Registerbelegung zur Gegenprüfung im [LGT8F-Kern](https://github.com/dbuezas/lgt8fx/blob/0a84e83102c9dc3d2d8483643bcdfe4b2d131f88/lgt8f/cores/lgt8f/lgtx8p.h).

## Lizenz und Quellcode

Für die Tester-Firmware und die Anpassungen in diesem Verzeichnis gilt die [European Union Public Licence v1.2](LICENSE). Sämtliche ursprünglichen Hinweise bleiben im unveränderten Quellarchiv erhalten. Das Firmware-Paket enthält dieses Archiv, die Änderungen in `patches/`, das Build-Skript, den Lizenztext und Hinweise zu den Laufzeitbibliotheken. Der Quellstand im Repository bezieht bei Bedarf das Originalarchiv über die im [Build-Skript](build.py) hinterlegte URL.

Die Firmware wird für den Nachbau ohne Gewähr bereitgestellt. Die vollständigen Bestimmungen einschließlich der Haftungsregelungen stehen im Lizenztext. Genannte Marken und Produktnamen gehören ihren jeweiligen Inhabern.
