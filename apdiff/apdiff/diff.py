"""Core diff logic: compare a set of current parameter values against a set
of default values and report only what differs."""

from __future__ import annotations

from dataclasses import dataclass

_EPSILON = 1e-6


@dataclass
class DiffEntry:
    name: str
    current: float
    default: float | None  # None means "no default known for this param"


def diff_against_defaults(
    current: dict[str, float], defaults: dict[str, float]
) -> list[DiffEntry]:
    entries = []
    for name, value in current.items():
        default = defaults.get(name)
        if default is None:
            continue  # unknown parameter (renamed/removed/custom build) -- skip, not a diff
        if abs(value - default) > _EPSILON:
            entries.append(DiffEntry(name=name, current=value, default=default))
    entries.sort(key=lambda e: e.name)
    return entries


def diff_two_files(a: dict[str, float], b: dict[str, float]) -> list[DiffEntry]:
    entries = []
    for name in sorted(set(a) | set(b)):
        va, vb = a.get(name), b.get(name)
        if va is None or vb is None:
            continue
        if abs(va - vb) > _EPSILON:
            entries.append(DiffEntry(name=name, current=va, default=vb))
    return entries


def format_number(value: float) -> str:
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return text if text else "0"
