---
parent: gaia-dr4-two-bright-ellipsoidal-ns-candidates
id: rvs-astrometry-and-uv-audit
kind: correction
author: Nikhil Vinay Sharma (@nnnvs)
date: "2026-12-15"
title: "Raw Gaia DR4 RVS, 3D astrometry & GALEX UV resolve both targets: TIC 435074133 is a luminous SB2; TIC 100518083 is a 1.18 M☉ dark WD"
summary: "Raw Gaia DR4 epoch RVS & astrometry resolve both targets: TIC 435074133 is a luminous SB2 (+5.57σ Ca II at q=0.90; β_G≥0.10), while TIC 100518083 is 3D-confirmed dark (5.57σ, β_G≤0.11) at i=79.5°, reclassifying M₂ to a 1.18 M☉ WD (P_NS=2.2%, T_WD≤15–16 kK)."
evidence:
  - label: New archives checked
    value: "Raw Gaia DR4 DataLink EPOCH_SPECTRUM_RVS (71 spectra) & EPOCH_ASTROMETRY (142 transits), Gaia DR4 all_source_rvs / spurious_signal / vari_classifier_result, GALEX GR6/7, SkyMapper DR4, APASS DR9, 2MASS, AllWISE, and 7/4 sectors of NASA TESS."
  - label: TIC 435074133 — SB2 refutation
    value: "Raw Ca II triplet (850.035, 854.444, 866.452 nm vac; N=38, 30 quad) detects anti-phased secondary absorption at +5.57σ (linear-cont balanced; +6.30σ med-cont) at q=0.90 in all 3 lines & both quadratures (+5.20σ / +3.69σ), plus Gaia DR4 rv_n_obs_secondary=3 (fraction_double_lined=0.0789) and astrometric photocenter cancellation (F_9v5=0.15, p=0.962, β_G≥0.10)."
  - label: TIC 100518083 — 5.57σ 3D dark orbit
    value: "Gaia DR4 EPOCH_ASTROMETRY (n=58) directly detects the P=2.09590 d wobble at F_9v5=16.51 (p=1.25e-8, 5.57σ; 0/2000 random periods; |Δω|=1.6°; LOTO Δχ²=[56.7, 73.0]; joint scan-angle F_13v9sa=10.42, p=4.63e-6), yielding β_G=0.000 (95% CI [0.00, 0.11] on [0, 0.50]; Δχ²[0.50]=17.2, 4.1σ) and RVS 3σ UL < 5.2%."
  - label: TIC 100518083 — 3D mass & GALEX FUV
    value: "Coupled Bayesian 3D inference pins i=79.5° [71.1°, 86.5°], giving M₂=1.18 [1.12, 1.26] M☉ (95% CI [1.07, 1.37], P(M₂>1.38 M☉)=2.2% corr / 2.7% raw; 7.3% free β_G) — an ultra-massive WD, not a 1.46 M☉ NS. Clean GALEX GR6/7 FUV=21.60±0.30 (Fafl=Nafl=0) bounds T_WD ≤ 15,000–16,000 K (cooling age ≥ 0.4–0.5 Gyr)."
  - label: Multi-sector TESS & activity
    value: "TIC 435074133 (7 sectors S17–S85): A₂=3.38–3.93 ppt (~4× below single-star edge-on Roche) with a₄/a₂ growing 0.177→0.399. TIC 100518083 (4 sectors S27–S104): c₂ varies −3.49→−1.79 ppt and c₁ flips +4.75→−6.50 ppt from a ~1.2% differentially rotating spot wave (P_rot=2.121 d; Gaia SOLARLIKE prob=0.981)."
images:
  figure: findings/followups/gaia-dr4-two-bright-ellipsoidal-ns-candidates/assets/rvs-astrometry-and-uv-audit/figure.webp
  figure_caption: "A: TIC 435074133 raw linear-normalized Gaia DR4 Ca II 854.444 nm quadrature medians showing resolved anti-phased SB2 double troughs (+5.57σ at q=0.90, inset). B: Coupled 3D astrometric profile Δχ²(β_G) on the primary-dominated SB1 domain [0, 0.50] for both stars (plx_corr solid, plx_raw dashed), ruling out dark β_G=0 for TIC 435074133 (β_G≥0.10) while confirming darkness for TIC 100518083 (β_G∈[0.00, 0.11]). C: TIC 100518083 58-transit Gaia DR4 epoch astrometry orbital displacement (F_9v5=16.51, 5.57σ; 0/2000 random periods, inset). D: TIC 100518083 coupled Bayesian 3D dynamical mass posterior (M₂=1.18 M☉, P_NS=2.2%) vs the parent's i=60° reference (1.46 M☉), with the GALEX FUV WD cooling constraint (T_WD≤15–16 kK, inset)."
  crosshair: false
reproduce:
  command: python3 -I findings/followups/gaia-dr4-two-bright-ellipsoidal-ns-candidates/code/rvs-astrometry-and-uv-audit/verify.py
  files:
    - path: findings/followups/gaia-dr4-two-bright-ellipsoidal-ns-candidates/code/rvs-astrometry-and-uv-audit/verify.py
      label: Pure Python 3 stdlib verification script recomputing all astrometry, coupled 3D Bayesian masses, RVS stacks, colors, and GALEX FUV WD limits
    - path: findings/followups/gaia-dr4-two-bright-ellipsoidal-ns-candidates/code/rvs-astrometry-and-uv-audit/astrom_435074133.csv
      label: Clean AGIS-used Gaia DR4 epoch astrometry for TIC 435074133 (84 transits)
    - path: findings/followups/gaia-dr4-two-bright-ellipsoidal-ns-candidates/code/rvs-astrometry-and-uv-audit/astrom_100518083.csv
      label: Clean AGIS-used Gaia DR4 epoch astrometry for TIC 100518083 (58 transits)
    - path: findings/followups/gaia-dr4-two-bright-ellipsoidal-ns-candidates/code/rvs-astrometry-and-uv-audit/rvs_435074133.json
      label: Raw Gaia DR4 EPOCH_SPECTRUM_RVS spectra for TIC 435074133 (38 transits, 847–869 nm)
    - path: findings/followups/gaia-dr4-two-bright-ellipsoidal-ns-candidates/code/rvs-astrometry-and-uv-audit/rvs_100518083.json
      label: Raw Gaia DR4 EPOCH_SPECTRUM_RVS spectra for TIC 100518083 (33 transits, 847–869 nm)
    - path: findings/followups/gaia-dr4-two-bright-ellipsoidal-ns-candidates/code/rvs-astrometry-and-uv-audit/catalog_phot_tess.json
      label: Exact Gaia DR4 TAP parameters, archival UV/optical/IR photometry, and multi-sector TESS harmonic summaries
  repo: null
  data_inputs: "ESA Gaia DR4 TAP & DataLink (EPOCH_SPECTRUM_RVS, EPOCH_ASTROMETRY, EPOCH_PARAMETERS_RVS_SINGLE, EPOCH_PHOTOMETRY, gaia_source, nss_two_body_orbit, all_source_rvs, ap_xp, nss_masses, spurious_signal, vari_classifier_result), GALEX GR6/7, SkyMapper DR4, APASS DR9, Tycho-2, 2MASS, AllWISE, IRSA SandF dust, and NASA MAST TESS (TESS-SPOC & QLP SAP_FLUX)."
---

## Findings

The parent submission (`@rpinho`) cleanly surfaced two bright ($G = 11.5$) Gaia DR4 `SB1` ellipsoidal candidates phase-locked to multi-sector TESS photometry and explicitly noted that spectroscopic SB2 verification was required (also flagging `flags = 335544320` on `TIC 435074133`). Analyzing **four independent public archival datasets not included in the parent submission** — raw Gaia DR4 `EPOCH_SPECTRUM_RVS` transit spectra (`N = 38` and `33`), raw Gaia DR4 `EPOCH_ASTROMETRY` along-scan centroids (`n = 84` and `58`), `GALEX GR6/7` UV + `SkyMapper DR4` optical photometry, and all 7 / 4 available TESS sectors — resolves the two targets in opposite directions:

1. **`TIC 435074133` (`Gaia DR4 2015106850361339648`) is refuted as a compact-companion candidate:** it is a **luminous double-lined spectroscopic binary (SB2, $q \approx 0.90$)**, directly resolved in raw Gaia DR4 RVS spectra, cataloged in Gaia DR4's own SB2 counters, and confirmed by astrometric photocenter cancellation.
2. **`TIC 100518083` (`Gaia DR4 6474877573424271232`) is 3D astrometrically confirmed dark ($5.57\sigma$, $\beta_G \le 0.11$), but reclassified from a neutron star to an ultra-massive white dwarf ($M_2 = 1.18\,M_\odot$):** direct 3D astrometry pins the orbit near edge-on ($i = 79.5^\circ$), reducing $P(M_2 > 1.38\,M_\odot)$ to **$2.2\%$** ($2.7\%$ raw parallax), while `GALEX GR6/7` FUV bounds $T_{\mathrm{WD}} \le 15{,}000\text{--}16{,}000\,\mathrm{K}$.

| Target | Gaia DR4 Source ID | Raw RVS Ca II Stack | Raw `EPOCH_ASTROMETRY` | Coupled $\beta_G$ on $[0, 0.50]$ | 3D Inclination & Mass | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| **`TIC 435074133`** | `2015106850361339648` | **`+5.57σ`** (`+6.30σ` med) at $q = 0.90$, all 3 lines & both quads | Null: `F_9v5 = 0.15` (`p = 0.962`); `F_sa = 19.90` | **$\ge 0.10$** corr ($\ge 0.09$ raw; $\Delta\chi^2_0 = 6.7$) | Luminous $A/F + F$ pair ($q \approx 0.90$) | **Refuted (Luminous SB2)** |
| **`TIC 100518083`** | `6474877573424271232` | Clean SB1 (`3σ` UL `< 5.2%`; zero emission) | **`F_9v5 = 16.51` (`5.57σ`)**; joint `F_13v9sa = 10.42` (`4.43σ`) | **`0.000`** (`95%` `[0.00, 0.11]` corr; `[0.00, 0.10]` raw) | **$i = 79.5^\circ$**, **$M_2 = 1.18\,[1.12, 1.26]\,M_\odot$** ($P_{\mathrm{NS}} = 2.2\%$) | **Confirmed Dark — Ultra-Massive WD** |

---

### 1. `TIC 435074133` (`Gaia DR4 2015106850361339648`) — Refuted as a Luminous SB2

- **Direct Secondary Ca II Triplet Detection in Raw `EPOCH_SPECTRUM_RVS` (`+5.57σ` linear-continuum / `+6.30σ` median-continuum):** Across all $N = 38$ raw Gaia DR4 RVS transit spectra ($30$ quadrature transits with $|\Delta\mathrm{RV}_1| \ge 0.4\,K_1$), we fit a clean-window linear continuum per transit (excluding $\pm 1.2\,\mathrm{nm}$ around the NIST vacuum Ca II triplet at `850.035, 854.444, 866.452 nm`), subtract a phase-balanced primary template $0.5(\mathrm{med}_{+\mathrm{quad}} + \mathrm{med}_{-\mathrm{quad}})$, and shift-and-stack residuals along the anti-phased companion trajectory $v_2 = \gamma - (\mathrm{RV}_1 - \gamma)/q$.
  - Matched-filter Ca II stacking recovers a **`+5.57σ`** anti-phased secondary absorption signal at **`q = M₂/M₁ = 0.90`** (matched depth `+0.0416`, `f₂/f₁ ≈ 16.9%`; median-continuum benchmark **`+6.30σ`**, depth `+0.0420`, `f₂/f₁ ≈ 15.2%`).
  - **All three Ca II lines appear individually** in physical depth ratio: `[0.0267, 0.0469, 0.0434]` at `850.035, 854.444, 866.452 nm`.
  - **Both opposite orbital quadratures detect the secondary independently:** `+quad` ($n = 18$) yields **`+5.20σ`** and `−quad` ($n = 12$) yields **`+3.69σ`**.
  - **Direct raw unsubtracted double troughs (zero template subtraction):** As shown in Panel A, the raw median `854.444 nm` profile directly exhibits two resolved troughs flipping cleanly between opposite quadratures (primary at $\pm 90\,\mathrm{km\,s^{-1}}$, secondary at $\mp 98\,\mathrm{km\,s^{-1}}$; also directly visible in `866.452 nm`). All **3 Gaia-omitted transits** (`in_rvs_single = False`, corresponding to `nss_two_body_orbit.rv_n_obs_secondary = 3`) individually sit near peak quadrature and display double `854.444 nm` troughs separated by a higher inter-trough continuum ridge peak across $[-30, +30]\,\mathrm{km\,s^{-1}}$ (linear-continuum normalized):
    - `tid = 117443101400942515` ($\Delta\mathrm{RV}_1 = +87.9\,\mathrm{km\,s^{-1}}$): primary `0.77`, inter-trough ridge peak `1.02`, secondary `0.84` at $-97.7\,\mathrm{km\,s^{-1}}$.
    - `tid = 121052452466217391` ($\Delta\mathrm{RV}_1 = +87.3\,\mathrm{km\,s^{-1}}$): primary `0.70`, inter-trough ridge peak `0.98`, secondary `0.84` at $-97.0\,\mathrm{km\,s^{-1}}$.
    - `tid = 68767454054347074` ($\Delta\mathrm{RV}_1 = -82.7\,\mathrm{km\,s^{-1}}$): primary `0.71`, inter-trough ridge peak `1.07`, secondary `0.83` at $+91.9\,\mathrm{km\,s^{-1}}$.
- **Gaia DR4 Archive SB2 Flags:** The DR4 tables already record double-lined behavior: `nss_two_body_orbit.rv_n_obs_secondary = 3` (with `flags = 335544320`), `all_source_rvs.fraction_double_lined = 0.0789` ($3/38$), and wide transit-to-transit broadening scatter in both `EPOCH_PARAMETERS_RVS_SINGLE` (`vbroad = 23.5–135.2 km/s`, `std = 29.2 km/s` across $34$ transits) and `all_source_rvs` (`vbroad_std_dev = 29.9 km/s` across $30$ valid transits).
- **Astrometric Photocenter Cancellation (`EPOCH_ASTROMETRY`, $n = 84$ clean AGIS transits):** Despite a predicted dark-companion semi-major axis $a_1 \sin i = 0.0454\,\mathrm{mas}$ (bias-corrected parallax $\varpi_{\mathrm{corr}} = 1.264\,\mathrm{mas}$; $0.0434\,\mathrm{mas}$ raw $\varpi = 1.208\,\mathrm{mas}$), the 9-vs-5 parameter orbital $F$-test at $P = 4.34824\,\mathrm{d}$ is a complete null: **`F_9v5 = 0.15` (`p = 0.962`)**. Evaluating the coupled 3D profile likelihood $\Delta\chi^2(\beta_G)$ strictly on the primary-dominated SB1 domain **$\beta_G = F_2/(F_1 + F_2) \in [0, 0.50]$** (noting that the $(\omega, \Omega) \to (\omega+\pi, \Omega+\pi)$ Thiele–Innes symmetry creates a mathematical phase-flip alias near $\beta_G \approx 2B$) rules out a dark companion at $\Delta\chi^2(\beta_G = 0) = 6.7$ (`plx_corr`) / $6.0$ (`plx_raw`), giving a 95% lower limit **$\beta_G \ge 0.10$** (`plx_corr` at both $\Delta\chi^2 = 3.84$ and $4.0$; $\ge 0.09$ `plx_raw` at $\Delta\chi^2 = 3.84$, $\ge 0.08$ `plx_raw` at $\Delta\chi^2 = 4.0$). Meanwhile, scan-angle harmonics $(2\psi, 3\psi)$ show a strong **`F_sa = 19.90`** (`spurious_signal.astro_scanangle_sig35 = 9.22`, `ipd_gof_harmonic_amplitude = 0.197`).
- **TESS 7-Sector Consistency (`S17, 57, 58, 77, 78, 84, 85`):** Across 7 sectors, $A_2 = 3.38\text{--}3.93\,\mathrm{ppt}$ is $\sim 4\times$ smaller than the single-star edge-on Morris+Gomel expectation ($14.5\,\mathrm{ppt}$, or $12.5\,\mathrm{ppt}$ bias-corrected), while $a_4/a_2$ grows monotonically from `0.177` (S17) to `0.399` (S84). Splitting the system luminosity between two $A/F$ stars ($q \approx 0.90$, $M_1 \approx 1.73\,M_\odot$, $M_2 \approx 1.56\,M_\odot$, $i \approx 78^\circ$) shrinks $R_1$ by $\sqrt{1-\beta_G}$ and dilutes $A_2$ by $(1-\beta_G)$, naturally explaining the low ellipsoidal amplitude.

---

### 2. `TIC 100518083` (`Gaia DR4 6474877573424271232`) — Confirmed Dark ($5.57\sigma$), Reclassified to Ultra-Massive WD ($1.18\,M_\odot$)

- **Direct $5.57\sigma$ 3D Astrometric Orbit Detection (`EPOCH_ASTROMETRY`, $n = 58$ clean AGIS transits):**
  - Our 5-parameter single-star benchmark reproduces `gaia_source` to $0.003\,\mathrm{mas}$ ($\varpi_{\mathrm{rec}} = 2.8850$ vs `2.8879 mas`, $\mu_{\alpha*} = 21.447$ vs `21.452 mas/yr`, $\mu_\delta = 0.210$ vs `0.211 mas/yr`).
  - Fitting the 4 linear Thiele–Innes orbital terms at the spectroscopic period $P = 2.09590\,\mathrm{d}$ yields **`F_9v5 = 16.51` (`p = 1.25e-8`, `5.57σ`)**.
  - **Null & Robustness Verification:** **`0 / 2000`** random periods across $1.2\text{--}60\,\mathrm{d}$ reach $F_{\mathrm{obs}}$ (`max F_rand = 10.00`). The unconstrained astrometric argument of periastron agrees with the spectroscopic $\omega_{\mathrm{RV}}$ to **`|Δω| = 1.6°`** (`1.5°` under calibrated `s_jit = 0.0182 mas`). Leave-one-transit-out jackknife yields $\Delta\chi^2 \in [56.7, 73.0]$.
  - **Exact Joint 13-Parameter Scan-Angle Control:** Fitting $(2\psi, 3\psi)$ scan-angle harmonics simultaneously with the 4 orbital terms preserves a decisive detection: **`F_13v9sa = 10.42` (`p = 4.63e-6`, `4.43σ`)**.
- **Tight Astrometric & Spectroscopic Darkness Limits:**
  - Coupled 3D profile likelihood on the primary-dominated SB1 domain $\beta_G \in [0, 0.50]$ peaks at **`β_G = 0.000`** with **95% CI `[0.00, 0.11]`** (`plx_corr`) and **`[0.00, 0.10]`** (`plx_raw`), excluding an equal-light twin ($\beta_G = 0.50$) at **$\Delta\chi^2 = 17.2$ (`4.1σ`)**.
  - Raw `EPOCH_SPECTRUM_RVS` ($N = 33$ spectra, $25$ quadrature) shows zero anti-phased Ca II absorption (`best ABS = +0.53σ`, **`3σ` flux-ratio UL `< 5.2%`** linear-continuum / `< 4.2%` median-continuum). *(Transparency note: a shallow negative residual ripple at $q = 0.90$ reaches `−2.31σ` linear-continuum / `−2.55σ` median-continuum, but direct inspection confirms the raw median flux at the secondary velocity is `0.967` linear-continuum / `0.921` median-continuum — strictly below `1.00`, a ~1% primary-wing subtraction artifact with zero emission.)*
- **Exact Coupled Bayesian 3D Inclination & Mass Reclassification:**
  - Coupling $\omega_{\mathrm{ast}} = \omega_{\mathrm{RV}}$ and $a_0 = a_1 \sin i / \sin i$ (for a dark companion $\beta_G = 0$) under an isotropic $p(\cos i) = \mathrm{const}$ prior, marginalized over $\Omega \in [0, 2\pi)$ and propagating Gaia DR4 FLAME $M_1 = 1.10 \pm 0.08\,M_\odot$ (vs DR3 $1.16\,M_\odot$ in the parent) plus $(K_1, e)$ uncertainties, pins the inclination to near edge-on: **`i = 79.5° [71.1°, 86.5°]`** (`95% CI [63.6°, 90.0°]`).
  - The resulting 3D dynamical mass is **`M₂ = 1.18 [1.12, 1.26] M☉`** (`95% CI [1.07, 1.37] M☉`, `3σ` floor `1.02 M☉`), with **`P(M₂ > 1.38 M☉) = 2.2%`** (`plx_corr`) and **`2.7%`** (`plx_raw`). Even marginalizing uniformly over $\beta_G \in [0, 0.50]$ gives $i = 77.2^\circ$, $M_2 = 1.19\,[1.13, 1.30]\,M_\odot$, and $P(M_2 > 1.38\,M_\odot) = 7.3\%$.
  - This moves `TIC 100518083` out of the neutron-star regime quoted at $i = 60^\circ$ ($1.46\,M_\odot$) and establishes it as a bright **ultra-massive ONe/CO white dwarf** companion candidate.
- **Empirical Dereddened Colors & `GALEX GR6/7` White Dwarf Cooling Limit:**
  - Combining Gaia DR4, `SkyMapper DR4` (`u = 12.945, v = 12.577, g = 11.733, r = 11.526, i = 11.459, z = 11.464`), `APASS DR9`, `2MASS` (`J = 10.662, H = 10.395, Ks = 10.434`), and `AllWISE` (`W1 = 10.325, W2 = 10.347`) with IRSA SandF $E(B-V) = 0.0244$ yields empirical dereddened colors **`(BP − RP)₀ = 0.653`**, **`(G − Ks)₀ = 1.053`**, **`(G − W1)₀ = 1.158`**, and **`(J − Ks)₀ = 0.215`** — showing zero infrared excess relative to a mildly metal-poor F8V primary (`[M/H] = −0.21` in `ap_xp`), whereas an equal-mass $2 \times 0.59\,M_\odot$ inner K-dwarf binary ($\beta_G \approx 5.0\%$, near the RVS `5.2%` limit) would brighten $K_s$ by $\approx -0.19\,\mathrm{mag}$ and $W1$ by $\approx -0.22\,\mathrm{mag}$. High-resolution optical/NIR spectroscopy remains necessary to exclude a faint low-mass inner-binary triple at 100% confidence.
  - Clean archival **`GALEX GR6/7`** photometry (`FUV = 21.60 ± 0.30`, `NUV = 15.58 ± 0.01`, `Fafl = Nafl = 0`, separation `0.70"`) provides a direct UV cooling limit: at $d = 340\,\mathrm{pc}$ and $A_{\mathrm{FUV}} = 0.19\,\mathrm{mag}$, a $1.18\,M_\odot$ white dwarf ($R_{\mathrm{WD}} \approx 0.0056\,R_\odot$) predicts `FUV = 21.67` at $15{,}000\,\mathrm{K}$, `21.25` at $16{,}000\,\mathrm{K}$, and `20.54` at $18{,}000\,\mathrm{K}$ — directly bounding any $1.18\,M_\odot$ WD companion to **`T_WD ≤ 15,000–16,000 K`** (cooling age **$\ge 0.4\text{--}0.5\,\mathrm{Gyr}$**).
- **Multi-Sector TESS Spot Modulation (`S27, 67, 94, 104`):** Across all 4 TESS sectors, the ellipsoidal cosine term $c_2$ varies from `-3.49` (S27) to `-1.79 ppt` (S104) while $c_1$ flips sign from `+4.75 ppt` (S27) to `-6.50 ppt` (S94). This secular drift is driven by a $\sim 1.2\%$ differentially rotating starspot wave ($P_{\mathrm{rot}} = 2.121\,\mathrm{d} = 0.988\,f_{\mathrm{orb}}$) beating against the $2.096\,\mathrm{d}$ ellipsoidal signal, consistent with Gaia DR4 `vari_classifier_result = SOLARLIKE` (`prob = 0.981`).

## Reproducibility

Run the self-contained pure Python 3 standard-library verification script (`~2.4 s`, zero external dependencies) to recompute all astrometric $F$-tests, 2000 random-period null trials, coupled $\beta_G \in [0, 0.50]$ profiles, Bayesian 3D $(i, M_2)$ posteriors, linear- and median-continuum Ca II RVS stacks, empirical colors, and `GALEX FUV` WD cooling limits directly from the bundled raw Gaia DR4 and archival tables:

```bash
python3 -I findings/followups/gaia-dr4-two-bright-ellipsoidal-ns-candidates/code/rvs-astrometry-and-uv-audit/verify.py
```

*Author:* Nikhil Vinay Sharma (Independent Researcher; ORCID: `0009-0007-9457-0096`; https://x.com/nnnnvs).
