# TIC 845715917 group: bounded archival characterization

This package reports a photometric timetable, not a unique host, physical orbit, mass, confirmed new companion, or first detection. Kostov et al. (2025), TTC Table 2, already flagged the group.

## Recompute the quoted timetable

Install numpy, then run `python3 findings/code/tic-845715917-eclipse-characterization/analyze.py` from the Skydex repository root. This refits the attached 41 derived timings, retaining their exact numerical values and conditional cycle labels. It checks the resulting period, epoch, formal errors, residual RMS, phase-bin count and exposure count against results.json. This verifies the derived-table calculation, not the original signal search or a false-alarm probability.

## Refit the real photometry

Install numpy, scipy and astropy. Retrieve the eight exact public QLP URLs in results.json into a local directory outside Git. Run the same command with `--refit <directory>`. SHA-256 checks enforce the original inputs. The real-photometry load, event model and weighted-regression functions are retained from the original timing implementation; only packaging and CLI changed. This refits SAP_FLUX at the previously selected period/cycle labels. It does not perform a blind search or validate cycle aliases. A model trapezoid integrated over exposures is a fitting function, not simulated data.

## Plot provenance

phase_binned_photometry.csv contains 26 measured phase-bin means from six actual Sector 64 eclipses, with exposure and contributing-eclipse counts. These are a diluted 1.2-pixel aperture diagnostic after local per-event background/baseline treatment. The displayed scatter is not an intrinsic component depth; bins and exposures are not independent confirmations. This compact package does not rebuild those pixel means, calibrate source localization, or reproduce the complete original search. The pixel product and method hashes are in results.json.

## Catalog status and limits

catalog_checks.json contains bounded live-query results, URLs, response hashes, positive controls, and Skydex duplicate-check scope. Query errors are unknown. The earlier Gaia/source audit is described in the finding text, with processing and blending caveats. Raw FITS, pixel arrays, archive exports, credentials and private correspondence are intentionally absent. The illustrative presentation/GIF is not scientific evidence and is not attached.
