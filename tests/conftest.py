import pytest


class FakeAdb:
    """Stands in for spoof_lab.adb.Adb: answers commands from a dict, records what was run."""

    def __init__(self, props=None, shell=None, screenshot=b"PNG"):
        self.props = props or {}
        self.shell_answers = shell or {}
        self.screenshot = screenshot
        self.calls = []

    def getprop(self, name):
        return self.props.get(name, "")

    def shell(self, command, check=True):
        self.calls.append(("shell", command))
        return self.shell_answers.get(command, "")

    def run(self, *args, check=True):
        self.calls.append(tuple(str(a) for a in args))
        if args[:2] == ("logcat", "-d"):
            return "12-18 10:00:00.000 I/Test: hello"
        return ""

    def run_bytes(self, *args, check=True):
        self.calls.append(tuple(str(a) for a in args))
        return self.screenshot


EMULATOR_PROPS = {
    "ro.kernel.qemu": "1",
    "ro.hardware": "ranchu",
    "ro.product.model": "sdk_gphone64_x86_64",
    "ro.build.fingerprint": "google/sdk_gphone64_x86_64/emu64xa:14/UE1A/1:userdebug/dev-keys",
    "ro.build.tags": "dev-keys",
    "ro.debuggable": "1",
    "ro.secure": "1",
}

DUMPSYS_CLEAN = """\
  last location=Location[gps 10.776900,106.700900 hAcc=5.0 et=+3m2s alt=0.0 vAcc=0.5]
  Location[gps 10.776900,106.700900 hAcc=5.0 et=+3m2s alt=0.0 vAcc=0.5]
"""

DUMPSYS_MOCK = """\
  last location=Location[gps 1.352100,103.819800 hAcc=3.0 et=+5m1s mock]
"""


@pytest.fixture
def clean_adb():
    return FakeAdb(
        props=EMULATOR_PROPS,
        shell={
            "settings get global development_settings_enabled": "1",
            "settings get global adb_enabled": "1",
            "appops query-op android:mock_location allow": "No operations.",
            "dumpsys location": DUMPSYS_CLEAN,
        },
    )


@pytest.fixture
def spoofed_adb():
    return FakeAdb(
        props=EMULATOR_PROPS,
        shell={
            "settings get global development_settings_enabled": "1",
            "settings get global adb_enabled": "1",
            "appops query-op android:mock_location allow": "com.example.fakegps",
            "ls /system/xbin/su": "/system/xbin/su",
            "dumpsys location": DUMPSYS_MOCK,
        },
    )
