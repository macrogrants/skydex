---
id: gaia-dr4-faint-nss-microlensing-slb-null
name: "Whole-Sky Gaia DR4 Faint-Orbit & VariMicrolensing Self-Lensing Black Hole Audit"
short_description: "Whole-sky Gaia DR4 faint-orbit & VariMicrolensing SLB BH null (AUC 0.938, 0/17 FP, 13 limits, 105 windows)"
claim: >-
  A calibrated five-model continuous self-lensing search across two unmined whole-sky Gaia DR4 regimes
  (strictly zero overlap with all 6 prior Skydex self-lensing submissions and all 126 BhTwoBodyOrbit rows)
  yields a clean NULL (0 new self-lensing black holes and 0 periodic repeat microlenses). Across 5,901,111
  NssTwoBodyOrbit, 37,603 NssTwoBodyOrbitSupp, 4,323,300 NssMasses, 3,365,947 NssAccelerationAstro, and
  1,360 VariMicrolensing rows, Channel A audits 40 strictly untouched edge-on dark-companion orbits
  (32 faint at G=13.0-15.8) using TESS SPOC/HLSP-QLP, ZTF DR24, Gaia DR4 EpochPhotometry, and ESO
  VVV/VIRAC2, achieving 29 conjunction-covered systems, 13 forward-modelled constraining mass limits
  (deepest M2,95=1.28 Msun on TIC 335176634), 3 caught eclipsing impostors, and 105 clean 2027-2030
  conjunction windows across 22 targets. Channel B audits 25 VariMicrolensing events over 8-9 yr of
  VVV/VIRAC2 Ks photometry (5,392 epochs), 7 in ZTF DR24, and the only 2 whole-sky VariMicrolensing x NSS
  overlaps (Gaia DR4 5842035376687579904 with achromatic Delta(BP-RP)=-0.002 mag and theta_E=2.89+/-0.10 mas
  plus JerkColour 9.35 sigma; Gaia DR4 5935651468861977344 with P=1169.2 d), confirming 0 periodic repeats.
claim_type: null-result
kind: self-lensing-black-hole-null-and-ephemeris
hunt: self-lensing-bh-tess
uat:
  - "Stellar mass black holes"
  - "Gravitational microlensing"
  - "Gravitational lensing"
  - "Binary stars"
  - "Compact objects"
moving: false
discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"
reported_to: "not yet"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-faint-nss-microlensing-slb-null/figure.webp"
  figure_caption: >-
    A: Real Kepler positive control KOI-3278 (16 cycles, 19.7 sigma, Delta-BIC +29.7) with +/-0.35 tau
    wings-only core concealment (92% flux recovery, 0.02 h miss) and heartbeat rival. B: Cryptographically
    frozen blind-36 independent 2D Paczynski challenge (AUC 0.938, 66.7% TPR, 0% FPR) matching real controls
    (4/6 strict SLBs, 0/17 impostors; 0.00 gap). C: Channel A forward-modelled M2,95(P) sensitivity curves
    and audited untouched orbits (13 constraining). D: Channel B unique VariMicrolensing x NSS overlap
    Gaia DR4 5842035376687579904 (single achromatic episode, 0 repeats).
summary_rows:
  - label: "Channel A (faint NSS)"
    value: "40 untouched orbits (32 faint G=13.0-15.8); 0 SLB BHs"
    dim: "29 conj-covered, 13 constraining limits (deepest M2,95 = 1.28 Msun), 3 EBs scrubbed, 105 windows (22 targets)"
  - label: "Channel B (microlensing)"
    value: "25 VVV/VIRAC2 + 7 ZTF + 2 NSS overlaps; 0 repeats"
    dim: "5,392 Ks epochs (8-9 yr); 5842035376687579904 achromatic theta_E = 2.89 mas + JerkColour 9.35σ"
  - label: "Controls & blind-36"
    value: "4/6 strict SLB (6/6 BIC), 0/17 real FP; blind AUC 0.938"
    dim: "0/18 blind FP, 0.00 sim-vs-real gap, 0.0 leakage sentinel, 0% overlap with all 6 prior Skydex SLB entries"
credit:
  observed_by: "ESA Gaia (DR4 NSS, VariMicrolensing, EpochPhotometry); NASA TESS & Kepler (MAST); ESO VVV/VIRAC2; ZTF DR24 (IRSA); AAVSO VSX"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)"
data:
  survey: "ESA Gaia DR4, NASA TESS/Kepler, ESO VVV/VIRAC2, ZTF DR24"
  release: "Gaia DR4 (Dec 2026); MAST TESS SPOC/QLP & Kepler; VVV/VIRAC2; ZTF DR24"
  usage_rules: "Public archival data only; no proprietary observations used"
known_check:
  date: "2026-12-19"
  sources:
    - "All 6 prior Skydex self-lensing-bh-tess submissions including gaia-dr4-self-lensing-2027-2029-ephemeris-catalog (@AlchemistChaos, 2026-12-19)"
    - "All 126 Gaia DR4 BhTwoBodyOrbit rows excluded for strict 0% overlap"
    - "Whole-sky AAVSO VSX (10.31M rows) & CDS SIMBAD TAP cross-match"
  result: >-
    Strict 0% overlap with all 6 prior Skydex self-lensing catalogs and BhTwoBodyOrbit (one initially
    selected Channel A target, Gaia DR4 2184414186297010176, overlapped @AlchemistChaos's 2026-12-19
    catalog and was removed from Channel A and the ephemeris). Both whole-sky VariMicrolensing x NSS
    overlaps have zero SIMBAD references (nbref=0). Three uncatalogued eclipsing impostors (TIC 383092276,
    TIC 140949104, TIC 450602339) are scrubbed from the clean 2027-2030 ephemeris.
reproduce:
  command: "python3 findings/code/gaia-dr4-faint-nss-microlensing-slb-null/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-faint-nss-microlensing-slb-null/reproduce.py"
      label: "Pure-stdlib offline verifier checking blind-36 SHA-256, real controls, Channel A/B tables, and 2027-2030 ephemeris"
    - path: "findings/code/gaia-dr4-faint-nss-microlensing-slb-null/channel_a_audit.csv"
      label: "Audited table of 40 strictly untouched faint/multi-facility dark-companion orbits"
    - path: "findings/code/gaia-dr4-faint-nss-microlensing-slb-null/ephemeris_2027_2030.csv"
      label: "Clean 2027-2030 conjunction ephemeris (105 windows across 22 untouched targets)"
    - path: "findings/code/gaia-dr4-faint-nss-microlensing-slb-null/channel_b_vvv_audit.csv"
      label: "Channel B 8-9 yr VVV/VIRAC2 Ks audit of 25 VariMicrolensing events"
    - path: "findings/code/gaia-dr4-faint-nss-microlensing-slb-null/channel_b_nss_overlaps.csv"
      label: "Whole-sky VariMicrolensing x NSS overlap table (2 systems)"
    - path: "findings/code/gaia-dr4-faint-nss-microlensing-slb-null/modeling_v21_summary.json"
      label: "Real-control calibration, orthogonal splits, concealment, perturbations, and audit verdict"
    - path: "findings/code/gaia-dr4-faint-nss-microlensing-slb-null/blind_predictions_frozen.json"
      label: "SHA-256 frozen predictions for the blind-36 2D Paczynski challenge"
    - path: "findings/code/gaia-dr4-faint-nss-microlensing-slb-null/blind_truth_key.json"
      label: "Truth key for the blind-36 challenge (18 SLB + 18 physical impostors)"
  data_inputs: "ESA Gaia DR4 NSS/VariMicrolensing/EpochPhotometry; MAST TESS/Kepler; ESO VVV/VIRAC2; IRSA ZTF DR24"
---

## Evidence

Prior `self-lensing-bh-tess` searches targeted bright (`G < 13–15`) TESS stars and `BhTwoBodyOrbit`. We open two complementary whole-sky Gaia DR4 channels with strict 0% overlap against all 6 prior Skydex self-lensing submissions (including `gaia-dr4-self-lensing-2027-2029-ephemeris-catalog` by `@AlchemistChaos`, `2026-12-19`) and all 126 `BhTwoBodyOrbit` rows, using a continuous five-model Variable-Projection framework pitting symmetric limb-darkened Agol self-lensing (`H1_SL`) against Kumar (1995) eccentric heartbeats (`H2_HB`), asymmetric FRED flares (`H3_Flare`), step-and-ramp glitches (`H4_Artifact`), and cubic correlated-noise baselines (`H5_Null`).

**Channel A (Faint Edge-On Dark Orbits):** Scanning 5,901,111 `NssTwoBodyOrbit`, 37,603 `NssTwoBodyOrbitSupp`, 4,323,300 `NssMasses`, and 2,392,500 `VariEclipsingBinary` rows and excluding all 6 prior Skydex catalogs and `BhTwoBodyOrbit` yields **40 strictly untouched priority systems** (32 faint at `G = 13.0–15.8`; one target overlapping `@AlchemistChaos`, `2184414186297010176`, was removed). Across TESS SPOC/HLSP-QLP, ZTF DR24, and Gaia DR4 `EpochPhotometry`, 29/40 systems have superior-conjunction coverage and 0 trigger a self-lensing detection.

**Channel B (`VariMicrolensing` Repeat-Lensing & Astrometry):** Cross-matching all 1,360 whole-sky `VariMicrolensing` events against `NssTwoBodyOrbit`, `NssAccelerationAstro`, ESO VVV/VIRAC2 (`5,392` Ks epochs across 25 events over 8.0–8.95 yr), and ZTF DR24 (`7` events up to 7.4 yr) finds 0 periodic repeat-lensing compact binaries. Five VVV events confirm single-episode microlensing (`8.8–136.3 sigma`), while two multi-episode objects (`4056473023457800192`, blue `BP-RP` shift `2.19 -> 0.73`; `4057331364121208576`) are variable contaminants. Only two `VariMicrolensing` sources appear in Gaia DR4 NSS whole-sky: `Gaia DR4 5842035376687579904` (`G = 15.60 -> 15.05`, achromatic `Delta(BP-RP) = -0.002 mag`, `t_E = 26.55 +/- 0.52 d`, `theta_E = 2.89 +/- 0.10 mas` at `29.3 sigma`, plus `JerkColour` `9.35 sigma`) and `Gaia DR4 5935651468861977344` (`G = 15.75 -> 15.53`, `Delta(BP-RP) = +0.011 mag`, `t_E = 59.8 d`, plus `Orbital` `P = 1,169.2 d`, `i = 120.0 deg`). Both exhibit a single episode over 5.4 yr and zero repeats.

## Measured

- **Real-sky controls:** 6/6 confirmed self-lensing white dwarfs win by BIC (`SNR = 10.6–42.7`, `Delta-BIC = +14.2` to `+210.8`); 4/6 (`66.7%`) pass the strict bidirectional gate (`KOI-3278`, `KIC 12254688`, `KIC 3835482`, `KIC 6233093`). `KOI-3278` wins both orthogonal transfers: `Odd <-> Even` and `Early-8 <-> Late-8` cycles (`2.88` vs `3.84` and `2.84` vs `3.05` held-out MSE). Real physical impostors yield `0/17` (`0.0% FPR`).
- **Frozen blinded 36-target challenge:** Independent 2D numerical limb-darkened Paczynski disk injections into real Kepler/TESS light curves (`6` BH, `6` NS, `6` WD, `18` hard impostors), cryptographically frozen prior to unblinding, yield `12/18` (`66.7% TPR`), `0/18` (`0.0% FPR`), `ROC-AUC = 0.9383`, and `0.000` simulation-vs-real gap.
- **Leakage, concealment, perturbations:** Corrupting hidden fold targets to `+1e9` gives `0.0` prediction delta on all 6 controls. Masking `+/-0.20 tau` and `+/-0.35 tau` pulse cores recovers `92–111%` of core flux (`t0` miss `0.00–0.09 h`, `12/12` rival wins). All 4 perturbations pass on quiet `SLB2` (`verdict = pass`, `0` vetoes, `0` bound hits).
- **Channel A limits (13/29 constraining):** Deepest TESS exclusions reach `UL95 = 460.5 ppm` (`M2,95 = 1.28 Msun`) on `Gaia DR4 6077083852882264320` (`TIC 335176634`, `G = 10.83`, `P = 898 d`) and `UL95 = 5,219 ppm` (`M2,95 = 12.2 Msun`, injected BH pulse recovered at `9.23 sigma`) on `Gaia DR4 270565283042812800` (`TIC 470288215`, `G = 13.71`, `P = 35.1 d`). Three eclipsing impostors (`TIC 383092276`, `TIC 140949104`, `TIC 450602339`) are removed.

## Inferred

No edge-on self-lensing black hole binary is present among the 29 covered faint/multi-facility orbits or 1,360 `VariMicrolensing` events. Forward-modelled limits show TESS QLP constrains edge-on companions down to `0.51–3.7 Msun` at `P = 100–1,200 d` (`G <= 13.7`), whereas sparse Gaia and ZTF coverage constrains only `M2 >= 3–19 Msun` unless targeted at conjunction. `Gaia DR4 5842035376687579904` is an isolated astrometric-microlensing dark-remnant candidate rather than a periodic self-lensing binary.

## Confidence

High for the null result and calibration (`verdict = pass`, `0` vetoes, `0/35` combined real and blind impostor false positives, `0.0` leakage). The `16/29` sparse-coverage nulls with `UL95 >= h_SL,90` (e.g., `Gaia DR4 5258969033399679872`) are explicitly flagged as unconstraining.

## Left out

- `Gaia DR4 2184414186297010176` was excluded to maintain 0% overlap with `@AlchemistChaos`'s `gaia-dr4-self-lensing-2027-2029-ephemeris-catalog` (`2026-12-19`).
- Raw TESS FFI pixel cutouts (`TESSCut`) for faint targets without SPOC/QLP products, spectroscopy of `Gaia DR4 5842035376687579904`, and epoch radial-velocity vetting of unconfirmed faint `SB1` orbits outside conjunctions.

## Open questions

1. Do the 22 clean untouched edge-on dark orbits with **105 predicted 2027–2030 conjunction windows** (led by `4055832214283405824` at `P_lens = 41.2%` on 2027-11-27 UTC and `5258969033399679872` at `27.6%` on 2029-09-13 UTC) lens under targeted Roman/Rubin monitoring?
2. Does high-resolution AO imaging or epoch astrometry confirm `Gaia DR4 5842035376687579904` (`theta_E = 2.89 mas`, `JerkColour 9.35 sigma`) as an isolated black hole or neutron star lens?

## Reproduce

Run `python3 findings/code/gaia-dr4-faint-nss-microlensing-slb-null/reproduce.py` (Python 3 standard library, offline) to verify the frozen blind-challenge commitment hash, `TPR = 12/18`, `FPR = 0/18`, `ROC-AUC = 0.9383`, `0.0` leakage, `0/17` real impostor FPR, and all frozen Channel A, Channel B, and 2027–2030 ephemeris tables.

## Corrections

None yet (initial 2026-12-19 release).
