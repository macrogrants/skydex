---
id: gaia-dr4-misaligned-usp-hj-outer-giants
name: "WASP-64 + TOI-1937 A"
claim_type: new discovery
batch_count: 2
kind: exoplanet
hunt: hot-jupiter-outer-giant-companions
status: candidate
short_description: "Bipolar HJ companion architecture (84x stellar desert, 2.15x metal-rich) plus USP companions WASP-64 & TOI-1937 A"
claim: "An 872-host ESA Gaia DR4 astrometric census of confirmed hot Jupiters and hot-Neptune-desert hosts versus 17,340 20:1 (log plx, G, BP-RP, |b|)-matched field controls uncovers a bipolar companion architecture: an 84x inner stellar-binary desert at 1-15 AU (0.12% vs. 10.13%, p = 2.3e-35) paired with a 1.68x planetary (<13 M_J) outer-giant excess (3.78% vs. 2.25%, p = 0.0056; 2.15x odds ratio at [Fe/H] >= +0.15, p = 0.0037) and a 2.00x wide-binary excess around misaligned hot Jupiters (16.7% vs. 8.3%, p = 0.029). Uniform 5-model continuous raw 66-month 1D-AL epoch modeling across 505 hosts and controls rules out a >+20% global misaligned-vs-aligned massive-giant (5-13 M_J, 2-7 AU) excess at 95.5% CL (2,520 real-epoch injections; N=40 blinded ROC-AUC = 0.9875, 0/20 blind FP, 0/93 real-sky neg FP), notes an 8.4x cool-star (<6250 K) misaligned hint (p = 0.055), and yields two zero-overlap ultra-short-period hot-Jupiter discoveries: planetary-regime companion WASP-64 (P_b = 1.57 d; M_2 = 6.01 +2.95/-1.06 M_J, 92.7% <= 13 M_J; pre-refocus OOS +30.9) and substellar/planet-brown-dwarf-boundary inner third body TOI-1937 A (P_b = 0.95 d in 1,053 AU binary; M_2 = 13.18 +6.34/-2.26 M_J, 45.7% <= 13 M_J, 85.0% <= 20 M_J; off-PA dBIC = +26.5)."
discovered_date: "2026-12-19"
discoverer: "@SinatrasC, with Paradigma Discovery Well"
moving: false
coords:
  ra_deg: 101.114922
  dec_deg: -32.858388
identifiers:
  - "WASP-64"
  - "TIC 52640302"
  - "Gaia DR4 5583523425437258240"
  - "TOI-1937 A"
  - "TIC 268301217"
  - "Gaia DR4 5489726768531119616"
uat:
  - "Astrometry"
  - "Hot Jupiters"
  - "Extrasolar gaseous giant planets"
  - "Exoplanet dynamics"
  - "Exoplanet migration"
reported_to: "not yet"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-misaligned-usp-hj-outer-giants/figure.webp"
  figure_caption: "A: Whole-sky Gaia DR4 bipolar companion architecture and Kozai-Lidov obliquity test (84x inner stellar desert, 1.68x planetary excess, 2.15x super-metal-rich excess, 8.4x cool-star misaligned hint, and 2.00x misaligned wide-binary excess vs. 20:1 matched controls). B: WASP-64 (USP P_b = 1.57 d) 96-transit 1D-AL residual curve split by FoV1 (blue) and FoV2 (red) with M1_7p, M2_circ (6.0 M_J, 3.2 AU), 2018-12-03 refocus line, and concealed 1.5-yr tail (dlnL = +34.3). C: TOI-1937 A (USP P_b = 0.95 d) 76-transit 1D-AL curve with M2_circ (6.3 yr, 13.2 M_J), concealed 1.0-yr tail (+15.5), and off-PA blend veto (+26.5). D: Calibrated 1D-AL completeness contours (2,520 real-epoch injections) with WASP-64 and TOI-1937 A M_min(r) loci and M2_circ posteriors."
summary_rows:
  - label: "Bipolar HJ Architecture"
    value: "84x stellar desert (p=2.3e-35); 1.68x/2.15x plan. excess"
    dim: "872 hosts vs. 17,340 20:1 matched field controls; 2.00x misaligned wide binaries (p=0.029)"
  - label: "Kozai-Lidov Bound"
    value: "Delta_f(5-13 M_J) <= +19.4% (95.5% CL); 8.4x cool hint"
    dim: "No stark all-host obliquity dichotomy; Kraft-break Teff < 6250 K 1D-AL split 3/31 vs. 1/87 (p=0.055)"
  - label: "WASP-64 (USP 1.57 d)"
    value: "M_2 = 6.01 +2.95/-1.06 M_J (92.7% <= 13 M_J), 3.2 AU"
    dim: "96 transits, cos_FoV=+0.894, 1.5-yr conceal +34.3, pre-refocus OOS +30.9, 44 RVS epochs (0 SB2)"
  - label: "TOI-1937 A (USP 0.95 d)"
    value: "M_2 = 13.18 +6.34/-2.26 M_J (planet/BD boundary), 3.5 AU"
    dim: "Inner third body in 1,053 AU binary; 2.48\" B gravity ~10^3x too weak; off-PA dBIC=+26.5; ~19 s LTT TTV"
credit:
  observed_by: "ESA Gaia (DR4 TAP, EPOCH_ASTROMETRY & EPOCH_PARAMETERS_RVS_SINGLE); NASA Exoplanet Archive; TEPCat"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)"
data:
  survey: "ESA Gaia DR4; NASA Exoplanet Archive; TEPCat"
  release: "Gaia DR4 (Dec 2026); NASA Exoplanet Archive ps & pscomppars (Dec 2026); TEPCat obliquity catalog"
  usage_rules: "Public archival data only; no proprietary observations used"
known_check:
  date: "2026-12-19"
  sources:
    - "All live Skydex exoplanet submissions as of 2026-12-19"
    - "ESA Gaia DR4 gaia_source, nss_acceleration_astro, nss_two_body_orbit, nss_masses, nss_resolved_pair, all_source_rvs"
    - "NASA Exoplanet Archive, TEPCat, VizieR WDS, SIMBAD Sesame, Bonomo+2017, Knutson+2014, Ngo+2015/2016, Bryan+2016, Gillon+2013, Yee+2023, Jankowski+2025"
  result: "Zero overlap (0/2 hosts) with all live Skydex submissions and prior RV/imaging/astrometric outer-companion catalogs. Gillon+2013 and Bonomo+2017 report no outer companion or RV trend for WASP-64; Yee+2023 and Jankowski+2025 document the 2.48 arcsec (1,053 AU) wide stellar companion TOI-1937 B but report zero inner third body or RV drift."
reproduce:
  command: "python3 -I findings/code/gaia-dr4-misaligned-usp-hj-outer-giants/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-misaligned-usp-hj-outer-giants/reproduce.py"
      label: "Pure-stdlib offline verifier recomputing Fisher tests, 1D-AL GLS fits, FoV1<->FoV2 transfer, pre-refocus & off-PA stress tests, sentinel, and frozen digests"
    - path: "findings/code/gaia-dr4-misaligned-usp-hj-outer-giants/transits_flagship.csv"
      label: "Frozen 172-transit Gaia DR4 1D-AL epoch astrometry for WASP-64 (96) and TOI-1937 A (76)"
    - path: "findings/code/gaia-dr4-misaligned-usp-hj-outer-giants/catalog.csv"
      label: "Catalog of both discoveries, 22 real positive controls, 6 vetoed impostors, and 3 control summary groups"
    - path: "findings/code/gaia-dr4-misaligned-usp-hj-outer-giants/summary_tables.json"
      label: "Population statistics, 2,520-injection completeness grid, 95% CL bounds, bootstrap posteriors, and physical stress metrics"
    - path: "findings/code/gaia-dr4-misaligned-usp-hj-outer-giants/blind_scores_FROZEN.json"
      label: "Frozen blinded scores for the N=40 independent-generator synthetic challenge"
    - path: "findings/code/gaia-dr4-misaligned-usp-hj-outer-giants/modeling_experiment.json"
      label: "Sealed modeling-experiment/v1 audit bundle for the 5-model 1D-AL discovery pipeline"
    - path: "findings/code/gaia-dr4-misaligned-usp-hj-outer-giants/modeling_audit_receipt.json"
      label: "Machine-audited verification receipt (verdict: pass, vetoes: [])"
  data_inputs: "ESA Gaia DR4 TAP & DataLink (EPOCH_ASTROMETRY, EPOCH_PARAMETERS_RVS_SINGLE); NASA Exoplanet Archive; TEPCat"
---

## Evidence

- **Whole-sky bipolar architecture:** Matching `872/874` hot Jupiter (`816`) and hot-Neptune-desert (`56`) hosts against `17,340` 20:1 `(log plx, G, BP-RP, |b|)`-matched Gaia DR4 controls reveals two opposite regimes. At `1–15 AU`, hot Jupiters show an **84x inner stellar-binary desert** (`1/816 = 0.12%` vs. `1,643/16,220 = 10.13%`, `p = 2.3e-35`), paired with a **1.68x planetary (`<13 M_J`) excess** (`33/872 = 3.78%` vs. `391/17,340 = 2.25%`, `p = 0.0056`), strengthening to a **2.15x odds ratio** (`2.09x` rate ratio) for `[Fe/H] >= +0.15` hosts (`19/339 = 5.61%` vs. `182/6,780 = 2.68%`, `p = 0.0037`). At wide separations (`nss_resolved_pair`), misaligned hot Jupiters show a **2.00x wide-binary excess** (`12/72 = 16.67%` vs. `120/1,440 = 8.33%`, `p = 0.029`).
- **Kozai-Lidov obliquity test:** Uniform 5-model raw 66-month 1D-AL fits (`M0` 5p, `M1` 7p/9p, `M2` 3D Keplerian `0.5–12 yr`, `M3` `2psi+3psi` harmonics + `delta_FoV`, `M4` Student-t jitter) across `505` hosts and controls find no stark global misaligned-vs-aligned dichotomy (`3/71` vs. `2/122` at `<13 M_J`, `p = 0.36`). Over `2,520` real-epoch injections (`1–13 M_J, 1.5–10 AU`), a `> +20%` massive (`5–13 M_J, 2–7 AU`) misaligned excess is ruled out at **95.5% CL** (one-sided 95% bound `+19.4%`). Below the Kraft break (`Teff < 6250 K`), misaligned hosts show a suggestive **8.4x** excess (`3/31 = 9.68%` vs. `1/87 = 1.15%`, `p = 0.055`), absent above `6250 K` (`0/40` vs. `1/35`).
- **Zero-overlap USP discoveries:** Excluding prior Skydex and literature accelerators leaves two ultra-short-period hot-Jupiter companions passing every competing-model, bidirectional `FoV1 <-> FoV2`, `Even <-> Odd`, jackknife, and physical-stress test.

## Measured

| Host (`Gaia DR4`) | USP (`P_b`, `d`) | `dBIC (M0/M3/M4)` | `a` (`S/N`) | `FoV1<->2` (`cos`) | `M_min(3/5 AU)` | `M2_circ` Posterior (`16–84%`) |
|---|---|---:|---:|---:|---:|---|
| **WASP-64** (`5583523425437258240`) | `1.57 d`, `370 pc` | `+24.6/+42.2/+29.3` | `0.0251` (`5.9s`) | `+8.3/+3.2` (`0.894`) | `2.22 / 6.17 M_J` | `6.01 +2.95/-1.06 M_J`, `3.20 AU` (`92.7% <= 13 M_J`) |
| **TOI-1937 A** (`5489726768531119616`) | `0.95 d`, `424 pc` | `+39.3/+59.2/+43.2` | `0.0450` (`8.2s`) | `+0.3/+9.3` (`0.980`) | `4.55 / 12.65 M_J` | `13.18 +6.34/-2.26 M_J`, `3.47 AU` (`45.7% <= 13 M_J`) |

- **WASP-64 physical & refocus tests:** `M1_7p` beats a pure `2018-12-03` refocus step by `dBIC = +10.4` (`+14.7` vs. `Step+FoV`), predicts the concealed final `1.5 yr` (`dlnL = +34.3`), and when fit strictly before `2018-12-03` (`75` transits) blindly predicts post-refocus transits (`dlnL = +30.9`, cutting RMS from `0.055` to `0.026 mas`). Forty-four Gaia DR4 RVS epochs (`0` SB2) set a `3-sigma` slope ceiling of `1,396 m/s/yr`, excluding close stellar companions `< 5 AU` while remaining consistent with the `6.0 M_J` planetary orbit.
- **TOI-1937 A third-body stress tests:** Although `TOI-1937 A` has a `2.48"` (`1,053 AU`) companion `TOI-1937 B`, gravity from `B` (`<= 0.55 M_sun`) is **`987–1,357x` too weak** to produce the observed `0.045 mas/yr^2` acceleration, and the acceleration vector lies `100.7 deg` from `A->B`. Dropping all `25` transits within `30 deg` of `PA(A->B)` preserves the acceleration cleanly (`51` off-PA transits, `dBIC = +26.5`, `a = 0.0429 mas/yr^2`), and joint PA-blend marginalization yields `dBIC = +41.5`. The `M2_circ` fit (`P = 6.2 yr`) predicts the concealed final `1.0 yr` (`dlnL = +15.5`, RMS `0.045` vs. `0.077 mas`), whereas parabolic `M1_7p` turns over (`dlnL = -1.7`), pointing to orbital curvature.

## Inferred

Hot Jupiters require inner disks cleared of `1–15 AU` stellar binaries (`84x` desert) while favoring metal-rich outer giant formation (`2.15x` at `[Fe/H] >= +0.15`). The bounded global obliquity contrast, `2.00x` misaligned wide-binary excess, and cool-star Kraft-break hint favor mixed migration channels (wide-binary Kozai-Lidov, planet-planet scattering, and tidal realignment). `WASP-64` hosts a clean planetary-regime outer giant (`92.7% <= 13 M_J`), whereas `TOI-1937 A` hosts a **substellar / planet–brown-dwarf boundary inner third body** (`45.7% <= 13 M_J`, `85.0% <= 20 M_J`) inside a `1,053 AU` hierarchical triple.

## Confidence

- **Blinded synthetic benchmark (`N = 40`, frozen prior to unblinding):** `ROC-AUC = 0.9875`, `TPR = 12/20 (60.0%)`, `FPR = 0/20 (0.0%)` across scan-angle blends (`0/7`), FoV/refocus jumps (`0/5`), Student-t jitter (`0/4`), and 2-transit glitches (`0/4`); `+10^4 mas` `FoV2` leakage sentinel `= 0.0` on both discoveries.
- **Real-sky controls & sim-vs-real gap:** Recovers `9/22 (40.9%)` known outer-giant hosts (`9/15 = 60.0%` among NSS-detectable hosts) with `0/93 (0.0%)` false positives (`0/80` quiet controls + `0/13` wide/optical-pair impostors). Lower real-sky TPR reflects known RV giants below Gaia DR4's mass floor.
- **Machine modeling audit:** Sealed experiment bundle passes every `competing-model` gate (`verdict: pass`, `vetoes: []`).

## Left out

- **Vetoed impostors:** High-`dBIC` hosts failing blend or outlier gates (`BD-14 3065 A`, `tau Boo`, `Kepler-497`, `KOI-984`, `HAT-P-27`, `K2-29`) are excluded and tabulated in `catalog.csv`.
- **Prior-art overlaps:** Sixteen previously published Skydex or literature accelerators were excluded prior to discovery promotion.

## Open questions

- **Falsifiable TOI-1937 A Roemer LTT TTV test:** The `M2_circ` inner third body (`a_0 = 0.094 mas`, `P = 6.2 yr`) induces a `~19 s` semi-amplitude (`~38 s` peak-to-peak) light-travel-time transit timing variation on `TOI-1937 A b`, testable against ongoing tidal-decay timing baselines (Jankowski et al. 2025).
- **RV & AO follow-up:** Precision RV monitoring and high-contrast imaging of `WASP-64` and `TOI-1937 A` will break the remaining `M_2–a` degeneracy and pin down whether `TOI-1937 A`'s inner companion sits just below or above `13 M_J`.

## Reproduce

```bash
python3 -I findings/code/gaia-dr4-misaligned-usp-hj-outer-giants/reproduce.py
```

## Corrections

None yet (initial 2026-12-19 submission).
