"""Thin wrapper around the adb command-line tool."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path


class AdbError(RuntimeError):
    """Raised when an adb command exits with a non-zero status."""


@dataclass
class Device:
    serial: str
    state: str
    details: dict[str, str] = field(default_factory=dict)

    @property
    def is_emulator(self) -> bool:
        return self.serial.startswith("emulator-")


def find_adb() -> str | None:
    """Return the path to adb: from PATH first, then the default Android SDK folder."""
    found = shutil.which("adb")
    if found:
        return found
    sdk = Path(os.environ.get("LOCALAPPDATA", "")) / "Android" / "Sdk" / "platform-tools" / "adb.exe"
    return str(sdk) if sdk.is_file() else None


def parse_devices(output: str) -> list[Device]:
    """Parse the output of `adb devices -l` into Device objects."""
    devices = []
    for line in output.splitlines():
        line = line.strip()
        if not line or line.startswith("List of devices") or line.startswith("*"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        details = dict(p.split(":", 1) for p in parts[2:] if ":" in p)
        devices.append(Device(serial=parts[0], state=parts[1], details=details))
    return devices


@dataclass
class Adb:
    serial: str | None = None
    binary: str = "adb"
    timeout: int = 60

    def command(self, *args: object) -> list[str]:
        cmd = [self.binary]
        if self.serial:
            cmd += ["-s", self.serial]
        return cmd + [str(a) for a in args]

    def run_bytes(self, *args: object, check: bool = True) -> bytes:
        result = subprocess.run(self.command(*args), capture_output=True, timeout=self.timeout)
        if check and result.returncode != 0:
            err = result.stderr.decode("utf-8", errors="replace").strip()
            raise AdbError(f"{' '.join(self.command(*args))} failed ({result.returncode}): {err}")
        return result.stdout

    def run(self, *args: object, check: bool = True) -> str:
        return self.run_bytes(*args, check=check).decode("utf-8", errors="replace").strip()

    def shell(self, command: str, check: bool = True) -> str:
        return self.run("shell", command, check=check)

    def getprop(self, name: str) -> str:
        return self.shell(f"getprop {name}")

    def devices(self) -> list[Device]:
        return parse_devices(self.run("devices", "-l"))
