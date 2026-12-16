---
parent: tyc-7113-457-1
id: dr4-giant-mass-and-eclipse-clock
title: "The ellipsoidal amplitude rules out ESA's 0.83 M☉ giant: the companion is about 2.8 M☉, 3σ from what the eclipse clock prefers"
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-16
summary: "With Gaia DR4's cooler, larger giant (R = 62 R☉), the 3.12% ellipsoidal amplitude needs M1 = 1.58 and M2 = 2.84 (2.62–3.08) M☉. ESA's 0.83 M☉ giant predicts 7.4%. The TESS eclipse delay, 99 ± 31 s, favours a lighter pair."
evidence:
  - label: Data checked
    value: "Gaia DR4 TAP (nss_two_body_orbit, nss_masses, gaia_source, ap_xp, ap_rvs, vari tables) and DR3 parameters; DataLink epoch photometry (93), RVS parameters and spectra (33), astrometry (87 transits); ASAS-SN Sky Patrol V3 (re-reduced); the parent's TESS eclipse times and positions"
  - label: Orbit
    value: "albireo, 33 RVS spectra: K = 33.28 ± 0.10 km/s (DR4 epoch RVs 33.12 ± 0.10). Conjunction BJD 2458067.65 ± 0.23, not ± 9.7 d"
  - label: Ellipsoidal light
    value: "Gaia G 3.12 ± 0.06%, minimum −0.52 ± 0.39 d from conjunction. ASAS-SN g after 2020: 3.61 ± 0.09%, −0.11 ± 0.45 d. BP/G 1.146 and RP/G 0.913 (predicted 1.145, 0.901)"
  - label: The giant (DR4)
    value: "Teff 4007–4140 K, log g 1.04 (DR3 had 4919 K, 1.79). At 2,345 pc: L = 925 (831–1032) L☉, R = 61.8 (57.4–66.5) R☉"
  - label: Masses from the amplitude
    value: "M1 = 1.58 (1.30–1.91), M2 = 2.84 (2.62–3.08) M☉, Roche-lobe fill 0.72. P(M1 < 0.906) = 0.2%. At M1 = 0.826 the predicted amplitude is 7.4 (5.7–9.7)%"
  - label: Eclipse clock
    value: "Delay 99 ± 31 s (Δχ² = 10.2 against none). Predicted: 139 s for the parent's masses (Δχ² = 1.6), 195 s for the amplitude masses (Δχ² = 9.4)"
  - label: Companion light
    value: "nssvet K/K_dark = 1.047 (1.006–1.088): at most 7.2% of the G light (97.5%)"
images:
  figure: findings/followups/tyc-7113-457-1/assets/dr4-giant-mass-and-eclipse-clock/audit.webp
  figure_caption: "(a) Gaia G and post-2020 ASAS-SN g folded on the orbit, phase 0 when the giant is behind its companion. (b) albireo RVS velocities and the refitted orbit. (c) Predicted P/2 amplitude against giant mass. Red: observed. Grey: Roche-lobe overflow. Hatched: the eclipse clock's 1σ range. (d) The parent's TESS eclipse times with the fitted delay and two predictions."
  crosshair: false
plot:
  mode: phase
  x_label: "Phase of the 231-day orbit (0 = giant behind companion)"
  y_label: "TESS eclipse arrives late (s), linear trend removed"
  y_ref: 0
  series:
    - label: "TESS eclipse times (parent data.json)"
      color: "#374151"
      style: points
      points:
        - [0.0351, -110.3, 193.8]
        - [0.0450, -121.6, 86.1]
        - [0.0524, -57.6, 85.3]
        - [0.1034, -112.9, 62.5]
        - [0.1100, 47.3, 82.7]
        - [0.1610, 31.5, 64.2]
        - [0.2177, 25.1, 69.4]
        - [0.2321, -168.2, 67.9]
        - [0.2727, -115.5, 76.4]
        - [0.2879, 29.1, 67.0]
        - [0.3836, 83.6, 67.4]
        - [0.4437, 171.0, 65.1]
        - [0.8606, -30.8, 125.8]
        - [0.9174, -224.1, 125.3]
        - [0.9732, -45.0, 154.4]
        - [0.9856, -75.3, 89.1]
    - label: "fitted delay, 99 +/- 31 s"
      color: "#7c3aed"
      style: line
      points:
        - [0.000, -98.8]
        - [0.025, -97.4]
        - [0.050, -93.6]
        - [0.075, -87.4]
        - [0.100, -79.1]
        - [0.125, -68.7]
        - [0.150, -56.6]
        - [0.175, -43.0]
        - [0.200, -28.4]
        - [0.225, -13.0]
        - [0.250, 2.6]
        - [0.275, 18.3]
        - [0.300, 33.4]
        - [0.325, 47.7]
        - [0.350, 60.9]
        - [0.375, 72.5]
        - [0.400, 82.4]
        - [0.425, 90.2]
        - [0.450, 95.8]
        - [0.475, 99.1]
        - [0.500, 100.0]
        - [0.525, 98.5]
        - [0.550, 94.6]
        - [0.575, 88.5]
        - [0.600, 80.2]
        - [0.625, 70.0]
        - [0.650, 58.1]
        - [0.675, 44.8]
        - [0.700, 30.5]
        - [0.725, 15.4]
        - [0.750, -0.0]
        - [0.775, -15.5]
        - [0.800, -30.6]
        - [0.825, -44.9]
        - [0.850, -58.1]
        - [0.875, -69.9]
        - [0.900, -80.0]
        - [0.925, -88.1]
        - [0.950, -94.0]
        - [0.975, -97.6]
        - [1.000, -98.8]
    - label: "parent's masses 0.83 + 2.09 Msun (139 s)"
      color: "#6b7280"
      style: line
      points:
        - [0.000, -137.8]
        - [0.025, -135.9]
        - [0.050, -130.6]
        - [0.075, -122.0]
        - [0.100, -110.3]
        - [0.125, -95.9]
        - [0.150, -78.9]
        - [0.175, -60.0]
        - [0.200, -39.6]
        - [0.225, -18.2]
        - [0.250, 3.7]
        - [0.275, 25.5]
        - [0.300, 46.6]
        - [0.325, 66.6]
        - [0.350, 85.0]
        - [0.375, 101.2]
        - [0.400, 114.9]
        - [0.425, 125.9]
        - [0.450, 133.7]
        - [0.475, 138.3]
        - [0.500, 139.6]
        - [0.525, 137.5]
        - [0.550, 132.0]
        - [0.575, 123.5]
        - [0.600, 111.9]
        - [0.625, 97.7]
        - [0.650, 81.1]
        - [0.675, 62.6]
        - [0.700, 42.6]
        - [0.725, 21.5]
        - [0.750, -0.0]
        - [0.775, -21.6]
        - [0.800, -42.6]
        - [0.825, -62.6]
        - [0.850, -81.1]
        - [0.875, -97.6]
        - [0.900, -111.6]
        - [0.925, -123.0]
        - [0.950, -131.2]
        - [0.975, -136.2]
        - [1.000, -137.8]
    - label: "ellipsoidal masses 1.58 + 2.84 Msun (195 s)"
      color: "#2563eb"
      style: line
      points:
        - [0.000, -193.7]
        - [0.025, -191.0]
        - [0.050, -183.6]
        - [0.075, -171.5]
        - [0.100, -155.1]
        - [0.125, -134.7]
        - [0.150, -110.9]
        - [0.175, -84.4]
        - [0.200, -55.7]
        - [0.225, -25.6]
        - [0.250, 5.2]
        - [0.275, 35.8]
        - [0.300, 65.5]
        - [0.325, 93.6]
        - [0.350, 119.4]
        - [0.375, 142.2]
        - [0.400, 161.5]
        - [0.425, 176.9]
        - [0.450, 187.9]
        - [0.475, 194.4]
        - [0.500, 196.2]
        - [0.525, 193.2]
        - [0.550, 185.6]
        - [0.575, 173.5]
        - [0.600, 157.2]
        - [0.625, 137.2]
        - [0.650, 113.9]
        - [0.675, 87.9]
        - [0.700, 59.8]
        - [0.725, 30.2]
        - [0.750, -0.1]
        - [0.775, -30.4]
        - [0.800, -59.9]
        - [0.825, -88.0]
        - [0.850, -114.0]
        - [0.875, -137.1]
        - [0.900, -156.9]
        - [0.925, -172.8]
        - [0.950, -184.4]
        - [0.975, -191.4]
        - [1.000, -193.7]
reproduce:
  command: python3 findings/followups/tyc-7113-457-1/code/dr4-giant-mass-and-eclipse-clock/audit.py
  files:
    - path: findings/followups/tyc-7113-457-1/code/dr4-giant-mass-and-eclipse-clock/audit.py
      label: Offline audit printing every quoted number (numpy, scipy); --figure draws the diagnostic plot
    - path: findings/followups/tyc-7113-457-1/code/dr4-giant-mass-and-eclipse-clock/rebuild.py
      label: Rebuilds the tables from Gaia TAP and DataLink, albireo and the ASAS-SN SP3 file
    - path: findings/followups/tyc-7113-457-1/code/dr4-giant-mass-and-eclipse-clock/catalog.csv
      label: Gaia DR4 and DR3 archive values used, as published
    - path: findings/followups/tyc-7113-457-1/code/dr4-giant-mass-and-eclipse-clock/rv_epochs.csv
      label: Gaia DR4 epoch RVs and albireo velocities for the 33 RVS transits
    - path: findings/followups/tyc-7113-457-1/code/dr4-giant-mass-and-eclipse-clock/gaia_epoch_phot.csv
      label: Gaia DR4 epoch G, BP and RP fluxes
    - path: findings/followups/tyc-7113-457-1/code/dr4-giant-mass-and-eclipse-clock/asassn_nightly.csv
      label: ASAS-SN Sky Patrol V3 nightly medians per camera
    - path: findings/followups/tyc-7113-457-1/code/dr4-giant-mass-and-eclipse-clock/neighbours.csv
      label: Gaia DR4 sources within 20 arcsec
    - path: findings/followups/tyc-7113-457-1/code/dr4-giant-mass-and-eclipse-clock/nssvet_summary.csv
      label: nssvet catalogue, epoch-stage and period-table results
  data_inputs: "ESA Gaia DR4 TAP and DataLink (EPOCH_PHOTOMETRY, EPOCH_PARAMETERS_RVS_SINGLE, EPOCH_SPECTRUM_RVS, EPOCH_ASTROMETRY), Gaia DR3 TAP, ASAS-SN Sky Patrol V3 star 113562644 (release 85548276addd484b), the parent's data.json. Tools: albireo commit 02dd285 (BOSZ 2024 node 4000 K, log g 1.0, [M/H] −0.5); nssvet commit eca3a4a."
---

## Findings

**The orbit and the ellipsoidal light curve reproduce, but ESA's 0.83 M☉ giant cannot produce them.** With Gaia DR4's own stellar parameters the giant is about 1.6 M☉ and the companion about 2.8 M☉. That is heavier than the parent's 2.09 M☉ and DR4's 2.20 M☉. The TESS eclipse delay prefers a lighter system, at about 3σ. The parent's `verify.py` runs and prints its stated numbers. The checks below start from separate archive downloads.

### What reproduces

- **The orbit.** albireo measures the 33 Gaia RVS epoch spectra at K = 33.28 ± 0.10 km/s (rms 0.41 km/s). It gives 33.25 ± 0.12 km/s without the 9 transits that have deblended CCDs. The DR4 epoch velocities give 33.12 ± 0.10 km/s (χ² = 30.7 for 28 dof). I fitted with P fixed and γ, K, e, ω and the conjunction time free.
- **The conjunction is known to ± 0.23 d.** The giant is behind its companion at BJD 2458067.65 ± 0.23. The ± 9.7 d error on the DR4 periastron time is irrelevant at e = 0.01, so the phasing test is sharper than either page states.
- **The light minima fall on the conjunctions.** The Gaia G P/2 semi-amplitude is 3.12 ± 0.06%, and the P/2 term alone explains 96.2% of the variance (parent: 96%).
  - The minimum falls −0.52 ± 0.39 d from conjunction. That agrees with the parent's "within 0.3 d", but the data cannot support that precision.
  - ASAS-SN g after BJD 2459000 (930 nights) gives 3.61 ± 0.09% and −0.11 ± 0.45 d. That matches the prior-ellipsoidal-asassn follow-up (3.67%, −0.2 ± 0.4 d).
  - Fitting Gaia G (2014–2020) and ASAS-SN g (2018–2026) with one shape gives a photometric period of 230.97 ± 0.05 d. The orbital period is 230.97 ± 0.06 d.
- **The light curve looks ellipsoidal in detail.**
  - The amplitude falls from BP (3.58 ± 0.14%) to G to RP (2.85 ± 0.05%). The ratios BP/G = 1.146 ± 0.050 and RP/G = 0.913 ± 0.025 match the 1.145 and 0.901 predicted from limb and gravity darkening at 4050 K.
  - The cos 3φ term is negative in every band: G −0.19 ± 0.07%, RP −0.15 ± 0.05%, ASAS-SN g −0.40 ± 0.09%, V −0.59 ± 0.13%. [Morris & Naftilan (1993)](https://doi.org/10.1086/173488) predict −0.25% at the masses below. The sign makes the minimum deeper when the giant's gravity-darkened inner face points at us.
  - A synchronised giant of this radius would rotate at v sin i = 12.3 (11.4–13.2) km/s. DR4 gives vbroad = 14.1 ± 0.2 km/s, which includes macroturbulence.
- **Gaia's classifier misreads the star.** DR4 lists it as a long-period variable at 115.55 d, exactly P/2 (LPV probability 0.98, ellipsoidal 0.027). [Rowan et al. (2021)](https://doi.org/10.1093/mnras/stab2126) list unequal minima and fits at P versus 2P among the tests that separate ellipsoidals from such pulsators. Here the orbit itself decides.
- **The prior repository's date.** GitHub's API gives a creation time of 2026-12-09 17:41:54 UTC for github.com/AutoPasha/tyc7113-dark-companion. That supports the prior follow-up's date (`rebuild.py priority`).

### Correction 1: the giant is not 0.83 M☉

**DR4 revised the giant's parameters, and the masses on both earlier pages rest on the old ones.**

| | Gaia DR3 | Gaia DR4 |
|---|---|---|
| Teff | 4919 K (GSP-Phot) | 4089 K (GSP-Phot), 4007 K (GSP-Spec), 4140 K (ANN) |
| log g | 1.79 | 1.04 (GSP-Phot and GSP-Spec), 1.23 (ANN) |
| A_G | 1.68 | 0.874 |
| FLAME | R = 57.4 R☉, M = 5.61 M☉ | R = 68.0 R☉, M = 1.73 (1.65–1.85) M☉ at 2,637 pc |

At the orbit's bias-corrected distance of 2,345 pc, with BC_G from FLAME and Teff = 4050 ± 100 K, the giant has L = 925 (831–1032) L☉ and R = 61.8 (57.4–66.5) R☉.

**The amplitude then sets the masses.** I used the MN93 harmonics with the [Gomel et al. (2021)](https://doi.org/10.1093/mnras/staa3305) correction for stars near Roche-lobe filling. The model has q = M2/M1, R/a from Kepler's law and M2 from the mass function at i = 65.2°. I drew 20,000 samples of radius, inclination, K, limb darkening (u = 0.62–0.78) and gravity darkening (β = 0.06–0.10), and let the companion supply 0–4% of the G light.

- Result: M1 = 1.58 (1.30–1.91) M☉ and M2 = 2.84 (2.62–3.08) M☉. The giant fills 72% of its Roche lobe. The 95% ranges are M1 = 1.08–2.30 and M2 = 2.43–3.35 M☉.
- M1 is below nss_masses' upper bound of 0.906 M☉ in 0.2% of draws.
- At M1 = 0.826 M☉ the giant would fill 91% of its lobe and vary by 7.4 (5.7–9.7)%, not 3.12%. Below M1 = 0.62 M☉ it overflows. A low-mass, possibly stripped giant would vary more, not less.
- Spectroscopic log g gives an independent check: g R²/G = 1.53 M☉ for log g = 1.04, and 2.37 M☉ for the ANN value of 1.23. Each 0.1 dex changes these by a factor of 1.26.

**Consequences.**
- The parent's headline "2.09 (1.94–2.25) M☉ for a 0.83 M☉ giant" and DR4's 2.20 M☉ are too low. The companion sits at the top of the parent's own "2.1 to 3.0 M☉ if the giant is 0.8 to 2 M☉" range.
- The prior follow-up's 2.2–2.8 M☉ was built on the DR3 radius and temperature. With DR4 values the range is 2.62–3.08 M☉.

**Caveat.** This is an analytic model. A light-curve synthesis with i fixed at 65.2° would tighten these numbers. [El-Badry et al. (2022)](https://doi.org/10.1093/mnras/stac815) showed how dilution, filling and inclination trade off in ellipsoidal fits. Here the combined orbit fixes i and the photocentre limits the companion's light, which breaks most of that degeneracy.

### Correction 2: the eclipse clock is stronger, but smaller than these masses need

I refitted the parent's 16 eclipse times with a linear ephemeris plus the light-travel delay. The delay's shape is fixed by the RV orbit, and its amplitude is (M1/M2) × 351 s.

- **The delay is detected.** The fit gives 99 ± 31 s (M1/M2 = 0.28 ± 0.09, χ² = 16.2 for 13 dof). No delay is worse by Δχ² = 10.2, about 3.2σ. The parent reports 2.2σ.
- **It is smaller than the amplitude masses predict.** The parent's masses predict 139 s, which fits (Δχ² = 1.6). The ellipsoidal masses predict 195 s, which is disfavoured by Δχ² = 9.4.
- **On its own, the clock wants a giant that cannot exist.** Its 1σ range is M1 = 0.33–0.82 M☉, and a 62 R☉ giant below 0.62 M☉ would overflow its Roche lobe.
- **Combined.** If the eclipsing pair is the companion, the amplitude and the clock together give M1 = 1.21 (1.03–1.41) and M2 = 2.57 (2.41–2.75) M☉.
- **Possible explanations.** The timing errors of these shallow full-frame-image eclipses may be underestimated, the giant may lie at the low end of its range, or the pair may be unrelated. An unrelated pair would show no delay, which the data disfavour.

### Correction 3: the eclipse positions disagree with their error bars

The seven usable sector positions scatter far more than their ± 0.4–0.6″ errors allow: χ² = 162 for 6 dof about the mean. Sectors 7–88 give +2.90 ± 0.20″ toward the neighbour, and sectors 108–110 give −1.31 ± 0.28″.

The conclusion still holds. Within 20″ only two Gaia sources could produce a 0.28% dip: G = 14.02 at 13.1″ would need to be 7.4% deep, and G = 15.80 at 13.4″ 38% deep. Both groups of positions lie more than 10″ from them. Every other source would need dips deeper than 100%.

### What the companion can be

- **Light limit.** nssvet's joint fit of the epoch astrometry and RVs gives K/K_dark = 1.047 (1.006–1.088; 97.5% 1.127), so the companion supplies at most about 7% of the G light. The catalogue values alone give 1.030 (0.993–1.070).
- **A single main-sequence star.** Rough zero-age estimates (blackbody fluxes; evolved stars are brighter): 2.9 M☉ would give 6.4% of the G light and K/K_dark = 1.11, at the edge of what is allowed. 2.4 M☉ would give 3.7% and 1.055, which is allowed.
- **A pair of stars.** Two equal 1.45 M☉ stars would give 0.78% of the TESS light, enough for 0.28% eclipses. Two 1.2 M☉ stars would give 0.41%, and their deepest mutual eclipse (about 0.21%) falls short. So the eclipse depth favours the heavier masses, while the clock favours the lighter ones.
- **A single dark object of 2.6–3.1 M☉.** Nothing requires it.
- **What would settle it.** A blue or UV spectrum would show an A or late-B star. High-resolution spectra could find lines that move on the 1.08-day period.

### Tool note

nssvet's catalogue stage returns `untested`. Its epoch stage demotes the orbit to `doubtful` because an astrometry-only bootstrap (P = 230.02–230.95 d) misses the published ± 0.06 d period error. That error comes from the RVs, so the flag is a false alarm for this AstroSpectroSB1 solution. nssvet's own period table finds that the astrometry alone gives 230.44 ± 0.40 d, unique, with the next period (68.0 d) worse by 2ΔlnL = 155.

### Not done

- I did not re-measure the TESS data: the eclipse times and positions are the parent's.
- I could not run the BP/RP blue-excess test because DataLink returned errors for XP_SAMPLED.
- The literature was read from full-text summaries.
