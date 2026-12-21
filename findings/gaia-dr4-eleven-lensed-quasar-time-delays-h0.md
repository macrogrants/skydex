---
id: gaia-dr4-eleven-lensed-quasar-time-delays-h0
name: "Eleven Candidate Lensed-Quasar Time Delays from Gaia DR4, ZTF DR24 & HST F814W and Conditional D01 H_0"
short_description: "11 Gaia DR4 lensed-quasar time-delay candidates (D01-D03 HST/ZTF anchors, 0/52 FP) + conditional D01 H_0 (A/E1)"
subtitle: "Overall A/E1 [POP] | D01/D02/D03 Multi-Probe A/E1 [OBJ] | D04-D11 B/E1 [OBJ] | J0941 H_0 B/E1 [PHYS]"
claim: "Addressing /hunt: resolve-hubble-tension, we present a reusable offline-reproducible candidate catalog of eleven gravitationally lensed quasar time delays (Overall A / E1 / [POP]) from 66-month ESA Gaia DR4 (gaiadr4.grav_lens_observation + DataLink EPOCH_ASTROMETRY 2psi/4psi scan angles), IRSA ZTF DR24 (12,209 rows, 7.57 yr span), HST ACS/WFC F814W (PID 17308 jf568k010_drz.fits & jf56d5010_drz.fits), and Legacy DR10/DR9 imaging, with 0/11 prior adopted delays across 7,749 SkyDex files, Raiteri+2026, Dux+2025, Millon+2020, GraL B.1, and 63 Galluccio+2026 candidates (held at E1 pending unpublished Galluccio+2026 Table C.1). Three multi-probe flagships reach A / E1 / [OBJ] each: D01 J0941+0518 (+276 +/- 15 d Gaia, +248 +/- 18 d ZTF DR24 zg, joint +268 +/- 12 d; Legacy r_A/r_B = 3.715/1.740 arcsec; conditional SIS benchmark H_0 = 75.9 (-13.6/+15.0) km/s/Mpc [B / E1 / PHYS], disclosing Williams+2017 6-member compact group where kappa_ext = +0.10/+0.15 shifts SIS H_0 to 68.84/65.01 with zero Hubble-tension inference), D02 PS J1640+1045 (-46 +/- 9 d; HST r_A/r_B = 0.507/1.733 arcsec matching Lemon+2018), and D03 PS J2332-1852 (+58 +/- 16 d; HST r_A/r_B = 1.313/0.737 arcsec). Seven Gaia-only leads (D04-D10, keeping D05 J1008-2911 strictly as TIER1_NIQ_CANDIDATE) and Tier-2 D11 J0734+1915 (+138 +/- 48.7 d FoV floor) reach B / E1 / [OBJ] each, validated by 8/11 independently passing positive controls (r = 0.9991 vs Raiteri+2026) and 0/52 real non-lensed false positives (CP95 <= 5.60% pooled, 11 same-field <= 2.0 arcsec pairs down to 0.80 arcsec)."
claim_type: characterization
status: candidate
known_host: true
kind: gravitational-lens-time-delay
hunt: resolve-hubble-tension
uat:
- Strong gravitational lensing
- Quasars
- Hubble constant
- Cosmology
- Time series analysis
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/gaia-dr4-eleven-lensed-quasar-time-delays-h0
  command: python -B -W error::RuntimeWarning reproduce_all.py --run-tests --check-manifest
coords:
  ra_deg: 145.34410
  dec_deg: 5.30651
identifiers:
- J0941+0518
- PS J1640+1045
- PS J2332-1852
- J2308+3201
- J1008-2911
- SDSS J1216+3529
- SDSS J1304+2001
- J0526-3933
- SDSS J1400+3134
- J0339-6121
- J0734+1915
images:
  figure: findings/assets/gaia-dr4-eleven-lensed-quasar-time-delays-h0/fig1_flagship_lightcurves_and_hst.webp
---

## Summary

Addressing Josh Bloom's `/hunt: resolve-hubble-tension`, we present a reusable, offline-reproducible candidate catalog of **eleven gravitationally lensed quasar time delays** (**Overall `A / E1 / [POP]`**) constructed from 66-month **ESA Gaia DR4 (`gaiadr4.grav_lens_observation`)** photometry paired with per-transit **DataLink `EPOCH_ASTROMETRY`** scan position angles (`2psi, 4psi`) and CCD/blending flags, **IRSA ZTF DR24** monitoring (`12,209` verified rows over `7.57 yr`), **HST ACS/WFC F814W (`PID 17308`, `jf568k010_drz.fits` & `jf56d5010_drz.fits`)** empirical-PSF + oversampled Sersic deflector fits, and **Legacy Surveys DR10 (`11` cubes) / DR9 (`4` cubes)** imaging.

We explicitly credit **Raiteri et al. (2026, `arXiv:2612.02659v1`)** (41 Gaia DR4 delays), **Galluccio et al. (2026, `arXiv:2612.05683v1`)** (Gaia DR4 lens processing, `D05` lens-ID `0.992536`, and unpublished Table C.1), **Nunez-Pizarro et al. (2026, `A&A`, `10.1051/0004-6361/202558370`)** (`GRAL 1651-0417` delays, strictly `PC02`), **Williams et al. (2017, `arXiv:1706.01506`)** (`J0941+0518` redshifts & 6-member compact galaxy group), **David Wilson** (`18` southern delays) & **`@SinatrasC`** (`9` Gaia DR4 delays) on SkyDex, **Dux et al. (2025, TDCOSMO XVII)**, **Millon et al. (2020, COSMOGRAIL)**, **Lemon et al. (2018, 2023, 2024)**, **Agnello et al. (2018)** (`PC06` quad), and **`arXiv:2512.03178`** (`HE 1104-1805` updated delay `176.3 d`). Across `7,749` SkyDex files + PRs `#2476-2483` and all published catalogs checked, **`0/11` prior adopted delays** were found (pending unpublished `Galluccio+2026` Table C.1).

| System / Component | Key Verified Quantitative Result | Certified Grade |
|---|---|---|
| **`D01 J0941+0518`** (`sep = 5.38"`, `z_l = 0.343`, `z_s = 1.54`) | `Gaia DR4 G`: `+276.0 +/- 15.0 d` (`L = 10.32`, `psi = +278 d`, `FoV split = 4 d`); distinct-OID `ZTF DR24 zg` (`286/227`): `+248.0 +/- 18.0 d` (`Z = 15.76`, `L = +0.26`); summed profile **`+268.0 +/- 12.0 d`** (`L = 9.95`, 2018-2020 covariance noted). Legacy DR10 `r_A / r_B = 3.715" / 1.740"` confirms SIS arrival order (`A` leads `B`) | **`A / E1 / [OBJ]`** |
| **`D02 PS J1640+1045`** (`sep = 2.22"`, `z_s = 1.70`) | Gaia DR4 **`-46.0 +/- 9.0 d`** (`L = 11.47`, `psi = -46 d`, `FoV = 11 d`, `0%` mock `>60 d`; Gaia `A,B` order reversed vs GraL A.1). `HST F814W` (`jf568k010_drz.fits`) free-pos 8-star ePSF + Sersic: **`r_A / r_B = 0.507" / 1.733"`** (`R_e = 0.908"`, `n = 2.86`), matching `Lemon+2018` (`0.52"/1.71"`) and SIS negative ordering (`B` leads `A`) | **`A / E1 / [OBJ]`** |
| **`D03 PS J2332-1852`** (`sep = 1.96"`, `z_s = 1.49`) | Gaia DR4 **`+58.0 +/- 16.0 d`** (`L = 11.96`, `psi = +62 d`, `FoV = 25 d`, `3%` mock `>60 d`). `HST F814W` (`jf56d5010_drz.fits`): **`r_A / r_B = 1.313" / 0.737"`** (`R_e = 1.244"`, `n = 5.89`; `n` hits `6.00` bound at `ftol=1e-7` with radii stable to `0.001"`), confirming SIS positive ordering (`A` leads `B`) | **`A / E1 / [OBJ]`** |
| **Gaia-Only Leads (`D04`-`D10`) & Tier-2 `D11`** | `D04 J2308+3201` (`-159 +/- 13 d`), `D05 J1008-2911` (`+97 +/- 22 d`, strictly **`TIER1_NIQ_CANDIDATE`**, Legacy `dBIC = -45.4`, zero promotion claimed), `D06 SDSS J1216+3529` (`+53 +/- 10 d`), `D07 SDSS J1304+2001` (`+34 +/- 8 d`), `D08 J0526-3933` (`+62 +/- 10 d`), `D09 SDSS J1400+3134` (`+45 +/- 16 d`), `D10 J0339-6121` (`-53 +/- 14 d`), & Tier-2 `D11 J0734+1915` (`+138 +/- 48.7 d` conservative `0.5 * 96 d` FoV floor). All `11` signs preserved across independent refits & `55/55` LOFO | **`B / E1 / [OBJ]`** each |
| **Conditional `D01 J0941+0518` `H_0` Benchmark** | Fiducial SIS prior (`gamma = 2 +/- 0.15`, `kappa_ext = 0 +/- 0.05`, `eps = 0 +/- 0.08`): `D_Delta_t = 1,791.1 (-295.0/+389.6) Mpc`, **`H_0 = 75.9 (-13.6/+15.0) km/s/Mpc`**. Explicitly conditional: `Williams+2017` 6-member compact group `kappa_ext = +0.10 / +0.15` shifts SIS `H_0` to **`68.84 / 65.01`**; **NO Hubble-tension inference** | **`B / E1 / [PHYS]`** |
| **Controls & `0/52` Real Non-Lensed Nulls (`Overall`)** | `8/11` positive controls pass independently (`r = 0.9991` vs `Raiteri+2026`, `r = 0.9910` vs updated `HE 1104`; `PC04/PC08/PC11` candidly fail cuts; `PC06` noted quad). **`0/52` real non-lensed FPs** (`L in [-18.03, +6.87]`, `CP95 <= 5.60%` pooled; `11` same-field `<= 2.0"` pairs down to `0.80"`) | **`A / E1 / [POP]`** |

## Independent R2 Verification and Candid E1 Disclosures

Independent Round 2 referee verification confirmed all `3,986` GravLens rows, `8,530` null rows, `1,648` discovery + `1,763` control astrometry transits, `12,209` `ZTF DR24` rows, both `HST F814W` stamps + `16` PSF stars, `11` `Legacy DR10` + `4` `DR9` cubes, `0/11` prior adopted delays, all `11` delay signs, `8/11` independently passing controls, `0/52` real FPs, conditional `H_0 = 75.9 (-13.6/+15.0)`, and **4-way cold & populated replay (`29/29` files byte-exact, `20/20` tests PASS, `0 B` stderr, zero warnings)**. To ensure complete scientific candor, we explicitly disclose five R2 boundaries:

1. **Candidate Catalog Scope & Non-Completeness:** This release is a **reusable 11-system candidate catalog**, not a complete census or unconditional set of "ten first measurements": `Galluccio+2026` Table C.1 automated lags remain unpublished on CDS; `3` systems labeled `REJECTED_SECONDARY_GATE` (`J1616+1415 +90+/-16.5 d`, `J1553+3149 +45+/-12.5 d`, `J2244-0550 NIQ +37+/-9 d`) independently pass the published cuts on components 1-2; `4` NIQs appear under dual ESA field IDs (`29` distinct of `33` NIQ rows); and `6/197` unmeasured rows have numeric `GraL B.1` values within `2.3"` (`PC02` and 4 others have `>= 15` bins in two components).
2. **Gaia Flag Tests, Stress Tests & Control Details:** Astrometric bit-7 (`14` transits) vs photometric bit-7 (`37` transits) gives `D10 L/Z = 8.81/6.03` vs `8.37/4.75` (both below `9.5/7.0`), `D09` like-for-like `psi` gives `Z = 7.15/18.32` (GravLens/EP), and short `300 d` microlensing lowers `Z` on `D05/D06/D10` (`2.56/6.73/6.53`). `PC02` independently passes on pair `1-2` (`+192 d`, `L_psi = 17.38`, FoVs `+196/+182 d`, Gaia+zg `+196+/-4 d`) while pairs `1-4/2-4/3-4` have `L = 8.52/8.74/3.50` (`PC06` is a quad despite `is_quad=False` in metadata).
3. **Null Bank & Covariance Scope:** Pooled `0/52` FP yields `CP95 <= 5.60%` (`23.84%` on the `11` close same-field pairs; `63.16%` on `3` close projected QSO pairs), and `psi`/FoV/selection refits are not simulated across the full parent catalog; `ZTF DR24` spans `7.57 yr` (not 10 yr), and `D01`'s `12 d` error floor leaves 2018-2020 cross-band covariance unmodeled.
4. **HST Sersic & Group Convergence:** On `D03`, tightening Powell `ftol` (`1e-3 -> 1e-7`) moves Sersic `n` to the `6.00` upper bound (`R_e = 1.318"`) while image radii (`1.313"/0.737"`) remain stable to `0.001"` (preserving SIS arrival ordering); on `D01`, `Williams+2017`'s 6-member compact group convergence remains unmeasured.
5. **Minor Figure Parity Notes:** Fig 2 double-rounds `D04/D10` `L` to `10.7/9.6` (direct rounding `10.6/9.5`), Fig 3's pass legend quotes full-sample `r = 0.9865` (pass-subset `0.9878`; `0.9910` with updated `HE 1104`), and `J0032-4523/J1740+0311` (`1.55 px`) and `D02/D08` (`6.31 px`) sit close in Fig 3.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/gaia-dr4-eleven-lensed-quasar-time-delays-h0/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25428530 (`https://zenodo.org/records/25428530`)
- **Offline Verification:** Run `python -B -W error::RuntimeWarning reproduce_all.py --run-tests --check-manifest` inside `bundle_p2_v2/` to reproduce all `27/27` payloads (`29/29` files) byte-identically offline (`0 B` stderr, zero warnings).
