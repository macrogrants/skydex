---
id: gaia-dr4-exotic-multiples
name: Gaia DR4 Exotic Stellar Multiples (PM J10251-3245)
batch_count: 18
short_description: 18 isolated Gaia DR4 higher-order multiples (5-8* systems, WD & 2+2 EB hierarchies) led by septuple cand PM J10251-3245
subtitle: 5–8* hierarchies · 5 Tier-1 6–8* cands · 9 Tier-2 5* WD/EB/triples · 4 Tier-3 2+2 EBs · Σ R_6D = 1.2e-4 · 0/36,000 MC shuffles
claim: Systematic blind assembly across Gaia DR4 non-single-star orbits, eclipsing binaries, acceleration/jerk solutions, and resolved companions isolates 18 dynamically stable, non-cluster higher-order multiples (5–8* systems; max link-matched 3-deg 5D R_chance = 8.15e-5, Σ R_6D = 1.22e-4, 0/36,000 Monte Carlo field shuffles), led by candidate 7-star (6 robust, 8 upper) system PM J10251-3245 and new 5* WD, EB, triple, and 2+2 double-EB hierarchies.
claim_type: new discovery
status: candidate
kind: hierarchical-multiple-star
moving: false
discoverer: Ricardo Pinho (@rpinho)
discovered_date: '2026-12-10'
viewer: data-plot
coords:
  ra_deg: 156.297376
  dec_deg: -32.737949
  epoch_mjd: 57936.0
identifiers:
- PM J10251-3245
- Gaia DR4 5448465189517583360
- Gaia DR4 5448465052078103040
- HD 223971 (V413 And)
- 51 UMa (Gaia DR4 763335539562111616)
- HD 95976 (Gaia DR4 763336226756876416)
- HD 27635
- HD 178974
- BD+03 2398
- UCAC4 811-024792
- HD 67652
- V870 Ara
- HD 439
- CD-37 7471
- HD 26654
- Gaia DR4 1154804727507074304
- HD 206803
- BO Ind
- HD 217796 (NN Cep)
- V480 UMa
- TYC 9344-264-1
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  blink_surveys:
  - legacy
  - dss2
  scale_label: 5" (~283 AU at 56.56 pc, PM J10251-3245 Aa)
  figure: null
summary_rows:
- label: sample & false-pos budget
  value: 18 passing · 3 benchmarks · 4 rejected
  dim: Σ R_1deg = 6.94e-4 (5D), 1.22e-4 (6D) · 0/36,000 3-deg MC shuffles
- label: Tier 1 flagship (Rank 1)
  value: PM J10251-3245 · 6 robust / 7 cand / 8 upper
  dim: 56.56 pc · 4 resolved nodes (0.43", 1.92", 114") + SB2 + k2; Aa O?; cond. 6D
- label: Tier 1 other 6+ systems
  value: HD 223971 (6–8*), 51 UMa+HD 95976 (6–7*), HD 27635 (5–6*), HD 178974 (5–6*)
  dim: Upgrades over MSC (2) / WDS (1) / TGAS (1); all O? & v_tan caveats logged
- label: Tier 2 quintuples (Ranks 6–14)
  value: 2 WDs · 2 EB quintuples · 4 NSS triples · +HD 206803 cond-6D WD
  dim: Includes Gaia DR4 1154804727507074304 (0 SIMBAD refs, 5/5*) & HD 67652 (R=1.2e-9)
- label: Tier 3 2+2 double EBs
  value: BO Ind+TIC 100735915 · NN Cep+B · V480 UMa+B · (+W03 recovery)
  dim: Uncataloged in MSC/Kostov/Zasche; 1.89"–17.3" pairs with 0.22–2.06d EBs
known_check:
  date: '2026-12-10'
  sources:
  - Tokovinin Multiple Star Catalog (MSC) & Washington Double Star Catalog (WDS)
  - "El-Badry, Rix & Heintz (2021) wide binary catalog (Note: >2 resolved stars excluded by design)"
  - Gaia DR4 NSS (gaiadr4.nss_two_body_orbit, nss_multiple_orbits, nss_non_linear_spectro, vari_eclipsing_binary, rvs_tbo, spurious_signal)
  - SIMBAD TAP, VizieR DR3 VEB, AAVSO VSX, Gentile Fusillo et al. (2021) WD catalog, Cantat-Gaudin+20 & Hunt & Reffert (2023/2024) open clusters
  - Fezenko+22 (<0.4d 2+2 cuts), Hwang+20 wide pairs, Kostov+22–26 TESS/Gaia triples & quadruples, Nov–Dec 2026 arXiv/Zenodo sweep
  result: 17 new/upgraded isolated multiples (plus 1 recovered foreground double-EB TYC 9344-264-1 + OGLE-SMC-ECL-6141) absent as complete hierarchies from MSC, WDS, EB+21, Fezenko+22, and Kostov+22-26; 3 blind benchmark recoveries and 4 audited rejections included as controls.
viewer_data:
  export_pill: '18 passing DR4 multiples · 0/36,000 3-deg MC shuffles · max R_3deg(5D) = 8.15e-5'
  plot:
    mode: scatter
    title: Link-Matched 3-deg Chance Probability vs Outer Projected Separation (All 25 Audited Systems)
    x_label: Projected Outer Separation (AU, log scale)
    y_label: log10(R_chance, link-matched 3-deg 5D; threshold -4.0)
    x_log: true
    x_min: 180.0
    x_max: 45000.0
    y_min: -9.5
    y_max: -1.0
    y_ref: -4.0
    legend_pos: bottom-right
    annotations:
    - x: 400.0
      y: -3.7
      text: R_chance = 1e-4 threshold (y = -4.0)
      align: left
      color: '#dc2626'
    - x: 1100.0
      y: -8.35
      text: TIC 262844716 (alias) & HD 33702 (MA01=0.29x) rejected despite low R
      align: left
      color: '#64748b'
    series:
    - label: "Tier 1: Candidate 6–8* systems (5)"
      color: '#7c3aed'
      style: points
      points:
      - - 6451.0
        - -4.793
      - - 14165.0
        - -4.089
      - - 11742.0
        - -5.767
      - - 13888.0
        - -5.344
      - - 8770.0
        - -4.848
    - label: "Tier 2: 5* WD / EB / NSS triples (9)"
      color: '#0284c7'
      style: points
      points:
      - - 2648.0
        - -6.848
      - - 7481.0
        - -4.642
      - - 33691.0
        - -4.674
      - - 251.0
        - -8.917
      - - 3636.0
        - -4.979
      - - 966.0
        - -8.17
      - - 351.0
        - -7.863
      - - 1155.0
        - -7.02
      - - 9581.0
        - -5.6
    - label: "Tier 3: 2+2 Double EBs (4 incl. W03 recovery)"
      color: '#059669'
      style: points
      points:
      - - 2085.0
        - -6.851
      - - 1281.0
        - -5.602
      - - 536.0
        - -6.668
      - - 9356.0
        - -4.69
    - label: Recovered MSC/Fezenko benchmarks (3)
      color: '#f59e0b'
      style: points
      points:
      - - 11383.0
        - -5.228
      - - 989.0
        - -7.959
      - - 4067.0
        - -4.886
    - label: Audited rejections — spatial, alias & MA01 (4)
      color: '#ef4444'
      style: points
      points:
      - - 25548.0
        - -3.34
      - - 391.0
        - -8.19
      - - 734.0
        - -5.635
      - - 13522.0
        - -1.697
reproduce:
  command: python3 findings/code/gaia-dr4-exotic-multiples/verify_summary.py
  repo: https://github.com/rpinho/exotic-star-multiples-2026
  files:
  - path: findings/code/gaia-dr4-exotic-multiples/candidates_ranked.csv
    label: Ranked 25-row catalog (18 passing systems, 3 recovered benchmarks, 4 audited rejections)
  - path: findings/code/gaia-dr4-exotic-multiples/vetted_mst_summary.csv
    label: Uniform hierarchy-aware MST 5D/6D isolation table
  - path: findings/code/gaia-dr4-exotic-multiples/empirical_3deg_rchance.csv
    label: Link-matched 3-degree field calibration and Monte Carlo shuffle rates
  - path: findings/code/gaia-dr4-exotic-multiples/fp_calibration_summary.json
    label: Population false-positive totals and 36,000-trial 3-deg Monte Carlo summary
  - path: findings/code/gaia-dr4-exotic-multiples/verify_summary.py
    label: Consistency verification script for tier counts, FP sums, and MC totals
  - path: findings/code/gaia-dr4-exotic-multiples/README.md
    label: Companion data guide, Gaia DR4 attribution, and external repository pointer
  data_inputs: Public ESA Gaia DR4 TAP (gaiadr4.nss_two_body_orbit, nss_multiple_orbits, nss_non_linear_spectro, vari_eclipsing_binary, rvs_tbo, spurious_signal, gaia_source), Tokovinin MSC, Washington Double Star Catalog (WDS), El-Badry+21, SIMBAD, VizieR DR3 VEB / GF21 / VSX, and Hunt & Reffert (2023/2024) cluster tables.
---

## Summary

A uniform blind assembly across **Gaia DR4** astrometric, spectroscopic, and eclipsing-binary tables — combined with resolved co-moving components — isolates **18 dynamically stable, non-cluster hierarchical multiples** (**17 new/upgraded systems** plus **1 foreground 2+2 double-EB recovery**, `CAND_DEB_W03`), verified alongside **3 blind benchmark recoveries** (Ranks 91–93: `HD 149162 + WD`, `BV Dra + BW Dra`, `TYC 8582-1881-1 + B`) and **4 explicit audited rejections** (Rank 99: crowding, `MA01 = 0.29x` instability, harmonic `P2/P1 = 2.00` alias, and unbound blend).

Every orbital period, eccentricity, acceleration/jerk solution, eclipsing-binary solution, and `spurious_signal` diagnostic comes from the **Gaia Collaboration and DPAC (Gaia DR4)**.

## Uniform Vetting & False-Positive Calibration

1. **Cluster & Crowding Exclusion:** Every system passes open-cluster (`CG20`, `HR23`, `HR24`) cross-matching and empirical local field checks (`1°` and `3°` radius cones). Across all 18 passing systems, link-matched `3°` chance alignment probabilities satisfy `R_3deg_5D <= 8.15e-5` (sum across 18 systems: `Σ R_1deg_5D = 6.94e-4`, `Σ R_1deg_6D = 1.22e-4`), and a **36,000-trial Monte Carlo position shuffle** (2,000 trials per `3°` field) produces **0/36,000** false pairings.
2. **Minimum-Spanning-Tree (MST) Hierarchy Rule:** Wide outer links are audited over the physical hierarchical MST rather than an unphysical tertiary-to-tertiary edge (`HD 27635` `{A-C, A-B}`), while conditional 6D-passing ultra-wide links (`PM J10251-3245` `1°` 5D `1.73e-4` -> 6D `1.16e-5`, `3°` 5D `1.61e-5`; `HD 206803` `1°` 5D `2.59e-4` -> 6D `1.73e-5`, `3°` 5D `2.12e-5`) are explicitly flagged.
3. **Conservative `O?` Spurious-Solution Flagging & Stability:** Inner/outer NSS solutions are uniformly demoted to `O?` (not included in robust star counts) when flagged by scan-angle contamination (`phot_24 >= 4` / excess `C_excess` near a bright resolved neighbor), low `significance < 10`, `Delta BIC < 0`, periodogram `log10(FAP) > -5`, or marginal Mardling–Aarseth (2001) stability (`MA01_pg < 1`, notably `HD 26654 B` where the `k2_a0` periodogram peak gives `MA01 = 0.87x`).

## Ranked Sample Overview (Ranks 1–18)

| Rank | Key | System | Robust / Upper* | Dist (pc) | Outer Sep | `R_3deg` (5D) | Key Features & Caveats |
| ---: | --- | --- | :---: | ---: | ---: | ---: | --- |
| 1 | `CAND_6PLUS_008` | **PM J10251-3245** | **6 / 8** (7 cand) | 56.6 | 114.0" (6,451 AU) | `1.61e-5` | 4 resolved nodes (`0.43"`, `1.92"`, `114"`) + `17.43d` SB2 + `504.8d` `k2`; `Aa 477d` is `O?` (`phot24=7.73`); `Ab` `RUWE=10.8`; cond. 6D |
| 2 | `CAND_6PLUS_004` | **HD 223971 (V413 And)** | **6 / 8** (cond. C) | 153.0 | 92.6" (14,165 AU) | `8.15e-5` | MSC 4* upgraded via `A` Acc/Jerk + `C` Acc; `B` `46.7d` `O?`; all 3 outer/inner `dv_tan > v_esc` (`C` conditional) |
| 3 | `CAND_6PLUS_000` | **51 UMa + HD 95976** | **6 / 7** | 77.9 | 150.4" (11,742 AU) | `1.71e-6` | WDS triple -> 3 DR4 orbits (`2417d`, `869d`) + `5.7σ` Acc; `B` `1933d` `O?` (`dBIC=-4.4`) |
| 4 | `CAND_6PLUS_005` | **HD 27635 + BD+63 499** | **5 / 6** | 67.6 | 209.7" (13,888 AU) | `4.53e-6` | MSC 5*; `Ab 2787d` `O?` (`sig35=5.93`, overlaps `B` period); `C` is blended M dwarf (`C=5.39`), not WD |
| 5 | `CAND_6PLUS_010` | **HD 178974 + TYC 1045-1137-1** | **5 / 6** | 117.3 | 74.8" (8,770 AU) | `1.42e-5` | `b=+0.23°` isolated (`N_cl=0`); `A` `k2` (`83.8d` `O?`, `888.7d` `MA01=0.97x`) + `B` `7.78d` SB1 + `15.5σ` Acc |
| 6 | `CAND_5EX_021` | **BD+03 2398 + UCAC2 32703991** | **5 / 5** | 102.9 | 25.7" (2,648 AU) | `1.42e-7` | Dark WD cand (`k1_a0 T4`, `0.558 M☉`, `324.7d`, `p_dark=1.00`) + `B` `994d`+Acc/Jerk (`dRV=1.99 km/s`) |
| 7 | `CAND_5EX_019` | **UCAC4 811-024792 + WD** | **5 / 5** | 144.9 | 51.6" (7,481 AU) | `2.28e-5` | `197.5d`+`33.2σ` Acc + resolved M dwarf + GF21 WD (`Pwd=0.987`, `0.747 M☉`) |
| 8 | `CAND_5EX_015` | **HD 67652** | **5 / 5** | 76.3 | 3.28" (251 AU) | `1.21e-9` | `0.4136d` EB + `335.5d` Orb + `1786.5d` AstroSB1+RVS (`MA01=24.6x`, `dv_tan=1.76 < v_esc=5.11 km/s`) |
| 9 | `CAND_5EX_EB_JERK` | **V870 Ara + CD-56 7181** | **5 / 5** | 103.8 | 35.0" (3,636 AU) | `1.05e-5` | Contact EB (`0.400d`; 0 tertiaries in PR06/Szalai+07) + `9.43d` SB2 + `15.7σ` Acc/`13.7σ` Jerk |
| 10 | `CAND_5EX_059` | **HD 439** | **4 / 5** | 132.9 | 7.25" (966 AU) | `6.76e-9` | `915.2d` Orb+SB1 + `B` `2022d` `k2` (`i_mut=56.3°`); inner `4.58d` `O?` (`FAP=1e-3, sig35=7.3`) |
| 11 | `CAND_5EX_064` | **CD-37 7471** | **4 / 5** | 158.8 | 2.20" (351 AU) | `1.37e-8` | `37.8d` SB1 + `3738d` `k2` + `B` `226d` `O?` (`sol.sig=9.7, phot24=4.87`); `dRV=0.22 km/s` |
| 12 | `CAND_5EX_066` | **HD 26654** | **4 / 5** | 167.9 | 6.88" (1,155 AU) | `6.36e-9` | `936.1d` AstroSB1 + `B` `k2` `O?` (`MA01_pg=0.87x` at `1714d` vs `1.04x` fit, `sig35=13.5`); `dRV=0.69 km/s` |
| 13 | `CAND_5EX_030` | **Gaia DR4 1154804727507074304** | **5 / 5** | 163.6 | 58.7" (9,581 AU) | `2.51e-6` | **0 SIMBAD refs**, `b=+50.6°`; `A` `k2` (`112.6d` + `1848.5d`) + resolved `B` (`2.35"`) + `C` (`58.7"`) |
| 14 | `CAND_5EX_018` | **HD 206803 + L 282-98/99** | **5 / 5** | 85.1 | 409.8" (33,691 AU) | `2.12e-5` | `230.3d` Orb+SB1 + `1047.8d` Orb + `0.599 M☉` WD (`32.7"`); `dRV=0.09 km/s`; cond. 6D |
| 15 | `CAND_DEB_W01` | **BO Ind + TIC 100735915** | **4 / 4** | 120.7 | 17.3" (2,085 AU) | `1.41e-7` | `0.4050d` ESSB2 (`BO Ind`) + `0.5217d` EB (`dv_tan=0.40 < v_esc=1.45 km/s`) |
| 16 | `CAND_DEB_W02` | **HD 217796 (NN Cep) + B** | **4 / 4** | 232.3 | 5.50" (1,281 AU) | `2.50e-6` | `2.0583d` ESSB2 + `0.2414d` DR4 `vari_eb` on `B` (`dRV=0.19 km/s`; VSX `0.1207d RS` check needed) |
| 17 | `CAND_DEB_S6064` | **V480 UMa + B** | **4 / 4** | 275.3 | 1.89" (536 AU) | `2.15e-7` | `0.2938d` EB + `0.2192d` DR4 `vari_eb` + `NSS2` (`i=81.0°`) on `B` |
| 18 | `CAND_DEB_W03` | **TYC 9344-264-1 + OGLE-SMC-ECL-6141** | **4 / 4** | 236.0 | 39.6" (9,356 AU) | `2.04e-5` | Foreground 2+2 recovery (`d=236 pc`, not SMC; in Hwang+20, EB+21, DR3 VEB) |

## Reproduction & Verification

Run `python3 findings/code/gaia-dr4-exotic-multiples/verify_summary.py` to check tier counts, false-positive sums, and 36,000-trial Monte Carlo shuffle totals directly against the committed CSV/JSON products. The full 24-stage pipeline, blind referee reports (`VERDICT: ACCEPT`), raw vetted Gaia DR4 / VizieR tables, and hierarchy/isolation figures live at [rpinho/exotic-star-multiples-2026](https://github.com/rpinho/exotic-star-multiples-2026).

> **Gaia Data Credit:** This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement.
