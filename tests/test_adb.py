import subprocess

import pytest

from spoof_lab.adb import Adb, AdbError, parse_devices

DEVICES_OUTPUT = """\
List of devices attached
emulator-5554          device product:sdk_gphone64_x86_64 model:sdk_gphone64_x86_64 device:emu64xa transport_id:1
R58M12ABCDE            unauthorized usb:1-1 transport_id:2
"""


def test_parse_devices_reads_serial_state_and_details():
    devices = parse_devices(DEVICES_OUTPUT)
    assert [d.serial for d in devices] == ["emulator-5554", "R58M12ABCDE"]
    assert devices[0].state == "device"
    assert devices[0].is_emulator
    assert devices[0].details["model"] == "sdk_gphone64_x86_64"
    assert devices[1].state == "unauthorized"
    assert not devices[1].is_emulator


def test_parse_devices_handles_empty_list():
    assert parse_devices("List of devices attached\n\n") == []


def test_command_adds_serial():
    assert Adb(serial="emulator-5554").command("shell", "getprop") == [
        "adb", "-s", "emulator-5554", "shell", "getprop",
    ]


def fake_run(returncode=0, stdout=b"", stderr=b""):
    def _run(cmd, capture_output, timeout):
        return subprocess.CompletedProcess(cmd, returncode, stdout, stderr)
    return _run


def test_getprop_returns_stripped_text(monkeypatch):
    monkeypatch.setattr(subprocess, "run", fake_run(stdout=b"1\r\n"))
    assert Adb().getprop("ro.kernel.qemu") == "1"


def test_failed_command_raises(monkeypatch):
    monkeypatch.setattr(subprocess, "run", fake_run(returncode=1, stderr=b"no devices/emulators found"))
    with pytest.raises(AdbError, match="no devices"):
        Adb().shell("getprop")
