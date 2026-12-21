---
id: jwst-lp890-9c-secular-tdv-3d-architecture
name: "LP 890-9 c: Secular Transit Duration Variation Across 17 JWST GO 7073 Visits, o058 Deblend & 3D N-Body Forecasts"
short_description: "LP 890-9 c JWST GO 7073 +19.4 s/yr (+5.3s) secular TDV, o058 double-transit deblend & 3D 2027 forecast (S/E1)"
subtitle: "Primary Observational S/E1 [PHYS] | 3D Dynamical Attribution S/E1 [PHYS] | Overall S/E1 [PHYS]"
claim: "Analyzing all 25 public JWST GO 7073 NIRSpec/PRISM visits of LP 890-9 (256,316 integrations; 26 transit events: 17 of habitable-zone super-Earth LP 890-9 c and 9 of LP 890-9 b, including 5 late Aug-Sep 2026 visits), we establish: (1) Primary Observational (S / E1 / [PHYS]): across 406 days, LP 890-9 c exhibits a secular duration increase with batman dT_14/dt = +19.443 +/- 3.653 s/yr (+5.32 sigma; LOO minZ = +4.60; 3/100,000 permutations) and LD-free trapezoid FWHM +23.429 +/- 4.087 s/yr (+5.73 sigma; 16-FWHM Spearman rho = +0.8382, p = 5.01e-05), persisting under OOT GP (+20.17 +/- 3.42), free LD (+23.91 +/- 8.12), calibration/PA/flux/Gaia-sinusoid controls, 0.70-5.00 um multi-band fits (clipped paired BLU-RED -0.81 +/- 7.81 s/yr), and contiguous >45 min OOT block nulls (0/50 trapezoid, 0/20 batman). Simultaneous deblending of jw07073-o058 (2026-08-18) recovers t_b - t_c = +16.5852 +/- 0.0813 min (38.996 min overlap) and a null white overlap mean (+7.49 +/- 31.31 ppm), extending LP 890-9 b's JWST baseline 8.5x (TDV_b = +9.27 +/- 5.64 s/yr). (2) 3D Dynamical Attribution & Falsifiable 2027-2028 Forecast (S / E1 / [PHYS]): 3D symplectic N-body models (WHFast, Yoshida-4, REBOUND IAS15) demonstrate strong tilt degeneracy where bounded low-tilt -1.5 deg M5 (IAS15 chi2 = 44.85, min b_d = 1.207) and bounded 18.96 deg (IAS15 chi2 = 43.69, min b_d = 6.27) outperform M2/M3/M4 (51.19/48.66/55.69), while all four models predict T_14 > 60.4 min at E100 (2027-12-13) with distinct Horizons observer-vector UTC trajectories (next b+c double transit 2027-10-24 05:05:31.913 UTC JWST at 127.2 deg IN FOR). Held honestly at E1 due to 36-planet sweep selection (no holdout), viable stellar activity (-44.0 +/- 18.6 ppm/yr depth drift, o056 +291 ppm feature), and tilt degeneracy."
claim_type: characterization
status: candidate
known_host: true
kind: exoplanet
uat:
- Exoplanets
- Transit timing variation method
- Exoplanet dynamics
- James Webb Space Telescope
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/jwst-lp890-9c-secular-tdv-3d-architecture
  command: python -B -W error::RuntimeWarning reproduce_all.py --rebuild --check-manifest --run-tests
coords:
  ra_deg: 64.131048
  dec_deg: -28.315930
identifiers:
- LP 890-9 c
- LP 890-9 b
- SPECULOOS-2 c
- TOI-4306 c
- TIC 44898913
- Gaia DR4 4886243456388510720
images:
  figure: findings/assets/jwst-lp890-9c-secular-tdv-3d-architecture/fig1_lp890_9_c_secular_tdv_and_chromatic_audit.webp
---

## Summary

Analyzing all `25` public **JWST `GO 7073` `NIRSpec/CLEAR-PRISM`** visits of the M6V habitable-zone planetary system **LP 890-9** (`256,316` LP 890-9 integrations spanning August 2025 through September 2026; `26` transit events: `17` of **LP 890-9 c** and `9` of **LP 890-9 b**, incorporating five late August-September 2026 visits), we present two separately graded, falsifiable **`S / E1 / [PHYS]`** findings (Overall **`S / E1 / [PHYS]`**).

We explicitly credit **Delrez et al. (2022, `A&A 667, A59`, `arXiv:2209.02831`)** for discovering planets `b` and `c`; **Stevenson et al. (2026, `ApJL`, `arXiv:2609.05312v2`)** for priority on the TTVs across the first 20 transits (through 2026-02-13), the planet `d` hypothesis, and the `~1 deg` tilt discussion; **Kipping (2026, `AJ`, `arXiv:2609.05301`)** for exomoon timing limits; **Philip P. Devine (`Zenodo 24905410`)** for independent archival exomoon/timing analysis citing Kipping's limit; and **Rhys Sullivan (`SkyDex findings/lp-890-9-c-jwst-prism.md#L408-L467`)** for first identifying and excluding the `jw07073-o058` simultaneous double transit in its 16-event transmission spectrum.

| Component | Key Verified Quantitative Result | Certified Grade |
|---|---|---|
| **Primary Observational: Secular TDV & `o058` Deblend** | `batman T_14` (17 visits, 406 d): **`+19.443 +/- 3.653 s/yr` (`+5.32 sigma`, LOO `minZ = +4.60`, `3/100,000` perms)**; LD-free trapezoid `T_FWHM` (16 singles): **`+23.429 +/- 4.087 s/yr` (`+5.73 sigma`, 16-FWHM Spearman `rho = +0.8382`, `p = 5.01e-05`)**; persists across OOT GP (`+20.17 +/- 3.42`), free LD (`+23.91 +/- 8.12`), `DARK/SUPERB/MASK` (`+17.25 +/- 5.43`), `PA_APER` (`+18.69 +/- 4.25`), baseline flux (`+19.27 +/- 3.85`), Gaia `1.14256 d` (`+18.96 +/- 3.69`), and No-HGA (`+18.23 +/- 4.07`). Simultaneous **`jw07073-o058`** (`2026-08-18`) deblend yields `t_b - t_c = +16.5852 +/- 0.0813 min` (`38.996 min` overlap), null white overlap mean **`+7.49 +/- 31.31 ppm`** (spectral `+5.71 / +2.45 / -9.33 / +2.72 ppm`), extending `LP 890-9 b` JWST baseline `8.5x` (`TDV_b = +9.27 +/- 5.64 s/yr`) | **`S / E1 / [PHYS]`** |
| **3D Dynamical Attribution & 2027-2028 Forecast** | 3D N-body models (`WHFast`, `Yoshida-4`, `REBOUND IAS15`) strongly prefer a third body over linear (`275.12`) and 2-planet `b+c` (`125.58`; `M1` already fits durations at `15.97` vs `18.70` for `M3`, so gains come from joint timing). Demonstrates **strong tilt degeneracy**: bounded non-transiting low-tilt `-1.5 deg` **`M5`** (`IAS15 chi2 = 44.85`, `min b_d = 1.207` projected) and an independent bounded **`18.96 deg`** solution (`IAS15 chi2 = 43.69`, `min b_d = 6.27`) both outperform `M2/M3/M4` (`51.19 / 48.66 / 55.69`). All four models circulate in `2:1` resonant arguments and predict **`T_14 > 60.4 min` at `E100` (`2027-12-13`)** with distinct timing trajectories (`2027-10-24` next `b+c` double transit: **`05:05:31.913 UTC` JWST / `05:05:35.575` geo**, `127.2 deg` IN FOR) | **`S / E1 / [PHYS]`** |
| **Controls, Block Nulls & TESS Rotation** | Zero-TDV controls: `LHS 1140 b` (`NIRISS/SOSS +3.08 +/- 6.69`, `GO 7073 +6.89 +/- 8.99`), `WASP-80 b` (`NIRCam -3.26 +/- 5.90 s/yr`, timing RMS `1.27 s` / `1.79 s` `sqrt(sum r^2/2)`), and `WASP-12 b` (`E=4402`, exact `Yee+2020 Table 6`: `-12.908 / -2.218 min`). Contiguous `> 45 min` OOT 40-bin block nulls confirm **`0/50` trapezoid & `0/20` batman** at `4 sigma` (`50/50` & `20/20` `3 sigma` recoveries; `CP95 <= 5.8% / 13.9%`). TESS 7-sector (`20,031` clean bins; gapped `S106-108` `82.43 d`) leaves stellar rotation unresolved (`clean FAP = 0.07345`, `6-hr` flips `316/500`) | **Verified** |

## Independent R2 Verification and Candid E1 Disclosures

Independent Round 2 referee verification matched all `33` MAST white-light files, `8` full `x1dints` spectral extractions, `17` visit header sets, and `33` JPL Horizons `-170/399/10` ICRF observer vectors (within `5e-10 au`), confirmed **4-way cold and populated replay parity (`75/75` files byte-exact, `0 B` stderr, zero warnings)**, confirmed no competing discovery in SkyDex, arXiv, or Zenodo, and confirmed all three **`S / E1 / [PHYS]`** classifications are warranted. To ensure complete scientific candor, we explicitly highlight seven E1 boundary disclosures documented during R2 review:

1. **Archival Sweep Selection (No Holdout):** `LP 890-9 c` ranked second among `36` multi-visit JWST planets on `30` hosts (`161` fits across `51` planets, `137` full events) with no visit held out; local permutation p-values do not incorporate 36-target look-elsewhere, and neither block null repeats target selection.
2. **Viable Stellar Activity & Pointing Confounders:** White-light transit depth drifts at `-44.0 +/- 18.6 ppm/yr` and visit `o056` exhibits a `+291 ppm` local feature (`4.1 sigma` pre-trials); `Gaia DR4` confirms `VARIABLE/SOLARLIKE` (`RUWE = 1.0231`, `0` companion hits). Multi-band `0.70-5.00 um` slopes (`5.5-MAD` clipped `BLU/MID/RED = +23.84 / +12.75 / +23.71 s/yr`, paired clipped `BLU - RED = -0.81 +/- 7.81 s/yr`, raw `+7.73 +/- 27.72 s/yr`) are consistent across bands but await full joint-covariance propagation before claiming strict achromaticity.
3. **`o058` Overlap Null & Contiguous OOT Block Verification:** `o058` supports a null overlap mean (`+7.49 +/- 31.31 ppm`) only; no `>= 2.4 sigma` PPO window recovery is claimed (the R2 300-ppm 5-min test sat `2.266 min` early relative to the overlap midpoint). In `transit_engine.py`, `o058` used `42/38 min` cuts admitting `40/498` pre-contact bins inside `45 min`; independent re-detrending strictly beyond `45 min` with contiguous 40-bin blocks confirmed identical **`0/50` trapezoid and `0/20` batman** `4 sigma` null counts (`max |Z| = 3.92 / 2.14`) and **`50/50` & `20/20`** `3 sigma` recoveries.
4. **3D Degeneracy, Fixed-P Controls & Full M3 Posterior:** Neither a preferred inclination nor confirmation of planet `d` is claimed. Refitting with free `Delta i_d` yields an even better bounded **`18.96 deg`** solution (`IAS15 chi2 = 43.69`, `min b_d = 6.27`), further strengthening tilt degeneracy. The R2 coplanar comparison allowed `+/- 0.002 d` (`chi2 = 81.97 / 140.76`); strictly fixed `4.416 / 18.530 d` gives `100.23 / 139.09` (`80.94 / 138.08` locally). Across all `3,200` conditional M3 draws (`Split-Rhat = 1.00535`, `BulkESS = 1454.4`), `E100` TTV 16/50/84 percentiles are **`-2.1 / +22.1 / +60.1 s`** (spanning `M2/M4/M5` at `+15.92 / +18.68 / +18.50 s`; every-10th subset `+0.1 / +25.3 / +62.5 s`).
5. **Calendar & Minor Parity Notes:** `E65` (`85.32 deg`) also falls inside the `85-135 deg` JWST Field of Regard alongside `E90-E105` (with `E110` on `2028-03-07` at `75.2 deg` outside FOR; full-precision linear timing adds `+0.268 s` to the `2027-10-24` double transit, plus future leap-second dependence). Clean vs raw TESS BLS peaks are `10.79 / 6.21` vs `11.02 / 6.12` (b/c), and `M5` is labeled `-1.5 deg` (printed `-1.5d` in Fig 3).

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/jwst-lp890-9c-secular-tdv-3d-architecture/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25427522 (`https://zenodo.org/records/25427522`)
- **Offline Verification:** Run `python -B -W error::RuntimeWarning reproduce_all.py --rebuild --check-manifest --run-tests` inside `bundle_p2_v2/` to reproduce all `75/75` files byte-identically offline (`0 B` stderr, zero warnings).
