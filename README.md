# Mobile-Spoof

[![tests](https://github.com/Ndakoii/Mobile-Spoof/actions/workflows/tests.yml/badge.svg)](https://github.com/Ndakoii/Mobile-Spoof/actions/workflows/tests.yml)

An anti-spoofing test lab for Android. It reproduces **location-spoofing and device-tampering techniques** on an Android emulator, collects the signals a detection SDK would inspect over ADB, and compares a clean run with a spoofed run, the way a QA engineer verifies whether a technique is detected.

> Run it only on an emulator or a device you own.

## Why

Location-based services (betting, banking, streaming) must know where a user really is. Attackers fake GPS, hide root, or run apps on emulators. This lab answers one question per technique: **does it leave a signal a detector can catch?**

## What it checks

| Indicator | Signal |
| --- | --- |
| `emulator` | `ro.kernel.qemu`, `ro.boot.qemu`, `ro.hardware` (goldfish/ranchu), `sdk` model, `generic` fingerprint |
| `test_keys_build`, `debuggable_build`, `insecure_build` | `ro.build.tags`, `ro.debuggable`, `ro.secure` |
| `su_binary` | `su` in common paths, `which su` |
| `developer_options`, `usb_debugging` | `development_settings_enabled`, `adb_enabled` |
| `mock_location_app` | app selected as mock-location provider |
| `mock_location_fix` | a fix in `dumpsys location` flagged as mock |

## Project layout

```
spoof_lab/
  adb.py        thin wrapper around the adb CLI
  signals.py    collect raw signals and turn them into indicators
  location.py   GPS fix via the emulator console, dumpsys location parsing
  evidence.py   run a case and save its evidence
  compare.py    diff two runs, Markdown report
  cli.py        python -m spoof_lab
tests/          pytest suite with a fake adb (no device needed)
docs/           test cases and findings
evidence/       run output (git-ignored)
```

## Setup (Windows)

1. Install **Android Studio**, open *Device Manager* and create a virtual device: **Pixel 7, API 34, "Google APIs" image**.
2. Add platform-tools to PATH: `%LOCALAPPDATA%\Android\Sdk\platform-tools`.
3. Start the emulator and check that `adb devices` lists `emulator-5554  device`.
4. Python 3.10+, then `pip install -r requirements-dev.txt`.

## Usage

```powershell
python -m spoof_lab devices
python -m spoof_lab signals
python -m spoof_lab run --case clean --lat 10.7769 --lon 106.7009
python -m spoof_lab run --case spoof_sg --lat 1.3521 --lon 103.8198
python -m spoof_lab diff --a clean --b spoof_sg
```

`run` writes `signals.json`, `dumpsys_location.txt`, `screenshot.png` and `logcat.txt` into `evidence/<case>/<timestamp>/`. `diff` writes `evidence/diff_<a>_vs_<b>.md`.

## Tests

```powershell
python -m pytest
```

The suite uses a fake adb, so it runs anywhere, including CI. Behaviour on a real emulator (the exact `dumpsys location` format and when the mock flag appears) is recorded in [docs/test-cases.md](docs/test-cases.md).

## Test cases

See [docs/test-cases.md](docs/test-cases.md).
