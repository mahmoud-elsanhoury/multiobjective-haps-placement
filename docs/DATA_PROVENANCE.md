# Scientific Data Provenance

This document describes the datasets used in *Multi-Objective HAPS Placement for Improved GNSS Positioning in Dense Urban Environments* (ACDSA 2027).

The repository includes the building footprints used in the experiment. The GNSS inputs are prepared locally from the provider's archive. Both sets of inputs are checked by `run/verify_inputs.py`.

## 1. Urban building geometry

Building footprints were obtained from **OpenStreetMap (OSM)** using OSMnx 2.1.1 and the Overpass API.

Three urban regions were considered:

| Region | Acquisition (UTC) | Building polygons |
|---|---|---:|
| Shinjuku, Tokyo | 2026-10-13 16:45:01 | 10,592 |
| Downtown Dubai | 2026-10-13 16:46:05 | 864 |
| Frankfurt Bankenviertel | 2026-10-13 16:46:12 | 3,743 |

The geographical boundaries are specified in `config/experiment.json`.

Building heights were obtained from tagged height attributes when available. Otherwise, the `building:levels` attribute was converted using an assumed floor height of 3 m. Buildings without usable height information were excluded from the three-dimensional obstruction model.

The datasets are stored in:

- `data/shinjuku_tokyo/footprints.gpkg`
- `data/downtown_dubai/footprints.gpkg`
- `data/frankfurt_bankenviertel/footprints.gpkg`

Each region includes an `osm_provenance.json` file recording its acquisition timestamp, geographical extent, feature counts, height-processing information, and SHA-256 checksum.

Additional dataset metadata are available in `data/CAMERA_READY_INPUT_MANIFEST.json` and `data/new_city_data_audit.csv`. The `inputs/` prefix in the original acquisition records corresponds to `data/` in this repository.

The included GeoPackages are the fixed experimental datasets. Repeating a live OpenStreetMap query may return different data as the underlying database evolves.

## 2. GNSS navigation data

The study uses the daily merged broadcast ephemeris product for GPS and Galileo described in Section III-A and reference [12] of the paper ([IGS MGEX Broadcast Ephemerides](https://igs.org/mgex/data-products/#broadcast-ephemerides)). The preparation script downloads the archived BKG daily RINEX file for the study date.

The normalized input is a mixed GNSS navigation file in RINEX 3.05 format. Its header records generation by BKG Frankfurt with Converto v3.5.11 on 31 August 2026 at 09:20:15 UTC and file processing with gfzrnx 2.2.0 on the same day at 09:22:42 UTC. Its GPS and Galileo navigation records are dated 30-31 August 2026. The experiment evaluates 25 epochs on 30 August 2026 from 11:00 to 13:00 UTC: 18 DESIGN epochs and 7 held-out TEST epochs.

| Experiment input | SHA-256 recorded for the completed experiment |
|---|---|
| `data/brdc/BRDC_normalized_GPS_GAL.rnx` | `3f6037cf9972b46de9f9a1fd71d89a20e5313f107c52ada456fd20c1eeba5e16` |
| `data/ephemeris/sv_table.csv` | `967c5cb752d1f5fe3b4c7a1f7a7fe7d56ff0622f488cb4bb5e237d1ea3152764` |

The SHA-256 values are the original experiment fingerprints, also recorded in `config/experiment.json`.

The original download location and preparation commands are unknown. The [BKG archive for 30 August 2026](https://igs.bkg.bund.de/root_ftp/IGS/BRDC/2026/242/) provides `BRDC00WRD_R_20262420000_01D_MN.rnx.gz`. The compressed file tested had SHA-256 `1ebe2e59fadf29b3f29ba910e3ba1f054ebf81096fa53a911d8ba54cc1922c84`. Its RINEX header matches the experiment input, but decompression alone does not reproduce that input. Applying the repository's GPS/Galileo record normalization and ephemeris extraction reproduced both inputs byte-for-byte, including the original CRLF record separators in the CSV.

Run `python run/prepare_gnss.py` from the repository root. The script downloads the BKG archive and compares both prepared files with the original fingerprints before installing either. If the archive is unavailable or the prepared files differ, use byte-identical copies of the original files at the paths above. A nonmatching download is not an input for reproducing the reported experiment.

## 3. Input integrity

The experiment uses fixed input datasets to ensure consistent numerical evaluation.

Before execution, run:

```bash
python run/verify_inputs.py
```

The verification utility checks the required experimental files against their recorded checksums.

The original numerical results can be compared with the contents of `reference_results/` using `analysis/validate_results.py`.

## 4. Attribution and redistribution

**OpenStreetMap building data**

Building geometry is derived from OpenStreetMap:

© OpenStreetMap contributors

OpenStreetMap data is licensed under the Open Data Commons Open Database License (ODbL 1.0).

- https://www.openstreetmap.org/copyright
- https://opendatacommons.org/licenses/odbl/1-0/

Redistribution and adaptation of OSM-derived databases must comply with the applicable ODbL attribution and share-alike provisions.

**GNSS navigation data**

Attribute the navigation data to BKG Frankfurt and acknowledge the International GNSS Service (IGS) and contributing organizations as applicable. The [IGS Data and Product Disclaimer and Terms of Use](https://igs.org/wp-content/uploads/2020/09/IGS-Data-and-Product-Disclaimer-and-Terms-of-Use-200805.pdf) describes open use of IGS data and products and requires appropriate citation and attribution.

The normalized RINEX file and the derived satellite table are not distributed with this repository. The published terms do not establish which redistribution conditions apply to these exact processed files. Neither file is covered by the repository's MIT software license.

**Software**

The repository's software license is separate from the licensing conditions governing the scientific datasets.

## 5. Reproducibility considerations

The original data files and their checksums define the experimental input state.

Results depend on the documented building geometry, GNSS broadcast navigation information, experimental configuration, and scientific implementation.

The study uses geometric line-of-sight analysis and positioning uncertainty bounds. Limitations associated with building-height completeness and propagation modeling are discussed in the associated paper.
