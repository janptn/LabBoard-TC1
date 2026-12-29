# LCR-TC1 with LGT8F328P – P1 pinout and microscope photos

English · [Deutsch](platine.de.md)

The first two photos show the tester before modification. Several different boards are sold as the TC1. Compare the position of P1, the controller U1 and the PCB traces with your board before you start. Click any photo to see it at full resolution.

| Component side | Traces from P1 to U1 |
|---|---|
| [![TC1 with P1 at the upper left and Micro-USB on the right](images/tc1-platine.jpg)](images/tc1-platine.jpg) | [![P1 above controller U1 and crystal U7 marked 16.000](images/tc1-leiterbahnen.jpg)](images/tc1-leiterbahnen.jpg) |

## Reading P1

Hold the board as shown, with the **5** marking on the left and the **square pad** on the right. The order is reversed when viewed from the solder side.

[![Microscope view of the five P1 contacts with 5 and G on the left and the square pad on the right](images/tc1-p1.png)](images/tc1-p1.png)

| Position in photo | Connection on this TC1 | Programming with the Uno | Taking measurements with the C3 |
|---|---|---|---|
| 1 · left, “5” | Switched supply | Leave open | Power for battery operation¹ |
| 2 · “G” | Ground | GND | GND |
| 3 · center | RESET, U1 pin 29 | D10 via 1 kΩ | Leave open |
| 4 · second from right | PE2, U1 pin 21 | D12 via 1 kΩ | Leave open |
| 5 · square | PE0, U1 pin 18 | D11 via 1 kΩ | Measurement data to GPIO4 via voltage divider |

¹ The modified tester powers the Super Mini through its **5V pin**. **Leave the C3 USB-C port unplugged** whenever that connection is in place. Disconnect the battery and both USB cables before soldering. When powering the C3 separately via USB-C, leave P1 “5” disconnected.

**The square pad serves two purposes.** The [Uno](uno.md) supplies the clock signal on this pad during programming. Once the tester starts, the [modified TC1 firmware](tester.md) sends results through the same pad. For data reception, disconnect the Uno. Connect a 10 kΩ resistor from the square pad to GPIO4 and a 15 kΩ resistor from GPIO4 to GND. Disconnect the C3 circuit from the tester before programming the tester again.

## Identifying this board

| U1 · Main controller | Micro-USB · Charging port |
|---|---|
| [![U1 with eight pins on each side and a circular mark at the bottom left](images/tc1-u1.png)](images/tc1-u1.png) | [![Micro-USB with the two outer pins soldered and the three center pins unconnected](images/tc1-micro-usb.png)](images/tc1-micro-usb.png) |
| The 32-pin chip has no part number. The pinout, 16 MHz crystal and device signature read by the Uno are consistent with an LGT8F328P. The signature alone cannot establish the exact variant. | On this board the three center pins are unconnected. Measurement data therefore travels via P1 and the ESP32-C3. |

<a href="images/tc1-u12.png"><img src="images/tc1-u12.png" alt="Six-pin component U12 next to R18" width="420"></a>

U12 sits near LED U11. Use these parts as landmarks when comparing your board with the overview photo. Leave all six pins of U12 untouched.

## Fitting the ESP32-C3 Super Mini

| Inside the case with the battery connected | Close-up of P1 wiring |
|---|---|
| [![Insulated Super Mini mounted over the blue TC1 board](images/tc1-einbau.jpg)](images/tc1-einbau.jpg) | [![Wires and resistor at the C3 under yellow insulating tape](images/tc1-einbau-p1.jpg)](images/tc1-einbau-p1.jpg) |

The board is rotated relative to the first overview photo. P1 is on the right and the Micro-USB port is at the bottom. The close-up shows the finished assembly. The tape hides part of the voltage divider, so use the [wiring guide](c3.md) to make the connections.

The finished tester and C3 share one battery. Keep the C3 USB-C port unplugged while the 5 V wire is soldered in place. Always disconnect the battery and both USB cables before soldering.
