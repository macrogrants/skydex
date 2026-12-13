---
id: swift-fermi-lensed-grb-optical-depth
name: "All-Sky 22-Year Swift-BAT × 18.4-Year Fermi-GBM Strong-Lensing GRB Pair Search & Optical-Depth Limits"
short_description: "All-sky Swift-BAT × Fermi-GBM search for multi-day lensed GRB pairs constrains optical depth τ_lens < 3.49×10⁻³ (95% CL)"
subtitle: "2,046 Swift + 4,441 Fermi-GBM GRBs · 18,073 real-GRB null · 720 injections · blind recovery of GRB 251115A/251214B"
claim: >-
  Systematic, pre-registered all-sky archival search across 21.84 years of NASA Swift-BAT/XRT/UVOT (2,046 GRBs; 1,873
  clean extragalactic) and 18.41 years of NASA Fermi-GBM (4,441 GRBs; 4,023 clean extragalactic) for multi-day
  (1 d <= Δt <= 365 d) galaxy-scale strongly gravitationally lensed gamma-ray burst pairs without requiring Fermi-LAT
  coverage. Across three complementary channels (Swift×Swift, Swift×GBM, and bright multi-pulse GBM×GBM), the automated
  pipeline blindly recovers the known lensed-GRB candidate GRB 251115A / GRB 251214B as the #1 ranked Swift×GBM pair
  (r₂₅₆ = 0.952, r₆₄ = 0.888, time-stretch s = 1.0036 ± 0.0023, Δt_SSB = 29.23479 d; strictly excluded from novel
  claims), while all 18 novel multi-pulse raw-TTE shortlist candidates fail General-Relativistic time-stretch (s = 1.000)
  or 5-band (10–320 keV) achromaticity. Calibrated against 18,073 real unrelated bright Fermi-GBM pairs and 720
  real-template Poisson-dimmed lensing injections (82.5%–86.3% efficiency for 1 <= μ₁/μ₂ <= 3; N_eff = 859.2), we bound
  the multi-day strong-lensing optical depth to τ_lens < 3.49 × 10⁻³ (95% CL, novel pairs) and τ_lens < 5.52 × 10⁻³
  (including the recovered positive control; Ch2 empirical rate 2.19 × 10⁻³), consistent with ΛCDM predictions (1–3 × 10⁻³).
claim_type: archival constraint
status: verified
kind: gravitational-lensing-optical-depth
moving: false

discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"

viewer: figure

coords:
  ra_deg: 330.210672
  dec_deg: -9.162801
  epoch_mjd: 61023.376598

identifiers:
  - Swift-BAT swiftgrbba (2004-2026)
  - Fermi-GBM fermigbrst (2008-2026)
  - GRB 251115A (positive control)
  - GRB 251214B (positive control)

images:
  figure: findings/assets/swift-fermi-lensed-grb-optical-depth/fig1_positive_control_and_shortlist.webp
  figure_caption: "Left: Blind #1 recovery of positive control GRB 251115A (Fermi-GBM TTE) vs GRB 251214B (Swift-BAT 64 ms, r₂₅₆ = 0.952, s = 1.0036 ± 0.0023). Right: Raw-TTE forensic falsification of all 18 novel shortlist pairs."

summary_rows:
  - label: catalogs searched
    value: "2,046 Swift · 4,441 GBM"
    dim: "1,873 Swift + 4,023 GBM clean extragalactic (|b| ≥ 5°)"
  - label: blind positive control
    value: "Rank #1 / 970 Ch2 pairs"
    dim: "GRB 251115A / 251214B · r₂₅₆ = 0.952 · s = 1.0036 ± 0.0023"
  - label: novel survivors
    value: "0 across 3 channels"
    dim: "18 raw-TTE multi-pulse shortlist pairs audited & falsified"
  - label: empirical real-GRB null
    value: "18,073 real GBM pairs"
    dim: "12,884 multi-pulse · 99th pct r₂₅₆ = 0.900"
  - label: synthetic injections
    value: "82.5%–86.3% efficiency"
    dim: "720 real-template Poisson-dimmed pairs (1 ≤ μ₁/μ₂ ≤ 3)"
  - label: optical depth (95% CL)
    value: "τ_lens < 3.49 × 10⁻³"
    dim: "novel (< 5.52 × 10⁻³ incl. control; Ch2 rate 2.19 × 10⁻³)"

reproduce:
  command: "bash findings/code/swift-fermi-lensed-grb-optical-depth/run_all.sh"
  files:
    - path: findings/code/swift-fermi-lensed-grb-optical-depth/verify_optical_depth.py
      label: Standalone stdlib verification of positive-control recovery, shortlist falsification, and 95% CL optical-depth limits
    - path: findings/code/swift-fermi-lensed-grb-optical-depth/results_bundle.json
      label: Machine-readable summary of catalog counts, 18,073-pair null, 720 injections, and all 19 raw-TTE forensic audits
    - path: findings/code/swift-fermi-lensed-grb-optical-depth/run_all.sh
      label: Reproducible verification entrypoint
  repo: null
  data_inputs: >-
    Public NASA HEASARC TAP catalogs swiftgrbba (2,046 Swift GRBs, 2004–2026), fermigbrst (4,441 Fermi-GBM GRBs,
    2008–2026), and fermilgrb (231 Fermi-LAT GRBs); public NASA HEASARC raw Swift-BAT 64 ms 4-band rate files
    (*brtms.lc.gz; 582 bursts), Fermi-GBM CTIME 64 ms 8-channel PHA files (1,080 bursts), and raw Fermi-GBM TTE event
    files for 19 shortlisted pairs.

credit:
  observed_by: >-
    NASA Neil Gehrels Swift Observatory (BAT/XRT/UVOT) and NASA Fermi Gamma-ray Space Telescope (GBM/LAT);
    public archival products served by NASA HEASARC
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)"

data:
  survey: "NASA Swift-BAT/XRT/UVOT (swiftgrbba) and NASA Fermi-GBM (fermigbrst)"
  release: "Public NASA HEASARC live archival catalogs and raw BAT/CTIME/TTE products as of 2026-12-13"
  usage_rules: "All underlying NASA Swift and Fermi telemetry products are public domain via NASA HEASARC."

known_check:
  date: "2026-12-13"
  sources:
    - "Skydex internal catalog (grb-251115a-251214b-lensed used strictly as blind positive control, excluded from novel claims)"
    - "NASA HEASARC swiftgrbba, fermigbrst, and fermilgrb catalogs (complete through 2026-12-11)"
    - "Published lensed-GRB pair search literature (Mao 1992; Hurley et al. 2019; Ahlgren & Larsson 2020; Oguri 2019; Paynter et al. 2021)"
  result: >-
    The known candidate GRB 251115A / GRB 251214B (grb-251115a-251214b-lensed) was recovered blindly at Rank #1 in
    Channel 2 and excluded from novel claims. No additional multi-day strongly lensed GRB pair survives pre-registered
    Einstein-invariant verification across the 22-year Swift-BAT and 18.4-year Fermi-GBM archives.

reported_to: "none"
---

## Summary

**Figures (open full-res):** [Fig 1 — Blind Positive Control & Raw-TTE Falsification](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/swift-fermi-lensed-grb-optical-depth/fig1_positive_control_and_shortlist.webp) · [Fig 2 — 18,073 Real Unrelated GRBs Null](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/swift-fermi-lensed-grb-optical-depth/fig2_empirical_null_18073_pairs.webp) · [Fig 3 — Synthetic Injections & Optical-Depth Limits](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/swift-fermi-lensed-grb-optical-depth/fig3_injection_efficiency_and_tau_limits.webp)

Motivated by the Skydex candidate `GRB 251115A / GRB 251214B` (`grb-251115a-251214b-lensed`), which was discovered by cross-matching *Fermi*-LAT (`<6%` of GRBs) against *Swift*, we conducted a **pre-registered, all-sky, multi-instrument archival search** that drops the *Fermi*-LAT requirement completely. Using the complete 21.84-year NASA *Swift*-BAT/XRT/UVOT Burst Advocate catalog (`swiftgrbba`: `2,046` GRBs, 2004–2026) and the complete 18.41-year NASA *Fermi*-GBM catalog (`fermigbrst`: `4,441` GRBs, 2008–2026), we swept three complementary multi-day (`1 d ≤ Δt ≤ 365 d`) search channels after masking known Soft Gamma Repeaters (SGRs/magnetars) and the Galactic plane (`|b| < 5°`):

1. **Channel 1 — *Swift*-BAT × *Swift*-BAT (`1–365 d`, `161,720` extragalactic pairs):** Zero spatial coincidences within `≤ 30″` (XRT/UVOT arcsecond tier) or `≤ 6′` (BAT arcminute tier). The single closest extragalactic *Swift*–*Swift* pair within 1 year across 21.84 years is `25.01′` apart (`GRB 220408A` vs `GRB 230205A`).
2. **Channel 2 — *Swift*-BAT × *Fermi*-GBM (`1–180 d`, `146,104` pairs → `995` catalog candidates → `970` raw 64 ms pairs scored):** Our automated pipeline **blindly recovered `GRB 251115A / GRB 251214B` at Rank #1** (`r₂₅₆ = 0.9575` CTIME / `0.9519` TTE, `r₆₄ = 0.8878`, `s = 1.0036 ± 0.0023`, `χ²/dof = 0.877`, `Δt_SSB = 29.23479 d`), proving end-to-end sensitivity (and validating a critical detector-mask zero-padding bug fix!). Strictly excluding the positive control, all `11` novel multi-pulse shortlist pairs were audited with raw *Fermi*-GBM TTE + *Swift*-BAT 64 ms telemetry and **falsified** at `20σ–202σ` on time-stretch `s ≠ 1` and/or spectral hardness.
3. **Channel 3 — Bright Multi-Pulse *Fermi*-GBM × *Fermi*-GBM (`1–120 d`, `1,630` bright bursts → `325` raw 64 ms pairs scored):** All `7` multi-pulse shortlist pairs were audited with raw *Fermi*-GBM TTE across 5 logarithmic energy bands (`10–320 keV`) and **falsified** by free time-stretch (`s ≠ 1` at `11σ–252σ`), chromatic flux-ratio slopes (`3.0σ–21.8σ`), `E_peak` mismatches, and/or our brute-force empirical null.

Calibrating our pipeline with **`18,073` real unrelated bright *Fermi*-GBM pairs** (`12,884` multi-pulse pairs) and **`720` real-template Poisson-dimmed synthetic lensing injections** (`82.5%–86.3%` recovery for `1 ≤ μ₁/μ₂ ≤ 3`, `N_eff = 859.2` effective monitored GRBs) yields direct 95% CL upper limits on the multi-day galaxy-scale strong-lensing optical depth of **`τ_lens < 3.49 × 10⁻³`** (novel pairs) and **`τ_lens < 5.52 × 10⁻³`** (including the recovered positive control), with an empirical Channel 2 rate of **`2.19 × 10⁻³`** (`1 / 455.8`) — squarely consistent with the ΛCDM theoretical prediction of `1–3 × 10⁻³` (Mao 1992; Oguri 2019).

---

## Measured

All cuts were frozen in a dated pre-registration protocol (`2026-12-13T01:05:00Z`) prior to unblinding any pair beyond the positive control.

### Table 1 — Catalog Ingestion, Masking & Three-Channel Pair Counts

| Channel / Stage | Catalog Scope | Time Window | Pairs Evaluated | Spatial / Catalog Candidates | Raw 64 ms Pairs Scored | Raw-TTE Audited | Novel Survivors |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Ch 1: *Swift* × *Swift*** | `1,873` clean extragalactic (`2,046` total, 2004–2026) | `1–365 d` | `161,720` | `0` (`≤ 30″` / `≤ 6′`) | `0` | `0` | **`0`** |
| **Ch 2: *Swift* × *Fermi*-GBM** | `1,371` Swift × `2,539` GBM (`T₉₀ ≥ 2 s`, `flu ≥ 1.5e-6`) | `1–180 d` | `146,104` | `995` (`2,315` spatial) | `970` (`582` BAT + `696` GBM) | `12` *(1 ctrl + 11 novel)* | **`0`** *(ctrl #1)* |
| **Ch 3: *Fermi*-GBM × *Fermi*-GBM** | `1,630` bright GBM (`T₉₀ ≥ 4 s`, `flu ≥ 3e-6`, `err ≤ 5°`) | `1–120 d` | `46,259` | `325` (`836` spatial) | `325` (`512` unique GBM) | `7` *(multi-pulse)* | **`0`** |
| **Empirical Real-GRB Null** | `260` bright GBM bursts (`SNR ≥ 8`, `T₉₀ ∈ [4, 60 s]`) | `|Δt| > 180 d` | `18,073` | `12,884` multi-pulse | `18,073` | — | `99th pct r₂₅₆ = 0.900` |

### Table 2 — Raw-TTE Forensic Audit of Blind Positive Control & Top Falsified Shortlist Pairs

*(Einstein invariants require `r₂₅₆ ≥ 0.85` [Ch2] or `≥ 0.88` [Ch3], `|s − 1.0| ≤ max(0.03, 3σ_s)`, and 5-band `10–320 keV` achromaticity `p_achrom ≥ 0.01` with chromatic slope `≤ 2.5σ`.)*

| Channel & Pair | `Δt` (d) | `sep` (°) | `r₂₅₆` (TTE) | `r₆₄` (TTE) | Stretch `s` (`|s−1|/σ`) | `χ²/dof` (64 ms) | Achromaticity / Hardness | Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| **Ch2 Ctrl: `GRB 251214B` × `bn251115139`** | `29.2348` *(SSB)* | `0.035` | **`0.9519`** | **`0.8878`** | **`1.0036 ± 0.0023` (`1.54σ`)** | **`0.877`** | 4-band BAT×GBM `0.89/0.91/0.88/0.63`; `HR 0.57σ` | **PASS (CTRL)** |
| Ch2: `GRB 200227A` × `bn200404706` | `37.3974` | `8.271` | `0.9244` | `0.8101` | `1.0517 ± 0.0011` (`47.6σ`) | `0.960` | `HR diff = 16.7σ` | **FAIL (`s`, `HR`)** |
| Ch2: `GRB 190220A` × `bn190731943` | `161.8240` | `2.256` | `0.9049` | `0.8332` | `0.9723 ± 0.0011` (`24.4σ`) | `1.225` | `HR diff = 18.2σ` | **FAIL (`s`, `HR`)** |
| Ch2: `GRB 180314A` × `bn171230955` | `73.0723` | `9.323` | `0.8736` | `0.7868` | `0.9842 ± 0.0008` (`20.4σ`) | `1.738` | `χ²/dof = 1.74` | **FAIL (`s`, `χ²`)** |
| Ch2: `GRB 161214B` × `bn170607971` | `175.2452` | `3.936` | `0.8673` | `0.7930` | `1.2467` *(unbounded)* | `1.240` | `|s − 1| = 0.247` | **FAIL (`s`)** |
| Ch3: `bn190620507` × `bn191017391` | `118.8844` | `10.700` | `0.8990` | `0.8116` | `1.0002 ± 0.0003` (`0.69σ`) | `0.756` | `p_achrom = 0.0000`, slope **`7.74σ`**, `E_p 430 vs 272 keV` | **FAIL (chrom)** |
| Ch3: `bn091103912` × `bn091220442` | `46.5299` | `7.516` | `0.8930` | `0.8021` | `0.9731 ± 0.0010` (`28.5σ`) | `1.110` | `p_achrom = 0.014`, `E_p 245 vs 114 keV` | **FAIL (`s`, `E_p`)** |
| Ch3: `bn190215772` × `bn190604446` | `108.6745` | `9.063` | `0.8928` | `0.8428` | `0.8025 ± 0.0012` (`163.4σ`) | `2.856` | `p_achrom = 0.0000`, slope `3.04σ` | **FAIL (`s`, chrom)** |
| Ch3: `bn111012811` × `bn120206949` | `117.1379` | `13.754` | `0.8811` | `0.8462` | `1.2061 ± 0.0037` (`56.2σ`) | `2.524` | `p_achrom = 1e-5`, slope `3.21σ` | **FAIL (`s`, chrom)** |
| Ch3: `bn161220605` × `bn170114833` | `25.2275` | `0.704` | `0.8704` | `0.7993` | `1.0126 ± 0.0006` (`20.6σ`) | `1.384` | `T₉₀ 41.7 vs 29.2 s` (`4.7σ`), `r₂₅₆ < 0.88` | **FAIL (`r`, `s`, `T₉₀`)** |

### Table 3 — Synthetic Strongly-Lensed GRB Injection Recovery (`720` Real-Template Injections)

| Channel | `μ₁/μ₂ = 1.0` | `μ₁/μ₂ = 1.5` | `μ₁/μ₂ = 2.0` | `μ₁/μ₂ = 3.0` | `μ₁/μ₂ = 5.0` | `μ₁/μ₂ = 8.0` | Mean (`1 ≤ μ ≤ 3`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Ch 1: *Swift* × *Swift*** (`r₂₅₆ ≥ 0.80`) | `90.0%` | `82.5%` | `92.5%` | `80.0%` | `52.5%` | `30.0%` | **`86.25%`** |
| **Ch 2: *Swift* × *Fermi*-GBM** (`r₂₅₆ ≥ 0.85`) | `95.0%` | `92.5%` | `87.5%` | `70.0%` | `30.0%` | `10.0%` | **`86.25%`** |
| **Ch 3: *Fermi*-GBM × *Fermi*-GBM** (`r₂₅₆ ≥ 0.88`) | `97.5%` | `90.0%` | `87.5%` | `55.0%` | `17.5%` | `7.5%` | **`82.50%`** |

---

## Inferred

Combining the measured end-to-end recovery efficiencies `⟨ε⟩` (`1 ≤ μ₁/μ₂ ≤ 3`) with standard instrument sky-coverage and live-time duty cycles (*Swift*-BAT `f_det = 0.089` [1.4 sr FOV × 0.80 live-time]; *Fermi*-GBM `f_det = 0.553` [0.65 unocculted sky × 0.85 live-time excluding SAA]) and galaxy-scale delay-window completeness (`f_Δt = 0.92, 0.85, 0.78` for `365, 180, 120 d`):

| Search Channel | Effective Monitored GRBs (`N_eff`) | Novel Detections | 95% CL `τ_lens` (Novel) | Total Incl. Positive Control | 95% CL `τ_lens` (Total) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Ch 1: *Swift* × *Swift*** (`1–365 d`) | `132.3` | `0` | `< 22.65 × 10⁻³` | `0` | `< 22.65 × 10⁻³` |
| **Ch 2: *Swift* × *Fermi*-GBM** (`1–180 d`) | `455.8` | `0` | `< 6.57 × 10⁻³` | `1` *(empirical `2.19 × 10⁻³`)* | `< 10.41 × 10⁻³` |
| **Ch 3: *Fermi*-GBM × *Fermi*-GBM** (`1–120 d`) | `319.0` | `0` | `< 9.39 × 10⁻³` | `0` | `< 9.39 × 10⁻³` |
| **Combined Non-Overlapping 3-Channel** | **`859.2`** | **`0`** | **`< 3.49 × 10⁻³`** | **`1`** | **`< 5.52 × 10⁻³`** |

These constraints directly confront the canonical ΛCDM galaxy-scale strong-lensing optical depth for `z ~ 2` GRBs (`τ_lens ≈ 1–3 × 10⁻³`; Mao 1992; Oguri 2019), ruling out any order-of-magnitude excess of multi-day macro-lensed long GRBs while confirming that discovering `~1` event (`GRB 251115A / 251214B`) across 18.4 years of *Swift* + *Fermi* operations matches cosmological expectations cleanly.

---

## Confidence

- **Positive-control proof:** A real bug in early pipeline testing (pandas stripping leading zeros from *Fermi*-GBM's 14-character `bcat_detector_mask`, causing 809 bursts to extract back-side NaI detectors) was immediately caught because the blind positive control failed to appear. After fixing detector-mask zero-padding, `GRB 251115A / GRB 251214B` jumped straight to **Rank #1 out of 970 Channel 2 pairs** (`r₂₅₆ = 0.952`, `s = 1.0036 ± 0.0023`, `Δt_SSB = 29.23479 d`), confirming pipeline integrity end to end.
- **Empirical real-GRB null (`18,073` pairs):** Among `12,884` real unrelated multi-pulse *Fermi*-GBM pairs, `249` (`1.93%`) exceed `r₂₅₆ ≥ 0.88, r₆₄ ≥ 0.75` and `103` (`0.80%`) exceed `r₂₅₆ ≥ 0.90, r₆₄ ≥ 0.80`, proving quantitatively that waveform correlation alone is insufficient without strict time-stretch (`s = 1.000`) and multi-band achromaticity cuts.

---

## Left out

- **Galactic plane (`|b| < 5°`) and known SGRs:** `165` *Swift* and `418` *Fermi*-GBM triggers at `|b| < 5°` (plus `23` non-GRB text entries and `6` SGR coordinate matches) were excluded by pre-registration to prevent Galactic magnetar repeater contamination.
- **Short GRBs (`T₉₀ < 2 s` in Ch2, `< 4 s` in Ch3) and faint bursts (`fluence < 1.5e-6` in Ch2, `< 3e-6` in Ch3):** Excluded because low-count single-spike light curves lack sufficient temporal complexity to distinguish lensing from unrelated short bursts.
- **High-magnification-ratio pairs (`μ₁/μ₂ > 5`):** Our injection curve (Fig 3) explicitly documents the efficiency drop-off (`18%–53%` at `μ = 5`, `8%–30%` at `μ = 8`) where the fainter image becomes Poisson-noise-limited.

---

## Open questions

1. **Short-delay (`< 1 day`) and sub-threshold searches:** Our pre-registered search targeted galaxy-scale delays (`1 d ≤ Δt ≤ 365 d`) among cataloged triggers; sub-threshold targeted searches in continuous *Fermi*-GBM TTE/CTIME around bright *Swift* GRBs could recover fainter counter-images (`μ₁/μ₂ ≈ 4–10`) that failed onboard GBM triggering.
2. **Cluster-scale delays (`Δt > 365 d`):** Extending the delay baseline to `1–10 years` in the *Swift* × *Swift* arcsecond channel would test galaxy-cluster strong lensing of GRBs.

---

## Reproduce

Run the standalone verification script from the Skydex repository root (requires Python 3.10+ standard library only):

```bash
bash findings/code/swift-fermi-lensed-grb-optical-depth/run_all.sh
```

This verifies blind positive-control recovery (`GRB 251115A / GRB 251214B`), confirms zero novel survivors across all 18 raw-TTE shortlisted pairs, and independently recomputes all 95% CL Poisson strong-lensing optical-depth limits from `results_bundle.json`.

---

## Corrections

- **2026-12-13:** Initial release of the 22-year *Swift*-BAT × 18.4-year *Fermi*-GBM all-sky strong-lensing GRB search and optical-depth limits.
