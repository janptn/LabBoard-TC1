"""Build the verified TC1 StockSPI firmware without opening any serial port.
SPDX-License-Identifier: EUPL-1.2
LabBoard-TC1 modifications, 2026-12-29
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from io import BytesIO
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.request import urlopen
import zipfile

from patches.protocol import adapt, once
from patches.display import optimize

HERE = Path(__file__).resolve().parent
DEST = HERE / "build" / "TC1-v02-StockSPI.hex"
ARCHIVE = "m-firmware_1.57m_TC1_LGT8F328P_broncode.zip"
URL = ("https://raw.githubusercontent.com/compukit007/CompuKit-TC1-m157/"
       "472a338b8db92f9738ce3bc644582aee563e1c2b/" + ARCHIVE)
SOURCE_SHA = "f6e0f41a0dfabe8b705261fb77752ffac1b9b5c4c693468fef15665c50e47503"
HEX_SHA = "1e351bbb752991690eb6b6c1f27107137300e570a2f36407644833264413daba"
SOURCE_DIR = "v0.2 met TC1-schermen/"
TOOLCHAIN = "7.3.0-atmel3.6.1-arduino7"
FLAGS = (
    "-mmcu=atmega328 -Wall -I. -Ibitmaps -DF_CPU=16000000UL -DOSC_STARTUP=16384 "
    "-gdwarf-2 -std=gnu99 -Os -mcall-prologues -funsigned-char -funsigned-bitfields "
    "-fpack-struct -fshort-enums -flto -mrelax -D__LGT8FX8P__ -DTC1_LANG_EN"
).split()


def toolchain(directory):
    exe = "avr-gcc.exe" if os.name == "nt" else "avr-gcc"
    if directory:
        options = [directory]
    else:
        arduino = Path.home() / ".arduino15"
        if os.name == "nt":
            arduino = Path(os.environ["LOCALAPPDATA"]) / "Arduino15"
        options = [arduino / "packages" / "arduino" / "tools" / "avr-gcc" / TOOLCHAIN / "bin"]
        if shutil.which(exe):
            options.append(Path(shutil.which(exe)).parent)
    for folder in options:
        if (folder / exe).is_file():
            return folder.resolve()
    raise ValueError(f"Arduino AVR-GCC {TOOLCHAIN} fehlt. Mit --tools den bin-Ordner angeben.")


def read_source(local):
    if local is None:
        local = HERE / ARCHIVE
        if not local.exists():
            print("Lade den Quellcode von CompuKit aus dem festgelegten GitHub-Stand.")
            with urlopen(URL, timeout=30) as response:
                return response.read(1778318)
    return local.read_bytes()


def patch_hardware(rel, raw):
    if rel == "config.h":
        return once(raw, b"//#define SERIAL_BITBANG", b"#define SERIAL_BITBANG")
    if rel == "config_328.h":
        for name, value in [(b"PORT", b"_SFR_IO8(0x0E)"), (b"DDR", b"_SFR_IO8(0x0D)"),
                            (b"PIN", b"_SFR_IO8(0x0C)"), (b"TX", b"0")]:
            raw, count = re.subn(rb"(?m)^#define SERIAL_" + name + rb"[ \t]+\w+",
                                 b"#define SERIAL_" + name + b" " + value, raw)
            if count != 1:
                raise ValueError("Unbekannte PE0-Konfiguration")
    elif rel == "main.c":
        # Capture the reset reason before the watchdog setup clears MCUSR.
        hook = b"void TC1_LGT_EarlyWDTInit(void) __attribute__"
        raw = once(raw, hook, b'static volatile uint8_t tc1_reset_flags __attribute__((section(".noinit")));\n' + hook)
        raw = once(raw, b"MCUSR = 0;", b"tc1_reset_flags = MCUSR;\n  MCUSR = 0;")
        raw = once(raw, b"TC1_ColdBootDelayMs(500);",
                   b"TC1_ColdBootDelayMs((tc1_reset_flags & (1 << EXTRF)) ? 15000 : 1500);")
        # Switch the LGT8F328P programming pins to GPIO only after the delay.
        raw = once(raw, b"Serial_Setup();", b"""{
    uint8_t saved_tc1 = SREG;
    __asm__ __volatile__("cli" ::: "memory");
    uint8_t ctrl_tc1 = MCUSR | 0x80;
    MCUSR = ctrl_tc1;
    MCUSR = ctrl_tc1;
    SREG = saved_tc1;
    SERIAL_PORT |= (1 << SERIAL_TX);
    Serial_Setup();
  }""")
    return raw


def prepare(archive, work):
    with zipfile.ZipFile(BytesIO(archive)) as src:
        for name in src.namelist():
            if not name.startswith(SOURCE_DIR):
                continue
            rel = name[len(SOURCE_DIR):]
            if not re.fullmatch(r"(?:bitmaps/)?[a-zA-Z0-9_.-]+\.(?:h|S|c|inc)", rel):
                continue
            out = work / rel
            out.parent.mkdir(exist_ok=True)
            data = patch_hardware(rel, src.read(name))
            out.write_bytes(optimize(rel, adapt(rel, data, work)))
        makefile = src.read(SOURCE_DIR + "Makefile").decode("latin1")
        names = re.findall(r"^OBJECTS_C \+?= (.+)$", makefile, re.M)
        objs = " ".join(names).split() + ["wait.o"]
        if not names or not all(re.fullmatch(r"\w+\.o", name) for name in objs):
            raise ValueError("Unbekannte Objektliste")
        return objs


def compile_image(work, tools, objects):
    def run(tool, *args):
        program = tools / ("avr-" + tool + (".exe" if os.name == "nt" else ""))
        completed = subprocess.run([program, *args], cwd=work, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, timeout=90)
        if completed.returncode:
            raise ValueError(completed.stdout.decode("utf8", "replace")[-2000:])

    def compile_one(obj):
        name = obj[:-2] + (".S" if obj == "wait.o" else ".c")
        run("gcc", *FLAGS, "-c", name, "-o", obj)

    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(compile_one, objects))
    run("gcc", "-mmcu=atmega328", "-flto", "-mrelax", *objects, "-o", "tc1.elf")
    run("objcopy", "-O", "ihex", "-j", ".text", "-j", ".data", "tc1.elf", "tc1.hex")
    # Normalize Intel HEX line endings for byte-identical hashes across hosts.
    result = b"\r\n".join((work / "tc1.hex").read_bytes().splitlines()) + b"\r\n"
    digest = hashlib.sha256(result).hexdigest()
    if digest != HEX_SHA:
        raise ValueError(f"Abweichendes HEX ({digest}). AVR-GCC {TOOLCHAIN} prüfen. Keine Freigabe.")
    return result


def main():
    parser = argparse.ArgumentParser(description="TC1 v0.2 StockSPI bauen und SHA-256 prüfen")
    parser.add_argument("--archive", type=Path, help="Lokales Quellarchiv von CompuKit")
    parser.add_argument("--tools", type=Path, help="bin-Ordner mit avr-gcc und avr-objcopy")
    args = parser.parse_args()
    tools = toolchain(args.tools)
    archive = read_source(args.archive)
    if hashlib.sha256(archive).hexdigest() != SOURCE_SHA:
        raise ValueError("Falsches Quellarchiv. Siehe docs/tester.md.")
    with tempfile.TemporaryDirectory(prefix="tc1-") as tmp:
        work = Path(tmp)
        image = compile_image(work, tools, prepare(archive, work))
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=DEST.parent, delete=False) as out:
        out.write(image)
    Path(out.name).replace(DEST)
    print(f"OK: {DEST.name} (30454 Programmbytes)\nSHA-256: {HEX_SHA}\n{DEST}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        raise SystemExit(f"Build abgebrochen: {error}")
