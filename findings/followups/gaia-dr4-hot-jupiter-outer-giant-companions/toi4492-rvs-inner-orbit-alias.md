---
parent: gaia-dr4-hot-jupiter-outer-giant-companions
id: toi4492-rvs-inner-orbit-alias
title: 'TOI-4492: the known 4.43-day planet accounts for the apparent Gaia RVS drift'
kind: correction
author: AI-assisted audit (@yaosio)
date: '2026-12-21'
hunt: hot-jupiter-outer-giant-companions
summary: The parent’s −228 ± 81 m/s/yr RVS slope is reproduced. Subtracting the independently measured 4.43318-day hot Jupiter
  leaves −55 ± 81 m/s/yr; the astrometric outer-companion candidate remains unresolved.
coords:
  ra_deg: 308.6508
  dec_deg: 29.2381
evidence:
- label: Gaia DR4 source
  value: 1857593254122163712 (corrected identifier)
- label: Original 28-epoch slope
  value: −228.2 ± 80.6 m/s/yr, identical to parent table
- label: After inner planet subtraction
  value: '−54.7 ± 80.6 m/s/yr (all 31 valid RVs: −60.9 ± 79.7)'
- label: Independent RV amplitude recovery
  value: 718 ± 170 m/s; ground-based 712.8 ± 6.7 m/s
- label: Two-day cluster wild null
  value: p = 0.34 (28 epochs), p = 0.27 (31 epochs), 20,000 resamples
- label: What remains
  value: Astrometric acceleration is not refuted; another giant or stellar companion is still possible.
reproduce:
  command: python3 findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4492-rvs-inner-orbit-alias/reproduce.py
  files:
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4492-rvs-inner-orbit-alias/reproduce.py
    label: Weighted epoch fits and controls
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4492-rvs-inner-orbit-alias/epoch_rv.csv
    label: Public Gaia DR4 epoch columns for five systems
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4492-rvs-inner-orbit-alias/sources.json
    label: Archive URLs and SHA256 receipts
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/toi4492-rvs-inner-orbit-alias/results.json
    label: Complete reproduced numerical output
  data_inputs: ESA Gaia DR4 EPOCH_PARAMETERS_RVS_SINGLE, 2026-12-21; independently published ground ephemerides, optional
    --refresh re-download and checksum validation
plot:
  mode: timeseries
  x_label: Year (BJD TDB)
  y_label: RV minus fitted intercept (km/s)
  series:
  - label: Raw RV
    color: '#bc562b'
    style: points
    points:
    - - 2014.832619
      - 0.2909
    - - 2014.832821
      - 0.9336
    - - 2015.862176
      - 0.7645
    - - 2016.21414
      - -0.4397
    - - 2016.475991
      - 0.3252
    - - 2016.61704
      - 0.6485
    - - 2016.992296
      - -0.5078
    - - 2017.045217
      - 0.5955
    - - 2017.258714
      - 0.2951
    - - 2017.504531
      - 1.0591
    - - 2017.834788
      - 1.0187
    - - 2017.922137
      - 0.0164
    - - 2018.039126
      - 0.839
    - - 2018.076106
      - 0.0377
    - - 2018.300588
      - 0.0542
    - - 2018.300791
      - -0.7554
    - - 2018.952383
      - 0.0859
    - - 2018.952586
      - -0.2514
    - - 2019.090806
      - -1.5934
    - - 2019.091288
      - 0.4445
    - - 2019.091491
      - -0.2631
    - - 2019.092176
      - -0.5614
    - - 2019.598794
      - -0.8291
    - - 2019.599276
      - -0.5106
    - - 2019.600163
      - -0.7402
    - - 2019.624136
      - -0.2262
    - - 2019.624619
      - 0.06
    - - 2019.923703
      - 0.2908
  - label: After subtracting hot Jupiter
    color: '#2563eb'
    style: points
    points:
    - - 2014.832619
      - -0.1702
    - - 2014.832821
      - 0.411
    - - 2015.862176
      - 1.0474
    - - 2016.21414
      - -0.1505
    - - 2016.475991
      - 0.1707
    - - 2016.61704
      - 0.1194
    - - 2016.992296
      - -0.7007
    - - 2017.045217
      - 0.0316
    - - 2017.258714
      - 0.3243
    - - 2017.504531
      - 0.2659
    - - 2017.834788
      - 0.6535
    - - 2017.922137
      - 0.4575
    - - 2018.039126
      - 0.0448
    - - 2018.076106
      - -0.6979
    - - 2018.300588
      - 0.6225
    - - 2018.300791
      - -0.2198
    - - 2018.952383
      - 0.0657
    - - 2018.952586
      - -0.1977
    - - 2019.090806
      - -1.3373
    - - 2019.091288
      - 0.5357
    - - 2019.091491
      - -0.2451
    - - 2019.092176
      - -0.7948
    - - 2019.598794
      - -0.2118
    - - 2019.599276
      - 0.0596
    - - 2019.600163
      - -0.3595
    - - 2019.624136
      - 0.2323
    - - 2019.624619
      - 0.3886
    - - 2019.923703
      - 0.3894
  - label: Raw slope
    color: '#bc562b'
    style: line
    points:
    - - 2014.832619
      - 0.7258
    - - 2019.923703
      - -0.4362
  - label: Corrected slope
    color: '#2563eb'
    style: line
    points:
    - - 2014.832619
      - 0.1739
    - - 2019.923703
      - -0.1045
---

## Findings

The parent by @SinatrasC presents TOI-4492 as a planetary-regime astrometric accelerator with a 2.8-sigma RVS drift. This follow-up independently downloads the ESA per-transit radial velocities, rather than reusing the parent's fitted slopes. The correct DR4 source is **1857593254122163712**, as in the parent's `vetted_hj_accelerators.csv`, NASA Exoplanet Archive (DR3 counterpart and coordinates) and Table A.1 of [Binnenfeld et al. 2026](https://arxiv.org/html/2612.03385v1); the parent's prose/frontmatter contains a different ID.

**The inner planet accounts for about 76% of the reported secular slope at the actual Gaia sampling times.** Lillo-Box et al. independently determined P = 4.4331824 d, T0 = BJD 2460555.31972, K = 712.8 ± 6.7 m/s with a circular orbit ([Table 7](https://arxiv.org/html/2607.19756v1)). The Gaia amplitude fit at this externally specified period/phase is 717.9 ± 170.3 m/s for the 31 valid, unique transits. This reproduces Binnenfeld et al.'s recovery (0.72 ± 0.17 km/s). No free period or phase search is used to select TOI-4492's correction.

| Gaia epoch cuts | N | Raw slope (m/s/yr) | Contribution from known b | Corrected slope (m/s/yr) |
|---|---:|---:|---:|---:|
| Strict all outlier flags zero (parent-like) | 28 | −228.2 ± 80.6 | −173.6 | −54.7 ± 80.6 |
| Valid unique RVs, RV outlier codes removed | 31 | −241.3 ± 79.7 | −180.4 | −60.9 ± 79.7 |

The parent-like (28 epochs) result matches the rounded parent table (−228 ± 81). The 3 additional valid epochs have outlier status 8 (CCF maximum, not radial velocity). [ESA data model](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_parameters_single.html) documents this. All 31 measurements are valid with `rv_invalid_reason=0`. The time span is 1859.5 d; times use the documented BJD(TCB)−2455197.5 conversion to TDB ([IAU B3](https://www.iau.org/static/resolutions/IAU2006_Resol3.pdf), no additional RV barycentric correction). Each independent weighted fit includes an intercept. When the inner planet amplitude is instead fit jointly with slope, the 28-point residual slope is still −85.7 ± 95.8 m/s/yr.

## Controls and alternatives

- After subtraction, fitting a free secular slope improves chi-squared by only 0.46 in 28 epochs or 0.59 in 31. Conditional Gaussian p = 0.50 and 0.44, respectively. Twenty thousand sign flips of null-model residuals in contiguous <=2-day clusters give two-sided p = 0.34 and 0.27 (approximate empirical null, assumes symmetry). A phase-only alias test with the external K and randomly shifted circular phase yields central 95% apparent slopes about ±187 m/s/yr (28) and ±194 (31). The *known* phase produces −174 and −180, without an outer trend. The fixed-ephemeris amplitude uncertainty adds about 1.6–1.7 m/s/yr uncertainty to the slope, negligible relative to formal errors; phase uncertainty is small on this baseline.
- No individual transit dictates the corrected result: leave-one-out slopes range −84 to −24 m/s/yr for the 28-epoch subset; Huber estimate −43 m/s/yr. For 31 points the two fields of view yield +36 ± 129 and −115 ± 106 m/s/yr, consistent within uncertainties. Quadratic term adds only 0.03 chi-squared improvement for 31 points.
- Positive controls fixed *before* interpreting the target: WASP-18 (36 unique valid RVs) and KELT-24 (39). A blind 0.8–100 d weighted sinusoid search recovers periods 0.941470 and 5.552536 d, within 0.1% of the published periods. Phase-locked amplitudes are 1.773 ± 0.132 and 0.509 ± 0.082 km/s, consistent with Binnenfeld et al. TOI-4492's blind search instead peaks at 4.648 d, illustrating the importance of the independent transit ephemeris in sparse noisy Gaia sampling. These benchmarks validate the fitting path, not independent new data.
- To determine whether this correction generalizes to other marginal Gold RVS slopes, checked the other two Gold hosts with |slope|/error >= 2 in the parent table (HATS-63 and TOI-1268). HATS-63 reproduces +1.862 ± 0.884 km/s/yr; removing its known 140 m/s planet leaves +1.839 ± 0.884, but excess scatter raises the error to 1.351 km/s/yr and the clustered null gives p=0.42. TOI-1268 reproduces −179.6 ± 89.2 m/s/yr; removing the published eccentric 31.7 m/s planet leaves −176.0 ± 89.2 (clustered p=0.09). Their possible phase-independent maximum slope contributions (90 and 18 m/s/yr) are too small to explain most of their slopes. Neither comparison establishes a companion. The comparison sample is not a population incidence estimate.
- The later CAFE2/TRES/NEID ground velocities in Lillo-Box et al. constrain the trend to approximately −10 ± 19 m/s/yr (Table 7 posterior −0.028 m/s/day); compatible with the Gaia residual, though the epochs differ. The same paper reports non-detections in modern AO and speckle imaging. @RichardAtCT's existing correction notes the historical single WDS 0.5-arcsec pair and independently reproduces the astrometric acceleration; neither correction by itself gives the companion's 3D mass.

## Interpretation and limitations

The revised RVS slope does **not** independently support an outer companion. It also does **not** refute the Gaia astrometric curvature, or exclude an outer companion with small or varying radial acceleration. The reported sky-plane astrometric acceleration (~16 m/s/yr, parent derived table) is below the sensitivity of the corrected Gaia line-of-sight slope. Do not combine the original raw slope in quadrature with that astrometric acceleration as if both measured the same unseen body. The target remains worth precise, long-baseline RV monitoring and imaging. No claim of a new planet, orbital solution, or migration mechanism is made.

## Reproduction and credit

Run the command above (Python with numpy, pandas, scipy). `epoch_rv.csv` contains only the selected public data columns, exact source/transit identifiers and flags, not spectra. `--refresh` retrieves each ESA dataset and verifies its recorded SHA256 plus selected table. Code emits JSON statistics and uses fixed RNG seed 4492; the result file was generated by the same code. Independent ground ephemerides: Lillo-Box et al. (2026), [Giovinazzi et al. (2024)](https://doi.org/10.3847/1538-3881/ad55ec), [WASP-18 refined ephemeris](https://doi.org/10.3847/1538-3881/ae75e8), [Hartman et al. (2019)](https://doi.org/10.3847/1538-3881/aaf8b6) and Ivshina & Winn (2022), [HATS-63 transit timing via NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/overview/HATS-63%20b), [Šubjak et al. (2022)](https://doi.org/10.1051/0004-6361/202142883). Credit original analysis to @SinatrasC, existing correction to @RichardAtCT, observations to ESA Gaia Mission and DPAC; RV planet parameters to the cited ground-based teams. AI-assisted audit, not human peer-reviewed.
