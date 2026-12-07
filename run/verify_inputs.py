#!/usr/bin/env python3
"""Check experiment fingerprints or verify a clean distribution tree."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RINEX = "data/brdc/BRDC_normalized_GPS_GAL.rnx"
SV_TABLE = "data/ephemeris/sv_table.csv"
ARCHIVE_SUFFIXES = {".7z", ".bz2", ".gz", ".npz", ".rar", ".tar", ".tbz", ".tgz",
                    ".txz", ".xz", ".zip", ".zst"}
ARCHIVE_MAGIC = (b"\x1f\x8b", b"BZh", b"\xfd7zXZ\x00", b"\x28\xb5\x2f\xfd",
                 b"7z\xbc\xaf\x27\x1c", b"Rar!\x1a\x07")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_config() -> dict:
    return json.loads((ROOT / "config/experiment.json").read_text(encoding="utf-8"))


def gnss_inputs(config: dict) -> dict[str, str]:
    return {name: config["input_hashes"][PurePosixPath(name).name].lower()
            for name in (RINEX, SV_TABLE)}


def verify() -> bool:
    config = read_config()
    missing, bad = [], []
    gnss = gnss_inputs(config)
    expected = {**config["source_hashes"], **gnss}
    manifest = ROOT / "data/CAMERA_READY_INPUT_MANIFEST.json"
    if not manifest.is_file():
        missing.append(manifest.relative_to(ROOT).as_posix())
    else:
        cities = json.loads(manifest.read_text(encoding="utf-8"))["cities"]
        for roi in config["rois"]:
            rid = roi["id"]
            expected[f"data/{rid}/footprints.gpkg"] = cities[rid]["sha256"]
    for name, sha in expected.items():
        path = ROOT / name
        if not path.is_file():
            missing.append(name)
        elif digest(path) != sha.lower():
            bad.append(name)
    if missing or bad:
        if missing:
            print("Missing files:", *missing, sep="\n  ")
        if bad:
            print("SHA-256 mismatches:", *bad, sep="\n  ")
        if set(gnss).intersection(missing + bad):
            print("Prepare the GNSS inputs with python run/prepare_gnss.py or place "
                  "the byte-identical originals at the paths in docs/DATA_PROVENANCE.md.")
        return False
    print("Required scientific inputs and source files match the experiment fingerprints.")
    return True


def distribution_entries() -> dict[str, str]:
    entries = {}
    manifest = ROOT / "SHA256SUMS"
    if manifest.is_symlink():
        raise ValueError("SHA256SUMS must be a regular file.")
    for line in manifest.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  \./(.+)", line)
        if not match:
            raise ValueError("Invalid line in SHA256SUMS.")
        sha, name = match.groups()
        if (PurePosixPath(name).as_posix() != name or name.startswith("/") or
                ".." in PurePosixPath(name).parts or "\\" in name or ":" in name or
                name in entries or name in {"inputs", "SHA256SUMS"}):
            raise ValueError(f"Invalid or duplicate distribution path: {name}")
        entries[name] = sha
    return entries


def check_release() -> bool:
    """Verify an export with no local data, generated files, or Git history."""
    entries = distribution_entries()
    hashes = set(gnss_inputs(read_config()).values())
    gnss_names = {PurePosixPath(name).name.lower() for name in (RINEX, SV_TABLE)}
    problems = []
    seen = set()
    for folder, dirs, files in ROOT.walk(follow_symlinks=False):
        for child in dirs[:]:
            path = folder / child
            if path.name == ".git" or path.is_junction():
                dirs.remove(child)
                problems.append(f"Excluded directory or junction: {path.relative_to(ROOT)}")
        for child in files:
            path = folder / child
            name = path.relative_to(ROOT).as_posix()
            if name == "inputs" and path.is_symlink() and path.readlink() == Path("data"):
                continue
            if path.is_symlink() or not path.is_file():
                problems.append(f"Unexpected link or file type: {name}")
                continue
            if name == "SHA256SUMS":
                continue
            seen.add(name)
            if name not in entries:
                problems.append(f"File not listed in SHA256SUMS: {name}")
            with path.open("rb") as stream:
                header = stream.read(512)
            if (path.name.lower() in gnss_names or b"RINEX VERSION / TYPE" in header[:100] or
                    header.startswith(b"sv,toc,sqrt_a,ecc,i0,omega0,arg_perigee,")):
                problems.append(f"GNSS data excluded from distribution: {name}")
            if (path.suffix.lower() in ARCHIVE_SUFFIXES or header.startswith(ARCHIVE_MAGIC) or
                    header[257:262] == b"ustar" or zipfile.is_zipfile(path)):
                problems.append(f"Archive excluded from distribution: {name}")
            sha = digest(path)
            if sha in hashes:
                problems.append(f"Original GNSS input excluded from distribution: {name}")
            if name in entries and sha != entries[name]:
                problems.append(f"SHA-256 mismatch: {name}")
    problems.extend(f"Missing distribution file: {name}" for name in sorted(entries.keys() - seen))
    if problems:
        print("Distribution check failed:", *problems, sep="\n  ")
        return False
    print(f"Distribution check passed: {len(seen)} listed files; no GNSS inputs or archives.")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-release", action="store_true",
                        help="Check distribution files in a clean export without .git.")
    args = parser.parse_args()
    try:
        ok = check_release() if args.check_release else verify()
    except (OSError, ValueError, KeyError) as error:
        parser.exit(2, f"Verification failed: {error}\n")
    raise SystemExit(0 if ok else 2)
