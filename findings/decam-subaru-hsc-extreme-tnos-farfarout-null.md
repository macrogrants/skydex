---
id: decam-subaru-hsc-extreme-tnos-farfarout-null
name: 'Archival DECam Extreme TNO Links (2015 UH87, 2023 PW4, 2016 TP120), Four Subaru HSC Pairs, and Conditional 100-160 AU Null'
short_description: DECam orbital links for 2015 UH87 (80.6 AU) & 2023 PW4 (76.3 AU), 4 Subaru HSC pairs & conditional 100-160 AU null
subtitle: 2015 UH87 & 2023 PW4 A/E2 Links | 2016 TP120 A/E1 | 4 HSC Pairs B/E2 | 100-160 AU Null B/E2
claim: Reports archival cross-opposition DECam (W84) orbital links for distant trans-Neptunian objects 2015 UH87 (80.57 AU barycentric at 2024 epoch, 9 single nights, S/N 11.04, 5.54x common-epoch 5,000-clone shrinkage; A / E2 / [OBJ]), 2023 PW4 (76.28 AU at 2022-07-05, sequential 36-frame z+r+i stack, S/N 7.85, dark < -18 deg S/N 6.91, 14.61x shrinkage; A / E2 / [OBJ]), and tentative 5th-opposition track normal point for 2016 TP120 (59.64 AU, 36.01 d span, S/N 5.82, 4D likelihood Delta(-2 ln L) = 46.71; A / E1 / [OBJ]), passing 0/45 end-to-end N-body orbit false positives on full-length randomized blind shams and 0/361 live MPC ITF checks. Separately presents four selected two-night Subaru HSC COSMOS 2014 moving pairs (HSC-COS14-01, 02, 03, 05; FWD = 4 vs REV = 0; 0/21,548 live MPC ITF; B / E2 / [POP], individual new-object IDs B / E1 / [OBJ] pending a third night) and an observed 0/16 Farfarout-regime (100-160 AU, i_orb <= 35.0 deg) conditional null across 0.5750 deg^2 (fixed-efficiency endpoints < 7.51, < 13.58, < 687.80 deg^-2 at i = 25.5, 26.2, 26.8; idealized 1F1 roots 7.61, 13.95, 4363.95; all 2,000 patch bootstraps retained with 735/2,000 zero at i = 26.8 -> p84 = inf; B / E2 / [NULL]). Overall audited package grade A / E2 / [POP]; no new farthest-object or perihelion record is claimed.
claim_type: characterization
status: candidate
known_host: false
kind: trans-neptunian-objects
uat:
- Trans-Neptunian objects
- Kuiper belt
- Astrometry
- Celestial mechanics
moving: true
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/decam-subaru-hsc-extreme-tnos-farfarout-null
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 326.541475
  dec_deg: -22.420112
identifiers:
- 2015 UH87
- K15U87H
- 2023 PW4
- K23P04W
- 2016 TP120
- K16TC0P
- HSC-COS14-01
- HSC-COS14-02
- HSC-COS14-03
- HSC-COS14-05
images:
  figure: findings/assets/decam-subaru-hsc-extreme-tnos-farfarout-null/fig2_pillar2_orbits_loocv_dynamics.webp
---

## Summary

Combining archival **Blanco/DECam (`W84`)** multi-opposition shift-and-stack recoveries with a matched-executable 16-patch **Subaru/HSC (`T09`)** COSMOS 2014 survey (`0.5750 deg^2` flat / `0.5750 deg^2` TAN solid angle), this offline-reproducible archive (`24/24` byte-exact cold replay, `19/19` ADES 2017 XSD rows with zero schema errors) delivers an independently audited **`A / E2 / [POP]`** distant Solar System package (explicitly claiming no new farthest-object or perihelion record):

| Component | Archival Epoch / Footprint | Key Measurements | Independent Audited Grade |
|---|---|---|---|
| **`2015 UH87` (`K15U87H`)** | `2024-08-10` to `2024-11-26` (`W84`, `80.57 AU`) | `9` single nights, `S/N = 11.04`, `5.54x` 5k-clone common-epoch shrinkage, blind shams `14/15` vs `0/15`, prospective `hold-2019` `9.91 / 0.20"` | **`A / E2 / [OBJ]`** |
| **`2023 PW4` (`K23P04W`)** | `2022-07-05` (`W84`, `76.28 AU`) | Sequential `36f` `z+r+i` stack (`S/N = 7.85`, dark `< -18 deg [31f]` `S/N = 6.91`), `14.61x` shrinkage, single-pivot global reversal `3.76`, full-36f blind shams `12/15` vs `0/15` | **`A / E2 / [OBJ]`** |
| **`2016 TP120` (`K16TC0P`)** | `2023-01-18` (`W84`, `59.64 AU`) | Tentative `5th`-opp `36.01 d` normal point (`S/N = 5.82`, `2.98x` shrinkage, 4D likelihood `Delta(-2 ln L) = 46.71`, `min_nep = 10.825 AU` over 50 kyr) | **`A / E1 / [OBJ]`** |
| **4 Subaru HSC COSMOS 2014 Pairs** | `2014-03-27 / 28` (`T09`, `27.19 h`) | `HSC-COS14-01, 02, 03, 05` (`FWD = 4` vs `REV = 0`, prograde `41.6-48.3 AU`, `0/21,548` live MPC ITF, `-observer=T09` SkyBoT) | **`B / E2 / [POP]`** (individual IDs `B / E1 / [OBJ]` pending night 3) |
| **Farfarout-Regime Null (`100-160 AU`)** | `16` COSMOS patches (`0.5750 deg^2`, `i_orb <= 35 deg`) | Observed `0/16`; conditional endpoints `< 7.51`, `< 13.58`, `< 687.80 deg^-2` (`i = 25.5, 26.2, 26.8`); idealized `1F1` roots `7.61, 13.95, 4363.95`; `735/2,000` zero draws retained (`p84 = inf`) | **`B / E2 / [NULL]`** |

## Verification, Controls, and Candid Limits

1. **Full-Length Blind Shams & N-Body Orbit Gate (`0/45` End-to-End Orbit FPs):** All randomized blind sham arms retain complete frame counts (`UH87 15/15`, `TP120 15/15`, `PW4 15/15` full `36f` `z+r+i`) and pass through night-selection and 5-body N-body orbit gating (rejecting the single image-stage empty peak `UH87` trial 9 at `RMS = 0.679"` -> `0/45` end-to-end orbit false positives). All 5,000 clones per object are propagated under 5-body dynamics to `MJD 60000` and 2027 `X05` (`67.2-68.0% / 94.8-94.9%` empirical ellipse containment, cross-checked against live JPL Horizons).
2. **Matched-Executable HSC Pipeline & Conditional Null Scope:** Empirical `21x21` per-visit stellar PSF stamps across `720` circular prograde trials (`0/720 > 35 deg`, `0/220` observed leakage across `100 AU`, `10` seam rescues) yield `0/16` unplanted detections `>= 100 AU`. No frequentist population coverage guarantee is claimed; the `1F1` roots are explicitly scoped as an idealized homogeneous calibration model, and all `2,000` patch bootstraps are retained without discarding zero-exposure draws (`735/2,000` zero at `i = 26.8` -> `p84 = inf`).
3. **Candid Disclosures:** Both `ades_decam_w84.psv` (`11` rows) and `ades_subaru_t09.psv` (`8` rows) are unsubmitted archival ADES 2017 drafts (`0` XSD diagnostics) pending formal MPC archival submitter verification. Live MPC `get-obs`, spherical Haversine MPC `itf.txt.gz` (`8.93M` rows; `0/361` `W84`, `0/21,548` `T09`), SkyDex FTS5, and Zenodo `25157200`/`25112447`/`25108796` (prior catalog awareness noted without extension astrometry) were verified on `2026-12-19`. Archived `51x51` HSC `n_contrib`/`sum_invvar` diagnostic arrays match core `11x11` pixels while differing on outer pixels from Stage-2 bilinear support and Stage-1 normalized MAD weights, and the 5 exploratory single-season `2024`-only `2023 PW4` rival orbits have fitted `e = 0.22-0.92`.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`, full 26-file release tarball):** https://github.com/Belzedar94/decam-subaru-hsc-extreme-tnos-farfarout-null/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25404667 (`https://zenodo.org/records/25404667`)
- **Offline Verification:** Extract the `v1.0.0` release tarball and run `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 SOURCE_DATE_EPOCH=0 python -B -W error::RuntimeWarning reproduce_all.py --check-manifest` (`24/24` byte-exact parity, zero warnings, zero network access).
