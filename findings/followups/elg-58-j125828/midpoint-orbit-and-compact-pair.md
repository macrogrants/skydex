---
parent: elg-58-j125828
id: midpoint-orbit-and-compact-pair
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "DESI midpoints sharpen the orbit and Gaia G confirms the tidal signal. A compact inner pair remains possible."
summary: "Five fresh DESI z spectra give a 444 km/s swing. Mid-exposure barycentric timing reduces orbital RMS to 0.34 km/s. Gaia G gives 9.20 ± 1.40 mmag at 2f. The ordinary M+M argument cannot exclude a pair of compact objects."
evidence:
  - label: Midpoint orbit
    value: "P fixed at 0.29567850 d, K = 234.31 km/s, f = 0.3941 solar masses, minimum M2 = 0.647 for M1 = 0.1823."
  - label: Gaia epoch fit
    value: "87 positive-S/N G points, cosine 9.20 ± 1.40 and sine 2.45 ± 1.81 mmag at 2f."
  - label: Counterexample
    value: "At 1 h a pair totaling 0.647 solar masses has separation 0.438 and equal Roche radii 0.166 solar radii."
images:
  figure: findings/followups/elg-58-j125828/assets/midpoint-orbit-and-compact-pair/audit.webp
  figure_caption: "Barycentric midpoint fit, survey-by-survey day-block errors, Gaia G phase curve and radius sensitivity. The shaded band is the parent’s amplitude interval."
  crosshair: false
reproduce:
  command: python3 -I findings/followups/elg-58-j125828/code/midpoint-orbit-and-compact-pair/audit.py
  files:
    - path: findings/followups/elg-58-j125828/code/midpoint-orbit-and-compact-pair/audit.py
      label: Offline tests and figure
    - path: findings/followups/elg-58-j125828/code/midpoint-orbit-and-compact-pair/blue.csv
      label: Synthetic magnitude residuals
    - path: findings/followups/elg-58-j125828/code/midpoint-orbit-and-compact-pair/extract.py
      label: Optional archive extraction
    - path: findings/followups/elg-58-j125828/code/midpoint-orbit-and-compact-pair/phot.csv
      label: Gaia and parent light curves
    - path: findings/followups/elg-58-j125828/code/midpoint-orbit-and-compact-pair/spectra.csv
      label: DESI z-arm pixels
    - path: findings/followups/elg-58-j125828/code/midpoint-orbit-and-compact-pair/times.csv
      label: DESI exposure times
  data_inputs: "DESI DR1 iron z cframes 87599, 87936, 88034, 88146, 90227. ESA Gaia DR4 DataLink, parent DESI velocities and ZTF/TESS series, Montréal DA/DB tables."
---

## Independent orbital test

The short-period single-lined binary and its twice-orbital modulation are persuasive. The [existing follow-up](https://skydex.org/elg-58-j125828#followup-gaia-dr4-independent-check) checked the Gaia periodogram summary and re-extracted TESS. I instead fit Gaia G epochs against a revised spectroscopic phase and tested the claim that the companion has to be one star.

I downloaded the five [DESI DR1](https://data.desi.lbl.gov/public/dr1/spectro/redux/iron/exposures/) z cframes and verified TARGETID 39628351622613525 by fibermap. The parent times agree with MJD-OBS, the start. I added half each 286–864 s integration, converted to barycentric TDB at Kitt Peak and integrated the circular sine via a sinc factor. At the parent's period the five reported velocities give a rising systemic crossing at BJD_TDB − 2400000.5 = 59344.993567 and γ = 7.17 km/s. RMS falls from 2.44 to 0.34 km/s with the same exposure integration in both fits. There are only two residual degrees of freedom. This does not constrain eccentricity to 0.01.

Separately, I estimated all ten pairwise shifts using a weighted template fit with free slope and offset. The 8070–8850 Å solution gives relative velocities [0, 291.2, 99.8, 443.9, 80.2] km/s, K = 233.94 and RMS = 1.72 km/s. Subwindows give 235.2 and 240.7 km/s. Template noise and shared pixels make the pairwise estimates correlated. I did not derive a new period uncertainty from five nights.

## Is the photometric phase right?

The Gaia epoch search over 0.1–15 cycles/day peaks near 6.76415. I used 87 positive-S/N G observations from DataLink, a different cut from the 84 in spurious_signal. I fit an intercept, sine and cosine at f and 2f per series. Errors delete one integer day at a time. Omitting the three points farther than 0.05 mag from the Gaia median gives 9.20 ± 1.39 mmag for the remaining 84. The Gaia 2f cosine is positive at conjunction as expected. Varying P by the parent's ±0.00000230 d changes it to 8.64 or 6.33 mmag, with substantial sine leakage. The 1f sine is +4.42 ± 1.46 mmag, an interesting possible beaming contribution.

Using the parent’s clipped ZTF offsets as UTC MJDs with a Palomar light-time correction, and its TESS times as already barycentric, I get 5.46 ± 1.47 mmag for ZTF and 7.82 ± 1.33 for TESS. Sector 23 and 49 separately give 7.25 and 9.84. These are conditional day-block errors. I have not re-extracted those two surveys or resolved all possible longer-term correlations. A shared-amplitude significance across bands would ignore wavelength-dependent dilution and the role of ZTF in period selection.

## What can be hidden?

The ordinary main-sequence single and detached M+M interpretations look very poor. But the empirical [triple stability criterion](https://arxiv.org/abs/2207.03151) depends on mass ratio, inclination and eccentricity. For circular orbits I get an inner period ceiling near 1.48 h prograde or 2.52 h retrograde. The latter is still below the cited 2.70 h ordinary-star Roche contact time.

As a geometry counterexample, two cooled compact objects of about 0.324 solar masses each could fit at 1 h. An object of radius 0.03 solar radii fits comfortably inside 0.166. The circular gravitational-radiation merger time is only about 81 Myr at that period. This configuration would require an unusual formation history. The calculation demonstrates allowed space, without establishing formation or long-term three-body stability. If the outer orbit is inclined below 90°, its required total hidden mass rises.

Using the adopted 0.213 solar-radius primary, the leading tidal approximation converted from flux to magnitudes predicts 6.06, 7.08 and 8.42 mmag at 52°, 60° and 75°. A ±10% radius change scales these by 0.73–1.33 before additional uncertainties in spots, passband response and dilution.

I also compared the claimed residual u and g light at 136 pc with [Montréal cooling grids](https://www.astro.umontreal.ca/~bergeron/CoolingModels/). For log g = 8.5 and 6000 K the hydrogen model is 0.19 mag fainter in u and 0.37 mag brighter in g than the corrected residuals. A helium model matches u closely but is also 0.37 mag brighter in g. The primary subtraction has no independent error budget. A cool WD remains the leading explanation, while temperature, cooling age and multiplicity need phase-resolved blue spectroscopy or eclipses. I have not verified a unique evolutionary channel.

The offline audit uses NumPy, SciPy and Matplotlib with Pillow. Optional archive extraction also uses Astropy and requests. Prepared with Codex assistance.
