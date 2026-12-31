# tc01_clean vs tc03_mock

## Indicators

| Indicator | tc01_clean | tc03_mock |
| --- | --- | --- |
| debuggable_build | true | true |
| developer_options | false | false |
| emulator | true | true |
| insecure_build | false | false |
| mock_location_app **changed** | false | true |
| mock_location_fix **changed** | false | true |
| su_binary | true | true |
| test_keys_build | false | false |
| usb_debugging | true | true |

## Changed signals

| Signal | tc01_clean | tc03_mock |
| --- | --- | --- |
| location | [{"provider": "gps", "lat": 10.776898, "lon": 106.7009, "mock": false, "extra": "hAcc=5.0 et=+1m37s696ms alt=0.0 vAcc=0.5 vel=0.0 sAcc=0.5 bear=0.0 bAcc=30.0 {Bundle[{satellites=0, maxCn0=0, meanCn0=0}"}, {"provider": "fused", "lat": 10.776898, "lon": 106.7009, "mock": false, "extra": "hAcc=5.0 et=+1m37s696ms alt=0.0 vAcc=0.5 vel=0.0 sAcc=0.5"}] | [{"provider": "gps", "lat": 1.3521, "lon": 103.8198, "mock": true, "extra": "hAcc=100.0 et=+2m22s536ms mock"}, {"provider": "fused", "lat": 1.3521, "lon": 103.8198, "mock": true, "extra": "hAcc=100.0 et=+2m22s536ms mock"}] |
| requested.lat | 10.7769 | null |
| requested.lon | 106.7009 | null |
| settings.mock_location_app | [] | ["com.android.shell"] |
