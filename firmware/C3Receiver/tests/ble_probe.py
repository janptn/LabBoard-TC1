"""Passive measurement check via the TC1 GATT service. No writes to the TC1."""
import argparse
import asyncio
from datetime import datetime
import json
from pathlib import Path
import struct
import time
from bleak import BleakClient, BleakScanner

SERVICE = "46c1f400-6e86-4f5c-bf4d-6d3dcd19cd51"
VALUE = "46c1f401-6e86-4f5c-bf4d-6d3dcd19cd51"
NAME = "LabBoard-TC1"

def decode(raw):
    if len(raw) != 20 or raw[:3] != b"TC\x01":
        raise ValueError("Format oder Länge falsch")
    crc = 0
    for byte in raw[:-1]:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ (7 if crc & 128 else 0)) & 255
    if crc != raw[-1]:
        raise ValueError("CRC stimmt nicht")
    def field(offset):
        v, scale = struct.unpack_from("<ib", raw, offset)
        return None if scale == 127 else [v,scale]
    return dict(seq=raw[3],type=raw[4],flags=raw[5],pins=list(raw[6:9]),x=field(9),y=field(14))

async def check(seconds, path):
    devices = {}
    def advertised(device, adv):
        if SERVICE in adv.service_uuids and (adv.local_name == NAME or device.name == NAME):
            devices[device.address] = device
    async with BleakScanner(detection_callback=advertised, service_uuids=[SERVICE]):
        for _ in range(50):
            await asyncio.sleep(.2)
            if devices:
                await asyncio.sleep(1.0)
                break
    if len(devices) != 1:
        raise RuntimeError(f"{len(devices)} passende TC1-Empfänger sichtbar")
    print("LabBoard-TC1 gefunden",flush=True)
    count=0
    def received(source, data):
        nonlocal count
        if not data:
            print("Noch kein Messwert gespeichert",flush=True)
            return
        entry=dict(time=datetime.now().astimezone().isoformat(),source=source,hex=data.hex())
        try:
            entry.update(decode(data))
            count+=1
        except ValueError as exc:
            entry["error"]=str(exc)
        text=json.dumps(entry,ensure_ascii=False)
        print(text,flush=True)
        if path:
            with path.open("a",encoding="utf-8") as log:
                print(text,file=log)
    async with BleakClient(next(iter(devices.values())),timeout=15) as client:
        service=client.services.get_service(SERVICE)
        char=service.get_characteristic(VALUE) if service else None
        if not char or not {"read","notify"}.issubset(char.properties):
            raise RuntimeError("Messdienst fehlt oder ist inkompatibel")
        await client.start_notify(char,lambda sender,data:received("notify",data))
        print("Verbunden, Benachrichtigungen aktiv",flush=True)
        received("read",await client.read_gatt_char(char,use_cached=False))
        until=time.monotonic()+seconds
        while client.is_connected and time.monotonic()<until:
            await asyncio.sleep(.2)
        if not client.is_connected:
            raise ConnectionError("C3 hat die Verbindung beendet")
        await client.stop_notify(char)
    print(f"Verbindung getrennt. {count} gültige Datensätze inklusive möglichem Speicherwert.",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds",type=int,default=5)
    parser.add_argument("--log",type=Path)
    opt=parser.parse_args()
    asyncio.run(check(opt.seconds,opt.log))
