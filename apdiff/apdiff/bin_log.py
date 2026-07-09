"""Extract current values and compiled-in defaults straight from an ArduPilot
dataflash (.bin) log.

Every ArduPilot vehicle logs a PARM message per parameter at boot (and again
whenever a parameter changes). Each PARM message carries both the current
Value and the firmware's compiled-in Default for that exact board/frame/
firmware build, so a .bin log needs no external defaults database at all.
This mirrors Tools/scripts/extract_param_defaults.py from the ardupilot repo.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from pymavlink import mavutil

_VERSION_RE = re.compile(
    r"\b(ArduCopter|ArduPlane|ArduRover|Rover|ArduSub|AntennaTracker|Tracker|Blimp)"
    r"\s+V?([\d.]+(?:-\w+)?)(?:\s*\(([0-9a-fA-F]+)\))?"
)

_CANONICAL_VEHICLE = {
    "ArduCopter": "Copter",
    "ArduPlane": "Plane",
    "ArduRover": "Rover",
    "Rover": "Rover",
    "ArduSub": "Sub",
    "AntennaTracker": "Tracker",
    "Tracker": "Tracker",
    "Blimp": "Blimp",
}


@dataclass
class BinLogParams:
    values: dict[str, float] = field(default_factory=dict)
    defaults: dict[str, float] = field(default_factory=dict)
    vehicle: str | None = None
    version: str | None = None
    git_hash: str | None = None


def parse_bin_log(path: str) -> BinLogParams:
    mlog = mavutil.mavlink_connection(path)
    result = BinLogParams()

    while True:
        m = mlog.recv_match(type=["PARM", "MSG"])
        if m is None:
            break

        if m.get_type() == "MSG":
            if result.vehicle is None:
                text = getattr(m, "Message", None) or ""
                match = _VERSION_RE.search(text)
                if match:
                    vehicle, version, git_hash = match.groups()
                    result.vehicle = _CANONICAL_VEHICLE.get(vehicle, vehicle)
                    result.version = version
                    result.git_hash = git_hash
            continue

        name = m.Name
        if hasattr(m, "Value"):
            result.values[name] = m.Value
        if hasattr(m, "Default") and name not in result.defaults:
            result.defaults[name] = m.Default

    return result
