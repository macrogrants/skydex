# TIC 252889860 · TESS follow-up of the second system in Ian King's report

[Ian King's ZTF DR24 report](https://skydex.org/tic-159848948-two-detached-eclipsing-binaries) identifies this system and supplies the predictions. Its lead system is a different star. This check uses NASA TESS full-frame image cutouts from [MAST TESScut](https://mast.stsci.edu/tesscut/), centered at 100.983188°, +48.621764°. It supports recurrent unequal dips in this field. The exact source, possible unresolved blends, period uniqueness and any small shift from half phase remain open.

## Reproduce

Tested with Python 3.12.16, NumPy 2.3.5 and Astropy 8.0.3. Run in this directory. The first command downloads missing 7 × 7 cutouts into a local cache and checks all three CSVs. The second repeats the same reduction offline.

```sh
python reproduce.py --download cache
python reproduce.py --raw cache
```

Use an empty cache for a fresh download. The downloads total about 21 MiB. The script checks SHA-256 of the concatenated TIME, QUALITY and FLUX arrays as little-endian 64-bit floats in C order. Wrapper bytes can change. The script compares numerical table values to absolute tolerance 0.000002. Add `--out newfolder` to write separate tables. With no arguments it only checks the central peak labels and summarizes the supplied tables.

## What the scan found

The algorithm ranked dips without using predicted times. We already knew the system's period, duration and earlier TESS measurements when designing it. This is an exploratory check on the same exposures. Of 17,559 usable frames, 15,792 met the scan coverage threshold. The five strongest separated losses matched the five well-covered primaries. Ranks 6–9 and 11 matched the five well-covered secondaries. Rank 10 missed the one-hour tolerance, 82.85 minutes early relative to the incomplete final primary. That event remains excluded.

| Sector | Eligible scan centers | Predicted primary losses | Predicted secondary losses |
|---|---:|---:|---:|
| 20 | 1,059 | 5.056, 6.002 | 2.364, 2.863 |
| 60 | 7,441 | 5.795, 7.497 | 2.421 |
| 73 | 7,292 | 6.798 | 2.335, 1.602 |

The table gives electrons per second lost in the 1.25-pixel aperture at the predicted times. The scan uses a separate Gaussian filter. Scores depend on the filter and sky model. They do not give intrinsic stellar eclipse depths.

## Measurements and controls

- Keep finite frames with QUALITY zero. At each trial center compare the mean within ±1 h to a line interpolating the two 3–6 h wing means at their actual mean times. Include left edges only. Each interval requires at least 60% of nominal samples using TIMEDEL.
- [Ranked peaks](ranked.csv) use a normalized Gaussian with standard deviation 0.75 pixel at the header WCS position plus an affine sky, fit by least squares to each frame. Rank all eligible sample centers by loss, greedily removing centers less than 12 h from a stronger retained one per sector. Pool and rerank. Sign +1 means dimming, −1 brightening. Widths 0.60 and 0.90 gave the same first 11 match labels. The central brightening scan gave no matches among its top 12. Of eight overlapping positions displaced by two pixels on one or both detector axes, seven had no matches among their top 12 dips and one had one. Detector offsets probe nearby light, without resolving close sources.
- [Predicted windows](windows.csv) use King's HJD UTC 2459202.96487 + 11.679392 × (cycle + phase) with phase 0 or 0.50128. We approximate BJD TDB by changing time scale and adding the Sun's projected barycentric light time. BTJD subtracts 2457000. Half-integer labels denote secondaries with the 0.00128 correction included. Sum pixels within 1.25 and 1.70 pixels of the fixed WCS position after subtracting each frame's median at radii ≥2.5 pixels. Ten of 14 predictions had adequate coverage. Four failed because at least one region had too few usable samples.
- [Shifted controls](shifts.csv) average eligible losses with equal event weights in each sector and class. Move the predictions by +0.12 to +0.38 cycles inclusive on 20 or 2,601 equally spaced offsets. The equal-count rows require as many eligible events as at the real prediction. A blank maximum means no valid controls. The shifted windows overlap extensively. Counts cannot be interpreted as independent trials or false-alarm probabilities.

**Aperture sensitivity matters.** In sector 73 the two secondaries average 1.9683 e⁻/s at 1.25 pixels. The largest dense shifted mean reaches 1.9560. At 1.70 pixels the mean is 1.9688 and the shifted maximum is 3.2258. Of 1,887 wide controls with exactly two eligible events, 37 reach or exceed the observed mean. Dense wide controls also exceed the secondary means in sectors 20 and 60. Every measured primary remains deeper than every measured secondary in both apertures. The evidence is strongest for the recurring sequence as a whole.
