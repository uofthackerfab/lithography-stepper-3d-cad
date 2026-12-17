"""Tests with a simulated projector. No hardware is necessary.

    uv run --no-project python -m unittest discover tools/projector
"""

import unittest

import projector as p


class FakeProjector:
    """Both endpoints. Answers as DLPU110B describes."""

    def __init__(self, mode=1, power=2, wpc=0, black=0, stuck=False, current_bytes=6):
        self.state = [1023, 1023, 1023]
        self.sent = []
        self.reply = b""
        self.mode, self.power, self.wpc, self.black = mode, power, wpc, black
        self.stuck, self.current_bytes = stuck, current_bytes

    def write(self, packet, timeout=None):
        self.sent.append(bytes(packet))
        destination, opcode = packet[0] & 7, packet[1]
        if packet[0] & p.READ:
            data = {
                (1, 0x00): bytes([self.mode]),
                (4, 0x10): bytes([self.power]),
                (4, 0x40): bytes([0, 1, 0, 0, self.wpc, self.black, 0]),
                (4, 0x84): b"".join(v.to_bytes(2, "little") for v in self.state),
            }[(destination, opcode)]
            if opcode == 0x84:
                data = data[: self.current_bytes]
            self.reply = bytes([destination]) + data
        else:
            if not self.stuck:
                self.state = [int.from_bytes(packet[i : i + 2], "little") for i in (2, 4, 6)]
            self.reply = bytes([destination])

    def read(self, size, timeout=None):
        return self.reply

    def writes(self):
        return [s for s in self.sent if not s[0] & p.READ]


def make(**kw):
    fake = FakeProjector(**kw)
    return fake, p.Projector(fake, fake)


class Tests(unittest.TestCase):
    def test_bytes(self):
        self.assertEqual(p.current_write_packet(150).hex(" "), "44 84 96 00 96 00 96 00")

    def test_read_bytes(self):
        fake, projector = make()
        self.assertEqual(projector.levels(), (1023, 1023, 1023))
        self.assertEqual(fake.sent, [bytes([0x84, 0x84])])

    def test_set(self):
        fake, projector = make()
        self.assertEqual(projector.set_levels(150), (150, 150, 150))
        self.assertEqual(len(fake.writes()), 1)

    def test_limits(self):
        for level in (-1, 0, 50, 151, 874, 1023):
            with self.assertRaises(p.ProjectorError):
                p.current_write_packet(level)

    def test_no_write_when_not_safe(self):
        for kw in ({"mode": 0}, {"power": 1}, {"wpc": 1}, {"black": 1}, {"current_bytes": 4}):
            fake, projector = make(**kw)
            with self.assertRaises(p.ProjectorError):
                projector.set_levels(150)
            self.assertEqual(fake.writes(), [], kw)

    def test_readback_mismatch(self):
        _, projector = make(stuck=True)
        with self.assertRaises(p.ProjectorError):
            projector.set_levels(150)

    def test_replies(self):
        self.assertEqual(p.parse_reply(bytes([4, 7]), 4, 1), b"\x07")
        self.assertEqual(p.parse_reply(bytes([0x14, 1, 0, 7]), 4, 1), b"\x07")
        for raw in (b"", bytes([0x44, 2]), bytes([0x54, 1, 0, 2]), bytes([0x84]),
                    bytes([1, 7]), bytes([4, 7, 7]), bytes([0x14, 9, 0, 7])):  # fmt: skip
            with self.assertRaises(p.ProjectorError):
                p.parse_reply(raw, 4, 1)

    def test_no_flash_or_eeprom_commands(self):
        for destination, opcode, _ in p.READS.values():
            self.assertFalse(destination == 1 and opcode not in (0x00, 0x01))


if __name__ == "__main__":
    unittest.main()
