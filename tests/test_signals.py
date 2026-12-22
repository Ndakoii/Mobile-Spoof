from spoof_lab import signals


def test_clean_emulator_is_flagged_as_emulator_only(clean_adb):
    result = signals.collect(clean_adb)
    ind = result["indicators"]
    assert ind["emulator"]
    assert ind["debuggable_build"]
    assert ind["developer_options"] and ind["usb_debugging"]
    assert not ind["su_binary"]
    assert not ind["mock_location_app"]
    assert not ind["mock_location_fix"]
    assert result["props"]["ro.hardware"] == "ranchu"


def test_spoofed_device_raises_root_and_mock_indicators(spoofed_adb):
    result = signals.collect(spoofed_adb)
    ind = result["indicators"]
    assert ind["su_binary"]
    assert result["root"]["su_paths"] == ["/system/xbin/su"]
    assert ind["mock_location_app"]
    assert ind["mock_location_fix"]


def test_physical_release_build_raises_nothing():
    raw = {
        "props": {
            "ro.kernel.qemu": "",
            "ro.hardware": "qcom",
            "ro.product.model": "SM-A546E",
            "ro.build.fingerprint": "samsung/a54xnsxx/a54x:14/UP1A/release-keys",
            "ro.build.tags": "release-keys",
            "ro.debuggable": "0",
            "ro.secure": "1",
        },
        "root": {"su_paths": [], "which_su": ""},
        "settings": {"development_settings_enabled": "0", "adb_enabled": "0", "mock_location_app": []},
        "location": [],
    }
    assert not any(signals.indicators(raw).values())


def test_parse_packages_ignores_messages():
    assert signals.parse_packages("No operations.\n") == []
    assert signals.parse_packages("com.android.shell\r\ncom.example.fakegps\n") == [
        "com.android.shell",
        "com.example.fakegps",
    ]
