---
id: gaia-dr4-metalpoor-halo-ultrawide-siblings-null
name: "Gaia DR4 Metal-Poor Halo Ultra-Wide (1–15 pc) Unbound Sibling Null Limit"
short_description: "All-sky Gaia DR4 + high-res spectroscopy null limit on unbound 1–15 pc metal-poor halo siblings (f_star < 8.92e-5)"
claim: "An all-sky five-model Bayesian chemodynamical search of 289,583 globular-cluster-excised metal-poor halo stars in ESA Gaia DR4 ([M/H] < -0.9, v_Toomre > 120 km/s) plus 71,314 metal-poor spectra across GALAH DR4, APOGEE DR17, DESI DR1 MWS, and LAMOST DR12 MRS finds zero unbound dissolving conatal halo sibling pairs at 1–15 pc (0/64 field candidates; 0/33 at s_proj >= 1 pc; 4/25 = 16.0% chemical twins vs 21.5% random halo, Fisher p = 0.817). Forward-modelled 500-injection completeness (23.2% all-halo, N_eff = 67,183; 62.2% within 1 kpc) sets calibrated 95% CL upper limits of f_pair < 4.46e-5 (f_star < 8.92e-5, or <0.0089% of metal-poor halo stars), validated by a cryptographically frozen blind challenge (ROC-AUC = 0.9789, 23/30 TPR, 0/30 FPR), real-sky controls (ROC-AUC = 0.9667, 11/15 TPR, 0/25 FPR), blind recovery of 22 published metal-poor wide binaries plus 77/103 globular-cluster pairs, and three actionable Gaia DR4 systematics."
claim_type: null-result
status: confirmed
kind: halo-siblings-null-limit
label: "Null limit · Gaia DR4 metal-poor halo"
moving: false
hunt: gaia-stellar-common-origins
uat:
  - "Milky Way stellar halo"
  - "Halo stars"
  - "Wide binary stars"
  - "Globular star clusters"
  - "Chemical abundances"

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/figure.webp"
  figure_caption: "Six-panel summary of the all-sky Gaia DR4 + four-archive spectroscopic search for unbound 1–15 pc metal-poor halo siblings: (A) 6D phase space (s_proj vs common-distance dv_3D) showing 103 globular-cluster controls, 22 published and 4 blended-NSS M1 bound binaries (<0.19 pc), 33 low-|b| M4 plane impostors, parallax-inflation vectors for exact-6D pairs, and the empty M2 zone; (B) chemical-twin fraction (|d[M/H]| < 0.10) vs separation showing zero field excess (16.0%, Fisher p = 0.817 vs 21.5% random halo) versus >20x contrast in GALAH DR4 (55.2%) and APOGEE DR17 (55.6%) GC controls; (C) extinction-corrected CMD forensics separating clean M1 benchmarks from heavily reddened plane impostors (A_G up to 5.2 mag) and blended NSS pairs; (D) backward vs forward 6D RK4 orbits (McMillan17 solid, MWPotential2014 dashed) showing top 1–15 pc field pairs converging in +t or staying >2.7 pc versus an injected M2 sibling plunging below 0.5 pc; (E) pre-unblind frozen blind challenge (AUC = 0.979) and real-sky control (AUC = 0.967) ROC curves with 0/30 impostor false positives; (F) 500-injection completeness C_M2(d), calibrated 95% CL upper limits f_star,95 across 1–15 pc, and the Gaia DR4 rv_chisq_pvalue false-positive systematic."

summary_rows:
  - label: unbound 1–15 pc siblings
    value: "0 / 64 field (0 / 71,314 spec)"
    dim: "0/33 s_proj >= 1 pc win M2 · 4/25 (16.0%) twins vs 21.5% halo (p = 0.817)"
  - label: 95% CL upper limit
    value: "f_star < 8.92e-5 (<0.0089%)"
    dim: "f_pair < 4.46e-5 · C_M2 = 23.2% all-halo (N_eff = 67,183; 62.2% d < 1 kpc)"
  - label: blind & real controls
    value: "AUC 0.979 blind · 0.967 real"
    dim: "23/30 & 11/15 TPR · 0/30 & 0/25 FPR · 22 known M1 + 77/103 GC recovered"
  - label: DR4 systematics
    value: "rv_chisq FP 63.4% · 33/33 plane"
    dim: "Use rv_renormalised_gof > 4 (11.5%) · 4 sub-arcsec NSS pairs blended"

reproduce:
  command: "python3 findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/reproduce.py"
      label: "Pure Python 3 stdlib offline verifier recomputing Fisher tests, Poisson 95% CL limits, ROC-AUCs, and all headline assertions"
    - path: "findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/field_candidates_64.csv"
      label: "Frozen five-model chemodynamical, orbital, and impostor-flag table for all 64 GC-excised field metal-poor halo candidate pairs"
    - path: "findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/chemical_twin_vs_sep.csv"
      label: "Separation-binned chemical-twin fractions, Clopper-Pearson/Wilson 95% CIs, and Fisher exact p-values across field and GC cohorts"
    - path: "findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/blind_and_real_controls_summary.json"
      label: "Frozen blind synthetic challenge (N = 60, 4 impostor classes) and real-sky control (N = 40) predictions and truth labels"
    - path: "findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/injection_recovery_limits.json"
      label: "Whole-sky Gaia DR4 sample funnel, 4-archive spectroscopic totals, 100x shuffled null, and 500-injection completeness and 95% CL limit grid"
    - path: "findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/prior_art_and_forensics_summary.json"
      label: "Prior-art audit of 26 M1 wide binaries and 7 top 1–15 pc pairs, live ESA DR4 CMD/orbit forensics, leakage/perturbation checks, and rv_chisq_pvalue calibration"
  repo: null
  data_inputs: "ESA Gaia DR4 whole-sky GaiaSourceWithRv (84,325,724 stars), ApRvs, ApChem, ApXp, AllSourceRvs, NssTwoBodyOrbit, NssAccelerationAstro, NssResolvedPair, VariSummary, and Dr3Neighbourhood; GALAH DR4, APOGEE DR17, DESI DR1 MWS, and LAMOST DR12 MRS; Baumgardt & Vasiliev (2021) 165/237 MW globular clusters and 221 galstreams."

credit:
  observed_by: "ESA Gaia (DR4), GALAH (DR4), SDSS APOGEE (DR17), DESI (DR1 MWS), and LAMOST (DR12 MRS)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted 5-model Bayesian chemodynamical audit; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted null-limit derivation and independent validation; not human peer-reviewed)"

data:
  survey: "ESA Gaia DR4, GALAH DR4, APOGEE DR17, DESI DR1 MWS, and LAMOST DR12 MRS"
  release: "Gaia DR4, GALAH DR4, SDSS DR17, DESI DR1, LAMOST DR12"
  usage_rules: "All astrometric and spectroscopic archival datasets are public open-access products; Gaia DR3 34-month astrometry was deduplicated against Gaia DR4 66-month solutions"

known_check:
  date: "2026-12-19"
  sources:
    - "El-Badry et al. (2021), Hwang et al. (2022), Tian et al. (2020), Hartman & Lepine (2020), Oh et al. (2017), Lim et al. (2021), and WDS wide-binary catalogs via VizieR"
    - "Baumgardt & Vasiliev (2021) 237 MW globular clusters, 221 galstreams, and 32 Ibata et al. (2021) streams"
    - "Live ESA Gaia DR4 archive (10 tables including dr3_neighbourhood and nss_resolved_pair) and all prior Skydex gaia-stellar-common-origins entries"
  result: "0/64 field candidates survive M2; among 26 M1 bound metal-poor halo wide binaries (<0.19 pc), 22/26 match published wide-binary catalogs (21 El-Badry+21/Hwang+22, 17 Tian+20, 19 Hartman+20) and the remaining 4/26 are already catalogued in gaiadr4.nss_resolved_pair as blended 0.23–0.32 arcsec pairs (0 novel unblended wide binaries). All 7 top 1–15 pc field pairs are uncatalogued low-latitude plane impostors."

reported_to: "not yet"
---

## Evidence

- **All-sky Gaia DR4 & spectroscopic sweep:** From `84,325,724` Gaia DR4 RV stars (`33,819,490` clean 6D), we select `293,927` metal-poor halo stars (`[M/H] < -0.9`, `v_Toomre > 120 km/s`; `289,583` outside `165` Baumgardt globular clusters) plus `71,314` clean `[Fe/H] < -1.0` spectra (`10,114` GALAH DR4, `23,068` APOGEE DR17, `3,553` DESI DR1 MWS, `34,579` LAMOST DR12 MRS). Globular clusters dominate raw pairs: `483/499` (`96.8%`) of `exact_6d` and `10,466/10,497` (`99.7%`) of `proj_plx_compatible` pairs lie inside `12` known clusters.
- **Zero unbound `1–15 pc` field halo siblings:** Our continuous five-model Bayesian/`ΔBIC` pipeline (`M0` chance halo, `M1` bound binary `<1 pc`, `M2` unbound `1–15 pc` sibling in `McMillan17` and `MWPotential2014`, `M3` `237` GCs and `221` `galstreams`, `M4` parallax/plane/binary/blended impostor) yields **`0/64` field `M2` survivors** (`0/33` at `s_proj >= 1 pc`; `0` direct-spectroscopy halo pairs). All `8/8` field `exact_6d` pairs with `s_3D >= 1 pc` are tight projected wide binaries (`s_proj = 0.001–0.176 pc`) stretched radially by parallax error (`0` at `1–15 pc` projected separation vs `0.11 ± 0.31` in `100×` shuffled nulls).
- **Chemical-twin test & validation:** Field `1–15 pc` pairs show `4/25` (`16.0%`, Fisher `p = 0.817`) with `|Δ[M/H]| < 0.10` (`0/8` with `|Δ[α/Fe]| < 0.08`) vs `329/1,530` (`21.5%`) random halo controls, while GC controls reach `55.2%` (GALAH DR4) and `55.6%` (APOGEE DR17), `>20×` random high-res halo controls (`2.7%`). A pre-unblind frozen blind challenge (`N = 60`, independent triaxial-halo + MN-disk + Plummer-bulge RK4 generator) scores **`ROC-AUC = 0.9789`**, **`23/30` (`76.7%`) TPR**, **`0/30` (`0.0%`) FPR** across all four impostor classes (`12/12` chance, `8/8` stream/GC, `6/6` binary/RV, `4/4` astrometric). Real-sky controls (`15` wide binaries/GCs vs `25` random halo pairs) score **`ROC-AUC = 0.9667`**, **`11/15` (`73.3%`) TPR**, **`0/25` (`0.0%`) FPR** (`ΔTPR = +3.3%`, `ΔFPR = 0%`; intrinsic no-GC `AUC = 0.9547`).

## Measured

| Regime / Diagnostic | Observed | Baseline / Control | `C_M2` / Recovery | Result / 95% CL Limit |
| --- | :---: | :---: | :---: | --- |
| All-halo field `M2` (`1–15 pc`) | `0` (`289,583` stars) | `0.11 ± 0.31` (`100×` null) | `23.2%` (`N_eff = 67,183`) | **`f_pair < 4.46×10⁻⁵`**, **`f_star < 8.92×10⁻⁵`** |
| Bins `1–3` / `3–7` / `7–15 pc` | `0` / `0` / `0` | `0/1,530` random FPs | `24.6%` / `27.0%` / `18.1%` | `f_star < 8.43` / `7.68` / `11.45 × 10⁻⁵` |
| Local `<1 kpc` vs `>2 kpc` | `0` / `0` | `77/103` GC `M3` hits | `62.2%` / `2.5%` | High sensitivity `<2 kpc`; parallax-limited `>2 kpc` |
| Chemical twins (`1–15 pc` vs GC) | `4/25` (`16.0%`) | `329/1,530` (`21.5%`) | GALAH `55.2%`, APOGEE `55.6%` | Fisher `p = 0.817` (zero excess) |
| Field `M1` binaries (`<0.19 pc`) | `26` (`M1` winners) | `22` published + `4` NSS | `0/64` perturbation flips | `0` novel unblended (`4/4` NSS blended) |

## Inferred

- **Dissolving `1–15 pc` metal-poor halo siblings are rarer than `0.0089%` (`f_star,95 < 8.92×10⁻⁵`):** Ultra-wide (`>1 pc`) metal-poor binaries and recently unbound field pairs are absent in the local halo, consistent with dynamical disruption over `10–13 Gyr` and low field survival outside intact globular clusters.
- **Three Gaia DR4 systematics explain apparent field pairs:** First, `all_source_rvs.rv_chisq_pvalue < 0.01` fires on **`63.4%`** of single random metal-poor halo stars (`79.5%` of pairs) from underestimated weak-line RVS epoch errors; use calibrated `rv_renormalised_gof > 4` (`11.5%`) plus `NSS`. Second, **`33/33` (`100%`)** of field `1–15 pc` `proj_plx_compatible` pairs lie at low latitude (`|b| <= 3.89°`, `d >= 2.18 kpc`, `A_G` up to `5.2 mag`), with `4/7` top pairs converging in future (`+t`) orbits. Third, all `4/26` `M1` pairs outside published wide-binary catalogs (`C000001`, `C010548`, `C010563`, `C010587`) are `0.23"–0.32"` `gaiadr4.nss_resolved_pair` systems (`ipd_frac_multi_peak = 46–66%`, `flags_gspspec = 999...`) with blended RVS/BP-RP spectra that generate spurious metal-poor tags.

## Confidence

- **High for the calibrated all-halo null limit (`f_star,95 < 8.92×10⁻⁵`), zero perturbation sensitivity (`0/64` flips across `MWPotential2014`, parallax zero-point, abundance/velocity bounds, and `|b| > 15°`), and zero leakage (`max_abs_delta = 0.0` across `6` sentinel-corrupted folds); modeling audit passes with `0` vetoes.**
- **Bounded sensitivity beyond `2 kpc`:** Completeness drops from `62.2%` (`<1 kpc`) and `61.8%` (`1–2 kpc`) to `2.5%` (`>2 kpc`) from parallax noise, matching intrinsic no-GC real-control recovery (`4/15` TPR, `0/25` FPR, `AUC = 0.955`). High-res two-star overlap on the `25` faint plane pairs is `0/25` (unconstraining), though Gaia CMD and orbit forensics independently refute all `7` top pairs.

## Left out

- `483` `exact_6d` and `10,466` `proj_plx_compatible` pairs inside `165` globular clusters (`103` retained as positive controls), `22` published wide binaries (`<0.19 pc`), `4` blended `nss_resolved_pair` systems, and `Gaia DR3` 34-month duplicates.

## Open questions

- Deeper spectroscopy (`G = 15–19`) from 4MOST, WEAVE, and DESI-II with Gaia DR5 `10`-year parallaxes will push `1–15 pc` halo completeness beyond `2–5 kpc` to test outer-halo survival.

## Reproduce

- Run `python3 findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/reproduce.py` (stdlib, offline) against [`field_candidates_64.csv`](findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/field_candidates_64.csv), [`chemical_twin_vs_sep.csv`](findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/chemical_twin_vs_sep.csv), [`blind_and_real_controls_summary.json`](findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/blind_and_real_controls_summary.json), [`injection_recovery_limits.json`](findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/injection_recovery_limits.json), and [`prior_art_and_forensics_summary.json`](findings/code/gaia-dr4-metalpoor-halo-ultrawide-siblings-null/prior_art_and_forensics_summary.json).

## Corrections

- 2026-12-19: Initial calibrated null-result entry staged for `gaia-stellar-common-origins` from ESA Gaia DR4, GALAH DR4, APOGEE DR17, DESI DR1 MWS, and LAMOST DR12 MRS.
