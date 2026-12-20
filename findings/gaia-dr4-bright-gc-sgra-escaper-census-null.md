---
id: gaia-dr4-bright-gc-sgra-escaper-census-null
name: Whole-Sky Bright (G < 15.5) Gaia DR4 × APOGEE DR17 × GALAH DR4 Globular-Cluster & Sgr A* Escaper Census and Sim-vs-Real Audit
short_description: '2.21M-star Gaia DR4 + APOGEE/GALAH GC & Sgr A* census: 0 new escapers (N95 < 3.5–4.5) and a +46.5% sim-vs-real gap.'
claim: A whole-sky five-model Bayesian four-potential (MWPotential2014, McMillan17, PriceWhelan22, plus rotating bar P_bar) census of 2,207,909 clean bright (G < 15.5) Gaia DR4 stars across 165 six-dimensional globular clusters and Sgr A*, vetted with 104 clean APOGEE DR17 spectra, 72 clean GALAH DR4 spectra, and 36/40 66-month raw Gaia DR4 epoch-RV series, finds zero confirmed new escapers (95% CL N_95 < 3.00 raw, < 3.52 at 85% blind efficiency, < 4.49 at 66.7% recent-real efficiency) while recovering S5-HVS1 (P = 1.000) and J0731+3717/M15 (P = 0.974) and exposing a +46.5% TPR / +25.0% FPR simulation-versus-real-sky gap.
claim_type: null-result
kind: hypervelocity-star-search
moving: false
hunt: galactic-centre-cluster-hvs
uat:
- Hypervelocity stars
- Globular star clusters
- Galactic center
- Milky Way dynamics
- Chemical abundances
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/gaia-dr4-bright-gc-sgra-escaper-census-null/figure.webp
  figure_caption: Four-panel summary of the bright (G < 15.5) Gaia DR4 × APOGEE DR17 × GALAH DR4 globular-cluster and Sgr A* escaper census, showing (A) four-potential orbit posteriors and Gaia DR4 tentative_parallax_bias shifts against S5-HVS1 and J0731+3717, (B) whole-sky chance-flyby ratios and 95% CL upper limits, (C) the [Fe/H]–[Al/Fe] chemical-tag plane separating 2P GC envelopes from ordinary field flybys, and (D) the blinded synthetic (AUC = 0.995) versus real-sky control (AUC = 0.611) ROC curves quantifying the simulation-versus-real gap.
summary_rows:
- label: Whole-sky census
  value: 2,207,909 clean bright (G < 15.5) Gaia DR4 stars (from 84,325,724 RVS)
  dim: 165 6D globular clusters (45 priority) + Sgr A* integrated [-100, +100] Myr across 4 potentials
- label: Verdict & bounds
  value: Calibrated null (0 confirmed new escapers; 1 weak open lead)
  dim: 95% CL N_95 < 3.00 raw / < 3.52 (85% blind) / < 4.49 (66.7% recent real); +46.5% TPR / +25.0% FPR sim-vs-real gap
reproduce:
  command: python3 findings/code/gaia-dr4-bright-gc-sgra-escaper-census-null/reproduce.py
  files:
  - path: findings/code/gaia-dr4-bright-gc-sgra-escaper-census-null/reproduce.py
    label: Pure-stdlib offline verifier checking census funnel, chance-flyby ratios, 40 finalists, blind N=40 ROC, real N=29 controls, bidirectional transfer, zero leakage, sealed commitment, and 95% CL bounds
  - path: findings/code/gaia-dr4-bright-gc-sgra-escaper-census-null/census_summary.json
    label: Selection funnel, empirical past/future/azimuthal counts, spectroscopic match statistics, and 95% CL Poisson limits
  - path: findings/code/gaia-dr4-bright-gc-sgra-escaper-census-null/finalists_summary.csv
    label: Full 40-star curated finalist ledger (4-potential kinematics, epoch-RV checks, parallax-bias tests, abundances, and forensic verdicts)
  - path: findings/code/gaia-dr4-bright-gc-sgra-escaper-census-null/controls_and_blind_summary.json
    label: Blinded N=40 synthetic challenge (scores, truth labels, 5-class matrix) and N=29 real-sky control calibration
  - path: findings/code/gaia-dr4-bright-gc-sgra-escaper-census-null/modeling_experiment.json
    label: Sealed competing-model experiment bundle covering bidirectional transfer, 5 perturbations, RV concealment, zero leakage, and null channels
  - path: findings/code/gaia-dr4-bright-gc-sgra-escaper-census-null/modeling_audit_receipt.json
    label: Modeling audit receipt documenting sim-vs-real gap, perturbation reversal, and unconstraining long-flight 1P channel
  data_inputs: Public ESA Gaia DR4 (GaiaSourceWithRv, NSS tables, RvsEpochParametersSingle, ApRvs/ApChem), SDSS-IV APOGEE DR17 (aspcapStar), GALAH DR4 (mainstartable), LAMOST DR7, and Baumgardt & Vasiliev 6D globular-cluster catalog.
credit:
  observed_by: ESA Gaia DR4, SDSS-IV APOGEE DR17, AAT/HERMES GALAH DR4, and LAMOST DR7
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: Gaia DR4 × APOGEE DR17 × GALAH DR4 × LAMOST DR7
  release: ESA Gaia DR4 (Dec 2026), SDSS DR17, GALAH DR4, LAMOST DR7
  usage_rules: Public astronomical archive releases
known_check:
  date: '2026-12-19'
  sources:
  - All 14 prior Skydex galactic-centre-cluster-hvs submissions (full source_id and coordinate exclusion ledger)
  - Published HVS and globular-cluster escaper literature (Koposov+2020 S5-HVS1, Huang+2025 J0731+3717/M15, Cavieres+2026, Baumgardt & Vasiliev GC members)
  - Live OpenAlex and arXiv literature queries across Gaia DR3/DR4, 2MASS, AllWISE, TIC, UCAC4, and APOGEE cross-IDs (0 hits across all 16 audited leads)
  result: Zero overlap with prior Skydex entries or literature discoveries; 883 known objects excluded upfront and 40 cross-GC bound-member impostors removed before final modeling.
---

## Evidence

We searched the bright (`G < 15.5`) Gaia DR4 radial-velocity sky (`84,325,724` `GaiaSourceWithRv` stars) for Galactic globular-cluster (GC) and Sagittarius A* (`Sgr A*`) escapers. Parallax (`varpi/sigma_varpi > 5`), astrometric (`RUWE < 1.3`), kinematic (`2,286,581`), non-single-star (NSS), `SB2`, and prior-art cuts (`883` stars) yielded **2,207,909 clean stars**. We integrated orbits over `[-100, +100] Myr` against **165** 6D Baumgardt & Vasiliev GCs (`45` priority) plus `Sgr A*` across three static potentials (`MWPotential2014`, `McMillan17`, `PriceWhelan22`) and a rotating bar (`P_bar`). Forty curated finalists (`25` GC, `15` `Sgr A*`) were scored with a five-model Bayesian framework (`M0` chance flyby, `M1` binary RV kick, `M2` tidal tail, `M3` GC escaper, `M4` `Sgr A*` Hills) alongside **104** clean APOGEE DR17 spectra, **72** clean (`flag_red=0, flag_sp=0`) GALAH DR4 spectra, LAMOST DR7, and **36/40** 66-month raw Gaia DR4 epoch-RV series. Zero (`0 / 2,207,909`) confirmed new escapers survive.

![Four-panel Gaia DR4 GC and Sgr A* escaper census figure: orbit posteriors and parallax-bias shifts, chance-flyby ratios and 95% CL bounds, [Fe/H]-[Al/Fe] chemical tagging, and blind vs real-sky ROC curves](assets/gaia-dr4-bright-gc-sgra-escaper-census-null/figure.webp)

## Measured

Whole-sky geometric nulls show zero past-ejection excess. Across the top-45 GCs, real past (`-t`) encounters total **96,903** versus **96,444.5** for `±30°` azimuthally shifted clusters (**1.005:1**) and **118,835** for `+t` future encounters (**0.815:1**). Toward `Sgr A*` (`v_ej > 500 km/s`, `d < 150 pc`), past encounters total **961** versus **1,089** future (**0.883:1**); `NGC 6388` shows **8,934** past versus **16,132** future (**0.554×**) and **23,857.5** azimuthal (**0.374×**).

|Gaia DR4 `source_id`|Target|`P_esc` (raw)|`d_50` 4-pot (pc)|`f_unb`|Spectroscopy|Verdict|
|---|---|---:|---:|---:|---|---|
|`6513109241989477504` (`S5-HVS1`)|`Sgr A*`|`1.000` (`—`)|`2180` (`d16=650`)|`1.00`|Lit. `[Fe/H]=-0.25`|Recovered +ctrl (`M4`)|
|`898707303799931392` (`J0731+3717`)|`M15`|`0.974` (`—`)|`303` (`d16=111`)|`0.00`|Lit. `[Fe/H]=-2.23`|Recovered +ctrl (`M3`)|
|`4043921067455961984`|`Sgr A*`|`0.993` (`0.979`)|`205–233`|`0.000`|Gaia only (`VARIABLE`)|Rej: bound plunger|
|`6030509880377640192`|`Sgr A*`|`0.992` (`1.000`)|`794–815`|`0.007`|Gaia only (`VARIABLE`)|Rej: bound plunger|
|`6695764026309243392`|`NGC 6388`|`0.967` (`0.410`)|`151–159`|`0.000`|GALAH `[Al/Mg]=-0.09`|Rej: thick-disk flyby|
|`5913377738409430656`|`NGC 6388`|`0.966` (`0.333`)|`117–150`|`0.000`|GALAH `[Al/Mg]=+0.01`|Rej: thick-disk flyby|
|`1160377499113263360`|`M13`|`0.955` (`0.273`)|`176–319`|`0.000`|APOGEE `[N/Fe]=+0.61`, `[Al/Fe]=+0.16`|Weak open lead|

Forensic vetting eliminated **40** cross-GC bound-member impostors (e.g., ω Cen 2P giant `6083701534184042112`, `[Al/Fe]=+1.03`, falsely tracing to `NGC 6266`), **10/10** top faint bulge `Sgr A*` RVS artifacts (`outP = 0.34–0.88`; curated `0.41–0.88`), a `4.45σ` epoch-RV drifter (`5997483334197175808`), and `15/16` remaining leads. Every `Sgr A*` lead is a bound radial bulge plunger (`f_unbound <= 0.007`, `e = 0.98–0.99`), while prograde thick-disk giants (`5913377738409430656`, `6695764026309243392`) crossing retrograde `NGC 6388` carry field `[Al/Mg]` and collapse (`127 -> 1,848 pc`, `P: 0.966 -> 0.333`) when Gaia DR4's `tentative_parallax_bias` (`66%` of raw parallax) is removed. Only **`Gaia DR4 1160377499113263360`** (`G = 11.59`, APOGEE `[Fe/H] = -1.49`, `[N/Fe] = +0.61`, `[Al/Fe] = +0.16`, inbound `v_GC = 118 km/s`, `t = 67 Myr`) stays an unconfirmed weak `open_lead`.

## Inferred

On a **frozen blinded `N = 40` synthetic challenge** (independent four-component triaxial bar plus triaxial NFW potential), the model achieved **17/20 TP**, **0/20 FP**, **`ROC AUC = 0.995`**, and **90.0%** (`36/40`) five-class accuracy (`10/10` flyby, `5/5` binary, `4/5` tidal tail, `11/14` GC escaper, `6/6` Hills). All three missed blind positives were field-like `1P` stars whose orbits drifted under triaxial-bar torques, and **3/11** recovered `2P` stars at `t = 31–54 Myr` drifted onto neighboring inner GCs (`NGC 6388 -> NGC 6440`, `NGC 6752 -> Gran 2`, `M54 -> NGC 6402`). On **29 real-sky controls**, performance fell to **5/13 TP** (cleanly recovering `S5-HVS1` at `P = 1.000` and `J0731+3717/M15` at `P = 0.974`), **4/16 FP** (all four unvetted bulge azimuthal flybys; **0/8** NSS/artifact FPs), and **`ROC AUC = 0.611`**, quantifying a **`+0.465` TPR / `+0.250` FPR** sim-vs-real gap. Zero confirmed detections set 95% CL Poisson upper limits of **`N_95 < 3.00`** (raw), **`< 3.52`** (85% blind efficiency), and **`< 4.49`** (66.7% recent-real efficiency).

## Confidence

High confidence in the null bound, real positive-control recovery, bidirectional out-of-sample transfer (`Orbit -> Chem` margin `+0.684`; `Chem -> Orbit` `+2.244`), two-radius (`1 r_t`, `2 r_t`) RV concealment recovery (`1.59 km/s` residual), and zero data leakage (`max_abs_prediction_delta = 0.0`). Unbound `Sgr A*` Hills and recent (`< 35 Myr`) `2P` GC channels are constraining; `> 35 Myr` `1P` tracebacks are unconstraining under Milky Way bar torques and parallax-bias systematics.

## Left out

Excluded `G >= 15.5`, `parallax/sigma <= 5`, `RUWE >= 1.3`, NSS/`SB2` binaries, `883` prior-art stars, and `RLGC 1/2`. Live SIMBAD TAP was down for maintenance; cross-IDs were verified via ESA Gaia TAP, VizieR, OpenAlex, and arXiv (`0` hits).

## Open questions

- High-resolution optical `[Al/Fe]`, `[Na/Fe]`, `[O/Fe]` spectroscopy and Gaia DR5 astrometry on **`Gaia DR4 1160377499113263360`** to test ancient GC ejection versus normal RGB extra mixing.
- Faint (`G > 15.5`) joint orbit-chemistry vetting across DESI, SDSS-V, and 4MOST where `Sgr A*` Hills ejecta dominate.

## Reproduce

Run `python3 findings/code/gaia-dr4-bright-gc-sgra-escaper-census-null/reproduce.py` (Python 3 stdlib, offline) to verify the census funnel, chance-flyby ratios, all 40 finalists, blinded `N = 40` and real `N = 29` ROC curves, `sim_vs_real_gap`, bidirectional transfer, zero leakage, sealed commitment, and 95% CL bounds.

## Corrections

- **2026-12-19:** Initial submission for Skydex hunt `galactic-centre-cluster-hvs`.
