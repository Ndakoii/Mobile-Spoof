"""Set the emulator's GPS position and read location fixes from `dumpsys location`."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

# Matches e.g. "Location[gps 10.776900,106.700900 hAcc=5.0 et=+3m2s ... mock]".
# The exact format differs between Android versions, so everything after the
# coordinates is kept in `extra` and only searched for the word "mock".
FIX_RE = re.compile(r"Location\[(?P<provider>\w+)\s+(?P<lat>-?\d+(?:\.\d+)?),\s*(?P<lon>-?\d+(?:\.\d+)?)(?P<extra>[^\]]*)\]")


@dataclass(frozen=True)
class Fix:
    provider: str
    lat: float
    lon: float
    mock: bool
    extra: str

    def to_dict(self) -> dict:
        return asdict(self)


def parse_fixes(dumpsys: str) -> list[Fix]:
    """Return the distinct location fixes found in `dumpsys location` output, in order."""
    seen = set()
    fixes = []
    for m in FIX_RE.finditer(dumpsys):
        extra = m.group("extra").strip()
        fix = Fix(
            provider=m.group("provider"),
            lat=float(m.group("lat")),
            lon=float(m.group("lon")),
            mock=bool(re.search(r"\bmock", extra, re.IGNORECASE)),
            extra=extra,
        )
        key = (fix.provider, fix.lat, fix.lon, fix.mock)
        if key not in seen:
            seen.add(key)
            fixes.append(fix)
    return fixes


def set_gps(adb, lat: float, lon: float) -> None:
    """Send a GPS fix through the emulator console. Note: longitude comes first."""
    adb.run("emu", "geo", "fix", lon, lat)
