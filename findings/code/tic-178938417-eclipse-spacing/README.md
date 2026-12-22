# Reproduce the eclipse-spacing test

Use Python with the versions in requirements.txt. From this directory run the following.

```sh
python3 replay.py
python3 figure.py
```

The offline replay refits 19 pairs from point-by-point normalized raw aperture photometry and compares the timing estimators, injections, catalog predictions and pixel summaries in the attached tables. windows.csv gives the sector, orbit number, eclipse type, time offset in days and relative flux minus one. Times are relative to BTJD 1442.996 + 5.97535 n for A, 2.53 days earlier for B. BTJD is BJD in TDB minus 2,457,000. The relative asset output path assumes the Skydex directory layout.

To repeat the full analysis in another working copy, including selection from the original light curves and pixel difference imaging, run the following. This downloads the files in sources.csv from public servers and verifies FITS checksums. Live catalog metadata and table ordering may change.

```sh
python3 fetch.py
python3 orbit.py
python3 second.py
python3 spacing.py
python3 coverage.py
python3 replay.py
python3 figure.py
```

## Sample and event selection

The original self-lensing screen compared a central brightening with neighboring flux. In this object the comparison windows contained dips. Across 659 stars in sectors 107–109, 13 met a multiple-period coincidence rule against 12.33 per shifted control on average. survey.csv gives the context. No compact-object identification results from that search. This study focuses on the rejected trigger TIC 178938417.

The initial dip analysis gave 5.97575 days in sectors 107–108. Extrapolating the original deep minimum, BTJD 4269.3309713, back through sectors 5, 32, 98 and 106 gives only 4 of 17 covered windows deeper than 2,000 ppm. The revised linear fit uses all seven sectors. Its in-sample window count is descriptive. The revised primary fit has epoch BTJD 1442.996171 and period 5.97534887 days. Omitting individual sectors gives 5.975335–5.975381 days. The primary timing residuals have structure, so this is a mean period with no long-range precision implied. The published 6.265319211-day clock is tested at its listed epoch 1443.001223. tests.csv uses a half-width of 0.012 days with at least 12 cadences. folds.csv also tests each period at arbitrary phase. The 5.6046-day VSX signal refers to rotation.

orbit.py uses 116,284 quality-zero cadences. Subtract a 361-cadence rolling median, detect troughs in 15-point medians, require local coverage and assign cycles from the S5 to S107 separation. The out-of-family troughs are retained in events.csv. An initial flux-deficit center uses weights above 1,000 ppm. second.py independently fits raw aperture flux around the selected centers with a local quadratic and symmetric generalized Gaussian of free depth, width, exponent and center. Broad B precedes narrow A. Of 49 fitted centers, 17 complete pairs survive. Four pairs in S32 and six in S106–109 enter the contrast. S5 and S98 are displayed for context. The choice of comparison epochs followed inspection. The 2018 gap exceeds the 2020 value, so a monotonic change across the entire baseline is excluded by the estimates.

## Sensitivity and physical interpretation

spacing.py compares those free fits with flux-weighted centers and three fixed-profile fits. The latter use linear, quadratic or cubic baselines. The measured contrast changes from 23.66 to 25.30 min. Deleting one pair from each epoch in all combinations gives 21.76–25.55 min. The ranges describe sensitivity, without a formal confidence level. coverage.py uses a common clock and selects solely on data coverage. This admits two additional pairs.

The 565 usable artificial pairs have 2.53-day separation. We place them 0.45–1.45 days either side of the actual events in the same SAP data. The 95th percentile absolute error is 3.42 min. For 32 offsets with at least three usable pairs per epoch, the largest difference between epoch medians is 3.65 min. Offsets overlap and are correlated. These injections test noise, cadence and baseline removal. They cannot exclude evolving stellar or eclipse asymmetries.

If a common propagation delay has derivative equal to radial velocity divided by the speed of light, the maximum change in delay across an interval L is bounded between two epochs by 2 K L / c for constant orbital semiamplitude K. At L ≤ 2.55 days and K = 5.4 km/s the bound is 7.94 seconds. The K comes from the [Gaia–TESS EB Atlas vetting table, row 50](https://github.com/doddo15/gaia-tess-eb-atlas/blob/8cfe66af6f2e4dcf49b221735c8b0e39df26dbcf/vetting/tebc/joint_new_dom.csv). That provisional outer solution extends beyond Gaia's baseline and allows the RV source to be free. This is a scale comparison conditional on the velocity tracing the eclipsing pair. It does not test dynamical interactions or validate an outer orbit.

In sectors 5, 32 and 98 we subtract core pixel medians from adjacent medians 0.07–0.11 days away on both sides, stack by type and sector and centroid positive flux within 2.5 pixels. All six stacks peak at pixel (4,4) in zero-based stamp coordinates. The largest differential centroid offset from the reference is 0.221 pixel, about 4.6 arcsec, so localization to the bright Gaia source is uncertain. Gaia DR3 4894801780022148992 is roughly 2 arcsec from the bright source, 7.97 mag fainter in G. No extrapolation of that flux ratio to TESS is assumed.

Gaia DR3 supplies 88 clean G transits, ASAS-3 supplies 933 filtered V points and NEOWISE supplies 335 paired exposures. Only one Gaia observation falls in the deep core of the revised fold. ASAS scatter is about 22 mmag. The ground times use HJD minus 2,457,000 and the WISE times approximate BTJD from MJD. Neither those time conventions nor the long extrapolation is suitable for minute timing. These checks do not confirm the change independently of TESS.

## Prior records and credit

The [Villanova entry](https://tessebs.villanova.edu/178938417), [SPOC trigger record](https://github.com/colindm/exofinder/blob/00738c08dff8a69048141cd7470238c765db26d8/checked/178938417-tce-5975.json), [period comparison](https://github.com/bytes06runner/exo_gargantua/blob/bd1bd45a10dbf84adcd837abfd2cc7092bcdc417/results/b6_per_target.csv) and [other independent search](https://github.com/kevinlizarazo/tess-hunt/blob/30bc756300ebd510f812646d265538b3dccbe24a/results/triage/20261015T155441Z-triage-7b12e25-3f57/known_to_spoc.csv) establish prior detection.

[Battley, Pollacco & Armstrong 2020](https://arxiv.org/pdf/2006.01721), Figure 10a–b, identify HD 28982 as an eccentric eclipsing binary. [Chakraborty, Wheeler & Kipping 2020](https://arxiv.org/pdf/2009.10232), Table 1, explicitly list TIC 178938417 with two dips at 5.9747 days. [Whiting et al. 2023](https://arxiv.org/pdf/2303.09712), Table 2, list its Gaia source as an acceleration candidate.

`checks.csv` records the original requests and their status. The first ExoFOP response was a help page. A later structured lookup returned TIC 178938417 and its alternative identifiers. Some earlier DOI searches used DataCite. Later arXiv and Zenodo searches succeeded. Direct SIMBAD queries failed. We found no earlier measurement of the 2020–26 change in eclipse spacing in the sources reviewed.

Data from NASA TESS, SPOC and MAST, ESA Gaia and DPAC, ASAS, NEOWISE, NASA/IPAC IRSA, AAVSO VSX and CDS VizieR. Follow the archive acknowledgements when reusing the observations.
