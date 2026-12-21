---
id: tyche-2026-ps1-des-gaia-dr4-mw-satellites-null
name: "Dual-Hemisphere PS1 North + DES DR2 South x Gaia DR4 Milky Way Satellite Calibrated Null (63.1 deg²)"
short_description: "PS1 North (48.1 deg²) + DES South (15.0 deg²) x Gaia DR4 MW satellite null: 5/5 controls, 480 inj Σ_95<0.0475 deg⁻²"
claim: "A zero-overlap dual-hemisphere matched-filter Milky Way satellite search combining 64 Northern Halo Pan-STARRS1 DR1 tiles (48.07 deg² effective area at Dec = +34 to +66 deg, |b| = 30-70 deg, r <= 22.5, 271,785 clean PSF stars; completely outside DECam/LS-DR10 South) and 20 mid-latitude Southern Halo DES DR2 tiles (15.02 deg² at 25 < |b| < 53 deg, dereddened r <= 23.8, 162,291 clean ClCoad <= 1 stars; strictly disjoint from prior |b| > 54 deg LS-DR10.1 sweeps and Roman EDFS) paired with live ESA Gaia DR4 proper motions (G <= 20.8) and native Legacy Survey DR10/DR9 grz cutouts blindly recovers 5/5 (100%) embedded ultra-faint Milky Way satellite controls down to M_V = -0.8 and d = 160 kpc in both optical matched filter (Z_MF = 12.19-32.43) and live Gaia DR4 PM coherence (TS_pm = 15.7-58.2, 7-24 PM members). Across all 63.09 deg² (434,076 stars) after masking 9,246 cataloged systems, 0/12 top novel overdensities survive multi-facility vetting (6/6 top novel dossiers unanimously classified REJECT_IMPOSTOR_OR_NULL by independent referee triage): the sole marginal super-null DES peak (RA = 69.1965, Dec = -38.1292, Z_MF = 7.99 vs 7.49 non-control null) is refuted as a foreground thick-disk/Poisson fluctuation (Gaia DR4 median parallax = +0.297 mas, pm = (+7.22, -0.33) mas/yr, N_pm = 3, sparse featureless LS-DR10 cutout), while remaining peaks fall below the 3x color-shuffled null ceilings or trigger bright-star diffraction halos, extended galaxy-cluster excess, or off-isochrone depth steps. Evaluating 480 real-sky synthetic 12 Gyr [Fe/H] = -2.0 Plummer UFD injections (r_h = 30 pc) establishes 95% CL surface-density upper limits of Sigma_95 < 0.0475 deg^-2 (100% completeness across 63.09 deg²) for M_V <= -4.5 out to 120 kpc and M_V <= -3.5 out to 50 kpc, and Sigma_95 < 0.1994 deg^-2 in DES South down to M_V = -1.5 out to 80 kpc."
claim_type: null-result
status: candidate
kind: milky-way-satellite-calibrated-null
uat:
  - "Dwarf galaxies"
  - "Milky Way dark matter halo"
  - "Star clusters"
  - "Local Group"
  - "Proper motions"
moving: false
hunt: milky-way-satellites

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-21"

viewer: figure

images:
  figure: "findings/assets/tyche-2026-ps1-des-gaia-dr4-mw-satellites-null/figure.webp"
  figure_caption: "A: Real-sky separation of 5/5 blind positive controls (green squares, Z_MF = 12.19-32.43, live ESA Gaia DR4 TS_pm = 15.7-58.2) versus 12 refuted novel peaks (red/purple circles) relative to 3x color-shuffled empirical null ceilings (Z = 7.49 DES South, 11.10 PS1 North). B: Native 3.1'x3.1' Legacy Survey grz cutouts contrasting compact resolved UFD controls against refuted peaks DES_S15 (foreground stars, sparse field) and PS1_N36 (G = 10.5 bright-star glare). C: 480 real-sky synthetic MIST UFD injection completeness heatmaps (r_h = 30 pc) for PS1 North (240 inj) and DES South (240 inj). D: 95% CL surface-density upper limits Sigma_95 vs distance."

identifiers:
  - "PS1 North 64-tile Halo Footprint (48.07 deg^2)"
  - "DES DR2 South 20-tile Mid-Latitude Footprint (15.02 deg^2)"
  - "DES_S15 (refuted foreground peak RA=69.1965 Dec=-38.1292)"
  - "PS1_N10 (refuted sub-null peak RA=173.1417 Dec=+60.4292)"

summary_rows:
  - label: Dual-hemisphere sky
    value: "63.09 deg² · 434,076 stars"
    dim: "64 PS1 North tiles (48.07 deg², r<=22.5) + 20 DES South tiles (15.02 deg², r<=23.8)"
  - label: Blind controls
    value: "5/5 (100%) Optical + Gaia PM"
    dim: "Down to M_V = -0.8 & 160 kpc; Z_MF = 12.2-32.4, Gaia DR4 TS_pm = 15.7-58.2"
  - label: Novel peaks
    value: "0/12 survive · 6/6 rejected"
    dim: "Sole super-null DES_S15 (Z=7.99) refuted via Gaia plx=+0.297 mas & LS cutout"
  - label: 95% CL UFD limit
    value: "< 0.0475 deg⁻² (C = 100%)"
    dim: "480 real-sky injections: M_V <= -4.5 to 120 kpc; DES South < 0.1994 to M_V=-1.5, 80 kpc"

reproduce:
  command: "python3 findings/code/tyche-2026-ps1-des-gaia-dr4-mw-satellites-null/reproduce.py"
  files:
    - path: findings/code/tyche-2026-ps1-des-gaia-dr4-mw-satellites-null/reproduce.py
      label: Pure-stdlib offline verifier checking all 84 tiles, 5/5 blind controls, 0/12 novel survivors, and 480 injections
    - path: findings/code/tyche-2026-ps1-des-gaia-dr4-mw-satellites-null/controls_and_vetted_peaks.csv
      label: Full optical matched-filter, held-out (r-z), live Gaia DR4 PM, LS cutout, and triage table for 5 controls + 12 top novel peaks
    - path: findings/code/tyche-2026-ps1-des-gaia-dr4-mw-satellites-null/injection_completeness_480.csv
      label: 480 real-sky synthetic 12 Gyr [Fe/H]=-2.0 UFD injection completeness and Sigma_95 grid across M_V = -4.5..-1.5 and d = 25..120 kpc
    - path: findings/code/tyche-2026-ps1-des-gaia-dr4-mw-satellites-null/tiles_84_summary.csv
      label: Complete 84-tile footprint coordinates, clean star/galaxy counts, and 3x color-shuffled null ceilings
    - path: findings/code/tyche-2026-ps1-des-gaia-dr4-mw-satellites-null/summary.json
      label: Machine-readable footprint totals, blind control metrics, refuted peak forensics, and 95% CL limits
  repo: "https://doi.org/10.57967/hf/12508"
  data_inputs: "Pan-STARRS1 DR1 (CfA VizieR II/349/ps1, 64 Northern Halo tiles, 271,785 clean PSF stars); Dark Energy Survey DR2 (CfA VizieR II/371/des_dr2, 20 mid-latitude Southern Halo tiles, 162,291 clean ClCoad<=1 stars); ESA Gaia DR4 TAP (gaiadr4.gaia_source, G<=20.8); DESI Legacy Imaging Surveys DR10 & DR9 grz cutouts; Pace Local Volume Database; Hunt & Reffert (2024, J/A+A/686/A42); Rykoff et al. (2014) redMaPPer & Abell catalogs."

credit:
  observed_by: "Pan-STARRS1 Survey; Dark Energy Survey (DES DR2); ESA Gaia Mission (DR4); DESI Legacy Imaging Surveys (DR9/DR10)"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (@ckorhonen)"

data:
  survey: "Pan-STARRS1 DR1 + Dark Energy Survey DR2 + ESA Gaia DR4 + DESI Legacy Surveys DR9/DR10"
  release: "PS1 DR1 (II/349/ps1); DES DR2 (II/371/des_dr2); ESA Gaia DR4; LS DR9/DR10"
  usage_rules: "All public archival data; cite PS1, DES DR2, ESA Gaia DR4, and DESI Legacy Imaging Surveys."

known_check:
  date: "2026-12-21"
  sources:
    - "9,246-entry exclusion ledger combining Pace LVDB (672 systems), Hunt & Reffert 2024 (7,167 clusters), recent 2025-2026 arXiv satellites, and all 1,840 prior Skydex findings"
    - "Prior Skydex milky-way-satellites submissions (Skydex-Pup1 10<|b|<25 deg, Gaia DR4+SMASH G<=20.5, LS-DR10.1 8 high-|b|>54 deg sweeps, VVV/DECaPS Bulge+LMC, Roman COSMOS/EDFS)"
    - "CfA VizieR redMaPPer (J/ApJ/785/104/table1) and Abell (VII/110A/table3) galaxy-cluster cone checks"
  result: "0.0% footprint overlap with all 5 prior Skydex milky-way-satellites submissions; blindly recovered 5/5 embedded known ultra-faint Milky Way satellites in both optical matched filter and live ESA Gaia DR4 proper motions; 0/12 novel overdensities survive multi-facility vetting."

reported_to: "not yet"
---

## Evidence

We report a calibrated dual-hemisphere Milky Way satellite null search across **63.09 deg²** of strictly zero-overlap deep optical sky (**434,076** clean stars across 84 $1^\circ \times 1^\circ$ tiles, trimming a $4'$ border per tile to eliminate edge artifacts) paired with **live ESA Gaia DR4 proper motions** (`gaiadr4.gaia_source`, $G \le 20.8$) and **native DESI Legacy Survey DR10/DR9 `grz` cutouts**.

- **Strict 0.0% Overlap Discovery Lanes:**
  - **Lane A (Northern Halo PS1 DR1, `II/349/ps1`, $r \le 22.5$):** 64 tiles (**48.07 deg²**, **271,785** clean PSF stars with $-0.25 \le r - r_{\rm Kron} \le 0.15$) spanning $\delta = +34^\circ$ to $+66^\circ$, $|b| = 30^\circ\text{--}70^\circ$ — completely outside the DECam/LS-DR10 South footprint and ~2.0–2.5 mag deeper than Gaia-only sweeps.
  - **Lane B (Southern Mid-Latitude Halo DES DR2, `II/371/des_dr2`, dereddened $r \le 23.8$):** 20 tiles (**15.02 deg²**, **162,291** clean `ClCoad <= 1` stars) spanning $25^\circ < |b| < 53^\circ$ — strictly disjoint from prior high-latitude ($|b| > 54^\circ$) LS-DR10.1 sweeps and Roman EDFS, and ~3.5 mag deeper than Gaia DR4.
- **5/5 (100%) Live Blind Positive-Control Recovery:** Scanning a 12 Gyr, $[\text{Fe/H}] = -2.0$ metal-poor isochrone over $m - M = 16.5\text{--}21.0$ ($20\text{--}160\text{ kpc}$) and spatial scales $\sigma = 1.0', 2.0', 3.5'$ blindly recovers all 5 embedded known ultra-faint Milky Way satellites above both lane $3\times$ color-shuffled empirical null ceilings (`Z_null_max = 11.10` PS1 North; `7.49` DES South non-control) **and** confirms every control in live ESA Gaia DR4 proper-motion coherence:
  - Reticulum II ($31.4\text{ kpc}, M_V = -3.88$): $Z_{\rm MF} = 32.43$, $\text{TS}_{\rm Pois} = 610.1$, held-out $\text{TS}_{rz} = 562.5$, Gaia DR4 $\text{TS}_{\rm PM} = 40.8$ ($24$ PM members, offset $17.0"$).
  - Pictor I ($114\text{ kpc}, M_V = -3.45$): $Z_{\rm MF} = 23.22$, $\text{TS}_{\rm Pois} = 83.2$, $\text{TS}_{rz} = 58.9$, Gaia DR4 $\text{TS}_{\rm PM} = 26.4$ ($9$ PM members, offset $13.9"$).
  - Willman 1 ($38\text{ kpc}, M_V = -2.53$): $Z_{\rm MF} = 14.01$, $\text{TS}_{\rm Pois} = 55.6$, $\text{TS}_{rz} = 10.6$, Gaia DR4 $\text{TS}_{\rm PM} = 15.7$ ($7$ PM members, offset $21.4"$).
  - Canes Venatici II ($160\text{ kpc}, M_V = -5.17$): $Z_{\rm MF} = 13.04$, $\text{TS}_{\rm Pois} = 40.7$, $\text{TS}_{rz} = 40.2$, Gaia DR4 $\text{TS}_{\rm PM} = 54.4$ ($15$ PM members, offset $15.9"$).
  - Draco II ($21.5\text{ kpc}, M_V = -0.8$): $Z_{\rm MF} = 12.19$, $\text{TS}_{\rm Pois} = 30.3$, $\text{TS}_{rz} = 21.2$, Gaia DR4 $\text{TS}_{\rm PM} = 58.2$ ($15$ PM members, offset $87.5"$).
- **Forensic Refutation of All Novel Peaks (0/12 Survivors):** Masking 9,246 known systems leaves 0 novel peaks above the PS1 North null ceiling (`max Z = 9.06` vs `11.10`) and 1 marginal super-null DES South peak (`DES_S15` at $\alpha = 69.1965^\circ, \delta = -38.1292^\circ$, $Z_{\rm MF} = 7.99$ vs `7.49`). Live ESA Gaia DR4 vetting shows `DES_S15`'s 3 PM-grouped stars have median parallax $\varpi = +0.2965\text{ mas}$ ($d \approx 3.4\text{ kpc}$) and $\mu = (+7.22, -0.33)\text{ mas yr}^{-1}$ (foreground thick-disk stars), and its native LS-DR10 `grz` cutout reveals a sparse, featureless field with no resolved stellar core. All remaining top peaks fail via bright-star diffraction glare ($G = 10.5\text{--}13.8$), extended-galaxy cluster overdensities ($Z_{\rm gal} = 4.3\text{--}4.5$), or $+0.50\text{ mag}$ off-isochrone depth steps ($Z_{\rm MF} - Z_{\rm off} = 0.28$). Independent adversarial referee triage (`tyche-astro-v4.9`) unanimously rejected `6/6` top novel dossiers (`REJECT_IMPOSTOR_OR_NULL`).

## Measured

Across **480 real-sky synthetic 12 Gyr, $[\text{Fe/H}] = -2.0$ Plummer UFD injections** ($r_h = 30\text{ pc}$, 240 in PS1 North at $Z \ge 11.10$ and 240 in DES South at $Z \ge 7.49$), we derive the following 95% CL surface-density upper limits $\Sigma_{95} = 2.9957 / (A_{\rm eff} C)$ (`injection_completeness_480.csv`):

| $M_V$ | $d$ (kpc) | PS1 North $C$ | PS1 North $\Sigma_{95}$ ($\text{deg}^{-2}$) | DES South $C$ | DES South $\Sigma_{95}$ ($\text{deg}^{-2}$) | Combined $\Sigma_{95}$ ($\text{deg}^{-2}$) |
|---:|---:|---:|---:|---:|---:|---:|
| $-4.5$ | 25–120 | 100.0% | 0.0623 | 100.0% | 0.1994 | **0.0475** |
| $-3.5$ | 25–50 | 100.0% | 0.0623 | 100.0% | 0.1994 | **0.0475** |
| $-3.5$ | 80 | 93.3% | 0.0668 | 100.0% | 0.1994 | **0.0500** |
| $-3.5$ | 120 | 86.7% | 0.0719 | 100.0% | 0.1994 | **0.0529** |
| $-2.5$ | 25 | 93.3% | 0.0668 | 100.0% | 0.1994 | **0.0500** |
| $-2.5$ | 50 | 40.0% | 0.1558 | 100.0% | 0.1994 | **0.0875** |
| $-2.5$ | 80 | 20.0% | 0.3116 | 100.0% | 0.1994 | **0.1216** |
| $-2.5$ | 120 | 0.0% | — | 93.3% | 0.2137 | **0.2137** |
| $-1.5$ | 25–80 | 0.0% | — | 100.0% | 0.1994 | **0.1994** |
| $-1.5$ | 120 | 0.0% | — | 20.0% | 0.9972 | **0.9972** |

## Caveats & Silent-NULL Audit

- **Effective footprint & size sensitivity:** Upper limits are calibrated for compact ultra-faint dwarfs ($r_h = 30\text{ pc}$); very diffuse ($r_h \ge 150\text{ pc}$) low-surface-brightness systems such as Crater II-like dwarfs have lower recovery efficiency in $1^\circ \times 1^\circ$ tiles with $6'\text{--}12'$ local background subtraction.
- **Transport-error logging:** All 84 CfA VizieR tile queries, 17/17 live ESA Gaia DR4 TAP queries, 17/17 Legacy Survey `grz` JPEG+FITS cutouts, and 6/6 VizieR redMaPPer/Abell checks returned `HTTP_OK`. Concurrent SIMBAD TAP and NED cone queries experienced remote timeouts / HTTP 503 during vetting; these are explicitly logged as transport errors rather than zero-match assertions, and zero novel peaks are claimed as discoveries.
