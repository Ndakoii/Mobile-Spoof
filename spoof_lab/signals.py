"""Collect the device signals an anti-spoofing SDK typically inspects, and flag suspicious ones."""

from __future__ import annotations

import re

from . import location

# System properties that commonly reveal an emulator or a modified build.
PROPS = [
    "ro.kernel.qemu",
    "ro.boot.qemu",
    "ro.hardware",
    "ro.product.model",
    "ro.product.manufacturer",
    "ro.build.fingerprint",
    "ro.build.tags",
    "ro.build.type",
    "ro.debuggable",
    "ro.secure",
    "ro.build.version.release",
    "ro.build.version.sdk",
]

SU_PATHS = [
    "/system/bin/su",
    "/system/xbin/su",
    "/sbin/su",
    "/su/bin/su",
    "/data/local/xbin/su",
    "/data/local/bin/su",
]

EMULATOR_HARDWARE = {"goldfish", "ranchu", "vbox86"}

SETTINGS = {
    "development_settings_enabled": ("global", "development_settings_enabled"),
    "adb_enabled": ("global", "adb_enabled"),
}

# Since Android 6 the selected mock-location app is an app-op, not a secure setting.
MOCK_APP_QUERY = "appops query-op android:mock_location allow"
PACKAGE_RE = re.compile(r"[A-Za-z]\w*(?:\.\w+)+")


def parse_packages(output: str) -> list[str]:
    """Keep only lines that are a package name (drops messages like "No operations.")."""
    return [line.strip() for line in output.splitlines() if PACKAGE_RE.fullmatch(line.strip())]


def collect(adb) -> dict:
    """Read properties, root indicators, settings and location fixes from the device."""
    props = {name: adb.getprop(name) for name in PROPS}

    su_found = []
    for path in SU_PATHS:
        out = adb.shell(f"ls {path}", check=False)
        if out.strip() == path:
            su_found.append(path)
    which_su = adb.shell("which su", check=False).strip()

    settings = {
        key: adb.shell(f"settings get {namespace} {name}", check=False).strip()
        for key, (namespace, name) in SETTINGS.items()
    }

    settings["mock_location_app"] = parse_packages(adb.shell(MOCK_APP_QUERY, check=False))

    fixes = location.parse_fixes(adb.shell("dumpsys location", check=False))

    signals = {
        "props": props,
        "root": {"su_paths": su_found, "which_su": which_su},
        "settings": settings,
        "location": [fix.to_dict() for fix in fixes],
    }
    signals["indicators"] = indicators(signals)
    return signals


def indicators(signals: dict) -> dict[str, bool]:
    """Turn raw signals into named yes/no indicators of tampering or emulation."""
    props = signals["props"]
    root = signals["root"]
    settings = signals["settings"]
    model = props.get("ro.product.model", "").lower()
    fingerprint = props.get("ro.build.fingerprint", "").lower()

    return {
        "emulator": (
            props.get("ro.kernel.qemu") == "1"
            or props.get("ro.boot.qemu") == "1"
            or props.get("ro.hardware", "") in EMULATOR_HARDWARE
            or "sdk" in model
            or fingerprint.startswith("generic")
        ),
        "test_keys_build": "test-keys" in props.get("ro.build.tags", ""),
        "debuggable_build": props.get("ro.debuggable") == "1",
        "insecure_build": props.get("ro.secure") == "0",
        "su_binary": bool(root["su_paths"] or root["which_su"]),
        "developer_options": settings.get("development_settings_enabled") == "1",
        "usb_debugging": settings.get("adb_enabled") == "1",
        "mock_location_app": bool(settings.get("mock_location_app")),
        "mock_location_fix": any(fix["mock"] for fix in signals["location"]),
    }
