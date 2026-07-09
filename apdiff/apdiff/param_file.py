"""Parser for ArduPilot .param / .parm files (Mission Planner and MAVProxy styles)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ParamFile:
    values: dict[str, float]
    vehicle_hint: str | None = None


def parse_param_file(path: str) -> ParamFile:
    values: dict[str, float] = {}
    vehicle_hint = None

    with open(path, "r", errors="replace") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("#"):
                if "vehicle" in line.lower():
                    vehicle_hint = _guess_vehicle_from_line(line, vehicle_hint)
                continue

            # Mission Planner: NAME,VALUE  |  MAVProxy: NAME<whitespace>VALUE
            if "," in line:
                parts = [p.strip() for p in line.split(",")]
            else:
                parts = line.split()

            if len(parts) < 2:
                continue

            name, value = parts[0], parts[1]
            name = name.strip()
            if name.startswith("ArduCopter:") or ":" in name:
                # some dumps prefix "Vehicle:PARAM_NAME"
                prefix, _, short = name.partition(":")
                vehicle_hint = vehicle_hint or _guess_vehicle_from_prefix(prefix)
                name = short

            try:
                values[name] = float(value)
            except ValueError:
                continue

    return ParamFile(values=values, vehicle_hint=vehicle_hint)


_KNOWN_VEHICLES = {
    "ArduCopter": "Copter",
    "ArduPlane": "Plane",
    "ArduRover": "Rover",
    "Rover": "Rover",
    "ArduSub": "Sub",
    "AntennaTracker": "Tracker",
    "Tracker": "Tracker",
    "Blimp": "Blimp",
}


def _guess_vehicle_from_prefix(prefix: str) -> str | None:
    return _KNOWN_VEHICLES.get(prefix)


def _guess_vehicle_from_line(line: str, current: str | None) -> str | None:
    lower = line.lower()
    for name, canonical in _KNOWN_VEHICLES.items():
        if name.lower() in lower:
            return canonical
    return current
