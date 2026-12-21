---
id: gaia-dr4-lower-mass-gap-bh-candidate-and-eclipsing-triple
name: "Gaia DR4 Lower-Mass-Gap Black Hole Candidate (5388401961667825408) and Candidate Eclipsing Triple (TIC 160096697)"
short_description: "Gaia DR4 long-period lower-mass-gap BH candidate (2.9-3.6 Msun, S/E1) & candidate 0.915 d + 4855 d eclipsing triple"
subtitle: "P1 5388401961667825408: S/E1 BH | P2 TIC 160096697: A/E2 Eclipses & A/E1 Triple | P3 TYC 7200-1528-1: A/E1"
claim: "From 66 months of individual-epoch ESA Gaia DR4 astrometry and single-transit radial velocities for three long-period binaries with prior non-orbital NSS trend entries (TrendSB1 on all three; DR4 JerkColour and DR3 Acceleration7 on P3) but zero orbital solutions across the 27 Gaia orbital/variability tables, GAMS DR4, 101 arXiv papers, and SkyDex checked, we report two complementary results and an open contrast target (Overall A / E2 / [POP] orbital curvature across the three selected systems). First, Gaia DR4 5388401961667825408 (TIC 147346546, d = 2459 pc; S / E1 / [OBJ] single lower-mass-gap BH hypothesis, A / E2 / [OBJ] joint orbital curvature, A / E1 / [OBJ] physical dark dominance across allowed periods) is a giant in a P = 3912 (+657/-453) d eccentric orbit (e = 0.520, i = 71.0 deg, R_free = 0.992, dTOT = +73.7 vs 9p+cubic) around a faint companion with conditional total dynamical mass 2.91 (+0.53/-0.39) Msun (ap_xp M1 = 1.444 Msun, 5th pct 2.312 Msun, 14.82% <= 2.5 Msun) to 3.61 (+0.57/-0.43) Msun (ap_rvs M1 = 2.454 Msun, 93.86% > 3.0 Msun); MIST v1.2 17-band photometry and mass-coupled K1(M1, M2) tests disfavor single MS and ZAMS MS+MS pairs while keeping an inner remnant + faint dwarf / double-remnant pair open. Second, on Gaia DR4 1727364859232375296 (TIC 160096697, d = 506 pc; removed from compact-remnant contention; A / E2 / [OBJ] measurements, A / E1 / [OBJ] candidate hierarchical triple), 15 TESS QLP sectors (58,921 cadences), reproducible 8-sector TESSCut per-eclipse difference images (offset r = 0.09 arcsec, uncertainty ~0.4 arcsec), and verbatim Gaia DR4 G epoch photometry (6/8 in-eclipse epochs among faintest 8 of 86, 0/8 in May 2015) uncover previously unlisted (VSX/SB9/Prsa+22/Villanova) alternating 0.914626 d eclipses (5685/6068 ppm) whose timing curvature agrees with the 4855 d outer orbit (A = 0.915 +/- 0.054, ranging 0.802-1.186 across APOGEE selections; Gaia G extrapolation favors LTT chi2 = 127.8 vs 177.2 quadratic). Third, Gaia DR4 5451926830076743424 (TYC 7200-1528-1, 284 pc; A / E1 / [OBJ]) is an open 4226 d, 1.25 Msun K+K pair vs compact-remnant follow-up target."
claim_type: discovery
status: candidate
known_host: false
kind: dormant-black-hole-candidate
uat:
- Stellar mass black holes
- Astrometric binary stars
- Eclipsing binary stars
- Trinary stars
- Radial velocity
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/gaia-dr4-lower-mass-gap-bh-candidate-and-eclipsing-triple
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 162.963154
  dec_deg: -43.025815
identifiers:
- Gaia DR4 5388401961667825408
- TIC 147346546
- Gaia DR4 1727364859232375296
- TIC 160096697
- 2M15022306+8536395
- Gaia DR4 5451926830076743424
- TYC 7200-1528-1
images:
  figure: findings/assets/gaia-dr4-lower-mass-gap-bh-candidate-and-eclipsing-triple/fig1_pillar1_bh_orbit_profile.webp
---

## Summary

Combining 66 months of verbatim ESA Gaia DR4 along-scan epoch astrometry (`EPOCH_ASTROMETRY`) and single-transit radial velocities (`EPOCH_PARAMETERS_RVS_SINGLE`) with 15-sector MAST TESS QLP light curves, reproducible per-eclipse TESSCut difference images, verbatim Gaia DR4 `EPOCH_PHOTOMETRY`, APOGEE DR17 spectra, official MIST v1.2 synthetic photometry, and JPL Horizons DE440 barycentric ephemerides, we characterize three long-period binaries that have prior non-orbital Gaia NSS trend entries (`TrendSB1` on all three; DR4 `JerkColour` and DR3 `Acceleration7` on P3) but zero published two-body orbital solutions across the 27 Gaia orbital/variability tables, GAMS DR4, 101 arXiv papers, and SkyDex checked.

| System | Gaia DR4 ID | Role | Period & Eccentricity | Conditional `M_2,tot` | Honest Grades |
|---|---|---|---|---|---|
| **P1 (`TIC 147346546`)** | `5388401961667825408` | Lower-mass-gap BH / dark-remnant candidate (`d = 2459 pc`) | `P = 3912 (+657/-453) d`, `e = 0.520`, `i = 71.0 deg`, `R_free = 0.992` | **`2.91 (+0.53/-0.39) Msun`** (`ap_xp`, `14.8% <= 2.5`) / **`3.61 (+0.57/-0.43) Msun`** (`ap_rvs`, `93.9% > 3.0`) | **`S / E1 / [OBJ]`** (BH) · **`A / E2 / [OBJ]`** (curv.) · **`A / E1 / [OBJ]`** (dark dom.) |
| **P2 (`TIC 160096697`)** | `1727364859232375296` | **Candidate hierarchical eclipsing triple** (`0.914626 d + 4855 d`, `d = 506 pc`; removed from compact-remnant list) | Inner `0.914626 d` (`5685/6068 ppm`); outer `P = 4855 (+347/-287) d`, `e = 0.466`, `i = 83.7 deg` | `1.38 +/- 0.06 Msun` (inner EB) | **`A / E2 / [OBJ]`** (eclipses/ETVs/Gaia G/orbit) · **`A / E1 / [OBJ]`** (triple arch.) |
| **P3 (`TYC 7200-1528-1`)** | `5451926830076743424` | Nearby (`284 pc`) open `K+K` pair vs compact-remnant target | `P = 4226 (+502/-363) d`, `e = 0.735`, `i = 71.5 deg`, `R_free = 1.020` | `1.25 (+0.20/-0.16) Msun` | **`A / E1 / [OBJ]`** |
| **Overall (3 Preselected IDs)** | `3` hosts | Orbital curvature + impostor-veto demonstration | `192,000` archived MCMC draws (`44k/44k/104k`), `Rhat <= 1.0071`, `27/27` strictly nested `chi2_U <= chi2_D` | DE440 barycentric ephemerides (`2027-2030`) | **`A / E2 / [POP]`** |

## Key Evidence, 2027 Observing Tests, and Candid R3 Disclosures

1. **P1 (`Gaia DR4 5388401961667825408`):** `161` AL transits (`1,424` CCDs) and `76` RVS epochs give `dTOT = +73.7` vs `9p+cubic` (`+6.8` vs `11p+quartic`; `Pro/Retro = +235.6`; `R_free = 0.992`). Both Gaia DR4 primary mass pipelines carry FLAME flag `0010` (`ap_xp = 1.444 Msun` gives `5th pct = 2.312 Msun` and `Pr(<=2.5) = 14.82%`; `ap_rvs = 2.454 Msun` gives `5th pct = 2.969 Msun` and `Pr(>3.0) = 93.86%`), and long periods `P >= 6000 d` remain an open plateau (`M2_XP = 6.04 Msun` at `6000 d`). Official MIST v1.2 17-band photometry and mass-coupled `K1(M1, M2)` orbital fits disfavor single MS and ZAMS `MS+MS` pairs (`+248.59` for `1.81+1.81 Msun`, `+27.26` for `1.47+1.47 Msun`), while an inner compact remnant (`1.85 Msun`) + faint dwarf (`0.85 Msun`) remains open (`beta_G = 0.005235`, `C_tot = 7.25`, `dChi2_M = +1.06`). High-resolution optical/NIR spectroscopy near **`2027-04-15`** (`3800 d` vs `4600 d` separated by **`29.35 km/s`**, DE440 Roemer `+334.208 s`) will decisively separate orbital periods, measure primary `log g`, and test for a secondary spectrum.
2. **P2 (`TIC 160096697` / `Gaia DR4 1727364859232375296`):** Removed from compact-remnant contention after uncovering alternating `0.914626 d` eclipses (`5685 / 6068 ppm`, odd deeper in `15/15` TESS QLP sectors; previously unlisted in VSX, SB9, Prsa+2022, and Villanova). Fixed outer-orbit LTT collapses 15-sector ETV `chi2` from `297.832` to `15.719` (`A_free = 0.915 +/- 0.054`, ranging `0.802-1.186` across 4 APOGEE selections). Reproducible 8-sector TESSCut per-eclipse difference images give offset `(dE, dN) = (-0.08 +/- 0.41", +0.04 +/- 0.45")` (`r = 0.09"`), disfavoring the `7.17"` neighbor. Verbatim Gaia DR4 `EPOCH_PHOTOMETRY` (`N = 86`) places `6/8` in-eclipse epochs among the 8 faintest observations (`-3905 ppm` vs `824 ppm` MAD, **`0/8` in May 2015**), and extrapolating TESS timing models to Gaia `G` favors LTT (`chi2 = 127.8` free LTT vs `177.2` quadratic and `197.3` linear).
3. **Independent R3 Referee Disclosures:** An independent R3 audit verified all proposed classifications at their stated evidence levels, `44/44` manifest integrity, `8/8` test suites, byte-exact cold replay, live Gaia NSS + 27-table checks, mass-coupled orbital penalties, P2 timing/TESSCut reproduction, `192,000` archived draws, and DE440 barycentric ephemerides (`+334.207693 s`), while transparently noting four caveats: (i) the P1 remnant+dwarf example uses different primary masses between spectral and orbital fits and an independent shared-distance coeval luminous refit yields `+8.15` orbital penalty (multiplicity remains open); (ii) paired luminous injections at `R = 0.97` select `15/15` vs `1/15` in the published `R = 0.35-0.65` range; (iii) P2 physical binding remains open (`E1`) against a comparably fitted blended eclipsing source; and (iv) historical Gaia UTC display labels carry `1-2 s` offsets without affecting the May 2015 check or any orbital/ephemeris calculation.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/gaia-dr4-lower-mass-gap-bh-candidate-and-eclipsing-triple/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25413809 (`https://zenodo.org/records/25413809`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning reproduce_all.py --check-manifest` reproduces all `46/46` files byte-identically (zero warnings, zero network access).
