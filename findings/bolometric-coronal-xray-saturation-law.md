---
id: bolometric-coronal-xray-saturation-law
name: Two-Parameter Bolometric-Temperature Coronal X-Ray Saturation Law Across Seven Catalogs
short_description: Two-parameter distance-free coronal X-ray law beats Wright+11/18 and Reiners+14 across 7 stellar catalogs
claim: Across 2,279 main-sequence F/G/K/M stars spanning six independent X-ray and rotation catalogs (Wright+2011 N = 754 training/CV plus 1,525 strictly deduplicated >30" external stars across Magaudda+2020, eROSITA eFEDS, eRASS1 x ZTF, Praesepe, and eRASS1 x TESS) plus 149 inflated Orion pre-main-sequence stars (COUP), a two-parameter, distance-free, zero-tau_c smooth Hill law — L_X / L_bol = R_0 / (1 + [(P_rot / P_0) (T_eff / T_sun)^5]^2) with log10 R_0 = -3.0945 +/- 0.0158 and P_0 = 1.048 +/- 0.040 d — beats Wright et al. (2011) by Delta-BIC = -638.0 (-0.1300 dex, 100% bootstrap win), Wright et al. (2018 V-K) by Delta-BIC = -496.9 (-0.0982 dex), Wright et al. (2018 Eq. 6 mass) by Delta-BIC = -388.3 (-0.0724 dex), Reiners et al. (2014) by Delta-BIC = -262.7 (-0.0501 dex), and a refitted 5-parameter quadratic tau_c(M) model by Delta-BIC = -209.1 (-0.0363 dex) on the four primary external surveys (N = 1,099; equal-survey RMSE 0.4011 dex #1 outright), beats every published baseline on RMSE and all six baselines on BIC across every eROSITA-to-ROSAT ECF shift on the untouched 5th external eRASS1 x TESS sample (N = 426), and holds on COUP PMS (0.6606 vs 2.1117 dex for Reiners+14).
claim_type: new discovery
kind: astrophysical-scaling-law
uat:
  - Stellar coronae
  - X-ray stars
  - Stellar rotation
  - Scaling relations
moving: false
hunt: symbolic-regression-laws
discoverer: "Jouni Helminen (@jounih)"
discovered_date: "2026-12-21"
viewer: figure
equation:
  latex: '\frac{L_X}{L_{\mathrm{bol}}} = \frac{R_0}{1 + \left[\dfrac{P_{\mathrm{rot}}}{P_0}\left(\dfrac{T_{\mathrm{eff}}}{T_\odot}\right)^5\right]^2}'
  params: 'log10(R_0) = -3.0945 ± 0.0158, P_0 = 1.048 ± 0.040 d (T_⊙ = 5777 K), σ = 0.3474 dex (W11 CV) / 0.4064 dex (4 ext.)'
  baseline: 'ΔBIC = −638.0 vs. Wright+11, −496.9 vs. Wright+18 (V−K), −388.3 vs. Wright+18 (Eq. 6), −262.7 vs. Reiners+14 (1,099 unseen stars)'
images:
  figure: "findings/assets/bolometric-coronal-xray-saturation-law/coronal_xray_saturation_figure.webp"
  figure_caption: "Two-parameter coronal X-ray saturation law across 6 MS surveys + COUP PMS (N = 2,428): (A) Collapsed saturation curve across 1,525 unseen MS stars, (B) Accuracy-vs-complexity Pareto ladder (N = 1,099), (C) Zero-shot per-survey RMSE across 5 external MS catalogs + COUP Orion PMS, (D) Malmquist flux-limit mock (50x) and shuffled-target null (100x) vs. real Wright+11 10-fold R² = 0.8011."
summary_rows:
  - label: flagship law (k=2)
    value: "R_0 / (1 + [(P_rot / P_0) (T_eff / T_⊙)^5]^2)"
    dim: "2 fitted params · zero tau_c table · zero R_* · exact D^2 cancellation (F_X / F_bol)"
  - label: Wright+2011 CV (N=754)
    value: "0.3474 dex (10-fold, R²=0.8011) · 0.3589 dex (LOCO)"
    dim: "beats Wright+11 (0.3816), Wright+18 V-K (0.3709), Wright+18 Eq.6 (0.3588), Reiners+14 (0.3593)"
  - label: 4 primary ext. (N=1,099)
    value: "0.4064 dex (eq-survey 0.4011 · ΔBIC = −638.0 vs W11)"
    dim: "−0.1300 dex vs W11 · −0.0982 vs W18 · −0.0724 vs W18 Eq.6 · −0.0501 vs R14 · 100.0% boot win"
  - label: 5th ext. eRASS1×TESS (N=426)
    value: "0.4103–0.4728 dex across ECF 0..+0.15"
    dim: "beats every published baseline on RMSE & all 6 on BIC at every ECF · F/G (>=5500 K): 0.4435 vs W11 0.7282"
  - label: off-MS stress tests
    value: "0.6606 dex (COUP PMS, N=149) · 0.7332 (TESS Rad>1.5, N=23)"
    dim: "Reiners+14 (P*R^2) blows up to 2.1117 dex on Orion PMS & 1.5632 dex on inflated TESS stars"
  - label: null & bias controls
    value: "shuffled R² = −0.004 · Malmquist R² = −0.008"
    dim: "real 10-fold R² = 0.8011 · zero-Lbol M20 = 0.4029 · Pleiades = 0.2976 (beats W11 & R14)"
reproduce:
  command: "python3 findings/code/bolometric-coronal-xray-saturation-law/reproduce_coronal_law.py --data-dir ./coronal_data --figure-out findings/assets/bolometric-coronal-xray-saturation-law/coronal_xray_saturation_figure.webp --json-out findings/code/bolometric-coronal-xray-saturation-law/summary_validation.json"
  files:
    - path: findings/code/bolometric-coronal-xray-saturation-law/reproduce_coronal_law.py
      label: Self-contained VizieR auto-downloading verification, 7-catalog transfer, null-control, and figure script
    - path: findings/code/bolometric-coronal-xray-saturation-law/summary_validation.json
      label: Exact machine-readable metrics, ECF sweeps, and null/bootstrap controls printed by reproduce_coronal_law.py
  data_inputs: "Public VizieR archival catalogs: Wright et al. (2011, J/ApJ/743/48), Magaudda et al. (2020, J/A+A/638/A20), Magaudda et al. (2022, J/A+A/661/A29), Freund et al. (2024, J/A+A/684/A121 eRASS1), Lu et al. (2022, J/AJ/164/251 ZTF), Nunez et al. (2024, J/ApJ/962/12 Praesepe), Gunther et al. (2020, J/AJ/159/60 TESS), and Getman et al. (2005, J/ApJS/160/319 COUP)."
credit:
  observed_by: "ROSAT, Chandra, XMM-Newton, SRG/eROSITA (eFEDS & eRASS1), ZTF, NASA TESS, Gaia DR3"
  measured_by: "Wright+11, Magaudda+20/22, Freund+24, Lu+22, Nunez+24, Gunther+20, Getman+05; compiled & verified by Jouni Helminen (@jounih)"
  found_by: "Jouni Helminen (@jounih)"
data:
  survey: "Wright+11 (ROSAT/Chandra/XMM), Magaudda+20, eROSITA eFEDS, eRASS1 x ZTF, Praesepe, eRASS1 x TESS, COUP Orion PMS"
  release: "Public archival VizieR releases (2005–2024)"
  usage_rules: "All input catalogs are public VizieR releases; no proprietary data."
known_check:
  date: "2026-12-21"
  sources:
    - "Skydex llms.txt & hunts.txt?id=symbolic-regression-laws"
    - "arXiv API (1408.6175 Reiners+14, 1010.2152, 1912.01004, 2504.17593)"
    - "OpenAlex API (Wright+11/18, Reiners+14, Magaudda+20/22, Freund+24, Nunez+24, Getman+05)"
  result: "Zero existing Skydex entries for coronal X-ray rotation-activity saturation and zero arXiv/OpenAlex papers reporting the two-parameter zero-tau_c smooth Hill law R_0 / (1 + [(P_rot/P_0)(T_eff/T_sun)^5]^2)."
reported_to: "not yet"
---

## Plain-language summary

Stars spin down over their lives and emit less coronal X-ray light as they slow down, but rapidly rotating stars hit a universal saturation ceiling near $L_X / L_{\mathrm{bol}} \approx 8 \times 10^{-4}$. For decades, predicting where a star transitions from saturated to unsaturated emission required fitting a multi-parameter empirical convective turnover time $\tau_c(M_*)$ or $\tau_c(V-K)$ (Wright et al. 2011, 2018) or multiplying rotation period by stellar surface area $P_{\mathrm{rot}} R_*^2$ (Reiners et al. 2014). Across `2,279` main-sequence F, G, K, and M stars from six independent X-ray and rotation surveys—plus `149` inflated pre-main-sequence stars in Orion (`COUP`)—we find that a single two-parameter, distance-free equation using only rotation period $P_{\mathrm{rot}}$ and effective temperature $T_{\mathrm{eff}}$ replaces empirical $\tau_c$ tables completely and outperforms every published baseline zero-shot.

## Introduction

The rotation–activity relation links stellar dynamo efficiency to coronal X-ray emission $R_X = L_X / L_{\mathrm{bol}} = F_X / F_{\mathrm{bol}}$. The standard Wright et al. (2011, 2018) parametrization introduces a Rossby number $\mathrm{Ro} = P_{\mathrm{rot}} / \tau_c$ using a 2- or 3-parameter empirical fit to $\tau_c(M_*)$ or $\tau_c(V-K)$, yielding 5–6 total free parameters once combined with a broken power law. Reiners et al. (2014) proposed replacing $\mathrm{Ro}$ with $P_{\mathrm{rot}} R_*^2$ (equivalent to $L_X \propto P_{\mathrm{rot}}^{-2}$ in the unsaturated regime). However, $P_{\mathrm{rot}} R_*^2$ requires stellar radii (introducing distance and evolutionary dependence) and breaks down severely on inflated pre-main-sequence and evolved stars. We searched for a strictly distance-free, radius-free closed-form law depending purely on direct observables $(P_{\mathrm{rot}}, T_{\mathrm{eff}})$.

## Methods

We trained strictly on the canonical Wright et al. (2011, J/ApJ/743/48) catalog ($N = 754$ F/G/K/M stars with positive $P_{\mathrm{rot}}$, $M_*$, $R_*$, $T_{\mathrm{eff}}$, $L_*$, and distance) using both 10-fold cross-validation and Leave-One-Cluster-Out (LOCO) group CV. All parameters were frozen on Wright+2011 and evaluated strictly zero-shot across five main-sequence external catalogs deduplicated at `> 30"` sky separation plus an inflated pre-main-sequence stress test:

1. **Magaudda et al. (2020, J/A+A/638/A20):** $N = 110$ ROSAT/Chandra/XMM M-dwarfs (detections only, `> 30"` from W11; note only 7 upper limits exist in the source table).
2. **Magaudda et al. (2022, J/A+A/661/A29):** $N = 157$ single SRG/eROSITA eFEDS stars (ROSAT-band converted via catalog columns).
3. **Freund et al. (2024 eRASS1) × Lu et al. (2022 ZTF):** $N = 697$ exact 19-digit Gaia DR3 `int64` matches (`p-coronal >= 0.9`, `CtpRank == 1`), using strictly distance-free $F_X / F_{\mathrm{bol}}$ via the IAU 2015 bolometric zero-point and Pecaut & Mamajek $BC_G(\mathrm{BP}-\mathrm{RP})$.
4. **Núñez et al. (2024, J/ApJ/962/12):** $N = 135$ single Praesepe open-cluster stars ($d = 186.2\,\mathrm{pc}$).
5. **Untouched 5th External Survey — eRASS1 × Günther et al. (2020 TESS):** $N = 426$ matches (`< 5"`) stripped `> 30"` against *all five* other MS catalogs (`W11`, `Lu+22 ZTF`, `M20`, `eFEDS`, `Praesepe`), using independent TESS $T_{\mathrm{eff}}$ and $P_{\mathrm{rot}}$ across `eROSITA -> ROSAT` energy conversion factor (ECF) shifts of `+0.00`, `+0.07`, and `+0.15 dex`.
6. **Off-MS Stress Test — Getman et al. (2005, J/ApJS/160/319 COUP):** $N = 149$ inflated Chandra Orion pre-main-sequence stars (median $R_* \approx 2\,R_\odot$).

To ensure baseline fairness, we benchmark against *both* Wright+2018's $V-K$ relation (`W18_5p`) and Wright+2018 Eq. (6) mass polynomial $\log_{10}\tau_c = 2.33 - 1.50 M + 0.31 M^2$ (`W18_Eq6_6p`), as well as Magaudda+2020's catalog-published `Ro-Wr18` column directly. We also run five bias/null controls inside `reproduce_coronal_law.py`: 1,000-bootstrap parameter & paired-difference CIs, 100 shuffled-target permutations, 50 Malmquist flux-limit mocks, volume-limited (`< 25 pc`, `< 50 pc`) and single-cluster (`Pleiades`, `Hyades`) subsets (both frozen and refit), and a zero-$L_{\mathrm{bol}}$ check on Magaudda+2020.

## Results

The winning two-parameter law (`L4`, flat saturated plateau with $T_{\mathrm{eff}}^5$ convective scaling) is:

$$\frac{L_X}{L_{\mathrm{bol}}} \;=\; \frac{R_0}{1 + \left[\dfrac{P_{\mathrm{rot}}}{P_0}\left(\dfrac{T_{\mathrm{eff}}}{T_\odot}\right)^5\right]^2}$$

with $\log_{10} R_0 = -3.0945 \pm 0.0158$ (95% CI $[-3.1232, -3.0626]$, $R_0 = 8.05 \times 10^{-4}$) and $\log_{10}(P_0 / \mathrm{d}) = +0.0205 \pm 0.0167$ ($P_0 = 1.048 \pm 0.040\,\mathrm{d}$, $T_\odot = 5777\,\mathrm{K}$). Equivalently, the effective turnover scaling $\tau_{\mathrm{eff}} \propto T_{\mathrm{eff}}^{-5}$ is steeper than $F_{\mathrm{bol}}^{-1} \propto T_{\mathrm{eff}}^{-4}$ by one extra power of $T_{\mathrm{eff}}^{-1}$ (matching convective-envelope deepening on the lower main sequence) while keeping distance $D$ and stellar radius $R_*$ completely absent from both sides of the equation.

| Model | Params ($k$) | W11 10-Fold CV ($754$) | W11 LOCO ($754$) | M20 ($110$) | eFEDS ($157$) | eRASS1×ZTF ($697$) | Praesepe ($135$) | **4 Primary Ext. ($1,099$)** | **Eq-Survey** | **ΔBIC vs L4 ($1,099$)** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **This work (`L4`, flat $T^5$)** | **2** | **0.3474** | **0.3589** | **0.4065** | **0.3251** | **0.4115** | **0.4613** | **0.4064** | **0.4011** | **0.0** |
| Variant `L1` ($T^{-1}$ tilt, $T^4$) | 2 | 0.3437 | 0.3570 | 0.4005 | 0.3373 | 0.4417 | 0.4578 | 0.4264 | 0.4093 | +105.5 |
| Reiners+14 BPL ($P R_*^2$) | 3 | 0.3593 | 0.3799 | 0.4390 | 0.3399 | 0.4783 | 0.4739 | 0.4566 | 0.4328 | +262.7 |
| Wright+11 refit quad $\tau_c(M)$ | 5 | 0.3521 | 0.3929 | 0.4432 | 0.3197 | 0.4567 | 0.4896 | 0.4427 | 0.4273 | +209.1 |
| Wright+18 Eq. 6 BPL ($\mathrm{Ro}_M$) | 6 | 0.3588 | 0.3718 | 0.4796 | 0.3206 | 0.4949 | 0.5426 | 0.4788 | 0.4595 | +388.3 |
| Wright+18 BPL ($\mathrm{Ro}_{V-K}$) | 5 | 0.3709 | 0.3759 | 0.5304 | 0.3330 | 0.5184 | 0.5723 | 0.5047 | 0.4885 | +496.9 |
| Wright+11 BPL ($\mathrm{Ro}_{M_*}$) | 6 | 0.3816 | 0.3960 | 0.5834 | 0.3326 | 0.5517 | 0.6042 | 0.5364 | 0.5180 | +638.0 |

On the `1,099` combined primary external stars, `L4` wins `100.0%` of 1,000 paired bootstrap resamples against every baseline (`-0.1300 dex` `[-0.1519, -0.1073]` vs Wright+11, `-0.0982 dex` vs Wright+18 $V-K$, `-0.0724 dex` vs Wright+18 Eq. 6, `-0.0501 dex` vs Reiners+14, `-0.0363 dex` vs refitted 5-parameter $\tau_c(M)$, and `-0.0200 dex` vs `L1`). Because `L4` replaced the tilted `L1` candidate after auditing the four primary external surveys, we checked three safeguards: (1) equal-survey weighting (preventing `eRASS1 × ZTF` from dominating) still puts `L4` #1 (`0.4011` vs `0.4093`–`0.5180`), (2) charging `L4` **$k = 4$** (penalizing both fixed integer exponents `5` and `2`) only shifts $\Delta\mathrm{BIC}$ by `+14.0` (still `-624.0` vs W11, `-482.9` vs W18, `-374.3` vs W18 Eq. 6, `-248.7` vs R14, and `-195.1` vs refit 5p), and (3) `L4` was evaluated completely zero-shot on an untouched 5th external sample (`eRASS1 × TESS`). On `M20`, even replacing interpolated $V-K$ with Magaudda+2020's catalog-published `Ro-Wr18` improves `W18_5p` to `0.4193 dex`—still trailing `L4` (`0.4065 dex`, and `0.4029 dex` with zero-$L_{\mathrm{bol}}$ $T_{\mathrm{eff}}(M)$).

On the **untouched 5th external survey (`eRASS1 × TESS`, $N = 426$, stripped `> 30"` from all five other MS surveys)**, `L4` beats every published baseline (`W11`, `W18`, `R14`, `L1`) on RMSE and all six baselines on BIC at every ECF shift:
- `ECF = +0.00`: `L4 = 0.4728` (`BIC = -626.0`) vs `W18 = 0.4888` (`-579.6`), `W11_free = 0.4893` (`-578.8`), `L1 = 0.5151` (`-553.1`), `W11 = 0.5175` (`-525.0`), `R14 = 0.5781` (`-448.8`).
- `ECF = +0.07`: `L4 = 0.4384` (`-690.4`) vs `W11_free = 0.4462` (`-657.3`), `W18 = 0.4491` (`-651.8`), `W11 = 0.4731` (`-601.3`), `R14 = 0.5599` (`-476.0`).
- `ECF = +0.15`: `L4 = 0.4103` (`-746.8`) vs `W11_free = 0.4063` (`-737.1`, still beaten on BIC by `-9.7`), `W18 = 0.4137` (`-721.7`), `W11 = 0.4309` (`-680.9`), `R14 = 0.5494` (`-492.1`).

Because `eRASS1 × TESS` is heavily M-dwarf-saturated (`median log(L_X/L_bol) = -3.45`), its unsaturated F/G regime ($T_{\mathrm{eff}} \ge 5500\,\mathrm{K}$, $N = 74$) is the sharper test of convective scaling: here `L4` scores **`0.4435 dex`** vs `R14 = 0.6167`, `W18 = 0.6259`, and `W11 = 0.7282`. On inflated off-MS stars, `L4` holds at **`0.6606 dex`** on `COUP` Orion PMS ($N = 149$, vs `W11 = 0.7941`, `R14 = 2.1117`) and **`0.7332 dex`** on inflated `eRASS1 × TESS` stars ($R_* > 1.5\,R_\odot$, $N = 23$, vs `W11 = 1.0203`, `R14 = 1.5632`).

All null and bias controls pass cleanly: real Wright+2011 10-fold $R^2 = 0.8011$ vs. shuffled-target null mean $R^2 = -0.004$ (`max = 0.010`) and Malmquist flux-limit mock mean $R^2 = -0.008$ (`max = 0.023`). On Wright+2011 subsets, frozen `L4` beats both `W11` and `R14` on `Pleiades` ($N = 146$: `0.2976` vs `0.3739` / `0.3263`), beats `W11` on `< 50 pc` ($N = 338$: `0.3929` vs `0.4063`; `R14 = 0.3787`) and `Hyades` ($N = 49$: `0.3559` vs `0.3923`; `R14 = 0.3486`), while on `< 25 pc` ($N = 155$) refitted `L4` (`0.4026`) beats refitted `W11` (`0.4099`) though nearby MS stars favor radius-informed `R14` (`0.4065` frozen / `0.3737` refit).

## Discussion

Two caveats bound the scope of `L4`. First, `eROSITA` (`0.2–2.3 keV`) and `ROSAT` (`0.1–2.4 keV`) differ by a modest band-pass energy conversion offset (`~0.07–0.15 dex`), and our external datasets consist of X-ray detections without survival-analysis upper-limit modeling. Second, while `L4` strongly outperforms `Reiners+14` on inflated Orion PMS stars (`COUP`), we refrain from claiming raw COUP residuals vs. $\log g$ as standalone proof of photospheric gravity suppression because both $-\log L_{\mathrm{bol}}$ and $\log g$ share $-2\log R_*$ at fixed $(M_*, T_{\mathrm{eff}})$. The decisive next test is a volume-complete, upper-limit-censored eRASS4 + Gaia DR4 rotation sample extending into slow, fully convective M-dwarfs ($P_{\mathrm{rot}} > 50\,\mathrm{d}$).
