---
id: gaia-dr4-inner-halo-6d-retrograde-streams-null
name: "Whole-Sky Gaia DR4 6D Inner/Mid-Halo (3–25 kpc) Retrograde Cold-Stream Census & 95% CL Limits"
short_description: "261,732 Gaia DR4 6D retrograde halo stars recover GD-1, ED-2 & Gaia-9, veto 7 leads, and bound N_95 < 4.28 all-sky"
claim: "A whole-sky 6D competing-model census across 84,325,724 ESA Gaia DR4 GaiaSourceWithRv stars (20,277,181 clean RVS; 261,732 clean retrograde stars at 3 < R_gc < 25 kpc, |b| > 15 deg, G < 16.5; 51,207 bound with [M/H] < -1.0) corrects Gaia DR4's -0.0669 mas tentative_parallax_bias (98.0% independently retrograde under distance_gspphot), harvests 28 deduplicated candidates across seven action-space/orbital-pole finders and two Galactic potentials, and evaluates all candidates with a continuous 5-model 8D likelihood (cold stream M3 vs smooth triaxial halo M0, diffuse merger debris M1, Gaia scanning-law caustic M2, and known globular-cluster tidal halo M4). The pipeline blindly recovers GD-1 (only M3 winner: Delta-BIC = +134.2, N_50 = 27, arc = 53.6 deg, sigma_v = 5.4 km/s, 100% GSR PM alignment, Pot1/Pot2 sky divergence 0.11 deg, bidirectional 6D <-> Chem/CMD transfer +128.6/+84.5 BIC, 2-radius gap concealment +39.2/+41.6 ln L, 0.0 leakage across 10 folds), ED-2 (expanding its bright 6D RVS census to 63 stars; 6 exact Dodd+23 Group 15 IDs; 7 LAMOST spectra with sigma_intr([Fe/H]) = 0.071 dex), Gaia-9 (2/2 bright Ibata+21 IDs; APOGEE/LAMOST [Fe/H] = -1.81/-2.00), S1, Fimbulthul, and 9 retrograde GCs (14/15 GC candidates + 5/5 GC controls captured by M4). All 7 remaining warm leads (R018-R023, R025) are independently vetoed by both the 5-model fitter (M1 diffuse debris, M2 South Ecliptic Pole scan-law caustic at beta_0 = -85.6 deg with Delta-BIC = -8,104 on R023, M0 halo) and epoch-propagated LAMOST/GALAH/APOGEE spectroscopy (solar-circle apocenter pile-ups, std(V_R) = 45-127 km/s, [Fe/H] ranges 0.68-1.75 dex). Calibrated against 20 real negative controls (0/20 = 0.0% FPR) and a 36-case hash-sealed independent oblate Logarithmic-halo blind challenge (17/18 = 94.4% TPR, 0/18 = 0.0% FPR, ROC AUC = 1.000), zero uncatalogued GD-1-class bright cold retrograde streams (G < 16.5, N_RVS >= 15, sigma_v < 15 km/s, sigma_phi2 < 1.5 deg, [M/H] < -1.0) are found, bounding N_95 < 3.17 in |b| > 15 deg (f_sky = 0.7412) and N_95 < 4.28 all-sky, while remaining explicitly unconstraining below N_RVS ~ 15 (0/15 sparse known streams recovered)."
claim_type: null-result
kind: inner-halo-6d-retrograde-stream-null-limit
uat:
  - "Stellar streams"
  - "Milky Way stellar halo"
  - "Milky Way dynamics"
  - "Stellar kinematics"
  - "Globular star clusters"
moving: false
hunt: new-stellar-streams

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-inner-halo-6d-retrograde-streams-null/figure.webp"
  figure_caption: "(A) Pot1 energy vs angular momentum (L_z < 0) of 261,732 clean Gaia DR4 6D retrograde stars (3 < R_gc < 25 kpc, |b| > 15 deg, G < 16.5), marking blindly recovered streams (GD-1, ED-2, Gaia-9, S1, Fimbulthul), 9 retrograde globular clusters, and 7 vetoed apocenter/scan-law leads (R018-R023, R025). (B) GD-1 benchmark (R004) in stream coordinates with 27 verified M3 members (13 initial + 14 newly recovered DR4), 100% aligned GSR proper-motion arrows, Pot1 vs Pot2 integrated orbits (0.11 deg divergence), and +/-10 deg concealed central gap (Delta-lnL = +41.6, miss = 0.21 deg). (C) Archival LAMOST/GALAH/APOGEE [Fe/H] measurements contrasting mono-metallic cold streams against chemically and dynamically mixed apocenter pile-ups (std(V_R) = 45-127 km/s). (D) 5-model Delta-BIC(M3 - best rival) across the 36-case blind challenge (17/18 TPR, 0/18 FPR, AUC = 1.000), real GD-1, 20 real negatives (0% FPR), and 7 vetoed leads, with 95% CL upper bounds."

identifiers:
  - "Gaia DR4 GaiaSourceWithRv Retrograde Halo Sample (N=261,732, 3-25 kpc)"
  - "GD-1 Benchmark Recovery (R004, N_50=27, Delta-BIC=+134.2)"
  - "ED-2 Bright 6D Expansion (R001+R002, N_box=63, Dodd+23 Group 15)"
  - "Gaia-9 Bright 6D Recovery (R003, Ibata+21 Stream 21)"

summary_rows:
  - label: 6D retrograde sample
    value: "261,732 stars"
    dim: "84.3M DR4 RVS | 3–25 kpc, |b|>15°, G<16.5, 51,207 [M/H]<−1.0"
  - label: real vs blind ctrl
    value: "0/20 & 0/18 FPR"
    dim: "GD-1 +134.2 BIC | Blind 17/18 (94.4% TPR), AUC=1.000, 0/15 sparse"
  - label: novel cold leads
    value: "0 uncatalogued"
    dim: "21/28 known (GD-1, ED-2, Gaia-9, S1, Fimb., 9 GCs); 7/7 vetoed"
  - label: 95% CL limit
    value: "N_95 < 3.17 / 4.28"
    dim: "|b|>15° (f_sky=0.741) / all-sky for GD-1-class N_RVS>=15 streams"

reproduce:
  command: "python3 findings/code/gaia-dr4-inner-halo-6d-retrograde-streams-null/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-inner-halo-6d-retrograde-streams-null/reproduce.py
      label: Pure-stdlib offline verification script
    - path: findings/code/gaia-dr4-inner-halo-6d-retrograde-streams-null/cutflow_and_limits.json
      label: Whole-sky Gaia DR4 cutflow, benchmark diagnostics, and 95% CL limits
    - path: findings/code/gaia-dr4-inner-halo-6d-retrograde-streams-null/candidates_5model_summary.csv
      label: All 28 real candidates + joint pair with 5-model Delta-BIC and vetting verdicts
    - path: findings/code/gaia-dr4-inner-halo-6d-retrograde-streams-null/blind_challenge_unblinded.csv
      label: Unblinded 36-case independent oblate Logarithmic-halo challenge results
    - path: findings/code/gaia-dr4-inner-halo-6d-retrograde-streams-null/real_controls_summary.csv
      label: 36 real-sky positive and negative controls across 6 population groups
    - path: findings/code/gaia-dr4-inner-halo-6d-retrograde-streams-null/gd1_verified_members.csv
      label: 27 verified GD-1 M3 members with Gaia DR4 6D kinematics and archival [Fe/H]
    - path: findings/code/gaia-dr4-inner-halo-6d-retrograde-streams-null/modeling_experiment.json
      label: Sealed modeling experiment bundle (0 vetoes, 0.0 leakage across 10 folds)
  repo: null
  data_inputs: "ESA Gaia DR4 GaiaSourceWithRv, ApRvs, ApChem (1,788 disjoint HEALPix regions); LAMOST DR7 AFGK/MRS; GALAH DR4; APOGEE DR17; galstreams (Mateu 2023); Dodd+23, Ibata+21/24, and Baumgardt/Vasiliev globular cluster catalogs"

credit:
  observed_by: "ESA Gaia Mission (Data Release 4); LAMOST DR7; GALAH DR4; SDSS/APOGEE DR17"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and sealed modeling-audit verification; not human peer-reviewed)"

data:
  survey: "Gaia DR4 + LAMOST DR7 + GALAH DR4 + APOGEE DR17"
  release: "ESA Gaia DR4 whole-sky GaiaSourceWithRv, ApRvs, and ApChem cross-matched with public archival spectroscopy"
  usage_rules: "Public archival data; cite ESA Gaia DR4, LAMOST DR7, GALAH DR4, APOGEE DR17, Mateu (2023) galstreams, Dodd et al. (2023), and Ibata et al. (2021, 2024)."

known_check:
  date: "2026-12-19"
  sources:
    - "galstreams (221 tracks incl. 85 Ibata+24 streams)"
    - "316 Milky Way globular clusters + 65 pre-integrated tidal tails"
    - "Dodd+23 (100k catalog, Group 15/ED-2, Group 3/Thamnos) & Ibata+21 (5,960 IDs)"
    - "Epoch-propagated LAMOST DR7 AFGK/MRS, GALAH DR4, and APOGEE DR17 spectroscopy"
  result: "21/28 harvested candidates match known streams or GCs (GD-1, ED-2, Gaia-9, S1, Fimbulthul, 9 retrograde GCs); 7/7 remaining warm leads independently vetoed as phase-mixed apocenter debris or scanning-law caustic; 0 uncatalogued cold streams."

reported_to: "not yet"
---

## Evidence

- **Whole-sky Gaia DR4 6D retrograde catalog & parallax zero-point discovery:** Joining all `1,788` disjoint HEALPix regions of `GaiaSourceWithRv` (`84,325,724` rows) with `ApRvs` and `ApChem` under `|b| > 15 deg`, `RUWE < 1.4`, reliable astrometry/photometry, clean RV (`sigma_RV < 15 km/s`, `>= 3` transits, non-SB2), `G < 16.5`, and `(parallax - tentative_parallax_bias) / parallax_error > 3` yields `20,277,181` clean RVS stars (`V_phi` mode `+225.0 km/s`, `L_z` mode `+1,850 kpc km/s`). Subtracting Gaia DR4's `-0.0669 mas` mean `tentative_parallax_bias` is essential: `98.0%` (`256,466 / 261,732`) of our clean retrograde stars (`L_z < 0`, `3 < R_gc < 25 kpc`; `51,207` bound with `[M/H] < -1.0`, `142,883` with `[M/H] < -0.5`) remain independently retrograde under `distance_gspphot`, whereas raw `1/parallax` collapses `GD-1` from `+134.2` to `-125.1` BIC.
- **Seven complementary finders & 5-model continuous competing likelihood:** Searching in both `Pot1_MWPotential2014` and `+41%` heavier `Pot2_HeavyHalo22` across 6D/9D action-space HDBSCAN and Fibonacci orbital-pole tubes harvested `28` deduplicated candidates (plus the bipolar `R001+R002` pair). All candidates, `36` real controls, and `36` blind synthetic patches were scored identically in 8D `(sky, pm, v_los, ln d, [M/H], r_iso)` using five continuous models: smooth triaxial retrograde halo (`M0`), diffuse hot merger debris (`M1`), Gaia scanning-law caustic (`M2`), cold 1D coherent stream (`M3`, `sigma_v < 15 km/s`, `arc >= 8 deg`), and known GC core + tidal tail (`M4`).
- **Known stream recoveries & benchmark stress tests:** Only **`GD-1`** (`R004`) wins `M3` (`Delta-BIC = +134.2`, `N_50 = 27`, `13` initial + `14` newly recovered DR4 members, `arc = 53.6 deg`, `sigma_phi2 = 0.94 deg`, `sigma_v = 5.4 km/s`, `100%` GSR PM alignment). `GD-1` passes bidirectional `6D <-> Chem/CMD` transfer (`+128.6` / `+84.5` BIC over all four rivals), two-potential orbit consistency (`Pot1/Pot2` median sky divergence `0.11 deg`), `0.0` sentinel-corruption leakage across `10` folds, `6/6` empirically calibrated (`1.5x` error-scaled) mask/bound/`distance_gspphot` perturbations (`+53.8` to `+174.2` BIC, `0` bound hits; nominal uninflated `ap_xp` giant errors touch `sigma_mh = 0.25`), and 2-radius central-gap concealment (`±5 deg`: `Delta-lnL = +39.2`, flux ratio `0.354`, miss `0.59 deg`; `±10 deg`: `Delta-lnL = +41.6`, ratio `0.878`, miss `0.21 deg`). The finder also blindly recovers **`ED-2`** (`R001+R002`, `6` exact Dodd+23 Group 15 IDs, expanding its bright 6D RVS box to `63` stars, `7` LAMOST DR7 spectra with `sigma_intr([Fe/H]) = 0.071 dex`), **`Gaia-9`** (`R003`, `2/2` bright Ibata+21 IDs, APOGEE `[Fe/H] = -1.81, [Mg/Fe] = +0.27`, LAMOST `-2.00`), **`S1`**, **`Fimbulthul`**, and `9` retrograde GCs (`14/15` GC candidates + `5/5` GC core controls captured by `M4` by `844–15,771` BIC).
- **Independent veto of all 7 remaining warm leads:** `R018–R023` and `R025` are vetoed simultaneously by the 5-model fitter (`M1` on `R018–R022`, `M2` South Ecliptic Pole scan-law caustic `beta_0 = -85.6 deg, Delta-BIC = -8,104` on `R023`, `M0` on `R025`) and by epoch-propagated LAMOST/GALAH/APOGEE spectroscopy + dynamics (`r_apo = 7.9–10.0 kpc` solar-circle pile-ups, `std(V_R) = 45–127 km/s`, `[Fe/H]` spreads `0.68–1.75 dex`).

## Measured

| Calibration / Census Suite | Tested | `M3` Positives | Key Result / Competitor Breakdown |
|---|---:|---:|---|
| Real candidate census (`28` + joint) | `29` | **`1` (`GD-1`)** | `21/28` known streams/GCs (`14` `M4`); `7/7` warm leads vetoed (`5 M1, 1 M2, 1 M0`) |
| Real negative controls (`4` classes) | `20` | **`0` (`0.0%` FPR)** | `5/5` GC cores `M4`, `15/15` diffuse/scan-law/scrambled `M0`/`M1` |
| Blind oblate Log-halo challenge (`N=36`) | `18+18` | **`17/18` (`94.4%` TPR)** | **`0/18` (`0.0%` FPR)**, `ROC AUC = 1.000` (`6/6` scan-law `M2`, `4/4` PM-misaligned `M1`) |
| Sparse known real streams (`N_RVS <= 12`) | `15` | `0 / 15` | Embedded in `3k–15k`-star strips; unconstraining below `N_RVS ~ 15` |

## Inferred

With `0` uncatalogued discoveries, `17/18` (`94.4%`) blind completeness, and `|b| > 15 deg` sky fraction `f_sky = 0.7412`, Poisson `95%` CL upper bounds restrict uncatalogued `GD-1`-class bright cold retrograde 1D streams (`G < 16.5`, `N_RVS >= 15`, `sigma_v < 15 km/s`, `sigma_phi2 < 1.5 deg`, `[M/H] < -1.0`, `3 < R_gc < 25 kpc`) to **`N_95 < 3.17` in the `|b| > 15 deg` footprint and `N_95 < 4.28` all-sky**.

## Confidence

High within the calibrated `N_RVS >= 15` regime: `0/20` real negative FPR, `ROC AUC = 1.000` (`17/18` TPR, `0/18` FPR) on a cryptographically frozen independent-potential blind challenge, `0.0` leakage across `10` folds, and `0` modeling-audit vetoes.

## Left out

The `15` sparser known retrograde streams and masked GC outer tails with `<= 12` bright `G < 16.5` RVS stars (`0/15` recovered) are explicitly excluded from the constrained upper limit and flagged as an unconstraining regime rather than ruled out. Four field outliers in `Gaia-9` (`R003`) and one `d = 26.4 kpc` background star in `GD-1` (`R004`) were flagged by spectroscopic vetting.

## Open questions

- Deeper `16.5 < G < 19.5` Gaia DR4 astrometry paired with DESI DR1/II, WEAVE, and 4MOST radial velocities is required to probe sparse globular-cluster streams below `N_RVS ~ 15` and extend retrograde 6D completeness past `25 kpc`.

## Reproduce

Run offline pure-stdlib verification from the repository root:

```bash
python3 findings/code/gaia-dr4-inner-halo-6d-retrograde-streams-null/reproduce.py
```

All frozen summary tables, unblinded challenge scores, verified `GD-1` members, and the sealed modeling experiment bundle reside in `findings/code/gaia-dr4-inner-halo-6d-retrograde-streams-null/`.

## Corrections

None.
