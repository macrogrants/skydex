---
id: euclid-dr1-m81-dws1-ultrafaint-dwarf-candidate
name: 'M81-Euclid-dwS1 (Euclid J095054.3+652817): Space-Resolved Ultra-Faint Dwarf Candidate in the M81 Group South Halo'
short_description: Euclid DR1 + Subaru/CFHT space-resolved ultra-faint dwarf candidate M81-Euclid-dwS1 in the M81 south halo (A/E2)
subtitle: Candidate Package A/E2 | Local Volume < 4 Mpc Dwarf ID A/E1 | Conditional M81 Floor S/E1
claim: We report M81-Euclid-dwS1 (Euclid J095054.3+652817; ICRS RA = 147.726293 deg, Dec = +65.471301 deg; refitted 2D MLE center 147.727108, +65.471631; Euclid DR1 Tile 102158788), an uncataloged compact concentration of stellar-width VIS sources located 3.622 deg (229.5 kpc projected at 3.631 Mpc) South of M81. Core VIS FWHM is 0.2101 arcsec vs 0.3076 arcsec field (KS p = 4.21e-12; all-fits p = 6.37e-08), 2D exponential MLE yields TS = 166.28 (r_h,circ = 6.63 +/- 1.20 arcsec = 116.7 +/- 21.2 pc at 3.631 Mpc; 6-suspect area-corrected N = 163 TS = 110.89, r_h,circ = 7.68 arcsec), and 50 of 61 core point sources survive excising all 6 Euclid SPE/PHZ suspect positions (Li-Ma Z = 8.66). All three Euclid NISP bands (Y/J/H) independently rank #1/120 across full (61), retained (50), and sky-fixed 6-hole pixel-veto rotations. Multi-facility photometry using per-band WCS union masks (6 suspect holes + VIS maxima + SDSS J095055.78+652811.2 at 10.66 arcsec) recovers positive optical excess in Euclid VIS (+4.27), Subaru HSC g (+5.53), and CFHT MegaCam r (+3.44; 25 disjoint controls with 71 arcsec extended mask give +2.26 / +2.91 / +2.98, 0/25 skies beating target in r; PS1 i marginal at +2.11). Paired g/r sky correlation (rho = 0.569) gives M_V = -7.23 +/- 0.21 mag (internal) and <mu_V>_e = 26.67 +/- 0.32 mag/arcsec^2 at M81 distance. Identical-response AST-convolved TRGB yields I_E,0 = 24.46 (dBIC_bg = 117.14, dBIC_sm_fix030 = +4.17, dBIC_sm_free = +0.69, post-6-hole free = -1.57), so Local Volume < 4 Mpc dwarf ID and M81 membership are honestly retained at E1 awaiting HST/JWST HB/lower-RGB imaging and spectroscopy. Matched Tile 102158788 controls yield 0/20 VIS (1/20 CTRL_27 without the +/-12 arcsec interior veto) and 0/47 MER promotions.
claim_type: discovery
status: candidate
known_host: false
kind: ultrafaint-dwarf-candidate
hunt: nearby-ultrafaint-resolved-galaxies
uat:
- Dwarf galaxies
- Ultra-faint dwarf galaxies
- Local Volume
- M81 Group
- Resolved stellar populations
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/euclid-dr1-m81-dws1-ultrafaint-dwarf-candidate
  command: python -B -W error::RuntimeWarning reproduce_all.py --check-manifest
coords:
  ra_deg: 147.726293
  dec_deg: 65.471301
identifiers:
- M81-Euclid-dwS1
- Euclid J095054.3+652817
- Euclid Tile 102158788
images:
  figure: findings/assets/euclid-dr1-m81-dws1-ultrafaint-dwarf-candidate/fig1_multi_facility_discovery_plate.webp
---

## Summary

We report **`M81-Euclid-dwS1`** (**`Euclid J095054.3+652817`**, `ICRS RA = 147.726293 deg, Dec = +65.471301 deg`; refitted 2D MLE center `147.727108 deg, +65.471631 deg`, `Euclid DR1 Tile 102158788`), an uncataloged compact concentration of resolved stellar-width sources located `3.622 deg` (`229.5 kpc` projected at `3.631 Mpc`) South of M81:

| Evaluated Claim | Independent Audited Grade | Key Quantitative Evidence |
|---|---|---|
| **Compact stellar-width VIS concentration + NISP alignment + union-masked optical excess (Main Candidate Package)** | **`A / E2 / [OBJ]`** | `61` VIS point sources (`Z = 10.32`, `50` survive 6-suspect excision `Z = 8.66`), `2D Exp TS = 166.28` (`6`-hole area-corrected `TS = 110.89`), NISP `Y/J/H` Rank `#1/120` in all 3 tests, WCS union-masked `VIS +4.27` / `HSC g +5.53` / `CFHT r +3.44` |
| **Local Volume `< 4 Mpc` ultra-faint dwarf identification & M81 Group membership** | **`A / E1 / [OBJ]`** | AST-convolved TRGB `I_E,0 = 24.46` (`d_direct = 3.59 Mpc`, `d_diff = 3.22 +/- 0.33 Mpc`); free-slope `dBIC_sm_free = +0.69` (`-1.57` after 6-hole excision) requires HST/JWST HB + lower-RGB CMD & 8m velocities |
| **Conditional M81 faintness-floor benchmark** | **`S / E1 / [OBJ]`** | `M_V = -7.23 +/- 0.21` (internal, paired `g/r` `rho = 0.569`), `r_h,circ = 116.7 +/- 21.2 pc` at `3.631 Mpc`; order vs LVDB `J0954+6821` (`-7.26`, Bell+22 / HST `-7.90`, Gozman+24) & `Euclid LVDw DR1 9` (`-7.31`) unresolved |
| **Residual optical light as unresolved stellar population / Local tile null controls** | `B / E1 / [PHYS]` / `B / E2 / [NULL]` | `25` disjoint controls (`71"` mask) yield `+2.26 / +2.91 / +2.98` (`0/25` skies `>=` target in `r`); `0/20` VIS controls with `+/-12"` interior veto (`1/20` `CTRL_27` without veto), `0/47` MER controls |

## Key Evidence, Precedence, and Honest Limits

1. **Precedence & Attribution:** No published system identification was found across SIMBAD Harvard (`3'`, `0 < 18"`), NED (`0 < 10"`, nearest background galaxy `SDSS J095055.78+652811.2` at `10.66"` explicitly masked), `8/8` valid multi-table VizieR catalogs (`PGC`, `UNGC/LVG`, `ELVES` = `2` rows of `KDG 63`, `SMUDGes V`, `SGA-2020`, `Paudel+23`, `Muller19_CenA` = `3,976` rows, `MATLAS / Habas+2020` Table 1 = `2` rows; `2/2` non-VizieR Chiboucas tables rejected via `#INFO Error`, `4/4` cluster/dust catalogs `ok_zero`), LS DR9/10 (`0 < 10"`, shared `REX` brick source at `11.535"`), frozen LVDB (`940` dwarfs, nearest `Euclid LVDw DR1 9` at `68.60'`; `619` GCs), Nov-Dec 2026 arXiv PDFs (`30` read in receipt + full Dec-2026 listing delta), Zenodo, and SkyDex (all `241/241` Euclid/M81/dwarf Markdown files on `main` through `eefeeee4bc8b` at `2026-12-19 06:06 UTC` plus open PRs independently verified with zero matches, explicitly crediting **Bell et al. 2022**, **Gozman et al. 2024**, **Gatto et al. 2026**, and **Wolk et al. 2026** whose three M81 candidates lie `4.24-7.39 deg` away).
2. **Resolved Stellar-Width Structure & 6-Suspect Excision:** Independent `9x9` Gaussian FWHM fitting on raw Euclid `VIS` pixels separates core (`< 20"`) `0.2101"` from field (`32-65"`) `0.3076"` (`KS p = 4.21e-12`; all valid fits `0.2090"` vs `0.2898"`, `KS p = 6.37e-08`), with `0` `GHOST` (bit 5) pixels and `0.9905` core/outer RMS ratio. Inside `r <= 65.0"` (`N = 174`), displaced multi-start 2D exponential MLE yields `TS = 166.28` (`r_h,circ = 6.63 +/- 1.20"`, `eps = 0.352`, `PA = 37.1 deg`, `shift = 1.70"`). True spherical-cone ESA `MER+SPE(rank 0)+PHZ` identifies `6` unique suspect positions (`3` low-reliability `SPE` in `10"`, `4` `z ~ 0.30-0.40` `PHZ` in `18"`, `1` overlap; conditional Fisher `p = 0.0814`, keeping background-group projection as an explicit rival). Excising all `6` `1.0"` discs removes `11` sources, leaving **`50` resolved point sources (`Z = 8.66`)**, area-corrected 2D exponential **`TS = 110.89` (`r_h,circ = 7.68"`)**, and Rank **`#1/120`** in all three NISP bands (`Y/J/H = +10.62/+9.75/+7.92`, and `+11.68/+10.70/+9.07` with sky-fixed 6-hole pixel veto).
3. **Multi-Facility WCS Union-Masked Optical Excess:** Using exact per-band WCS pixel projections (`6/6` suspect holes covered in all 3 bands) with symmetric `[-8, +15]` MAD clipping, the union of the `6` suspect holes, all `VIS` point-source maxima, and `SDSS J095055.78+652811.2` (`10.66"`) retains strong optical excess across `16` ring controls (`VIS = +4.266`, `Subaru HSC g = +5.533`, `CFHT MegaCam r = +3.443`; `PS1 i` marginal at `+2.11`) and remains positive across `25` non-overlapping sky apertures with a `71"` extended mask catalog (`VIS = +2.255`, `HSC g = +2.907`, `CFHT r = +2.980`; `0/25` skies `>=` target in `r`).
4. **Empirical PSF ASTs, TRGB & Honest `E1` Distance Scope:** `6` isolated in-footprint stars build empirical `VIS` and `H` PSF templates (zero Gaussian fallback) for `1,200` `VIS` + `1,200` `H` centroid-aligned subpixel-phase ASTs (`100%/100%` at `24.4`, `37%` VIS / `23%` joint at `27.3`). Applying identical AST completeness+scatter convolution to both step and smooth luminosity functions yields `I_E,0 = 24.46` (`dBIC_bg = 117.14`, `dBIC_sm_fix030 = +4.17`, `dBIC_sm_free = +0.69`; post-6-hole excision `dBIC_sm_free = -1.57`; MC false-break calibration `0.7%/15.2%` fixed-0.30, `7.2%/8.6%` free-slope). Symmetric `[0, 0.99]` mixing across `5` per-field-dereddened M81/NGC2976 halo anchors gives `24.72 +/- 0.04` (`M81_E13 = 24.72`, `d_diff = 3.22 +/- 0.33 Mpc`, kept separate from direct `3.59 Mpc`). Distance `< 4 Mpc` and M81 membership remain **`E1`** pending HST/JWST two-band PSF CMD reaching the horizontal branch (`I_0 ~ 28.1`) and 8m-class velocities.
5. **Transparent R3 Audit Disclosures:** Two minor non-scientific discrepancies noted in independent R3 arbitration are disclosed candidly: (i) `make_figures.py` Fig 1H rounds mask centers to integer pixels vs fractional centers in `verify_offline.py`, differing on `115/38,013` (`0.30%`, `3` net boundary pixels, map correlation `r = 0.9980`, contrast `+5.533` vs `+5.573`); (ii) the bundle receipt read `25/241` Euclid/M81/dwarf SkyDex Markdown texts while independent R3 arbitration audited all `241/241` texts plus `main` through `eefeeee4bc8b` and open PRs (`0` hits).

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/euclid-dr1-m81-dws1-ultrafaint-dwarf-candidate/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25407105 (`https://zenodo.org/records/25407105`)
- **Offline Verification:** `PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -W error::RuntimeWarning reproduce_all.py --check-manifest` reproduces all `67/67` files byte-identically (`10/10` adversarial tests passed, zero warnings, zero network access).
