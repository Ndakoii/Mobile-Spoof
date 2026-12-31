#!/usr/bin/env bash
# Run TC-01 to TC-05 on the connected emulator, then diff each case against the clean run.
# Changes device settings: use a throwaway emulator only.
set -euo pipefail

HCMC=(--lat 10.7769 --lon 106.7009 --settle 12)
SG_LAT=1.3521
SG_LON=103.8198
MAPS=com.google.android.apps.maps
lab() { python -m spoof_lab "$@"; }

lab devices

echo "== Setup: Android ignores GPS fixes unless an app is listening, so keep Maps open"
adb shell settings put global hide_error_dialogs 1 # slow runners trigger "isn't responding" popups
sleep 15 # let the launcher and Play services finish starting
for permission in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION; do
  adb shell pm grant "$MAPS" "android.permission.$permission" || echo "could not grant $permission"
done
adb shell monkey -p "$MAPS" -c android.intent.category.LAUNCHER 1 || echo "could not open Maps"
sleep 15
adb emu geo fix 106.7009 10.7769
python scripts/open_maps.py

echo "== TC-01 baseline: Developer options off, GPS in Ho Chi Minh City"
adb shell settings put global development_settings_enabled 0
lab run --case tc01_clean "${HCMC[@]}"

echo "== TC-02 GPS moved to Singapore through the emulator console"
lab run --case tc02_geofix --lat "$SG_LAT" --lon "$SG_LON" --settle 12

echo "== TC-04 Developer options on"
adb shell settings put global development_settings_enabled 1
lab run --case tc04_devopts "${HCMC[@]}"
adb shell settings put global development_settings_enabled 0

echo "== TC-05 root indicators"
lab run --case tc05_root "${HCMC[@]}"

# Last on purpose: Android keeps the mock fix as the last known location after the
# provider is removed, which would show up as a false mock flag in later cases.
echo "== TC-03 mock location provider (shell acts as the mock-location app)"
adb shell appops set com.android.shell android:mock_location allow
adb shell cmd location providers add-test-provider gps
adb shell cmd location providers set-test-provider-enabled gps true
adb shell cmd location providers set-test-provider-location gps --location "$SG_LAT,$SG_LON"
sleep 12 # give Maps time to move and draw
lab run --case tc03_mock
adb shell cmd location providers remove-test-provider gps
adb shell appops set com.android.shell android:mock_location default

for case in tc02_geofix tc03_mock tc04_devopts tc05_root; do
  lab diff --a tc01_clean --b "$case"
done

echo "== Check every case against its expected result (fails the job on a mismatch)"
lab check --real 10.7769,106.7009 --fake "$SG_LAT,$SG_LON"
