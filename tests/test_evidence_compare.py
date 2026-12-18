import datetime as dt
import json

from spoof_lab import compare, evidence, signals


def test_run_case_writes_all_evidence_files(clean_adb, tmp_path):
    out = evidence.run_case(
        clean_adb, "spoof_sg", tmp_path, lat=1.3521, lon=103.8198, settle=0,
        now=dt.datetime(2026, 12, 18, 10, 0, 0),
    )
    assert out == tmp_path / "spoof_sg" / "20261218-100000"
    assert {p.name for p in out.iterdir()} == {"signals.json", "dumpsys_location.txt", "screenshot.png", "logcat.txt"}
    saved = json.loads((out / "signals.json").read_text(encoding="utf-8"))
    assert saved["case"] == "spoof_sg"
    assert saved["requested"] == {"lat": 1.3521, "lon": 103.8198}
    assert ("emu", "geo", "fix", "103.8198", "1.3521") in clean_adb.calls
    assert (out / "screenshot.png").read_bytes() == b"PNG"


def test_latest_run_picks_newest(clean_adb, tmp_path):
    evidence.run_case(clean_adb, "clean", tmp_path, now=dt.datetime(2026, 12, 18, 9, 0, 0))
    evidence.run_case(clean_adb, "clean", tmp_path, now=dt.datetime(2026, 12, 18, 11, 0, 0))
    assert evidence.latest_run(tmp_path, "clean")["collected_at"] == "20261218-110000"


def test_diff_and_report_show_what_changed(clean_adb, spoofed_adb):
    a, b = signals.collect(clean_adb), signals.collect(spoofed_adb)
    changed = {key for key, _, _ in compare.diff(a, b)}
    assert "settings.mock_location_app" in changed
    assert "indicators.mock_location_fix" in changed
    assert "props.ro.hardware" not in changed

    report = compare.to_markdown("clean", "spoofed", a, b)
    assert "| mock_location_fix **changed** | false | true |" in report
    assert "settings.mock_location_app" in report


def test_identical_runs_report_no_change(clean_adb):
    a = signals.collect(clean_adb)
    assert compare.diff(a, a) == []
    assert "No raw signal changed." in compare.to_markdown("x", "y", a, a)
