"""Bundled snapshots of firmware default parameter values, keyed by vehicle + version.

Snapshots are generated from real ArduPilot .bin dataflash logs (see
tools/generate_snapshot.py) and are best-effort: they come from SITL builds,
so board/frame-specific default overrides on real hardware may not be
reflected. Prefer diffing an actual .bin log from your vehicle when you have
one -- it always has exact, board-specific defaults built in.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from importlib import resources


@dataclass
class DefaultsSnapshot:
    vehicle: str
    version: str
    defaults: dict[str, float]
    source: str
    generated_at: str


def _data_dir():
    return resources.files("apdiff.data.defaults")


def list_snapshots() -> list[dict]:
    index_path = _data_dir() / "index.json"
    if not index_path.is_file():
        return []
    with index_path.open("r") as f:
        return json.load(f)


def load_snapshot(vehicle: str, version: str | None = None) -> DefaultsSnapshot:
    entries = [e for e in list_snapshots() if e["vehicle"].lower() == vehicle.lower()]
    if not entries:
        raise LookupError(
            f"No bundled defaults snapshot for vehicle '{vehicle}'. "
            f"Available: {sorted({e['vehicle'] for e in list_snapshots()})}"
        )

    if version is not None:
        entries = [e for e in entries if e["version"] == version] or entries

    entry = entries[0]
    with (_data_dir() / entry["file"]).open("r") as f:
        payload = json.load(f)

    return DefaultsSnapshot(
        vehicle=entry["vehicle"],
        version=entry["version"],
        defaults=payload["defaults"],
        source=entry.get("source", ""),
        generated_at=entry.get("generated_at", ""),
    )
