from conftest import DUMPSYS_CLEAN, DUMPSYS_MOCK

from spoof_lab import location


def test_parse_fixes_reads_and_deduplicates():
    fixes = location.parse_fixes(DUMPSYS_CLEAN)
    assert len(fixes) == 1
    fix = fixes[0]
    assert (fix.provider, fix.lat, fix.lon, fix.mock) == ("gps", 10.7769, 106.7009, False)


def test_parse_fixes_detects_mock_flag():
    fixes = location.parse_fixes(DUMPSYS_MOCK)
    assert fixes[0].mock
    assert (fixes[0].lat, fixes[0].lon) == (1.3521, 103.8198)


def test_parse_fixes_handles_negative_coordinates_and_no_fix():
    assert location.parse_fixes("Location[network -33.8688,151.2093 hAcc=20]")[0].lat == -33.8688
    assert location.parse_fixes("no last location") == []


def test_set_gps_sends_longitude_first(clean_adb):
    location.set_gps(clean_adb, lat=1.3521, lon=103.8198)
    assert ("emu", "geo", "fix", "103.8198", "1.3521") in clean_adb.calls
