# apdiff (CLI)

Command-line tool for diffing ArduPilot parameters against firmware
defaults. See the [top-level README](../README.md) for the plain-language
version and the web tool most people want.

## Why a `.bin` log gives an exact answer and a `.param` file doesn't

ArduPilot's own parameter metadata (`apm.pdef.xml` / `apm.pdef.json`) was
checked directly for this project and does **not** contain default values --
only descriptions, ranges, units, and value/bitmask enums. There is no public
"defaults per vehicle + version" database to fetch.

The one place defaults genuinely live is inside every ArduPilot dataflash
(`.bin`) log: each parameter is logged once at boot as a `PARM` message
carrying both its current `Value` and the firmware's compiled-in `Default`
for that exact board/frame build (see ArduPilot's own
[`extract_param_defaults.py`](https://github.com/ArduPilot/ardupilot/blob/master/Tools/scripts/extract_param_defaults.py),
which this mirrors). `MethodicConfigurator` gets its defaults the same way.

So this tool has two modes:

- **`.bin` log (exact)** -- reads `Value`/`Default` straight out of your own
  dataflash log. No external database, always matches your exact
  board/firmware build.
- **`.param` file (best-effort)** -- `.param` files never carry defaults, so
  this diffs against a bundled snapshot generated from a real ArduPilot SITL
  `.bin` log for that vehicle. Currently bundled: Copter, Plane, Rover, Sub,
  all at `4.8.0-dev` (whatever version ArduPilot's public autotest server was
  building when the snapshot was generated -- see
  `apdiff/data/defaults/index.json` for the exact source logs). SITL
  defaults may not reflect board- or frame-specific overrides on real
  hardware. Prefer `.bin` mode when you have a log.

## Install

```
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
```

## Usage

```
apdiff bin your_log.bin                        # exact diff from a dataflash log
apdiff params your_file.param --vehicle Copter  # best-effort diff via bundled snapshot
apdiff compare a.param b.param                  # diff two param files directly
apdiff snapshots                                # list what's bundled
```

Add `--csv out.csv` to any diff command for a CSV export. Add
`--no-annotate` to skip the live fetch of one-line parameter descriptions
from ArduPilot's metadata server.

## Adding more bundled versions

```
python3 tools/generate_snapshot.py path/to/some_other_version.bin --source "where this log came from"
python3 tools/generate_web_defaults.py   # keep docs/defaults.js in sync
```

Use a log that ran long enough to log most parameters -- ArduPilot logs
`PARM` defaults gradually in the background at boot, so very short SITL test
logs miss some. A few MB is usually enough; check `apdiff snapshots`
afterwards for the parameter count.

## Tests

```
source .venv/bin/activate && python3 -m pytest
```
