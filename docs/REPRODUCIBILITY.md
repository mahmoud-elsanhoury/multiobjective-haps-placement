# Reproducibility Guide

This repository contains the scientific implementation, experimental configuration, building footprints, and reference results for the ACDSA 2027 study *Multi-Objective HAPS Placement for Improved GNSS Positioning in Dense Urban Environments*.

## 1. Environment

The experiment uses Python 3.12 and the dependencies specified in `requirements.txt`.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The reported experiment ran offline on CSC Roihu with Python 3.12.13. The main optimization ran sequential placement evaluations on one 31-core CPU node and took approximately 32 h 35 min. The structured searches reused precomputed urban geometry and GNSS data.

## 2. Scientific inputs

The `data/` directory contains OpenStreetMap-derived building geometry for Shinjuku, Downtown Dubai, and Frankfurt Bankenviertel. Prepare the GNSS broadcast navigation file and satellite ephemeris table locally:

```bash
python run/prepare_gnss.py
```

The script downloads the BKG archive, prepares both files, and installs them only if both original SHA-256 fingerprints match. If you already downloaded the BKG archive, use `python run/prepare_gnss.py --archive <file.rnx.gz>`. If you have the exact original inputs, place them at `data/brdc/BRDC_normalized_GPS_GAL.rnx` and `data/ephemeris/sv_table.csv` without re-saving or converting line endings, then run input verification. Neither route substitutes a nonmatching input.

The experimental notebook reads the inputs directly from `data/` when the optional `inputs` symbolic link is absent. Use the supplied `data/CAMERA_READY_INPUT_MANIFEST.json` and building footprints; a fresh OpenStreetMap query does not restore the reference inputs.

Input checksums and experimental parameters are recorded in `config/experiment.json` and the input manifest.

Verify the required files before execution:

```bash
python run/verify_inputs.py
```

## 3. Experiment execution

Run the numerical checks without executing the complete optimization:

```bash
python run/reproduce.py --smoke
```

Execute the numerical experiment and initial reporting:

```bash
python run/reproduce.py
```

The experiment performs GNSS visibility analysis, HAPS placement optimization, DESIGN-based layout selection, and held-out TEST evaluation.

The experimental protocol uses 25 epochs on 30 August 2026, divided into 18 DESIGN epochs (11:00–12:25 UTC) and 7 held-out TEST epochs (12:30–13:00 UTC). All optimization, representative selection, and refinement decisions use DESIGN data exclusively. Greedy and Differential Evolution select layouts for recovery only; NSGA-II and the structured searches report separate DESIGN representatives for maximum recovery and minimum PEB.

Generated scientific results are stored under `outputs/reproduction_run/`. Publication tables and figures are generated under `publication_outputs/`.

## 4. Results validation

Compare reproduced scientific outputs with the supplied reference results:

```bash
python analysis/validate_results.py
```

The validation compares the headline results, common-population PEB distributions, DESIGN-selected TEST results, selected representatives, and urban geometry summaries.

The numerical comparison uses absolute and relative tolerances of `1e-8`.

## 5. Publication tables and figures

After the numerical run, execute `notebooks/validation.ipynb` with the repository root as the kernel working directory. It reads the completed `outputs/reproduction_run/` by default, including the DESIGN placement cache and receiver-level TEST files. It writes `outputs/reproduction_run/publication_audit/camera_ready_reporting_table_with_peb_audit.csv`. From the repository root in the active environment:

```bash
python -c "import nbformat; from nbclient import NotebookClient; nb = nbformat.read('notebooks/validation.ipynb', as_version=4); NotebookClient(nb, timeout=None, kernel_name='python3').execute()"
```

Run the table builder and plotters below after this step. Without the reporting CSV, the table builder uses the strict headline results, which leave PEB undefined for some rows. The manuscript table instead reports the median among recovered cases with finite PEB95; the reporting CSV records the non-finite count and fraction separately. Neither the optimization scores nor the selected layouts change.

Recovered cases with non-finite PEB remain in the recovery count. The common-population curves divide by all GNSS-unsolved TEST cases and count only recovered cases with finite PEB at or below the threshold.

```bash
python analysis/build_tables.py
python analysis/plot_design_tradeoffs.py
python analysis/plot_common_population.py
python analysis/plot_seed_variability.py
python analysis/plot_selected_layouts.py --icon assets/haps_icon_hq_full.png --pdf
```

To rebuild the table from the supplied reference results without running the experiment, use `python analysis/build_tables.py --run-root reference_results`.

## 6. Verification evidence

An independent numerical reproduction was performed using Python 3.12.13 and the original scientific inputs. All five reference-result comparisons passed within the specified numerical tolerances.

The manuscript tables and figures were also regenerated successfully from the reproduced results.

A metadata-field error stopped the final provenance cell after the scientific outputs had been generated. The outputs were checked against the reference results, and provenance and publication reporting were completed separately. An uninterrupted full run of the supplied notebook has not been performed.

## 7. Scientific scope

The experiment evaluates geometric line-of-sight availability and positioning uncertainty bounds. PEB95 represents a geometry- and ranging-based uncertainty bound rather than measured positioning error.

The evaluation covers one two-hour geometry window, and building-height completeness varies by city. The study does not explicitly model multipath, diffraction, ionospheric or tropospheric errors, or detailed receiver effects. HAPS are assumed synchronized and calibrated to GPS; residual HAPS clock and orbit errors are not modeled.

Further information on input origins and redistribution conditions is provided in `DATA_PROVENANCE.md`.
