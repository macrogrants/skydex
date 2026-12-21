---
id: gaia-dr4-galah-dr4-stellar-common-origins-audit
name: "Gaia DR4 x GALAH DR4 x TESS-SPOC Galactic Stellar Common Origins Audit"
short_description: "Gaia DR4 x GALAH DR4 x TESS audit of stellar common origins: <1.5 pc excess, 11-table NSS, 74 Theia20 groups & 2 targets"
subtitle: "Small-Separation Excess, 3.03x DR4 Contraction & 11-Table NSS, Strict-Clean Theia20 (59/74), Eridanus-DR4-Twin1 & NGC 2516 Candidate"
claim: "Multi-facility Gaia DR4 x GALAH DR4 x MAST TESS-SPOC audit of Galactic stellar common origins across 365,879 GALAH DR4 stars (41,216 pairs), 3,079 Gaia DR4 upgraded stars across all 11 NSS solution tables, 74 Kounkel+2020 Theia20 groups (40 filaments), and a complete 1,827-star DR3->DR4 lineage bidirectional control around NGC 2516. Key audited results (all six E1 grades confirmed across three independent GPT-6.3 Astra max referee rounds R1-R3; 19/19 byte-exact cold replay, 8/8 semantic counterfactuals, 36/36 sensitivity cells, 0 SkyDex overlaps through 2026-12-20 11:17:32 UTC): (1) Small-separation (s_proj < 1.5 pc) chemical homogeneity excess persists across distinct GALAH fields (N = 11, med 0.029 pc, MW p = 2.20e-5, 10-covariate 5-NN matched p = 9.77e-4) and all fields (N = 56, med 0.071 pc, MW p = 7.62e-12, 5-NN p = 2.99e-7) without localizing a sharp cliff at 1.7 pc (dBIC = +0.92), whereas 94 HR24 candidate-environment pairs (only 18/94 with a published HR24 ID) weaken under 10-var 5-NN matching (p = 0.2657; 7-var p = 0.0386; A · E1 · [POP]); (2) Gaia DR3->DR4 contracts 3D separation by 3.028x (3.470 -> 1.146 pc, N = 55, Wilcoxon p = 3.92e-8) and 11-table NSS reveals 580/2,906 (19.96%) probable-link RUWE_DR3 < 1.35 multiplicity in the enriched cohort (A · E1 · [INFRA]); (3) Deconfounded 15-40 pc field W3 is null (N = 368, p = 0.4865, 5-NN p = 0.968) with 2,000-trial template sensitivity 11.14% (double-mask HR24) / 12.50% (shared-ID HR24) and 6.79%-69.84% across sigma_int = 0-0.15 dex (B · E1 · [NULL]); (4) Strict-clean audit of 74 Theia20 groups (59 clean >=4 stars: 20 COHERENT_CORE, 15 INTERMEDIATE, 24 DISPERSED; 15 quarantined; 36/59 clean filaments) shows non-circular pre-rounding velocity-only chemical separation (p([Fe/H] MAD) = 4.83e-3, p([Ba/Fe]) = 1.13e-2; A · E1 · [POP]); (5) Eridanus-DR4-Twin1 multi-clock sibling candidate (8 seed-subtracted 6D neighbors Binomial p = 0.0163; 3-potential MC past <2pc strictly 0/500, future 1/500 MW14/Gala, 0/500 Irrgang; B · E1 · [OBJ]); (6) NGC 2516 escaper/flyby candidate Gaia DR4 5243300168070736256 (6.593 pc MC ref-36 / 6.375 pc HR24-ID-30, symmetric ZP; 1,827-star bidirectional control 1 past vs 0 future at <8 pc; B · E1 · [OBJ])."
claim_type: discovery
status: candidate
kind: dissolved-cluster-audit-and-limits
uat:
  - "Open star clusters"
  - "Galactic archaeology"
  - "Chemical abundances"
  - "Stellar kinematics"
moving: false
hunt: gaia-stellar-common-origins
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-20"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/gaia-dr4-galah-dr4-stellar-common-origins"
identifiers:
  - "Gaia DR4 3198513998473080704"
  - "Gaia DR4 3178194233318591616"
  - "Gaia DR4 5243300168070736256"
  - "TIC 38091807"
  - "TIC 117673689"
  - "TIC 372102102"
  - "Eridanus-DR4-Twin1"
images:
  figure: findings/assets/gaia-dr4-galah-dr4-stellar-common-origins-audit/fig1_separation_waterfall_dr4_contraction.webp
  crosshair: false
  scale_label: "Exact-abscissa separation ladder (|dTeff|>=250 K), 6-step confounder waterfall & ablations, and Gaia DR3->DR4 3.03x separation contraction"
  cutout_label: "Small-Separation Excess & DR4 Contraction, Strict-Clean Theia20 Audit (59/74), Eridanus-DR4-Twin1 Multi-Clock Candidate, and NGC 2516 Escaper & Sensitivity Grid"
  cutouts:
    - src: findings/assets/gaia-dr4-galah-dr4-stellar-common-origins-audit/fig1_separation_waterfall_dr4_contraction.webp
      label: "(a) Separation ladder at exact real bin medians (0.029 and 0.071 pc) with 1.5-2.0 pc gap and unclipped N=8 CI [0.0620, 0.2591]; (b) 6-step waterfall W0->W3; (c) Gaia DR3->DR4 3.028x contraction (N=55, 19.96% probable-link NSS11)"
    - src: findings/assets/gaia-dr4-galah-dr4-stellar-common-origins-audit/fig2_theia20_74_strict_clean_audit.webp
      label: "(a) 59 strict-clean Theia20 groups (20 coherent, 15 intermediate, 24 dispersed; circles=Str filaments, triangles=compact) plus 15 legacy quarantined crosses; (b) median [Ba/Fe] vs r_50; (c) non-circular velocity-only [Fe/H] MAD and [Ba/Fe] validation"
    - src: findings/assets/gaia-dr4-galah-dr4-stellar-common-origins-audit/fig3_eridanus_dr4_twin1_multiclock.webp
      label: "Eridanus-DR4-Twin1: (a) 10-element GALAH DR4 DNA (RMS=0.0448 dex); (b) TESS-SPOC S5 & S32 phase-folded curves; (c) 8 seed-subtracted 6D neighbors vs 2.5 ctrl (Binomial p=0.0163, 1 NSS binary); (d) 3-potential MC separation (past <2pc 0/500 all; future 1/1/0 of 500)"
    - src: findings/assets/gaia-dr4-galah-dr4-stellar-common-origins-audit/fig4_ngc2516_escaper_and_sensitivity.webp
      label: "(a) NGC 2516 3-potential MC curves (nom 6.98 pc, MC 6.59 pc both-ZP vs 5.88 pc neither-ZP, HR24 r_50/r_t/r_J); (b) 12-element chemical residuals (chi2_red=0.745) + 1,827-star bidirectional control (1 past vs 0 fut); (c) 15-40 pc null sensitivity grid (2,000 trials)"
summary_rows:
  - label: small-sep & hr24
    value: "s<1.5 pc: p=2.20e-5 (5-NN 9.77e-4) · A · E1"
    dim: "N=11 diff-field (med 0.029 pc), N=56 all-field (5-NN 2.99e-7); no sharp 1.7 pc cliff (dBIC=+0.92); 94 HR24 env 10-var p=0.266 / 7-var p=0.039"
  - label: dr4+nss & theia20
    value: "3.03x contraction · 59/74 clean Theia · A · E1"
    dim: "NSS11 580/2,906 (19.96% prob-link RUWE<1.35); Theia20 20 coh / 15 int / 24 disp / 15 quar; vel-only p(Fe)=4.83e-3, p(Ba)=1.13e-2"
  - label: 15-40 pc null & targets
    value: "W3 p=0.4865 · Eridanus & NGC 2516 · B · E1"
    dim: "Null sens 11.14% double-mask / 12.50% shared-ID / 6.8-69.8% sigma_int; Eridanus 8 neighb (p=0.0163); NGC 2516 1,827-star ctrl 1 past vs 0 fut"
  - label: referee audit & doi
    value: "3x A · E1 + 3x B · E1 (Astra R1-R3)"
    dim: "19/19 byte-exact cold replay, 8/8 counterfactuals, 36/36 sens cells; Zenodo 10.5281/zenodo.25449276"
---
## Summary

We present a hermetic, 100%-offline-reproducible multi-facility audit for `/hunt: gaia-stellar-common-origins` combining **ESA Gaia DR4** (66-month 6D astrometry, full `5x5` astrometric covariance, per-source `tentative_parallax_bias`, `gaiadr4.dr3_neighbourhood`, and all **11** `nss_*` + `_supp` solution tables), **GALAH DR4** (`365,879` quality-vetted stars, 12 elements, `3D NLTE A(Li)`, `allstar.age`), and **MAST TESS-SPOC** (`17` sector light curves), cross-audited against **Hunt & Reffert (2024)** (`HR24`), **Kounkel et al. (2020)** (`Theia20`, `Str` flags), **Boeche et al. (2026, `arXiv:2609.10147`)**, **AstroLink I/II**, **MOCAdb / BANYAN Sigma**, and live **SIMBAD Sesame CfA**.

All six Scale v1.0 grades below were independently verified across **three rounds of `GPT-6.3 Astra (max)` referee audits (`R1`, `R2`, `R3`)** with `19/19` manifest files byte-exact in cold replay (`rc=0`, `0` warnings, `0 B` stderr), `8/8` semantic counterfactual assertions, `36/36` sensitivity-grid table cells, and `0` SkyDex overlaps through `2026-12-20 11:17:32 UTC`.

| Pillar | Calibrated Grade (Astra R1-R3) | Headline Audited Receipt |
| :--- | :---: | :--- |
| Small-Separation Excess & `HR24` Candidate Environments | **`A · E1 · [POP]`** | Distinct-field `s_proj < 1.5 pc` (`N = 11`, `med 0.029 pc`, `|dTeff| >= 250 K`): distant `MW p = 2.20e-5`, **`10`-var `5-NN` matched `p = 9.77e-4`** (`N = 56` all-field `med 0.071 pc`: `5-NN p = 2.99e-7`). No sharp `1.7 pc` cliff (`dBIC = +0.92`, `N = 0` in `1.5-2.0 pc`). `94` `HR24` candidate-env pairs (`18/94` published ID; `1/55` excl. `Theia+BANYAN`) give distant `p = 4.88e-4` but weaken under `10`-var `5-NN` matching (`p = 0.2657`; `7`-var `p = 0.0386`). |
| `Gaia DR3 -> DR4` Contraction & 11-Table `NSS` Audit | **`A · E1 · [INFRA]`** | Among `226` pairs outside `in_hr24_6d` and cluster `survey_name` prefixes (`241` before `survey_name` exclusion), `N = 55` `s_proj < 1.5 pc` pairs (`0` `Theia`/`HR24` IDs, `100%` probable links) contract `s_3D` by **`3.028x`** (`3.470 -> 1.146 pc`, `95% CI [2.235, 5.080]`, Wilcoxon `p = 3.92e-8`, `47/55`; `NSS11`-free `N = 46`: `4.704 -> 1.189 pc`), while `170` `s_proj >= 2 pc` pairs do not (`22.24 -> 22.87 pc`, `p = 0.992`). Complete 11-table `NSS` rate among probable-link `RUWE_DR3 < 1.35` stars in this enriched cohort: **`580 / 2,906` (`19.96%`)** (`593 / 2,919 = 20.32%` all GALAH-matched; `682 / 3,079 = 22.15%` raw). |
| `15-40 pc` Field Null & `sigma_int` Sensitivity Grid | **`B · E1 · [NULL]`** | Deconfounded `15-40 pc` field (`W3`, `N = 368`, `722` stars, diff fields, `|d1-d2| < 40 pc`, `|dTeff| >= 250 K`): `MW p = 0.4865` (`5-NN p = 0.9683`). Coupled `2,000`-trial sensitivity grid (`368` draws with replacement from `12,969` distant controls): `95%` obs-p inversion **`11.14%`** (`41/368`) on double-mask `HR24` (`2,220` pairs), **`12.50%`** (`46/368`) on shared-cluster-ID `HR24` (`1,728` pairs), **`6.79%`** on `s < 1.5` diff-field (`11`), **`25.54%`** on candidate-env (`94`), and **`6.79%-69.84%`** across `sigma_int = 0.00-0.15 dex` (`78.1%` max power at `0.15 dex`). |
| Strict-Clean `Theia20` Audit (`59` Clean / `74`) | **`A · E1 · [POP]`** | Removing silent quality re-admission yields **`59` strict-clean groups (`>= 4` clean stars, `649` stars)** split into operational concentration classes **`20 COHERENT_CORE`, `15 INTERMEDIATE`, `24 DISPERSED`** + `15` quarantined `INSUFFICIENT_CLEAN` (`legacy_full_*` separated). Split by `Str`: **`36/59` clean filaments (`40/74` total)** vs `23/59` compact (`34/74`). Non-circular pre-rounding velocity-only contrast (`24` cold `Dv <= 3.5` vs `24` hot `Dv > 8` km/s): `[Fe/H] MAD = 0.0536 vs 0.1057 dex` (**`p = 4.83e-3`**), `[Ba/Fe] = +0.1929 vs +0.0709 dex` (**`p = 1.13e-2`**). Outside `HR24`: `0/14` geometric (`< 40 pc`), `1/32` by member ID (`Theia_443`). Credits `Boeche+2026`. |
| `Eridanus-DR4-Twin1` Multi-Clock Candidate | **`B · E1 · [OBJ]`** | `Gaia DR4 3198513998473080704` (`TIC 38091807`, `UCAC4 416-006409`) + `3178194233318591616` (`TIC 117673689`, `UCAC4 391-006020`): no 11-table NSS solution, distinct GALAH fields (`617` vs `456`), `s_3D = 26.91 pc`, `dv = 1.22 km/s`, `10`-el `RMS = 0.0448 dex` (`chi2 = 5.77/10`), `A(Li) = 2.262 vs 2.154`, `allstar.age = 4.37 / 4.29 Gyr`, TESS S5 `5.990 vs 6.205 d` (S32 `6.025 / 3.131 d` `P/2` hypothesis; Gaia DR4 `3.47 / 3.99 d` discrepancy disclosed). Seed-subtracted `15`-deg cone excess: **`8` neighbors** vs `[+pmRA:1, -pmRA:3, +pmDec:2, -pmDec:4]` (`Binomial p = 0.0163`; `RUWE < 1.4`: `7` vs `[1,3,2,3]`, `p = 0.0267`; 1 `nss_two_body_orbit` binary `P = 1,230 d` flagged). `500`-draw 3-potential MC (`+-50 Myr`): **past `< 2 pc` strictly `0/500` in all 3 potentials** (`med-min 26.73/26.69/26.64 pc`), **future `< 2 pc` `1/500` in MW14 (`1.763 pc @ +40.50 Myr`) & Gala (`1.715 pc @ +39.45 Myr`), `0/500` in Irrgang (`med-min 17.08/16.75/15.97 pc`)**. |
| `NGC 2516` Escaper / Flyby Candidate | **`B · E1 · [OBJ]`** | `Gaia DR4 5243300168070736256` (`TIC 372102102`, `TYC 9209-2236-1`, `RUWE = 0.981`, `NSS11 = False`, `allstar.age = 5.83 Gyr`): `160.5 pc` from `NGC 2516`, `v_rel = 38.1 km/s`. Fixed-center nominal minimum **`6.978 pc`** (`-4.15 Myr`); `36`-star bootstrap-center MC **`6.593 / 6.614 / 6.486 pc`** (`< HR24 r_t = 13.48 pc`, `r_J = 21.00 pc`, `r_tot = 49.62 pc`; symmetric neither-ZP `5.875 pc`), `12`-el `chi2_red = 0.745` (`0.355` excl. Ca); **`30`-published-HR24-ID subset sensitivity**: `6.375 pc` both-ZP / `5.966 pc` neither-ZP, `chi2_red = 0.918 / 0.478`. Complete **`1,827`-star** DR3->DR4 lineage bidirectional control (`1,810` conserved + all `17` integrated out of `25` ID-changed stars resolved via `dr3_neighbourhood`, incl. `DR3 5479446403529167744 -> DR4 5479446403530310528` at `6.423 pc, -2.90 Myr` failing chem/Teff): **`1 past vs 0 future`** at `< 8.0 pc` (`26/20 -> 25/16 -> 1/0 -> 1/0`; 95% UB `17.07%`; 5-sector TESS ambiguity & `13.37%` `42"` crowding leave escaper vs chance flyby open). |

## Transparent Round-3 Referee Notes (Disclosed Verbatim)
Without modifying any of the `19` frozen manifest hashes in `bundle_p2_v3/`, we transparently disclose five documentation notes flagged in `GPT-6.3 Astra (max)` R3 (full `R1`, `R2`, and `R3` reports are archived verbatim in the GitHub release and Zenodo DOI):
1. **5-NN Matched Covariate Count:** `reproduce_all.py` computes the full **10-covariate** Euclidean match (`u_mean, v_mean, w_mean, d_mean, teff_mean, logg_mean, dlogg` plus `|dTeff|/350, |ddist|/15, dv/0.5`), yielding `p = 0.2657` (`p = 0.2498` requiring 10 distinct stars/quintet) on the `94` `HR24` candidate-environment pairs, `p = 9.77e-4` on the `11` diff-field close pairs, `p = 2.99e-7` on the `56` all-field close pairs, and `p = 0.9683` on `W3`; using only the 7 mean/logg covariates listed in `REPORT.md` prose gives `p = 0.0386` on the `94` pairs.
2. **SIMBAD Raw XML Trailing Newline:** All 3 primary flagships match live `SIMBAD Sesame CfA` (`3, 2, 3` references); `raw_xml_archived` in `data/gate_v0_provenance_frozen.json` was stripped after hashing, so restoring the trailing LF (`\n`) reproduces `3/3` exact SHA-256 digests (`6` secondary stars remain `NOT_QUERIED_PENDING`).
3. **DR3->DR4 Contraction Exclusion (`241 -> 226`):** Excluding `in_hr24_6d` alone leaves `241` DR3 pairs; additionally excluding cluster-program prefixes in GALAH `survey_name` yields the `226` analyzed pairs.
4. **Eridanus `6/17` Local Scope:** The `6/17` alternative-pair reference check (`R1 §9.2`) is a local `20`-deg cone test (`26` stars across `17` pairs, centers within `4.99` deg, sharing stars), not an independent all-sky check.
5. **Minor Prose Sync:** In `REPORT.md`, the `N = 8` (`2-8 pc`) 16-84% CI plotted in `Figure 1a` and stored in `outputs/results_summary.json` is `[0.0620, 0.2591] dex` (prose carried R2's `[0.0697, 0.2587]`), actual CSV column headers in `data/pair_matched_covariates_and_hr24.csv` are `hr24_id_1`, `hr24_id_2`, `same_hr24_id_cluster`, and `25` ID-changed stars were resolved of which `17` entered the `1,827`-star NGC 2516 control.

## Reproducibility & Archive Links
- **GitHub Release (`v1.0.0`, full 19-file offline bundle + Astra R1-R3 referee audits):** [https://github.com/Belzedar94/gaia-dr4-galah-dr4-stellar-common-origins/releases/tag/v1.0.0](https://github.com/Belzedar94/gaia-dr4-galah-dr4-stellar-common-origins/releases/tag/v1.0.0)
- **Permanent Zenodo Archive (DOI):** [10.5281/zenodo.25449276](https://doi.org/10.5281/zenodo.25449276)
