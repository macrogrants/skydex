---
id: carina-ii-iii-vlt-flames-hr21-gaia-dr4-6d
name: "Carina II & Carina III: Dedicated-Sky VLT/FLAMES HR21 (ESO 114.27HN.001) Census, Binary Variability & Gaia DR4 6D Orbits"
short_description: "Carina II & III: R=18,000 VLT/FLAMES HR21 census (22+6), 42d binaries & 5.55 kpc flyby with Gaia DR4 (A·E2)"
subtitle: "110-Target HR21 Census (10+1 Corroborations incl. G=16.66 CarinaIII_476) · 42d/8yr Binaries · 5.55 kpc Flyby (-23.7 Myr) · A · E2"
claim: "Dedicated-sky (GI_SSKY) reduction of public R=18,000 ESO VLT/FLAMES GIRAFFE HR21 spectra (ESO Programme 114.27HN.001, PI S. Taibi; 440 Carina + 36 Centaurus I spectra across 7 exposures with 7 verbatim GI_SSKY sky files) combined with Gaia DR4 six-parameter astrometry, SkyMapper DR4, and IRSA dust maps provides a selection-defined spectroscopic follow-up census of Carina II and Carina III for /hunt: milky-way-satellites (full foundational credit to Torrealba+2018, Li+2018, Ji+2020, Battaglia+2022, Pace+2022 v2, Valentini+2026, Martinez-Garcia+2026, del Pino+2026 arXiv:2612.13680 Table A.1, and arXiv:2612.23194). Audited across three GPT-6.3 Astra (max) referee rounds with zero remaining material P0 blockers (Gate V0 = OPEN_PENDING_SIMBAD_ADS, Box 16 = EXTERNAL_PENDING; 0 competing HR21 reductions across live SkyDex main 4bfccf44c4fa + 24 open PRs, arXiv, OpenAlex, and Zenodo through 2026-12-21 22:58 UTC), the scoped claims achieve Headline A · E2 · [POP] (110 plate targets yielding 22 Carina II selections including 10 spectroscopic corroborations of prior Battaglia+22/Pace+22 astrometric candidates absent from Li+18 & Ji+20, and 6 Carina III selections including likely bright metal-poor giant CarinaIII_476 at G=16.66, v=277.60 +/- 0.56 km/s), SC1 A · E2 · [OBJ] (conditional class-gated follow-up target ranking: CarinaIII_476 [Fe/H]_MV=-3.06 +/- 0.17, CarinaII_1148 -3.30 +/- 0.17, CarinaII_1180 v=482.70 km/s, and HR21 CaT estimate for known Li+18 member CarinaII_1253 at -3.55 +/- 0.19 lacking a tabulated Li+18 CaT abundance), SC2 A · E2 · [PHYS] (repeated 42-day / 8.023-yr RV excursions in known binaries CarinaII_1330 dv=15.65 km/s & CarinaII_1202 dv=39.60 km/s plus TCB-phased RR Lyrae CarII-V1 & V2), and SC3 B · E1 · [OBJ] (weak-CaT CarinaII_1325 with 95% 8542 UL=3.38% and exploratory Paschen Pa11-Pa13 series). Matched-selection Keplerian binary sensitivity gives 26.7%/31.8% exceedance at f_bin=0.7, and exact galpy MWPotential2014 + drag 4-body orbits place the Carina II/III unbound close flyby at 5.5487 kpc -23.656 Myr ago (v_rel=258.63 km/s, distinct from present 264.13 km/s; 0/120 root fallbacks)."
claim_type: characterization
status: candidate
known_host: true
kind: dwarf-galaxy
uat:
  - "Dwarf galaxies"
  - "Milky Way Galaxy"
  - "Radial velocity"
  - "Spectroscopic binary stars"
  - "Galactic dynamics"
moving: false
hunt: milky-way-satellites
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-21"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/carina-ii-iii-vlt-flames-hr21-gaia-dr4-6d"
coords:
  ra_deg: 114.1066
  dec_deg: -57.9991
identifiers:
  - "Carina II"
  - "Carina III"
  - "ESO 114.27HN.001"
  - "Gaia DR4 5293904366098342016"
  - "Gaia DR4 5293946972171519488"
  - "Gaia DR4 5293951370217987968"
  - "Gaia DR4 5293947762447982976"
images:
  figure: findings/assets/carina-ii-iii-vlt-flames-hr21-gaia-dr4-6d/fig1_hr21_spectra_and_calibration.webp
  crosshair: false
  scale_label: "Dedicated-sky (GI_SSKY) R=18,000 VLT/FLAMES HR21 Ca II triplet spectra and external Ji+2020 MIKE & Heiger+2024 Centaurus I RV/metallicity calibration"
  cutout_label: "HR21 Spectra & External Benchmarks, 110-Target Membership (PM/CMD/Sky/RV), 42-Day Binaries & Matched Keplerian H2, Non-RR RGB Metallicities, and Exact galpy 4-Body MW+LMC Orbits"
  cutouts:
    - src: findings/assets/carina-ii-iii-vlt-flames-hr21-gaia-dr4-6d/fig1_hr21_spectra_and_calibration.webp
      label: "Dedicated-sky (GI_SSKY) HR21 spectra for CarinaIII_476 (-3.06), CarinaII_1148 (-3.30), CarinaII_1253 (-3.55), and MIKE benchmarks plus external RV/metallicity calibration (note R3 disclosure: 1b clips 3 lower Cen I error bars)"
    - src: findings/assets/carina-ii-iii-vlt-flames-hr21-gaia-dr4-6d/fig2_car2_car3_membership_cmd_pm_rv.webp
      label: "All 110 CAR23 plate targets in Gaia DR4 proper motion, full BP-RP CMD [-0.1, 3.25], elliptical sky distribution (1 & 2 r_h), and blind RV histogram showing 22 Car II, 6 Car III, and the 1325 Ca3/Pa13 alias at 579 km/s"
    - src: findings/assets/carina-ii-iii-vlt-flames-hr21-gaia-dr4-6d/fig3_42d_and_8yr_binaries_and_kinematics.webp
      label: "Per-visit 42-day binary RV excursions (CarII-0064/1330 dv=15.65, CarinaII_1202 dv=39.60 km/s), TCB-phased RR Lyrae (V1/V2), full 0-35 km/s sigma_v posteriors (3.32 & 3.74 km/s), and matched-selection Keplerian H2 sensitivity"
    - src: findings/assets/carina-ii-iii-vlt-flames-hr21-gaia-dr4-6d/fig4_mdf_gradients_and_dark_matter.webp
      label: "Class-gated non-RR RGB metallicity distributions (Car II N=15, Car III N=4), full 0-6 dex sigma_[Fe/H] posteriors (flat & half-Cauchy), and Carina II radial [Fe/H] profile separating rest-frame binary RGBs"
    - src: findings/assets/carina-ii-iii-vlt-flames-hr21-gaia-dr4-6d/fig5_gaia_dr4_6d_lmc_orbits.webp
      label: "Exact galpy MWPotential2014 + drag 4-body MW+LMC orbits with full -2.5 Gyr inset, conditional LMC energy proxy showing both t=0 signs (+1940 Car II, -2232 Car III km^2/s^2), and exact brentq 5.55 kpc flyby at -23.7 Myr (258.6 km/s)"
summary_rows:
  - label: hr21 census
    value: "A · E2 · [POP] (22+6)"
    dim: "110 ESO 114.27HN.001 targets with 7 verbatim GI_SSKY sky files: 10 Car II + 1 Car III (G=16.66 476) corroborations"
  - label: targets & binaries
    value: "A · E2 ([OBJ] / [PHYS])"
    dim: "Class-gated RGB ranking (476, 1148, 1253); 42d/8yr RV swings in 1330 (15.65) & 1202 (39.60 km/s); 1325 Paschen (B·E1)"
  - label: dispersion & h2
    value: "3.32 & 3.74 km/s"
    dim: "Circularized M_1/2 = 7.57e5 & 2.51e5 Msun (log J = 18.17 & 19.20); matched Keplerian H2 26.7%/31.8% at f_bin=0.7"
  - label: 4-body flyby
    value: "5.55 kpc (-23.7 Myr)"
    dim: "Exact galpy MW2014+drag brentq root at v_rel=258.63 km/s (0/120 fallbacks); E_LMC flips sign across 1.0-2.0e11 Msun"
---

## Summary

For **`/hunt: milky-way-satellites`**, we present a 100%-offline-reproducible dedicated-sky (`GI_SSKY`) reduction of public **`R=18,000` ESO VLT/FLAMES GIRAFFE `HR21` spectra (`ESO Programme 114.27HN.001`, PI: Salvatore Taibi)** combined with **Gaia DR4**, **SkyMapper DR4**, and **IRSA** dust maps for the twin ultra-faint dwarf galaxies **Carina II** and **Carina III** (full foundational credit to Torrealba+18, Li+18, Ji+20, Battaglia+22, Pace+22 v2, Valentini+26, Martinez-Garcia+26, del Pino+26 `arXiv:2612.13680`, and `arXiv:2612.23194`).

- **Reproducible GitHub Release (`v1.0.0`, 36 sealed files + Astra R1-R3 audits):** [https://github.com/Belzedar94/carina-ii-iii-vlt-flames-hr21-gaia-dr4-6d/releases/tag/v1.0.0](https://github.com/Belzedar94/carina-ii-iii-vlt-flames-hr21-gaia-dr4-6d/releases/tag/v1.0.0)

## Key Audited Measurements (`GPT-6.3 Astra max` R3 Verified)

| Component | Audited Measurement | Calibrated Scale v1.0 Grade |
|---|---|---|
| **110-Target `HR21` Census** | `22` Carina II (`10` Battaglia+22/Pace+22 corroborations absent from Li+18 & Ji+20, incl. `CarinaII_1180`) + `6` Carina III (`1` bright corroboration `CarinaIII_476` `G=16.66`, `v=277.60 +/- 0.56 km/s`) | **`A · E2 · [POP]`** |
| **Class-Gated Target Ranking (`SC1`)** | Non-RR/non-BHB RGB `Carrera+13` CaT follow-up list: `CarinaIII_476` (`-3.06 +/- 0.17`), `CarinaII_1148` (`-3.30 +/- 0.17`), `CarinaII_1253` (`-3.55 +/- 0.19`, known Li+18 member lacking tabulated Li+18 CaT abundance; no unqualified priority claim) | **`A · E2 · [OBJ]`** |
| **42-Day / 8-Yr Binaries & RRL (`SC2`)** | `CarinaII_1330` (`CarII-0064`: `dv=15.65 km/s`, `chi2=248.59`, `11` epochs / `8.023 yr`), `CarinaII_1202` (`dv=39.60 km/s`, `chi2=108.66`, `8` epochs), plus `BJD_TCB`-phased `CarII-V1` & `V2` | **`A · E2 · [PHYS]`** |
| **Weak-CaT `CarinaII_1325` (`SC3`)** | `Ca II 8542` 95% UL = `3.38%` (`0.45 A` at `476.4 km/s`), exploratory `Pa11-Pa13` (`8.0%/6.5%/5.9%`, `Ca3@579.35` aliases `Pa13@479.58`); class & metallicity open (chemical fields nulled) | **`B · E1 · [OBJ]`** |
| **Kinematics, MDF & Matched `H2`** | `sigma_v = 3.32` (Car II `N=14`) & `3.74 km/s` (Car III `N=6`; `2.94` excl. `476`); circularized `M_1/2 = 7.57e5 / 2.51e5 Msun`, `log J = 18.17 / 19.20`; matched Keplerian `H2` `26.7% / 31.8%` at `f_bin=0.7`; non-RR Car II MDF `0.360 dex`, Car III `0.761 dex` (`excl_622 dchi2=0.47`) | Scope within **`A · E2 · [POP]`** |
| **4-Body `MW+LMC` Orbits** | Exact `galpy MWPotential2014 + drag`: Carina II/III unbound close flyby at **`5.5487 kpc`, `-23.656 Myr`, `v_rel = 258.63 km/s`** (`0/120` root fallbacks; `E_LMC` flips sign across `1.0-2.0e11 Msun`) | Scope within **`A · E2 · [POP]`** |

## Independent Verification & Transparent Round-3 Disclosures

Three independent `GPT-6.3 Astra (max)` referee audits (`R1-R3`, archived verbatim in GitHub `v1.0.0`) verified **zero remaining material P0 blockers**, confirmed all four Scale v1.0 grades, reproduced `36/36` byte-exact cold `1T`/`4T` bare-Python 3.12 replays (`0 B` stderr), `45/45` shipped negative tamper tests + `21/21` previous R2 verifier escapes rejected, `13/13` live ESO FITS byte-for-byte parity, class-gated chemistry & MDFs, independent `galpy` encounter **`5.54866 kpc, -23.65650 Myr, 258.626 km/s`** (`0/120` fallbacks), `C1-C4` Gaia DR4 `NON_VARIABLE` comparison stars, and `0` competing `HR21` reductions across live SkyDex `main` (`4bfccf44c4fa`) + `24` open PRs, `arXiv`, `OpenAlex`, and `Zenodo` through `2026-12-21 22:58:50 UTC` (`Gate V0 = OPEN_PENDING_SIMBAD_ADS`, `Box 16 = EXTERNAL_PENDING`).

All three residual R3 P1 items & minor notes from `ASTRA_AUDIT_R3.md` are recorded transparently (leaving all 36 manifest-sealed `bundle_p2_v3` hashes untouched): (1) standalone `verify_bundle.py` accepted `23` additional adversarial edge mutations (omitting `M_I`/`feh_mi`/`feh_mi_err` in prohibited-class checks, paired same-day release swaps, and full file swaps between Fig 2/3 or 4/5), while cold replay regenerates all `36/36` clean files byte-exact; (2) injection EW coverage & profile-bound fractions condition on `|dRV| <= 10 km/s` (`N=59` faint, `N=56` at `W=0.884 A`) using `score >= 14`, and symmetric Keplerian `H2` cuts `+/-30` / `+/-15 km/s` center on `485` / `280 km/s` rather than fitted systemic velocities (Astra R3 verified across `60,000` paired draws that translating to fitted centers shifts exceedance rates by only `-0.082` and `-0.515` percentage points, preserving the binary interpretation); and (3) Fig. 1b clips 3 lower Cen I error bars below `-4.60 km/s`, Fig. 2b's `1325` arrow passes under neighboring symbols, Fig. 5b's `+1940/-2232` are in `km^2/s^2`, `0.40 km/s` quadrature differs from exact convolution by `< 0.01 km/s`, and `reproduce_all.py:992`'s outer Jeans tail changes the encounter by `< 1e-8 kpc` (`0.00067 kpc` at `-1 Gyr`).
