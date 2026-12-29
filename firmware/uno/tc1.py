"""TC1 mit dem TC1Uno programmieren. Ohne Optionen nur lokale HEX-Prüfung."""
import argparse
import hashlib
from pathlib import Path
import re
import struct
import sys
import time

IMAGE = Path(__file__).resolve().parents[1] / "tester/build/TC1-v02-StockSPI.hex"
SHA256 = "1e351bbb752991690eb6b6c1f27107137300e570a2f36407644833264413daba"
PROGRAM_SHA256 = "ac82a3e33986d33c092a817a31c7cbac5af02506702d6d32ed078fc5ec90e819"
SIZE = 30454
PAGE = 128
SWDID = bytes.fromhex("3E A2 50 E9")
# Original Arduino Uno USB bridge IDs. The sketch and target are checked separately.
UNO_IDS = {(v, p) for v in (0x2341, 0x2A03) for p in (0x0043, 0x0001)}


def checked_image(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Keine freigegebene TC1-HEX-Datei. Bitte den StockSPI-Build prüfen.")
    lines = raw.decode("ascii").splitlines()
    if not lines or lines[-1] != ":00000001FF":
        raise ValueError("HEX-Ende fehlt.")
    data = bytearray()
    for line in lines[:-1]:
        record = bytes.fromhex(line[1:])
        if (not line.startswith(":") or len(record) < 5 or record[3] != 0
                or int.from_bytes(record[1:3], "big") != len(data)
                or len(record) != record[0]+5 or sum(record) % 256):
            raise ValueError("Fehler in den HEX-Daten.")
        data.extend(record[4:-1])
    if len(data) != SIZE or hashlib.sha256(data).hexdigest() != PROGRAM_SHA256:
        raise ValueError("Programm stimmt nicht überein.")
    data.extend(b"\xff" * ((-len(data)) % PAGE))
    if len(data) != 238 * PAGE or len(data) > 0x7800:
        raise ValueError("Falscher Adressbereich.")
    return bytes(data)


def report(message):
    print(message, flush=True)


def probe(dev):
    """Single non-erasing ID check with D2 open."""
    def ask(cmd):
        dev.write(cmd + b"\n")
        dev.flush()
        return dev.readline().strip()

    def status():
        r = ask(b"STATUS")
        if not re.fullmatch(rb"TC1UNO/1 DIAG CLK11 DAT12 RST10 DDR=00 PULL=00 INPUT=[0-9A-F]{2}", r):
            raise OSError("Diagnosemodus nicht bestätigt. D2 muss offen sein.")
        return r[-2:]

    if status() != b"1C":
        raise OSError("Keine stabilen High-Pegel. Versorgung und P1 prüfen.")
    reply = ask(b"TC1-ID")
    status()
    if reply != b"SWDID 3EA250E9":
        raise OSError("Unerwartete Kennung. Keine Freigabe zur Programmierung.")
    report("Kennung 3E A2 50 E9 bestätigt. Leseschutz aktiv. Keine Änderung am Flash.")


class Session:
    def __init__(self, dev):
        self.dev = dev

    def request(self, cmd, count=0):
        packet = cmd + b" "
        if self.dev.write(packet) != len(packet):
            raise OSError("Unvollständige Übertragung.")
        reply = self.dev.read(count+2)
        if len(reply) != count+2 or reply[:1] != b"\x14" or reply[-1:] != b"\x10":
            raise OSError(f"Ungültige STK-Antwort auf 0x{cmd[0]:02x}.")
        return reply[1:-1]

    def presence(self):
        r = self.request(b"x", 11)
        if r[:7] != b"TC1ISP2" or r[8:] != b"\x00\x00\x00":
            raise OSError("Falscher Programmer, aktive Ausgänge oder D2-Brücke fehlt.")
        return r[7]

    def identify(self):
        pin = self.presence()
        if self.request(b"1", 7) != b"AVR ISP":
            raise OSError("ISP-Kennung fehlt.")
        report(f"TC1ISP2, D2 aktiv, Eingänge {pin:02X}")
        if pin:
            raise OSError("TC1 muss vor dem Start aus sein. P1 und Versorgung prüfen.")

    def await_target(self):
        report("Bereit. TC1 jetzt einschalten und die Starttaste bis zur Freigabe halten.")
        until = time.monotonic() + 180
        n = 0
        while time.monotonic() < until:
            n = n+1 if self.presence() == 0x1C else 0
            if n == 6:
                break
            time.sleep(.1)
        if n != 6:
            raise TimeoutError("Keine stabilen High-Pegel nach dem Einschalten.")
        for _ in range(2):
            ident = self.request(b"i", 4)
            report("SWDID " + ident.hex(" ").upper())
            if ident != SWDID or self.presence() != 0x1C:
                raise OSError("TC1-Kennung oder Pegel nicht bestätigt.")

    def address(self, offset):
        self.request(b"U" + struct.pack("<H", offset//2))

    def program(self, image):
        if (len(image) != PAGE*238 or image[SIZE:] != b"\xff"*10
                or hashlib.sha256(image[:SIZE]).hexdigest() != PROGRAM_SHA256):
            raise ValueError("Ungeprüftes Programm.")
        self.identify()
        self.await_target()
        report("Ziel erkannt. TC1 wird gelöscht und neu programmiert.")
        # First complete page command asserts reset, checks the ID in the
        # programmer again and erases once. There is no standalone erase.
        try:
            for off in range(0, len(image), PAGE):
                self.address(off)
                self.request(b"d\x00\x80F" + image[off:off+PAGE])
                if off//PAGE in (0, 63, 127, 191, 237):
                    report(f"Schreiben {1+off//PAGE}/238")
            for off in range(0, len(image), PAGE):
                for _ in range(2):
                    self.address(off)
                    if self.request(b"t\x00\x80F", PAGE) == image[off:off+PAGE]:
                        break
                else:
                    raise OSError(f"Zweifache Abweichung auf Seite {off//PAGE+1}.")
                if off//PAGE in (0, 63, 127, 191, 237):
                    report(f"Prüfen {1+off//PAGE}/238")
        except (Exception, KeyboardInterrupt):
            report("Schreibstand unklar. Kein automatischer Neuversuch.")
            raise
        finally:
            # Release D10 even if the readback did not match.
            try:
                self.request(b"Q")
            except OSError:
                report("Reset-Freigabe unbestätigt. Starttaste loslassen. Aufbau stromlos prüfen.")
                raise
        report("30.454 Programmbytes und 10 Füllbytes identisch. Reset frei. Starttaste loslassen.")


def select_port(port, devices):
    matches = [p for p in devices if p.device == port and (p.vid, p.pid) in UNO_IDS]
    if len(matches) != 1:
        raise OSError("Kein eindeutig erkannter Uno am gewählten Port. Siehe docs/uno.md.")
    return matches[0].device


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--image", default=IMAGE, type=Path, help="StockSPI-HEX-Datei mit Referenzprüfsumme")
    parser.add_argument("--port", help="Exakter Gerätename, z. B. COM7")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--probe", action="store_true", help="D2 offen, eingeschalteten TC1 einmal identifizieren")
    mode.add_argument("--check-uno", action="store_true", help="D2 an GND, Uno prüfen, TC1 aus lassen")
    mode.add_argument("--program", action="store_true", help="TC1 vollständig löschen, schreiben und prüfen")
    parser.add_argument("--erase-tc1", action="store_true", help="Verlust von Firmware und Kalibrierung bestätigen")
    a = parser.parse_args(args)
    if a.program != a.erase_tc1:
        parser.error("Löschen erfordert beide Optionen --program und --erase-tc1.")
    if bool(a.port) != (a.probe or a.check_uno or a.program):
        parser.error("--port und genau einen Gerätemodus zusammen angeben.")
    if not (a.probe or a.check_uno):
        image = checked_image(a.image)
        report("HEX OK · 30.454 Programmbytes · 238 Seiten")
    if not a.port:
        return
    from serial import Serial
    from serial.tools.list_ports import comports
    port = select_port(a.port, comports())
    if a.program:
        report("ACHTUNG: Vollständiges Löschen von TC1-Firmware und Kalibrierung nach Zielerkennung.")
    with Serial(port, 115200, timeout=3, write_timeout=2) as dev:
        time.sleep(2.2)
        dev.reset_input_buffer()
        if a.probe:
            probe(dev)
        elif a.check_uno:
            Session(dev).identify()
        else:
            Session(dev).program(image)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ImportError) as error:
        sys.exit(f"Abbruch: {error}")
