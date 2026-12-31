from scripts import open_maps

SCREEN = """<hierarchy>
  <node text="" content-desc="" bounds="[0,0][1080,2400]">
    <node text="SKIP" content-desc="" bounds="[900,160][1012,256]"/>
    <node text="Sign in" content-desc="" bounds="[424,1605][655,1701]"/>
    <node text="" content-desc="Re-center map to your location" bounds="[900,1900][1000,2000]"/>
  </node>
</hierarchy>"""


def test_finds_buttons_by_label_and_centre():
    elements = open_maps.labels(SCREEN)
    assert open_maps.find(elements, open_maps.DISMISS) == ("SKIP", (956, 208))
    assert open_maps.find(elements, open_maps.LOCATE)[1] == (950, 1950)


def test_never_matches_sign_in():
    assert not open_maps.DISMISS.fullmatch("Sign in")
    assert not open_maps.LOCATE.fullmatch("Sign in")


def test_stops_once_map_follows_location(monkeypatch):
    taps = []
    monkeypatch.setattr(open_maps, "read_screen", lambda: [("Enter compass mode", (965, 1375))])
    monkeypatch.setattr(open_maps, "adb", lambda *args: taps.append(args))
    open_maps.main()
    assert taps == []
