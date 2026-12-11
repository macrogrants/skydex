# k2-m-dwarf-transit-candidates-5: code and results

- catalog.csv: the 5 signals (star, ephemeris, depth, events, S/N, radius, judgment probability).
- fold_data.json: binned EVEREST phase folds plotted on the page (hours from mid-transit, ppm, error). pipeline/fold_data.py builds it.
- results/: per-candidate stress-suite outputs (photometry, batman+emcee fits with Gaia and free density, target-pixel test, TESS stack). MCMC chains are not committed.
- pipeline/: the search (k2lib.py, 03_batch.py, 05_inject.py, 08_select.py, 07_vet.py, 07b_folded.py, 10_triage.py, 11_density.py) and the stress-suite scripts e248b_* (248731669 b), e248d_* (248731669 c), e247_*, e335_*, e248_*. Scripts read from a /workspace working directory and the exolib helper (not committed); edit paths to rebuild.

Data: public K2 (EVEREST v2, K2SFF, TPF) from MAST, Gaia DR3, TESS FFI cutouts.
