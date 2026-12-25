import json

import pytest

from spoof_lab import cli, expect

REAL, FAKE = (10.7769, 106.7009), (1.3521, 103.8198)


def result(position, mock=False, **indicators):
    fix = {"provider": "gps", "lat": position[0], "lon": position[1], "mock": mock}
    return {"location": [fix], "indicators": {"mock_location_fix": mock, **indicators}}


@pytest.fixture
def good_runs(tmp_path):
    """Evidence where every case matches its expected result."""
    for case, (where, indicators) in expect.EXPECTED.items():
        data = result(REAL if where == "real" else FAKE, indicators["mock_location_fix"])
        data["indicators"].update(indicators)
        save(tmp_path, case, data)
    return tmp_path


def save(root, case, data):
    folder = root / case / "20261225-100000"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "signals.json").write_text(json.dumps(data), encoding="utf-8")


def check(root):
    return cli.main(["--evidence", str(root), "check", "--real", "10.7769,106.7009", "--fake", "1.3521,103.8198"])


def test_all_cases_pass(good_runs, capsys):
    assert check(good_runs) == 0
    assert "5 passed, 0 failed" in capsys.readouterr().out


def test_leaked_mock_fix_fails(good_runs, capsys):
    save(good_runs, "tc05_root", result(FAKE, mock=True, su_binary=True, debuggable_build=True))
    assert check(good_runs) == 1
    out = capsys.readouterr().out
    assert "FAIL  tc05_root" in out
    assert "mock_location_fix is True, expected False" in out


def test_missing_gps_fix_fails():
    data = {"location": [], "indicators": {}}
    assert expect.check_case(data, REAL, {}) == ["no GPS fix recorded"]


def test_wrong_position_fails_but_rounding_is_tolerated():
    assert expect.check_case(result((10.776898, 106.7009)), REAL, {}) == []
    assert len(expect.check_case(result(REAL), FAKE, {})) == 1


def test_case_that_never_ran_fails(tmp_path):
    assert expect.check_all(tmp_path, REAL, FAKE)["tc01_clean"] == ["no evidence found"]


# Locations and active indicators of the first two emulator runs, copied from their output.
# Run 51070373883 was green in CI although its evidence was wrong.
STOCK = {"emulator", "debuggable_build", "su_binary", "usb_debugging"}
HCMC_FIX = (10.776898, 106.7009, False)
MOCK_FIX = (1.3521, 103.8198, True)
FIRST_RUN = {
    "tc01_clean": (None, STOCK),
    "tc02_geofix": (None, STOCK),
    "tc03_mock": (MOCK_FIX, STOCK | {"mock_location_app", "mock_location_fix"}),
    "tc04_devopts": (MOCK_FIX, STOCK | {"developer_options", "mock_location_fix"}),
    "tc05_root": (MOCK_FIX, STOCK | {"mock_location_fix"}),
}
SECOND_RUN = {
    "tc01_clean": (HCMC_FIX, STOCK),
    "tc02_geofix": ((1.3521, 103.8198, False), STOCK),
    "tc03_mock": (MOCK_FIX, STOCK | {"mock_location_app", "mock_location_fix"}),
    "tc04_devopts": (HCMC_FIX, STOCK | {"developer_options"}),
    "tc05_root": (HCMC_FIX, STOCK),
}


def failed_cases(root, run):
    names = STOCK | {"mock_location_app", "mock_location_fix", "developer_options"}
    for case, (fix, active) in run.items():
        location = [dict(zip(("provider", "lat", "lon", "mock"), ("gps", *fix)))] if fix else []
        save(root, case, {"location": location, "indicators": {name: name in active for name in names}})
    return {case for case, problems in expect.check_all(root, REAL, FAKE).items() if problems}


def test_first_emulator_run_would_have_failed(tmp_path):
    assert failed_cases(tmp_path, FIRST_RUN) == {"tc01_clean", "tc02_geofix", "tc04_devopts", "tc05_root"}


def test_second_emulator_run_passes(tmp_path):
    assert failed_cases(tmp_path, SECOND_RUN) == set()
