"""Print one GitHub Actions notice per case, so results are readable on the run page."""

import json
from pathlib import Path

for path in sorted(Path("evidence").glob("*/*/signals.json")):
    data = json.loads(path.read_text(encoding="utf-8"))
    on = ", ".join(name for name, value in data["indicators"].items() if value)
    fixes = "; ".join(f"{f['provider']} {f['lat']},{f['lon']} mock={f['mock']}" for f in data["location"])
    print(f"::notice title={data['case']}::indicators: {on} | location: {fixes or 'none'}")
