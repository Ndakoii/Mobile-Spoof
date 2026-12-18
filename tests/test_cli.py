import datetime as dt

from spoof_lab import cli, evidence


def test_diff_command_writes_report(clean_adb, spoofed_adb, tmp_path, capsys):
    evidence.run_case(clean_adb, "clean", tmp_path, now=dt.datetime(2026, 12, 18, 9, 0, 0))
    evidence.run_case(spoofed_adb, "spoof", tmp_path, now=dt.datetime(2026, 12, 18, 9, 5, 0))

    code = cli.main(["--evidence", str(tmp_path), "diff", "--a", "clean", "--b", "spoof"])

    assert code == 0
    assert (tmp_path / "diff_clean_vs_spoof.md").is_file()
    assert "mock_location_fix **changed**" in capsys.readouterr().out


def test_diff_command_reports_missing_case(tmp_path, capsys):
    code = cli.main(["--evidence", str(tmp_path), "diff", "--a", "clean", "--b", "spoof"])
    assert code == 1
    assert "No runs found" in capsys.readouterr().err


def test_device_command_without_adb(monkeypatch, capsys):
    monkeypatch.setattr(cli, "find_adb", lambda: None)
    assert cli.main(["signals"]) == 1
    assert "adb not found" in capsys.readouterr().out
