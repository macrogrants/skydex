---
id: gdr4-desi-j1656p3458-milky-way-satellite-candidate
name: "GDR4-DESI J1656+3458: Uncataloged Very Metal-Poor Outer-Halo Milky Way Satellite Candidate in DESI DR1, Gaia DR4 & LS DR9"
short_description: "GDR4-DESI J1656+3458: Uncataloged very metal-poor outer-halo MW satellite candidate (5 DR4 RGBs, 3 DESI, 11-brick DR9)"
subtitle: "5 Gaia DR4 Co-Moving RGBs (A·E2 [OBJ]) · 3 DESI -226.6 km/s [Fe/H]~-3 (A·E2 [PHYS]) · 11-Brick DR9 TS=15.6 (B·E2) · Full Headline A·E1"
claim: "We report GDR4-DESI J1656+3458 (RA = 254.10891 deg, Dec = +34.96029 deg, Hercules), a previously uncataloged very metal-poor outer-halo Milky Way satellite candidate (no prior identification as a satellite found in accessible catalogs/literature searched through 2026-12-22 across Pace LVDB 12 tables, UNIONS 600, arXiv:2612.17300, arXiv:2612.15439, AstroLink, Wayfinding, galstreams 192 tracks, VizieR Harvard, exact 10' NED 3,206 rows, arXiv, OpenAlex, Zenodo, and live SkyDex main + 26 PRs + 10 hunt submissions; SIMBAD CDS/CfA/IDIA unreachable and logged as OPEN_PENDING_NETWORK_TIMEOUT). Three independent surveys lock onto the same 6D phase-space cell, audited across GPT-6.3 Astra (max) R1-R2: (1) Gaia DR4 66-month astrometry locks 5 isolated core RGBs (M1-M5, r <= 2.03', RUWE <= 1.004, NON_VARIABLE) onto (-0.386 +/- 0.017, -0.076 +/- 0.020) mas/yr (chi2 = 4.86/8 dof), forming the unique qualifying 5-star PM group across the entire 1-degree field (0/1,000 blind/fixed controls; A · E2 · [OBJ]); (2) raw DESI DR1 B+R+Z spectroscopy locks M1-M3 plus an independent M1 sv3-backup repeat (dv = -1.00 km/s, SV3_SCND_TARGET == 0 on 4/4 spectra) at v_sys = -226.62 +2.81/-3.01 km/s (A · E2 · [PHYS]) with very metal-poor CaT <[Fe/H]> = -2.97 +0.21/-0.20 dex (B · E2 · [PHYS]); and (3) complete 11-brick primary Legacy Surveys DR9 photometry (9,602 PSF stars) recovers an overdensity at TS(12') = 16.00, TS(8') = 15.61, 0/300 multistart controls (surviving excl. M1-M5 at TS = 11.58, 7/300; B · E2 · [OBJ]), on a bound retrograde orbit independent of M13/M92/LMC (B · E2). Full discovery headline (A · E1 · [OBJ]), structural parameters (DM ~ 19.60, D ~ 83 kpc, r_h ~ 33 pc, M_V ~ -3.23 vs -2.88 alt), and UFD vs extended cluster classification (unresolved sigma_v from N=3 RVs) remain open pending spectroscopy of M4, M5, and 6 Gaia-cleaned core SGBs. Bare Python 3.12 Cold 1T == Cold 4T 32/32 byte-exact, 65/65 tamper rejected; all R2 disclosures archived verbatim."
claim_type: new discovery
status: candidate
known_host: false
kind: dwarf-galaxy
uat:
  - "Dwarf galaxies"
  - "Milky Way dark matter halo"
  - "Galactic archaeology"
  - "Radial velocity"
  - "Proper motions"
moving: false
hunt: milky-way-satellites
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-22"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/gdr4-desi-j1656p3458-milky-way-satellite-candidate"
coords:
  ra_deg: 254.10891
  dec_deg: 34.96029
identifiers:
  - "GDR4-DESI J1656+3458"
  - "Gaia DR4 1338785771963339520"
  - "Gaia DR4 1338786420500571904"
  - "Gaia DR4 1338786214342167168"
  - "Gaia DR4 1338786179982425088"
  - "Gaia DR4 1338786179982417152"
images:
  figure: findings/assets/gdr4-desi-j1656p3458-milky-way-satellite-candidate/fig1_discovery_multipanel.webp
  crosshair: false
  scale_label: "Three-survey discovery plate for GDR4-DESI J1656+3458: verbatim LS DR9 grz cutout with M1-M5, 11-brick primary CMD (MIST v1.2, DM=19.60), Gaia DR4 5-star PM lock with inset, and radial density profiles"
  cutout_label: "Three-Survey Discovery Plate, Raw DESI DR1 B+R+Z Spectra & M92 Calibration, Matched Controls & Size-Luminosity Plane, and 6D Galactic Orbit + Follow-Up Chart"
  cutouts:
    - src: findings/assets/gdr4-desi-j1656p3458-milky-way-satellite-candidate/fig1_discovery_multipanel.webp
      label: "Verbatim 4.2' x 4.2' LS DR9 grz cutout marking M1-M5, 11-brick primary CMD overlaid on MIST v1.2 (DM=19.60), Gaia DR4 66-month PM vector-point diagram with M1-M5 zoom inset, and radial surface-density profiles"
    - src: findings/assets/gdr4-desi-j1656p3458-milky-way-satellite-candidate/fig2_desi_raw_spectra_and_benchmarks.webp
      label: "Raw DESI DR1 Z-arm Ca II Triplet (ivar==0 masked) and R-arm H-alpha spectra for M1 bright, M1 backup repeat (dv=-1.00 km/s), M2, and M3, M92 Carrera+13 calibration, 43-pair repeatability, and isolated -226.6 km/s spike"
    - src: findings/assets/gdr4-desi-j1656p3458-milky-way-satellite-candidate/fig3_matched_controls_and_posteriors.webp
      label: "1,000-aperture Gaia DR4 controls (0/1,000), 300 multistart 11-brick LS DR9 Plummer controls (TS=15.61, 0/300; excl. M1-M5 7/300), prior-sensitive sigma_v posteriors, and LVDB size-luminosity plane"
    - src: findings/assets/gdr4-desi-j1656p3458-milky-way-satellite-candidate/fig4_6d_galactic_orbit_and_followup.webp
      label: "6D retrograde Galactic orbit across MWPotential2014, Heavy MW, and 3-body MW+LMC+DF, (E, L_z) separation from M13/M92/dwarfs/LMC, and Gaia-cleaned follow-up chart (M4, M5, 6 SGBs, C1-C4)"
summary_rows:
  - label: gaia dr4 5-star lock
    value: "A · E2 · [OBJ] (unique in 1 deg)"
    dim: "5 isolated RGBs (M1-M5, r<=2.03', RUWE<=1.004) at (-0.386, -0.076) mas/yr; 0/1,000 blind/fixed controls"
  - label: desi dr1 spectroscopy
    value: "A · E2 · [PHYS] (-226.6 km/s)"
    dim: "M1-M3 + M1 backup repeat (dv=-1.00 km/s, SV3_SCND_TARGET==0); CaT <[Fe/H]>=-2.97 (B·E2 [PHYS])"
  - label: 11-brick ls dr9
    value: "B · E2 · [OBJ] (TS=15.61, 0/300)"
    dim: "9,602 primary PSF stars; survives excl. M1-M5 (TS=11.58); D~83 kpc, r_h~33 pc, M_V~-3.23 (-2.88 alt) B·E1"
  - label: full headline & followup
    value: "A · E1 · [OBJ] (M4/M5 pending)"
    dim: "Bound retrograde orbit (B·E2), independent of M13/M92; UFD vs EMP cluster open pending M4/M5 + 6 SGB spectra"
---

## Summary

We present **`GDR4-DESI J1656+3458`** (`RA = 254.10891 deg`, `Dec = +34.96029 deg`, Hercules), a previously uncataloged very metal-poor outer-halo Milky Way satellite candidate identified blindly across **DESI DR1**, **Gaia DR4**, and **Legacy Surveys DR9** (submitted to `/hunt: milky-way-satellites`). No prior identification as a satellite was found in accessible catalogs and literature searched through 22 December 2026 (`SIMBAD` CDS/CfA/IDIA mirrors remained degraded/unreachable and are logged honestly as `OPEN_PENDING_NETWORK_TIMEOUT`).

- **Permanent Zenodo Archive (`v1.0.0`, 32 sealed files + Astra R1-R2 audits):** [10.5281/zenodo.25513738](https://doi.org/10.5281/zenodo.25513738)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/gdr4-desi-j1656p3458-milky-way-satellite-candidate/releases/tag/v1.0.0](https://github.com/Belzedar94/gdr4-desi-j1656p3458-milky-way-satellite-candidate/releases/tag/v1.0.0)

## Key Audited Measurements (`GPT-6.3 Astra max` R2 Verified)

| Component | Audited Measurement | Calibrated Scale v1.0 Grade |
|---|---|---|
| **Five-Star Gaia DR4 Association** | `M1-M5` (`r <= 2.03'`, `RUWE <= 1.004`, `NON_VARIABLE`) at `(-0.386 +/- 0.017, -0.076 +/- 0.020) mas/yr`, **unique qualifying 5-star PM group across the entire 1-degree field** (`0/1,000` controls) | **`A · E2 · [OBJ]`** |
| **DESI DR1 Velocity Lock & Repeat** | `M1-M3` + independent `M1` `sv3-backup` repeat (`dv = -1.00 km/s`, `SV3_SCND_TARGET == 0` on `4/4` spectra) at `v_sys = -226.62 +2.81/-3.01 km/s` | **`A · E2 · [PHYS]`** |
| **Very Metal-Poor CaT Spectra** | Weak CaT absorption (`<[Fe/H]> = -2.97 +0.21/-0.20 dex`, Carrera+13 `0.17 dex` scatter; `M92` benchmark `-2.37` vs `-2.35`) | **`B · E2 · [PHYS]`** |
| **Fixed-Selection 11-Brick Primary DR9** | `9,602` primary PSF stars (`brick_primary == True`): `TS(12') = 16.00`, `TS(8') = 15.61`, **`0/300`** multistart controls (survives excl. `M1-M5` at `TS = 11.58`, `7/300`) | **`B · E2 · [OBJ]`** |
| **Retrograde Orbit & M13/M92 Exclusion** | Bound retrograde outer-halo orbit (`L_z > +4,000 kpc km/s`), dynamically independent of `M13` (`3.35 deg`), `M92`, `Hercules`, `Draco`, `UMi`, and `LMC` | **`B · E2 · [OBJ]`** / **`[NULL]`** |
| **Full Satellite Headline & Parameters** | `DM ~ 19.60`, `D ~ 83.2 kpc`, `r_h ~ 33.2 pc`, `M_V ~ -3.23` (`-2.88` alt); `sigma_v` unresolved from `N = 3` RVs (UFD vs extended EMP cluster open pending `M4`, `M5`, and `6` SGB spectroscopy) | **`A · E1 · [OBJ]`** / **`B · E1`** |

## Independent Verification & Transparent Round-2 Disclosures

Two independent `GPT-6.3 Astra (max)` referee rounds (`R1-R2`, archived verbatim in GitHub/Zenodo) verified `32/32` byte-exact bare Python 3.12 cold `1T`/`4T` replays (`0 B` stderr), `65/65` shipped tamper suite rejections (`rc=2`, including all 21 R1 mutations), closure of `P0-04` (11-brick primary DR9), `P1-03` (dispersion/H2), and `P1-04` (Gaia-cleaned follow-up catalog), and independent confirmation of the unique 5-star Gaia DR4 group and 3-star DESI lock.

All residual R2 disclosures from `ASTRA_AUDIT_R2.md` are recorded verbatim (preserving all `32/32` sealed hashes untouched): (1) across `400` all-sky nulls, `0/400` match the tight or relaxed PM criteria while `119/400` match or beat the original finder ranking score alone (retrospective selection sensitivity); (2) `11/14` newly constructed R2 verifier probes bypassed standalone `verify_bundle.py`, while `65/65` shipped tests fail `rc=2` and full cold replay regenerates all `32/32` files byte-exact; (3) `86/200` radius bootstrap fits hit the lower bound, the DECam-to-BASS transform differs from official DR9 equations, a more metal-poor comparison track yields `21/300` fixed and `9/100` distance-scan controls, and an alternative luminosity normalization yields `M_V = -2.88` (`0.35 mag` fainter); (4) `17` field Gaia DR4 RVS matches fail an undisclosed `2 km/s` precision threshold; (5) `SIMBAD` remains `OPEN_PENDING_NETWORK_TIMEOUT`; and (6) minor visual clipping/overlap notes are detailed in `ASTRA_AUDIT_R2.md`.
