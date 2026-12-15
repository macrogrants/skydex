---
parent: elg-53-j200547
id: hidden-k-dwarf-recovery
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "Could Gaia have seen a hidden K dwarf in TIC 367881745? A search and injection test"
summary: "No significant second spectrum across 4,608 WD + K orbits in 33 Gaia DR4 spectra of A (p = 0.479). Even with the orbit supplied, a 5,000 K dwarf at the proposed 1.5% G-band contribution passes the detection threshold in only 6.9% of trials."
evidence:
  - label: Moving-line search
    value: "33 spectra, 12 visit groups, 5–100 d circular orbits. Best score 2.20, full-grid sign-flip p = 0.479."
  - label: Signal recovery
    value: "1.5% in G maps to about 1.38% of the RVS continuum for the 5,000 K template. Known-orbit recovery 6.9% at a 1% false-alarm threshold."
  - label: Sensitivity checks
    value: "8.1% recovery without deblended transits, 5.9% for a 5,250 K model with all spectra. The WD + K hypothesis remains viable."
images:
  figure: findings/followups/elg-53-j200547/assets/hidden-k-dwarf-recovery/recovery.png
  figure_caption: "Left, best score at each period versus the 95th percentile of maxima over the full grid. Right, recovery with the injected trajectory supplied. The red dot uses the parent’s 1.5% G-band example."
  crosshair: false
reproduce:
  command: python3 findings/followups/elg-53-j200547/code/hidden-k-dwarf-recovery/search.py
  files:
    - path: findings/followups/elg-53-j200547/code/hidden-k-dwarf-recovery/search.py
      label: "Offline search, visit sign tests, signal injection and plot. Add --live to rebuild both tables from the archives."
    - path: findings/followups/elg-53-j200547/code/hidden-k-dwarf-recovery/scores.csv
      label: "Per-transit projected dot products S and template powers I for two temperatures. Column suffix is velocity relative to gamma in km/s."
    - path: findings/followups/elg-53-j200547/code/hidden-k-dwarf-recovery/colors.csv
      label: "Model continuum to G-band photon integrals for converting light fractions."
  data_inputs: "ESA Gaia DR4 EPOCH_SPECTRUM_RVS for 4299153377290229248, BOSZ 2024, SVO GAIA/GAIA3.G and the earlier ELG-53 host velocity fit. Offline Python with NumPy, SciPy and Matplotlib."
---

## Findings

**Gaia would usually miss the proposed K dwarf.** I tested Farouk Elghamry’s 1.30 solar mass white dwarf plus 0.90 solar mass K dwarf example inside the unseen companion to the giant A. The [previous follow-up](https://skydex.org/elg-53-j200547#followup-epoch-rvs-and-systemic-recoil) measured the giant’s motion and tested the separate wide star B. This search uses only A’s spectra. It finds no convincing secondary lines and has too little sensitivity to distinguish this hidden pair from two faint white dwarfs or a single dark remnant.

**Search.** I used [Albireo](https://github.com/tjayasinghe/albireo/tree/a549a772196e6b94a390a1e38336acdc3aa057d0) to read all 33 DR4 epoch spectra and prepare vacuum [BOSZ 2024 templates](https://arxiv.org/abs/2407.10872) at [M/H] = +0.25 with 11 km/s additional Gaussian smoothing. At 848–868 nm I divided by the pixel uncertainties and projected out a quadratic continuum, a 4,750 K giant template and its first-order velocity shift separately at every epoch. The giant follows the DR4 elements with γ = 39.57 and K = 10.48 km/s from the earlier analysis.

The hidden pair moves opposite the giant with a semi-amplitude scaled by 1.25/2.20. To this motion I added the dwarf’s circular velocity for 96 log-spaced periods from 5 to 100 days, four equally spaced midpoints in cos inclination and 12 phases. Velocities are rounded to 4 km/s spacing. This illustrative grid samples possible motions without assigning a formation probability.

For each trajectory I summed the dot products of projected data and projected dwarf template, then divided by the square root of summed template power. I reversed the sign of each visit’s scores as a block, separating visits at gaps above four days. Searching the whole grid under all 4,096 sign assignments gave **p = 0.479** for the largest 5,000 K score. With the 22 transits free of deblended CCDs, p = 0.697. A 5,250 K template gave p = 0.419 using all transits. These are separate sensitivity checks. Sign calibration assumes independent visits with symmetric residuals.

**How often would a real signal pass?** I gave the test the exact injected trajectory and used its own one-sided 99th percentile under visit sign flips. In normalized flux I injected a fraction f times the difference between dwarf and giant templates, holding noise fixed. After projection the score increases by f times the square root of summed template power. The live script checks that identity directly on the pixels. I counted threshold crossings over noise signs and equally weighted trajectories. This is an optimistic known-orbit test. It does not require the search to identify the correct period.

| Model | RVS continuum fraction | Recovery |
|---|---:|---:|
| 5,000 K, no injection | 0% | 0.98% |
| 5,000 K, parent example | 1.38% | 6.9% |
| Same, excluding deblended CCDs | 1.38% | 8.1% |
| 5,250 K, parent example | 1.30% | 5.9% |
| 5,000 K, brighter control | 10% | 76.2% |
| 5,000 K, brighter control | 15% | 91.3% |

I treated 1.5% as a fraction of total G light and scaled the dwarf-to-giant flux ratio by the models’ median RVS continua per G photon, using the [SVO DR3 G response](https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=GAIA/GAIA3.G) as a proxy without reddening. These are illustrative continuum fractions. The median formal signal-to-noise ratio at the main injection is just 0.32 under independent pixel errors.

**Implication for observations.** A single null spectrum near line conjunction would carry little weight. Obtain multiple high signal-to-noise spectra on different nights and over several months to sample the hidden pair’s unknown phase. Test recovery of a moving 1–2% spectrum at the actual cadence and resolution before using a null result to reject the pair. Eccentricity, rotation, template mismatch and periods outside the grid remain untested. This analysis provides no new radial velocity for B.
