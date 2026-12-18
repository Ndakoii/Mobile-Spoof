"""Compare two runs and report which signals changed."""

from __future__ import annotations

import json

SKIP = {"case", "collected_at"}


def flatten(data: dict, prefix: str = "") -> dict:
    """Flatten nested dicts into dotted keys; lists are kept as values."""
    flat = {}
    for key, value in data.items():
        name = f"{prefix}{key}"
        if isinstance(value, dict):
            flat.update(flatten(value, f"{name}."))
        else:
            flat[name] = value
    return flat


def diff(a: dict, b: dict) -> list[tuple[str, object, object]]:
    """Return (key, value_in_a, value_in_b) for every signal that differs."""
    fa = {k: v for k, v in flatten(a).items() if k not in SKIP}
    fb = {k: v for k, v in flatten(b).items() if k not in SKIP}
    return [(k, fa.get(k), fb.get(k)) for k in sorted(set(fa) | set(fb)) if fa.get(k) != fb.get(k)]


def _cell(value: object) -> str:
    return json.dumps(value, ensure_ascii=False).replace("|", "\\|")


def to_markdown(name_a: str, name_b: str, a: dict, b: dict) -> str:
    """A report with the indicator summary first, then every changed signal."""
    lines = [f"# {name_a} vs {name_b}", "", "## Indicators", "", f"| Indicator | {name_a} | {name_b} |", "| --- | --- | --- |"]
    ind_a, ind_b = a.get("indicators", {}), b.get("indicators", {})
    for key in sorted(set(ind_a) | set(ind_b)):
        mark = " **changed**" if ind_a.get(key) != ind_b.get(key) else ""
        lines.append(f"| {key}{mark} | {_cell(ind_a.get(key))} | {_cell(ind_b.get(key))} |")

    rows = [r for r in diff(a, b) if not r[0].startswith("indicators.")]
    lines += ["", "## Changed signals", ""]
    if rows:
        lines += [f"| Signal | {name_a} | {name_b} |", "| --- | --- | --- |"]
        lines += [f"| {k} | {_cell(va)} | {_cell(vb)} |" for k, va, vb in rows]
    else:
        lines.append("No raw signal changed.")
    return "\n".join(lines) + "\n"
