# tc01_clean vs tc04_devopts

## Indicators

| Indicator | tc01_clean | tc04_devopts |
| --- | --- | --- |
| debuggable_build | true | true |
| developer_options **changed** | false | true |
| emulator | true | true |
| insecure_build | false | false |
| mock_location_app | false | false |
| mock_location_fix | false | false |
| su_binary | true | true |
| test_keys_build | false | false |
| usb_debugging | true | true |

## Changed signals

| Signal | tc01_clean | tc04_devopts |
| --- | --- | --- |
| location | [{"provider": "gps", "lat": 10.776898, "lon": 106.7009, "mock": false, "extra": "hAcc=5.0 et=+1m37s696ms alt=0.0 vAcc=0.5 vel=0.0 sAcc=0.5 bear=0.0 bAcc=30.0 {Bundle[{satellites=0, maxCn0=0, meanCn0=0}"}, {"provider": "fused", "lat": 10.776898, "lon": 106.7009, "mock": false, "extra": "hAcc=5.0 et=+1m37s696ms alt=0.0 vAcc=0.5 vel=0.0 sAcc=0.5"}] | [{"provider": "gps", "lat": 10.776898, "lon": 106.7009, "mock": false, "extra": "hAcc=5.0 et=+2m6s604ms alt=0.0 vAcc=0.5 vel=0.0 sAcc=0.5 bear=0.0 bAcc=30.0 {Bundle[{satellites=0, maxCn0=0, meanCn0=0}"}, {"provider": "fused", "lat": 10.776898, "lon": 106.7009, "mock": false, "extra": "hAcc=5.0 et=+2m6s604ms alt=0.0 vAcc=0.5 vel=0.0 sAcc=0.5"}] |
| settings.development_settings_enabled | "0" | "1" |
