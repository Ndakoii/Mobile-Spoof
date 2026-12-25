"""Command-line entry point: python -m spoof_lab <command>."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import compare, evidence, expect, signals
from .adb import Adb, AdbError, find_adb


def cmd_devices(adb: Adb, args) -> int:
    devices = adb.devices()
    if not devices:
        print("No device found. Start the emulator, then run: adb devices")
        return 1
    for d in devices:
        kind = "emulator" if d.is_emulator else "device"
        print(f"{d.serial:<20} {d.state:<12} {kind:<9} model={d.details.get('model', '?')}")
    return 0


def cmd_signals(adb: Adb, args) -> int:
    result = signals.collect(adb)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    for name, on in result["indicators"].items():
        print(f"  [{'x' if on else ' '}] {name}")
    for fix in result["location"]:
        print(f"  location: {fix['provider']} {fix['lat']},{fix['lon']} mock={fix['mock']}")
    return 0


def cmd_run(adb: Adb, args) -> int:
    if (args.lat is None) != (args.lon is None):
        print("Give both --lat and --lon, or neither.", file=sys.stderr)
        return 2
    out = evidence.run_case(adb, args.case, Path(args.evidence), args.lat, args.lon, args.settle)
    print(f"[{args.case}] evidence saved to {out}")
    return 0


def cmd_diff(args) -> int:
    root = Path(args.evidence)
    try:
        a, b = evidence.latest_run(root, args.a), evidence.latest_run(root, args.b)
    except FileNotFoundError as exc:
        print(exc, file=sys.stderr)
        return 1
    report = compare.to_markdown(args.a, args.b, a, b)
    path = root / f"diff_{args.a}_vs_{args.b}.md"
    path.write_text(report, encoding="utf-8")
    print(report)
    print(f"Saved to {path}")
    return 0


def cmd_check(args) -> int:
    report = expect.check_all(Path(args.evidence), args.real, args.fake)
    for case, problems in report.items():
        print(f"{'FAIL' if problems else 'PASS'}  {case}")
        for problem in problems:
            print(f"      - {problem}")
    failed = sum(1 for problems in report.values() if problems)
    print(f"{len(report) - failed} passed, {failed} failed")
    return 1 if failed else 0


def position(text: str) -> tuple[float, float]:
    """Parse "LAT,LON" from the command line."""
    lat, lon = text.split(",")
    return float(lat), float(lon)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="spoof_lab",
        description="Reproduce spoofing cases on an Android emulator and collect evidence over ADB.",
    )
    parser.add_argument("-s", "--serial", help="adb device serial, e.g. emulator-5554")
    parser.add_argument("--evidence", default="evidence", help="evidence folder (default: evidence)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("devices", help="list connected devices and emulators")

    p = sub.add_parser("signals", help="print the anti-spoofing indicators of the device")
    p.add_argument("--json", action="store_true", help="print all raw signals as JSON")

    p = sub.add_parser("run", help="run a test case and save its evidence")
    p.add_argument("--case", required=True, help="case name, e.g. clean or spoof_sg")
    p.add_argument("--lat", type=float, help="latitude to set through the emulator console")
    p.add_argument("--lon", type=float, help="longitude to set through the emulator console")
    p.add_argument("--settle", type=float, default=3.0, help="seconds to wait after the GPS fix")

    p = sub.add_parser("diff", help="compare the latest runs of two cases")
    p.add_argument("--a", required=True, help="first case, e.g. clean")
    p.add_argument("--b", required=True, help="second case, e.g. spoof_sg")

    p = sub.add_parser("check", help="check the latest run of TC-01 to TC-05 against the expected results")
    p.add_argument("--real", type=position, required=True, metavar="LAT,LON", help="position before spoofing")
    p.add_argument("--fake", type=position, required=True, metavar="LAT,LON", help="spoofed position")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.cmd == "diff":
        return cmd_diff(args)
    if args.cmd == "check":
        return cmd_check(args)

    binary = find_adb()
    if binary is None:
        print("adb not found. Install Android Studio and add platform-tools to PATH (see README).")
        return 1

    adb = Adb(serial=args.serial, binary=binary)
    handlers = {"devices": cmd_devices, "signals": cmd_signals, "run": cmd_run}
    try:
        return handlers[args.cmd](adb, args)
    except AdbError as exc:
        print(exc, file=sys.stderr)
        return 1
