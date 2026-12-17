# /// script
# requires-python = ">=3.11"
# dependencies = ["pyusb>=1.2.1"]
# ///
"""Read and set the LED current of a TI DLPDLCR471TPEVM projector over USB.

Protocol: TI DLPU110B (DLPC6540 Programmer's Guide), chapters 15, 16 and 19.
The Hacker Fab stepper software (src/dlpc.py, MIT) uses the same USB path.

    uv run tools/projector/projector.py list
    uv run tools/projector/projector.py status
    uv run tools/projector/projector.py set            (shows the bytes, sends nothing)
    uv run tools/projector/projector.py set --write    (sends them)

The program can send only the commands in READS and the one write in
set_levels(). It has no flash, EEPROM or firmware command.
"""

from __future__ import annotations

import argparse
import sys
import time

TI_VID = 0x0451
KNOWN_PID = 0x7540  # read from our unit on 2026-12-10; its name is "DLPC7540"

# Bits of the header byte (tables 16-2 and 16-4). Bits 0 to 2 are the destination.
READ = 0x80
REPLY = 0x40
R_BUSY, R_ERROR, R_CHECKSUM, R_LENGTH = 0x80, 0x40, 0x20, 0x10

# name: (destination, opcode, number of reply bytes)
READS = {
    "mode": (1, 0x00, 1),  # table 19-4
    "version": (1, 0x01, 14),  # table 19-6
    "flash": (4, 0x03, 3),  # table 19-10
    "power": (4, 0x10, 1),  # table 19-65
    "display": (4, 0x11, 1),  # table 19-66
    "algorithms": (4, 0x40, 7),  # table 19-92
    "illumination": (4, 0x80, 1),  # table 19-90
    "current": (4, 0x84, 6),  # table 19-91
}
CURRENT_WRITE = bytes([REPLY | 4, 0x84])  # table 19-91, with a reply

# TI permits 0 to 874. These limits are narrower, to protect the LEDs.
# 51: the DLPA3005 needs at least 5 % of its full current.
MIN_LEVEL, MAX_LEVEL, DEFAULT_LEVEL = 51, 150, 150

RLIM_OHM = 0.036  # Hacker Fab value for this projector, not measured on our unit

ERRORS = {
    1: "invalid destination", 2: "unknown command", 3: "invalid length",
    4: "buffer too small", 5: "length missing", 6: "checksum mismatch",
    7: "controller not compatible", 8: "read not supported",
    9: "write not supported", 10: "execution failed",
    11: "invalid response length", 12: "buffer full",
}  # fmt: skip
POWER = {0: "reset", 1: "standby", 2: "active"}
DISPLAY = {0: "HDMI", 1: "test pattern", 2: "solid field", 3: "splash", 4: "curtain"}


class ProjectorError(Exception):
    pass


def amps(level: int) -> float:
    return (level + 1) / 1024 * 0.15 / RLIM_OHM


def parse_reply(raw: bytes, destination: int, expected: int) -> bytes:
    """Check a reply packet (table 16-3) and return its data bytes."""
    if not raw:
        raise ProjectorError("The reply is empty.")
    header, body = raw[0], raw[1:]
    if header & R_LENGTH and not header & R_ERROR:
        if len(body) < 2:
            raise ProjectorError(f"The reply is too short: {raw.hex(' ')}")
        n = int.from_bytes(body[:2], "little")
        body = body[2:]
        if n != len(body) - bool(header & R_CHECKSUM):
            raise ProjectorError(f"The reply has a bad length field: {raw.hex(' ')}")
    if header & R_ERROR:
        data = body[2:] if header & R_LENGTH else body
        code = data[0] if data else -1
        raise ProjectorError(f"The projector reports error {code} ({ERRORS.get(code, 'unknown')}).")
    if header & R_BUSY:
        raise ProjectorError("The projector is busy.")
    if header & R_CHECKSUM:
        raise ProjectorError(f"The reply has a checksum that was not requested: {raw.hex(' ')}")
    if header & 0x07 != destination or len(body) != expected:
        raise ProjectorError(f"The reply is not the expected one: {raw.hex(' ')}")
    return body


def current_write_packet(level: int) -> bytes:
    if not MIN_LEVEL <= level <= MAX_LEVEL:
        raise ProjectorError(f"The level must be {MIN_LEVEL} to {MAX_LEVEL}.")
    return CURRENT_WRITE + level.to_bytes(2, "little") * 3


class Projector:
    """`out` and `in_` are the two bulk endpoints of USB interface 0."""

    def __init__(self, out, in_, timeout_ms: int = 1000, verbose: bool = False):
        self.out, self.in_ = out, in_
        self.timeout_ms, self.verbose = timeout_ms, verbose

    def _exchange(self, packet: bytes, destination: int, expected: int) -> bytes:
        if self.verbose:
            print(f"  send  {packet.hex(' ')}")
        try:
            self.out.write(packet, timeout=self.timeout_ms)
            raw = bytes(self.in_.read(512, timeout=self.timeout_ms))
        except Exception:
            time.sleep(0.8)  # after 750 ms the next bytes start a new command (16.4)
            raise
        if self.verbose:
            print(f"  reply {raw.hex(' ')}")
        return parse_reply(raw, destination, expected)

    def read(self, name: str) -> bytes:
        destination, opcode, n = READS[name]
        return self._exchange(bytes([READ | destination, opcode]), destination, n)

    def levels(self) -> tuple[int, ...]:
        data = self.read("current")
        return tuple(int.from_bytes(data[i : i + 2], "little") for i in (0, 2, 4))

    def set_levels(self, level: int) -> tuple[int, ...]:
        """Set red, green and blue to `level`. Return the values read back."""
        packet = current_write_packet(level)
        if not self.read("mode")[0] & 1:
            raise ProjectorError("The projector is in the bootloader. Nothing was sent.")
        if self.read("power")[0] != 2:
            raise ProjectorError("The projector is not active. Nothing was sent.")
        algorithms = self.read("algorithms")
        for index, text in ((4, "White Point Correction"), (5, "Dynamic Black")):
            if algorithms[index] & 1:
                raise ProjectorError(
                    f"{text} is on. TI does not permit this command then. Nothing was sent."
                )
        self.levels()  # the 6-byte reply must be as documented before a write
        self._exchange(packet, 4, 0)
        got = self.levels()
        if got != (level,) * 3:
            raise ProjectorError(f"The projector reads back {got}, not {level}.")
        return got


def backend():
    """Use the arm64 libusb from Homebrew. /usr/local can hold an Intel copy."""
    import os

    import usb.backend.libusb1

    path = "/opt/homebrew/lib/libusb-1.0.dylib"
    find = (lambda _: path) if os.path.exists(path) else None
    found = usb.backend.libusb1.get_backend(find_library=find)
    if found is None:
        raise ProjectorError("libusb is missing. Install it: brew install libusb")
    return found


def describe(dev) -> str:
    def text(name):
        try:
            return getattr(dev, name) or "?"
        except Exception:
            return "?"

    return f"{dev.idVendor:04x}:{dev.idProduct:04x}  {text('manufacturer')}  {text('product')}"


def find_ti(pid: int | None):
    import usb.core

    devices = usb.core.find(find_all=True, idVendor=TI_VID, backend=backend())
    return [d for d in devices if pid is None or d.idProduct == pid]


def connect(pid: int | None, verbose: bool) -> tuple[object, Projector]:
    """Open the projector. Other TI devices have the same vendor number."""
    import usb.core
    import usb.util

    devices = [
        d for d in find_ti(pid) if pid or d.idProduct == KNOWN_PID or "DLPC" in describe(d)
    ]
    if len(devices) != 1:
        raise ProjectorError(
            f"{len(devices)} projectors found, 1 is necessary. "
            "Run `list`. If the projector is there, give its number: --pid 0x...."
        )
    dev = devices[0]
    try:
        config = dev.get_active_configuration()
    except usb.core.USBError:
        dev.set_configuration()
        config = dev.get_active_configuration()

    def bulk(direction):
        return usb.util.find_descriptor(
            config[(0, 0)],
            custom_match=lambda e: usb.util.endpoint_direction(e.bEndpointAddress) == direction
            and usb.util.endpoint_type(e.bmAttributes) == usb.util.ENDPOINT_TYPE_BULK,
        )

    out, in_ = bulk(usb.util.ENDPOINT_OUT), bulk(usb.util.ENDPOINT_IN)
    if out is None or in_ is None:
        raise ProjectorError("Interface 0 does not have the two bulk endpoints of DLPU110B 15.3.")
    return dev, Projector(out, in_, verbose=verbose)


def print_levels(levels) -> None:
    for name, level in zip(("red", "green", "blue"), levels):
        print(f"  {name:5} level {level:4}   about {amps(level):.2f} A")


def cmd_list(args) -> None:
    devices = find_ti(args.pid)
    for dev in devices:
        print(describe(dev))
        for interface in dev.get_active_configuration():
            print(f"  interface {interface.bInterfaceNumber}, class {interface.bInterfaceClass:#04x}")
            for e in interface:
                kind = ("control", "isochronous", "bulk", "interrupt")[e.bmAttributes & 3]
                print(f"    endpoint {e.bEndpointAddress:#04x} {kind}, {e.wMaxPacketSize} bytes")
    if not devices:
        print("No TI USB device found.")


def cmd_status(args) -> None:
    import usb.util

    dev, projector = connect(args.pid, args.verbose)
    try:
        print(describe(dev))

        def show(label, name, function):
            try:
                print(f"{label:13}{function(projector.read(name))}")
            except Exception as error:
                print(f"{label:13}not read: {error}")

        def version(v):
            app = f"{v[0]}.{v[1]}.{int.from_bytes(v[2:4], 'little')}"
            return f"{app}, API {v[7]}.{v[8]}.{int.from_bytes(v[9:11], 'little')} (guide: 4.5.0)"

        show("mode", "mode", lambda v: "main application" if v[0] & 1 else "bootloader")
        show("firmware", "version", version)
        show("flash image", "flash", lambda v: ".".join(map(str, v)))
        show("power", "power", lambda v: POWER.get(v[0], v[0]))
        show("picture", "display", lambda v: DISPLAY.get(v[0], v[0]))
        show("LEDs enabled", "illumination", lambda v: f"{v[0]} (1 red + 2 green + 4 blue)")
        show("white point", "algorithms", lambda v: "ON" if v[4] & 1 else "off")
        show("dyn. black", "algorithms", lambda v: "ON" if v[5] & 1 else "off")
        print("LED current")
        print_levels(projector.levels())
    finally:
        usb.util.dispose_resources(dev)


def cmd_set(args) -> None:
    packet = current_write_packet(args.level)
    print(f"Set red, green and blue to level {args.level} (about {amps(args.level):.2f} A).")
    print(f"Bytes: {packet.hex(' ')}")
    if not args.write:
        print("Nothing was sent. Add --write to send.")
        return
    import usb.util

    dev, projector = connect(args.pid, args.verbose)
    try:
        print("Before")
        print_levels(projector.levels())
        got = projector.set_levels(args.level)
        print("After")
        print_levels(got)
    finally:
        usb.util.dispose_resources(dev)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pid", type=lambda s: int(s, 0), help="USB product number")
    parser.add_argument("--verbose", action="store_true", help="show the bytes")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="show TI USB devices").set_defaults(run=cmd_list)
    sub.add_parser("status", help="read only").set_defaults(run=cmd_status)
    s = sub.add_parser("set", help="set the LED level")
    s.add_argument("--level", type=int, default=DEFAULT_LEVEL)
    s.add_argument("--write", action="store_true", help="send the command")
    s.set_defaults(run=cmd_set)
    args = parser.parse_args()
    try:
        args.run(args)
    except ProjectorError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except Exception as error:
        if type(error).__module__.startswith("usb."):
            print(f"USB error: {error}", file=sys.stderr)
            return 1
        raise
    return 0


if __name__ == "__main__":
    sys.exit(main())
