# Test cases

Each case follows the same flow: set up the device, reproduce the technique, confirm it works, collect signals, then record the outcome.

**Outcome values:** `detected` · `partially detected` · `not detected` · `blocked` (technique could not be reproduced on this OS version).

| ID | Technique | Steps | Expected signals | Outcome | Evidence |
| --- | --- | --- | --- | --- | --- |
| TC-01 | Baseline (clean emulator) | Start emulator, location at Ho Chi Minh City | Emulator build properties; no mock flag | _todo_ | |
| TC-02 | GPS fix via emulator console | `adb emu geo fix 103.8198 1.3521` | Location changes; is the fix flagged as mock? | _todo_ | |
| TC-03 | Mock-location app | Install a mock-location app and select it in Developer options | `mock_location_app` set; mock flag on fixes | _todo_ | |
| TC-04 | Developer options and USB debugging | Enable Developer options | `development_settings_enabled = 1`, `adb_enabled = 1` | _todo_ | |
| TC-05 | Root indicators | Run a root-detection sample app (e.g. RootBeer) on the emulator | `su` binaries, `test-keys`, `ro.debuggable = 1` | _todo_ | |

## Notes per case

_Write what happened for each case: OS version, exact commands, anything that deviated from the steps._
