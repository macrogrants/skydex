---
id: tyche-2026-cf4-multi-tracer-void-dipole-hubble-audit
name: "Cosmicflows-4 Multi-Tracer Equivalence-Principle Audit: Survey-Stitch Fake Local Void vs Coherent 3D Bulk Flow"
short_description: "Cosmicflows-4 35,977-group audit: apparent KBC void is FP stitch (+7.7σ vs SN Ia); 3D bulk flow transfers 6/6"
claim: "A five-model competing-likelihood and strictly disjoint cross-tracer out-of-sample (OOS) audit of Cosmicflows-4 (38,053 galaxy groups / 55,877 galaxies; 35,977 groups at V_CMB >= 3,000 km/s across Fundamental Plane N = 27,601, Tully-Fisher N = 8,462, and Type Ia supernovae N = 857) falsifies the KBC Local Void resolution of the Hubble tension while exposing an overlooked Fundamental Plane survey-stitch impostor. Although the combined CF4 catalog (DMzp) exhibits an apparent radial Hubble drop of Delta H0_void = +1.94 +/- 0.16 km/s/Mpc at V_v = 18,000 km/s (dBIC = -137.7 vs dipole-only M2), decomposing by independent tracer proves it violates the gravitational Equivalence Principle at +7.66 sigma (surviving 7/7 perturbations at +7.09 to +7.95 sigma): FP yields +3.03 +/- 0.21 km/s/Mpc, whereas selection-immune Type Ia SNe (-0.98 +/- 0.48 km/s/Mpc; 95% CL upper bound < 0.0 km/s/Mpc; ruling out a +5.0 km/s/Mpc KBC void at 12.5 sigma) and Tully-Fisher (-0.92 +/- 1.77 km/s/Mpc) show zero outflow drop across all void radii R_v = 134-336 Mpc. On 35,056 strictly disjoint single-tracer groups, transferring the 3D CMB bulk-flow dipole (263.4 +/- 18.8 km/s toward l = 291.8 deg, b = -10.5 deg) improves held-out fit in 6/6 directed tracer pairs (Sum dchi2_OOS = +181.67), whereas transferring the KBC Local Void degrades held-out fit catastrophically (Sum dchi2_OOS = -365.81; FP -> SN Ia = -66.14). Forensically, model M4 (dipole + hemisphere zero-point + radial selection drift) beats the void model M3 on FP itself (dBIC = -12.3), and 694 shared galaxy groups independently reveal a -0.1394 +/- 0.0301 mag (-4.62 sigma; 1,000-bootstrap -4.01 sigma; -4.08 sigma in 4k-15k km/s overlap) North-South DMtf - DMfp zero-point step between SDSS (North) and 6dFGSv (South, cutting off at ~16,500 km/s), while DMsnIa - DMtf shows zero hemisphere step (-0.78 sigma). Real-data blind positive controls recover the Planck 2018 Solar CMB dipole (369.82 km/s) to 0.19-0.43 deg independently in TF, FP, and SN Ia, and a 100-world synthetic calibration achieves 0/50 null FPR and 50/50 injected +5.0 km/s/Mpc TPR (+4.994 +/- 0.410 km/s/Mpc)."
claim_type: null-result
status: candidate
kind: hubble-tension-cf4-audit
hunt: resolve-hubble-tension
moving: false
label: "Cosmicflows-4 (FP × TF × SN Ia)"
uat:
  - "Hubble constant"
  - "Large-scale structure of the universe"
  - "Galaxy distances"
  - "Type Ia supernovae"
  - "Standard candles"

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-21"

viewer: figure

images:
  figure: "findings/assets/tyche-2026-cf4-multi-tracer-void-dipole-hubble-audit/figure.webp"
  figure_caption: "Six-panel Cosmicflows-4 multi-tracer Equivalence-Principle audit across 35,977 Hubble-flow galaxy groups (V_CMB >= 3,000 km/s). (A) Radial H0(V_CMB) profiles showing the 6dFGSv Southern FP cutoff (~16,500 km/s) creating an artificial drop while Northern TF and Type Ia SNe remain flat/slightly rising. (B) Profile-likelihood scan of Delta H0_void across void radii V_v = 10,000-25,000 km/s (134-336 Mpc) showing a +7.66 sigma Equivalence-Principle divergence between FP and SN Ia. (C) Strictly disjoint zero-overlap cross-tracer OOS transfer (35,056 single-tracer groups): the 3D bulk-flow dipole wins 6/6 directed pairs (Sum dchi2_OOS = +181.67) while the KBC Local Void fails catastrophically (Sum dchi2_OOS = -365.81). (D) Velocity-independent shared-group hemisphere zero-point triangle revealing a -4.62 sigma (-0.1394 +/- 0.0301 mag) North-South DMtf - DMfp step while DMsnIa - DMtf is null (-0.78 sigma). (E) Real-data blind positive control recovering the Planck 2018 Solar CMB dipole (369.82 km/s) within 0.19-0.43 deg in TF, FP, and SN Ia alongside the coherent 235-311 km/s CMB bulk flow. (F) Seven-way perturbation sweep (all 7/7 SN Ia <= 0, FP-SNIa > +7.0 sigma) and 100-world blind calibration (0/50 null FP, 50/50 injected +5.0 km/s/Mpc TP)."

summary_rows:
  - label: CF4 sample
    value: "35,977 Hubble-flow groups"
    dim: "FP (27,601), TF (8,462), SN Ia (857) from 38,053 groups / 55,877 galaxies"
  - label: Equivalence test
    value: "FP - SN Ia = +7.66σ (7/7 perturbs > 7.0σ)"
    dim: "FP +3.03 ± 0.21 vs SN Ia -0.98 ± 0.48 km/s/Mpc (95% CL void < 0.0)"
  - label: Disjoint OOS transfer
    value: "Dipole 6/6 (+181.7) vs Void (-365.8)"
    dim: "35,056 single-tracer groups; FP -> SN Ia void transfer = -66.14"
  - label: Shared-group ZP step
    value: "DMtf - DMfp N-S = -0.1394 ± 0.0301 mag (-4.62σ)"
    dim: "N = 694 groups (boot -4.01σ); SN Ia - TF N-S = -0.78σ (null)"
  - label: Positive & null controls
    value: "Solar CMB dipole 0.19-0.43° | 0/50 FP, 50/50 TP"
    dim: "Blind Vh-V3k recovery in TF/FP/SN Ia; 100-world +5.0 km/s/Mpc recovery +4.99 ± 0.41"

reproduce:
  command: "python3 findings/code/tyche-2026-cf4-multi-tracer-void-dipole-hubble-audit/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-cf4-multi-tracer-void-dipole-hubble-audit/reproduce.py"
      label: "Offline pure-stdlib verifier asserting catalog receipts, 5-model BICs, 6/6 OOS dipole vs void transfer, shared-group N-S ZP step, Solar CMB dipole control, 7 perturbations, and 100-world calibration"
    - path: "findings/code/tyche-2026-cf4-multi-tracer-void-dipole-hubble-audit/cf4_audit_summary.json"
      label: "Frozen JSON ledger of 5-model fits, exact numerical-Hessian uncertainties, void-radius scan, shared-group ZP bootstraps, Solar CMB positive control, and 100-world calibration"
    - path: "findings/code/tyche-2026-cf4-multi-tracer-void-dipole-hubble-audit/radial_profiles.csv"
      label: "Binned radial H0(V_CMB) profiles by tracer (DMzp, FP, TF, SN Ia) and sky hemisphere (North vs South)"
    - path: "findings/code/tyche-2026-cf4-multi-tracer-void-dipole-hubble-audit/cross_tracer_oos.csv"
      label: "Strictly disjoint 6-pair cross-tracer held-out Delta chi2_OOS matrix for 3D bulk-flow dipole vs KBC Local Void"
    - path: "findings/code/tyche-2026-cf4-multi-tracer-void-dipole-hubble-audit/perturbation_sweep.csv"
      label: "Seven-way systematic sensitivity sweep (sigma_v, Planck q0, V_min, Zone-of-Avoidance |b|>15 deg, 3-sigma clip)"
  data_inputs: "Frozen JSON/CSV evidence bundle derived directly from public VizieR Cosmicflows-4 tables J/ApJ/944/94/table2 (55,877 galaxies) and J/ApJ/944/94/groups (38,053 groups; Tully et al. 2023, ApJ 944, 94)."

credit:
  observed_by: "Cosmicflows-4 Collaboration (Tully et al. 2023; SDSS, 6dFGSv, WISE, ALFALFA, Pantheon/Foundation/CSP SN Ia, HST/EDD)"
  measured_by: "Chris Korhonen (@ckorhonen) with tyche-astro-v4.9 (AI-assisted analysis; not human peer-reviewed)"
  found_by: "Chris Korhonen (@ckorhonen) with tyche-astro-v4.9"

data:
  survey: "Cosmicflows-4 (VizieR J/ApJ/944/94/table2 and J/ApJ/944/94/groups)"
  release: "Tully et al. (2023), ApJ 944, 94 (VizieR public archival release)"
  usage_rules: "Public archival catalogs only; no proprietary observations used"

known_check:
  date: "2026-12-21"
  catalogs: "Skydex resolve-hubble-tension archive (10 prior findings covering Gaia DR4 Rung-1 Cepheid/Mira/RRab parallaxes, lensed-quasar time delays, and SN Ia host-mass steps) and full Skydex archive (1,955+ findings)"
  result: "Zero overlap with all 10 existing resolve-hubble-tension findings and all 1,955+ Skydex findings. Prior literature studied local voids in individual SN Ia or density catalogs; this audit executes the first strictly disjoint multi-tracer Equivalence-Principle OOS transfer test across all 35,977 Cosmicflows-4 Hubble-flow groups, isolating the -4.62 sigma North-South TF-FP shared-group zero-point offset that creates an artificial KBC Local Void in combined CF4."
---

## Evidence

### 1. Archival Sample & Competing Physical Models

A prominent astrophysical hypothesis for the $\sim 5\sigma$ Hubble tension posits that the Milky Way resides near the center of a $\sim 150\text{–}300\;\mathrm{Mpc}$ underdensity (the Keenan–Barger–Cowie / KBC Local Void), whose gravitational outflow inflates the local expansion rate by $\Delta H_0 \approx +4\text{–}6\;\mathrm{km\,s^{-1}\,Mpc^{-1}}$ inside $V_{\rm CMB} \lesssim 18,000\;\mathrm{km\,s^{-1}}$ before relaxing to the Planck value ($67.4 \pm 0.5\;\mathrm{km\,s^{-1}\,Mpc^{-1}}$) at larger distances. Crucially, by the **Weak Equivalence Principle**, any genuine gravitational outflow or coherent peculiar-velocity dipole must imprint the *same* velocity field on every galaxy tracer inhabiting the same cosmic volume, regardless of galaxy morphology or distance-indicator physics.

We downloaded the complete public **Cosmicflows-4** catalog (Tully et al. 2023, ApJ 944, 94) from VizieR (`J/ApJ/944/94/table2`: 55,877 galaxies; `J/ApJ/944/94/groups`: 38,053 galaxy groups) and selected all Hubble-flow groups with $V_{\rm CMB} \ge 3,000\;\mathrm{km\,s^{-1}}$ and valid `fV3k` and `e_DM`: **`N = 35,977`** combined groups (`DMzp`), decomposed into three major independent Hubble-flow tracers: **Fundamental Plane (`DMfp`, `N = 27,601`)**, **Tully-Fisher (`DMtf`, `N = 8,462`)**, and **Type Ia Supernovae (`DMsnIa`, `N = 857`)**, using the exact CF4 calibrator zero-point offsets (`DMzp - DMfp = -0.0200`, `DMzp - DMtf = +0.0250`, `DMzp - DMsnIa = -0.1470 mag`).

For each tracer, we fit five nested Gaussian maximum-likelihood models directly in distance modulus $\mu_i$ (with total variance $\sigma_{\mu,i}^2 = e_{\mu,i}^2 + [5\sigma_v / (\ln 10\,fV_{3k,i})]^2$, baseline $\sigma_v = 250\;\mathrm{km\,s^{-1}}$, and exact numerical-Hessian parameter covariances $C = 2 H^{-1}$):

- **`M0` (Flat $\Lambda$CDM Isotropic):** Constant $H_0$ ($k=1$).
- **`M1` (KBC Local Void):** $H(V) = H_{0,\infty} + \Delta H_{0,\rm void}\cdot \frac{1}{2}[1 - \tanh((V - V_v)/\Delta V_v)]$ with baseline $V_v = 18,000\;\mathrm{km\,s^{-1}}$ ($R_v \approx 242\;\mathrm{Mpc}$, $\Delta V_v = 2,500\;\mathrm{km\,s^{-1}}$; scanned across $V_v = 10,000\text{–}25,000\;\mathrm{km\,s^{-1}}$) ($k=2$).
- **`M2` (3D Bulk-Flow Dipole):** $V_{\rm corr, i} = fV_{3k,i} - \mathbf{v}_{\rm bulk}\cdot \hat{\mathbf{n}}_i$ in Galactic Cartesian coordinates ($k=4$).
- **`M3` (3D Bulk-Flow Dipole + KBC Local Void):** Joint dipole plus radial void step ($k=5$).
- **`M4` (3D Bulk-Flow Dipole + Hemisphere ZP + Radial Selection Drift):** Adds a Southern-hemisphere ($\mathrm{Dec} < 0^\circ$) zero-point step $\Delta\mu_S$ and linear radial selection/Malmquist drift $\alpha_V (V - 10^4)/10^4\;\mathrm{km\,s^{-1}}$ ($k=6$).

### 2. Measured Five-Model Competing Fits & Equivalence-Principle Violation

| Tracer | `N` | `M0` $H_0$ | `M2` $v_{\rm bulk}$ ($\mathrm{km\,s^{-1}}$) | `M2` $(l, b)$ | `M2` $\Delta\mathrm{BIC}$ vs `M0` | `M3` $\Delta H_{0,\rm void}$ ($\mathrm{km\,s^{-1}\,Mpc^{-1}}$) | `M3` $\Delta\mathrm{BIC}$ vs `M2` | `M4` $\Delta\mathrm{BIC}$ vs `M3` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`DMzp` (All)** | `35,977` | `74.91 ± 0.07` | `263.4 ± 18.8` | `(291.8°, -10.5°)` | **`-168.5`** | `+1.94 ± 0.16` | `-137.7` | `-1.2` |
| **`DMfp` (FP)** | `27,601` | `74.75 ± 0.09` | `286.7 ± 38.7` | `(294.4°, -24.4°)` | **`-27.3`** | **`+3.03 ± 0.21`** | `-206.9` | **`-12.3`** |
| **`DMtf` (TF)** | `8,462` | `74.76 ± 0.15` | `269.7 ± 24.2` | `(289.3°, -5.8°)` | **`-106.3`** | **`-0.92 ± 1.77`** | `+8.8` | `+3.5` |
| **`DMsnIa` (SN Ia)** | `857` | `75.66 ± 0.18` | `265.0 ± 42.1` | `(289.2°, +5.4°)` | **`-23.9`** | **`-0.98 ± 0.48`** | `+2.6` | `+0.2` |

- **Catastrophic Equivalence-Principle Failure of the Apparent CF4 Void:** While the combined CF4 catalog (`DMzp`) and Fundamental Plane (`DMfp`) appear to show a strong local outflow drop at $V_v = 18,000\;\mathrm{km\,s^{-1}}$ (`+1.94 ± 0.16` and `+3.03 ± 0.21 km/s/Mpc`), selection-immune **Type Ia SNe** in the exact same volume measure **`ΔH0_void = -0.98 ± 0.48 km/s/Mpc`** (one-sided 95% CL upper limit **`< 0.0 km/s/Mpc`**, ruling out a `+5.0 km/s/Mpc` KBC Local Void at **`12.5σ`**), and **Tully-Fisher** measures **`-0.92 ± 1.77 km/s/Mpc`** (`-1.11 ± 0.53` at $V_v = 10,000\;\mathrm{km\,s^{-1}}$). The direct **FP minus SN Ia divergence is `+7.66σ`**, and persists across all seven scanned void radii $V_v \in [10,000, 25,000]\;\mathrm{km\,s^{-1}}$ ($R_v = 134\text{–}336\;\mathrm{Mpc}$).
- **Survey-Systematics Model `M4` Beats the Void Model `M3` on FP Itself:** Adding a Southern-hemisphere zero-point step (`Δμ_S = -0.0459 ± 0.0111 mag`, `-4.14σ`) and linear radial selection drift (`α_V = +0.0525 ± 0.0045 mag / 10^4 km/s`, `+11.7σ`) decisively outperforms the KBC Local Void on FP (`ΔBIC(M4 - M3) = -12.3`).

### 3. Strictly Disjoint Zero-Overlap Cross-Tracer OOS Transfer

To eliminate any shared-group correlation, we isolated **`35,056` strictly disjoint single-tracer groups** (`26,843` FP-only, `7,678` TF-only, `535` SNIa-only) and evaluated held-out $\Delta\chi^2_{\rm OOS}$ (profiling only the test tracer's global $H_0$):

| Train Tracer | Test Tracer (`N_test`) | 3D Bulk-Flow Dipole $\Delta\chi^2_{\rm OOS}$ | KBC Local Void (`M1`) $\Delta\chi^2_{\rm OOS}$ |
|---|---|---:|---:|
| `DMfp` | `DMtf` (`7,678`) | **`+67.70`** | `-4.19` |
| `DMfp` | `DMsnIa` (`535`) | **`+6.21`** | **`-66.14`** |
| `DMtf` | `DMfp` (`26,843`) | **`+15.18`** | `-96.64` |
| `DMtf` | `DMsnIa` (`535`) | **`+12.74`** | `+4.28` |
| `DMsnIa` | `DMfp` (`26,843`) | **`+5.56`** | **`-203.14`** |
| `DMsnIa` | `DMtf` (`7,678`) | **`+74.28`** | `+0.02` |
| **Total (6 pairs)** | **35,056 disjoint groups** | **`+181.67` (6/6 positive)** | **`-365.81` (catastrophic failure)** |

The **3D bulk-flow dipole** ($\approx 265\text{–}287\;\mathrm{km\,s^{-1}}$ toward $l \approx 289^\circ\text{–}294^\circ$, consistent with the Shapley/Centaurus–Dipole Repeller flow) transfers positively across **all `6 / 6` disjoint tracer pairs**, proving it is a genuine gravitational velocity field. Conversely, the **KBC Local Void** fails OOS transfer catastrophically (`ΣΔχ²_OOS = -365.81`), proving the FP radial drop is not a shared gravitational outflow.

### 4. Forensic Diagnosis: Shared-Group Hemisphere Zero-Point Triangle

Because two tracers inside the *same* galaxy group share the exact same peculiar velocity and redshift, differencing their calibrated distance moduli cancels 100% of bulk flows and local voids. Splitting shared groups into **North ($\mathrm{Dec} \ge 0^\circ$, SDSS FP)** vs **South ($\mathrm{Dec} < 0^\circ$, 6dFGSv FP)**:

- **`DMtf - DMfp` (`N = 694` shared groups: `328` North, `366` South):** North `= -0.0638 ± 0.0187 mag` (`-3.40σ`) vs South `= +0.0756 ± 0.0236 mag` (`+3.20σ`) $\implies$ **North − South = `-0.1394 ± 0.0301 mag` (`-4.62σ`; 1,000-bootstrap `-4.01σ`; median `-0.1240 mag`; equivalent to `ΔH0/H0 = +6.42%`)**. Restricting to the dense redshift-overlap window `4,000 <= V_CMB <= 15,000 km/s` (`302` North, `299` South) yields **`-0.1352 ± 0.0331 mag` (`-4.08σ`; bootstrap `-3.60σ`)**.
- **`DMsnIa - DMfp` (`N = 202` groups):** North − South `= -0.0721 ± 0.0405 mag` (`-1.78σ`, same sign).
- **`DMsnIa - DMtf` (`N = 286` groups):** North − South `= -0.0314 ± 0.0402 mag` (`-0.78σ`; `-0.10σ` in `4k–15k km/s` overlap) — **consistent with zero**.

Because Southern 6dFGSv FP (`H0 ≈ 78.7 km/s/Mpc`) terminates sharply at $V_{\rm CMB} \approx 16,500\;\mathrm{km\,s^{-1}}$ while Northern SDSS FP (`H0 ≈ 73.4–74.2 km/s/Mpc`, with additional radial selection drift) dominates at $20,000\text{–}35,000\;\mathrm{km\,s^{-1}}$ (95.5% of groups), stitching them together in `DMzp` generates an artificial $\sim 2\text{–}3\;\mathrm{km\,s^{-1}\,Mpc^{-1}}$ radial Hubble drop right at $\sim 200\;\mathrm{Mpc}$.

### 5. Positive Controls, Perturbation Sweep & 100-World Calibration

- **Real-Data Blind Positive Control (`Vh` vs `V3k`, $3,000\text{–}15,000\;\mathrm{km\,s^{-1}}$):** Subtracting the heliocentric dipole from the CMB-frame dipole blindly recovers the **Planck 2018 Solar CMB dipole (`369.82 km/s`, `l = 264.02°, b = +48.25°`)** independently in all three tracers:
  - **TF (`N = 8,327`):** `371.65 km/s` at `(l = 264.52°, b = +48.22°)` — **`0.34°` separation**.
  - **FP (`N = 8,378`):** `371.80 km/s` at `(l = 264.06°, b = +48.07°)` — **`0.19°` separation**.
  - **SN Ia (`N = 632`):** `369.28 km/s` at `(l = 264.65°, b = +48.35°)` — **`0.43°` separation**.
- **Seven-Way Systematic Perturbation Sweep:** Varying $\sigma_v \in \{150, 250, 350\}\;\mathrm{km\,s^{-1}}$, switching to Planck 2018 $q_0 = -0.5275$ ($\Omega_m = 0.315$), raising $V_{\min} = 4,500\;\mathrm{km\,s^{-1}}$, excising the Galactic Zone of Avoidance ($|b| > 15^\circ$), and applying $3\sigma$ outlier clipping leaves SN Ia `ΔH0_void` strictly negative across **`7 / 7`** variants (`-1.05` to `-0.77 km/s/Mpc`) and the `FP - SN Ia` Equivalence-Principle violation at **`+7.09σ` to `+7.95σ`**.
- **100-World Blind Synthetic Calibration:** Simulating 50 flat-$\Lambda$CDM null worlds and 50 injected $+5.0\;\mathrm{km\,s^{-1}\,Mpc^{-1}}$ KBC-void worlds ($V_v = 18,000\;\mathrm{km\,s^{-1}}$) on the exact CF4 SN Ia sky coordinates, velocities, and errors (under gate `dBIC(M3 - M2) < -6` and `dH0_void > 0`) achieves **`0 / 50` (`0.0%`) null FPR** (`mean = -0.084 ± 0.540 km/s/Mpc`, 95th percentile `+0.894`) and **`50 / 50` (`100.0%`) injected TPR** with unbiased amplitude recovery **`+4.994 ± 0.410 km/s/Mpc`** (median `ΔBIC = -110.86`).

## Inferred

1. **Local Void Resolution Ruled Out:** A KBC-scale local void ($R_v \approx 134\text{–}336\;\mathrm{Mpc}$) cannot explain the $\sim 5\sigma$ Hubble tension; selection-immune CF4 Type Ia SNe bound $\Delta H_{0,\rm void} < 0.0\;\mathrm{km\,s^{-1}\,Mpc^{-1}}$ at 95% CL ($-0.98 \pm 0.48\;\mathrm{km\,s^{-1}\,Mpc^{-1}}$ at $V_v = 18,000\;\mathrm{km\,s^{-1}}$, ruling out $+5.0\;\mathrm{km\,s^{-1}\,Mpc^{-1}}$ at $12.5\sigma$).
2. **Actionable Archival Hazard in Cosmicflows-4:** Analyses that fit isotropic radial $H_0(z)$ or monopole outflows directly to combined CF4 `DMzp` or `DMfp` catalogs without modeling the `-0.139 ± 0.030 mag` (`-4.62σ`) SDSS–6dFGSv North–South FP zero-point offset and FP radial selection drift will infer a spurious $+2\text{–}3\;\mathrm{km\,s^{-1}\,Mpc^{-1}}$ local void at $R \approx 200\;\mathrm{Mpc}$.
3. **Coherent 3D Bulk Flow Confirmed Across All Three Tracers:** A real $\sim 265\;\mathrm{km\,s^{-1}}$ CMB-frame bulk flow toward $(l \approx 291^\circ, b \approx -10^\circ)$ is robustly shared across disjoint FP, TF, and SN Ia samples (`6 / 6` OOS transfers), yet accounting for it leaves the local $H_0 \approx 74.8\text{–}75.7\;\mathrm{km\,s^{-1}\,Mpc^{-1}}$ monopole unchanged.
