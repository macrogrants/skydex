---
id: jwst-uranus-inner-moons-jpl-ura184-perdita-s2025u1
name: "JWST NIRCam Astrometry of Uranus's Inner Moons (2023-2026): NASA/JPL ura184 Drift, Ophelia 153-170 deg Offset, Perdita & S/2025 U1"
short_description: "JWST 2025-26 Uranus moons: JPL ura184 off 109-476 mas & Ophelia 153-170 deg, Perdita wobble & S/2025 U1 recovery"
subtitle: "Post-2024 ura184 vs ura115 (A·E2 [INFRA]) · Perdita chi2 201->5.4 (A·E2 [PHYS]) · Ophelia 153-170 deg · S/2025 U1 (B·E1 [OBJ])"
claim: "Using public 2023-2026 JWST NIRCam observations of Uranus's small inner moons (MAST PID 2739, 2768, 6379, 9482, 8975; all 2,854 per-integration 2025 centroids plus held-out 2023, 2024, and October 2026 visits) compared against planet-centered NAIF SPICE kernels ura184 (current Horizons, agreeing to <0.08 mas) and ura115 (2019), and explicitly crediting Perelman (2026-12-01, zenodo.24730281) for identifying ura184's abnormal J2 and pre-2024 errors, we fill the untested 2025-2026 JWST gap with zero P0 defects across two GPT-6.3 Astra (max) audits: (1) Excluding Perdita, ura184 misses JWST positions by medians of 109 mas (Feb 2025), 159 mas (Oct 2025), and 476 & 387 mas (two Oct 2026 visits; 390-670 mas across 5 pointing-offset variants), compared with 43, 54, 14, and 52 mas for ura115; Perdita misses ura184 by 1.15 arcsec (Oct 2025) and 1.88-1.94 arcsec (Oct 2026), and Ophelia lies -0.90 and -1.20 deg from ura115 while ura184 places it 153.16 and 169.82 deg away (A · E2 · [INFRA]). (2) Across seven 2023-2026 JWST longitudes, Perdita rejects a constant angular rate (chi2 = 201.30 / 5 dof; 22.17 / 5 dof under a 0.7 deg sensitivity test) vs chi2 = 5.40 / 3 dof with ura115's 1805-day multiyear term, which ura184 omits (0.0002 vs 4.27 deg; A · E2 · [PHYS]; conditional 3.8 +/- 0.5 deg amplitude and 56 +/- 5 deg phase offset B · E1 · [PHYS]). (3) S/2025 U1 (Uranus XXVIII, CBET 5593 / MPEC 2026-F170) is recovered on 7 Oct 2025 (247 d post-discovery) with an overlap-aware trailed-PSF score of 21.34 (18.42 in Feb 2025, <1% sensitivity to 3/5/9 samples; 54/56 Oct integrations positive) vs max matched control 11.41 and forced JPL track -3.565 at 8.139 arcsec (-178.62 deg; B · E1 · [OBJ], with Astra noting internal E2-level moving-source support). Bare Python 3.12 Cold 1T == Cold 4T 37/37 byte-exact, 36/36 tamper rejected; residual R2 notes archived verbatim."
claim_type: characterization
status: candidate
known_host: true
kind: planetary-satellite-ephemeris-and-recovery
uat:
  - "Uranian satellites"
  - "Ephemerides"
  - "Astrometry"
  - "Orbital resonances"
  - "Solar system astronomy"
moving: true
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-22"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/jwst-uranus-inner-moons-jpl-ura184-perdita-s2025u1"
coords:
  ra_deg: 58.95
  dec_deg: 20.11
  epoch_mjd: 60955.0
identifiers:
  - "Uranus-XXVIII-S-2025-U1"
  - "Perdita-Uranus-XXV"
  - "Ophelia-Uranus-VII"
  - "NAIF-SPK-ura184"
  - "NAIF-SPK-ura115"
images:
  figure: findings/assets/jwst-uranus-inner-moons-jpl-ura184-perdita-s2025u1/fig1_oct2026_stamps.webp
  crosshair: false
  scale_label: "8 October 2026 JWST NIRCam F140M cutouts showing inner Uranian moons centered on 2019 kernel ura115 (teal circles) while current JPL kernel ura184 (red squares) misses by up to 1.9 arcsec on Perdita"
  cutout_label: "Oct 2026 NIRCam Stamps, 2023-2026 Kernel Residuals, S/2025 U1 Recovery & Controls, Perdita 2023-2026 Longitude Evolution, and Raw Oct 2026 Detector Frames"
  cutouts:
    - src: findings/assets/jwst-uranus-inner-moons-jpl-ura184-perdita-s2025u1/fig1_oct2026_stamps.webp
      label: "8 October 2026 JWST NIRCam F140M stamps for Perdita, Cupid, Mab, Rosalind, Puck, and Belinda comparing ura115 (teal circles) against current JPL ura184 (red squares)"
    - src: findings/assets/jwst-uranus-inner-moons-jpl-ura184-perdita-s2025u1/fig2_kernel_errors.webp
      label: "Per-visit 2023-2026 median position errors (excluding Perdita) and October 2025 moon-by-moon residuals comparing ura184 (109-476 mas) vs ura115 (14-54 mas)"
    - src: findings/assets/jwst-uranus-inner-moons-jpl-ura184-perdita-s2025u1/fig3_s2025u1.webp
      label: "2 Feb 2025 (score 18.42) and 7 Oct 2025 (score 21.34) overlap-aware recovery of S/2025 U1 (Uranus XXVIII) vs 35 matched controls (max 11.41) and forced JPL track (-3.565 at 8.139 arcsec)"
    - src: findings/assets/jwst-uranus-inner-moons-jpl-ura184-perdita-s2025u1/fig4_perdita_longitude.webp
      label: "Perdita 2023-2026 JWST longitude evolution relative to 564.24535 deg/d directly overlaid on ura115 (1805 d term) and ura184 (linear drift to +16.3 deg)"
    - src: findings/assets/jwst-uranus-inner-moons-jpl-ura184-perdita-s2025u1/fig5_oct2026_frames.webp
      label: "Two raw unadjusted 8 October 2026 JWST NIRCam exposures showing ura115 (circles) vs ura184 (squares) across Puck, Belinda, Desdemona, Cressida, Rosalind, Mab, Juliet, Portia, Bianca, and Cupid"
summary_rows:
  - label: post-2024 ura184 drift
    value: "A · E2 · [INFRA] (109-476 mas)"
    dim: "ura184 misses JWST by 109/159/476/387 mas vs 43/54/14/52 mas for ura115; Ophelia off 153-170 deg from ura184"
  - label: perdita longitude
    value: "A · E2 · [PHYS] (chi2 201->5.4)"
    dim: "Constant rate rejected (chi2=201.3/5 dof; 22.2 at 0.7 deg); ura115 1805 d term absent in ura184; phase/amp B·E1"
  - label: s/2025 u1 recovery
    value: "B · E1 · [OBJ] (score 21.34)"
    dim: "7 Oct 2025 (247 d post-discovery): 54/56 Oct integrations +, max control 11.41, JPL track -3.565 (8.14 arcsec away)"
  - label: forensic verification
    value: "0 P0 · 37/37 byte-exact"
    dim: "Bare Python 3.12 Cold 1T==4T, 36/36 tamper, <0.08 mas vs Horizons, 2,854/2,854 rows; Astra R1-R2 archived verbatim"
---

## Summary

We present an offline-reproducible JWST NIRCam astrometric analysis (`2023-2026`, MAST `PID 2739`, `2768`, `6379`, `9482`, `8975`; `2,854` per-integration 2025 centroids plus held-out 2023, 2024, and October 2026 visits) evaluating NASA/JPL's current public Uranian inner-satellite kernel `ura184` against the 2019 release `ura115`, measuring Perdita's 2023-2026 longitude evolution, identifying a `153-170 deg` discrepancy for Ophelia in `ura184`, and reporting a 7 October 2025 recovery of `S/2025 U1` (`Uranus XXVIII`). We explicitly credit Perelman (`2026-12-01`, `doi:10.5281/zenodo.24730281`) for identifying `ura184`'s abnormal `J2` and pre-2024 errors, filling the untested `2025-2026` JWST gap quantitatively.

- **Permanent Zenodo Archive (`v1.0.0`, 37 sealed files + Astra R1-R2 audits):** [10.5281/zenodo.25512386](https://doi.org/10.5281/zenodo.25512386)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/jwst-uranus-inner-moons-jpl-ura184-perdita-s2025u1/releases/tag/v1.0.0](https://github.com/Belzedar94/jwst-uranus-inner-moons-jpl-ura184-perdita-s2025u1/releases/tag/v1.0.0)

## Key Audited Measurements (`GPT-6.3 Astra max` R2 Verified, Zero P0s)

| Claim | Audited Measurement | Calibrated Scale v1.0 Grade |
|---|---|---|
| **1. Post-2024 `ura184` vs `ura115` Drift + Ophelia** | Excluding Perdita: `ura184` medians `109` (Feb 25), `159` (Oct 25), `476` & `387 mas` (Oct 26) vs `43, 54, 14, 52 mas` for `ura115`; Perdita misses `ura184` by `1.15"` (Oct 25) and `1.88"-1.94"` (Oct 26); **Ophelia** sits `-0.90/-1.20 deg` from `ura115` vs **`-153.16/-169.82 deg` from `ura184`** | **`A · E2 · [INFRA]`** |
| **2. Perdita Nonuniform Longitude** | Constant rate `chi2 = 201.30 / 5 dof` (`22.17 / 5 dof` at `0.7 deg` sensitivity) vs `5.40 / 3 dof` with `ura115`'s `1805 d` term (absent in `ura184`: `0.0002` vs `4.27 deg`); restricted strictly to longitude evolution | **`A · E2 · [PHYS]`** |
| **2b. Conditional Amplitude & Phase** | Conditional on fixed `1805 d` period: `3.8 +/- 0.5 deg` amplitude, `56 +/- 5 deg` later than `ura115` (free period degenerate on 7 points) | **`B · E1 · [PHYS]`** |
| **3. 7 Oct 2025 Recovery of `S/2025 U1` (`Uranus XXVIII`)** | Overlap-aware score `18.42` (Feb 25) and `21.34` (Oct 25, `<1%` sampling invariance, `54/56` Oct integrations positive) vs max control `11.41` and forced JPL track `-3.565` (`8.139"` away); Astra notes internal E2-level moving-source support | **`B · E1 · [OBJ]`** |

## Independent Verification & Transparent Round-2 Disclosures

Two independent `GPT-6.3 Astra (max)` referee rounds (`R1-R2`, archived verbatim in GitHub/Zenodo) found **ZERO P0 fatal defects** and confirmed `37/37` byte-exact bare Python 3.12 cold `1T`/`4T` replays (`0 B` stderr), `36/36` shipped tamper rejections, `2,854/2,854` centroids accounted for, `< 0.08 mas` Horizons parity, independent CSPICE NAIF verification (`13,524` states to `< 0.09 m`), independent raw MAST recovery of `S/2025 U1` (`53/60` integrations positive) and Ophelia, and zero authored Unicode dashes.

All residual R2 notes from `ASTRA_AUDIT_R2.md` are documented verbatim (preserving all `37/37` sealed hashes untouched): (1) the control optimizer allowed insufficiently covered trials to default to score `0` and beat eligible negative trials (`10/35` Feb, `3/35` Oct), leaving max control scores unchanged (`1.42`, `11.41`) while changing robust scatter contrast from `34.82/25.32` to `17.65/19.44` on eligible-only controls; (2) October Ophelia shows FFT zero-border sensitivity (`30/60 -> 23/60`, score `39.58 -> 21.48` at `195.38 deg`) while preserving the `~170 deg` `ura184` offset; (3) quoted `S/2025 U1` JPL radial range (`55,308-58,147 km`) is ring-plane deprojected vs direct 3D `75052-799` separation differing by up to `1,849 km`; and (4) Figure 3's background map uses `30%` coverage vs `50%` in the orbital search (`57/361` Oct cells), plots zero-coverage control defaults, and its Feb peak sits `42.43 mas` (`1.38 px`) from the cross.
