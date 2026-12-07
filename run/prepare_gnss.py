#!/usr/bin/env python3
"""Prepare and verify the GNSS inputs for the HAPS experiment."""
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from verify_inputs import RINEX, ROOT, SV_TABLE, digest, gnss_inputs, read_config


def prepare(archive: Path | None) -> None:
    config = read_config()
    expected = gnss_inputs(config)
    paths = {name: ROOT / name for name in expected}
    missing = []
    for name, path in paths.items():
        if not path.exists() and not path.is_symlink():
            missing.append(name)
        elif not path.is_file() or digest(path) != expected[name]:
            raise ValueError(f"{name} does not match the recorded input. Move it before retrying.")
    if not missing:
        print("Both GNSS inputs already match the experiment fingerprints.")
        return

    sys.path.insert(0, str(ROOT))
    from src.haps_gnss.ephemeris import download_brdc, load_brdc, normalize_brdc, sv_table

    day = date.fromisoformat(config["skyplot"]["time_window_utc"][0][:10])
    with TemporaryDirectory(prefix=".gnss-", dir=ROOT) as folder:
        work = Path(folder)
        source = work / "broadcast.rnx.gz"
        if archive is None:
            info = download_brdc(day.year, day.timetuple().tm_yday, source)
            print(f"BKG source: {info['source_url']}", flush=True)
            print(f"Download SHA-256: {info['sha256']}", flush=True)
        else:
            shutil.copyfile(archive, source)
            print(f"Archive SHA-256: {digest(source)}", flush=True)

        candidates = {name: work / path.name for name, path in paths.items()}
        rinex = candidates[RINEX]
        table = candidates[SV_TABLE]
        normalize_brdc(source, rinex)
        # Match the experimental CSV record separator on every OS.
        with table.open("w", encoding="utf-8", newline="") as stream:
            sv_table(load_brdc(rinex)).to_csv(stream, index=False, lineterminator="\r\n")

        matches = []
        for name, candidate in candidates.items():
            observed = digest(candidate)
            match = observed == expected[name]
            matches.append(match)
            print(f"{name}: {observed} ({'match' if match else 'mismatch'})")
            if not match:
                print(f"  Expected: {expected[name]}")
        if not all(matches):
            raise ValueError("The prepared files do not match the experiment fingerprints. "
                             "No inputs were installed.")

        for name in missing:
            destination = paths[name]
            destination.parent.mkdir(parents=True, exist_ok=True)
            with candidates[name].open("rb") as src, destination.open("xb") as dst:
                shutil.copyfileobj(src, dst)
    print("GNSS inputs are ready. Run python run/verify_inputs.py before reproduction.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Use a local copy of the BKG .rnx.gz download.")
    args = parser.parse_args()
    try:
        prepare(args.archive)
    except (OSError, ValueError, ImportError, RuntimeError) as error:
        parser.exit(2, f"GNSS preparation failed: {error}\n")


if __name__ == "__main__":
    main()
