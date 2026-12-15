---
id: gaia-dr4-948585824160038912-ellipsoidal-dark-companion
name: TIC 9961832
short_description: "A stretched F-type star in an 8.2-day orbit around something at least 3 times the Sun's mass that gives off no light"
subtitle: "Gaia DR4 SB1 orbit (K = 116 km/s, f(M) = 1.31 Msun) · 4.9% ellipsoidal variation locked to the Gaia conjunctions in TESS sectors 20, 47 and 60 · no eclipses"
claim: "Gaia DR4 948585824160038912 (TIC 9961832, G = 11.97, about 1.6 kpc) is a single-lined spectroscopic binary with P = 8.2028 d and K = 115.7 ± 5.7 km/s, giving a mass function of 1.31 Msun. For the visible 6854 K, logg 3.37 star (estimated 1.65 Msun) the companion must be at least 3.08 Msun, about twice the visible star, yet Gaia sees only one set of lines. TESS shows a 49 ppt ellipsoidal signal whose minima fall at the two conjunctions predicted by the Gaia orbit, consistently in three sectors from 2020 to 2023, with no eclipses. This makes it a candidate dark (compact-object) companion; a stripped-star impostor with a hidden luminous companion is the main alternative."
claim_type: new discovery
status: candidate
kind: dark-companion-candidate
moving: false
discoverer: "Jeremy (@jeremyphilemon)"
discovered_date: "2026-12-15"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 111.172933
  dec_deg: 40.670331
  epoch_mjd: null
identifiers:
- Gaia DR4 948585824160038912
- Gaia DR3 948585824160038912
- TIC 9961832
summary_rows:
- label: orbit
  value: "P = 8.2028 d"
  dim: "±0.0006 d, e = 0.08 ± 0.05"
- label: RV semi-amplitude
  value: "115.7 km/s"
  dim: "±5.7, 20 Gaia RVS epochs"
- label: mass function
  value: "1.31 Msun"
- label: minimum companion mass
  value: "≥ 3.08 Msun"
  dim: "for a 1.65 Msun visible star, edge-on"
- label: ellipsoidal amplitude
  value: "48.6 ppt (cos 2φ)"
  dim: "sector scatter 1.4 ppt"
- label: eclipses
  value: none detected
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase from the Gaia DR4 orbit (0 and 0.5 = conjunctions)"
    y_label: "TESS brightness change (ppt)"
    invert_y: false
    series:
    - label: "TESS QLP SAP flux, sectors 20, 47, 60 (0.01-phase medians)"
      points: [[0.005, -50.33, 0.61], [0.015, -47.15, 0.62], [0.025, -43.94, 0.59], [0.035, -39.94, 0.56], [0.045, -37.16, 0.6], [0.055, -30.29, 0.64], [0.065, -24.25, 0.56], [0.075, -18.57, 0.56], [0.085, -12.63, 0.63], [0.095, -5.28, 0.63], [0.105, 0.79, 0.56], [0.115, 7.55, 0.62], [0.125, 14.82, 0.65], [0.135, 22.47, 0.69], [0.145, 26.6, 0.56], [0.155, 30.75, 0.56], [0.165, 35.19, 0.5], [0.175, 37.64, 0.5], [0.185, 41.26, 0.56], [0.195, 43.25, 0.59], [0.205, 45.26, 0.58], [0.215, 45.14, 0.67], [0.225, 44.37, 0.68], [0.235, 42.86, 0.69], [0.245, 40.25, 0.73], [0.255, 38.69, 0.73], [0.265, 35.31, 0.78], [0.275, 31.89, 0.83], [0.285, 26.02, 0.8], [0.295, 20.02, 0.96], [0.305, 14.61, 0.91], [0.315, 9.31, 0.93], [0.325, 2.71, 1.01], [0.335, -3.26, 0.97], [0.345, -9.1, 0.98], [0.355, -16.08, 1.03], [0.365, -20.63, 0.98], [0.375, -26.71, 1.04], [0.385, -34.26, 1.06], [0.395, -37.56, 1.02], [0.405, -41.62, 1.01], [0.415, -42.95, 1.08], [0.425, -44.5, 1.12], [0.435, -46.32, 1.06], [0.445, -48.9, 0.94], [0.455, -51.39, 0.9], [0.465, -52.77, 0.87], [0.475, -50.26, 0.8], [0.485, -49.8, 0.74], [0.495, -50.04, 0.66], [0.505, -48.82, 0.4], [0.515, -46.61, 0.42], [0.525, -44.03, 0.42], [0.535, -40.81, 0.47], [0.545, -36.63, 0.35], [0.555, -32.16, 0.38], [0.565, -26.89, 0.4], [0.575, -22.04, 0.44], [0.585, -16.46, 0.4], [0.595, -10.03, 0.41], [0.605, -2.72, 0.41], [0.615, 3.19, 0.39], [0.625, 9.01, 0.41], [0.635, 14.28, 0.46], [0.645, 20.04, 0.52], [0.655, 25.66, 0.56], [0.665, 30.1, 0.53], [0.675, 34.88, 0.39], [0.685, 38.38, 0.41], [0.695, 42.48, 0.39], [0.705, 44.6, 0.39], [0.715, 46.23, 0.4], [0.725, 48.05, 0.41], [0.735, 47.62, 0.45], [0.745, 46.19, 0.48], [0.755, 45.05, 0.49], [0.765, 42.66, 0.55], [0.775, 39.18, 0.56], [0.785, 37.16, 0.69], [0.795, 30.61, 0.7], [0.805, 24.93, 0.8], [0.815, 19.4, 0.8], [0.825, 14.12, 0.83], [0.835, 7.96, 0.8], [0.845, 3.76, 0.86], [0.855, -2.66, 0.87], [0.865, -9.49, 0.86], [0.875, -16.36, 0.81], [0.885, -24.29, 0.88], [0.895, -27.68, 0.84], [0.905, -34.54, 0.81], [0.915, -38.55, 0.8], [0.925, -43.11, 0.81], [0.935, -45.35, 0.79], [0.945, -49.41, 0.76], [0.955, -52.17, 0.78], [0.965, -53.38, 0.69], [0.975, -53.35, 0.62], [0.985, -53.04, 0.64], [0.995, -52.61, 0.61]]
reproduce:
  command: "python3 findings/code/gaia-dr4-948585824160038912-ellipsoidal-dark-companion/analyze.py 948585824160038912 9961832"
  files:
  - path: findings/code/gaia-dr4-948585824160038912-ellipsoidal-dark-companion/analyze.py
    label: Gaia DR4 orbit query, mass limits, TESS ellipsoidal and beaming fit per sector against the Gaia conjunction phase
  - path: findings/code/gaia-dr4-948585824160038912-ellipsoidal-dark-companion/results_9961832.json
    label: Output for this star (orbit, masses, per-sector fit, folded curve)
  - path: findings/code/gaia-dr4-948585824160038912-ellipsoidal-dark-companion/results_245342563.json
    label: Same script on Gaia BH4 (control), recovering its known ellipsoidal signal
  repo: null
  data_inputs: "Gaia DR4 gaiadr4.nss_two_body_orbit and gaia_source (ESA Gaia archive TAP); MAST TESS QLP light curves for TIC 9961832, sectors 20, 47, 60"
credit:
  observed_by: "ESA Gaia (DR4); NASA TESS, QLP light curves (Huang et al., MIT)"
  measured_by: "Jeremy (@jeremyphilemon)"
  found_by: "Jeremy (@jeremyphilemon)"
data:
  survey: "Gaia, TESS"
  release: "Gaia DR4 non-single-star orbits; TESS QLP HLSP sectors 20, 47, 60"
  usage_rules: "Public data, no restrictions"
known_check:
  date: "2026-12-15"
  sources:
  - "Gaia DR4 bh_two_body_orbit (126 black-hole candidates)"
  - "Gaia DR3 vari_compact_companion (Gomel et al. 2023)"
  - "AAVSO VSX, 1 arcmin cone"
  - "Skydex findings (source id, TIC)"
  - "Web search for the Gaia and TIC identifiers"
  result: "Not listed in any. Gaia DR3 already had an SB1 orbit (P 8.2019 d, K 120 km/s) and Gaia classifies the star's photometry as ELL, but we found no paper or catalogue that treats the companion as dark. SIMBAD could not be reached at check time."
reported_to: "not yet"
---

## Evidence
- **Search.** All Gaia DR4 single-lined orbits with P < 10 d and f(M) > 0.2 Msun (2,688) were cut to those whose minimum companion mass exceeds the visible star's mass, with parallax > 5σ, no double-lined fraction, Teff 3,500–7,000 K, ≥ 20 RVS epochs, e < 0.15 and a star big enough relative to its orbit for an ellipsoidal signal (R/a > 0.08). 40 survived. Their TESS light curves were then checked for an ellipsoidal signal in phase with the Gaia orbit; this star is one of the few that passed.
- **Control.** The same code, run blind, recovers Gaia BH4 (TIC 245342563, a known black-hole binary): ellipsoidal amplitude 5.0 ± 0.9 ppt with minima at the conjunctions in all 8 sectors, and a Doppler-beaming term of the expected sign in most sectors. This control fixes the Gaia DR4 phase convention (t_periastron counted from J2017.5).
- **This star.** The TESS light curve has a large double wave at half the Gaia period. Fitting cos 2φ against the Gaia conjunction phase gives a positive amplitude (faintest at conjunction, as ellipsoidal variation requires) of the same size in all three sectors, years apart:

| Sector | Product | cos 2φ (ppt) | sin 2φ (ppt) | beaming term (ppt) | residual rms (ppt) |
|---|---|---|---|---|---|
| 20 | QLP | +50.6 | -8.2 | +2.5 | 3.9 |
| 47 | QLP | +47.8 | -13.0 | -3.4 | 4.7 |
| 60 | QLP | +47.3 | -17.3 | -2.4 | 3.7 |

  The sin 2φ term corresponds to an offset of about 0.02 in phase (0.17 d), within the Gaia t_periastron uncertainty (±0.49 d).
- **No eclipses** in the residuals at either conjunction.
- **No second set of lines.** Gaia DR4 RVS fraction_double_lined = 0 and rv_assumed_sb2 = false over 20 epochs.
- **The signal is on the target.** A 15×15-pixel TESScut timelapse (sector 60) shows the variability concentrated on the target's own pixels after removing pointing jitter. TIC neighbours within 42″ add only about 3% to the target's flux.

## Measured
- Gaia DR4 NSS (SB1): P = 8.202822 ± 0.000616 d, e = 0.078 ± 0.049, K = 115.73 ± 5.71 km/s, γ = 13.2 km/s, significance 20.3, gof 0.23, flags 268435456.
- Gaia DR4 source: G = 11.973, BP−RP = 0.483, parallax 0.5975 ± 0.0097 mas, RUWE 1.10, GSP-Phot Teff 6854 K, logg 3.37. RVS line broadening vbroad = 71 ± 16 km/s.
- TESS: ellipsoidal semi-amplitude 48.6 ± 1.4 ppt (scatter between sectors).

## Inferred
- Mass function f(M) = 1.306 Msun.
- Visible star: absolute G ≈ 0.86, radius ≈ 4.4 Rsun from luminosity and Teff, mass ≈ 1.65 Msun from logg and radius (uncertain by roughly ±50%).
- Minimum companion mass (edge-on): 3.08 Msun. A main-sequence star that heavy (late B, absolute G ≈ 0) would outshine the visible star and should show a second set of lines; none is seen.
- The ellipsoidal amplitude is about 6× what the luminosity radius predicts edge-on (8.1 ppt). Matching it needs R/a ≈ 0.28: a star of roughly 8 Rsun that nearly fills its Roche lobe. The high vbroad (71 km/s, against 27 km/s for synchronous rotation at 4.4 Rsun) points the same way.

## Confidence
A candidate, not a confirmation. That the orbit and the ellipsoidal signal belong to the same star, and that the unseen companion is at least about twice the visible star's mass, is computed and solid. Whether the companion is a compact object is a judgment. The best-known false positives (LB-1, NGC 1850 BH1, the "Unicorn" and the "Giraffe") were stripped or bloated stars, nearly filling their Roche lobes, whose true mass was far lower than it looked and whose companion was a luminous but hard-to-see star. This system shares that Roche-filling geometry, so that is the main alternative. The orbit solution also carries a nonzero Gaia NSS quality flag (268435456).

## Left out
QLP KSPSAP (detrended) flux was not used because its spline removes multi-day variability; SAP flux was used, with a linear trend per sector. Cadences with nonzero QUALITY flags were dropped.

## Open questions
- Spectra at several phases: is there a second, broad-lined or hotter star? What are the visible star's true logg and Teff (a stripped star would show low mass and unusual abundances)?
- UV photometry (GALEX, Swift) to look for a hot companion.
- X-ray or radio emission.
- Gaia DR4 epoch RVs and astrometry to refine the orbit and inclination.

## Reproduce
`python3 findings/code/gaia-dr4-948585824160038912-ellipsoidal-dark-companion/analyze.py 948585824160038912 9961832` queries the Gaia DR4 archive, downloads the public TESS light curves from MAST and rewrites `results_9961832.json`. Running it with `6081751760764752640 245342563` reproduces the Gaia BH4 control.

## Corrections
None yet.
