#!/usr/bin/env python3
"""Generate a bundled defaults snapshot from a real ArduPilot .bin dataflash log.

Usage:
    python tools/generate_snapshot.py path/to/log.bin [--source URL]

Writes apdiff/data/defaults/<Vehicle>_<version>.json and updates index.json.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from apdiff.bin_log import parse_bin_log  # noqa: E402

DATA_DIR = Path(__file__).resolve().parent.parent / "apdiff" / "data" / "defaults"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bin_file")
    parser.add_argument("--source", default="", help="Where this log came from (URL), for provenance")
    args = parser.parse_args()

    result = parse_bin_log(args.bin_file)
    if not result.vehicle or not result.version:
        raise SystemExit("Could not detect vehicle/version from the log's boot MSG text.")
    if not result.defaults:
        raise SystemExit("No PARM Default values found in this log.")

    file_name = f"{result.vehicle}_{result.version}.json"
    out_path = DATA_DIR / file_name
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    with out_path.open("w") as f:
        json.dump(
            {
                "vehicle": result.vehicle,
                "version": result.version,
                "git_hash": result.git_hash,
                "source": args.source,
                "generated_at": generated_at,
                "defaults": dict(sorted(result.defaults.items())),
            },
            f,
            indent=2,
        )
        f.write("\n")

    index_path = DATA_DIR / "index.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else []
    index = [e for e in index if not (e["vehicle"] == result.vehicle and e["version"] == result.version)]
    index.append(
        {
            "vehicle": result.vehicle,
            "version": result.version,
            "file": file_name,
            "source": args.source,
            "generated_at": generated_at,
            "param_count": len(result.defaults),
        }
    )
    index.sort(key=lambda e: (e["vehicle"], e["version"]))
    index_path.write_text(json.dumps(index, indent=2) + "\n")

    print(f"Wrote {out_path} ({len(result.defaults)} params)")
    print(f"Updated {index_path}")


if __name__ == "__main__":
    main()
