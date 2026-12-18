"""Run a test case on the device and save its evidence to disk."""

from __future__ import annotations

import datetime as dt
import json
import time
from pathlib import Path

from . import location, signals


def run_case(
    adb,
    case: str,
    root: Path,
    lat: float | None = None,
    lon: float | None = None,
    settle: float = 3.0,
    now: dt.datetime | None = None,
) -> Path:
    """Apply the case (optional GPS fix), collect signals, and save evidence.

    Writes into root/<case>/<timestamp>/: signals.json, dumpsys_location.txt,
    screenshot.png and logcat.txt. Returns that folder.
    """
    stamp = (now or dt.datetime.now()).strftime("%Y%m%d-%H%M%S")
    out = Path(root) / case / stamp
    out.mkdir(parents=True, exist_ok=True)

    if lat is not None and lon is not None:
        location.set_gps(adb, lat, lon)
        time.sleep(settle)

    adb.run("logcat", "-c", check=False)
    result = signals.collect(adb)
    result["case"] = case
    result["requested"] = {"lat": lat, "lon": lon}
    result["collected_at"] = stamp

    (out / "signals.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "dumpsys_location.txt").write_text(adb.shell("dumpsys location", check=False), encoding="utf-8")
    (out / "screenshot.png").write_bytes(adb.run_bytes("exec-out", "screencap", "-p", check=False))
    (out / "logcat.txt").write_text(adb.run("logcat", "-d", check=False), encoding="utf-8")
    return out


def latest_run(root: Path, case: str) -> dict:
    """Load signals.json from the most recent run of a case."""
    runs = sorted((Path(root) / case).glob("*/signals.json"))
    if not runs:
        raise FileNotFoundError(f"No runs found for case '{case}' in {root}")
    return json.loads(runs[-1].read_text(encoding="utf-8"))
