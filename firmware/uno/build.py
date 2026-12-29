"""Build the TC1Uno programmer from pinned upstream inputs. Never opens a port."""
import argparse
import hashlib
from pathlib import Path
import subprocess
from urllib.request import urlopen

REV = "0a84e83102c9dc3d2d8483643bcdfe4b2d131f88"
ROOT = Path(__file__).resolve().parent
WORK = ROOT / "build"
SKETCH = WORK / "TC1Uno"
OUTPUT = WORK / "output"
HASH = {
    "ISP.ino": "2d14298b96504d2f9de3c999f1b56441c757a6a55b62328ba8ee89d471fb9c36",
    "swd_lgt8fx8p.cpp": "f92ff7c70d718b67af381b47d6aaa0a21ba29618f834f1602850f9f4f945dfc3",
    "swd_lgt8fx8p.h": "e9f4f75e60ebc41c5665be2c6c416cc10bafe876aa100714aced64f091f5d4e3",
}


def source(name, directory):
    path = (directory or WORK / "upstream") / name
    if path.exists() or directory is not None:
        data = path.read_bytes()
    else:
        url = f"https://raw.githubusercontent.com/dbuezas/lgt8fx/{REV}/lgt8f/libraries/ISP/examples/ISP/{name}"
        with urlopen(url, timeout=30) as result:
            data = result.read(50000)
    if hashlib.sha256(data).hexdigest() != HASH[name]:
        raise ValueError(f"{name} passt nicht zum festgelegten Quellstand.")
    if not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    return data.decode("utf-8")


def change(text, before, after):
    if text.count(before) != 1:
        raise ValueError(before)
    return text.replace(before,after)

def section(text, start, end, new):
    x = text.index(start)
    y = text.index(end,x)
    return text[:x] + new + text[y:]

def build(directory, cli):
    SKETCH.mkdir(exist_ok=True,parents=True)
    h = source("swd_lgt8fx8p.h", directory)
    h = change(h,"(1 << 5)\t// PB5","(1 << 3)\t// PB3 D11, avoid boot LED on D13")
    h = section(h,"#define SWD_CRACK", "uint8_t SWD_UnLock", "")
    cpp = source("swd_lgt8fx8p.cpp", directory)
    cpp = section(cpp,"// Unlocks the read protection","uint32_t SWD_EEE_Read","")
    cpp = section(cpp,"// chip_erase:","uint8_t SWD_UnLock","")
    cpp = section(cpp,"  if (swdid[0] == 0x3f &&","  if (swdid[0] == 0x3e) // first unlock",
                  "  if (chip_erase != SWD_CHIP_ERASE) return 0;\n")
    cpp = section(cpp,"  if (chip_erase == SWD_CHIP_ERASE)","  if (swdid[0] == 0x3e) // first unlock\n    {",
                  "  SWD_ChipErase();\n")
    cpp = change(cpp,"  SWD_ReadSWDID(swdid);\n  SWD_SWDEN();",
        """  SWD_ReadSWDID(swdid);
  if ((swdid[0] != 0x3e && swdid[0] != 0x3f) ||
      (uint8_t)swdid[1] != 0xa2 || (uint8_t)swdid[2] != 0x50 ||
      (uint8_t)swdid[3] != 0xe9) return 0;
  SWD_SWDEN();""")
    # Keep upstream credit and comments. Only a deliberately selected ISP
    # session can dispatch the STK500 commands. No lock-write commands.
    s = source("ISP.ino", directory)
    s = change(s,"// SWC:         13:","// SWC:         11:")
    s = change(s,"void setup() ", '#include "diagnose.h"\nvoid setup() ')
    s = change(s,"  SWD_init();\n  uart_begin();","  probeSetup();\n  uart_begin();\n  if (!ispSelected) return;")
    s = change(s,"void loop(void) \n{","void loop(void) \n{\n  if (!ispSelected) { probeLoop(); return; }")
    s = section(s, "  digitalWrite(RESET, HIGH);", "// Sends length bytes", """  pmode = 0;
  if (!ispSelected || digitalRead(2) != LOW) { releaseTarget(); return; }
  resetLow();
  delayMicroseconds(60);
  if ((PINB & targetMask) != (SWDIF_CLK | SWDIF_DAT)) { releaseTarget(); return; }
  SWD_init();
  SWD_Idle(10);
  pmode = SWD_UnLock(chip_erase);
  if (!pmode) releaseTarget();
}

void end_pmode()
{
  if (pmode) SWD_exit();
  pmode = 0;
  chip_erased = 0;
  releaseTarget();
}

""")
    s = section(s, "    // \"write lock", "  } else if(buff[0] == 0xac && buff[1] == 0x80)",
                "    if (getch() == CRC_EOP) { uart_putc(STK_INSYNC); uart_putc(0xff); uart_putc(STK_FAILED); }\n")
    # Keep D10 low from entry into the destructive operation up to final verify.
    # The host sends full 128-byte pages. Check framing before any erase.
    s = section(s, "    if (!chip_erased)\n      {\n        // Erase", "  if (memtype == 'E')", """    fill(length);
    if (getch() != CRC_EOP) { uart_putc(STK_NOSYNC); return; }
    if (!ispSelected || digitalRead(2) != LOW || length != 128 ||
        (address & 63) || (uint16_t)address >= 0x3c00 || (!chip_erased && address != 0)) {
      uart_putc(STK_INSYNC);
      uart_putc(STK_FAILED);
      return;
    }
    if (!chip_erased) {
      if (pmode) end_pmode();
      start_pmode(SWD_CHIP_ERASE);
      chip_erased = pmode;
    }
    uart_putc(STK_INSYNC);
    uart_putc(pmode ? write_flash_pages(length) : STK_FAILED);
    return;
  }
""")
    # Identify our own ISP and sense the unpowered tester without driving P1.
    s = change(s, "  case '0': // signon", """  case 'x':
    if (getch() != CRC_EOP) { uart_putc(STK_NOSYNC); break; }
    uart_putc(STK_INSYNC);
    uart_puts("TC1ISP2");
    uart_putc(PINB & targetMask);
    uart_putc(DDRB & targetMask);
    uart_putc(PORTB & targetMask);
    uart_putc(digitalRead(2));
    uart_putc(STK_OK);
    break;
  case 'i':
    if (getch() != CRC_EOP) { uart_putc(STK_NOSYNC); break; }
    uart_putc(STK_INSYNC);
    if (!pmode && digitalRead(2)==LOW && idleHigh()) {
      char id[4];
      uint8_t saved=SREG;
      noInterrupts();
      SWD_init();
      SWD_Idle(10);
      SWD_ReadSWDID(id);
      releaseTarget();
      SREG=saved;
      for (uint8_t i=0; i<4; ++i) uart_putc(id[i]);
      uart_putc(STK_OK);
    } else {
      uart_putc(STK_FAILED);
    }
    break;
  case '0': // signon""")
    if any(v in cpp+h+s for v in ("SWD_CRACK","crack()","digitalWrite(RESET, HIGH)")):
        raise ValueError("Unexpected code in ISP")
    for name,value in (("TC1Uno.ino",s),("swd_lgt8fx8p.cpp",cpp),("swd_lgt8fx8p.h",h)):
        (SKETCH/name).write_bytes(value.encode())
    (SKETCH/"diagnose.h").write_bytes(Path(__file__).with_name("diagnose.h").read_bytes())
    subprocess.run([cli, "compile", "--fqbn", "arduino:avr:uno",
                    "--build-path", OUTPUT, SKETCH], check=True)
    hexfile = OUTPUT / "TC1Uno.ino.hex"
    print(hexfile)
    print("SHA256", hashlib.sha256(hexfile.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", default="arduino-cli", help="Pfad zu arduino-cli")
    parser.add_argument("--source-dir", type=Path,
                        help="Lokale, unveränderte ISP-Quellen verwenden (offline)")
    args = parser.parse_args()
    build(args.source_dir, args.cli)
