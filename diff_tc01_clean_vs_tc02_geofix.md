# tc01_clean vs tc02_geofix

## Indicators

| Indicator | tc01_clean | tc02_geofix |
| --- | --- | --- |
| debuggable_build | true | true |
| developer_options | false | false |
| emulator | true | true |
| insecure_build | false | false |
| mock_location_app | false | false |
| mock_location_fix | false | false |
| su_binary | true | true |
| test_keys_build | false | false |
| usb_debugging | true | true |

## Changed signals

| Signal | tc01_clean | tc02_geofix |
| --- | --- | --- |
| location | [{"provider": "gps", "lat": 10.776898, "lon": 106.7009, "mock": false, "extra": "hAcc=5.0 et=+1m37s696ms alt=0.0 vAcc=0.5 vel=0.0 sAcc=0.5 bear=0.0 bAcc=30.0 {Bundle[{satellites=0, maxCn0=0, meanCn0=0}"}, {"provider": "fused", "lat": 10.776898, "lon": 106.7009, "mock": false, "extra": "hAcc=5.0 et=+1m37s696ms alt=0.0 vAcc=0.5 vel=0.0 sAcc=0.5"}] | [{"provider": "gps", "lat": 1.3521, "lon": 103.8198, "mock": false, "extra": "hAcc=5.0 et=+1m52s595ms alt=0.0 vAcc=0.5 vel=0.0 sAcc=0.5 bear=0.0 bAcc=30.0 {Bundle[{satellites=0, maxCn0=0, meanCn0=0}"}, {"provider": "fused", "lat": 1.3521, "lon": 103.8198, "mock": false, "extra": "hAcc=5.0 et=+1m52s595ms alt=0.0 vAcc=0.5 vel=0.0 sAcc=0.5"}] |
| requested.lat | 10.7769 | 1.3521 |
| requested.lon | 106.7009 | 103.8198 |
