# Test cases

Each case follows the same flow: set up the device, reproduce the technique, confirm it works, collect signals, then record the outcome.

**Outcome values:** `detected` · `partially detected` · `not detected` · `blocked` (technique could not be reproduced on this OS version).

**Environment:** Android 14 (API 34) emulator, Google APIs x86_64 image, Pixel 7 profile, running in GitHub Actions. No physical device was tested.
**Run:** [emulator run 51073215905](https://github.com/Ndakoii/Mobile-Spoof/actions/runs/51073215905), commit `440a1de`. Steps are automated in [scripts/run_cases.sh](../scripts/run_cases.sh).

| ID | Technique | Steps | Observed signals | Outcome |
| --- | --- | --- | --- | --- |
| TC-01 | Baseline | Developer options off, GPS at Ho Chi Minh City | `emulator`, `debuggable_build`, `su_binary`, `usb_debugging`; fix 10.7769,106.7009, not mock | baseline |
| TC-02 | GPS fix via emulator console | `adb emu geo fix 103.8198 1.3521` | Fix moves to Singapore with **no mock flag**; indicators identical to TC-01 | `partially detected` |
| TC-03 | Mock location provider | Allow `android:mock_location` for the shell, add a test provider for `gps` | `mock_location_app` = `com.android.shell`; `gps` and `fused` fixes flagged `mock` | `detected` |
| TC-04 | Developer options | `settings put global development_settings_enabled 1` | `developer_options` changes from off to on | `detected` |
| TC-05 | Root indicators | Inspect the stock image (nothing is rooted) | `/system/xbin/su` present, `ro.debuggable = 1`; same as TC-01 | `detected` |

## Findings

1. **The mock flag alone is not enough.** TC-02 and TC-03 both fake Singapore, but only TC-03 is flagged. The console feeds the emulated GPS hardware, so Android treats the fix as genuine. TC-02 is only caught by the emulator indicators, which is why it is `partially detected`.
2. **A mock fix outlives its provider.** After the test provider was removed, the fix stayed as the last known location, still flagged. A detector reading it later would report spoofing that has already stopped.
3. **`su` does not prove a user rooted the device.** This emulator image is a `userdebug` build that ships with it.
4. **Developer options is a weak signal.** Ordinary developers enable it too, so it should add to a risk score rather than block on its own.

## Problems found while testing

The [first run](https://github.com/Ndakoii/Mobile-Spoof/actions/runs/51070373883) passed in CI but its evidence was not valid:

- **No location in TC-01 and TC-02.** `dumpsys location` showed the GPS provider `OFF`: Android ignored console fixes because no app was listening. Fixed by opening Google Maps first.
- **False mock flag in TC-04 and TC-05.** The fix left over from TC-03 (same timestamp in all three dumps) leaked into later cases. Fixed by running TC-03 last.

The job was green because the script only collected signals. It now ends with `python -m spoof_lab check`, which fails the job when a case does not match its expected result ([expect.py](../spoof_lab/expect.py)). The results of both runs are kept as regression tests: the first must fail, the second must pass.

## Limitations

- `usb_debugging` is always on, because ADB needs it to collect the signals.
- TC-03 uses the Android shell as the mock provider, not a third-party fake GPS app.
- TC-05 does not root the device or test root hiding.
