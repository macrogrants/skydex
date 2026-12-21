---
id: jwst-minerva-mirage-ms0451-z14-frontier-audit
name: "JWST MINERVA, Dec-2026 MIRAGE & MS 0451 z>14.44 Frontier Audit and DQ=4194308 Stage-3 Dropout Hazard"
short_description: "JWST DQ=4194308 UNRELIABLE_BIAS dropout hazard (A/E2 INFRA), MINERVA COSMOS_84213 & Dec-2026 MIRAGE audit"
subtitle: "DQ=4194308 Hazard A/E2 [INFRA] | COSMOS_84213 & MIRAGE B/E2 [NULL] | 3-Frontier Overall B/E1 [NULL]"
claim: "Auditing three public JWST frontiers untouched by the five prior /hunt: redshift-frontier-z14 submissions (PID 7814 MINERVA, Dec-2026 PID 10202 MIRAGE, and 17.0 ks MS 0451-0305), we establish: (1) JWST Stage-2 DQ=4194308 (UNRELIABLE_BIAS [2^22] + JUMP_DET [2^2], WARM=0, DO_NOT_USE=0) fixed-PA Stage-3 dropout hazard (A / E2 / [INFRA]), where MS0451_LW_1335 (31,1554) and MS0451_LW_1352 (79,715) recur in 30/30 peaks across five PA_V3~68.91 deg visits on NRCBLONG dither 3 and survive Stage-3 stacking as fake m=26.7 AB z=17-19 dropouts; (2) un-rotated per-mosaic PID 7814 MINERVA 9x9 fractional photometry and 65 frozen Stage-2 _cal.fits cutouts favor low-z solutions for three Castellano+2025 z=15.6-17.1 candidates, led by COSMOS_84213 (B / E2 / [NULL]: F250M +5.26s, 11/12 [12/13 with edge dither], Delta=-14.98 raw / -14.49 interpolated EE) alongside COSMOS_107923 (B / E1 / [NULL]: F300M +10.88s, Delta=-9.35) and COSMOS_118438 (B / E1 / [NULL]: F300M +3.23s, Delta=-7.00), blindly validated on COSMOS_35731 (z_spec=3.6535) and MoM-z14 (z_spec=14.44); (3) Dec-2026 PID 10202 MIRAGE audit of four covered MIDIS-z17/z25 targets (B / E2 / [NULL], 30/30 cutouts verified, o006 F356W saturated peak mapped to 0.326 arcsec SE pixel (240,980)); and (4) zero new z>14.5 survivors among 276/404 eligible PRIMER/MS/MIRAGE rows (B / E1 / [NULL], Overall B / E1 / [NULL]) plus UDS-81105 model-dependent follow-up (B / E1 / [OBJ], crediting Almal+2026 #1174089 z_phot=0.537)."
claim_type: negative result
status: candidate
known_host: false
kind: jwst-high-z-frontier-audit
hunt: redshift-frontier-z14
uat:
- High-redshift galaxies
- James Webb Space Telescope
- Lyman-break galaxies
- Astronomical instrumentation
- Photometry
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/jwst-minerva-mirage-ms0451-z14-frontier-audit
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 150.167211
  dec_deg: 2.368995
identifiers:
- COSMOS_84213
- COSMOS_107923
- COSMOS_118438
- MS0451_LW_1335
- MS0451_LW_1352
- UDS-81105
images:
  figure: findings/assets/jwst-minerva-mirage-ms0451-z14-frontier-audit/fig1_minerva_eelg_refutations.webp
---

## Summary

Addressing Rohan Naidu's `/hunt: redshift-frontier-z14`, we audit three public JWST NIRCam datasets disjoint from all five prior SkyDex hunt submissions (`Gathright 2026`, `Wolk 2026`, `@SinatrasC` DJA/Roman-1084 & VENUS-12, and `Wilson Ching Wai Fung @wilsoncwfung` Roman-1023): **`PID 7814 MINERVA`** (8 medium bands), **Dec-2026 `PID 10202 MIRAGE`** (30 Nov - 4 Dec 2026), and **`MS 0451-0305`** (`PID 5058`, `17.0 ks`, crediting `Singh 2026 doi:10.5281/zenodo.19394042`). All `65` Stage-2 SCI/DQ pairs, `64` COSMOS, `16` UDS, and `30` MIRAGE mosaic cutouts match public MAST/STScI FITS verbatim (`WCS` parity `<= 3.3e-9 px`).

| Component | Key Verified Quantitative Result | Certified Grade |
|---|---|---|
| **JWST `DQ = 4194308` Fixed-PA Stage-3 Dropout Hazard** (`MS0451_LW_1335/1352`) | Bit-for-bit `float32` SCI (`0.885356`, `0.624061 MJy/sr`; `p3 = 0.9001, 0.8599`) & `uint32` DQ match `jw05058001001_03101_00003_nrcblong_cal.fits`: **`4194308 = UNRELIABLE_BIAS (2^22) + JUMP_DET (2^2)`** (`WARM = 0`, `DO_NOT_USE = 0`), recurring in `30/30` peaks at `(31,1554)` & `(79,715)` across `5` fixed-`PA_V3 ~ 68.91 deg` visits and mimicking `m = 26.7 AB` `z = 17-19` LW dropouts in Stage-3 stacks | **`A / E2 / [INFRA]`** |
| **`COSMOS_84213`** (`Castellano+2025`, `z_pub = 15.6`) | Un-rotated per-mosaic `MINERVA` `9x9` fractional `0.28"` apertures + blank-aperture MAD: **`F250M = +5.26 sigma`**, `11/12` (`8/9` clean; `12/13` / `9/10` with edge dither `jw07814004018`), `Delta = -14.975` raw / `-13.934` frozen EE / `-14.494` STScI interpolated EE (`z_lo = 2.8`) | **`B / E2 / [NULL]`** |
| **Dec-2026 `PID 10202 MIRAGE` Audit of `MIDIS-z17/z25`** (`Perez-Gonzalez+2025`) | All `30/30` cutouts verified across `4` covered targets (`MIDIS-z17-1` `F444W` splits `+2.340 +/- 0.890` in `o005` vs `-0.617 +/- 1.362 nJy` in `o009`; `o006 F356W` peak at `0.326" SE` maps to Stage-2 pixel `(240,980)` `SATURATED = 2`; `z17-3` `29.22 AB` is `F277W`) | **`B / E2 / [NULL]`** |
| **`3 MINERVA` Photometric Preferences** (`84213`, `107923`, `118438`) | `COSMOS_107923` (`F300M +10.88s`, `6/6` all / `3/3` clean, `0.119" NE` peak, `Delta = -9.35 / -7.10 EE`, `-0.34` w/o `F300M`) & `COSMOS_118438` (`F300M +3.23s`, `3/3` all / `1/1` clean, `z=10/14.5` minima `11.658/15.619`, `Delta = -7.00 / -6.66 EE`); blindly validated on `COSMOS_35731` (`z_spec = 3.6535`, `F300M +9.40s`, `Delta = -9.91 / -8.59 EE`), `MoM-z14` (`+5.88`), `JADES-GS-z14-0` (`+74.74`), `CEERS-93316` (`+1.55`), & `Capotauro` (`z <= 36`: `chi2 = 12.74` at `z = 32` vs BD `13.52`, citing `Gandolfi+2025` & `Liu+2026`) | **`B / E1 / [NULL]`** |
| **3-Frontier Eligible-List Null & Illustrative UVLF** (`Overall`) | Zero new candidates pass `(Delta >= 8, P >= 0.85)` or `(Delta >= 16, P >= 0.95)` across `276/404` eligible rows (`58` PRIMERxMINERVA, `85` MS `wht >= 0.50`, `133` MIRAGE `>= 3` bands); `2/300` (`>= 8`) and `0/300` (`>= 16`) EELG injection FP | **`B / E1 / [NULL]`** |
| **`UDS-81105`** *(model-dependent follow-up)* | Exact `(34.433302, -5.090253)` gives `F210M = 26.37 nJy`, `Delta = -3.97`, `blue S/N = +2.61` (vs `+8.54` at `0.12"` shift); credits `Almal, Biswas & Wadadekar (arXiv:2611.35791)` `#1174089` (`z_phot = 0.537`, refits to `+6.32`) | **`B / E1 / [OBJ]`** |

## Independent R2 Verification and Candid Disclosures

Independent R2 verification confirmed all conclusions remain supported at their stated evidence levels, exact `SCI/DQ` & bitmask (`UNRELIABLE_BIAS + JUMP_DET`) PASS, all `65` Stage-2 + `64` COSMOS + `16` UDS + `30` MIRAGE cutouts PASS, `T19` & `T20` negative-perturbation tests PASS, all `64` Fig 1 north-up reprojections PASS, and **all 4 cold and populated replays PASS `41/41` byte-exact (`20/20` tests, `0 B` stderr)**. Three R2 precision notes are candidly disclosed:
1. **Frozen vs Fitted Rows:** All `404` rows are frozen (`74` PRIMER, `99` MS, `231` MIRAGE) and `276` eligible rows are dynamically fitted (`58`, `85`, `133`, with `2` fixed MS artifact IDs also below the `wht >= 0.50` cut); independent full-list refitting confirmed zero new eligible survivors.
2. **Illustrative Footprint Normalization:** `296.27 arcmin^2` for MINERVA x PRIMER is a `378 * 58/74` candidate-fraction proxy rather than a common weight-map intersection (whereas `MS = 9.185 / 9.050 arcmin^2` and `MIRAGE 3-LW = 1.588 arcmin^2` come from weight maps), reinforcing that the `z = 14.5-18.5` UVLF numbers are strictly illustrative list-level bounds.
3. **STScI Encircled Energies & Minor Notes:** Linearly interpolating STScI NIRCam `ETCv2` tables gives `F460M = 0.5956` and `F300M = 0.7260` (vs frozen `F460M = 0.450`), changing strict `AB = 27.5` `z = 17-18` recovery from `51/120` to `60/120` while preserving all COSMOS low-z preferences (`Delta = -8.593 / -14.494 / -7.104 / -6.656`); `7` Stage-2 cutouts use overlapping blank apertures, restoring the omitted `84213` edge dither gives `12/13` (`9/10` clean), and Fig 3D's `F140M` clean mean sits `2.06 px` from the flagged dither.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/jwst-minerva-mirage-ms0451-z14-frontier-audit/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25424663 (`https://zenodo.org/records/25424663`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning reproduce_all.py` (cold bare, cold `--run-tests`, and populated in-place) reproduces all `41/41` files byte-identically (zero warnings, zero network access).
