---
parent: elg-65-j181010
id: lens-light-and-parallax-sensitivity
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: '2026-12-21'
title: ELG-65 retains an astrometric signal, but the lens mass, blend and imaging separation depend on the fit
summary: A new Gaia and KMTNet fit puts 1.5 and 3 solar masses within 0.01 in χ² on rebinned pySIS data. A luminous 1.15 solar mass lens fits within Δχ² = 0.98 and predicts about 69 mas in July 2027. A null at 81 mas alone cannot identify a dark lens.
evidence:
- label: Astrometry, 57 clean transits
  value: Δχ² = 38.96 over baseline, 1.63 over a step
- label: Dark lens, new pySIS bins
  value: Δχ² = 0.136 at 1.5 M☉ and 0.133 at 3 M☉
- label: Luminous 1.15 M☉ example
  value: 2.31 kpc, θE = 1.70 mas, source fraction 0.470
images:
  figures:
  - src: findings/followups/elg-65-j181010/assets/lens-light-and-parallax-sensitivity/audit.webp
    caption: A shows sensitivity to scan-angle terms and hypothetical shared visit errors. B compares dark-lens profiles within each reduction. C shows the model-dependent blend and source against nearby Gaia stars. D varies the parallax prior within the dark model on rebinned pySIS.
  crosshair: false
reproduce:
  command: python3 -I findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/reproduce.py
  data_inputs: Gaia DR4 DataLink epoch astrometry and photometry, Gaia TAP neighborhood and catalogue tables, KMT-2017-BLG-1224 pySIS and DIA I-band series, parent verifier and archive bundle, reduced nested sampling output.
  files:
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/reproduce.py
    label: Run the entire offline audit (reproduce.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/ASTROMETRY.csv
    label: Gaia DR4 CCD astrometry (ASTROMETRY.csv)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/PHOTOMETRY.csv
    label: Gaia DR4 epoch photometry (PHOTOMETRY.csv)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/all_source_astrometry.csv
    label: Gaia IPD quality flags (all_source_astrometry.csv)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/astro.py
    label: Deflection and alternative templates (astro.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/cdf.csv
    label: Mass quantiles for three priors (cdf.csv)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/chrom.py
    label: Paired color bootstrap and scan-angle checks (chrom.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/compact.py
    label: Reduce sampler output for offline plotting (compact.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/controls.py
    label: Common residuals and leave-group-out test (controls.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/ctrlget.py
    label: Retrieve local reference epochs (ctrlget.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/daily.csv
    label: Three-site KMTNet daily bins (daily.csv)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/data.py
    label: CCD selection and Earth ephemeris (data.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/download.py
    label: Retrieve Gaia epochs and neighbors (download.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/field.csv
    label: Gaia color-magnitude field (field.csv)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/field.py
    label: Gaia color-magnitude field (field.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/kmt.py
    label: Download KMTNet reductions (kmt.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/meta.py
    label: Query Gaia metadata (meta.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/model.py
    label: Joint light curve and astrometric models (model.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/nested.py
    label: 280 live points per sign (nested.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/offset.py
    label: Blend position and relative motion (offset.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/paper.py
    label: Reconstruct the submitted inputs (paper.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/phys.py
    label: Lens mass profiles (phys.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/plot.py
    label: Render four diagnostic panels (plot.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/post.py
    label: Weighting and sky propagation (post.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/quantiles.csv
    label: Nested sampling summaries (quantiles.csv)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/reduce65.py
    label: Generate ground bins and control transits (reduce65.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/reference.csv
    label: Gaia control transits (reference.csv)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/repeat.py
    label: 720 live points per sign (repeat.py)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/source.csv
    label: Gaia neighborhood (source.csv)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/vari_microlensing.csv
    label: Gaia catalogue event (vari_microlensing.csv)
  - path: findings/followups/elg-65-j181010/code/lens-light-and-parallax-sensitivity/weights.py
    label: Independent ground error rescaling (weights.py)
---

### What needs correcting

I reproduce the submitted 3.21 M☉ dark-lens fit. The same observations also allow an ordinary foreground star. The key issue is that the fraction of light assigned to the source changes with the lens model. This changes the inferred blend color, relative proper motion and where to look for a luminous lens.

The parent lists a G-band lens fraction of 0.33 for its 1 M☉ solution and compares it with a blend fraction of 0.357. In the corresponding row of its own luminous profile the **source fraction is 0.477**, leaving 0.523 for the blend. That leaves about 19% of the total G light unexplained by the two stars. The parent code permits additional light, allows a 0.05 tolerance in fractional flux, and checks catalogue parallax after the fit. The quoted agreement mixes two different solutions.

### Independent mass profiles

I reran the verifier and retrieved [Gaia DR4](https://gea.esac.esa.int/archive/) epoch data and both [KMTNet I-band reductions](https://kmtnet.kasi.re.kr/~ulens/event/2017/view.php?event=KMT-2017-BLG-1224). I fitted both signs of the impact parameter with multiple starting points. I used 58 clean G points and 57 astrometric transits, excluding the anomalous Gaia day 2669.521. I formed 452 pySIS and 482 DIA site-day bins after quality cuts, robust clipping and an additional within-day error term. The pipelines share images. They test sensitivity to processing. They cannot count as independent events.

In the table, the gain from photometric parallax compares two photometry-only fits. All other Δχ² values refer to that row's best static-blend dark fit. Masses are in solar units. The last two columns require the lens to supply all the excess G light. The pair is an equal-mass close binary in the point-lens limit.

| Input | Parallax gain | Best dark mass | Dark 1.5 | Dark 3 | Single 1.15 | Pair 2.5 |
|---|---:|---:|---:|---:|---:|---:|
| Submitted bins and weights | 5.43 | 3.21 | 1.35 | 0.01 | 2.37 | 3.14 |
| New pySIS | 3.83 | 1.38 | 0.14 | 0.13 | 0.98 | 3.21 |
| New pySIS, rescaled | 5.16 | 1.99 | 0.03 | 0.13 | 0.90 | 3.32 |
| DIA | 8.93 | 1.49 | 0.00 | 1.76 | 1.93 | 4.01 |
| DIA, rescaled | 9.21 | 1.47 | 0.01 | 1.69 | 1.85 | 3.99 |

I initially scaled errors upward against a common reference curve. The rescaled rows normalize each ground series to the residual scatter of its fitted rectilinear curve. The DIA photometric optimum has almost no G blend and a parallax direction around 166° east of north, far from the joint solution. Its larger gain does little to confirm the astrometrically preferred parallax vector. Even the submitted bins give directions near 162° from photometry alone and 18° jointly.

For luminous lenses I tied baseline parallax, lens flux and centroid motion together. I adopted the parent's dwarf calibration, 8 kpc source, total G extinction 2.50 mag, 110 pc dust scale height and −0.0446 mas bias, with baseline G = 16.87. Transferring the bias to epoch astrometry is an assumption. The 1.15 M☉ rebinned pySIS example gives 2.31 kpc and a blend color of 1.69 compared with the predicted 1.65. Color is a check after fitting. A 2.5 M☉ pair gives 1.39 compared with about 1.78 predicted. Stellar and extinction uncertainties remain. A wide pair requires separate lens modeling because the source can pass close to only one component. A summed-mass fit and the absence of obvious spikes do not establish a range of allowed binary separations.

### How secure are the deflection and color?

The reconstructed AGIS transit centroids agree within 0.000005 mas. I adapted the CCD cuts of [Kaczmarek et al., §§2–4](https://arxiv.org/abs/2612.06217), using a five-error within-transit median cut instead of AGIS residual clipping. For a fixed diluted rectilinear template, harmonics 3 and 5 and the parent's ×1.346 uncertainty scale, I get Δχ² = 38.96 over the baseline. Subtracting time-matched median residuals of 17 nearby comparison stars gives 40.49. Omitting each of 26 visit groups leaves at least 21.67. A common pointing error seems unlikely.

The improvement over a step fixed at the peak is only 1.63. A moving-blend template comes within 2.38, although it costs two extra parameters and requires about 37 mas/yr of relative motion. The DR4 IPD harmonic amplitude 0.2202 exceeds the 0.1 warning threshold in Kaczmarek et al. Adding a hypothetical shared 0.10 mas error per visit group lowers the baseline gain to 24.22. A 0.20 mas stress gives 11.89. These are sensitivity tests. Zero exceedances in 20,000 permutations gives a one-sided 95% binomial upper endpoint of 0.000150. The quoted 1/20,000 describes simulation resolution.

I recover BP−RP = 2.61 for the source and 1.24 for the blend on the fixed 81.05-day color curve. The verifier's own no-parallax solution has 88.78 days and gives 1.41 for the blend. The quoted contrast uncertainty omits intercept–slope covariance. Paired resampling of 27 visit groups gives about 0.30 mag scatter versus 0.234 quoted. Regressing color on brightening gives 0.360 ± 0.077 mag/mag with clustered errors and 0.260 ± 0.100 with harmonics 2–5. These diagnostics favor bluer additional light. A specific foreground star cannot be assigned a 5.85σ identification from them.

### What imaging could settle

For a dark lens, mass scales as θE/πE. I sampled both trajectory signs with dynesty and combined them by integrated weight, profiling linear nuisance parameters. On rebinned pySIS the median changes from 6.79 to 3.37 to 2.25 M☉ under priors uniform in log πE, πE and parallax-vector area, respectively. The range is 0.00316–1 for πE. The first median changes to 10.37 in a shorter run with 280 instead of 720 live points per sign. The upper tail is numerically fragile. These are conditional sensitivity calculations without Galactic population weights or dark versus luminous model odds.

At the submitted dark solution, allowing a separate blend offset and motion gives a source-minus-blend offset of (−2.04, −0.43) mas at peak and a formal 95% ellipse semimajor axis of 5.11 mas, neglecting differential blend parallax. A chance alignment this close deserves scrutiny. Source companions, lens companions and window contamination also merit testing, as in the [excess-light framework of Koshimoto et al.](https://arxiv.org/abs/1910.11448).

For July 2027 the dark model with log-uniform parallax places the lens at 84 mas (central 68% range 69–98), position angle 17° (6–30°) east of north. A separate blend need not follow that track. The 1.15 M☉ star and 2.5 M☉ pair predict approximately 69 and 71 mas from their heliocentric motions. **A single null at 81 mas cannot distinguish the hypotheses.** Obtain two or more multicolor high-resolution epochs, measure recovery completeness across separation and contrast, and extrapolate any candidate's motion back to the event. The neighboring-star bias in [Lam & Lu](https://arxiv.org/abs/2308.03302) and direct light limit in [Sahu et al.](https://arxiv.org/abs/2503.07820) illustrate the checks needed before claiming a black hole.

### Reproduction

This AI-assisted audit uses Python 3.11+, NumPy, SciPy, pandas, Astropy, Matplotlib and Pillow. Run the listed command from a SkyDex checkout. It refits the profiles and color and control tests, then renders audit.webp in a fresh results directory. The offline run uses reduced comparison transits, site-day bins and saved nested-sampling quantiles. Add --sample with dynesty 3.2.0 to recompute the samples, --fetch with requests to retrieve the source data and rebuild the bins, and --author to run the original verifier. The fit tables use mass = 0 for free mass. No additional MOA season was available for this audit. I have not independently repeated the parent survey ranking or performed binary-lens injection tests.
