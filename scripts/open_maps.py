"""Get Google Maps past its welcome screens and make it follow the device location.

Only dismissive buttons are pressed; the script never signs in or accepts an offer.
Labels seen on screen are appended to evidence/ui_labels.txt for troubleshooting.
"""

from __future__ import annotations

import re
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

DISMISS = re.compile(r"skip|no,? thanks|not now|dismiss|close|wait", re.IGNORECASE)
LOCATE = re.compile(r"re-?center.*|my location|.*your location", re.IGNORECASE)
FOLLOWING = re.compile(r"enter compass mode", re.IGNORECASE)  # shown once the map tracks the device
LOG = Path("evidence/ui_labels.txt")


def labels(xml: str) -> list[tuple[str, tuple[int, int]]]:
    """Return (label, centre point) for every labelled element of a uiautomator dump."""
    found = []
    for node in ET.fromstring(xml).iter("node"):
        label = node.get("text") or node.get("content-desc")
        bounds = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.get("bounds", ""))
        if label and bounds:
            x1, y1, x2, y2 = map(int, bounds.groups())
            found.append((label, ((x1 + x2) // 2, (y1 + y2) // 2)))
    return found


def find(elements, pattern):
    """Return the first element whose whole label matches the pattern, or None."""
    return next((e for e in elements if pattern.fullmatch(e[0].strip())), None)


def adb(*args: str) -> str:
    done = subprocess.run(["adb", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    return done.stdout


def read_screen():
    adb("shell", "rm", "-f", "/sdcard/ui.xml")
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    xml = adb("exec-out", "cat", "/sdcard/ui.xml")
    elements = labels(xml) if xml.lstrip().startswith("<") else []
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as log:
        log.write(" | ".join(label for label, _ in elements) + "\n")
    return elements


def main() -> None:
    for _ in range(15):
        elements = read_screen()
        if find(elements, FOLLOWING):
            print("Maps follows the device location")
            return
        target = find(elements, DISMISS) or find(elements, LOCATE)
        if target:
            label, (x, y) = target
            print(f"tap: {label}")
            adb("shell", "input", "tap", str(x), str(y))
        time.sleep(4)
    print("location button not found; screenshots may not show the map")


if __name__ == "__main__":
    main()
