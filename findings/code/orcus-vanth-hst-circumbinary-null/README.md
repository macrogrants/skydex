# Orcus–Vanth search

Python 3.13, on a Unix-like system with symlinks. From the repository root:

```sh
python3 -m pip install -r findings/code/orcus-vanth-hst-circumbinary-null/requirements.txt
python3 findings/code/orcus-vanth-hst-circumbinary-null/run.py orcus-run
```

The output directory must not already exist. Optional last argument: an existing directory containing all 48 named FLTs. No raw images are included. With no cache argument `download.py` requests about 517 MB of public MAST data and verifies SHA-256; if MAST reprocesses these data fetch the indicated versions before comparing results. Allow about 1 GB for the full run. `All-NaN slice` warnings indicate pixels with no usable dither samples; fewer than 0.01% of pixels in the search region of each primary visit lacked three good inputs. The outputs are compared with the included CSVs. Numerical libraries can cause small differences; inspect failed comparisons rather than overwriting the originals.

`reduce.py` and `mask_reduce.py` are the primary and more aggressive transient-mask reductions. `twist.py` maps each reference grid pixel into the individual visit images. In the scan logs N6 counts samples passing both the score and support rules. Ignore the reported supported maximum if no cells meet the support rules. The initial search returned two adjacent cells at one peak. `feature.py`, `detail.py` and `peakcheck.py` inspect that peak. The WCS orientation is east increasing column, north increasing row. `postcheck.py` makes the displayed north-up, east-left asinh-stretched cutout (false color) and post hoc checks. `control.py` tests the published Vanth positions; it is not independent prediction.

`inject.py` measures processed-visit recovery. Each CSV uses +1 for Vanth's sense and -1 for the opposite. Trial positions repeat across magnitudes. Seeds 7144 and 7145 are selection and verification; `stress.py` uses seed 7146. `limits.csv` reports **only** visit-level sensitivities; the diameter columns are illustrative for albedos 0.04, 0.10, 0.20. Do not apply this completeness to the individual exposures. `spot.py` and `bright.py` are the separate calibrated exposure tests. Their CSVs give each radius in km, phase in radians, contrast in magnitudes and pass bit. Native core translation ignores off-axis PSF and relative pixel-area changes and uses a slightly resolved template. These tests start after calibration and are not detector simulations. `protocol.md` records the plan and follow-up changes. `sources.txt` lists the references and Horizons geometry query. HST GO-10860 PI M. E. Brown. No new object is identified.
