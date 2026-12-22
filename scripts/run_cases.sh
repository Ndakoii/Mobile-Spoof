#!/usr/bin/env bash
# Run TC-01 to TC-05 on the connected emulator, then diff each case against the clean run.
# Changes device settings: use a throwaway emulator only.
set -euo pipefail

HCMC=(--lat 10.7769 --lon 106.7009)
SG_LAT=1.3521
SG_LON=103.8198
lab() { python -m spoof_lab "$@"; }

lab devices

echo "== TC-01 baseline: Developer options off, GPS in Ho Chi Minh City"
adb shell settings put global development_settings_enabled 0
lab run --case tc01_clean "${HCMC[@]}"

echo "== TC-02 GPS moved to Singapore through the emulator console"
lab run --case tc02_geofix --lat "$SG_LAT" --lon "$SG_LON"

echo "== TC-03 mock location provider (shell acts as the mock-location app)"
adb shell appops set com.android.shell android:mock_location allow
adb shell cmd location providers add-test-provider gps
adb shell cmd location providers set-test-provider-enabled gps true
adb shell cmd location providers set-test-provider-location gps --location "$SG_LAT,$SG_LON"
sleep 3
lab run --case tc03_mock
adb shell cmd location providers remove-test-provider gps
adb shell appops set com.android.shell android:mock_location default

echo "== TC-04 Developer options on"
adb shell settings put global development_settings_enabled 1
lab run --case tc04_devopts "${HCMC[@]}"
adb shell settings put global development_settings_enabled 0

echo "== TC-05 root indicators"
lab run --case tc05_root "${HCMC[@]}"
lab signals

for case in tc02_geofix tc03_mock tc04_devopts tc05_root; do
  lab diff --a tc01_clean --b "$case"
done
