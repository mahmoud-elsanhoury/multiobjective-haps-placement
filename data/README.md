# Experimental Input Data

This directory contains the OpenStreetMap-derived building geometry for the ACDSA 2027 study *Multi-Objective HAPS Placement for Improved GNSS Positioning in Dense Urban Environments*.

## GNSS data

The GNSS files are prepared locally and are not distributed with the repository. From the repository root, run `python run/prepare_gnss.py` or place byte-identical copies of the original files at:

- `brdc/BRDC_normalized_GPS_GAL.rnx` — GPS and Galileo broadcast navigation data.
- `ephemeris/sv_table.csv` — satellite ephemeris and navigation parameter table.

## Urban building geometry

OpenStreetMap-derived building footprints are provided for the three study regions:

- `shinjuku_tokyo/footprints.gpkg`
- `downtown_dubai/footprints.gpkg`
- `frankfurt_bankenviertel/footprints.gpkg`

Each city directory includes an `osm_provenance.json` file documenting the corresponding building dataset.

## Input verification

The urban input manifest is provided in `CAMERA_READY_INPUT_MANIFEST.json`. Experimental parameters and original GNSS input checksums are specified in `../config/experiment.json`.

To verify the required input files and scientific source dependencies, run from the repository root:

```bash
python run/verify_inputs.py
```

The supplied building footprints are the datasets used in the published experiment. Reacquiring live OpenStreetMap data may produce different geometries.

## Data attribution and licensing

Building geometry is derived from OpenStreetMap © OpenStreetMap contributors and is subject to the Open Database License (ODbL 1.0).

See [Data Provenance](../docs/DATA_PROVENANCE.md) for the GNSS source, original fingerprints, and data usage conditions.
