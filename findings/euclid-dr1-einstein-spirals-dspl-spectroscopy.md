---
id: euclid-dr1-einstein-spirals-dspl-spectroscopy
name: "Opposing-Grism NISP and Multi-Band Reassessment of Six Cataloged Euclid DR1 Strong Lenses"
short_description: "Euclid DR1 opposing-grism NISP & multi-band audit of 6 cataloged lenses (L012826 A/E2, L001914 & L000573 DSPLs)"
subtitle: "Overall A/E1 [POP] | L012826 DESI+NISP A/E2 [PHYS] | L001914 A/E1 [OBJ] | L000573 B/E1 [OBJ]"
claim: "Reanalyzing six previously cataloged ECLIPSE Grade-A Euclid DR1 strong lens candidates (0 prior SkyDex entries, 0/84 overlap with arXiv:2611.20166), we deliver per-dither MASK == 0 opposing-grism (RGS000 vs RGS180) 1D NISP verification, per-orientation leave-one-out, CONTAMINANTS census, and LSF_SIG-floored profile tests across 4 ECLIPSE disk-deflector lenses (L012826, L014447, L015832, L018993) while excluding 6 archived NISP targets failing strict opposing-grism vetting. Anchored by EUCL-DR1-L012826 (A / E2 / [PHYS] integrated emission; crediting Karp et al. 2026 arXiv:2512.04275), DESI DR1 [O II] at z_s = 1.13742 (18.6 sigma, Delta BIC = +31.3, foreground 3 sigma upper limit < 3.92e-17 erg/s/cm^2) matches 17 Euclid NISP dithers (Halpha 15.0 sigma, surviving every single-dither drop in both RGS000 >= 4.7 sigma and RGS180 >= 10.49 sigma). We also provide a harmonized Planck-2018 (h = 0.674) Chabrier/Salpeter exploratory mass budget (B / E1 / [PHYS]) and converged 4-band empirical-PSF photometry + image-plane 1-to-1 nested 1P vs 2P SIE+shear reassessment of ECLIPSE-C/D 4/5-vote DSPL candidates EUCL-DR1-L001914 (A / E1 / [OBJ], 1P = 188.96 -> 2P = 60.35, persistent northern d(Y-H) = +0.515 mag, uncovering a red 4th-image S anomaly Y-H = +0.590) and EUCL-DR1-L000573 / DES J0431-5422 (B / E1 / [OBJ], crediting Jacobs et al. 2019b and ECLIPSE-C Fig. 6, sign-flipping 1S/2S colors and unrefuted southern projection rival). Separated controls: 3/3 positive controls recovered, 0/40 blank-wavelength NISP nulls, 0/6 dev and 0/6 held-out field spirals, and 0/6 dev vs 2/6 held-out single-plane lenses enforcing strict E1 grading pending IFU spectroscopy."
claim_type: characterization
status: candidate
known_host: true
kind: strong-gravitational-lens
hunt: einstein-spirals-multiply-lensed
uat:
- Strong gravitational lensing
- Spiral galaxies
- Near infrared astronomy
- Spectroscopy
- Dark matter
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/euclid-dr1-einstein-spirals-dspl-spectroscopy
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 11.623031
  dec_deg: 4.941819
identifiers:
- EUCL-DR1-L012826
- DESI J011.6230+04.9418
- EUCL-DR1-L014447
- EUCL-DR1-L015832
- EUCL-DR1-L018993
- EUCL-DR1-L001914
- EUCL-DR1-L000573
- DES J0431-5422
images:
  figure: findings/assets/euclid-dr1-einstein-spirals-dspl-spectroscopy/fig1_einstein_spirals_4band_lens.webp
---

## Summary

Targeting `/hunt: einstein-spirals-multiply-lensed`, we present a 100% offline-reproducible quantitative reassessment of **six previously cataloged Grade-A ESA Euclid DR1 strong lens candidates** from ECLIPSE-A/B/C/D (`arXiv:2611.15883`, `2611.15886`, `2611.15888`, `2611.15877`; Zenodo `19654904`), Karp et al. (2026, `arXiv:2512.04275`), and Jacobs et al. (2019b, ApJS 243, 17). **All six systems are prior cataloged candidates (zero novel-discovery priority claims)** with zero prior SkyDex entries and `0/84` overlap with `arXiv:2611.20166`.

| System | Role & Prior Precedence | Key New Quantitative Evidence | Honest Grade |
|---|---|---|---|
| **`EUCL-DR1-L012826`** (`11.6230, +4.9418`) | ECLIPSE disk-deflector; Karp+2026 `z_d=0.6352`, `z_s=1.1374` | DESI DR1 `[O II]` (`18.6s`, `dBIC=+31.3`, FG 3s UL `<3.92e-17`) matches `17` Euclid NISP dithers (`Halpha 15.0s`, survives every single-dither drop in both `RGS000 >= 4.7s` and `RGS180 >= 10.49s`) | **`A / E2 / [PHYS]`** (emiss.) |
| **`EUCL-DR1-L015832`** (`265.5258, +56.5833`) | ECLIPSE disk-deflector (`cut_ii = False`) | `4/4` usable dithers (`Halpha >= 3s` in `4/4`, `17.7s` comb; `[O III] 5008 >= 3s` in `3/4`, `8.5s` comb; doublet ratio `0.239` within `0.5s` of atomic `0.336`) | **`A / E1 / [PHYS]`** |
| **`EUCL-DR1-L014447`** (`77.8063, -53.9861`) | ECLIPSE disk-deflector | Opposing-grism `[N II]/Halpha` emission (`11.1s` / `7.6s` comb, `RGS180` relies on 1 clean dither; asymmetric peak offsets `-12.2 A / +52.3 A` require 2D IFU) | **`B / E1 / [PHYS]`** |
| **`EUCL-DR1-L018993`** (`53.7304, -64.1362`) | ECLIPSE disk-deflector | `Halpha` (`48.7s`) and `[O III]` (`26.4s`) opposing-grism shift (`-18.2 / -16.1 A`), but `[S II]` (`+4.8 A`), `[O III]` ratio (`3.3s` tension), and `QUALITY >= 0.90` `RGS000` drop keep shift open | **`B / E1 / [PHYS]`** |
| **`EUCL-DR1-L001914`** (`70.0509, -55.9783`) | ECLIPSE-C/D 4/5-vote DSPL candidate | Nested image-plane SIE+shear `1P = 188.96 -> 2P = 60.35` (`dChi2 = +128.61`), persistent northern `d(Y-H) = +0.515 mag` (`11.6s`), newly uncovering a red 4th-image `S` anomaly (`Y-H = +0.590`, 4-image RMS `0.283 mag`) | **`A / E1 / [OBJ]`** |
| **`EUCL-DR1-L000573`** (`DES J0431-5422`) | Jacobs+2019b; ECLIPSE-C Fig. 6 4/5-vote DSPL | Nested `1P = 217.55 -> 2P = 0.39` (`dChi2 = +217.16`), sign-flipping 1S/2S `d(Y-H)` (`-0.297` vs `+0.718`), unrefuted southern projection rival, circular-ridge curvature invalidated (`6/6` dev & `5/6` held-out single-plane beat it) | **`B / E1 / [OBJ]`** |
| **Overall 6-System Package** | `0/84` overlap `arXiv:2611.20166`; `0` prior SkyDex | `6` additional NISP targets excluded under strict `MASK == 0` vetting; harmonized Planck-2018 (`h=0.674`) Chabrier/Salpeter mass budget (`B / E1 / [PHYS]`) | **`A / E1 / [POP]`** |

## Controls, Empirical PSFs, and Honest Limits

1. **12-Star Empirical PSFs & Separated Control Families:** Median FWHMs are `VIS = 0.2010"`, `Y = 0.4839"`, `J = 0.4815"`, `H = 0.5247"` (Gaussian-matched RMS `<= 1.65%`, leave-one-star-out `r = 0.38"` color-bias RMS `<= 0.024 mag`). Positive controls recover `3/3` (`Silver #9` `Halpha = 62.6s`, `L001005` native-VIS `9.52x`, `DES J0248-3955` `pass_2plane = True`). Negative controls give `0/40` blank-wavelength NISP windows (`CP95 <= 0.072`), `0/6` dev and `0/6` fresh held-out inclined field spirals (`CP95 <= 0.393`), and `0/6` dev vs `2/6` fresh held-out single-plane ECLIPSE lenses (`CP95 <= 0.729`) under the rigid DSPL detector, strictly enforcing `E1` grading pending direct `z_s1 != z_s2` IFU spectroscopy.
2. **Harmonized Exploratory Mass Budget (`B / E1 / [PHYS]`):** Scaling ECLIPSE-D Prospector masses from Planck 2016 to Planck 2018 (`+0.0017` to `+0.0027 dex`) and DESI `L012826` from `h = 1.0` to `h = 0.674` (`+0.3427 dex`), with exact `C_SIE(q)` and unclamped `L018993` (`R_e = 0.1268"`), yields `f_DM` spanning `-0.84` to `+0.72` across Chabrier/Salpeter IMFs; all dark-matter dominance and IMF exclusion claims are withheld.
3. **Independent R3 Audit Disclosure:** Independent R3 verification confirmed `21/21` byte-exact cold replay, `10/10` tests, `4/4` native PNG checks (`8/8` VIS wing points, `0/40` blank-window strip overlaps), and `3/3` minor precisions, while noting that evaluating secondary candidate `EUCL-DR1-L000573 1P` on a finer `n_ang = 4096` angular grid reveals a close opposite-parity caustic image pair exceeding `|mu| = 1000`. Shifting `beta_2y` by `+0.000002"` yields an adjacent `|mu| <= 1000` admissible solution at `chi2 = 217.551359` vs `217.551356` (`max |mu| = 36.84`), leaving every scientific conclusion unchanged.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/euclid-dr1-einstein-spirals-dspl-spectroscopy/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25410429 (`https://zenodo.org/records/25410429`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning reproduce_all.py --check-manifest` reproduces all `21/21` files byte-identically (zero warnings, zero network access).
