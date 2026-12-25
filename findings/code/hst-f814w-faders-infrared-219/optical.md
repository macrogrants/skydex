# Can a single fading event predict later red light?

Run `python3 optical.py` from the survey directory with NumPy and SciPy installed. The script refits all 219 positions in Hubble F814W using the [visit measurements](recovery-visits.csv) and [error scales](optical-errors.csv). It checks the fit and prediction columns of [forecasts.csv](forecasts.csv) against the recomputed results, to within rounding. The script starts from the reduced measurements. It leaves all files unchanged.

The join uses the site number and modified Julian date (mjd) for 1,058 visits. The new columns pe and ae are the visit medians of the profile and aperture error scales across valid exposures, in the same flux units as p and a. The ratios rp, ra and rg divide the profile, aperture and Gaussian measurements by their respective bright references. We supply the ratios to preserve the original precision and check them against the rounded fluxes. All three estimates share pixels.

## How to read the test

We used the [single-event histories and error model](forecasts.md) with 16,384 scrambled Sobol points per position, seed 92813. Each history starts at the bright level and changes once between the selected bright and faint visits. The steady star, contracting remnant and fallback examples differ in how the underlying light changes as dust clears. For each position, we used the median of the three ratios. The error scale combines the normalized profile and aperture errors, scatter among ratios, and absolute and proportional floors in quadrature.

The descriptive minimum cost uses all usable visits other than the bright reference. The forecast weights use only observations before the cutoff, 120 days after the **selected faint visit**. Four initial fades were inconclusive. Of the 215 remaining positions, 45 had usable observations on or after the cutoff. The [return census](recovery.md) uses the first qualifying low and therefore tests more positions.

| Error floors and free amplitude | Steady | Remnant | Fallback | Repeat the low | Predict half |
|---|---:|---:|---:|---:|---:|
| 5%, 0.1–10 | 0.600 | 0.625 | 0.648 | 0.660 | 0.502 |
| 10%, 0.1–10 | 0.606 | 0.627 | 0.651 | 0.660 | 0.502 |
| 10%, 0.01–100 | 0.606 | 0.603 | 0.644 | 0.660 | 0.502 |

Each number is a mean absolute error in units of the original bright flux, averaged first within a position and then equally over 45 positions. Smaller is better. The steady model fixes its amplitude at one. Widening the amplitude range reverses the ordering of the first two models. Simply guessing half the original light gave a smaller error than any of the three. We added that baseline after seeing the model errors. These tests provide little basis for choosing a physical mechanism across the sample.
