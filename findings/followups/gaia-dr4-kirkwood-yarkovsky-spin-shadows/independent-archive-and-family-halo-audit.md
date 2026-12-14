---
parent: gaia-dr4-kirkwood-yarkovsky-spin-shadows
id: independent-archive-and-family-halo-audit
title: "Independent archive, 3-catalog family-halo, circular-shift, pre-Gaia DAMIT, and D_peak Simpson's-paradox audit"
kind: audit
author: Joshua Wolk (@WoshuaJolk)
date: "2026-12-14"
summary: >-
  Six-archive audit confirms the Kirkwood spin-shadow sawtooth (strengthening under 3-catalog halo veto, high-i voids,
  circular shifts p=0.0017, pre-2019 DAMIT +4.7σ), but shows D_peak=11.4 km and τ_coh(5 km)=0.26 Gyr suffer from a
  cavity/albedo/reliability Simpson's paradox.

reproduce:
  command: "uv run --with numpy --with scipy --with requests --with matplotlib --with pillow python3 findings/followups/gaia-dr4-kirkwood-yarkovsky-spin-shadows/code/independent-archive-and-family-halo-audit/audit_kirkwood_spin_shadows.py"
  files:
    - path: findings/followups/gaia-dr4-kirkwood-yarkovsky-spin-shadows/code/independent-archive-and-family-halo-audit/audit_kirkwood_spin_shadows.py
      label: End-to-end independent 6-archive fetcher, family-halo/high-i/large-D controls, circular-shift test, Simpson's-paradox 2D MLE, multi-speed PDE & 3:1 flux decomposition
    - path: findings/followups/gaia-dr4-kirkwood-yarkovsky-spin-shadows/code/independent-archive-and-family-halo-audit/audit_results.json
      label: Compact machine-readable audit statistics for all four independent verification suites
  data_inputs: >-
    Fresh public archive pulls cached outside git: ESA Gaia DR4 TAP (gaiadr4.sso_source, 55,539 spins;
    gaiadr4.asteroid_family_proper_elements, 18,923 family members), AstDyS-2 (all.syn, all.famrec),
    NASA PDS Nesvorny v3.0 families (119 families, 143,711 members), IRSA NEOWISE (neowisesbpropv2, 168,281 rows),
    Zenodo 22812438 (Durech & Hanus 2026, 21,758 models), and authoritative DAMIT tables (pre-2019 & ATLAS 2020 models).

images:
  figure: findings/followups/gaia-dr4-kirkwood-yarkovsky-spin-shadows/assets/independent-archive-and-family-halo-audit/fig_kirkwood_audit.webp
  figure_caption: >-
    (A) Sawtooth survival across AstDyS BG (N=36,081), 3-catalog + 28-box Ultra-Halo Void (N=14,622), high-i BG3
    sin(i_p)>=0.25 (N=4,755), and strictly pre-2019 0%-Gaia DAMIT ground-based models (N=1,039). (B) Forest plot
    showing family excision strengthens the 4-gap cliff (+21.2% in families -> +28.4% in Ultra-Halo Void), while
    large-D (>50-100 km) and orthogonal nulls cleanly vanish. (C) Simpson's paradox behind D_peak=11.4 km: pooled
    λ_s(D) transitions from bright S-types (1.3% dark at 1-3.5 km) to dark C-types (75.5% dark, 67.8% Outer Belt at
    15-25 km); controlling cavity+albedo beats M0 by Δ2lnL=+77.0 with zero D-dependence and collapses D_peak to 3.1 km.
    (D) Exact toroidal circular-shift test (600 shifts, p_circ=0.0017) and τ_coh(5 km) spread across PDE models
    (0.26 -> 0.39 -> 0.75 -> 1.03 Gyr).

evidence:
  - label: Archive & sign check
    value: "Live ESA TAP: 55,539 spins (55,510 num + 29 unnum), 0 pole_lat<0, 50.96% P<0; vs pre-2019 DAMIT (N=1,189): 90.41% sign agree, retro pole_long shift confirmed (124.4° raw -> 55.6° shifted)"
  - label: 3-cat halo veto & large-D
    value: "Cliff strengthens as families are stripped: Union-3 families +21.17% -> AstDyS BG +25.75% -> Union-3 BG +26.96% -> 28-box Ultra-Halo Void +28.38% (+22.9σ); High-i sin(i)>=0.30 +24.23% (+5.7σ); decays to null at D>50/80/100 km (+11.7%/+5.6%/-13.7%)"
  - label: Alignment & 0%-Gaia DAMIT
    value: "Exact circular shift p_circ=1/600=0.0017 (nontrivial max z=18.0 vs obs 27.8); block-perm 0.02-0.08 AU p=0.0005-0.0015; pre-2019 0%-Gaia DAMIT BG (N=1,039) +27.87±5.69% (+4.66σ); non-Gaia DAMIT (N=1,756) +24.75% (+5.77σ)"
  - label: D_peak=11.4 km caveat
    value: "OOF deconv drops global Δ2lnL(M2-M0) from +29.2 to +6.6 (M2-M1=+2.0; free A(D) makes M1 beat M2 by +10.3); Cav+Albedo (0 D-dep) beats M0 by +77.0 and collapses D_peak to 3.12 km with β=-0.32 beating M2; Durech+26 M2-M0=-11.4"
  - label: τ_coh(5 km) PDE fragility
    value: "Replacing parent's g_M surrogate (0.26 Gyr) shifts τ_coh(5 km) to 0.39 Gyr (1-speed PDE), 0.75 Gyr (multi-speed PDE), 1.03 Gyr (multi-speed + OOF), 0.45-0.59 Gyr (with τ_coll=1-2 Gyr), and >=1 Gyr after Cav+Alb"
  - label: 3:1 wall flux decomposition
    value: "AstDyS H<=15 raw density ratio N_R/(N_L+N_R)=66.40% accounts for virtually all of 66.5-67.9% (wall spin ratio is 50.09%); D>=5 km is 59.45% density -> 65.24% |cos ε|/D -> 64.13% with physical (1-A_B)/(ρ√a) C/S contrast"
---

## Findings

Independent, adversarial re-derivation from six freshly downloaded public archives (ESA Gaia DR4 `sso_source` and `asteroid_family_proper_elements`, AstDyS-2 `all.syn` / `all.famrec`, NASA PDS Nesvorný v3.0 families, IRSA NEOWISE `neowisesbpropv2`, Zenodo `22812438` Ďurech & Hanuš 2026, and the authoritative DAMIT database). **Verdict:** the headline discovery of **belt-wide, non-family Kirkwood-gap Yarkovsky spin shadows** is **fully confirmed and substantially strengthened** by stricter family-halo excision, exact autocorrelation-preserving circular shifts, and strictly pre-Gaia (pre-2019) DAMIT ground-based spin poles. However, two major secondary inferences — the **`D_peak = 11.4 km` turnover / `τ_coh(5 km) = 0.26 Gyr` coherence constraint** and the interpretation of the **3:1 wall flux asymmetry** — carry substantial confounding and model-dependence caveats documented below.

- **1. Raw Archive Counts, Sign Convention & Code Hygiene — PASS (exact match):**
  - Live ESA Gaia DR4 TAP queries reproduce every headline sample count identically: **`55,539`** spin inversions (`55,510` numbered + `29` unnumbered SSOs, including Saturnian/Jovian satellites `tethys`, `dione`, `rhea`, `iapetus`, `elara`, `sinope` and unnumbered minor planets), `0 / 55,539` negative `pole_lat`, and `28,304 / 55,539` (`50.96%`) negative `spin_period`; cross-matching AstDyS-2 yields `53,481` Main Belt asteroids (`0` missing `H` values; `36,081` AstDyS pure BG; `19,613` `flags == 0`), and `168,281` NEOWISE rows contain `0` entries missing `'D'` in `FIT_CODE`.
  - Against **strictly pre-2019 (pre-Gaia) ground-based DAMIT models** (`N = 1,189`, `|β| > 15°`), Gaia's `spin_period > 0` matches prograde rotation **`90.41%`**. For single-pole solutions, prograde longitudes agree to median `34.0°`, whereas retrograde longitudes show a median raw residual of `124.4°` that drops to **`55.6°` after subtracting `180°`**, directly confirming Gaia DR4's `180°` retrograde `pole_long` convention. Classic families Eos (`+44.5%`), Koronis (`+30.3%`), Vesta (`+24.4%`), Eunomia (`+31.6%`), and Themis (`+50.7%`) all display textbook Yarkovsky V-shape polarity.

- **2. Adversarial Test A (Uncataloged Family Halos, High-`i` Voids & Large-`D` Negative Controls) — PASS (headline strengthened):**
  - *Removing families **strengthens** rather than weakens the Kirkwood cliff:* Combining **three independent family catalogs** — AstDyS-2 (`117` families, `17,400` Gaia matches) $\cup$ Nesvorný PDS v3.0 (`119` families, `21,951` matches) $\cup$ ESA Gaia DR4 `asteroid_family_proper_elements` (`3,778` matches; union `24,337`) — shows that known family members exhibit a *smaller* cliff and narrower shadow length than the background, and progressive excision monotonically *amplifies* the cliff:
    - **Union-3 Families ONLY (`N = 24,337`):** `Δf_pro = +21.17 ± 1.04%` (`+19.77σ`), `λ_s = 0.0273 AU`.
    - **AstDyS Pure BG (`N = 36,081`):** `+25.75 ± 0.89%` (`+27.82σ`), `λ_s = 0.0434 AU`.
    - **Union-3 Family-Free BG (`N = 29,144`):** **`+26.96 ± 0.95%`** (`+27.25σ`), `λ_s = 0.0461 AU`.
    - **Ultra-Halo-Veto BG (Union-3 cut + 28 broad 3D family-halo boxes, `N = 14,622`):** **`+28.38 ± 1.19%`** (`+22.88σ`), `λ_s = 0.0521 AU`, `Δ2lnL = 609.7`.
  - *High-inclination & Koronis-free voids:* Inside Union-3 BG far from all major low-`i` families, the sawtooth persists unchanged at `sin i_p ≥ 0.25` (`+22.30 ± 2.40%`, `+9.04σ`, `λ_s = 0.0470 AU`), `sin i_p ≥ 0.30` (`+24.23 ± 4.04%`, `+5.70σ`), `sin i_p ≥ 0.35` (`+24.90 ± 5.59%`, `+4.24σ`), and Ultra-Halo + `sin i_p ≥ 0.25` (`+26.52 ± 3.09%`, `+8.27σ`). Inside the narrow `5:2 → 7:3` cavity at `sin i_p ≥ 0.20` (`N = 415`, completely clear of Koronis), `f_pro` rises from `36.5%` (left half) to `67.6%` (right half, `+31.09 ± 4.66%`, **`+6.34σ`**).
  - *Large-diameter negative control vanishes cleanly:* Because `v_Y(D) × 4.5 Gyr ∝ 1/D` shrinks below `~0.02 AU` at large sizes, the stacked cliff decays smoothly from `+17.73 ± 5.35%` (`+3.24σ`, `λ_s = 0.0248 AU`) at `D > 25 km` (`N = 868`) to statistically null values at **`D > 50 km` (`+11.69 ± 8.23%`, `+1.40σ`)**, **`D > 60 km` (`+11.30 ± 9.39%`, `+1.19σ`)**, **`D > 80 km` (`+5.57 ± 12.24%`, `+0.45σ`)**, and **`D > 100 km` (`−13.74 ± 15.48%`, `−0.86σ`)**, ruling out a size-independent primordial or instrumental radial gradient.

- **3. Adversarial Test B (Exact Alignment Nulls, Window Sensitivity & Pre-Gaia DAMIT Controls) — PASS:**
  - *Re-derivation & window robustness:* The `ν₆` inner edge (`29.01%` prograde, `−13.14σ`), 9-MMR spectrum (`2:1: +52.2%`, `7:3: +33.2%`, `5:2: +32.7%`, `3:1: +27.2%`, `8:3: +10.0%` at `+5.34σ`; transparent `7:2, 9:4, 11:5` null at `−0.42 ± 1.15%`, `−0.36σ`), equatorial null (`|β| < 15°`: `−3.07 ± 4.07%`, `−0.75σ`), and blind scan peaks (`3:1, 5:2, 7:3, 8:3` within `≤ 0.006 AU`) reproduce exactly. Uniform window half-widths `±0.03, ±0.05, ±0.07, ±0.08 AU` yield `+41.36% (+19.9σ)`, `+35.17% (+25.9σ)`, `+28.06% (+26.8σ)`, and `+25.19% (+26.8σ)`.
  - *Autocorrelation-preserving alignment nulls:* Because block permutation breaks correlation across neighboring block boundaries, we tested both multi-scale block permutations (`0.02, 0.04, 0.06, 0.08 AU`, both Bernoulli-redraw and exact deterministic block assignment: `0–2 / 2,000` exceedances, **`p_block = 0.0005–0.0015`**) and an **exact toroidal circular-shift test** (600 rigid shifts of the four Kirkwood gaps across `[2.15, 3.35] AU`, preserving 100% of radial autocorrelation at every scale): only **`1 / 600`** shift (`Δa = 0`, **`p_circ = 0.0017`**) matches `z = +27.82`, with the highest non-trivial shifted peak reaching only `z = +17.98` (`Δ = +15.6%`). Random 4-cut placement (2,000 draws, separation `≥ 0.12 AU`) yields `0 / 2,000` exceedances (`p = 0.0005`, max `z = 24.02`).
  - *Stronger 0%-Gaia ground-based replication via DAMIT:* Beyond reproducing Ďurech & Hanuš (2026) BG (`N = 13,635`: `+36.21%`, `+22.99σ`, `λ_s = 0.0433 AU`) and its 0%-Gaia subset (`N = 484`: `+39.07%`, `+3.73σ`), authoritative DAMIT tables independently confirm the sawtooth in **strictly pre-2019 (100% pre-Gaia) ground-based inversions (`N = 1,039` BG: `+27.87 ± 5.69%`, `+4.66σ`, `Δ2lnL = 42.2`)**, all non-Gaia-referenced DAMIT BG models (`N = 1,756`: **`+24.75 ± 4.17%`, `+5.77σ`, `Δ2lnL = 69.4`**), and DAMIT's Ďurech+2020 pure ATLAS subset (`N = 555`: `+25.31 ± 6.87%`, `+3.60σ`).

- **4. Adversarial Test C1 (MAJOR CAVEAT — `D_peak = 11.4 km` Turnover Is Confounded by a 3-Way Simpson's Paradox):**
  - *Reliability-degradation bias omitted from the parent's 2D MLE:* In Gaia DR4 BG, mean OOF spin-sense purity `q_i` drops monotonically with decreasing diameter from `0.834` (`69.8%` `flags == 0`) at `15–25 km` down to `0.678` (`47.6%` `flags == 0`) at `1–3.5 km`. Simply adding the parent's own OOF asymmetric reliability deconvolution `(s_i, c_i)` into the 2D `(a_p, D)` MLE (`N = 23,622`) **collapses `Δ2lnL(M2 − M0)` from `+29.20` to `+6.61`**, and **`Δ2lnL(M2 − M1)` over a monotonic power law collapses from `+18.84` to `+1.98` (`1.4σ`)**. Allowing wall amplitude `A(D)` to vary smoothly with `D` alongside OOF deconvolution drops `Δ2lnL(M2 − M0)` to `+4.24` and makes a monotonic power law (`M1`, `β = +0.323`) **beat `M2` by `+10.28`**.
  - *Radial/albedo Malmquist Simpson's paradox:* Across NEOWISE diameter bins, the sample composition shifts dramatically from **`64.4%` Inner Belt / `0.8%` Outer Belt / `1.3%` dark (`p_V < 0.09`)** at `1.0–3.5 km` to **`6.8%` Inner Belt / `67.8%` Outer Belt / `75.5%` dark** at `15–25 km` (even inside the parent's fixed-`G_opp ∈ [16.5, 17.5)` slice, `D < 5.5 km` is `59.0%` Inner Belt and `3.0%` dark vs. `49.7%` Outer Belt and `57.5%` dark at `5.5–14 km`). Because Outer Belt and dark low-density C-type asteroids intrinsically exhibit `~1.5–3×` wider `λ_s` than Inner Belt bright S-types, pooling all cavities and albedos creates a spurious peak around `10–15 km`:
    - Adding cavity-specific baselines `λ_0,k` plus a single dark-albedo multiplier (`1.47×` wider for `p_V < 0.11`) — with **zero diameter dependence** — improves the OOF-deconvolved 2D log-likelihood over `M0` by **`Δ2lnL = +76.98`** (`+63.55` raw), far larger than `M2`'s `+29.2` / `+6.6`.
    - Once cavity and albedo are controlled, **`D_peak` collapses from `11.39 km` down to `3.12 km`** (at the lower edge of NEOWISE completeness), and a **monotonic negative power law `λ_s ∝ D^(−0.319)` (`Δ2lnL = +17.08`) beats `M2` (`+12.11`) by `+4.97`** (`+10.64` raw).
    - Stratified by albedo and cavity (OOF-deconvolved), **every single stratum fails to show an `11 km` turnover**: Bright S-types (`N = 12,077`, `β = −0.296`, `M2 − M1 = −5.66`), Dark C-types (`N = 8,128`, `β = −1.262`, `M2 − M1 = −16.19`), Inner Belt (`N = 7,642`, `β = −0.585`, `D_peak = 2.04 km`), Middle Dark (`β = −2.42`, `M2 − M1 = −5.51`), Middle Bright (`β = −0.24`, `M2 − M1 = +0.50`), Outer Dark (`β = −0.90`, `M2 − M1 = −0.28`), and Outer Bright (`M2 − M1 = +0.46`). Notably, **Outer Belt pooled** shows `β = +1.62` (`Δ2lnL = +61.5`) while **Outer Dark** shows `β = −0.90` — a classic within-cavity Simpson's paradox!
  - *External 2D check:* Fitting `Ďurech & Hanuš (2026)` BG NEOWISE (`N = 9,935`) independently does **not** confirm `M2`: the turnover model (`D_peak = 11.23 km`) fits **worse** than constant `λ_s = 0.0436 AU` by **`Δ2lnL(M2 − M0) = −11.40`** (and bright S-types again prefer negative `β = −0.232`, `M2 − M1 = −12.05`).

- **5. Adversarial Test C2 (CAVEAT — `τ_coh(5 km) = 0.26 Gyr` PDE Fragility & 3:1 Wall Flux Decomposition):**
  - *3–4× transport-model fragility on `τ_coh(5 km)`:* Even before removing the cavity/albedo Simpson's paradox, replacing the parent's `g_M(x)` surrogate (`D_cross = 20.86 km → τ_coh(5 km) = 0.26 Gyr`) with a direct single-speed PDE yields `D_cross = 16.93 km → 0.39 Gyr`, while a realistic **multi-speed direct finite-age PDE** (averaging over `cos ε` and thermal-inertia/density drift dispersion) shifts `D_cross` to `12.22 km → 0.75 Gyr` raw and **`10.43 km → 1.03 Gyr` with OOF deconvolution** (`4.0×` longer than `0.26 Gyr`; `0.45–0.59 Gyr` with finite collisional lifetimes `τ_coll(5 km) = 1–2 Gyr`, `0.70 Gyr` with free scaling exponent `α = 1.64`). Combined with `D_peak` collapsing to `~3 km` after cavity/albedo control, the data are consistent with **`τ_coh(5 km) ≳ 0.5–1+ Gyr`** rather than tightly pinning `0.26 [0.15, 0.38] Gyr`.
  - *3:1 wall retrograde flux asymmetry (`65.2%–67.9%`) is radial-density-dominated:* Across the `3:1` walls, Gaia BG spin polarizations are nearly symmetric (`f_pro,L = 63.51%` vs. `f_ret,R = 63.73%`, spin-only ratio **`50.09%`**). The AstDyS `H ≤ 15` raw wall count jump (`N_R / (N_L + N_R) = 3,561 / 5,363 = 66.40%`) already accounts for virtually the entire `66.5%–67.9%` figure. At `D ≥ 5 km`, raw NEOWISE wall density gives `59.45%` (`736 / 1,238`), spin polarization contributes `+1.5%` (`51.57%`), and mean `|⟨cos ε⟩_Ω|/D` lifts the proxy to `65.24%` (changing slightly to `64.13%` when weighting by physical `(1 − A_B)/(ρ √a)` C/S density contrast, where both walls are ~50% low-albedo). The parent's claim is numerically accurate, but should be understood primarily as the Middle-to-Inner Belt radial surface-density step acting across a symmetric spin shadow rather than an intrinsic spin-polarization asymmetry.
