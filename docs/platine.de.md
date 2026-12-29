# LCR-TC1 mit LGT8F328P – P1-Pinbelegung und Mikroskopfotos

[English](platine.md) · Deutsch

Die ersten Fotos zeigen den verwendeten Tester vor dem Umbau. Unter dem Namen TC1 gibt es mehrere Platinen. Vergleiche zuerst die Position von P1, den Controller U1 und die Leiterbahnen. Ein Klick auf die Fotos öffnet die volle Auflösung.

| Bauteilseite | Leiterbahnen von P1 zu U1 |
|---|---|
| [![TC1 mit P1 oben links und Micro-USB rechts](images/tc1-platine.jpg)](images/tc1-platine.jpg) | [![P1 über dem Controller U1 und dem mit 16.000 beschrifteten Quarz U7](images/tc1-leiterbahnen.jpg)](images/tc1-leiterbahnen.jpg) |

## P1 ablesen

Halte die Platine wie auf dem Foto. Die Beschriftung **5** steht links, das **quadratische Pad** liegt rechts. Von der Lötseite aus erscheint die Reihenfolge gespiegelt.

[![Mikroskopaufnahme der fünf P1-Kontakte mit 5 und G links und dem quadratischen Pad rechts](images/tc1-p1.png)](images/tc1-p1.png)

| Position im Bild | Verbindung an diesem TC1 | Beim Programmieren mit dem Uno | Im Messbetrieb mit dem C3 |
|---|---|---|---|
| 1 · links, „5“ | Geschaltete Versorgung | Frei lassen | Versorgung im Akkubetrieb¹ |
| 2 · „G“ | Masse | GND | GND |
| 3 · Mitte | RESET, U1 Pin 29 | D10 über 1 kΩ | Frei |
| 4 · zweiter von rechts | PE2, U1 Pin 21 | D12 über 1 kΩ | Frei |
| 5 · Quadrat | PE0, U1 Pin 18 | D11 über 1 kΩ | Messdaten über Spannungsteiler an GPIO4 |

¹ Der umgebaute Tester versorgt den Super Mini über dessen **5V-Pin**. Bei einer festen Verbindung bleibt **USB-C am C3 frei**. Vor dem Löten Akku und beide USB-Kabel entfernen. Bei separater Versorgung über USB-C bleibt P1 „5“ getrennt.

**Das Quadrat hat zwei Aufgaben.** Der [Uno](uno.de.md) gibt hier beim Programmieren den Takt vor. Nach dem Start sendet die [angepasste TC1-Firmware](tester.de.md) hier die Ergebnisse. Für den Empfang führt ein Widerstand von 10 kΩ vom Quadrat an GPIO4 und ein zweiter von 15 kΩ von GPIO4 an GND. Der Uno ist dabei abgezogen. Vor erneutem Programmieren den C3-Zweig vom Tester trennen.

## Woran sich die Variante erkennen lässt

| U1 · Hauptcontroller | Micro-USB · Ladebuchse |
|---|---|
| [![U1 mit acht Anschlüssen auf jeder Seite und runder Markierung unten links](images/tc1-u1.png)](images/tc1-u1.png) | [![Micro-USB mit zwei äußeren Lötstellen und drei freien mittleren Kontakten](images/tc1-micro-usb.png)](images/tc1-micro-usb.png) |
| Auf dem 32-poligen Chip fehlt die Typenbezeichnung. Pinbelegung, 16-MHz-Quarz und die über den Uno gelesene Kennung passen zum LGT8F328P. Die Kennung allein bestimmt die Variante nicht eindeutig. | Die drei mittleren Anschlüsse sind bei diesem Exemplar frei. Die Messdaten nehmen deshalb den Weg über P1 und den ESP32-C3. |

<a href="images/tc1-u12.png"><img src="images/tc1-u12.png" alt="Sechspoliges Bauteil U12 neben R18" width="420"></a>

U12 sitzt nahe der LED U11. Dieser Bereich hilft beim Abgleich mit der Übersicht. Für den Umbau bleiben die sechs Anschlüsse unangetastet.

## Einbau des ESP32-C3 Super Mini

| Innenansicht mit angeschlossenem Akku | Detail der Verdrahtung an P1 |
|---|---|
| [![TC1 mit isoliertem Super Mini über der blauen Platine](images/tc1-einbau.jpg)](images/tc1-einbau.jpg) | [![Leitungen und Widerstand am C3 unter dem gelben Isolierband](images/tc1-einbau-p1.jpg)](images/tc1-einbau-p1.jpg) |

Die Platine ist gegenüber der ersten Übersicht gedreht. P1 liegt rechts und die Micro-USB-Buchse unten. Die Detailaufnahme zeigt den fertigen Aufbau. Das Band verdeckt Teile des Spannungsteilers. Verwende zum Nachbau den [Anschlussplan](c3.de.md).

Am fertigen Gerät laufen Tester und C3 am selben Akku. Die USB-C-Buchse des C3 bleibt bei fest verlöteter 5-V-Leitung frei. Zum Löten immer Akku und beide USB-Kabel abziehen.
