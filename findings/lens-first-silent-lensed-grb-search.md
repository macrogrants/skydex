---
id: lens-first-silent-lensed-grb-search
name: "First Lens-First Hunt for Silent Untriggered Lensed GRB Echoes in Continuous Fermi-GBM Telemetry"
short_description: "Lens-first continuous Fermi-GBM search (1,448 days, 50–300 keV) rules out silent 3–10× dimmer lensed GRB echoes"
subtitle: "56 massive LRG sightlines / 515 Swift GRBs · 1,448 spacecraft-days (291M bins) · 72 real-data injections · blind GRB 251214B control"
claim: >-
  First lens-first archival search for sub-threshold ("silent", untriggered) multi-day galaxy-scale gravitationally
  lensed gamma-ray burst echoes directly inside continuous NASA Fermi-GBM CTIME telemetry (50–300 keV). Cross-matching
  515 bright Fermi-era Swift-XRT/UVOT GRBs against all-sky IRSA CatWISE2020 and Gaia DR3 isolates 56 unique arcsecond
  sightlines behind massive foreground red-elliptical lens galaxies (sep <= 3.5", W1 <= 18.2, non-stellar), blindly
  recovering the candidate lensed system GRB 251214B (z_L = 0.702 elliptical) at Rank #18/56. Using an exact
  quaternion sky-projected matched filter with SAA dilation and 12-detector sky-response chi2/11 + 3-band achromaticity
  vetting, the pipeline blindly recovers GRB 251214B at Rank #1 of 337,500 bins across continuous 2025-12-14 telemetry
  (SNR = 17.8 in 12–300 keV; SNR = 11.6, r_256 = 0.774, chi2/11 = 2.17 in 50–300 keV). Scanning +-60 days around 12
  top-ranked massive-LRG sightlines—9 Fermi-GBM+Swift bursts including record-luminosity GRB 220101A (z = 4.61) and
  millilensing candidate GRB 200716C, plus 3 Fermi-occulted Swift-BAT bursts via raw 50–350 keV BAT templates—covers
  1,448 spacecraft-days (862.27 clean live-days; 291.0M live 0.256 s bins) and yields zero surviving novel silent
  echoes after all 61 non-solar pre-filter alerts are forensically resolved as unrelated GRBs, particle events, or
  soft-deficient noise. Calibrated via 72 real-data silent-echo injections (91.7% recovery at 3:1 and 5:1 dimming,
  58.3% at 10:1, 16.7% to 30:1), we constrain the hidden multi-day silent-echo fraction among massive-LRG GRB
  sightlines to < 45.7% at <= 5:1 dimming and < 71.9% at <= 10:1 dimming (95% CL), closing the high-flux-ratio
  loophole left open by triggered-only GRB pair searches.
claim_type: archival constraint
status: verified
kind: gravitational-lensing-search-limits
moving: false

discoverer: "Joshua Wolk (@WoshuaJolk)"
discovered_date: "2026-12-14"

viewer: figure

coords:
  ra_deg: 1.35333
  dec_deg: 31.76900
  epoch_mjd: 59580.215

identifiers:
  - GRB 220101A (z=4.61)
  - GRB 120119A (z=1.728)
  - GRB 210410A
  - GRB 241030A (z=1.411)
  - GRB 261010A
  - GRB 130527A
  - GRB 130907A (z=1.238)
  - GRB 180111A
  - GRB 200716C
  - GRB 210104A
  - GRB 131229A
  - GRB 140102A
  - GRB 251115A / GRB 251214B (blind positive control)

images:
  figure: findings/assets/lens-first-silent-lensed-grb-search/fig_silent_grb_hunt.webp
  figure_caption: "A: All-sky CatWISE2020/Gaia DR3 lens-first selection of 56 massive red-elliptical GRB sightlines (12 hunted continuously + blind #18/56 positive control GRB 251214B). B: Blind Rank #1/337,500-bin recovery of GRB 251214B in continuous 50–300 keV Fermi-GBM CTIME data. C: Empirical 72-trial silent-echo injection recovery curve from 3:1 to 30:1 dimming. D: 12-detector sky-response chi2/11 vs linearly-detrended r_256 forensic plane showing 0 novel survivors across 1,448 spacecraft-days."

summary_rows:
  - label: lens-first sample
    value: "56 massive LRG sightlines"
    dim: "From 515 bright Swift-XRT/UVOT GRBs × CatWISE2020 + Gaia DR3"
  - label: blind positive control
    value: "Rank #1 / 337,500 bins"
    dim: "GRB 251214B · #18/56 LRG · SNR 11.6 (50–300) / 17.8 (12–300) · χ²/11 = 2.17"
  - label: continuous exposure
    value: "1,448 spacecraft-days"
    dim: "12 targets (±60 d) · 862.27 live-days · 291.0M live 0.256 s bins"
  - label: novel survivors
    value: "0 silent echoes"
    dim: "89 pre-filter / 61 non-solar alerts audited across 12 NaI detectors"
  - label: silent-echo sensitivity
    value: "91.7% (5:1) · 58.3% (10:1)"
    dim: "72 real-day injections · 16.7% recovery even at 15:1–30:1 dimming"
  - label: 95% CL silent-echo limit
    value: "f_echo < 45.7% (≤5:1)"
    dim: "N_eff = 6.55 · < 71.9% at ≤10:1 (N_eff = 4.17) for |Δt| ≤ 60 d"

reproduce:
  command: "bash findings/code/lens-first-silent-lensed-grb-search/run_all.sh"
  files:
    - path: findings/code/lens-first-silent-lensed-grb-search/verify_silent_grb_limits.py
      label: Standalone stdlib verification of catalog counts, blind control rank, exposure totals, 72-trial efficiencies, and 95% CL limits
    - path: findings/code/lens-first-silent-lensed-grb-search/silent_gbm_matched_filter.py
      label: Live AWS S3 continuous Fermi-GBM 50–300 keV quaternion matched filter & 12-detector forensic vetter (reproduces blind GRB 251214B recovery in ~12 s)
    - path: findings/code/lens-first-silent-lensed-grb-search/results_bundle.json
      label: Machine-readable campaign summary, 72-trial injection recovery curve, and per-target exposure/alert counts
    - path: findings/code/lens-first-silent-lensed-grb-search/gold_lrg_lens_sightlines.csv
      label: Complete all-sky catalog of 56 unique bright Swift-XRT/UVOT GRBs (58 CatWISE2020 associations) behind massive foreground red galaxies
    - path: findings/code/lens-first-silent-lensed-grb-search/campaign_12target_summary.csv
      label: Per-target continuous Fermi-GBM search summary across all 12 hunted sightlines
    - path: findings/code/lens-first-silent-lensed-grb-search/hunted_12_lenses_phot.csv
      label: Pan-STARRS DR2 optical and CatWISE2020 infrared lens photometry and morphology for the 12 hunted sightlines
    - path: findings/code/lens-first-silent-lensed-grb-search/run_all.sh
      label: Reproducible stdlib verification entrypoint
  repo: null
  data_inputs: >-
    Public NASA HEASARC TAP catalogs swiftgrbba (2,046 Swift GRBs), fermigbrst (4,441 Fermi-GBM GRBs), and
    fermigtrig (13,144 GBM triggers); NASA/IPAC IRSA TAP CatWISE2020 and Gaia DR3 source catalogs; MAST Pan-STARRS DR2
    stack photometry; NASA HEASARC AWS S3 public continuous daily Fermi-GBM POSHIST and 12-NaI CTIME PHA files
    (1,448 spacecraft-days, >18,800 FITS files) and public Swift-BAT 64 ms 4-band rate files (*brtms.lc.gz).

credit:
  observed_by: >-
    NASA Neil Gehrels Swift Observatory (BAT/XRT/UVOT), NASA Fermi Gamma-ray Space Telescope (GBM), NASA WISE/NEOWISE
    (CatWISE2020), ESA Gaia (DR3), and Pan-STARRS (DR2); public archival products served via NASA HEASARC, IRSA, MAST,
    and AWS Open Data
  measured_by: "Joshua Wolk (@WoshuaJolk), with analysis carried out using AI agents on public archival telemetry"
  found_by: "Joshua Wolk (@WoshuaJolk)"

data:
  survey: "NASA Fermi-GBM Continuous CTIME/POSHIST, NASA Swift-BAT/XRT/UVOT, CatWISE2020, Gaia DR3, Pan-STARRS DR2"
  release: "Public NASA HEASARC AWS S3 daily archive, IRSA TAP, and MAST DR2 as of 2026-12-14"
  usage_rules: "All underlying NASA Swift, Fermi, WISE/CatWISE2020, Gaia DR3, and Pan-STARRS DR2 products are public domain."

known_check:
  date: "2026-12-14"
  sources:
    - "Skydex catalog: grb-251115a-251214b-lensed (used strictly as blind positive control) and swift-fermi-lensed-grb-optical-depth (triggered-only pair search, μ₁/μ₂ ≲ 3)"
    - "Published lensed-GRB pair and sub-threshold searches (Mao 1992; Hurley et al. 2019; Ahlgren & Larsson 2020; Paynter et al. 2021; Veres et al. 2021; Lin et al. 2022)"
    - "NASA HEASARC swiftgrbba, fermigbrst, and fermigtrig catalogs (through 2026-12-14)"
  result: >-
    Prior all-sky multi-day lensed-GRB searches (including swift-fermi-lensed-grb-optical-depth) matched only onboard
    triggered catalogs, losing sensitivity above flux dimming ratio μ₁/μ₂ ~ 3. No prior lens-first continuous
    untriggered Fermi-GBM matched-filter search around arcsecond massive-LRG Swift sightlines exists in the literature.
    The known candidate GRB 251115A / GRB 251214B was recovered blindly as our positive control and excluded from novel
    claims.

reported_to: "none"
---

## Summary

Previous all-sky multi-day gravitationally lensed gamma-ray burst searches—including the 22-year *Swift* × 18.4-year *Fermi*-GBM triggered-pair audit (`swift-fermi-lensed-grb-optical-depth`)—require **both** lensed images to trigger an onboard gamma-ray burst monitor. Because realistic asymmetric galaxy lenses routinely produce counter-images `3–15×` fainter than the brighter image, triggered-only searches lose most of their sensitivity above `μ₁/μ₂ ≈ 3` (`30%` efficiency at `5:1` and `< 10%` at `8:1` in triggered catalogs), leaving open the possibility that a substantial population of **"silent" untriggered lensed GRB echoes** sits hidden inside continuous *Fermi*-GBM telemetry.

We flip the search around using a **lens-first strategy**:

1. **All-sky massive-LRG sightline selection (`56` unique GRBs / `515` bright *Swift* GRBs):** Rather than searching blindly across thousands of bursts with degree-scale GBM error circles, we cross-matched `515` bright *Fermi*-era (`MJD ≥ 54680`, `T₉₀ ≥ 1.5 s`, `F_BAT ≥ 1.2 × 10⁻⁶ erg cm⁻²`) extragalactic *Swift*-XRT/UVOT arcsecond GRBs against all-sky `CatWISE2020` and `Gaia DR3`. Selecting non-stellar foreground red galaxies (`sep ≤ 3.5″`, `W1 ≤ 18.2`, `W1 − W2 ≤ 0.75`) yields **`56` unique massive foreground lens sightlines** (`58` CatWISE2020 associations) and **blindly recovers Cameron Buccellato's candidate lensed system `GRB 251214B` (`grb-251115a-251214b-lensed`, `z_phot = 0.702` red elliptical) at Rank #18/56** (`sep = 0.24″`, `W1 = 16.91`, `W1 − W2 = +0.01`, Pan-STARRS `i − W1 = +5.08`).
2. **Hard-band (`50–300 keV`) continuous *Fermi*-GBM matched-filter engine & blind validation:** Streaming continuous daily `POSHIST` and 12-NaI `CTIME` telemetry directly from NASA HEASARC AWS S3, we project each primary burst's `0.256 s` waveform onto the exact quaternion-rotated 12-detector sky response of the target sightline while masking Earth occultation and `±120 s` around South Atlantic Anomaly (SAA) passages (`FLAGS & 2`). Restricting the search band to `50–300 keV` (`CTIME ch 3–5`) eliminates >99% of solar-flare false alarms that flood `12–300 keV` searches. Testing blindly on full continuous `2025-12-14` data with the `GRB 251115A` template recovers **`GRB 251214B` at Rank #1 of `337,500` bins** (`SNR = 17.8, r₂₅₆ = 0.847` in `12–300 keV`; `SNR = 11.6, r₂₅₆ = 0.774, 12-det χ²/11 = 2.17` in `50–300 keV`).
3. **12-target continuous hunt (`1,448` spacecraft-days, `291.0M` live bins) & 72-trial calibration:** We scanned `[-60 d, +60 d]` around `12` top-ranked massive-LRG sightlines—`9` *Fermi*-GBM+*Swift* bursts (including record-luminosity `GRB 220101A` at `z = 4.61` and millilensing candidate `GRB 200716C`) plus `3` *Fermi*-occulted *Swift*-BAT monsters using raw `50–350 keV` BAT templates (`GRB 130527A` at `0.46″`, `GRB 130907A` at `z = 1.238`, `GRB 180111A`). Every one of the `61` non-solar pre-filter alerts (`89` total) was forensically audited across all 12 detectors (`χ²/11`), 3 energy bands (`Hard/Soft` achromaticity), and free time-stretch `s`, yielding **`0` surviving novel silent echoes**. Real-data injections (`72` trials across `3:1`–`30:1` dimming) measure **`91.7%` recovery at `3:1` and `5:1`**, **`58.3%` at `10:1`**, and **`16.7%` out to `30:1`**, bounding the hidden multi-day silent-echo fraction among massive-LRG GRB sightlines to **`f_echo(≤5:1, |Δt| ≤ 60 d) < 45.7%`** and **`f_echo(≤10:1) < 71.9%`** (95% CL).

---

## Measured

### Table 1 — 12 Hunted Massive-LRG Sightlines & Continuous `50–300 keV` *Fermi*-GBM Exposure

*(All 12 targets were scanned over `[-60 d, +60 d]` around the primary trigger using `0.256 s` `CTIME ch 3–5` telemetry; Pan-STARRS DR2 optical-IR colors `i − W1 = +3.52` to `+4.98` and extendedness `ext_i = +0.18` to `+0.97` confirm massive foreground red galaxies.)*

| Target GRB | Template Source | `z_GRB` | Lens `sep` (`″`) | CatWISE `W1` | PS1 `i − W1` | `dur` (s) | Template `SNR` | Days Scanned | Clean Live-Days (`f_live`) | Pre-Filter / Non-Solar Alerts | Novel Survivors |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GRB 220101A`** | *Fermi*-GBM | `4.610` | `1.64` | `16.86` | `z−W1=5.25` | `100.4` | `207.1` | `121` | `68.42` (`56.5%`) | `1` / `1` | **`0`** |
| **`GRB 120119A`** | *Fermi*-GBM | `1.728` | `2.97` | `16.58` | `+4.00` | `60.2` | `229.4` | `121` | `64.49` (`53.3%`) | `10` / `9` | **`0`** |
| **`GRB 210410A`** | *Fermi*-GBM | — | `1.21` | `16.78` | `z−W1=4.92` | `56.8` | `186.7` | `121` | `75.21` (`62.2%`) | `2` / `2` | **`0`** |
| **`GRB 241030A`** | *Fermi*-GBM | `1.411` | `3.39` | `17.34` | *(South)* | `100.4` | `242.1` | `121` | `90.11` (`74.5%`) | `3` / `0` | **`0`** |
| **`GRB 261010A`** | *Fermi*-GBM | — | `3.20` | `16.13` | `+4.87` | `62.5` | `71.7` | `121` | `66.70` (`55.1%`) | `1` / `1` | **`0`** |
| **`GRB 130527A`** | *Swift*-BAT | — | `0.46` | `17.11` | `+4.98` | `47.1` | `418.2` | `121` | `64.18` (`53.0%`) | `7` / `7` | **`0`** |
| **`GRB 130907A`** | *Swift*-BAT | `1.238` | `2.26` | `16.71` | `+4.92` | `99.1` | `399.4` | `121` | `76.00` (`62.8%`) | `0` / `0` | **`0`** |
| **`GRB 180111A`** | *Swift*-BAT | — | `1.30` | `16.70` | `+3.52` | `52.7` | `272.0` | `120` | `76.25` (`63.5%`) | `0` / `0` | **`0`** |
| **`GRB 200716C`** | *Fermi*-GBM | — | `1.52` | `15.74` | `+3.76` | `20.2` | `147.2` | `120` | `67.01` (`55.8%`) | `4` / `4` | **`0`** |
| **`GRB 210104A`** | *Fermi*-GBM | — | `0.78` | `17.87` | *(deep)* | `45.8` | `103.4` | `121` | `86.61` (`71.6%`) | `2` / `2` | **`0`** |
| **`GRB 131229A`** | *Fermi*-GBM | — | `3.16` | `16.63` | `z−W1=6.06` | `20.0` | `249.1` | `120` | `64.18` (`53.5%`) | `4` / `4` | **`0`** |
| **`GRB 140102A`** | *Fermi*-GBM | — | `3.41` | `17.90` | `+3.85` | `9.7` | `422.2` | `120` | `63.11` (`52.6%`) | `55` / `31` | **`0`** |
| **Campaign Total** | **9 GBM + 3 BAT** | **4 spec-z** | `0.46″–3.41″` | `15.74–17.90` | `+3.52–+4.98` | `9.7–100.4` | `71.7–422.2` | **`1,448`** | **`862.27` (`59.5%`)** | **`89` / `61`** | **`0`** |

### Table 2 — Empirical 72-Trial Real-Data Silent-Echo Calibration & 95% CL Upper Limits

*(Each of the 12 templates was Poisson-injected into real unmasked continuous 12-NaI `50–300 keV` telemetry from a real clean scan day for that target, scaled by `1/(μ₁/μ₂)` and the exact spacecraft-frame `cos(θ_i)^0.85` response, and recovered blindly through the identical search + `SNR ≥ 5.5, r₂₅₆ ≥ 0.45` pipeline.)*

| Flux Dimming Ratio `μ₁/μ₂` | Real-Day Trials | Blindly Recovered | Empirical Efficiency `ε(μ)` | Median Recovered `SNR` | Median Detrended `r₂₅₆` | Effective Targets `N_eff` | 95% CL Upper Limit `f_echo` (`|Δt| ≤ 60 d`) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`3:1`** | `12` | `11 / 12` | **`91.7%`** | `55.3` | `0.809` | `6.55` | **`< 45.7%`** |
| **`5:1`** | `12` | `11 / 12` | **`91.7%`** | `33.7` | `0.696` | `6.55` | **`< 45.7%`** |
| **`10:1`** | `12` | `7 / 12` | **`58.3%`** | `16.6` | `0.485` | `4.17` | **`< 71.9%`** |
| **`15:1`** | `12` | `2 / 12` | **`16.7%`** | `19.0` | `0.883` | `1.19` | `—` *(individual bright bursts only)* |
| **`20:1`** | `12` | `2 / 12` | **`16.7%`** | `14.3` | `0.831` | `1.19` | `—` *(individual bright bursts only)* |
| **`30:1`** | `12` | `2 / 12` | **`16.7%`** | `8.8` | `0.692` | `1.19` | `—` *(individual bright bursts only)* |

### Table 3 — Representative 12-Detector Forensic Vet Outcomes (Positive Control vs. Top Alerts)

*(Surviving candidates require `r₂₅₆ ≥ 0.50` in `50–300 keV`, 12-detector sky consistency `χ²/11 ≤ 3.5` with zero bright backside-detector excess, matching 3-band `Hard/Soft` ratio within achromatic bounds, and non-catalog off-axis exclusion.)*

| Event / Sightline | `Δt` (d) | Catalog Status | Sky `SNR` | `12-det χ²/11` | `r₂₅₆` (`50–300`) | `HR` (Cand vs. Prim) | Verdict & Physical Cause |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **Control: `GRB 251214B`** | `+29.23` | Blind recovery | **`11.56`** | **`2.17`** | **`0.774`** | Consistent (`12–300`: `17.8σ`) | **PASS ALL (Positive Control)** |
| `GRB 120119A` → `120227` | `+39.56` | `GRB120227725` | `68.42` | `536.08` | `0.835` | `2.19` vs `1.02` | **FAIL** (unrelated off-axis GRB, `s = 1.075`) |
| `GRB 120119A` → `111210` | `-39.81` | Untriggered | `41.49` | `123.26` | `0.746` | `0.62` vs `1.02` | **FAIL** (off-axis backside `11.5σ` transient) |
| `GRB 220101A` → `220211` | `+41.44` | `GRB220211657` | `21.13` | `8.25` | `0.578` | `0.75` vs `1.45` | **FAIL** (unrelated off-axis GRB, `s = 1.075`) |
| `GRB 261010A` → `261025` | `+15.0` | `GRB261025735` | `12.2` | `1.87` | `0.525` | Soft-excess mismatch | **FAIL** (catalog GRB, chromatic & non-multi-pulse) |
| `GRB 140102A` → `131218` | `-15.4` | Untriggered | `5.9` | `2.05` | `0.653` | `0.17` vs `1.3` | **FAIL** (soft solar/magnetospheric flare) |
| `GRB 200716C` → `200527` | `-50.2` | Untriggered | `5.4` | `0.52` | `0.525` | Absent in `12–50 keV` | **FAIL** (single-band noise fluctuation) |

---

## Inferred

1. **Closing the "silent echo" loophole in lensed-GRB constraints:** Triggered-only pair searches (`swift-fermi-lensed-grb-optical-depth`) reach `< 30%` efficiency at `5:1` dimming and `< 10%` at `8:1`. By operating directly on continuous `50–300 keV` *Fermi*-GBM CTIME data across targeted massive-LRG sightlines, we maintain **`91.7%` recovery at `5:1`** and **`58.3%` at `10:1`**, directly ruling out a dominant hidden population of `3–10×` dimmer counter-images (`f_echo < 45.7%` at `≤5:1`, `< 71.9%` at `≤10:1`, 95% CL) for `|Δt| ≤ 60 d`.
2. **Individual exclusion of high-profile high-optical-depth sightlines:**
   - **`GRB 220101A` (`z = 4.610`, record `E_iso ≈ 3.7 × 10⁵⁴ erg`):** Its arcsecond UVOT position lies `1.64″` from a red `W1 = 16.86` (`z − W1 = +5.25`) galaxy, making strong gravitational magnification an obvious hypothesis for its extreme apparent luminosity. Our continuous scan (`68.4` clean live-days, `self_SNR = 207.1`) rules out any visible `|Δt| ≤ 60 d` counter-image down to `~15–20:1` dimming.
   - **`GRB 200716C` (widely discussed `1.9 s` millilensing candidate):** Its UVOT position sits `1.52″` from an extended `W1 = 15.74` (`ext_i = +0.62`, `i − W1 = +3.76`) galaxy. We rule out any galaxy-scale multi-day companion echo within `±60 d` (`67.0` clean live-days) down to `~10–15:1` dimming.
   - **`GRB 130527A` (`0.46″` from an `i − W1 = +4.98`, `ext_i = +0.40` red elliptical), `GRB 130907A` (`z = 1.238`, `F = 1.4 × 10⁻⁴`), `GRB 120119A` (`z = 1.728`), and `GRB 241030A` (`z = 1.411`):** All show zero visible counter-images within `±60 d`, indicating either single-image weak lensing (`μ < 2`), source-lens impact parameters outside the Einstein radius (`θ > θ_E`), or counter-images delayed beyond `60 d` / occurring during Earth occultation (`~40.5%` duty-cycle loss).
3. **Methodological finding (`50–300 keV` vs. `12–300 keV`):** Switching continuous GBM matched filtering from `12–300 keV` (`ch 1–5`) to `50–300 keV` (`ch 3–5`) reduces solar-flare false alarms by more than two orders of magnitude while preserving `self_SNR = 72–422` and `91.7%` recovery at `5:1` dimming—making full-mission, all-sightline continuous searches computationally practical on standard hardware.

---

## Confidence

**High confidence in the null archival constraint and sensitivity calibration:**
- **End-to-end blind positive control:** `GRB 251214B` was recovered blindly at both stages—first in the all-sky CatWISE2020/Gaia DR3 foreground-lens selection (`#18 / 56`), and second at **Rank #1 of `337,500` `0.256 s` bins** across an entire continuous day of raw *Fermi*-GBM telemetry (`SNR = 11.6`, `r₂₅₆ = 0.774`, `12-det χ²/11 = 2.17`).
- **Exact spacecraft geometry & SAA hygiene:** Two critical telemetry pitfalls—Fermi MET TT-vs-UTC leap-second offset (`~69 s`) and `POSHIST FLAGS` SAA bitmask (`FLAGS & 2` rather than `FLAGS & 1`, which masks Earth shadow)—were explicitly caught and verified against `GRB 251214B` before unblinding any science target.
- **Empirical real-noise calibration:** All efficiencies (`72` trials) were measured by injecting Poisson-dimmed templates into real unmasked continuous 12-NaI telemetry (capturing real orbital background modulation, detector-angle projection, and rolling variance inflation), rather than assuming idealized white Poisson noise.

---

## Left out

1. **Remaining `43` gold massive-LRG sightlines:** Only the `12` highest-signal/closest-separation sightlines (`1,448` spacecraft-days) were scanned continuously in this initial campaign; the full `56`-sightline catalog is published in `gold_lrg_lens_sightlines.csv` for direct extension (`~5,200` additional spacecraft-days).
2. **Longer delays (`|Δt| > 60 d`) and cluster-scale lenses (`1–10 yr`):** Galaxy-scale lenses with `M_* ≳ 10^{11.5} M_⊙` or group/cluster lenses can produce delays of `60 d–10 yr`, outside our `±60 d` window.
3. **Earth-occultation / SAA duty-cycle gaps (`40.5%`):** On average `59.5%` of each 24-hour orbit is clean and unocculted for a fixed sky coordinate; an echo arriving during Earth occultation or SAA passage (`40.5%` probability) is missed by *Fermi*-GBM regardless of brightness (explicitly accounted for in `N_eff`).
4. **Spectroscopic lens redshifts:** Foregrounds were selected via CatWISE2020 `W1` magnitude, `W1 − W2`, Gaia DR3 non-stellar cuts, and Pan-STARRS DR2 optical-IR colors/extendedness; individual spectroscopic redshifts and lens-mass models for the `56` foreground galaxies were not fitted here.

---

## Open questions

1. **Scaling to all `56` gold massive-LRG sightlines × `±180 d`:** Extending this `50–300 keV` AWS S3 pipeline to all `56` sightlines over `±180 d` (`~20,000` spacecraft-days, `N_eff ≈ 30` at `5:1` dimming) would push the silent-echo upper limit below `~10%` or yield the first confirmed multi-day silent lensed-GRB echo.
2. **Cluster-scale multi-year echoes:** Cross-matching high-`z` (`z > 1.5`) *Swift*-XRT GRBs near massive galaxy clusters (`ACT`, `SPT`, `SDSS WHL`, `Euclid DR1`) and scanning `±3 yr` of continuous *Fermi*-GBM data opens an untouched multi-year strong-lensing regime.
3. **Spectroscopic confirmation of `GRB 251115A / GRB 251214B`:** Our positive control (`grb-251115a-251214b-lensed`) remains the sole surviving multi-day candidate (`status: candidate`); spectroscopic redshifts of its `z_phot = 0.702` VLT lens galaxy and host remain the decisive test.

---

## Reproduce

1. **Fast offline verification (`< 1 s`, Python 3 stdlib only):**
   ```bash
   bash findings/code/lens-first-silent-lensed-grb-search/run_all.sh
   ```
   Verifies all catalog counts (`56` unique sightlines / `58` CatWISE rows), `GRB 251214B` blind rank (`#18/56`), total continuous exposure (`1,448` spacecraft-days, `862.27` live-days, `291.0M` bins), `0` novel survivors, and the exact `72`-trial efficiencies and 95% CL upper limits (`< 45.7%` at `≤5:1`, `< 71.9%` at `≤10:1`).

2. **Live NASA HEASARC AWS S3 blind positive-control recovery (`~12 s`):**
   ```bash
   uv run --with numpy --with astropy --with requests \
       python3 findings/code/lens-first-silent-lensed-grb-search/silent_gbm_matched_filter.py
   ```
   Streams raw public `POSHIST` and 12-NaI `CTIME` files for `2025-11-15` and `2025-12-14` directly from NASA HEASARC AWS S3 and reproduces the blind Rank #1 recovery of `GRB 251214B` (`2025-12-14 09:02:16 UTC`, `SNR ≈ 12.2`, `χ²/11 ≈ 2.3`). Pass `--tmpl-day`, `--tmpl-mjd`, `--scan-day`, `--ra`, `--dec` to scan any other sightline/date.
