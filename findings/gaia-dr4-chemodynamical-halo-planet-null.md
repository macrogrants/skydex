---
id: gaia-dr4-chemodynamical-halo-planet-null
name: "Gaia DR4 6D Chemodynamical Census of 12,282 Exoplanet Hosts: Zero Vetted Accreted Planets & Giant-Host BEB Trap"
short_description: "Gaia DR4 6D census of 12,282 planet hosts finds zero vetted accreted planets and exposes a giant-host BEB trap"
claim: "A 3-potential, 5-model Bayesian chemodynamical census of 12,282 Gaia DR4 6D exoplanet hosts (7,155 with high-resolution chemistry) yields zero confirmed accreted exoplanets (0/4,267) and zero surviving novel candidates (0/4) after physical transit vetting, refuting all four novel accreted giants plus prior-art benchmark EPIC 211106187 as a giant-host blended eclipsing-binary (BEB) and pulsating-giant false-positive trap; one faint extreme-halo dwarf (EPIC 201231940, G=18.08) remains an unverified open follow-up lead."
claim_type: null-result
kind: exoplanet-population-audit
hunt: extragalactic-origin-host-planets
status: null-result
moving: false
known_host: false
discovered_date: "2026-12-19"
discoverer: "@SinatrasC, with Paradigma Discovery Well"
uat:
  - "Exoplanets"
  - "Milky Way stellar halo"
  - "Galactic archaeology"
  - "Eclipsing binary stars"
  - "Stellar kinematics"
reported_to: "not yet"
label: "Gaia DR4 6D Accreted-Halo Exoplanet Census (Null Result & Giant-Host BEB Refutation)"
credit:
  observed_by: "ESA Gaia DR4, NASA Kepler/K2/TESS, SDSS/APOGEE DR17, GALAH DR3/DR4, LAMOST DR7, DESI DR1"
  measured_by: "Paradigma Discovery Well"
  found_by: "@SinatrasC, with Paradigma Discovery Well"
data:
  release: "Gaia DR4, NASA Exoplanet Archive (PSCompPars, KOI, K2, TOI), APOGEE DR17, GALAH DR3/DR4, LAMOST DR7, DESI DR1, SWEET-Cat"
  usage_rules: "Public archival survey releases; compact derived tables and offline verification scripts attached."
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-chemodynamical-halo-planet-null/figure.webp"
  figure_caption: "Six-panel census audit: (A) MWPotential2014 E_rel-L_z plane and (B) Toomre diagram for 10,952 clean 6D hosts; (C) [alpha/Fe]-[Fe/H] and [Al/Fe]-[Mg/Mn] chemical tagging showing Splash degeneracy without [Al/Fe]; (D) a/R* vs R* exposing the giant-host BEB trap; (E) 20:1 and 1:1 covariate-matched giant-planet and Gaia DR4 NSS companion rates; (F) unblinded real-sky vs synthetic blind-challenge ROC curves showing sim_vs_real_gap = +0.240."
summary_rows:
  - label: "6D planet-host census"
    value: "12,282 Gaia DR4 6D hosts (7,155 high-res spectra)"
    dim: "3 potentials × 5-model Bayesian chemodynamics; 0/4,267 confirmed accreted"
  - label: "Giant-host BEB trap"
    value: "0/4 novel + EPIC 211106187 refuted (10×–284× transit fail)"
    dim: "Raw halo giant-planet excess collapses under 20:1 matching (p = 0.347)"
  - label: "Sole open lead"
    value: "EPIC 201231940 (G = 18.08 K/M-dwarf, GSE orbit)"
    dim: "Clean K2 transit (SNR 12.7, 0 neighbors), Splash-degenerate without [Al/Fe]"
  - label: "Calibration & audit"
    value: "Joint blind AUC 1.000 (100% TPR, 0% FPR) · 0.0 leakage"
    dim: "Kin-only real vs synth gap +0.240 · audit PASS (0 vetoes)"
known_check:
  date: "2026-12-19"
  sources:
    - "ESA Gaia DR4 (gaia_source, astrophysical_parameters, NSS)"
    - "NASA Exoplanet Archive (PSCompPars, Kepler KOI, K2, TESS TOI)"
    - "ExoFOP, SIMBAD, OpenAlex, and arXiv (24 halo-planet papers, 2019-2026)"
    - "Skydex extragalactic-origin-host-planets hunt (9 prior findings; 747-entity deduplicated exclusion ledger)"
  result: "Zero overlap between the 4 audited novel accreted candidates (and 1 unverified dwarf lead) and the 747-entity exclusion ledger; prior-art K2 giant EPIC 211106187 was audited separately as a calibration benchmark."
reproduce:
  command: "python3 findings/code/gaia-dr4-chemodynamical-halo-planet-null/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-chemodynamical-halo-planet-null/reproduce.py"
      label: "Offline pure-stdlib script recomputing census totals, transit physics, exact Fisher p-values, Clopper-Pearson CIs, and blind metrics"
    - path: "findings/code/gaia-dr4-chemodynamical-halo-planet-null/vetted_candidates.csv"
      label: "Three-potential orbits, chemistry, model scores, transit physics, crowding, and vetting verdicts for 13 key systems"
    - path: "findings/code/gaia-dr4-chemodynamical-halo-planet-null/blind_unblind_summary.json"
      label: "Frozen prediction digests, 6 unblinded confusion matrices, subtype scores, and sim_vs_real_gap"
    - path: "findings/code/gaia-dr4-chemodynamical-halo-planet-null/population_20to1_summary.json"
      label: "Unmatched and 20:1 / 1:1 covariate-matched giant-planet and Gaia DR4 NSS companion rates with CIs and SMDs"
    - path: "findings/code/gaia-dr4-chemodynamical-halo-planet-null/modeling_diagnostics_summary.json"
      label: "5-fold CV bidirectional Kin<->Chem NLLs, zero-leakage sentinel check, perturbation stability, and detectability separations"
    - path: "findings/code/gaia-dr4-chemodynamical-halo-planet-null/modeling_experiment.json"
      label: "Sealed modeling-experiment bundle audited with zero vetoes and zero unconstraining nulls"
  data_inputs: "Public Gaia DR4 6D astrometry/RVS/NSS cross-matched with NASA Exoplanet Archive host tables and APOGEE DR17, GALAH DR3/DR4, LAMOST DR7, DESI DR1, and SWEET-Cat."
---

## Evidence

Cross-matching 13,779 NASA Exoplanet Archive confirmed, Kepler, K2, and TESS hosts against Gaia DR4 yields 13,747 astrometric matches, 12,282 complete 6D orbits (10,952 non-false-positive hosts with parallax SNR >= 5), 7,155 hosts with high-resolution spectroscopy, and 2,219 with clean `[Mg/Mn]` and `[Al/Fe]` abundances. Each host was classified across three Galactic potentials (`MWPotential2014`, `McMillan17`, `PriceWhelan22`) using a five-model Bayesian chemodynamical mixture separating thin disk (`M0`), thick disk (`M1`), heated in-situ Splash (`M2`), accreted halo (`M3`: GSE, Sequoia, Helmi, Thamnos, Wukong), and astrometric/RV error impostors (`M4`), deduplicated against a 747-entity prior-art ledger.

The census finds **zero confirmed accreted exoplanets (`0/4,267` confirmed 6D hosts)** and **zero surviving novel accreted candidates (`0/4`)** after physical transit vetting. All four novel accreted candidates (`KIC 5858919`, `EPIC 215381481`, `EPIC 204276894`, `KIC 9292100`) and prior-art giant `EPIC 211106187` fail transit geometry and crowding checks.

## Measured

Two hash-frozen blind challenges were scored prior to unblinding: 100 real APOGEE DR17 + Gaia DR4 stars (50 accreted vs 50 in-situ Splash/thick disk) and 60 synthetic stars including 10 parallax/RV error impostors. Joint chemodynamical scoring achieved `AUC = 1.000`, `TPR = 1.000`, and `FPR = 0.000` on both sets (rejecting 10/10 impostors), matching chemistry-only (`AUC = 1.000`). In the kinematics-only regime—where hosts lacking `[Al/Fe]` operate—real-sky `TPR = 0.600` (`FPR = 0.020`, `AUC = 0.972`) trailed synthetic `TPR = 0.840` (`FPR = 0.029`, `AUC = 0.961`), giving `sim_vs_real_gap = +0.240`. Five-fold cross-validation over 2,034 hosts verified zero sentinel leakage (`max_abs_prediction_delta = 0.0`) and bidirectional transfer wins (`Kin -> Chem` NLL `-3.736` vs `-3.581`; `Chem -> Kin` `-2.595` vs `-1.989`).

Transit vetting refuted all five accreted giant hosts:
- **`KIC 5858919` (`KOI-8109.01`, Sequoia, `ΔBIC = +26.73`):** Pulsating LPV giant (`R_* = 82.0–183.0 R_sun`, `60.5%` peak-to-peak Kepler variation); `T_14 = 3.20 hr` is `284×` shorter than expected (`909.2 hr`; `ρ_tr/ρ_* = 1.98×10^7`), with `a/R_* = 0.866 < 1` at the bolometric bound and 1 BEB neighbor within `16"`.
- **`EPIC 215381481.01` (Helmi, `ΔBIC = +3.24`):** Giant (`R_* = 39.4–66.0 R_sun`, `P = 0.533 d`) with `a/R_* = 0.066` (`15×` inside star), `4.50σ` odd-even mismatch, and 15 BEB-capable Gaia neighbors within `16"` (73 within `30"`).
- **`EPIC 204276894.01` (GSE, `ΔBIC = -0.03`):** LPV giant (`R_* = 45–91 R_sun`, `P = 1.957 d`) with `a/R_* = 0.073`, vanishing in EVEREST (`SNR = 1.3`), and a `5.43σ` centroid shift.
- **`KIC 9292100` (`KOI-5652.01`, GSE, `ΔBIC = -1.64`):** Gaia DR4 proves a giant (`R_* >= 5.90 R_sun`), giving a `10×` duration deficit (`5.02` vs `50.01 hr`; `ρ_tr/ρ_* = 988`), 6 BEB neighbors within `16"`, and `rv_outlier_prob = 0.75`.
- **`EPIC 211106187.01` (prior-art Sequoia giant, `[Al/Fe] = -0.41`, `ΔBIC = +39.84`):** Fails transit physics (`T_14 = 1.92` vs `34.74 hr`, `18×` short; `R_p = 37 R_earth`; 1 BEB neighbor).

Among audited halo dwarfs, `EPIC 212207368` (flat K2 light curves) and `EPIC 211064647` (`13.7 km/s` SB1 RV variation, `[Al/Fe] = +0.19`) are refuted, and `KIC 12007270` is an in-situ Splash host (`ΔBIC = -9.73`). Only `EPIC 201231940.01` (`G = 18.08` K/M-dwarf, `0` Gaia neighbors within `30"`, `RUWE = 0.998`, `P = 0.573 d`, EVEREST `SNR = 12.67`, GSE orbit `v_Toomre = 459 km/s`, `e = 0.977`) survives photometric vetting, but DESI `[α/Fe] = +0.444` at `[Fe/H] = -0.974` makes it Splash-degenerate (`ΔBIC_joint = -8.12`), leaving it strictly an unverified open lead.

## Inferred

Magnitude-limited spectroscopic and Gaia RVS surveys preferentially reach distant luminous halo giants (`R_* = 6–91 R_sun`), where blended dwarf eclipsing binaries and pulsations inside `12–20"` Kepler/K2 apertures masquerade as accreted giant-planet hosts—a **Giant-Host False-Positive Trap**. This artifact explains the raw giant-planet excess (`R_p >= 6 R_earth`): unvetted accreted (`6/6 = 100%`) and kinematic-halo (`18/23 = 78.3%`) fractions exceed raw thin-disk hosts (`49.3%`, `p = 0.014` and `0.006`), but collapse after 20:1 matching on distance, `G`, `T_eff`, `log g`, and survey (`p = 0.347` and `0.183`). Conversely, 1:1 matched thick/Splash versus thin-disk hosts (`N = 751` pairs) show modest Gaia DR4 NSS outer-companion suppression (`19.0%` vs `24.0%`, `p = 0.0237`), whereas halo NSS rates (`15.4%`, `14.3%`) remain sample-limited (`p = 0.18–0.24`).

## Confidence

High confidence in the null result (`0/4,267` confirmed; `0/4` novel survivors) and giant-host refutations, backed by 3-potential invariance, zero leakage, `3.91σ–5.57σ` forward-modelled `M3`-vs-`M2` separations across all five substructures, and `10×–284×` transit-physics failures. Confidence in intrinsic halo NSS suppression is low given small clean halo counts (`N = 7–26`).

## Left out

Raw FITS light curves, multi-gigabyte survey tables, 1,436 TESS false-positive-only hosts (`toi_only_fp`), and 1,497 master hosts lacking complete 6D Gaia DR4 kinematics (mostly faint Kepler/K2 stars without RVs).

## Open questions

1. Does `8 m`-class spectroscopy measuring `[Al/Fe]` and `[Mg/Mn]` place `EPIC 201231940` (`G = 18.08`) in accreted GSE or in-situ Splash, and do high-cadence transits exclude a grazing `2P = 1.146 d` binary?
2. Will deeper dwarf-targeted surveys (Roman, PLATO, Rubin) paired with `[Al/Fe]` spectroscopy uncover the first vetted accreted dwarf-host planet?

## Reproduce

Run `python3 findings/code/gaia-dr4-chemodynamical-halo-planet-null/reproduce.py` (pure Python 3 stdlib, offline, `< 2 s`) to independently recompute all census counts, transit-physics refutations, exact Fisher p-values, Clopper-Pearson 95% CIs, blind confusion matrices, and sealed modeling commitments.

## Corrections

- 2026-12-19: Initial submission of the 12,282-host Gaia DR4 chemodynamical census, giant-host BEB refutation, and 20:1 matched population audit.
