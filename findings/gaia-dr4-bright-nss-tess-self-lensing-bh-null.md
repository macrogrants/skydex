---
id: gaia-dr4-bright-nss-tess-self-lensing-bh-null
name: "Bright Gaia DR4 NSS × TESS Self-Lensing Black Hole Audit"
claim_type: null-result
kind: compact-object-null-audit
hunt: self-lensing-bh-tess
short_description: "Bright (G < 13.5) Gaia DR4 x TESS self-lensing BH audit: 0/44 impostor FP, 5/5 vetoes, 134 limits & 947 windows"
claim: "A five-model continuous self-lensing search across 134 bright (G < 13.5, 20 <= P <= 1000 d) Gaia DR4 non-single-star binaries in TESS Sectors 1-104 (125 strictly novel, 356 conjunction windows) recovers 6/7 manifest (7/7 exact-epoch) real self-lensing binaries and 11/20 blinded injections with 0/44 combined impostor false positives (AUC = 0.8125), refutes all 5/5 initial passers via TESSCut pixel forensics, GAMS triple probabilities, and bidirectional transfer, rules out edge-on 10 Msun black holes in 51/65 bright main-sequence/subgiants (up to 9.0x), and provides 947 clean 2027-2029 follow-up windows across 25 untouched stars."
discovered_date: "2026-12-19"
discoverer: "@SinatrasC, with Paradigma Discovery Well"
uat:
  - "Stellar mass black holes"
  - "Gravitational microlensing"
  - "Astrometric binary stars"
  - "Spectroscopic binary stars"
  - "Light curves"
reported_to: "not yet"
viewer: figure
images:
  figure: findings/assets/gaia-dr4-bright-nss-tess-self-lensing-bh-null/figure.webp
  figure_caption: "A: Real TESS phase-folded recoveries of SLB6 (TIC 382044802, 15 cycles, +283 ppm, dBIC_rival = +17.1) and SLB5 (TIC 272090787, 2 exact cycles at P = 79.611 d, +1,156 ppm, SNR = 14.95) comparing continuous M3 self-lensing against M1 flare and M2 heartbeat rivals. B: Refutation of initial passers via 11x11 TESSCut difference imaging on TIC 314941330 (+100.8-sigma background, 47.6-sigma centroid shift) and odd-vs-even bidirectional transfer failure on TIC 373844472 (GAMS P_TR = 1.000). C: Score separation across real SLBs, frozen blind NS/BH injections (11/20 TP, AUC = 0.8125), and 44 real plus blind impostors (0/44 FP). D: 288-trial 5-model completeness heatmap overlaid with 134 bright edge-on M2,95 limits separating 65 constraining MS/subgiants from 69 mostly unconstraining giants."
summary_rows:
  - label: "Calibration & blind test"
    value: "0/44 combined FP · AUC 0.8125"
    dim: "6/7 manifest, 7/7 exact-epoch SLBs; 11/20 blind TP; 0.0 leakage"
  - label: "Bright G < 13.5 sweep"
    value: "134 covered (125 novel) · 356 windows"
    dim: "5/5 initial passers refuted; 0 confirmed BHs"
  - label: "95% CL mass limits"
    value: "51/65 MS/SG < 10 Msun (37/65 < 5 Msun)"
    dim: "TIC 293321936 9.0x; 56/69 giants unconstraining"
  - label: "2027-2029 ephemeris"
    value: "25 clean stars · 947 windows"
    dim: "447 at 90 deg, 500 at 270 deg; J2017.5 epoch"
credit:
  observed_by: "ESA Gaia mission (DR4) and NASA TESS mission (MAST SPOC, TESS-SPOC, QLP, and TESSCut FFIs)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)"
data:
  survey: "ESA Gaia DR4 + NASA TESS (Sectors 1-104) + Kepler"
  release: "Gaia DR4 public TAP NSS/BH tables; MAST TESS SPOC/TESS-SPOC/QLP/TESSCut S1-S104; Kepler Q1-Q17"
  usage_rules: "All Gaia DR4, TESS, and Kepler light curves and pixel cutouts are public non-embargoed archive products."
known_check:
  date: "2026-12-19"
  sources:
    - "Gaia DR4 nss_two_body_orbit, bh_two_body_orbit, and nss_multiple_orbits"
    - "GAMS DR4 triple probability catalog (Shahaf et al. 2026, arXiv:2612.15890)"
    - "Kawahara et al. (2018, 2026), Kruse & Agol (2014), Masuda et al. (2019)"
    - "SIMBAD, AAVSO VSX, arXiv, and prior public self-lensing and ellipsoidal catalogs"
  result: "125/134 covered targets (93.3%) are strictly novel outside prior self-lensing catalogs and non-GAMS literature claims; 7 BhTwoBodyOrbit targets overlap prior public self-lensing registries and are explicitly flagged; 0/25 clean 2027-2029 follow-up targets overlap prior catalogs or arXiv listings."
reproduce:
  command: "python3 findings/code/gaia-dr4-bright-nss-tess-self-lensing-bh-null/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-bright-nss-tess-self-lensing-bh-null/reproduce.py
      label: "Pure-stdlib offline verification script asserting every reported count, limit, and seal"
    - path: findings/code/gaia-dr4-bright-nss-tess-self-lensing-bh-null/bright_nss_limits_134.csv
      label: "Calibrated 95% CL self-lensing upper limits and novelty/GAMS flags for all 134 covered targets"
    - path: findings/code/gaia-dr4-bright-nss-tess-self-lensing-bh-null/passer_forensics_5.csv
      label: "Full TESSCut 11x11 pixel, GAMS triple, transfer, perturbation, and concealment refutation table"
    - path: findings/code/gaia-dr4-bright-nss-tess-self-lensing-bh-null/completeness_grid_5model.csv
      label: "24-cell (288-trial) forward-modelled 5-model injection-recovery completeness grid"
    - path: findings/code/gaia-dr4-bright-nss-tess-self-lensing-bh-null/vetted_followup_2027_2029.csv
      label: "25 clean untouched bright MS/subgiant stars with 947 dual-branch J2017.5 conjunction windows"
    - path: findings/code/gaia-dr4-bright-nss-tess-self-lensing-bh-null/benchmark_and_blind_summary.json
      label: "Real positive/negative controls, frozen blind unblinding metrics, and Gaia BH1-BH3 epoch checks"
    - path: findings/code/gaia-dr4-bright-nss-tess-self-lensing-bh-null/modeling_experiment.json
      label: "Cryptographically sealed modeling verification bundle audited for zero leakage and detectability"
  data_inputs: "ESA Gaia DR4 TAP (nss_two_body_orbit, bh_two_body_orbit, nss_multiple_orbits, nss_masses, gaia_source), MAST TESS S1-S104 SPOC/TESS-SPOC PDCSAP_FLUX and QLP SAP_FLUX (strictly excluding KSPSAP_FLUX), MAST TESSCut 11x11 FFIs, and Kepler Q1-Q17 PDCSAP."
---

## Evidence

We search bright (`G < 13.5`) Gaia DR4 non-single-star (NSS) wide binaries (`20 <= P <= 1000 d`) in TESS Sectors 1–104 for relativistic self-lensing black hole (BH) and neutron star (NS) pulses. All conjunction epochs use the verified Gaia DR4 reference `J2017.5` (`BJD 2457936.875` / `BTJD 936.875`), cross-checked on Gaia BH1, BH2, and BH3 periastron times, evaluating both superior-conjunction (`90°`) and mirror-branch (`270°`) phases for pure-astrometric orbits with `180°` omega degeneracy. QLP curves use `SAP_FLUX` rather than spline-filtered `KSPSAP_FLUX` to preserve 4–24 hr pulses; any downstream Gaia epoch-photometry check must mask the `OBMT 2227.8–2242.6` (`G >= 12.8`) CCD row 3 anomaly.

Each conjunction window is fit jointly by five continuous, multi-start models: local polynomial/starspot null (`M0`), asymmetric fast-rise exponential-decay flare (`M1`), eccentric tidal heartbeat (`M2`), finite-source limb-darkened self-lensing pulse (`M3`), and TESS step/ramp systematic (`M4`). Candidates must beat every rival (`ΔBIC_rival >= 4`), pass odd-vs-even bidirectional held-out transfer, survive baseline and parameter-bound perturbations without bound hits, predict concealed pulse cores across `±25%` and `±45%` masks, and clear `11×11` MAST TESSCut pixel forensics and GAMS DR4 triple probabilities.

## Measured

- **Bright whole-sky funnel:** From `5,901,111` Gaia DR4 two-body orbits, `19,155` bright (`G < 13.5`) wide dark candidates are disjoint from prior faint-regime (`G > 14`) and short-period ellipsoidal audits. We harvested `140` TESS light curves (`45` pure-`SB1`, `50` astrometric/edge-on including `23` pure-`Orbital` `270°` mirror-branch targets, `25` `BhTwoBodyOrbit`, `20` `NssMultipleOrbits`; `59` sit in the `G = 13.0–13.5` gap skipped by Kawahara et al. 2026). Exactly **`134` targets** (`125` strictly novel outside prior self-lensing catalogs and non-GAMS claims; `56` in `G = 13.0–13.5`; `22` pure-`Orbital` `270°`) yield **`356` quality-0 conjunction windows** (`312` at `90°`, `44` at `270°`), plus `762` off-phase null windows (`6` false alarms; `0.79%` per window).
- **Real controls and blind calibration:** On known self-lensing white dwarf binaries, the pipeline recovers **`6/7` manifest controls** (`KOI-3278`, `KIC 12254688`, `KIC 3835482`, `KIC 6233093`, `KIC 8145411`, and **`TESS SLB6 / TIC 382044802`**: `15` cycles, `+283.2 ppm`, `ΔBIC_rival = +17.1`, passing all four verification gates and `±25%/±45%` concealment at `0.94/0.91`) and **`7/7` at exact epochs** (`TESS SLB5 / TIC 272090787` recovers `+1,155.6 ppm`, `SNR = 14.95`, across `2` Kawahara+2026 cycles at `P = 79.611 d` after cubic detrending removes its `14,000 ppm` spot wave). On **`24` real TESS impostors** (`9` heartbeats, `8` flares, `7` systematics), false positives are **`0/24`**. On a 40-case independent-generator blind challenge cryptographically sealed before unblinding, the fitter scores **`11/20` TP, `0/20` FP, AUC `0.8125`**, giving **`0/44` combined impostor FP (`0.0%` FPR)**; all `9/9` misses occur on variable hosts (`3,565–12,343 ppm` RMS), yielding a transparent simulation-vs-real sensitivity gap (`TPR` gap `-0.307`, `FPR` gap `0.000`). Sentinel-corruption checks confirm exact **`0.0` leakage** across `11/11` folds.
- **Refutation of `5/5` initial science passers:** **`TIC 314941330`** shows `+100.8σ` TESSCut background contamination, `47.6σ` centroid shift, and a `107"` off-target peak; **`TIC 316570267`** is a known contact eclipsing binary (`ASAS J133426-6352.4`, `15.1σ` centroid shift, `B→A = -135.7`); **`TIC 344963729`** is a `32,700 K` B-star pulsator (`NSV 8104`, `18.3σ` centroid shift, fails transfer and concealment); **`TIC 373844472`** is a GAMS DR4 triple (`P_TR = 1.000`) failing bidirectional transfer (`A→B = -57.3`, `B→A = -100.8`); and **`TIC 256514937`** is a GAMS triple (`P_TR = 0.997`) with `-25.4σ` background anomaly and `18.3σ` centroid shift.
- **Completeness, `95% CL` limits, and 2027–2029 ephemeris:** Forward-modelled `288`-trial raw-light-curve injections reach **`75.0–83.3%` 5-model completeness at `10–15 M_sun, 250–1000 d`** (`33.3%` overall). Across `134` covered stars (median `Δf_95 = 3,626 ppm`, `M_2,95 = 11.39 M_sun`), **`51/65` (`78.5%`) bright MS/subgiants (`R_star <= 2.0 R_sun`) rule out edge-on `10 M_sun` BHs** and **`37/65` (`56.9%`) rule out `5 M_sun`**, led by **`TIC 293321936`** (`0.75 M_sun`, `9.0×` exclusion) and **`TIC 180625528`** (`0.20 M_sun`, `6.6×`), whereas **`56/69` (`81.2%`) bright giants (`R_star > 2.0 R_sun`) are unconstraining at `10 M_sun`** due to `R_star^-2` dilution. Scrubbing variables, giants, prior claims, and GAMS triples yields **`25` clean untouched MS/subgiant stars with `947` dual-branch `J2017.5` windows** (`447` at `90°`, `500` at `270°`).

## Inferred

No self-lensing black hole survives competing-model and pixel-level vetting among `134` covered bright Gaia DR4 NSS binaries. Edge-on `5–10 M_sun` compact companions are firmly excluded across most covered bright MS/subgiant targets, while bright giant hosts remain largely unconstraining.

## Confidence

High: backed by `0/44` combined real and blind impostor false positives, `7/7` exact-epoch SLB recoveries, exact `0.0` leakage across `11/11` folds, and `11×11` pixel forensics on all five refuted passers.

## Left out

Six of `140` harvested targets had zero quality-0 TESS cadences overlapping conjunction; `10` orbits overlapping prior faint/ellipsoidal audits were excluded upstream; and `7` `BhTwoBodyOrbit` targets overlapping prior public self-lensing catalogs are flagged outside the `125` novel systems.

## Open questions

TESS Cycles 8–9, Roman, and ground-based photometry of the `947` vetted 2027–2029 windows across the `25` clean MS/subgiant targets, plus radial velocities to resolve `90°/270°` astrometric branches and test GAMS triple candidates.

## Reproduce

```bash
python3 findings/code/gaia-dr4-bright-nss-tess-self-lensing-bh-null/reproduce.py
```

All frozen tables, verification receipts, and the pure-stdlib audit script live in `findings/code/gaia-dr4-bright-nss-tess-self-lensing-bh-null/`.

## Corrections

None yet.
