"""Offline tests. No real serial port is opened."""
import contextlib
import hashlib
import io
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import tc1


class FakeUno:
    def __init__(self):
        self.target = tc1.SWDID
        self.bridge = 0
        self.powered = False
        self.commands = []
        self.memory = bytearray(238 * 128)
        self.corrupt = False
        self.offset = 0

    def write(self, packet):
        assert packet.endswith(b' ')
        cmd, arg = packet[:1], packet[1:-1]
        self.commands.append(cmd)
        body = b''
        if cmd == b'x':
            pins = 0x1C if self.powered or self.commands.count(b'x') > 1 else 0
            body = b'TC1ISP2'+bytes([pins, 0, 0, self.bridge])
        elif cmd == b'1':
            body = b'AVR ISP'
        elif cmd == b'i':
            body = self.target
        elif cmd == b'U':
            self.offset = int.from_bytes(arg, 'little') * 2
            assert not self.offset % 128 and self.offset < len(self.memory)
        elif cmd == b'd':
            assert arg[:3] == b'\0\x80F' and len(arg) == 131
            assert self.commands.count(b'i') == 2
            self.memory[self.offset:self.offset+128] = arg[3:]
        elif cmd == b't':
            assert arg == b'\0\x80F' and self.commands.count(b'd') == 238
            body = bytes(self.memory[self.offset:self.offset+128])
            if self.corrupt:
                body = bytes([body[0]^1])+body[1:]
        else:
            assert cmd == b'Q', packet
        self.reply = b'\x14'+body+b'\x10'
        return len(packet)

    def read(self, n):
        assert n == len(self.reply)
        return self.reply


class HostTest(unittest.TestCase):
    def setUp(self):
        self.uno = FakeUno()
        self.session = tc1.Session(self.uno)
        raw = bytes(i % 256 for i in range(tc1.SIZE))
        self.image = raw + b'\xff'*10
        for p in (patch.object(tc1, 'PROGRAM_SHA256', hashlib.sha256(raw).hexdigest()),
                  patch.object(tc1.time,'sleep'), patch.object(tc1,'report')):
            p.start()
            self.addCleanup(p.stop)

    def test_roundtrip(self):
        self.session.program(self.image)
        self.assertEqual(self.image, self.uno.memory)
        self.assertEqual(self.uno.commands.count(b't'), 238)
        self.assertEqual(self.uno.commands[-1], b'Q')

    def test_verify_failure_releases_reset_without_reprogramming(self):
        self.uno.corrupt = True
        with self.assertRaises(OSError):
            self.session.program(self.image)
        self.assertEqual(self.uno.commands.count(b'd'), 238)
        self.assertEqual(self.uno.commands.count(b't'), 2)
        self.assertEqual(self.uno.commands[-1], b'Q')

    def test_reject_unsafe_initial_state(self):
        for attr, value in [('bridge', 1), ('powered', True), ('target', b'\xff'*4)]:
            with self.subTest(attr=attr):
                fake = FakeUno()
                setattr(fake, attr, value)
                with self.assertRaises(OSError):
                    tc1.Session(fake).program(self.image)
                self.assertNotIn(b'd', fake.commands)
                self.assertNotIn(b'U', fake.commands)

    def test_reject_modified_image(self):
        with self.assertRaises(ValueError):
            self.session.program(b'\x01'+self.image[1:])
        self.assertEqual(self.uno.commands, [])

    def test_port(self):
        device = SimpleNamespace(device="COM7", vid=0x2341, pid=0x0043)
        self.assertEqual(tc1.select_port('COM7', [device]), 'COM7')
        with self.assertRaises(OSError):
            tc1.select_port('COM8', [device])
        with self.assertRaises(OSError):
            tc1.select_port('COM7', [device, device])
        device.vid = 0
        with self.assertRaises(OSError):
            tc1.select_port('COM7', [device])

    def test_require_port_and_confirmation(self):
        for flags in [['--program'], ['--erase-tc1'], ['--program', '--erase-tc1'],
                      ['--port', 'COM7', '--program'], ['--port', 'COM7', '--erase-tc1'],
                      ['--port', 'COM7'], ['--probe']]:
            with self.subTest(flags=flags), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as exc:
                    tc1.main(flags)
                self.assertEqual(exc.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
