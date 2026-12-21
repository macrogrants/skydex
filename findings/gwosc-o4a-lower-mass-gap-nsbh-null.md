---
id: gwosc-o4a-lower-mass-gap-nsbh-null
name: "Lower-Mass-Gap NSBH & Light-BBH Competing-Model Search in LIGO O4a (41.3 h) & Calibrated Rate Bounds"
short_description: "41.3-hour LIGO O4a 5-model lower-mass-gap search finds zero missed NSBH/light-BBH mergers and sets <VT> rate bounds"
claim: "A continuous five-model competing-hypothesis search across 41.29 h of untouched LIGO O4a H1+L1 strain (GPS 1387257856–1387442176, Dec 22–24, 2023; 3,404 long-inspiral templates over M_c = 1.80–6.00 M_sun) recovers the real lower-mass-gap NSBH benchmark GW230529_181500 (L1, dBIC = +106.1), achieves 0/30 real-glitch, 0/7 out-of-band BBH, and 0/20 blinded-impostor false positives (15/20 TPR, ROC-AUC = 0.9825), and finds zero missed lower-mass-gap mergers, bounding an uncatalogued population at R_95 < 3,651–15,263 Gpc^-3 yr^-1 (frozen M3 gate) and < 5,288–33,442 Gpc^-3 yr^-1 (M3 + FAR < 1 yr^-1)."
claim_type: null-result
status: candidate
kind: gravitational-wave-search-null
moving: false
hunt: public-igwn-missed-bbh-mergers
uat:
  - "Gravitational wave sources"
  - "Gravitational wave astronomy"
  - "Neutron stars"
  - "Astrophysical black holes"
  - "LIGO"
discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"
reported_to: "not yet"
viewer: figure
images:
  figure: findings/assets/gwosc-o4a-lower-mass-gap-nsbh-null/figure.webp
  figure_caption: "(A) Empirical false-alarm rate from 240 cyclic O4a time slides (T_bg = 1.13 yr, max rho_coh = 9.24) versus 37 zero-lag triggers (max 8.62, 0/37 M3 passes), annotating TRIG_003 (FAR = 319 yr^-1, PSD perturbation reversal), GW230529_181500 (L1, M3), and GW231224_024321 (M4). (B) Real L1 Q-transform spectrogram (Q = 48) and whitened IMRPhenomD overlay (SNR = 11.82) of GW230529_181500. (C) Planck18 sensitivity map across 600 real-strain IMRPhenomXAS injections in four lower-mass-gap bins with Gate (a) and Gate (b) D_sens and R_95 limits. (D) Pre-unblinding sealed 40-case challenge ROC (AUC = 0.9825, 15/20 TPR at 0/20 FPR) and real-sky control scorecard."
summary_rows:
  - label: "Observing window"
    value: "41.29 h (1.72 d) clean H1+L1 O4a"
    dim: "2023-12-22 to 2023-12-24 (disjoint by 28.0 d); 3,404 templates (M_c = 1.80–6.00 M_sun)"
  - label: "Controls & blind test"
    value: "GW230529 recovered (dBIC = +106.1); AUC = 0.9825"
    dim: "15/20 blind TPR, 0/20 FPR; 0/30 real glitches, 0/7 out-of-band BBHs, 0/21 GraceDB"
  - label: "Missed mergers & bounds"
    value: "0/37 zero-lag triggers pass frozen M3"
    dim: "95% CL R_95 < 3,651–15,263 (Gate a) / < 5,288–33,442 (Gate b) Gpc^-3 yr^-1"
credit:
  observed_by: "LIGO Scientific, Virgo, and KAGRA Collaborations (GWOSC O4a_4KHZ_R1 public strain release)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)"
data:
  survey: "Gravitational Wave Open Science Center (GWOSC)"
  release: "O4a_4KHZ_R1 (doi:10.7935/kt51-6n86), GPS 1387257856–1387442176 (2023-12-22T05:23:58Z to 2023-12-24T08:35:58Z)"
  usage_rules: "Public GWOSC open gravitational-wave strain data (CC-BY-4.0); derived summary tables and figures only."
known_check:
  date: "2026-12-19"
  sources:
    - "GWTC-4.0 and GWTC-4.1 public event catalogs (GWOSC Event Portal)"
    - "Public GraceDB O4a superevents across GPS 1387257856–1387442176 (25 total: 4 GWTC matched, 21 uncatalogued H1+L1-clean)"
    - "Prior Skydex Hunt entries (gwosc-o4a-competing-model-bbh-imbh-null over Nov 13–18, 2023, plus O3a/O3b/O4b/O4c entries)"
  result: "Zero temporal overlap (27.97-day separation from prior Nov 2023 O4a heavy-BBH/IMBH search); all three in-window GWTC-4.1 BBHs (GW231223_032836, GW231223_075055, GW231224_024321) sit above M_c = 6.0 M_sun and are cleanly rejected from the lower-mass-gap class; zero uncatalogued lower-mass-gap mergers remain."
reproduce:
  command: "python3 findings/code/gwosc-o4a-lower-mass-gap-nsbh-null/reproduce.py"
  files:
    - path: findings/code/gwosc-o4a-lower-mass-gap-nsbh-null/reproduce.py
      label: "Pure-stdlib offline verifier checking all triggers, controls, blind unblinding, leakage sentinels, <VT> bounds, and audit receipt"
    - path: findings/code/gwosc-o4a-lower-mass-gap-nsbh-null/top_triggers.csv
      label: "Top 15 blind O4a zero-lag triggers with coherent SNR, chi2_r, 5-model winners, dBIC, empirical FAR, and perturbation/leakage flags"
    - path: findings/code/gwosc-o4a-lower-mass-gap-nsbh-null/benchmarks_and_controls.csv
      label: "Real-sky benchmark (GW230529_181500), 7 out-of-band O4a BBHs, 30 real O4a glitches summary, and 21 GraceDB subthreshold alerts summary"
    - path: findings/code/gwosc-o4a-lower-mass-gap-nsbh-null/vt_rate_bounds.csv
      label: "Planck18 sensitive volume-time <VT>, D_sens, and 95%/90% Poisson rate bounds across 4 mass-gap bins and equal-bin mixture for Gates (a) and (b)"
    - path: findings/code/gwosc-o4a-lower-mass-gap-nsbh-null/timeslide_far_curve.csv
      label: "Empirical false-alarm rate curve from 240 cyclic H1-L1 time slides (T_bg = 1.1305 yr)"
    - path: findings/code/gwosc-o4a-lower-mass-gap-nsbh-null/blind_challenge_summary.json
      label: "Pre-unblinding SHA-256 commitments, 40-case unblinded confusion matrix, generator/impostor splits, leakage sentinels, and TRIG_003 reversal"
    - path: findings/code/gwosc-o4a-lower-mass-gap-nsbh-null/modeling_experiment.json
      label: "Machine-auditable modeling-experiment/v1 bundle for top baseline M3 candidate TRIG_003_gps1387266830"
    - path: findings/code/gwosc-o4a-lower-mass-gap-nsbh-null/audit_receipt.json
      label: "Structured modeling audit verdict receipt confirming TRIG_003 veto via frozen gate, PSD perturbation reversal, and concealment failure"
  data_inputs: "GWOSC O4a_4KHZ_R1 public 4 kHz HDF5 strain (doi:10.7935/kt51-6n86) for H1 and L1 over GPS 1387257856–1387442176 (40 chunks, 148,642 s clean H1+L1 passing DATA + CBC_CAT2 + NO_CBC_HW_INJ), plus public GW230529_181500 L1 strain and four auxiliary O4a BBH cutouts."
---

## Evidence

We searched **41.29 hours (1.72 live days, 40 chunks)** of untouched public LIGO O4a `H1+L1` strain (`O4a_4KHZ_R1`, GPS `1387257856–1387442176`, Dec 22–24, 2023 UTC) for uncatalogued **lower-mass-gap NSBH and light-BBH** mergers. Strictly disjoint from prior heavy-BBH/IMBH searches (27.97 d after the Nov 13–18, 2023 O4a window; disjoint from O3a/O3b/O4b/O4c), this campaign targets detector-frame chirp mass `M_c = 1.80–6.00 M_sun` (`m_1 = 3–12 M_sun`, `m_2 = 1.2–5 M_sun`, `q = 0.15–1.0`, `|chi_eff| <= 0.5`). We built a 3,404-template `IMRPhenomD` bank (median fitting factor `0.9495`, `6.8–50.7 s` from `24 Hz`), ran zero-wraparound 128 s overlap-save matched filtering with `p = 16` Allen `chi^2_r` vetoes, and measured background via **240 cyclic H1–L1 time slides** (`T_bg = 1.1305 yr`, loudest `rho_coh = 9.235`).

All 37/190 zero-lag coincidences at `rho_coh >= 7.5` faced continuous five-model optimization: colored noise (`M0`), glitch/burst/scattered-light (`M1`), incoherent chirp (`M2`), coherent lower-mass-gap inspiral (`M3`), and heavy BBH (`M4`, `M_c = 7–60 M_sun`). Promotion required passing a pre-frozen nine-criterion `M3` gate (`dBIC > 6`, `rho_net_rw >= 7.8`, single-detector `rho_rw >= 4.0`, `|dt| <= 10.26 ms`, `chi^2_r`, bidirectional `H1 <-> L1` transfer `eta >= 0.45` and `rho_rw >= 3.5`, amplitude ratio `<= 4.0`, stationarity `<= 1.65`), six PSD/bound perturbations, frequency-band concealment, and corrupt-hidden-data leakage sentinels (`+1e6`).

## Measured

- **Zero-lag search & perturbation veto:** Zero of 37 zero-lag coincidences (`max rho_coh = 8.621`, `FAR = 81.4 yr^-1`) passed the frozen `M3` gate. Only `TRIG_003` (`GPS 1387266830.16`, `rho_coh = 8.385`, `FAR = 319.3 yr^-1`) favored `M3` at baseline (`dBIC = +10.24`, `M_c = 1.994 M_sun`), yet it missed the frozen SNR gate (`rho_net_rw = 7.780 < 7.80`), collapsed to `M0_gaussian_null` (`dBIC = -11.13`, `rho_net_rw = 6.01`) under the 8 s mean Welch PSD perturbation, and failed `135 Hz` high-to-low concealment (`eta = 0.323`), triggering a modeling-audit veto.
- **Real benchmarks, glitches & GraceDB audit:** On the sole GWTC-4.1 lower-mass-gap NSBH merger, `GW230529_181500` (`L1`-only), our engine recovered `M3_massgap_1det` at `M_c = 2.026 M_sun` (catalog `2.018 M_sun`), `rho = 11.75`, `chi^2_r = 0.66`, `dBIC = +106.1`, with a rising `Q = 48` chirp track (`overlay SNR = 11.82`). Negative controls yielded **0/7** false positives on out-of-band real O4a BBHs (including all three in-window GWTC-4.1 events, with `GW231224_024321` assigned `M4` at `rho = 13.80`), **0/30** on real O4a glitches (`26 M1`, `3 M4`, `1 M0`), and **0/21** on uncatalogued clean `H1+L1` GraceDB alerts (`max 1 s rho_coh = 1.71`). All **17/17** leakage sentinels returned bitwise `0.0`.
- **Pre-unblinding sealed challenge (`N = 40`):** Across 40 shuffled real-strain cases (20 independent-generator positives: 12 `IMRPhenomXAS`, 8 `TaylorF2`; 20 impostors across glitches, time slides, single-detector chirps, and heavy `M4` BBHs, cryptographically hashed before unblinding), the frozen gate scored **15/20 TPR (75.0%)** (`8/12` `IMRPhenomXAS`, `7/8` `TaylorF2`), **0/20 FPR (0.0%)**, and **ROC-AUC = 0.9825**.

| Mass-Gap Bin (`m_1`,`m_2` `M_sun`) | Gate (a) `D_sens` (`Mpc`) | Gate (a) `R_95` | Gate (b) `D_sens` (`Mpc`) | Gate (b) `R_95` |
| --- | ---: | ---: | ---: | ---: |
| NS–MassGap (3–5, 1.2–2.0) | 215.1±26.8 | <15,263 | 165.6±25.7 | <33,442 |
| MassGap–MassGap (3–5, 2.5–4.5) | 318.2±38.2 | <4,712 | 306.2±39.6 | <5,288 |
| LightBH–NS (5–10, 1.2–2.2) | 268.6±30.5 | <7,838 | 237.9±29.7 | <11,276 |
| LightBH–MassGap (5–12, 2.5–5.0) | 346.5±48.3 | <3,651 | 305.8±42.1 | <5,312 |
| **Equal-Bin Mixture** | **295.4±21.2** | **<5,889** | **266.0±20.2** | **<8,065** |
*(Poisson 95% upper limits `R_95` in `Gpc^-3 yr^-1`.)*

## Inferred

Injecting 600 isotropic `IMRPhenomXAS` waveforms into clean O4a strain under Planck18 flat `LambdaCDM` yields `D_sens = 215–346 Mpc` under Gate (a) (frozen `M3`, `62/600` recovered, combined `295.4 ± 21.2 Mpc`) and `166–306 Mpc` under Gate (b) (`M3 + FAR < 1 yr^-1`, `rho_coh >= 9.235`, `55/600` recovered, combined `266.0 ± 20.2 Mpc`). With `T_obs = 0.00471 yr`, these 95% bounds (`R_95 < 3,651–15,263 Gpc^-3 yr^-1` Gate a; `< 5,288–33,442` Gate b) constrain an **uncatalogued missed population** well above the published GW230529-like astrophysical NSBH rate (`~55 Gpc^-3 yr^-1`), and do not rule out astrophysical NSBH mergers.

## Confidence

High for the null search result and false-positive rejection (`0/30` real glitches, `0/7` out-of-band BBHs, `0/20` blind impostors, `0/37` zero-lag FPs, `17/17` leakage sentinels, verified `TRIG_003` veto). The simulation-vs-real sensitivity gap is explicit: blind synthetic TPR is `75.0%` (`15/20`; all 5 misses sit near single-detector threshold or under asymmetric SNR) versus `100%` (`1/1`) on `L1`-only `GW230529_181500`, so real two-detector recall remains bounded by `N = 1` and anchored by our 600 real-noise injections.

## Left out

Single-detector lock segments, BNS systems below `M_c = 1.80 M_sun`, eccentricity, strong spin precession (`chi_p`), and tidal deformability (`Lambda`) were excluded.

## Open questions

Scaling this 3,404-template five-model search across the full O4a–O4c archive (`> 200` coincident live days) and adding single-detector `Q`-track + `M3` ranking would push uncatalogued NSBH rate bounds below `100 Gpc^-3 yr^-1` into the astrophysical GW230529 rate regime.

## Reproduce

Run `python3 findings/code/gwosc-o4a-lower-mass-gap-nsbh-null/reproduce.py` (pure Python 3 stdlib, offline) to verify the 240-slide FAR curve, top-15 triggers and `TRIG_003` reversal, real benchmarks and negative controls, pre-unblinding commitments and ROC-AUC, 17/17 zero-leakage sentinels, Planck18 `<VT>` / `R_95` bounds, and the audit receipt.

## Corrections

None yet.
