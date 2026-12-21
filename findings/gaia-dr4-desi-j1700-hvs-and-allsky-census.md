---
id: gaia-dr4-desi-j1700-hvs-and-allsky-census
name: "J1700+0923_DESI (+472 km/s Metal-Poor F Star) and All-Sky Gaia DR4 x DESI DR1 High-Velocity Star Census"
short_description: "J1700+0923_DESI (+472 km/s F star, A/E1), J1531-1252, J1252-6258 & executable 192-tile Gaia DR4 HVS census"
subtitle: "Overall A/E1 [OBJ] | J1700+0923_DESI (A/E1), All-Sky Limit, J1531-1252 & J1252-6258 (B/E1)"
claim: "We present an offline-reproducible Gaia DR4 x DESI DR1 x SDSS DR17 high-velocity star archival census led by J1700+0923_DESI (Gaia DR4 4444095982221534720 / DESI DR1 39628017630184178; A / E1 / [OBJ]), a metal-poor F star with a reproducible single-epoch 611.405 s DESI radial velocity of +472.0 +/- 10.0 km/s (sqrt(Q) = 16.430, v_GSR,los = +589.26 km/s; DESI MWS +473.530 gives +590.79 km/s; H-alpha single maximum at +454.0 km/s). In published 256-node McMillan17 + 3x3 Gaia covariance, unbound probability is distance- and model-dependent (97.68% subgiant, 29.53% MS, 67.34% SpecDis, 0.31% fixed 5.20 kpc), 0/40,000 orbits pass within 1 kpc of Sgr A* (prograde L_z = -985 kpc km/s), 360-deg GC rotation is null (74/360 = 20.6% >= 22 clusters), and a detached SB1 rival (0.8+1.4 Msun, P=10 d, i=70 deg, K1=76.86 km/s, a1=0.00529 mas) remains viable under 72-transit LOO Gaia astrometry and 1,591-pt ZTF photometry pending multi-epoch spectroscopy. An executable 192-tile Gaia DR4 strict-cut disposition yields 6 raw rows -> 5 unreliable -> 1 clean survivor (known D6-1) and 0 novel non-D6 (B / E1 / [NULL], crediting the 16 Dec 2026 SkyDex null). Secondary targets J1531-1252 (B / E1 / [OBJ], 19.25-yr 2MASS+PS1 PM confirmed, 0/23 valid RVS epochs, crediting Viswanathan+2023) and J1252-6258 (B / E1 / [INFRA], 25/26 valid RVS epochs, crediting Taylor zenodo.24853266 and Pinho zenodo.25243620) accompany the archive. Neither galactic-centre-cluster-hvs nor semi-relativistic-hvs is resolved by the present data."
claim_type: characterization
status: candidate
known_host: true
kind: high-velocity-star-census
uat:
- Hypervelocity stars
- Galactic halo
- Astrometry
- Radial velocity
- Metal-poor stars
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/gaia-dr4-desi-j1700-hvs-and-allsky-census
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 255.209156
  dec_deg: 9.398126
identifiers:
- J1700+0923_DESI
- Gaia DR4 4444095982221534720
- DESI DR1 39628017630184178
- Gaia DR4 6266596089342626176
- Gaia DR4 5863010278987618944
images:
  figure: findings/assets/gaia-dr4-desi-j1700-hvs-and-allsky-census/fig1_j1700_extracted_3arm_desi_spectrum.webp
---

## Summary

We present an offline-reproducible Gaia DR4 x DESI DR1 x SDSS DR17 high-velocity star archival census targeting follow-up spectroscopy and executable strict-cut Gaia DR4 auditing. **Hunt Scope Honesty:** Neither `/hunt: galactic-centre-cluster-hvs` (no 3D Galactic Centre or globular-cluster launch association) nor `/hunt: semi-relativistic-hvs` (requires a full population and observation forward model; `arXiv:2612.24988`) is resolved by the present data, so this finding is archived cleanly without a hunt tag.

| Target / Deliverable | Key Verified Quantitative Result | Certified Grade |
|---|---|---|
| **`J1700+0923_DESI`** (`Gaia DR4 4444095982221534720` / `DESI 39628017630184178`) | Single `611.405 s` DESI exposure (`EXPID 130159`, `2022-04-13`): `+472.0 +/- 10.0 km/s` (`sqrt(Q)=16.430`, `v_GSR,los = +589.26 km/s`; MWS `+473.530` -> `+590.79 km/s`; H-alpha single peak `+454.0 km/s`). Published `256`-node `McMillan17` + `3x3` Gaia covariance: `97.68%` unbound (subgiant), `29.53%` (MS), `67.34%` (SpecDis; `610/10,000` clipped at `5 kpc`), `0.31%` (fixed `5.20 kpc`); `0/40,000` orbits `< 1 kpc` of Sgr A* (`L_z = -985 kpc km/s`); `74/360` (`20.6%`) rotated GC orientations reach `>= 22` clusters (null). Detached SB1 rival (`0.8+1.4 Msun, P=10 d, i=70 deg -> K1=76.86 km/s, a1=0.00529 mas`) stays viable under `72`-transit LOO astrometry (`rchi2 1.574 -> 0.890`) & `1,591`-pt ZTF LS (`0.0522/0.0359/0.1272`) | **`A / E1 / [OBJ]`** |
| **All-Sky Semi-Relativistic Limit** | Executable `192`-tile ESA Gaia DR4 TAP strict-cut disposition (`unreliable_astrometry == false`, `ruwe < 1.4` applied identically to candidates & all `12` controls): `6` raw rows -> `5` unreliable -> `1` clean survivor (known `D6-1`, `1/12` controls eligible) and `0` novel non-D6 (`5`-prior efficiencies `18.38%-57.43%` at `2,000 km/s`; credits `16 Dec 2026` SkyDex null `7.27e-5 deg^-2`) | **`B / E1 / [NULL]`** |
| **`J1531-1252`** (`Gaia DR4 6266596089342626176`) | Isolated (`11.68"`), `19.25`-yr 2MASS (`1998-04-01`) & PS1 (`2012.46`) PMs confirm `(-25.1,-16.3)` / `(-32.2,-16.3) mas/yr`; `0/23` valid RVS epochs (`reason=2048`); competing distances (`1.405 kpc` Viswanathan+2023 dwarf vs `10.01 kpc` DR4 XP); needs spectroscopy for `log g` & RV | **`B / E1 / [OBJ]`** |
| **`J1252-6258`** (`Gaia DR4 5863010278987618944`) | Cautionary reddened hot-star RVS diagnostic crediting prior selection by Stephen Taylor (`doi:10.5281/zenodo.24853266`) and prior warning by Ricardo Pinho (`doi:10.5281/zenodo.25243620`): `25/26` valid RVS epochs (`-40.64 km/s` rejected code `512`), `wmean = -508.2 km/s`, `rchi2 = 7.861`; P-Cygni/systemic-RV claims withdrawn | **`B / E1 / [INFRA]`** |
| **Overall Series** | Follows primary object `J1700+0923_DESI` pending multi-epoch spectroscopy (`>= 4` visits over days, weeks, months) | **`A / E1 / [OBJ]`** |

## Prior Credits, Controls, and Independent R3 Disclosures

1. **Prior Credits & Archive Scope:** Explicitly credits DESI DR1 MWS (`+473.530 +/- 5.876 km/s`), SPDist (`8.79/10.11/11.37 kpc, FLAG_GOOD=False`), SpecDis (`J/AJ/170/171`, `9.369 +/- 4.114 kpc`), Viswanathan+2023 (`J/MNRAS/521/2087`, `1.405 kpc`), Stephen Taylor (`doi:10.5281/zenodo.24853266`), Ricardo Pinho (`doi:10.5281/zenodo.25243620`), and the `16 Dec 2026` SkyDex all-sky null. All `15` CfA VizieR radio/X-ray cones (`NVSS/FIRST/2RXS/eRASS1/4XMM`) returned HTTP `200` with zero rows; live SIMBAD endpoints were unavailable on `2026-12-19` and are honestly logged as `UNVERIFIED_SERVICE_UNAVAILABLE`. Control distances use `Brown+2014` Galactocentric `r_GC = 70.0 kpc` (`d_helio = 63.97 kpc`) for `HVS4`, `Koposov+2019` spectrophotometric `8.63 kpc` for `S5-HVS1`, and `1.91 kpc` (`2,039 km/s`, `arXiv:2606.11293`) vs reciprocal-parallax (`1,993 / 1,852 km/s`) for `D6-1` across `9` PM (`8` `PM80` + `1` `blue30`), `1` DESI, and `2` SDSS controls.
2. **Independent R3 Referee Audit & Editorial Notes:** Independent R3 verification confirmed **all targeted scientific corrections pass**, all five classifications stand, `54/54` files match both immutable pre-run manifests byte for byte across bare `reproduce_all.py`, `--check-manifest`, and `--run-tests` (`32/32` reported tests / `58` assertion sites, `0` failures), and all `5` 300-DPI PNGs underwent native inspection. Two minor editorial items remain transparently documented in the sealed R3 bundle: (i) `REPORT.md` sec. 3.1 states a `120 x 97` spline grid whereas `reproduce_all.py` L464 uses `96 x 73` (verified by the referee to change `R_plane` by `1.5e-7 kpc` and preserve every rotation count); and (ii) two legend symbols in Fig 4A overlap by `11 px` (resolved by `labelspacing=0.7`).

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/gaia-dr4-desi-j1700-hvs-and-allsky-census/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25418831 (`https://zenodo.org/records/25418831`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning reproduce_all.py` (bare, `--check-manifest`, and `--run-tests`) reproduces all `54/54` files byte-identically (zero warnings, zero network access).
