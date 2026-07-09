from __future__ import annotations

import csv
import sys

import click

from apdiff import defaults_db, descriptions
from apdiff.bin_log import parse_bin_log
from apdiff.diff import DiffEntry, diff_against_defaults, diff_two_files, format_number
from apdiff.param_file import parse_param_file


def _print_table(
    entries: list[DiffEntry], desc: dict[str, str], value_label: str, summary: str
) -> None:
    if not entries:
        click.echo("No differences found -- this file matches the comparison target.")
        return
    name_w = max(len(e.name) for e in entries)
    for e in entries:
        cur = format_number(e.current)
        dflt = format_number(e.default) if e.default is not None else "?"
        line = f"{e.name:<{name_w}}  {cur:>12}  ({value_label}: {dflt})"
        d = desc.get(e.name)
        if d:
            line += f"  # {d}"
        click.echo(line)
    click.echo(f"\n{len(entries)} parameter(s) {summary}.")


def _write_csv(entries: list[DiffEntry], desc: dict[str, str], path: str, default_label: str) -> None:
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Parameter", "Current", default_label.capitalize(), "Description"])
        for e in entries:
            dflt = format_number(e.default) if e.default is not None else ""
            writer.writerow([e.name, format_number(e.current), dflt, desc.get(e.name, "")])


@click.group()
def main() -> None:
    """apdiff -- show only the ArduPilot parameters that differ from default.

    The ArduPilot equivalent of Betaflight/iNav's `diff all`.
    """


@main.command("bin")
@click.argument("bin_file", type=click.Path(exists=True))
@click.option("--csv", "csv_path", type=click.Path(), help="Also write results to a CSV file.")
@click.option("--annotate/--no-annotate", default=True, help="Fetch one-line parameter descriptions (needs network).")
def diff_bin(bin_file: str, csv_path: str | None, annotate: bool) -> None:
    """Diff a .bin dataflash log against the defaults compiled into that exact
    firmware build (most accurate mode -- no external database needed)."""
    result = parse_bin_log(bin_file)
    if not result.defaults:
        raise click.ClickException(
            "No PARM Default values found in this log. Older firmware didn't log "
            "defaults -- try a .bin log recorded on a recent ArduPilot version."
        )

    entries = diff_against_defaults(result.values, result.defaults)
    label = f"{result.vehicle or '?'} {result.version or '?'}"
    click.echo(f"Vehicle/version (from log): {label}")

    desc = descriptions.fetch_descriptions(result.vehicle) if annotate and result.vehicle else {}
    _print_table(entries, desc, "default", "differ from default")
    if csv_path:
        _write_csv(entries, desc, csv_path, "default")
        click.echo(f"Wrote {csv_path}")


@main.command("params")
@click.argument("param_file", type=click.Path(exists=True))
@click.option("--vehicle", help="Copter, Plane, Rover, Sub, Tracker, Blimp (auto-detected from the file if omitted).")
@click.option("--version", "fw_version", help="Firmware version to diff against (defaults to whatever is bundled).")
@click.option("--csv", "csv_path", type=click.Path(), help="Also write results to a CSV file.")
@click.option("--annotate/--no-annotate", default=True, help="Fetch one-line parameter descriptions (needs network).")
def diff_params(param_file: str, vehicle: str | None, fw_version: str | None, csv_path: str | None, annotate: bool) -> None:
    """Diff a .param/.parm file against a bundled firmware-defaults snapshot.

    Bundled snapshots are generated from real ArduPilot SITL .bin logs (see
    tools/generate_snapshot.py) and are best-effort: they won't reflect
    board- or frame-specific default overrides the way a real .bin log would.
    Run `apdiff snapshots` to see what's bundled.
    """
    parsed = parse_param_file(param_file)
    vehicle = vehicle or parsed.vehicle_hint
    if not vehicle:
        raise click.ClickException(
            "Couldn't detect vehicle type from the file. Pass --vehicle "
            "(Copter/Plane/Rover/Sub/Tracker/Blimp)."
        )

    try:
        snapshot = defaults_db.load_snapshot(vehicle, fw_version)
    except LookupError as e:
        raise click.ClickException(str(e)) from e

    entries = diff_against_defaults(parsed.values, snapshot.defaults)
    click.echo(f"Comparing against bundled defaults: {snapshot.vehicle} {snapshot.version}")
    if fw_version and fw_version != snapshot.version:
        click.echo(f"(no exact match for version {fw_version!r} -- using closest bundled snapshot)")

    desc = descriptions.fetch_descriptions(snapshot.vehicle) if annotate else {}
    _print_table(entries, desc, "default", "differ from default")
    if csv_path:
        _write_csv(entries, desc, csv_path, "default")
        click.echo(f"Wrote {csv_path}")


@main.command("compare")
@click.argument("file_a", type=click.Path(exists=True))
@click.argument("file_b", type=click.Path(exists=True))
@click.option("--csv", "csv_path", type=click.Path(), help="Also write results to a CSV file.")
def compare(file_a: str, file_b: str, csv_path: str | None) -> None:
    """Diff two .param/.parm files against each other directly."""
    a = parse_param_file(file_a)
    b = parse_param_file(file_b)
    entries = diff_two_files(a.values, b.values)
    _print_table(entries, {}, f"in {file_b}", "differ between the two files")
    if csv_path:
        _write_csv(entries, {}, csv_path, f"in {file_b}")
        click.echo(f"Wrote {csv_path}")


@main.command("snapshots")
def snapshots() -> None:
    """List bundled firmware-defaults snapshots."""
    entries = defaults_db.list_snapshots()
    if not entries:
        click.echo("No bundled snapshots found.")
        return
    for e in entries:
        click.echo(f"{e['vehicle']:<8} {e['version']:<14} {e['param_count']:>5} params  (source: {e.get('source', '?')})")


if __name__ == "__main__":
    sys.exit(main())
