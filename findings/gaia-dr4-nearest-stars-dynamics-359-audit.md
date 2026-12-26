---
id: gaia-dr4-nearest-stars-dynamics-359-audit
name: "Complete 359-Star Audit of Gaia DR4 NearestStarsDynamics Within 10 pc: Astrometric Radial-Velocity Validation, Perspective-Acceleration Traps, and Genuine Accelerator Separation"
short_description: "359-star Gaia DR4 10 pc audit: RV test (rho=0.845), UPM J0815-2344 accelerator, and EV Lac -0.001 km/s sentinel"
claim: >-
  A complete audit of all 359 solar-neighborhood stars (201 single stars) in ESA Gaia DR4 NearestStarsDynamics within 10 pc (Zenodo DOI 10.5281/zenodo.25660650) validates Gaia DR4 astrometric perspective radial velocities across 78 precise-RV single stars (Spearman rho = 0.8445, p = 2.61e-22, median residual +0.25 km/s; 14 stars with |z| > 3) and documents three systematic archive pipeline traps: (1) L 788-34 (Gaia DR4 2595284016771502080), where a corrupted -1,485.68 km/s DACE radial velocity injects a spurious 43.56-sigma acceleration (0.336 mas/yr^2) that collapses by >22x to 0.0147 mas/yr^2 upon correction; (2) all six single stars with NaN spectroscopic RV and >=3-sigma tangential acceleration, cleanly separating five white dwarfs with unsubtracted perspective acceleration (van Maanen's Star, LAWD 37, HL 4, Wolf 489, CD-32 5613) from the genuine physical accelerator UPM J0815-2344 (M4, d = 9.90 pc, 5.04 sigma, unphysical perspective rv_astrom = +1,093.8 +/- 269.2 km/s); and (3) EV Lac (Gaia DR4 1934263333784036736), where a negative uncertainty sentinel (rv_astrom_error = -0.001 km/s) silently breaks inverse-variance pipelines.
claim_type: catalogue audit
status: confirmed
kind: solar-neighborhood-astrometric-dynamics-audit
uat:
  - Solar neighborhood
  - Astrometry
  - Radial velocity
  - White dwarf stars
  - Proper motions
  - Gaia
moving: false
discoverer: "Ayan Mitra, Phuong M. Cao (@pmcao)"
discovered_date: "2026-12-26"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-nearest-stars-dynamics-359-audit/fig1_nsd_pipeline_audit.webp"
  figure_caption: "Full 359-star audit of Gaia DR4 NearestStarsDynamics within 10 pc, showing the 78-star astrometric vs. spectroscopic radial-velocity validation (Spearman rho = 0.8445, p = 2.61e-22), the 43.6-sigma L 788-34 DACE RV trap, separation of genuine accelerator UPM J0815-2344 from the five NaN-RV white dwarfs, and EV Lac's negative uncertainty sentinel."
summary_rows:
  - label: Complete 10 pc census
    value: "359 stars (201 single)"
    dim: "100% of ESA Gaia DR4 NearestStarsDynamics audited with reproducible CSV + verify.py"
  - label: Astrometric RV test
    value: "rho = 0.8445 (N = 78)"
    dim: "p = 2.61e-22 · median residual +0.25 km/s · 14 single stars with |rv_z| > 3"
  - label: Trap 1 (L 788-34)
    value: "43.56 sigma -> 0.0147 mas/yr^2"
    dim: "Corrupted DACE rv_spect = -1,485.68 km/s injects >22x fake tangential acceleration"
  - label: Trap 2 (6 NaN-RV stars)
    value: "5 WDs vs. UPM J0815-2344"
    dim: "Separates 5 perspective-motion WDs from real physical accelerator UPM J0815-2344 (5.04 sigma)"
  - label: Trap 3 & Zenodo DOI
    value: "EV Lac (-0.001 km/s) · 10.5281/zenodo.25660650"
    dim: "Negative rv_astrom_error sentinel absent from prior 6-star note · full PDF & data on Zenodo"
reproduce:
  command: "python3 findings/code/gaia-dr4-nearest-stars-dynamics-359-audit/verify.py"
  files:
    - path: findings/code/gaia-dr4-nearest-stars-dynamics-359-audit/verify.py
      label: Offline deterministic verification of all 359 stars, 78-star RV correlation, and all three pipeline traps
    - path: findings/code/gaia-dr4-nearest-stars-dynamics-359-audit/table_nsd_359_audit.csv
      label: Complete 359-star Gaia DR4 NearestStarsDynamics audit table with vector-sum accelerations and z-scores
  repo: null
  data_inputs: "ESA Gaia DR4 gaiadr4.nearest_stars_dynamics (359 stars within 10 pc) cross-checked against HARPS/DACE radial velocities and perspective-acceleration geometry."
credit:
  observed_by: "ESA Gaia"
  measured_by: "ESA/Gaia/DPAC (DR4); Mitra & Cao (2026)"
  found_by: "Ayan Mitra and Phuong M. Cao (@pmcao)"
data:
  survey: "ESA Gaia DR4"
  release: "Gaia DR4 (2026) and Zenodo v1 (2026-12-26)"
  usage_rules: "CC BY 4.0 (https://doi.org/10.5281/zenodo.25660650). Public ESA Gaia DR4 archive data."
known_check:
  date: "2026-12-26"
  sources:
    - ESA Gaia DR4 archive
    - Zenodo (original table v2026-12-11)
    - NASA ADS
    - SkyDex catalog & PRs
  result: "Concurrent SkyDex entry gaia-dr4-10pc-table-accelerations (PR #3971, H. Wasserbaech) notes the 6 missing/wrong-RV stars (L 788-34 and 5 WDs); this entry provides the complete 359-star / 201-single-star catalog audit, 78-star astrometric perspective-RV validation (rho = 0.8445, p = 2.61e-22), explicit separation of genuine physical accelerator UPM J0815-2344 (M4, 9.90 pc) from the 5 NaN-RV WDs, and documentation of EV Lac's -0.001 km/s negative uncertainty sentinel."
reported_to: "Zenodo v1 (2026-12-26) https://doi.org/10.5281/zenodo.25660650"
---

## Plain-language summary
Gaia DR4's `NearestStarsDynamics` table tracks the subtle 3D motions and accelerations of all 359 known stars within 10 parsecs of the Sun. Auditing the entire table confirms that Gaia's purely geometric (perspective) radial velocities match precision spectroscopy tightly across 78 single stars, while exposing three distinct archive traps that can mislead companion searches: a 1,000x-corrupted radial velocity for L 788-34, five white dwarfs whose unsubtracted perspective motion mimics acceleration (contrasted with the genuine nearby red-dwarf accelerator UPM J0815-2344), and a negative error sentinel (`-0.001 km/s`) on EV Lac.

## Full Preprint and Archival Record
The complete manuscript PDF, 359-star audit table, diagnostic figure, and verification code are archived permanently on Zenodo at **[https://doi.org/10.5281/zenodo.25660650](https://doi.org/10.5281/zenodo.25660650)** (Mitra & Cao 2026).

## Methods
We retrieved all 359 entries (201 single stars, `multiplicity == 1`) from ESA Gaia DR4 `gaiadr4.nearest_stars_dynamics` and audited: (1) astrometric perspective radial velocities `rv_astrom` against spectroscopic radial velocities `rv_true_spec` (accounting for gravitational redshift and convective blueshift) for all 78 single stars with `rv_astrom_error < 20 km/s` and `|rv_spect| < 300 km/s`; (2) vector-sum tangential accelerations (`accel + persp_accel`) to detect unsubtracted or over-subtracted perspective acceleration; and (3) sentinel/non-physical uncertainty values across all columns.

## Key Results
1. **Population astrometric-RV validation ($N = 78$):** Across precise single stars, Gaia DR4 astrometric perspective radial velocities agree tightly with spectroscopic velocities (**Spearman $\rho = 0.8445$, $p = 2.61\times 10^{-22}$**, median offset **$+0.25\,\mathrm{km\,s}^{-1}$**), with 14 single stars showing $|z| > 3$ discrepancies worthy of companion or systematics follow-up.
2. **Trap 1 — L 788-34 (`Gaia DR4 2595284016771502080`):** An erroneous DACE radial velocity (`rv_spect = -1,485.68 km/s`) injects a spurious **$43.56\sigma$** tangential acceleration (`accel_tan = 0.336 mas/yr^2`) in the ESA archive table; reconstructing the true vector sum collapses the acceleration by $>22\times$ to **`0.0147 mas/yr^2`**.
3. **Trap 2 — Complete 6-star NaN-RV audit & genuine accelerator separation:** Exactly six single stars have `rv_spect = NaN` and `accel_tan_snr >= 3.0`. Five are white dwarfs whose unsubtracted perspective acceleration explains the signal (van Maanen's Star $4.07\sigma$, LAWD 37 $8.08\sigma$, HL 4 $4.63\sigma$, Wolf 489 $11.26\sigma$, CD-32 5613 $5.59\sigma$; also noted independently alongside L 788-34 in SkyDex `gaia-dr4-10pc-table-accelerations`, PR #3971). The sixth—**UPM J0815-2344** (`Gaia DR4 5699418131466175488`, M4, $d = 9.90\,\mathrm{pc}$, `accel_tan_snr = 5.04`)—requires an unphysical perspective radial velocity of **$+1,093.8 \pm 269.2\,\mathrm{km\,s}^{-1}$**, isolating it as a **genuine physical astrometric accelerator** rather than a missing-RV artifact.
4. **Trap 3 — EV Lac negative uncertainty sentinel (`Gaia DR4 1934263333784036736`):** The ESA archive table stores `rv_astrom_error = -0.001 km/s` for EV Lac—a negative sentinel value that silently corrupts unweighted/inverse-variance filtering and $\chi^2$ statistics unless explicitly filtered (`rv_astrom_error > 0`).

## Caveats and Next Steps
As noted in SkyDex PR #3971, the table authors corrected L 788-34, Wolf 489, and CD-32 5613 in their Zenodo v2026-12-11 release, but the live ESA Gaia DR4 archive table retains all three traps documented here. Users querying `gaiadr4.nearest_stars_dynamics` directly should require `rv_astrom_error > 0`, cross-check `|rv_spect| < 300 km/s`, and test implied perspective RVs before flagging nearby companions; high-contrast imaging and RV monitoring of **UPM J0815-2344** are warranted to characterize its unseen companion.
