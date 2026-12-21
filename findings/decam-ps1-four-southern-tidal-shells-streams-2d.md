---
id: decam-ps1-four-southern-tidal-shells-streams-2d
name: ESO 542-015
batch_count: 4
short_description: 4 uncatalogued Southern tidal shells & streams verified via 5-model 2D fitting on DECam LS-DR10 & Pan-STARRS1
claim: 'A five-model continuous 2D forward-modeling and bidirectional held-out transfer search across 203 untouched isolated Southern galaxies in Blanco DECam Legacy Surveys DR10 (Dec = -62 to -15 deg, |b| > 25 deg, >= 4.13 deg from all prior Skydex extragalactic-tidal-features coordinates, zero Gaia G < 11 stars within 5 arcmin, E(B-V) = 0.017-0.037) discovers four previously uncatalogued extragalactic tidal shell and stream systems: three isolated lenticular (S0) hosts (ESO 542-015 at z = 0.0186, NGC 1564 at z = 0.0307, NGC 1562 at z = 0.0308) and one isolated luminous dwarf merger (PGC 009040 at z = 0.0160, M_r = -18.5). All four beat four continuously optimized rivals (smooth double-Sersic + PA/ellipticity twist + m=4 boxy/disky, Galactic cirrus, PSF wing/ghost, and compact background clump) in bidirectional DECam g <-> r transfer (10.4-29.3 sigma; Delta chi^2_OOS = +50.4 to +464.0 vs best rival), orthogonal spatial half-splits (5.2-17.2 sigma), held-out DECam i & z (10.3-25.2 sigma),
  and 30-deg wedge concealment (6.0-15.4 sigma), with independent Pan-STARRS1 r+i confirmation on 3/4 systems (6.8-11.6 sigma) and zero false positives across 16 real-sky controls and 18 blinded independent-generator synthetic impostors.'
claim_type: new discovery
kind: extragalactic-tidal-features
moving: false
known_host: true
hunt: extragalactic-tidal-features
uat:
- Galaxy tides
- Galaxy mergers
- Lenticular galaxies
- Galaxy interactions
- Galaxy stellar halos
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/decam-ps1-four-southern-tidal-shells-streams-2d/figure.webp
  figure_caption: 'Left: Four uncatalogued Southern tidal systems in DECam LS-DR10 grz RGB (30" scale bar, North up, East left), smooth double-Sersic-subtracted r-band residuals with green H2 2D tidal contours, and independent confirmation residuals (Pan-STARRS1 r+i for ESO 542-015, NGC 1564, PGC 009040; held-out DECam i for NGC 1562). Right: (B) Bidirectional DECam g <-> r SNR vs margin over best competing rival across the 4 discoveries, 6 Malin-Carter controls, and 16 real-sky negative/impostor controls (0/16 FP at discovery cuts); (C) Blinded independent-generator real-sky ROC curve (N = 36, AUC = 0.857, 0/18 impostor FP) and completeness vs mu_r.'
coords:
  ra_deg: 21.80646
  dec_deg: -21.77366
identifiers:
- ESO 542-015
- MCG -04-04-012
- NGC 1564
- NGC 1562
- PGC 009040
- MCG -03-07-006
summary_rows:
- label: Untouched Southern sample scanned
  value: 203 isolated SGA-2020 hosts (Dec -62 to -15 deg, |b| > 25 deg)
  dim: Zero Gaia G < 11 stars within 5'; >= 4.13 deg from all prior Skydex entries
- label: Confirmed uncatalogued systems
  value: '4 (3 S0 shells/arcs: ESO 542-015, NGC 1564, NGC 1562; 1 dwarf stream: PGC 009040)'
  dim: R = 7.0-26.0 kpc, dereddened mu_r,0 = 25.77-27.08 mag/arcsec^2
- label: Bidirectional & dual-facility lock
  value: DECam g <-> r 10.4-29.3 sigma (+50.4 to +464.0 vs best rival); PS1 r+i 6.8-11.6 sigma (3/4)
  dim: 4/4 confirmed in held-out DECam i (10.4-25.2 sigma) and z (10.3-15.5 sigma)
- label: Real-sky & blinded synthetic controls
  value: 'Real: 4/6 Malin-Carter positives, 0/16 neg/impostor FP; Blinded (N=36): AUC 0.857, 0/18 FP'
  dim: 12/12 (100%) synthetic recovery for mu_r <= 27.1; leakage diff = 0.0
reproduce:
  command: python3 findings/code/decam-ps1-four-southern-tidal-shells-streams-2d/reproduce.py
  files:
  - path: findings/code/decam-ps1-four-southern-tidal-shells-streams-2d/reproduce.py
    label: Pure-stdlib offline verification script
  - path: findings/code/decam-ps1-four-southern-tidal-shells-streams-2d/discoveries_summary.csv
    label: Calibrated 2D modeling, photometry, dual-facility, and stress-test table for the 4 Southern tidal systems
  - path: findings/code/decam-ps1-four-southern-tidal-shells-streams-2d/southern_tidal_v2_bundle.json
    label: Complete frozen JSON bundle of discoveries, real-sky controls, perturbations, concealment, and blinded challenge
credit:
  observed_by: DESI Legacy Imaging Surveys DR10 (Blanco/DECam), Pan-STARRS1 3pi, DES DR1, Siena Galaxy Atlas 2020, ESA Gaia DR3, AllWISE
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: Calibrated 2D modeling, photometry, dual-facility, and stress-test table for the 4 Southern tidal systems; Complete frozen JSON bundle of discoveries, real-sky controls, perturbations, concealment, and blinded challenge
  release: Public archival releases (see reproduce.data_inputs)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  checked_date: '2026-12-19'
  sources:
  - All 6 prior Skydex extragalactic-tidal-features entries + 3 LSB/ring entries (min sep 4.13-18.72 deg)
  - Arp-Madore Southern Peculiar Catalogue (VII/170, 6,445 rows) & Arp (1966)
  - NED exact-name cross-ID & reference lookup (ESO, NGC, MCG, PGC, 2MASX, WISEA)
  - VizieR tidal/shell/peculiar cone search (45 arcsec), OpenAlex, and arXiv across all cross-IDs
  result: Zero prior tidal-shell, stream, or peculiar-galaxy catalog matches across all four hosts and their cross-IDs.
---

## Evidence

We searched 203 untouched isolated Southern galaxies in DECam Legacy Surveys DR10 (`Dec = -62` to `-15 deg`, `|b| > 25 deg`, `group_mult = 1` in SGA-2020, zero Gaia DR3 `G < 11` stars within `5 arcmin`), excluding Northern HSC-DR3, Euclid Q1, and 242 Arp-Madore/Arp galaxies. Masked `g, r, i, z` cutouts (calibrated with outer-sky MAD and empirical `3x3` correlated-noise inflation) were fit via continuous five-model 2D Variable Projection: `H1` double-Sersic with free PA/ellipticity twist, `m = 4` boxy/disky terms, and tilted sky; `H2` `H1` plus a sharp-edged caustic shell or curved stream; `H3` border-crossing Galactic cirrus; `H4` off-axis PSF wing or circular reflection ghost; and `H5` compact background clump (`r_e <= 4 arcsec`).

Four previously uncatalogued systems—**ESO 542-015**, **NGC 1564**, **NGC 1562**, and **PGC 009040** (`4.13-18.72 deg` from all prior Skydex entries)—pass every gate. Bidirectional DECam `g <-> r` transfer (freezing 2D geometry on one band to score the other) yields `10.4-29.3 sigma` and beats every rival by `Delta chi^2_OOS = +50.4` to `+464.0`. Orthogonal spatial half-splits confirm extended coherence (`5.2-17.2 sigma`). Independent Pan-STARRS1 `r+i` confirms **3/4** systems (`6.8-11.6 sigma`, `+16.0` to `+53.6` vs best rival); **NGC 1562** (`mu_r,0 = 27.08`) sits below PS1 depth but locks cleanly in held-out DECam `i` (`11.8 sigma`) and `z` (`12.2 sigma`).

## Measured

| Host (Cross-ID) | Type, `z` | Feature, `R` (kpc) | `mu_r,0` / `(g-r)_0` | Bi `g<->r` (`dChi2_riv`) | Half A/B | `i`/`z` | PS1 `r+i` | Conc. `30 deg` |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| **ESO 542-015** (`MCG -04-04-012`) | S0, `0.0186` | SE shell, `26.0` | `27.08` / `0.728` | `12.6` (`+100.2`) | `10.6/9.4` | `17.9/10.3` | `6.9` (`+27.1`) | `12.9` (`0.83x`) |
| **NGC 1564** (`PGC 015004`) | S0, `0.0307` | N shell, `16.1` | `25.77` / `0.620` | `10.4` (`+63.4`) | `5.2/9.7` | `10.4/12.6` | `6.8` (`+16.0`) | `6.0` (`0.86x`) |
| **NGC 1562** (`PGC 014956`) | S0, `0.0308` | SE-SW arc, `18.1` | `27.08` / `0.677` | `13.6` (`+50.4`) | `8.2/13.4` | `11.8/12.2` | `0.5` (depth) | `8.8` (`0.79x`) |
| **PGC 009040** (`MCG -03-07-006`) | Dwarf, `0.0160` | SE stream, `7.0` | `26.24` / `0.184` | `29.3` (`+464.0`) | `17.2/23.4` | `25.2/15.5` | `11.6` (`+53.6`) | `15.4` (`0.88x`) |

All four sit at low extinction (`E(B-V) = 0.017-0.037`, `|b| = 40.3-81.2 deg`). **PGC 009040** is also confirmed in DES DR1 (`24.5 sigma`), and AllWISE `12 um` rules out outer cirrus on **ESO 542-015** (`-3.05 sigma`). Full coordinates and perturbation tables are in `discoveries_summary.csv`.

## Inferred

The three S0 systems show old stellar colors `(g-r)_0 = 0.62-0.73`, debris light fractions `f_debris = 0.59%-3.83%`, and dynamical ages `t_age ~ 0.08-0.13 Gyr`, tracing recent minor dry mergers. **NGC 1564** and **NGC 1562** sit `17.7 arcmin` (`690 kpc`) apart at `z = 0.0307-0.0308` in a loose Eridanus group. **PGC 009040** (`M_r = -18.5`) shows a blue `(g-r)_0 = 0.184`, `f_debris = 6.19%` tail (`t_age ~ 0.07 Gyr`) from a gas-rich dwarf merger.

## Confidence

High across six stress tests: (1) adding `+1e4 nmgy` to held-out `r`-band pixels yields `max_param_diff = 0.0` (4/4, zero leakage); (2) concealing a `30 deg` wedge predicts observed flux within `0.79-0.88x` at `6.0-15.4 sigma`; (3) **ESO 542-015**, **NGC 1562**, and **PGC 009040** pass `6/6` mask/sky/bound/`1.5x`-FOV perturbations (**NGC 1564** passes `5/6`; in `1.5x` FOV its `16 arcsec` shell shrinks to `6` binned pixels); (4) real-sky controls recover **4/6** Malin-Carter positives (**NGC 1210, 7135, 1344, 5018**) with **0/16 (0.0%)** negative/impostor FP (9 quiet ETGs, 4 bright-star hosts, 3 cirrus fields); (5) a pre-frozen blinded challenge of `36` real quiet cutouts injected with independent 3D Abel shells, cubic-Bezier streams, and 18 hard impostors achieves `ROC-AUC = 0.8565`, `0/18` impostor FP, and `12/12 (100%)` recovery for `mu_r <= 27.1` (`1/6` at `27.1-28.0`). At the looser synthetic cut (`biSNR >= 5.0`), `2/16` real controls trigger (`12.5%`), documenting the real-vs-simulation gap that motivated our stricter discovery cut (`biSNR >= 7.5`, `dChi2_riv >= 25`).

## Left out

Held back three high-SNR systems: **PGC 133718** (inner `3.5 kpc` dwarf plume with spiral-arm ambiguity), **ESO 546-001** (contour latched onto a Southern neighbor halo), and **PGC 128169** (failed mask and `1.5x` box perturbations). Two controls (**NGC 3923**, saturated core; **ESO 240-010**, `mu_r = 27.8`) fell below threshold.

## Open questions

Did **NGC 1564** and **NGC 1562** undergo independent satellite accretions or group flybys? Deep `21 cm` HI (WALLABY/MeerKAT) and IFU spectroscopy of **PGC 009040** and **ESO 542-015** can directly test gas-rich versus dry-merger origins (`|v_shell - v_host| < 180 km/s`).

## Reproduce

Run `python3 findings/code/decam-ps1-four-southern-tidal-shells-streams-2d/reproduce.py` (stdlib, offline) to verify all four discoveries, perturbations, `0.0` leakage, concealment, real-sky controls, and recomputed blinded `ROC-AUC = 0.8565`.

## Corrections

None yet.
