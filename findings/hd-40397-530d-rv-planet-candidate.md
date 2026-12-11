---
id: hd-40397-530d-rv-planet-candidate
name: HD 40397 b (candidate)
batch_count: null
short_description: "Neptune-mass planet candidate on a 530-day orbit in the habitable zone of a Sun-like star 24 pc away"
claim: Public HARPS, Keck/HIRES and APF radial velocities of the G star HD 40397 (GJ 3376, 24.1 pc) show a 529 ± 2 d signal with K = 2.4 ± 0.25 m/s (M sin i ≈ 28 M⊕, a ≈ 1.27 au, mean insolation ≈ 0.55 of Earth's, inside the conservative habitable zone), found in a pre-registered blind search of 678 nearby stars and recovered with consistent amplitude and phase in each facility, each epoch and an independent reduction, with no activity counterpart.
claim_type: new discovery
status: candidate
kind: exoplanet-radial-velocity-candidate
moving: false
discoverer: "Sam Shapley (@samshapley)"
discovered_date: "2026-12-11"
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 180
  survey: dss2
  blink_surveys: []
  scale_label: '30" (~720 AU at 24 pc); HD 40397 B, 2.2" NE, is lost in the glare'
  figure: null
coords:
  ra_deg: 89.590098
  dec_deg: -4.651647
  epoch_mjd: 57388.0
identifiers:
  - HD 40397
  - GJ 3376
  - HIP 28267
  - TIC 39543054
  - Gaia DR3 3022685626580347392
  - WDS J05584-0439A
summary_rows:
  - label: period
    value: "529 d"
    dim: "± 2 d (nested sampling); 530.0 d ML; ~±3% systematic from injections"
  - label: RV semi-amplitude K
    value: "2.39 m/s"
    dim: "+0.26 / -0.23"
  - label: eccentricity
    value: "0.36"
    dim: "0.25 to 0.47 (circular fit: K 2.25 ± 0.21 m/s)"
  - label: minimum mass
    value: "28 M⊕"
    dim: "26 to 29 M⊕ for M* = 0.98 M☉"
  - label: habitable zone (Kopparapu 2014)
    value: "conservative 305–721 d; optimistic 214–781 d"
  - label: Bayes factor (1 planet vs none)
    value: "ln B = 53.8"
  - label: data
    value: "224 nights, 1998–2020"
    dim: "HARPS 57, Keck/HIRES 62, APF 105"
viewer_data:
  plot:
    mode: phase
    x_label: "phase (P = 530.0 d)"
    y_label: "RV minus offsets, trend and stellar companion (m/s)"
    series: [{"label": "APF", "points": [[0.8319, 4.32, 3.32], [0.86, 3.65, 3.38], [0.8696, 10.1, 3.43], [0.8923, 5.93, 4.24], [0.9111, 7.43, 3.37], [0.3547, -3.09, 3.53], [0.4018, -7.94, 3.64], [0.4453, -5.32, 3.53], [0.4697, 0.46, 3.16], [0.4699, 4.63, 3.21], [0.5508, 0.24, 3.82], [0.5901, 3.32, 4.54], [0.5919, 0.4, 3.35], [0.6071, -0.02, 3.53], [0.9812, -4.45, 3.78], [0.985, -3.54, 3.67], [0.9887, -2.78, 3.96], [0.9925, -1.65, 3.94], [0.9981, 1.01, 3.64], [0.002, 3.39, 4.01], [0.0056, 6.67, 3.8], [0.0095, -1.29, 3.75], [0.015, 1.09, 3.97], [0.0377, 2.08, 3.88], [0.0736, -2.59, 3.73], [0.0793, -2.0, 3.73], [0.0981, 1.71, 3.56], [0.1037, -6.28, 3.69], [0.1113, -6.1, 3.74], [0.1208, 5.33, 3.96], [0.1244, -2.56, 3.84], [0.1281, -5.72, 3.83], [0.1338, -0.67, 3.28], [0.1341, 5.29, 3.92], [0.1394, -2.91, 3.55], [0.147, 0.54, 4.4], [0.1473, 11.36, 5.2], [0.1526, 3.93, 3.2], [0.1545, 1.38, 3.66], [0.1658, 1.83, 3.3], [0.1696, -3.61, 4.02], [0.1733, -0.04, 4.11], [0.179, -1.32, 3.72], [0.1809, 0.71, 3.82], [0.2806, -1.61, 3.69], [0.2976, -4.49, 3.51], [0.3013, -1.03, 3.88], [0.3032, -8.54, 4.04], [0.3333, -4.79, 3.8], [0.3711, -4.4, 3.87], [0.3863, -3.04, 4.22], [0.407, -5.01, 4.67], [0.6924, -1.74, 3.75], [0.6962, 0.59, 4.25], [0.7075, -0.31, 3.82], [0.7113, -4.94, 3.64], [0.7187, 1.52, 4.05], [0.7206, 4.5, 4.22], [0.7225, 2.24, 3.83], [0.7696, -5.81, 3.34], [0.785, -2.31, 3.73], [0.8112, -3.17, 3.87], [0.8188, 0.11, 3.77], [0.8205, -0.2, 3.86], [0.8224, 1.19, 3.81], [0.8245, 4.22, 3.84], [0.828, 1.01, 3.73], [0.8318, -0.2, 3.73], [0.8508, 5.69, 3.53], [0.8715, -0.33, 4.13], [0.8997, 3.26, 3.98], [0.9109, 7.96, 4.21], [0.9146, 5.52, 3.82], [0.9693, 5.56, 3.98], [0.9748, 4.81, 3.51], [0.9994, 1.19, 4.32], [0.0465, 0.45, 3.96], [0.0503, -2.88, 4.03], [0.0785, 9.43, 4.19], [0.0955, 2.34, 4.07], [0.3697, -5.63, 3.97], [0.3773, -5.48, 3.87], [0.5505, -0.49, 3.85], [0.5581, 5.86, 4.32], [0.5602, -4.07, 4.0], [0.5618, 1.09, 3.97], [0.5901, 4.33, 3.78], [0.6013, 4.02, 4.01], [0.6089, 11.84, 4.87], [0.6314, 1.56, 3.94], [0.6673, 3.9, 3.71], [0.6767, 2.14, 4.08], [0.6785, 6.23, 4.19], [0.6843, -1.37, 3.91], [0.6955, 1.79, 3.82], [0.6973, -2.02, 3.99], [0.7709, 1.8, 4.26], [0.0809, -0.78, 3.9], [0.098, -6.22, 3.94], [0.0998, -5.61, 3.67], [0.1149, 2.04, 4.08], [0.1186, -2.33, 3.86], [0.2806, -0.93, 4.23], [0.3049, 4.08, 4.13], [0.3447, -4.12, 4.01]]}, {"label": "HARPS-post", "points": [[0.0525, 0.79, 0.75], [0.0657, 1.82, 1.05], [0.1863, 0.94, 1.14], [0.1937, 0.14, 1.41], [0.2936, -3.35, 0.76], [0.2992, -1.57, 0.72], [0.3031, -3.49, 0.91], [0.3125, -1.62, 0.9], [0.3914, -2.44, 0.78], [0.4009, -2.89, 0.75], [0.6903, 1.55, 0.72], [0.7111, 2.07, 0.84], [0.7129, 0.6, 0.78]]}, {"label": "HARPS-pre", "points": [[0.842, 1.15, 1.81], [0.9812, 1.38, 1.75], [0.0171, 2.45, 1.78], [0.0228, -1.63, 1.79], [0.0376, 1.33, 1.8], [0.2692, -1.01, 1.74], [0.696, 0.65, 1.61], [0.7092, -1.71, 1.61], [0.713, -4.78, 1.73], [0.9673, 2.73, 1.77], [0.3037, -1.03, 1.63], [0.3094, -3.88, 1.59], [0.3151, -3.21, 1.67], [0.3715, -5.88, 1.77], [0.3961, -0.88, 1.68], [0.4169, -1.76, 1.62], [0.4188, -1.02, 1.62], [0.5336, 1.23, 1.67], [0.5354, 0.32, 1.66], [0.5429, 0.74, 1.66], [0.6051, 1.12, 1.78], [0.6126, 0.42, 1.64], [0.6182, 1.14, 1.62], [0.0338, 0.07, 1.65], [0.0432, 2.22, 1.6], [0.2295, -0.94, 1.78], [0.9314, 0.56, 1.59], [0.9371, 1.78, 1.62], [0.9388, 1.45, 1.63], [0.9559, 1.69, 1.65], [0.9579, 4.97, 1.7], [0.9597, 2.48, 1.63], [0.9616, 3.55, 1.65], [0.9691, 1.33, 1.61], [0.9898, 2.79, 1.7], [0.9916, 1.61, 1.69], [0.0519, 0.96, 1.64], [0.0557, 2.18, 1.66], [0.0576, 1.16, 1.75], [0.4808, 0.8, 1.78], [0.5693, -1.18, 1.61], [0.5805, -2.89, 1.77], [0.588, -2.09, 1.65], [0.7142, 1.65, 1.66]]}, {"label": "HIRES-post", "points": [[0.5215, 3.36, 4.28], [0.7022, 2.14, 4.12], [0.2571, -0.99, 4.11], [0.2573, -1.04, 4.1], [0.2601, 0.51, 4.08], [0.2629, -2.13, 4.1], [0.2639, -3.12, 4.08], [0.3175, -1.82, 4.1], [0.4155, -0.92, 4.12], [0.8083, 2.87, 4.1], [0.0832, 2.65, 4.13], [0.4856, 3.74, 4.23], [0.5874, -0.51, 4.24], [0.7625, 2.18, 4.28], [0.7662, 0.55, 4.35], [0.1913, 0.87, 4.26], [0.2045, -2.0, 4.31], [0.3588, -2.18, 4.32], [0.3645, 0.76, 4.32], [0.3663, -1.31, 4.33], [0.929, -0.9, 4.28], [0.0495, 1.22, 4.32], [0.0776, 2.3, 4.2], [0.5496, 3.98, 4.24], [0.3119, -27.09, 4.4], [0.3288, 0.48, 4.28], [0.9249, -7.04, 4.39], [0.9268, 3.84, 4.28], [0.9363, -3.07, 4.3], [0.9382, 4.05, 4.64], [0.9401, 4.28, 4.27], [0.9778, 4.58, 4.25], [0.9796, 4.1, 4.25], [0.7153, 3.7, 4.3], [0.3286, -1.17, 4.28], [0.8397, 0.38, 4.32], [0.1069, -1.75, 4.42], [0.5075, -3.53, 4.47], [0.0642, -3.25, 4.28], [0.1132, -4.33, 4.33], [0.117, 1.39, 4.27], [0.2825, -2.26, 4.28], [0.3446, -4.38, 4.31], [0.8488, 4.41, 4.26], [0.8866, 2.58, 4.38], [0.0448, 2.76, 4.33], [0.4546, -1.26, 4.27], [0.564, 2.06, 4.37]]}, {"label": "HIRES-pre", "points": [[0.8724, 2.47, 1.57], [0.9157, -0.16, 1.5], [0.3069, -3.28, 1.37], [0.3144, -0.8, 1.37], [0.5008, -2.64, 1.63], [0.6063, 3.29, 1.65], [0.2179, 1.74, 1.75], [0.8445, 2.17, 1.5], [0.0702, 0.75, 1.66], [0.5082, -2.11, 1.56], [0.0784, 0.7, 1.65], [0.2932, -4.08, 1.66], [0.9269, 2.92, 2.43], [0.9288, 1.28, 1.78]]}, {"label": "binned (0.1 in phase)", "points": [[0.05, 0.97, 0.37], [0.15, 0.11, 0.6], [0.25, -2.06, 0.42], [0.35, -2.73, 0.35], [0.45, -1.93, 0.54], [0.55, -0.6, 0.52], [0.65, 1.51, 0.47], [0.75, 0.45, 0.45], [0.85, 2.37, 0.65], [0.95, 1.9, 0.39]]}, {"label": "Keplerian fit", "points": [[0.0, 1.42], [0.01, 1.31], [0.02, 1.19], [0.03, 1.07], [0.04, 0.94], [0.05, 0.81], [0.06, 0.68], [0.07, 0.54], [0.08, 0.41], [0.09, 0.27], [0.1, 0.12], [0.11, -0.02], [0.12, -0.16], [0.13, -0.3], [0.14, -0.44], [0.15, -0.57], [0.16, -0.71], [0.17, -0.84], [0.18, -0.97], [0.19, -1.1], [0.2, -1.22], [0.21, -1.33], [0.22, -1.45], [0.23, -1.55], [0.24, -1.65], [0.25, -1.74], [0.26, -1.83], [0.27, -1.91], [0.28, -1.98], [0.29, -2.04], [0.3, -2.1], [0.31, -2.14], [0.32, -2.18], [0.33, -2.21], [0.34, -2.23], [0.35, -2.24], [0.36, -2.25], [0.37, -2.24], [0.38, -2.23], [0.39, -2.2], [0.4, -2.17], [0.41, -2.13], [0.42, -2.08], [0.43, -2.03], [0.44, -1.96], [0.45, -1.89], [0.46, -1.81], [0.47, -1.72], [0.48, -1.63], [0.49, -1.53], [0.5, -1.42], [0.51, -1.31], [0.52, -1.19], [0.53, -1.07], [0.54, -0.94], [0.55, -0.81], [0.56, -0.68], [0.57, -0.54], [0.58, -0.41], [0.59, -0.27], [0.6, -0.12], [0.61, 0.02], [0.62, 0.16], [0.63, 0.3], [0.64, 0.44], [0.65, 0.57], [0.66, 0.71], [0.67, 0.84], [0.68, 0.97], [0.69, 1.1], [0.7, 1.22], [0.71, 1.33], [0.72, 1.45], [0.73, 1.55], [0.74, 1.65], [0.75, 1.74], [0.76, 1.83], [0.77, 1.91], [0.78, 1.98], [0.79, 2.04], [0.8, 2.1], [0.81, 2.14], [0.82, 2.18], [0.83, 2.21], [0.84, 2.23], [0.85, 2.24], [0.86, 2.25], [0.87, 2.24], [0.88, 2.23], [0.89, 2.2], [0.9, 2.17], [0.91, 2.13], [0.92, 2.08], [0.93, 2.03], [0.94, 1.96], [0.95, 1.89], [0.96, 1.81], [0.97, 1.72], [0.98, 1.63], [0.99, 1.53], [1.0, 1.42]]}]
reproduce:
  command: sh findings/code/hd-40397-530d-rv-planet-candidate/run.sh
  files:
    - path: findings/code/hd-40397-530d-rv-planet-candidate/run.sh
      label: Every number in this finding, from the nightly RVs (about 10 minutes, one core); comments give the full pipeline from public catalogues
    - path: findings/code/hd-40397-530d-rv-planet-candidate/hd40397_rv_nightly.csv
      label: Nightly-binned public RVs and activity indicators of HD 40397 used here (HARPS RVBank v2 SERVAL, Keck HIRES Teklu et al. 2025, APF CLS)
    - path: findings/code/hd-40397-530d-rv-planet-candidate/PREREG.md
      label: Pre-registered search, thresholds and vetting rules (written before any search), with logged deviations
    - path: findings/code/hd-40397-530d-rv-planet-candidate/hzp/search.py
      label: Blind iterative periodogram search with Baluev false-alarm probabilities
    - path: findings/code/hd-40397-530d-rv-planet-candidate/hzp/vet.py
      label: Activity-indicator, Gaussian-process, alias and split checks
    - path: findings/code/hd-40397-530d-rv-planet-candidate/hzp/robust.py
      label: Epoch and instrument splits, window function, long-period activity, injection-recovery and noise nulls
    - path: findings/code/hd-40397-530d-rv-planet-candidate/hzp/dossier.py
      label: Phase-folded figure and dynesty nested sampling
    - path: findings/code/hd-40397-530d-rv-planet-candidate/hzp/altcheck.py
      label: Blind re-search of an independent reduction (HARPS DRS CCF, CLS HIRES)
    - path: findings/code/hd-40397-530d-rv-planet-candidate/results/search.json
      label: Result of the blind search
    - path: findings/code/hd-40397-530d-rv-planet-candidate/results/vet.json
      label: Result of the pre-registered vetting
    - path: findings/code/hd-40397-530d-rv-planet-candidate/results/nested_sampling.json
      label: Result of nested sampling
    - path: findings/code/hd-40397-530d-rv-planet-candidate/results/robustness.json
      label: Result of the robustness checks
    - path: findings/code/hd-40397-530d-rv-planet-candidate/results/independent_reduction.json
      label: Result of the independent-reduction re-search
  data_inputs: "VizieR J/A+A/683/A125 (HARPS RVBank v2), J/A+A/702/A68 (Teklu et al. 2025 HIRES), J/ApJS/255/8 (California Legacy Survey); Gaia DR3/DR4 via the ESA archive"
credit:
  observed_by: "ESO HARPS programmes 072.C-0488 (PI M. Mayor), 183.C-0972, 192.C-0852 and 196.C-1006 (PI S. Udry); Keck/HIRES and APF observations of the California Planet Search"
  measured_by: "HARPS SERVAL RVs and indicators from RVBank v2 (Perdelwitz et al. 2024, building on Trifonov et al. 2020); HIRES RVs from Teklu et al. 2025 (after Butler et al. 2017 and Tal-Or et al. 2019); APF and HIRES from the California Legacy Survey (Rosenthal et al. 2021)"
  found_by: "Sam Shapley (@samshapley), with Claude"
data:
  survey: "HARPS (ESO 3.6 m), Keck/HIRES, APF"
  release: "RVBank v2 (2024), Teklu et al. 2025, CLS (2021), Gaia DR3 and DR4"
  usage_rules: "Public archive data; please cite the reductions above"
known_check:
  date: "2026-12-11"
  sources:
    - NASA Exoplanet Archive (ps table) — no planet for HD 40397
    - arXiv full-text search "HD 40397" — no planet reported
    - California Legacy Survey (Rosenthal et al. 2021) — star in the sample (218 RVs); no planet and no flagged signal
    - Butler et al. 2017 signal list — none
    - Gaia DR4 — HD 40397 A is candidate Gaia-ASOI-03526 (P 1623 d, OrbitalPoorlyConstrained), a different signal that these RVs exclude
    - Skydex findings (11 Dec 2026) — none
    - exoplanet.eu — not checked (its TAP service did not respond)
  result: "No planet or candidate near 530 d reported"
reported_to: "not yet"
---

## Evidence

The signal was found blind. A pre-registered search (`PREREG.md`) of 678 stars within 30 pc found it as the second
signal of HD 40397, after the stellar companion's trend. The search is an iterative likelihood-ratio periodogram with
Baluev false-alarm probabilities and a FAP < 10⁻³ threshold. On Gaussian-noise copies of all 678 stars, that
threshold gives 1 false signal in 665 stars, none of them near a habitable zone.

Pre-registered vetting (all passed):

- **Activity indicators.** There is no peak and no correlation at P or its aliases in any of them: FWHM, BIS, CRX,
  dLW, Hα, R′HK, S or H.
- **Gaussian process.** With a quasi-periodic GP (celerite2 RotationTerm) for activity, the planet is still preferred
  by Δln L = 24.6. K is unchanged (2.16 m/s).
- **Aliases.** The yearly aliases at 216 d and 1175 d fit worse by Δln L = 30.1 and 21.6.
- **Splits.** First and second halves give K = 2.10 ± 0.29 and 2.67 ± 0.33 m/s. Δχ² grows with the number of nights.

Each facility alone, at fixed P with free offsets and a quadratic trend:

| data | nights | K (m/s) | phase |
|---|---|---|---|
| HARPS only | 57 | 2.38 ± 0.28 | 158° ± 7° |
| Keck/HIRES + APF only | 167 | 2.37 ± 0.36 | 176° ± 9° |
| APF only | 105 | 2.51 ± 0.57 | 173° ± 13° |
| HIRES (2004 CCD onward) only | 48 | 3.02 ± 0.88 | 182° ± 17° |
| HIRES (before 2004) only | 14 | 2.32 ± 0.58 | 165° ± 14° |

The two facilities' amplitudes agree to 0.03 m/s and their phases to 1.6σ. In a blind search of each facility's data
alone, the highest peak is at 526 d (Keck + APF, FAP 2 × 10⁻³) and at 559 d (HARPS, FAP 0.13).

**Instrument changes.** HARPS before and after its May 2015 fibre upgrade, treated as separate instruments with free
offsets:

| HARPS epoch | K (m/s) | phase |
|---|---|---|
| before May 2015 | 2.11 ± 0.29 | 160° |
| after May 2015 | 2.59 ± 0.33 | 157° |

- **HIRES 2004 CCD upgrade.** Before and after it, K = 2.28 ± 0.57 and 2.45 ± 0.23 m/s.
- **Leaving out any one instrument.** K stays between 2.14 and 2.50 m/s.
- **Forcing one offset for HARPS before and after the fibre upgrade.** The fit moves to a different, inconsistent
  phase (32°). So a mishandled offset would push the signal away; it does not create it.

**Independent reduction.** A blind re-search of a different reduction of the same photons finds 528 d with K =
2.06 m/s. That reduction uses HARPS DRS cross-correlation RVs in place of SERVAL, and the California Legacy Survey's
HIRES RVs in place of Teklu et al.

**Second statistical method.** In dynesty nested sampling, with log P free over 265–1060 d, the planet model beats no
planet by ln B = 53.8.

**Spectral window.** At 530 d the window power is 0.02. Its strongest peaks are the baseline (~11,700 d, side lobes at
507 and 555 d) and one year (aliases at 215 and 1136 d). No window feature sits at 530 d.

**Injection-recovery.** We removed the candidate from the data, then injected 150 circular signals at 500–550 d with
K = 2–3 m/s. The full blind search recovered all of them: 140 within 2 % in period and the other 10 within 4 %.
Fifty Gaussian-noise copies of the data without the candidate gave no signal at 400–700 d.

**The companion.** HD 40397 B is 2.2″ from A at the Gaia DR4 epoch.

- **Bound, as far as the data show.** Gaia DR4 lists it at G = 10.85 with Teff ≈ 3760 K (an M0 dwarf). Its
  parallax (41.15 ± 0.11 mas) matches A's (41.47 ± 0.02 mas), and its RV is 146.27 ± 0.40 km/s against A's
  143.41 km/s. The relative tangential velocity is 4.7 km/s (B's proper motion is less certain, since its RUWE is 4.0) and the RV difference 2.9 km/s. A bound orbit at a
  projected 53 au would have an escape speed of about 7 km/s, so the motions are consistent with B being bound.
- **Acceleration.** A's 23-year RV trend (about −10 m/s/yr) is consistent with acceleration by B.
- **Contamination is ruled out.** B contributes about 2.5 % of the system's light in G.
  - **How much leaks in.** At 2.2″ from a 1″ HARPS fibre, only a small fraction of B's light enters: below 10⁻⁴ in
    typical seeing and about 10⁻³ in 2″ seeing.
  - **Too little, and the wrong kind.** Combined with the 2.9 km/s velocity offset, that leakage would add at most
    about 1 m/s of scatter. That scatter would follow the seeing, not a 530 d period.
  - **B is not itself a variable-velocity binary.** Its Gaia DR4 RV is constant over 7 transits (renormalised
    goodness of fit 0.66). It has no non-single-star solution in DR4.
  - **No sign in the data.** Contamination would distort the line profiles, but BIS and FWHM show nothing at 530 d.
  - **Instrument geometry.** K and phase agree between HARPS fibres and HIRES/APF slits, whose apertures sample B
    differently.

**Gaia DR4 orbit.** Gaia DR4 lists HD 40397 A as exoplanet candidate Gaia-ASOI-03526: P = 1623 ± 340 d,
e = 0.70 ± 0.46, a0 = 0.28 mas (about 2.6 MJ), solution type OrbitalPoorlyConstrained.

- That orbit predicts K ≈ 64 m/s. The RVs allow at most K = 1.3 ± 0.3 m/s at 1623 d, for any phase.
- So the RVs exclude the Gaia orbit. It is most likely an artefact of B's light in Gaia's scans; B's own RUWE is 4.0.
- It is not the 530 d planet. That planet's astrometric signature is only about 4.5 µas.

## Measured

- Data: 224 nightly-binned RVs, BJD 2450839–2459156:
  - HARPS: 44 nights before and 13 after May 2015;
  - Keck/HIRES: 14 nights before and 48 after Aug 2004;
  - APF: 105 nights.
- Fitted jitters (m/s): APF 2.8, HIRES-post 4.0, HARPS-pre 1.5, HARPS-post 0.5, HIRES-pre 0.7.
- Maximum-likelihood fit: P = 530.0 d, K = 2.25 m/s (circular, ±0.21).
- Nested sampling: P = 529.3 (+2.1 / −1.8) d, K = 2.39 (+0.26 / −0.23) m/s, e = 0.36 (+0.11 / −0.12).
- Long-term term: the companion's orbit is modelled as one long-period Keplerian, which over this baseline amounts to
  a curved trend of about −240 m/s over 23 years.

## Inferred

- **Host.** M* = 0.98 M☉ and L = 0.83 L☉ (TIC v8.2), Teff ≈ 5540 K, so a Sun-like G star.
- **Mass.** M sin i ≈ 28 M⊕ (26–29). With a random orientation the median true mass is about 32 M⊕, so this is
  most likely a Neptune- or sub-Saturn-like planet, not a rocky one.
- **Orbit and insolation.** a ≈ 1.27 au. Insolation ranges from 0.28 to 1.27 of Earth's (periastron 0.81 au,
  apastron 1.73 au); orbit-averaged it is about 0.55.
- **Habitable zone.** The orbit lies inside the conservative HZ of Kopparapu et al. 2014 (305–721 d for this star).
  Any habitability would be for moons, not the planet itself.

## Confidence

**Computed:**

- the FAP (far below 10⁻³);
- the Bayes factor (ln B = 53.8);
- injection recovery (100 % detected, 93 % within 2 %);
- the null rates: 1 false signal in 665 for the whole survey, and 0 in 50 at 400–700 d for this star.

**Judgment.** We rate it a strong candidate, not a confirmed planet. Three things argue for it:

- two independent facilities agree in amplitude and phase;
- two reductions agree;
- no activity indicator responds.

The main remaining risks:

- a long magnetic cycle whose RV effect does not show in the available indicators (no APF indicators were public in
  our inputs);
- a systematic shared by Keck/APF and HARPS at the same period, which we consider unlikely.

**Known-answer test.** Our search did not pass its own pre-registered bar overall: it recovered 190 of 234 known
planets within 2 % in period, against a 90 % bar. It recovers 91 % below 300 d. Between 300 and 1000 d it recovers
68 %, and the misses there are mostly long-period periods a few percent off, not missed detections. That affects the
period's systematic error (about ±3–5 %), not whether the signal is real.

## Left out

- **Pre-registered cleaning.** Points with errors above 3× the instrument median were removed, and points beyond
  5σ (MAD) clipped, before nightly binning. The code reproduces the counts.
- **Not used.** No CARMENES, ESPRESSO or NEID data of this star were in our public inputs.
- **Post-hoc checks.** The nested sampling and the robustness checks (epoch splits, window function, injections)
  were added after the pre-registration. They are reported here as diagnostics.

## Open questions

- New precise RVs (HARPS, ESPRESSO, NEID, KPF) near the predicted extrema would confirm or refute the signal.
- The HARPS large programmes that observed this star (PI Udry) may hold more spectra than are public. We would
  welcome their view.
- Better eccentricity and stellar-activity cycle constraints, and a joint fit with HD 40397 B's orbit, are needed.
- At about 4.5 µas, Gaia cannot detect the planet astrometrically. A Gaia DR5 epoch analysis of A's orbit around B would
  refine the trend model.

## Reproduce

`sh findings/code/hd-40397-530d-rv-planet-candidate/run.sh` (Python 3.11+ with numpy, scipy, pandas, astropy,
celerite2, dynesty and matplotlib). It rebuilds the search, vetting, nested-sampling and robustness numbers from the
attached nightly RVs; we rebuilt them from a clean copy on 11 Dec 2026. The comments in `run.sh` give the full
pipeline from the public VizieR catalogues.

## Corrections

None yet.

Thanks to the HARPS team (Mayor, Udry and collaborators), the California Planet Search, and the authors of RVBank v2,
Teklu et al. 2025 and the California Legacy Survey, whose public data made this possible.
