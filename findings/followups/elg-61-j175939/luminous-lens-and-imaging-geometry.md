---
parent: elg-61-j175939
id: luminous-lens-and-imaging-geometry
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-15'
title: ELG-61 luminous-lens refit weakens the stellar exclusion and reverses the AO search direction
summary: The astrometric excursion survives 18 field controls. A refitted 0.8 M☉ star costs Δχ² = 9.91, so the quoted ≥5.2σ exclusion does not follow. Its predicted 2027.0 position is 77 mas northeast. Both a neutron star and a black hole remain viable.
evidence:
  - label: Astrometric signal
    value: 619 CCDs in 71 transits give θE = 3.593 ± 0.627 mas, or 3.219 ± 0.674 mas including scan harmonics.
  - label: Lens mass
    value: With baseline-trained correlated noise a 1.4 M☉ lens lies only Δχ² = 0.63 above the grid minimum.
  - label: Imaging
    value: The 0.8 M☉ model predicts Ks = 16.62 and offsets of +76 mas east and +27 mas north in mid-2027.
images:
  figures:
    - src: findings/followups/elg-61-j175939/assets/luminous-lens-and-imaging-geometry/ELG-61.webp
      caption: OGLE and Gaia photometry, Gaia along-scan residuals, mass profiles and sensitivity to the parallax prior. The shaded observing gap includes peak magnification.
    - src: findings/followups/elg-61-j175939/assets/luminous-lens-and-imaging-geometry/ELG-61-AO.webp
      caption: Lens relative to source at 2027.0, east left. Blue points sample the unblended log-prior fit to parent inputs. Stars show two individual solutions. The right panel tests the direction using only photometry.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/reproduce.py
  data_inputs: ESA Gaia DR4 epoch astrometry and photometry, OGLE-IV EWS 2016-BLG-0016, local Gaia controls, parent transit tables, VVV Ks and stellar grid.
  files:
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/reproduce.py
      label: Offline audit runner
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/requirements.txt
      label: Python dependencies
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/data61.py
      label: Transit reduction and time series
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/astro.py
      label: Harmonics and grouped resampling
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/controls.py
      label: Field controls and prediction tests
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/photo.py
      label: Photometry and direction scans
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/joint.py
      label: Luminous and dark joint fits
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/space.py
      label: Spacecraft parallax factors
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/gp.py
      label: Correlated photometric noise
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/stress.py
      label: Alternative cuts and imaging offsets
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/nested.py
      label: Nested sampling for both signs
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/post.py
      label: Posterior weights and sky predictions
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/report.py
      label: Profile comparisons
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/plot.py
      label: Both diagnostic figures
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/download.py
      label: Optional ESA and OGLE refresh
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/ctrlget.py
      label: Optional comparison star refresh
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/catalog.py
      label: Optional Gaia catalog queries
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/inputs.json
      label: Parent tables and magnitude grid
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/ASTROMETRY.csv
      label: Gaia DR4 target CCD measurements
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/PHOTOMETRY.csv
      label: Gaia DR4 target epoch fluxes
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/lightcurve.csv
      label: OGLE observations in scaled units
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/comparison.csv
      label: Field star transit averages
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/source.csv
      label: Field source selection
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/gaia_source.csv
      label: Target catalog row
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/spurious_signal.csv
      label: Scan diagnostics
    - path: findings/followups/elg-61-j175939/code/luminous-lens-and-imaging-geometry/ap_xp.csv
      label: Source properties
---

### What changes

The OGLE brightening and a Gaia astrometric excursion both survive independent reduction. Two conclusions need revision. The ≥5.2σ stellar exclusion evaluates lens light along a trajectory optimized without a luminous lens. The proposed AO direction uses the source motion relative to the lens. Both issues affect the observation needed to test this candidate.

### Refit the light and centroid together

Following [Kaczmarek et al., eq. 8](https://arxiv.org/abs/2612.06217), let f be the baseline G source fraction, A the magnification and F = fA/(1−f+fA). For the dimensionless vector u from lens to source, the photocenter displacement is θE u [F/(|u|²+2) + F−f]. The F−f term accounts for the source brightening relative to the lens.

At each stellar mass I fitted both signs of the impact parameter, tied G and I dilution to lens distance and luminosity, and fitted the flux-weighted baseline parallax directly in the Gaia time series. Counting the catalog parallax again would reuse the same measurements. I adopted the parent's stellar grid, source distance 8.952 kpc, parallax bias −0.03859 mas and extinctions (2.85, 2.00, 0.35) mag in G, I and Ks rising linearly to 4 kpc. Lens flux cannot exceed the observed Ks flux. This model assumes one lens and no third light.

A **0.8 M☉ star** fits at 2.735 kpc with θE = 1.286 mas, πE = 0.197 and tE = 55.1 d. It contributes 10.6%, 13.4% and 6.4% of baseline G, I and Ks. Relative to the best free-fraction fit, Δχ² = 9.91 on the parent inputs, 10.05 in the independent spacecraft reduction and 8.73 with the full dust column on parent inputs. The star is disfavored. The conditional parallax discrepancy on the original trajectory cannot establish a ≥5.2σ rejection of the refitted stellar family. These model comparisons have no calibrated Gaussian significance.

### Where to search

The parent's own motion calculation subtracts the PA 241.6° vector from source motion to obtain lens motion. In that rectilinear approximation the late lens lies toward **61.6°** from the source. Propagating the joint fits with impact parameter and annual parallax yields the following examples. PA runs east from north.

| Model | Separation and PA at 2027.0 | East, north at 2027.5 |
|---|---|---|
| Free, 5 M☉ | 208 mas, 75° | +210, +57 mas |
| Free, 1.4 M☉ | 163 mas, 73° | +163, +49 mas |
| Stellar, 0.6 M☉ | 75 mas, 71° | +74, +25 mas |
| Stellar, 0.8 M☉ | 77 mas, 71° | +76, +27 mas |
| Stellar, 1.0 M☉ | 73 mas, 70° | +71, +26 mas |

Search the full field. For the 2027 bulge season, test injected sources at 70–100 mas with ΔKs ≈ 2.6–3.5 mag across position angles. A null result at 0.24 arcsec alone misses the close stellar alternatives. Repeat imaging can test relative motion. Even a stringent lens-light limit leaves the neutron-star versus black-hole question open.

### How much mass information survives?

The winter gap hides maximum light. Only seven Gaia G visits in five groups sample the event within 3.5 nominal Einstein times. The photometry-only direction scan spans just 1.20 in χ² with free source fractions. Since M/M☉ = θE(mas)/(8.144 πE), weak annual parallax leaves a broad mass range.

| Δχ² from each free-fraction grid minimum | 1.4 M☉ | 3 M☉ | 5 M☉ | 15 M☉ | πE → 0 |
|---|---|---|---|---|---|
| Parent bins and geometry | 2.31 | 0.16 | 0 | 0.22 | 0.48 |
| New OGLE bins and Gaia spacecraft factors | 1.69 | 0 | 0.16 | 0.69 | 1.28 |
| Correlated OGLE noise | 0.63 | 0 | 0.18 | 0.60 | 1.03 |

Motivated by [Lam & Lu](https://arxiv.org/abs/2308.03302), I trained a white plus exponential noise model on 139 ten-day bins more than 400 days before peak. I fixed its fractional amplitudes at 0.00407 and 0.00672 and correlation time at 21.8 days for the last row. The rows are separate sensitivity tests.

With an unblended dark lens, fixed source distance and profiled linear nuisance terms, nested sampling of both signs gives 85–89% of parent-input weight above 3 M☉ for log-uniform πE and 54–60% for uniform πE over the same 0.00316–1 interval. These ranges span the original audit run and a full rerun with the packaged inputs (350 live points per sign). The independent reduction gives 81% and 46–47% respectively. Sampling variability matters. These fractions depend on prior bounds and omit Galactic event rates. They cannot establish a black-hole probability.

### Astrometric checks

I reconstructed 71 strict transits from 619 CCDs. Adding 3ψ and 5ψ scan harmonics lowers the conditional amplitude/error from 5.73 to 4.77. An alternative within-transit MAD selection adapted from [Wyrzykowski et al.](https://arxiv.org/abs/2612.04044) gives 3.259 ± 0.780 mas over 73 transits. On day 2289 BP changes from 15.55 to 19.23 in 1.78 h while G changes by only 0.025 mag. Omitting that entire day gives 3.397 ± 0.977 mas on the strict harmonic fit. BP contamination need not affect the astrometric window.

For 18 stars within 21.6 arcsec with 17.1 < G < 18.7 and RUWE < 1.3, I tested the same fixed event template against a five-parameter plus harmonic baseline. Dividing the χ² improvement by the larger of one and the lens fit's reduced χ² gives 23.04 for ELG-61 versus 4.71 median and 9.27 maximum for controls. Subtracting median baseline residuals from at least six neighbors within 0.001 d gives 23.29. A shared additive error seems unlikely. This small comparison cannot calibrate a survey-wide false-alarm rate.

Holding out each of 32 visit groups in turn gives summed squared standardized prediction errors of 101 for lensing, 158 for a static variable photocenter and 543 for a moving blend. The latter fits separate east and north offsets and drifts times 1−1/A. In 80,000 group sign flips the local tail fraction for adding lensing changes from 0.00014 against the harmonic baseline to 0.042 against that flexible blend. These tests assume independent symmetric group errors. Target-specific contamination remains an open question.

### Reproduction

This AI-assisted audit uses the same underlying observations as the parent. Install requirements.txt with Python 3.13. The command runs offline, regenerating the mass grids, four nested runs and both PNGs in the script directory. Subsequent runs reuse samples unless passed --nested. Mass code zero denotes the πE → 0 limit. Run download.py and then ctrlget.py from that directory only to refresh the [OGLE EWS](https://www.astrouw.edu.pl/ogle/ogle4/ews/2016/blg-0016/phot.dat) and [ESA Gaia DR4](https://gea.esac.esa.int/archive/) inputs. Credit to OGLE, ESA/Gaia/DPAC and [@pharaouk for the comparison tables and stellar grid](https://github.com/macrogrants/skydex/tree/3453ff4407b8c34b2f720a7e3c15052c0918dd9d/findings/code/elg-61-j175939). No independent AO data or image-level injection tests were available here.
