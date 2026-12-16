# Roman LMC WFI01 shallow dips

Run `python3 check.py` from here with NumPy and pandas. The check uses only the attached CSVs. It verifies labels, timestamps and the trapezoid model at every epoch, remeasures even and odd depths with the event shape held fixed, and prints the 42 measured plot points for L4 21931. Tested with Python 3.12, NumPy 2.4.4 and pandas 3.1.1.

## Tables

* Join on the first exposure's L4 `label`. The four curves files partition the sources, preserving 579 rows per label including gaps. Times are UTC MJD midpoints or hours since 61373.97453178819 UTC. No barycentric correction. Raw PSF rate and formal error, cleaned rate and approximate sigma, and fitted model are in DN/s. Blank fields denote unavailable data.
* In catalog.csv, ra and dec are ICRS degrees from first-frame GWCS. The row index is zero-based. The first-exposure PSF flux is in nJy and ab is its F146 AB magnitude. The rates have a separate library normalization. Depths are fractions, times and durations in hours except mjd1 and mjd2. The 16 and 84 suffixes denote residual-block percentiles for the first center, common depth and duration. Duration includes ingress and egress. Each lasts ingress_frac times duration. With time t in hours, fitted rate is baseline times [1 + offset + trend × (t − 10)/20 − amplitude × shape]. Shape peaks at one. For pairs the fit shares a depth, with dep1 and dep2 fitted separately as a check. Even and odd count from exposure index zero.
* snr_red scales by residual scatter in sliding windows. Positive tri_delta and sine_minus_uniform favor the trapezoid over a triangle and the uniform disk over a sinusoid, respectively. See refit.py and vet.py for diagnostics and exact cuts. Distances and offsets are pixels. Offset flags indicate displaced lost light above 0.25 pixel, weak_flat indicates tri_delta below 4, long_duty means duration above a quarter of the separation, and extended comes from the L4 catalog. Flags are retained. Dots in prior_or_nearby mean no specific warning from the listed comparisons. They do not establish novelty.
* rj columns illustrate the opaque disk radius in 71,492 km Jupiter radii at 49.59 kpc, zero extinction, monochromatic 1.46 µm blackbody surface brightness at the indicated temperature in K. See vet.py. No temperature or LMC membership is measured here.
* epochs.csv pins input names and registration diagnostics. sensitivity.csv gives box recovery counts by baseline rate interval in DN/s, number of events n, duration and fractional depth. ogle_triggers.csv records triggered control matches with separation in arcseconds. To reconstruct it, take the [OGLE-IV LMC eclipsing catalog](https://ogle.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/ecl/ident.dat) within 80.30–80.70°, −69.57 to −69.42°, nearest-match each to sources.csv within 0.4 arcsec and join eligible box_search rows with either dip score ≥6 to the single fits in vetting.csv.

## Rebuilding from images

Use a fresh working copy of this directory with large scratch space. The full run requires the public images and external libraries. It was run in stages on a cluster. This consolidated layout uses epochs.csv for the file order, places scripts in the same directory, and omits an unused ancillary variable-list tag. A new environment can give slightly different fits. The small check above is independent of these steps.

1. Retrieve each name in epochs.csv from [MAST Roman](https://mast.stsci.edu/search/roman_wfi/) using `https://mast.stsci.edu/search/roman_wfi/api/v0.1/retrieve_product?product_name=NAME` with NAME replaced by the filename. Put these 579 ASDFs in the sibling directory `../roman_lmc_car1661_wfi01_l2/`.
2. In the working directory put [the first L4 catalog](https://mast.stsci.edu/search/roman_wfi/api/v0.1/retrieve_product?product_name=r0101802001001001001_0001_wfi01_f146_cat.parquet) (SHA256 869acc7689237f172d85d349a7e2731d2a2f39e35cf38f8e065c356e1349cad0) and [Jay Anderson's F146 WFI01 library](https://www.stsci.edu/~jayander/RST1PASS/LIB/STDPSFs/F146/STDPSF_RST_B146_WFI01_5x5_101x101.fits) (SHA256 2bb12dde37684c5f2e2fe17f0b466224a48328b1f78e69da9035409cee444397). Keep original filenames.
3. Use Python 3.12 with NumPy, SciPy, pandas, h5py, pyarrow, astropy, asdf, gwcs, Roman ASDF schemas, matplotlib and Pillow. These serial settings run all exposure indices. To parallelize phot.py, refine.py after preparation, get_pixels.py or get_remaining.py, use zero-based task indices with matching task counts and finish each stage before moving on.

```bash
set -eu
export SLURM_ARRAY_TASK_ID=0 SLURM_ARRAY_TASK_COUNT=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLBACKEND=Agg
mkdir -p series refits pixels remaining
python3 prepare.py
python3 phot.py
python3 refine.py prepare
python3 refine.py
python3 merge.py
python3 search.py
python3 package.py
python3 binning.py
python3 scan.py
python3 refit.py
python3 inject.py
python3 get_pixels.py
python3 get_remaining.py
python3 pixels.py
python3 vet.py
python3 display.py
python3 verify.py
python3 shuffled.py
python3 cutout.py
```

Compare shortlist.csv and split_check.csv joined by label and kind to catalog.csv, which adds the prior-work annotations. Compare shortlist_lightcurves.csv to the concatenated curves files. The fixed stamp lists cover the original review set. If a changed calibration produces new candidates, extract their stamps before interpreting offsets. The single shuffled trial uses a common random permutation after detrending and gives the local-neighbor and instrument checks permissive defaults. It breaks time correlation and only tests accidental orderings.
