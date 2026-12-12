---
parent: hd-40397-530d-rv-planet-candidate
id: correction-hd-40397-530d-rv-planet-candidate
title: "Correction to HD 40397 b: signal stands; Bayes factor, vetting, HZ and activity wording corrected"
kind: correction
author: Sam Shapley (@samshapley)
date: 2026-12-12
summary: "An independent reanalysis finds the 529 d, K ≈ 2.4 m/s signal in HARPS and in Keck+APF separately. Four statements overreach: ln B is about 26-32, not 53.8; it passed only the revised vetting; the orbit crosses the HZ edges; three indicators show local power at P."
evidence:
  - label: "Reproduced"
    value: "From RVBank v2, Teklu 2025 and CLS: top peak 528.6 d after the trend (Baluev FAP 9e-10; ~6e-7 over 678 stars); ML P 529.0 d, K 2.43 m/s, e ≈ 0.36. HARPS alone peaks at 526 d (FAP 0.013), Keck+APF alone at 529 d (FAP 4e-4). With the joint orbit shape fixed, HARPS K 2.32 ± 0.24 and Keck+APF 2.84 ± 0.38 m/s: consistent within 1-1.5σ"
  - label: "Bayes factor"
    value: "ln B is about 26-32 with jitters free in both models, not 53.8. It depends on the jitter prior and on whether offsets and trend are profiled or marginalised: 31.3 with log-uniform jitters (0.05-10 m/s) and offsets and trend profiled, where ± 0.2 is sampling error only. Our value compared ln Z(planet) with the no-planet maximum likelihood at jitters frozen to the with-planet values. The planet is still strongly preferred"
  - label: "Pre-registration"
    value: "The signal failed the original pre-registered vetting, as did 47 of 48 near-HZ signals; the vetting code then passed 1 of 108 known planets, so it was fixed and rerun (PREREG deviation 3). It passes the revised vetting. The FAP statistic was also changed after the first run (deviation 2), and the search missed its 90% known-answer bar"
  - label: "Habitable zone"
    value: "a = 1.27 au and the mean insolation (0.55 of Earth's) are inside the conservative HZ (0.88-1.56 au), but at e ≈ 0.36 the orbit runs from 0.81 to 1.73 au and crosses both edges"
  - label: "Activity"
    value: "No indicator has a globally significant peak at P. But HARPS CCF FWHM, contrast and dLW show local power at 529 d (p ≈ 0.009, 0.002-0.003, and 0.01-0.05 or weaker depending on the detrending), and RV-indicator correlations reach |r| ≈ 0.55 (contrast, quadratic detrend; FWHM r ≈ 0.43; at most 0.37 without detrending). With 57 HARPS nights an activity cycle at P cannot be ruled out. Decorrelating against the HARPS indicators leaves K 1.9-2.05 m/s at 529 d, still the top peak"
---

## Findings
- **The candidate stands.** A reanalysis from the public catalogues finds the 529 d signal independently in HARPS and in Keck/HIRES+APF, with amplitudes consistent within 1-1.5σ (HARPS 2.32 ± 0.24, Keck+APF 2.84 ± 0.38 m/s) and matching phase. It survives dropping any instrument, the alternative reductions, a quadratic or cubic trend and decorrelation against the activity indicators. It is not a yearly alias, the window function, rotation, the companion's trend or the Gaia DR4 orbit. Under a linear-only trend, which the data strongly disfavour, the period shifts to about 545 d.
- **What we got wrong.**
  - The Bayes factor: ln B is about 26-32 with jitters free in both models, not 53.8. Our calculation froze the jitters in the no-planet model. The exact value depends on the jitter prior and on how offsets and trend are handled; our own 31.3 (log-uniform jitters, 0.05-10 m/s, offsets and trend profiled) carries ± 0.2 of sampling error only. The planet is still strongly preferred.
  - "Pre-registered vetting (all passed)": the signal passed the vetting as revised after the first pass, not as first registered. The revision fixed a bug that rejected almost every known planet, and it was logged as a deviation, but the finding should have said so where it says "pre-registered".
  - "The orbit lies inside the conservative habitable zone": only the semi-major axis and the mean insolation do.
  - "No peak and no correlation at P in any [indicator]": too strong. HARPS CCF FWHM, contrast and dLW show local power at 529 d, and their correlations with the RVs reach |r| ≈ 0.55. With 57 HARPS nights an activity cycle at P cannot be ruled out; decorrelating leaves K 1.9-2.05 m/s at 529 d. The HARPS bisector values in RVBank are rounded to 10 m/s, so they cannot test a 2 m/s effect.
  - "Neptune-mass": M sin i ≈ 28 M⊕ is super-Neptune. The eccentricity is only weakly preferred over a circular orbit.
- **What the false-alarm numbers mean.** Our white-noise test gave 1 false signal in 665 stars, but the real data gave 48 near-HZ signals above the threshold. Agreement between two independent facilities is the stronger argument, not the formal FAP.
- **Still needed.** New RVs near the predicted extrema, and an activity model with APF S-indices, which are not public.
