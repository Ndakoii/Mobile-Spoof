# Mobile-Spoof

An anti-spoofing test lab for Android. It reproduces **location-spoofing and device-tampering techniques** on an Android emulator, collects the signals a detection SDK would inspect over ADB, and compares a clean run with a spoofed run, the way a QA engineer verifies whether a technique is detected.

> Run it only on an emulator or a device you own.

## Why

Location-based services (betting, banking, streaming) must know where a user really is. Attackers fake GPS, hide root or jailbreak, or run apps on emulators. This lab answers one question per technique: **does it leave a signal a detector can catch?**

## Project layout

```
spoof_lab/        Python package
  adb.py          thin wrapper around the adb CLI
  cli.py          command-line entry point (python -m spoof_lab)
tests/            pytest suite (runs without a device)
docs/             test cases and findings
evidence/         run output: signals, screenshots, logs (git-ignored)
```

## Setup (Windows)

1. Install **Android Studio**, open *Device Manager* and create a virtual device: **Pixel 7, API 34, "Google APIs" image**.
2. Add platform-tools to PATH: `%LOCALAPPDATA%\Android\Sdk\platform-tools`.
3. Start the emulator and check that `adb devices` lists `emulator-5554  device`.
4. Python 3.10+, then `pip install -r requirements-dev.txt`.

## Usage

```powershell
python -m spoof_lab devices
python -m pytest
```

## Roadmap

- [x] **Day 1:** project skeleton, ADB wrapper, `devices` command, tests
- [ ] **Day 2:** emulator setup; `signals` command: emulator build properties, root indicators, Developer options and mock-location settings
- [ ] **Day 3:** location (GPS fix via emulator console, `dumpsys location`, mock flag); `run` command saves signals, screenshot and logcat into `evidence/`
- [ ] **Day 4:** `diff` command with a Markdown report; run TC-01 to TC-05 and record outcomes
- [ ] **Day 5:** findings write-up with screenshots; GitHub Actions CI running the test suite

## Test cases

See [docs/test-cases.md](docs/test-cases.md).
