"""Command-line entry point: python -m spoof_lab <command>."""

from __future__ import annotations

import argparse
import sys

from .adb import Adb, AdbError, find_adb

NOT_YET = {
    "signals": "Day 3-5",
    "run": "Day 6",
    "diff": "Day 7",
}


def cmd_devices(adb: Adb) -> int:
    devices = adb.devices()
    if not devices:
        print("No device found. Start the emulator, then run: adb devices")
        return 1
    for d in devices:
        kind = "emulator" if d.is_emulator else "device"
        model = d.details.get("model", "?")
        print(f"{d.serial:<20} {d.state:<12} {kind:<9} model={model}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="spoof_lab",
        description="Reproduce spoofing cases on an Android emulator and collect evidence over ADB.",
    )
    parser.add_argument("-s", "--serial", help="adb device serial, e.g. emulator-5554")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("devices", help="list connected devices and emulators")
    for name, day in NOT_YET.items():
        sub.add_parser(name, help=f"(planned: {day})")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.cmd in NOT_YET:
        print(f"'{args.cmd}' is not implemented yet (roadmap: {NOT_YET[args.cmd]}).")
        return 2

    binary = find_adb()
    if binary is None:
        print("adb not found. Install Android Studio and add platform-tools to PATH (see README).")
        return 1

    adb = Adb(serial=args.serial, binary=binary)
    try:
        if args.cmd == "devices":
            return cmd_devices(adb)
    except AdbError as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0
