"""Expected result of each test case, and a check of saved evidence against it."""

from __future__ import annotations

from pathlib import Path

from . import evidence

TOLERANCE = 0.001  # degrees, about 100 m: the emulator rounds coordinates slightly

# Which position each case should report, and the indicators that must be on or off.
EXPECTED = {
    "tc01_clean": ("real", {"mock_location_fix": False, "mock_location_app": False, "developer_options": False}),
    "tc02_geofix": ("fake", {"mock_location_fix": False, "mock_location_app": False, "emulator": True}),
    "tc03_mock": ("fake", {"mock_location_fix": True, "mock_location_app": True}),
    "tc04_devopts": ("real", {"mock_location_fix": False, "developer_options": True}),
    "tc05_root": ("real", {"mock_location_fix": False, "su_binary": True, "debuggable_build": True}),
}


def check_case(result: dict, position: tuple[float, float], indicators: dict[str, bool]) -> list[str]:
    """Return one message per mismatch; an empty list means the case passed."""
    problems = []
    fixes = [f for f in result["location"] if f["provider"] == "gps"]
    if not fixes:
        problems.append("no GPS fix recorded")
    for fix in fixes:
        if abs(fix["lat"] - position[0]) > TOLERANCE or abs(fix["lon"] - position[1]) > TOLERANCE:
            problems.append(f"GPS at {fix['lat']},{fix['lon']}, expected {position[0]},{position[1]}")
    for name, wanted in indicators.items():
        actual = result["indicators"].get(name)
        if actual != wanted:
            problems.append(f"{name} is {actual}, expected {wanted}")
    return problems


def check_all(root: Path, real: tuple[float, float], fake: tuple[float, float]) -> dict[str, list[str]]:
    """Check the latest run of every case. A case that never ran counts as a failure."""
    positions = {"real": real, "fake": fake}
    report = {}
    for case, (where, indicators) in EXPECTED.items():
        try:
            report[case] = check_case(evidence.latest_run(root, case), positions[where], indicators)
        except FileNotFoundError:
            report[case] = ["no evidence found"]
    return report
