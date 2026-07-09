"""Optional: fetch one-line parameter descriptions from ArduPilot's live
metadata (apm.pdef.json). This has no default values (verified: it only
carries DisplayName/Description/Range/Units/Values/Bitmask) but it's the
only place to get human-readable descriptions, so it's used purely for
annotation and is skipped silently if offline.
"""

from __future__ import annotations

import json
import urllib.request

_PDEF_DIR_NAME = {
    "Copter": "ArduCopter",
    "Plane": "ArduPlane",
    "Rover": "Rover",
    "Sub": "ArduSub",
    "Tracker": "AntennaTracker",
    "Blimp": "Blimp",
}

_URL = "https://autotest.ardupilot.org/Parameters/{dir}/apm.pdef.json"


def fetch_descriptions(vehicle: str, timeout: float = 6.0) -> dict[str, str]:
    dir_name = _PDEF_DIR_NAME.get(vehicle, vehicle)
    url = _URL.format(dir=dir_name)
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            payload = json.load(resp)
    except Exception:
        return {}

    descriptions: dict[str, str] = {}
    for group in payload.values():
        if not isinstance(group, dict):
            continue
        for name, meta in group.items():
            if isinstance(meta, dict):
                desc = meta.get("DisplayName") or meta.get("Description", "")
                if desc:
                    descriptions[name] = desc.split(".")[0].strip()
    return descriptions
