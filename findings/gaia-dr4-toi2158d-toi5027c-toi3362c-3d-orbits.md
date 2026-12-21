---
id: gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits
name: "Gaia DR4 3D Orbital Analysis of Outer Giant Companions Around TOI-2158, TOI-5027, and TOI-3362"
short_description: "Gaia DR4 3D orbital families for outer giants TOI-2158 d (6.4-6.6 M_J), TOI-5027 c, and TOI-3362 c (A/E1)"
subtitle: "Overall A/E1 [OBJ] | TOI-2158 d, TOI-5027 c & TOI-3362 c (Prior DPAC JerkColour Credited)"
claim: "Extending /hunt: hot-jupiter-outer-giant-companions to three transiting warm and proto-hot Jupiters (inner periods 8.60, 10.24, and 18.10 d), we analyze Gaia DR4 1D-AL epoch astrometry and ground/RVS velocities for three systems with existing ESA DPAC JerkColour acceleration entries in gaiadr4.nss_acceleration_astro (sig = 8.07, 14.86, 9.57) and prior SkyDex host/accelerator census rows, but zero prior 3D astrometric orbital solutions across 25 ESA DR4 tables, 13 GAMS DR4 tables, SkyDex main + open PRs, Zenodo, and Dec-2026 arXiv e-prints. All three orbital assignments and the series overall are graded A / E1 / [OBJ]: (1) TOI-2158 d (Gaia DR4 4525545299652540672): 132 DR4 AL + 59 DR4 RVS epochs with the Knudstrup+2026 RV prior yield conditional circular M_d = 6.64 (+0.73/-0.69) M_Jup (asymmetric K26 tail reweight 6.35 M_Jup), Omega = 118.0 +/- 12.1 deg, i_d = 75.1 deg (cos_FoV7 = +0.973, EPOCH_FLAGS_NSS refit d2NLL_AL = +33.4); (2) TOI-5027 c (Gaia DR4 5820908638718592256): 134 DR4 AL + 65 DR4 RVS + VizieR J/AJ/170/70/rv FEROS/ESPRESSO yield d2NLL_AL(5p/9p) = +113.0 / +13.7 (cos_FoV7 = +0.999, NSS refit +91.7 / +7.5), identifying two competitive node families inside [2.55k, 3.9k] d (Branch B Om = 9.6 deg, P = 3472 d, M = 11.0 M_Jup; Branch A Om = 191.0 deg, P = 2898 d, M = 9.8 M_Jup; both branches remain plausible under continuous-P optimization) plus open >= 5k d tails; (3) TOI-3362 c (Gaia DR4 5351820556994135296): 93 DR4 AL transits (d2NLL_AL(5p/9p) = +75.1 / +0.6, cos_FoV7 = +0.950, pred_FoV = +43.6, NSS refit +59.6) admit open periods through 16,000 d (M = 38.3 M_Jup) and both RV-sign branches (conditional [3.5k, 9.5k] d circular a = 7.36 au, M = 25.7 M_Jup). Five calibrated controls (incl. verbatim ESA HD 81040 17.28 deg node & exact +K/-K symmetry), 360 validation trials, full unthinned chains, and dual-branch 2027-2028 RV ephemerides accompany the offline archive."
claim_type: characterization
status: candidate
known_host: true
kind: exoplanet-3d-astrometry
hunt: hot-jupiter-outer-giant-companions
uat:
- Exoplanets
- Astrometry
- Hot Jupiters
- Radial velocity
- Orbital elements
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 276.810027
  dec_deg: 20.526891
identifiers:
- TOI-2158 d
- Gaia DR4 4525545299652540672
- TOI-5027 c
- Gaia DR4 5820908638718592256
- TOI-3362 c
- Gaia DR4 5351820556994135296
images:
  figure: findings/assets/gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits/fig1_toi2158_3d_discovery.webp
---

## Summary

Extending Peter Gao's `/hunt: hot-jupiter-outer-giant-companions` to three deliberately selected transiting warm and proto-hot Jupiters (inner periods `8.60`, `10.24`, and `18.10 d`), we assign 3D orbital families, compare AGIS vs `EPOCH_FLAGS_NSS` masks, test orientation and RV-sign branches, and publish dual-branch 2027-2028 RV ephemerides for three hosts that carry **existing ESA DPAC `JerkColour` acceleration entries** (`gaiadr4.nss_acceleration_astro`) and prior SkyDex host/accelerator census rows (`vetted_hj_accelerators.csv` L8; `census_hosts.csv` L3883, L4034), but **zero prior 3D astrometric orbital solutions** across `25` ESA Gaia DR4 TAP tables, `13` GAMS DR4 tables, SkyDex `main` + open PRs, Zenodo, and Dec-2026 arXiv e-prints.

| Pillar | Target | Gaia DR4 ID | Prior DPAC `JerkColour` (sig) | AGIS / NSS `d2NLL_AL(5p)` | Conditional 3D Orbital Families | Certified Grade |
|---|---|---|---|---|---|---|
| 1 | **`TOI-2158 d`** | `4525545299652540672` | `8.07` (credited) | `+54.2` / `+33.4` | Sym: `M = 6.64 (+0.73/-0.69) M_Jup`, `i = 75.1 deg`, `Om = 118.0 +/- 12.1 deg`; Asym K26 reweight: `M = 6.35 M_Jup` | **`A / E1 / [OBJ]`** |
| 2 | **`TOI-5027 c`** | `5820908638718592256` | `14.86` (credited) | `+113.0` / `+91.7` | Competitive dual nodes: **Branch B** (`Om = 9.6 deg, P = 3472 d, M = 11.0 M_Jup`) & **Branch A** (`Om = 191.0 deg, P = 2898 d, M = 9.8 M_Jup`) + open `>= 5k d` tails | **`A / E1 / [OBJ]`** |
| 3 | **`TOI-3362 c`** | `5351820556994135296` | `9.57` (credited) | `+75.1` / `+59.6` | Open through `16,000 d` (`M = 38.3 M_Jup`), both RV-sign branches (`d2NLL_RVS = +0.29`); cond `[3.5k, 9.5k] d` circ `a = 7.36 au, M = 25.7 M_Jup` | **`A / E1 / [OBJ]`** |
| All | **Overall Series** | `3` hosts | All credited | `5/5` controls PASS | `360`-trial all-3-host validation, full unthinned chains (`16.78 MB`), dual-branch 2027-2028 RV ephemerides | **`A / E1 / [OBJ]`** |

## Controls, Validation, and Independent R2 Disclosures

1. **Five Calibrated Controls & Exact Symmetry:** Verbatim ESA `HD 81040 b` (`longitude_node1 = 17.2816 deg`) verifies exact `(+K, -K)` symmetry to `2.26e-11` (`+K` recovers `26.78 deg`, `-K` `206.78 deg`); `WASP-81 c` (`i = 67.86 deg, Om = 241.20 deg`), `WASP-34 c` (`i = 125.57 deg`, coplanar rejected `+40.8`), `TOI-201 c` (`dOm = 2.31 deg, d9 = +16.8`), and `HD 209458` (`5p rchi2 = 1.0535`) all pass. `360`-trial validation across all 3 hosts gives `0/30` white-noise and `0/30` `2psi+3psi` false positives on all three hosts (`4/30, 4/30, 1/30` group-correlated red; `27/30, 28/30, 14/30` injection recovery).
2. **Independent R2 Referee Disclosures:** Independent R2 verification confirmed all classifications stand at `A / E1 / [OBJ]`, precedence & 5 controls PASS, `360` validation trials & full chains PASS, dual-branch ephemerides & Fig 3C `a_au` fix (`0.0000 au` diff) PASS, 5 test suites PASS, and `50/50` byte-exact cold replay PASS, while transparently noting: (i) continuously optimizing `TOI-5027 c`'s orbital period reverses the fixed-grid Branch A vs B likelihood ordering from `+2.1043` to `-2.2361`, reinforcing that both node branches remain open pending 2027-2028 RVs; (ii) two retained ESPRESSO exposures on `TOI-5027` fall within the published transit window (`arXiv:2412.08692v2`); and (iii) minor tail-point clipping in Figs 2D/3C (`2` and `5` points) and two JSON summary strings (`45.31 d`, `+75.07 / +0.61`) remain in the sealed R2 archive without affecting any reported posterior or grade.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/gaia-dr4-toi2158d-toi5027c-toi3362c-3d-orbits/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25417015 (`https://zenodo.org/records/25417015`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning reproduce_all.py --check-manifest` reproduces all `50/50` files byte-identically (zero warnings, zero network access).
