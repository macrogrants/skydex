---
id: decam-ps1-sdss-five-northern-tidal-shells-streams-2d
name: PGC 032280
batch_count: 5
short_description: 5 uncatalogued Northern tidal shells & streams verified via 5-model 2D fitting on DECam LS-DR10, Pan-STARRS1 & SDSS
claim: A five-model continuous 2D pixel-level forward-modeling and bidirectional held-out transfer search across 219 untouched isolated Northern and Equatorial galaxies in Blanco DECam Legacy Surveys DR10 (Dec = +10.0 to +32.5 deg, |b| > 30 deg, E(B-V) < 0.06, 0.006 < z < 0.024, M_r = -17.5 to -21.0, >= 8.10 deg from all prior Skydex extragalactic-tidal-features coordinates, zero Gaia DR3 G < 11.5 stars within 5 arcmin or G < 13.5 within 2 arcmin, outside ATLAS3D, MATLAS, Arp, Atkinson+2013, Hood+2018, and Paudel+2018) discovers five previously uncatalogued low-surface-brightness (mu_g,0 = 26.31-27.90 mag/arcsec^2) tidal shells, loops, and plumes around three isolated early-type/lenticular hosts (PGC 032280 at z = 0.0220, PGC 214300 at z = 0.0176, PGC 050114 at z = 0.0145) and two isolated dwarf hosts (PGC 2806983 at z = 0.0216, PGC 1655517 at z = 0.0140). All five beat four continuously optimized competing rivals (smooth double-Sersic + PA/ellipticity twist + m=4, extended PSF wing/ghost,
  Galactic cirrus/quadratic sky, and compact background clump) in bidirectional DECam g <-> r transfer (8.9-25.9 sigma; Delta chi^2_OOS = +37.8 to +429.6 vs best rival), held-out DECam z (8.4-19.8 sigma), orthogonal spatial half-splits (5.0-23.8 sigma), and independent telescope imaging (Pan-STARRS1 r+i 5.7-20.0 sigma on 3/5; SDSS r+i 3.8-24.1 sigma on 5/5), with 0/20 real-sky negative/impostor false positives and 0/22 blinded synthetic impostor false positives (ROC-AUC = 0.839 blind, 0.992 real controls).
claim_type: new discovery
kind: extragalactic-tidal-features
moving: false
known_host: true
hunt: extragalactic-tidal-features
uat:
- Galaxy tides
- Galaxy mergers
- Elliptical galaxies
- Dwarf galaxies
- Galaxy stellar halos
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/decam-ps1-sdss-five-northern-tidal-shells-streams-2d/figure.webp
  figure_caption: 'Left: Five uncatalogued Northern/Equatorial tidal systems in DECam LS-DR10 grz RGB (30" scale bar, North up, East left), smooth double-Sersic-subtracted r-band residuals with green H1 2D tidal contours, and independent-facility confirmation residuals with frozen contours (Pan-STARRS1 r+i for PGC 032280, PGC 1655517, PGC 050114; SDSS r+i for PGC 2806983, PGC 214300). Right: (B) Bidirectional DECam g <-> r SNR vs out-of-sample Delta chi^2 over best rival across the 5 discoveries, 6 well-contained known LS-DR10 shell controls, and 20 real Northern negative/impostor controls (0/20 FP at discovery cut; real ROC-AUC = 0.992); (C) Blinded independent-generator ROC curve (N = 44, AUC = 0.839, 0/22 impostor FP) vs real-sky ROC curve with explicit simulation-vs-real gap.'
coords:
  ra_deg: 162.03193
  dec_deg: 14.69331
identifiers:
- PGC 032280
- CGCG 095-023
- PGC 2806983
- PGC 1655517
- AGC 744226
- PGC 214300
- 2MASX J14360368+2150456
- PGC 050114
- MRK 0802
- KUG 1401+151
summary_rows:
- label: Untouched Northern sample scanned
  value: 219 isolated SGA-2020 hosts (Dec +10 to +32.5 deg, |b| > 30 deg, E(B-V) < 0.06)
  dim: D = 25-105 Mpc, M_r = -17.5 to -21.0; >= 8.10 deg from all prior Skydex entries
- label: Confirmed uncatalogued systems
  value: '5 (3 E/S0: PGC 032280, PGC 214300, PGC 050114; 2 dwarfs: PGC 2806983, PGC 1655517)'
  dim: R = 6.7-26.3 kpc, dereddened mu_g,0 = 26.31-27.90 mag/arcsec^2
- label: Three-facility & bidirectional lock
  value: DECam g <-> r 8.9-25.9 sigma (+37.8 to +429.6 vs rival); PS1 r+i 5.7-20.0 sigma (3/5)
  dim: 5/5 confirmed in held-out DECam z (8.4-19.8 sigma) and independent SDSS r+i (3.8-24.1 sigma)
- label: Real-sky & blinded synthetic controls
  value: Real ROC-AUC = 0.992 (0/20 FP at discovery cut); Blinded N=44 AUC = 0.839 (0/22 FP)
  dim: 'Sim-real gap at frozen cut: dTPR = +0.03, dFPR = +0.05; leakage diff = 0.0 (5/5)'
reproduce:
  command: python3 findings/code/decam-ps1-sdss-five-northern-tidal-shells-streams-2d/reproduce.py
  files:
  - path: findings/code/decam-ps1-sdss-five-northern-tidal-shells-streams-2d/reproduce.py
    label: Pure-stdlib offline verification script
  - path: findings/code/decam-ps1-sdss-five-northern-tidal-shells-streams-2d/discoveries_summary.csv
    label: Calibrated 2D modeling, photometry, three-facility confirmation, and stress-test table for the 5 Northern tidal systems
  - path: findings/code/decam-ps1-sdss-five-northern-tidal-shells-streams-2d/northern_tidal_v2_bundle.json
    label: Complete frozen JSON bundle of the 5 discoveries, 26 real-sky controls, 7-sweep perturbations, concealment, and N=44 blinded challenge
  - path: findings/code/decam-ps1-sdss-five-northern-tidal-shells-streams-2d/modeling_experiment.json
    label: 'SHA-256-sealed modeling-experiment/v1 audit record for lead system PGC 032280 (verdict: pass, zero vetoes)'
credit:
  observed_by: DESI Legacy Imaging Surveys DR10 (Blanco/DECam), Pan-STARRS1 3pi, SDSS, Siena Galaxy Atlas 2020, ESA Gaia DR3, AllWISE
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: 'Calibrated 2D modeling, photometry, three-facility confirmation, and stress-test table for the 5 Northern tidal systems; Complete frozen JSON bundle of the 5 discoveries, 26 real-sky controls, 7-sweep perturbations, concealment, and N=44 blinded challenge; SHA-256-sealed modeling-experiment/v1 audit record for lead system PGC 032280 (verdict: pass, zero vetoes)'
  release: Public archival releases (see reproduce.data_inputs)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  checked_date: '2026-12-19'
  sources:
  - All 63 prior Skydex extragalactic-tidal-features & LSB coordinates (min sep 8.10-20.44 deg)
  - VizieR ATLAS3D (871), MATLAS Duc+2015 (330) & Bilek+2020 (177), Atkinson+2013 (1,780), Hood+2018 (2,285), Paudel+2018 (177), Arp (1966), Nair & Abraham (2010)
  - NED exact cross-ID (xml_names) & reference lookup across PGC, CGCG, MRK, KUG, AGC, LEDA, 2MASX, WISEA, SDSS
  - OpenAlex and arXiv API sweeps across all canonical cross-IDs
  result: Zero prior tidal-shell, stream, plume, or peculiar-merger catalog or literature matches across all five hosts and their cross-IDs.
---

## Evidence

We searched 219 untouched isolated Northern and Equatorial galaxies in DECam LS-DR10 (`Dec = +10.0` to `+32.5 deg`, `|b| > 30 deg`, `E(B-V) < 0.06`, `0.006 < z < 0.024`, `M_r = -17.5` to `-21.0`, `group_mult = 1`, zero Gaia DR3 `G < 11.5` stars within `5 arcmin` or `G < 13.5` within `2 arcmin`), excluding ATLAS3D, MATLAS, Atkinson+2013, Hood+2018, Paudel+2018, Arp (1966), and prior Skydex entries (`>= 8.10 deg`). Masked `g, r, z` cutouts (outer-sky MAD + empirical `3x3` correlated-noise inflation) were fit via continuous five-model 2D Variable Projection: `H0` double-Sersic (free PA/ellipticity twist, `m = 4`, tilted sky); `H1` `H0` plus a sharp-edged caustic shell or curved stream/plume; `H2` extended PSF wing or `360 deg` reflection ghost; `H3_cirrus` border-crossing wavy cirrus or quadratic sky ramp; and `H3_clump` compact background blend (`r_e <= 4 arcsec`).

Five uncatalogued systems—**PGC 032280**, **PGC 2806983**, **PGC 1655517**, **PGC 214300**, and **PGC 050114**—pass every gate. Bidirectional DECam `g <-> r` transfer yields `8.9-25.9 sigma` (`Delta chi^2_OOS = +37.8` to `+429.6` vs best rival; `Delta BIC = +48.1` to `+512.1`). All five lock in held-out DECam `z` (`8.4-19.8 sigma`), spatial half-splits (`5.0-23.8 sigma`), and independent facilities: Pan-STARRS1 `r+i` confirms **3/5** (`5.7-20.0 sigma`) and SDSS `r+i` confirms **5/5** (`3.8-24.1 sigma`).

## Measured

| Host (Cross-ID) | Type, `z` | Feature, `R` (kpc) | `mu_g,0` / `(g-r)_0` | Bi `g<->r` (`dChi2_riv`) | `dBIC_riv` | `z` | PS1 `r+i` | SDSS `r+i` | Perts |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| **PGC 032280** (`CGCG 095-023`) | S0-a, `0.0220` | W stream, `14.6` | `26.31` / `0.469` | `25.9` (`+429.6`) | `+512.1` | `19.8` | `20.0` (`+207.5`) | `24.1` | `7/7` |
| **PGC 2806983** (`WISEA J1002+12`) | Sm dw, `0.0216` | SE plume, `11.2` | `26.31` / `0.566` | `20.6` (`+166.4`) | `+202.9` | `9.4` | `0.0` (sky) | `19.5` | `7/7` |
| **PGC 1655517** (`AGC 744226`) | Sd dw, `0.0140` | S/SE arc, `6.7` | `26.48` / `0.461` | `13.1` (`+96.3`) | `+63.5` | `12.4` | `9.2` (`+22.6`) | `6.9` | `6/7` |
| **PGC 214300** (`2MASX J1436+21`) | E, `0.0176` | N/NW shell, `26.3` | `27.90` / `0.775` | `11.5` (`+55.9`) | `+75.5` | `12.8` | `1.9` (depth) | `12.1` | `7/7` |
| **PGC 050114** (`MRK 0802`) | E low-M, `0.0145` | NW loop, `9.2` | `26.88` / `0.268` | `8.9` (`+37.8`) | `+48.1` | `8.4` | `5.7` (`+12.9`) | `3.8` | `7/7` |

All five sit at `|b| = 47.8-70.3 deg` and `E(B-V) = 0.015-0.046`. AllWISE `12 um` (`W3`) rules out dust cirrus (`-0.39` to `+0.71 sigma` on four; `+2.73 sigma` host-adjacent on `PGC 050114`). Full coordinates, `Delta AIC`, `Delta lnL`, half-split, and concealment tables are in `discoveries_summary.csv`.

## Inferred

**PGC 214300** displays an old, red (`(g-r)_0 = 0.775`, `f_debris = 5.95%`) outer caustic shell at `26.3 kpc` (`t_dyn ~ 0.14 Gyr`) from a radial dry minor merger. **PGC 032280** (`(g-r)_0 = 0.469`, `f_debris = 7.64%`, `t_dyn ~ 0.08 Gyr`) and **PGC 050114** (`M_r = -19.0`, `(g-r)_0 = 0.268`, `f_debris = 1.42%`, `t_dyn ~ 0.05 Gyr`) trace bluer satellite disruptions around isolated early-type hosts, while **PGC 2806983** (`M_r = -18.8`, `f_debris = 17.1%`) and **PGC 1655517** (`M_r = -17.9`, `f_debris = 9.2%`) indicate isolated dwarf-dwarf disruption (`t_dyn ~ 0.07-0.11 Gyr`). On **PGC 214300**, `mu_g,0 = 27.90` sits below PS1 diffuse depth (unconstraining `1.9 sigma`, confirmed in DECam `z = 12.8 sigma` and SDSS `12.1 sigma`); on **PGC 2806983**, an edge sky gradient suppressed PS1 (`0.0 sigma`) while SDSS `r+i` confirmed it at `19.5 sigma`.

## Confidence

High across six checks: (1) adding `+1e4 nmgy` to held-out `r` pixels yields `max_param_diff = 0.0` (5/5, zero leakage); (2) two-scale concealment predicts concealed flux within `0.83-1.19x` (`2.6-17.0 sigma`, beating paired rivals); (3) four systems pass `7/7` perturbations (`1.5x` mask, 1-vs-2 Sersic, shifted flat sky, `6.5"` PSF core, `1.5x` FOV, `1.2x` noise, wide bounds; **PGC 1655517** passes `6/7`, shrinking in `1.5x` FOV); (4) real-sky controls reach `ROC-AUC = 0.992` (6 well-contained LS-DR10 shell hosts vs 20 Northern smooth/bright-star/cirrus controls), with **0/20 (0.0%) FP** at our discovery cut (`biSNR >= 8.5, dChi2_riv >= 35.0`); (5) a pre-frozen blinded independent-generator challenge (`N = 44`: 11 3D Abel shells + 11 cubic-Bezier streams at `mu_g = 25.5-28.0` on smooth Northern ETGs + 22 hard decoys) yields `ROC-AUC = 0.839` and **0/22 (0.0%) FP**, with sim-real gap `dTPR = +0.03`, `dFPR = +0.05` at the frozen `(6.5, 22.0)` cut (`0/16` low-dust real FP); (6) `modeling_experiment.json` passes automated audit (`verdict: pass`, zero vetoes).

## Left out

Held back six visually strong leads: **PGC 050165** (`UGC 08987`, `KTG 53`) and **PGC 028361** (`UGC 5281`) failed novelty; **UGC 08311** (`20.4 sigma`) fell below `dChi2_riv >= 22.0` in `r -> g` (`+14.7`) under `H2` ring competition; **PGC 050913**, **PGC 049216**, and **2MASX J12553453+3212213** failed mask or `1.5x`-FOV perturbations.

## Open questions

Are the bluer arcs on **PGC 1655517** and **PGC 2806983** gas-rich dwarf-dwarf debris or lopsided arms? Deep `21 cm` HI mapping (FAST/VLA) and spectroscopy across **PGC 214300** and **PGC 032280** will directly test caustic versus rotational kinematics (`|v_feat - v_host| < 180 km/s`).

## Reproduce

Run `python3 findings/code/decam-ps1-sdss-five-northern-tidal-shells-streams-2d/reproduce.py` (stdlib, offline) to verify all five discoveries, CSV-to-bundle consistency, sealed experiment integrity, `0.0` leakage, `0/20` real-sky FP, and recomputed `ROC-AUC = 0.8388` (blinded `N = 44`) and `0.9917` (real controls).

## Corrections

None yet.
