---
id: galah-dr4-twelve-extreme-ree-ap-candidates
name: "Twelve Extreme Rare-Earth-Absorbing (Nd III / Pr III / Eu II) Magnetic Ap Candidates in GALAH DR4"
short_description: "Twelve extreme rare-earth-absorbing magnetic Ap candidates in GALAH DR4 flag_sp != 0, led by repeat-verified #1"
subtitle: "GALAH DR4 (R=28,000, 4 CCDs) + Gaia DR4 + SkyMapper DR4 + TESS 200-s · Overall A · E2 · [POP] · Flagship #1 A · E2 · [OBJ]"
claim: "Identifies and verifies twelve extreme rare-earth-absorbing magnetic Ap candidates (G = 11.26-13.65, Teff = 6559-8000 K; nine unlisted in Zenodo 25245136 plus three pre-screened #2/#11/#12) recovered from raw GALAH DR4 R = 28,000 spectra after lifting standard flag_sp == 0 quality filters. Flagship Gaia DR4 3011720132695217280 (calibrated grade A · E2 · [OBJ]) is independently repeat-confirmed across 2014-11-04 (SUM4 = 630.83 mA, Eu II 6645 = 205.35 mA, W8 = 147.02 mA) and 2023-02-06 (SUM4 = 603.20 mA, Eu II 6645 = 205.32 mA, W8 = 149.74 mA; 8.26 yr baseline). Across all twelve candidates (calibrated grade A · E2 · [POP]), SUM4 spans 297.3-630.8 mA vs 14.64-61.25 mA in 20 Teff-matched normal A/F controls (MW p = 1.65e-6; 0/20 FP), with the top nine exceeding all 58 completely covered known Renson III/260 Ap SrCrEu stars in GALAH DR4 (excluding positive control HD 97987). Eleven of twelve pass independent out-of-selection 8-line Nd III/Pr III shifted-mask testing (102 shifts; #10 flagged) and beat both equal-DOF Fe/Cr rival blends under AR(1) rho = 0.70 (#5 flagged). Multi-arm verification confirms CCD1 Nd II 4811 excess (MW p = 3.46e-6), CCD4 near-IR O I 7774 depletion in 11/11 covered stars (MW p = 1.39e-5), and SkyMapper DR4 m_SM excess (+0.143 mag, MW p = 1.01e-4). Independent Fe5 lines (33.73 vs 31.17 mA, MW p = 0.5207, exact two-sided perm p = 0.4068) do not establish strict HD 101065 Fe depletion at R = 28,000, so candidates are framed honestly as extreme REE-absorbing Ap stars pending R >= 80,000 polarized NLTE spectroscopy. Independent GPT-6.3 Astra (max) Round 2 confirmed all core grades (Overall/Cohort A · E2 · [POP], #1 A · E2 · [OBJ], GALAH+Gaia selection A · E1 · [INFRA], conditional TESS roAp curve sensitivity B · E2 · [NULL] via 280,000 injections) and 69/69 byte-exact cold replays."
claim_type: discovery
status: candidate
kind: chemically-peculiar-star
hunt: atypical-chemical-abundances
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-20"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/galah-dr4-twelve-extreme-ree-ap-candidates"
coords:
  ra_deg: 88.240483
  dec_deg: -9.051317
identifiers:
  - "Gaia DR4 3011720132695217280"
  - "TIC 66890490"
  - "UCAC4 405-010516"
  - "GALAH 141104005301373"
  - "GALAH 230206001601373"
images:
  figure: findings/assets/galah-dr4-twelve-extreme-ree-ap-candidates/fig1_ree_ap_atlas.webp
  crosshair: false
  scale_label: "GALAH DR4 R=28,000 CCD2/CCD3 lanthanide atlas (Pr III 5844, Nd III 5845/5851, Eu II 6645): HD 101065, HD 97987, Flagship #1 (2014+2023), Top 6 candidates, and 20 normal controls"
  cutout_label: "Lanthanide Atlas, Multi-Arm Diagnostics (O I 7774 / Nd II 4811 / Gaia DR4 A_G), TESS Common-Epoch & roAp Sensitivity, and R2 Adversarial W8 & Fe/Cr Rival Validation"
  cutouts:
    - src: findings/assets/galah-dr4-twelve-extreme-ree-ap-candidates/fig1_ree_ap_atlas.webp
      label: "R=28,000 CCD2/CCD3 atlas overlaying Flagship #1 2014 & 2023 GALAH visits against HD 101065 (UVES ADP.2020-07-23T14:50:08.741 const-R=28k), HD 97987, Top 6 candidates, and 20 normal controls"
    - src: findings/assets/galah-dr4-twelve-extreme-ree-ap-candidates/fig2_multi_arm_diagnostics.webp
      label: "Four-arm diagnostics: SUM4 vs empirical index Q (with Fe5 parity caveat), CCD4 O I 7774 deficit vs Teff, CCD1 Nd II 4811 (p=3.46e-6), and unclipped Gaia DR4 A_G vs Teff offset"
    - src: findings/assets/galah-dr4-twelve-extreme-ree-ap-candidates/fig3_tess_roap_limits.webp
      label: "Common-epoch T0=3500 BTJD TESS modulation audit (#9 & #12 phase-locked; #1 alias disclosure) and pre-detrending sinc-attenuated 500-trial roAp sensitivity bounds (45-100 & 45-212 d^-1)"
    - src: findings/assets/galah-dr4-twelve-extreme-ree-ap-candidates/fig4_adversarial_validation.webp
      label: "Out-of-selection 8-line Nd III/Pr III shifted-mask check W8 (11/12 pass; #10 flagged), AR(1) rho=0.70 equal-DOF Fe/Cr rival blend test (11/12 pass; #5 flagged), and 3-regime synthetic injection recovery"
summary_rows:
  - label: flagship #1 repeat
    value: "SUM4 = 630.8 / 603.2 mA (8.26 yr)"
    dim: "Gaia DR4 3011720132695217280: Eu II 6645 = 205.35 vs 205.32 mA, W8 = 147.0 vs 149.7 mA across 2014 & 2023 GALAH"
  - label: cohort & rivals
    value: "12 REE Ap (9 unlisted) · 11/12 W8 & Fe/Cr"
    dim: "SUM4 297.3-630.8 vs NEG20 14.6-61.2 mA (p=1.65e-6); Top 9 exceed all 58 complete Renson Ap stars in GALAH DR4"
  - label: multi-arm physics
    value: "O I 11/11 depleted · Nd II & SkyMapper"
    dim: "CCD4 O I 7774 p=1.39e-5; CCD1 Nd II 4811 p=3.46e-6; SkyMapper m_SM +0.143 mag p=1.01e-4; Fe5 p=0.52 (no Fe veto)"
  - label: calibrated grade & doi
    value: "Overall A · E2 · [POP] | #1 A · E2 · [OBJ]"
    dim: "Confirmed by GPT-6.3 Astra (max) R2 (69/69 byte-exact, 35/35 assertions); Zenodo 10.5281/zenodo.25439965"
---
## Summary

We identify and verify **twelve extreme rare-earth-absorbing magnetic Ap candidates** (`G = 11.26` to `13.65`, `Teff = 6559` to `8000 K`) recovered from raw archive `R = 28,000` four-CCD **GALAH DR4** spectra (`single_fit_spectrum.fits`) after lifting the standard `flag_sp == 0` quality cut (`12/12` carry `flag_sp != 0`, `12/12` have `eu_fe = NULL`, and `10/12` have `nd_fe = NULL`).

- **Honest Astrophysical Scope (Not Claimed as Strict Fe-Depleted `HD 101065` Twins):** Across five independent `Fe I` control windows (`Fe5`: `6546.239`, `6592.9134`, `6593.8701`, `6609.1098`, `6663.4417 A`), the twelve candidates give median `33.73 mA` vs `31.17 mA` in `20` `Teff`-matched normal A/F controls (`Mann-Whitney p = 0.5207`; exact two-sided permutation `p = 0.4068`; constant-`R = 28,000` `HD 101065` gives `21.38 mA`). Because `R = 28,000` pseudo-equivalent widths cannot prove strict stratified `[Fe/H] ~ -1.0` to `-1.5` Fe depletion, we frame the cohort honestly as **extreme rare-earth-absorbing magnetic Ap candidates** pending dedicated `R >= 80,000` polarized NLTE spectroscopy (`VLT/UVES`, `ESPRESSO`, or `HARPS`), and treat `Q = SUM4 / max(10, Fe_ref)` strictly as an empirical pseudo-EW index.
- **Exact Precedence (`9` Unlisted + `3` Pre-Screened in `Zenodo 25245136`):** Three candidates (`#2` `4818346173831946112`, `#11` `5448993401774002560`, `#12` `4663417391976953600`) appeared in the 84-star pre-screened batch `galah_vetted_batch.csv` inside `Zenodo 25245136` (2026-12-15), outside its seven headline stars. The remaining **`9/12`** are unlisted in `Zenodo 25245136`, `Renson & Manfroid (2009)` (`III/260`, `min sep = 680.2"`), `Skiff MK`, `ESO ObsCore` (`min sep = 628.2"`), and all checked Ap/CP/roAp catalogs (`8/12` carry `GALAH DR3` `flag_sp = 0` elevated catalog REE entries without Ap classification; `#8` appears in SkyDex `ground_validation.csv` for binary obliquity; `#7` has automated `VSX 5226382` `DSCT|GDOR|SXPHE`; `SIMBAD` CDS and CfA remained `PENDING` due to endpoint outages).
- **8.26-Year Independent Repeat Confirmation of Flagship `#1` (`Gaia DR4 3011720132695217280`, `A · E2 · [OBJ]`):** Two independent GALAH DR4 visits separated by `3,016 d` (`2014-11-04` `141104005301373` and `2023-02-06` `230206001601373`) recover **`SUM4 = 630.83` vs `603.20 mA` (`-4.4%`)**, **`Eu II 6645 = 205.35` vs `205.32 mA`**, **`Fe5 = 33.00` vs `33.21 mA`**, **`W8 = 147.02` vs `149.74 mA`** (`0/102` shifted masks), and **`O I 7774 = 347.94` vs `302.82 mA`**, with exact `2023` AR(1) `Delta_BIC (nom / rho=0.70 / emp) = 207.83 / 22.97 / 24.40` and `Fe/Cr` rival leads `R-A / R-B (rho=0.70) = +9.20 / +33.15`.

## Multi-Arm & Adversarial Verification

- **Core `SUM4` vs Known Ap Stars & Normal Controls:** Candidate `SUM4` (`Pr III 5844.41`, `Nd III 5845.02`, `Nd III 5851.54`, `Eu II 6645.10 A`) spans **`297.3` to `630.8 mA`** (median `481.25 mA`) vs `14.64` to `61.25 mA` (median `26.86 mA`) in `20` `Teff`-stratified (`6550-8050 K`) normal A/F controls (`MW p = 1.65e-6`, `0/20` FP, 95% binomial UB `13.91%`). The top **9 candidates exceed all `58` completely covered known `Renson III/260` `Ap SrCrEu` stars in GALAH DR4** (excluding positive control `HD 97987` at `568.23 mA` and wavelength-incomplete `HD 127608`; highest of the 58 comparators is `HD 51203` at `400.35 mA`).
- **Out-of-Selection 8-Line `W8` Test & Equal-DOF `Fe/Cr` Rival Blends:** Across eight independent `Nd III / Pr III` windows completely outside `SUM4` (`Nd III 4759.55, 4769.62, 4796.51, 5677.18, 5802.53, 6550.23` + `Pr III 6501.49, 6706.70 A`), **`11/12`** candidates peak above all `102` shifted control masks (`+/- 0.50` to `+/- 3.00 A`; median `W8 = 106.97` vs `5.88 mA` in `NEG20`, `MW p = 1.65e-6`; `#10` is explicitly flagged with `5/102` shifts `>= 64.14 mA`). Under AR(1) `rho = 0.70` correlated-pixel whitening against two equal-DOF (`k = 7`) `Fe/Cr` blend masks (`R-A`, `R-B`), **`11/12`** prefer the `REE` line centers over both rivals (`#5` is explicitly flagged for priority high-resolution review because `R-A` improves `chi2` by `4.40` at `rho = 0.70`, `9.52` nominal, despite strong `W8 = 109.58 mA`). All `12/12` keep positive `Delta_BIC` under both `rho = 0.70` (`+62.2` to `+167.8`, `5/12 >= 100`) and empirical per-arm `rho` (`+44.4` to `+242.3`, `7/12 >= 100`).
- **Independent Blue Arm, Near-IR Oxygen Deficit & SkyMapper Photometry:** Independent `CCD1 Nd II 4811.34 A` gives median `43.19` vs `5.35 mA` (`MW p = 3.465e-6`); near-IR `CCD4 O I 7771-7775 A` lies below the `Teff`-regressed normal locus on **`11/11`** covered candidates (`median = -468.62 mA`, `9/11` at `z <= -2`, `8/11` at predictive `z_pred <= -3`, `MW p = 1.391e-5`; `#10` lacks `CCD4`); and nearest-neighbor-verified `SkyMapper DR4` `m_SM = (v - g) - 0.85*(g - i)` shows a **`+0.143 mag`** violet blanketing excess (`12 vs 20`, `MW p = 1.007e-4`).
- **Two-Survey Selection Hypothesis (`A · E1 · [INFRA]`):** `gaiadr4.ap_xp` (`ESA DR4 Sec 16.3.3.10` exponential prior `-0.1 < A_0 < 10`) returns `7,021` stars under `teff 5500-8800 K, logg 3.2-4.6, mh > +0.38, ag < -0.065`, capturing `7/12` candidates (`8/12` have `A_G < -0.065`; flagship `#1` has `A_G = +1.10`). An unverified R1 ESO purity percentage is formally withdrawn; testing causal specificity requires an off-cut control sample.
- **TESS Common-Epoch Modulation & Conditional `roAp` Sensitivity (`B · E2 · [NULL]`):** Across 15 unblended `200-s` QLP/SPOC light curves (excluding `#3` at `424%` neighbor flux and `#4/#5/#10/#11` at `114-235%` `42"` Gaia DR4 neighbor flux), `#9` (`6.257 d`) and `#12` (`9.022 / 9.107 d`) show persistent multi-sector phase alignment (`T0 = 3500 BTJD`), while `#1` shows `~13 d` modulation with a `0.152`-cycle phase shift at `12.821 d` (`12.76` vs `13.24 d` aliases). Pre-detrending `sinc(pi f dt)` on-grid injections (`500` trials, verified by `280,000` independent Astra R2 injections) confirm processed-curve average `>= 95%` sensitivity bounds of **`170-680 ppm` (`45-100 d^-1`)** and **`203-852 ppm` (`45-212 d^-1`)** under unit transfer (`B · E2 · [NULL]`), with `200-211.975 d^-1` edge-band recovery `71.6-88.0%` and un-diluted stellar transfer remaining `B · E1 · [NULL]`.

## Complete Twelve-Candidate Table (with Corrected R2 Provenance & Gaia DR4 NSS)

| Rank | Precedence | Gaia DR4 `source_id` | TIC v8.2 | `G` | `T_gal / T_xp` | `A_G` | `SUM4` (mA) | `Fe5` (mA) | `W8` (`ge`) | `dBIC` nom/70/emp | `R-A / R-B` (`0.7`) | `O I` (`z_pred`) | Gaia DR4 NSS (`42"` nb) | `roAp` Curve UL (`45-100 / 45-212`) |
| ---: | --- | --- | --- | ---: | --- | ---: | ---: | ---: | --- | --- | --- | ---: | --- | --- |
| PC | `Renson 28270` | `5227654839160484736` | `454372321` | 9.65 | 7162/5903 | -0.086 | 568.2 | 38.4 | 134.3 (0) | 316/77/208 | +23.3/+87.7 | 255.9 (-2.72) | none (`1.4%`) | N/A |
| 1 | Unlisted (2014) | `3011720132695217280` | `66890490` | 13.65 | 6978/5633 | +1.100 | **630.8** | 33.0 | 147.0 (0) | 364/62/77 | +30.4/+60.1 | 347.9 (-1.76) | none (`1.1%`) | 680 / 852 ppm |
| 1b | Repeat (2023) | `3011720132695217280` | `66890490` | 13.65 | `230206001601373` | +1.100 | **603.2** | 33.2 | 149.7 (0) | 208/23/24 | +9.2/+33.2 | 302.8 | `8.26 yr` repeat | - |
| 2 | `Z25245136` pre | `4818346173831946112` | `77474483` | 12.30 | 7700/7269 | -0.088 | 563.5 | 36.4 | 140.4 (0) | 417/89/185 | +44.5/+85.4 | 165.7 (-4.02) | `OrbitalPoorlyConstrained` `6402 d` (`0.0%`) | 393 / 440 ppm |
| 3 | Unlisted | `5229919523874068736` | `453557701` | 11.49 | 7619/6372 | -0.087 | 556.8 | 29.8 | 148.2 (0) | 413/93/182 | +50.0/+92.2 | 202.7 (-3.66) | `JerkColour` (`424%`) | BLENDED veto |
| 4 | Unlisted | `5885313013349912192` | `98018991` | 12.49 | 6559/5550 | -0.069 | 547.1 | 26.6 | 153.7 (0) | 466/68/44 | +23.2/+49.1 | 486.6 (-0.16) | `JerkColour` (`129%`) | Crowded excl. |
| 5 | Unlisted (`R-A*`) | `4105713964503996800` | `349732193` | 13.16 | 7235/5948 | +0.606 | 510.9 | 34.9 | 109.6 (0) | 390/62/68 | **-4.4**/+39.2 | 173.5 (-3.45) | none (`235%`) | Crowded excl. |
| 6 | Unlisted | `5370233940771906176` | `93531905` | 11.26 | 7605/7108 | -0.089 | 493.2 | 33.8 | 99.9 (0) | 452/105/157 | +20.9/+97.4 | 208.4 (-3.60) | `AstroSpectroSB1` `438.6 d` (`15.2%`) | 170 / 203 ppm |
| 7 | Unlisted (`VSX*`) | `6115370428289891328` | `166756738` | 13.21 | 7465/6657 | -0.088 | 469.3 | 38.3 | 104.3 (0) | 367/70/74 | +24.7/+69.9 | 282.2 (-2.88) | none (`53.9%`) | 646 / 775 ppm |
| 8 | Unlisted | `6766508051850793984` | `168931539` | 11.42 | 7496/6985 | +0.137 | 454.1 | 33.7 | 113.7 (0) | 527/86/71 | +30.5/+67.0 | 225.4 (-3.36) | `Orbital` `1798 d` (`5.4%`) | 317 / 370 ppm |
| 9 | Unlisted | `6558575280452015232` | `139990253` | 12.07 | 7794/7555 | -0.076 | 415.4 | 34.3 | 104.1 (0) | 805/158/196 | +70.3/+96.5 | 98.4 (-4.61) | `JerkColour` (`0.05%`) | 268 / 324 ppm |
| 10 | Unlisted (`W8*`) | `5862288965010932224` | `439777534` | 12.50 | 7986/6430 | +0.499 | 391.1 | 48.1 | 64.1 (**5**) | 711/168/242 | +13.4/+140.9 | CCD4 absent | none (`227%`) | Crowded excl. |
| 11 | `Z25245136` pre | `5448993401774002560` | `53832651` | 12.95 | 8000/7557 | -0.090 | 370.9 | 26.0 | 89.6 (0) | 594/146/168 | +121.1/+146.8 | 196.5 (-4.01) | `Orbital` `2065 d` (`114%`) | Crowded excl. |
| 12 | `Z25245136` pre | `4663417391976953600` | `55399600` | 12.55 | 7929/7699 | -0.066 | 297.3 | 25.4 | 71.2 (0) | 492/121/155 | +67.4/+115.5 | 152.1 (-4.30) | none (`1.3%`) | 408 / 452 ppm |

## Independent R2 Errata Disclosures & Reproducibility

- **Transparent R2 Referee Errata (Already Corrected in the Table Above):** Independent `GPT-6.3 Astra (max)` Round 2 verified `69/69` byte-exact cold replays, `35/35` assertions, `52/52` authentic FITS, and all core grades, and flagged four minor export bugs in the sealed `bundle_p2_v2` files disclosed here: (1) `REPORT.md` Table 2 printed neighbor `TIC 905187020` for positive control `HD 97987` (true match `TIC 454372321`, `0.105"`) and `208/35/24`, `+19/+42` for row `1b` (exact JSON/Astra values `208/23/24`, `+9.20/+33.15`, `8.26 yr` baseline); (2) `src/pipeline.py` read `nss_solution_type` instead of `solution_type`, writing `null/None` in derived JSON/CSV while the frozen catalog retains all 7 Gaia DR4 NSS types shown above; (3) the `two-sided` permutation branch in `src/pipeline.py` wrote `0.000100` for `fe5_mean_ma` (exact recomputation `p = 4068/10001 = 0.406759`, consistent with `MW p = 0.5207`); and (4) `200-211.975 d^-1` high-frequency `roAp` edge recovery drops to `71.6-88.0%`, separating processed-curve sensitivity (`B · E2 · [NULL]`) from un-diluted stellar transfer (`B · E1 · [NULL]`).
- **GitHub Release (`v1.0.0`, full 69-file bundle + R1 & R2 referee audits):** [https://github.com/Belzedar94/galah-dr4-twelve-extreme-ree-ap-candidates/releases/tag/v1.0.0](https://github.com/Belzedar94/galah-dr4-twelve-extreme-ree-ap-candidates/releases/tag/v1.0.0)
- **Permanent Zenodo Archive (DOI):** [10.5281/zenodo.25439965](https://doi.org/10.5281/zenodo.25439965)
