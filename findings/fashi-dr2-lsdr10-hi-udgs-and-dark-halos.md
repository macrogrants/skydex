---
id: fashi-dr2-lsdr10-hi-udgs-and-dark-halos
name: FASHI J022428.80+235541.1 + 3 Isolated FASHI DR2 HI-Bearing UDGs & 5 Starless Dark-Halo Candidates
batch_count: 9
short_description: Four dual-facility isolated FASHI DR2 HI UDGs/LSB dwarfs and five radio-quiet starless HI dark-halo candidates
claim: Continuous four-hypothesis 2D optical modelling of 156,411 FASHI DR2 21-cm sources (strictly disjoint from FASHI DR1, ALFALFA, and HIPASS) in DECam LS-DR10 and Pan-STARRS1 DR2 uncovers 4 isolated HI-bearing UDGs/LSB dwarfs (led by giant face-on UDG FASHI J022428.80+235541.1, r_eff=5.70 kpc, mu_0,g0=24.51, bidirectional g<->r OOS 11.2-41.4 sigma, PS1 5.5-18.6 sigma, 6/6 perturbation-invariant, 0.0 leakage) and 5 radio-quiet starless dark-halo candidates (0 mJy NVSS/FIRST <3', forward-modelled mu_0,50%=26.36-28.19, M_HI/L_g > 25-174).
claim_type: new discovery
status: candidate
kind: hi-dark-galaxy-and-udg-census
topic: extragalactic
moving: false
hunt: hi-dark-galaxies
uat:
- Low surface brightness galaxies
- H I line emission
- Neutral hydrogen clouds
- Galaxy dark matter halos
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/fashi-dr2-lsdr10-hi-udgs-and-dark-halos/figure.webp
  figure_caption: 'Top: Native 0.262 arcsec/px DECam LS-DR10 RGB zooms (65 arcsec) of the 4 newly resolved isolated FASHI DR2 HI-bearing UDGs and LSB dwarf with 1 r_eff green Sersic ellipses, cyan FAST HI centroids, and independent Pan-STARRS1 g/r OOS confirmation badges. Middle: 3.0 arcmin masked smoothed LS-DR10 g-band fields with 45 arcsec HI uncertainty (cyan dashed) and 87 arcsec FAST beam (amber dotted) circles for the 5 radio-quiet starless dark-halo candidates. Bottom: Bidirectional g<->r OOS separation against real controls (A), M_HI/L_g vs surface brightness and 50% injection limits (B), and forward-modelled raw-frame injection completeness on lead dark halo FASHI J020836.23-103006.0 with benchmark summaries (C).'
coords:
  ra_deg: 36.120844
  dec_deg: 23.925941
identifiers:
- FASHI J022428.80+235541.1
- FASHI J022054.51+085028.5
- FASHI J112826.07+235853.9
- FASHI J122412.11-081516.3
- FASHI J020836.23-103006.0
- FASHI J103555.24-091617.6
- FASHI J095135.74-051842.3
- FASHI J163400.61+085138.2
- FASHI J021718.17+093239.2
summary_rows:
- label: novel udgs
  value: 4 isolated FASHI DR2 HI UDGs/LSB (r_eff=1.06-5.70 kpc, mu_0,g0=24.26-25.64, 6/6 pert, PS1 verified)
- label: lead udg
  value: FASHI J022428.80+235541.1 (r_eff=5.70 kpc, W50=29.3 km/s, OOS 41.4/22.1/33.4s, PS1 10.8/11.5s)
- label: starless halos
  value: 5 radio-quiet starless dark halos (0 mJy NVSS/FIRST <3', mu_0,50%=26.36-28.19, M_HI/L_g>25-174)
- label: blind benchmarks
  value: 12/20 blind synth (10/11 mu_0<=26.2, 0/20 hard-impostor FP, AUC=0.928); 7/8 real pos, 1/7 neg (0.964)
- label: leakage audit
  value: 0.0 bit-exact leakage across 23 folds; modeling audit PASS (0 vetoes, 2-radius concealment stable)
reproduce:
  command: python3 findings/code/fashi-dr2-lsdr10-hi-udgs-and-dark-halos/reproduce.py
  files:
  - path: findings/code/fashi-dr2-lsdr10-hi-udgs-and-dark-halos/reproduce.py
    label: Pure-stdlib offline verifier checking all 9 catalog entries, bidirectional OOS and PS1 thresholds, 6/6 perturbations, 0.0 leakage, 2-radius concealment, and SHA-256 commitments.
  - path: findings/code/fashi-dr2-lsdr10-hi-udgs-and-dark-halos/catalog.csv
    label: Complete 9-object catalog (4 dual-facility isolated HI-bearing UDGs/LSB dwarf + 5 radio-quiet starless dark-halo candidates).
  - path: findings/code/fashi-dr2-lsdr10-hi-udgs-and-dark-halos/benchmarks.json
    label: Search funnel, 15-field real-sky control calibration, 40-field blinded challenge + sim-real gap, PS1 transfer, 2-radius concealment, and forward injection curves.
  - path: findings/code/fashi-dr2-lsdr10-hi-udgs-and-dark-halos/blind_predictions_frozen.json
    label: SHA-256 frozen pre-unblinding predictions for the 40-field independent-generator synthetic challenge.
  - path: findings/code/fashi-dr2-lsdr10-hi-udgs-and-dark-halos/modeling_experiment.json
    label: SHA-256 sealed modeling-experiment/v1 bundle passing the modeling audit gate with 0 vetoes.
  data_inputs: FASHI DR2 Table 2 (156,411 sources), DECam LS-DR10 g,r,z FITS cutouts (0.786 arcsec/px and native 0.262 arcsec/px), Pan-STARRS1 DR2 g,r cutouts, IRSA SF11 dust, VizieR (HyperLEDA, NVSS, FIRST, VLASS, RACS, TGSS, AllWISE, Gaia DR3, GLADE+, SMUDGes), NED.
credit:
  observed_by: FAST FASHI DR2 (Zhang et al. 2026), DESI Legacy Imaging Surveys DR10, Pan-STARRS1 DR2, NVSS, FIRST, VLASS, RACS, TGSS, AllWISE; FASHI Team (Zhang et al. 2026), DESI Legacy Surveys Team, Pan-STARRS1 Collaboration
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: FASHI DR2 (156
  release: FASHI DR2 (156,411 HI sources, Zhang+26), DECam LS-DR10, Pan-STARRS1 DR2, SGA-2020, HECATE v1.1, 2MRS, HyperLEDA, SIMBAD, NED, NVSS, FIRST, VLASS, RACS, TGSS
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  sources: FASHI DR1 (41,741), ALFALFA alpha.100 (31,502), HIPASS HICAT+NHICAT (5,317), SGA-2020, HECATE v1.1, 2MRS, HyperLEDA PGC, GLADE+, SMUDGes V, Greco+18, SIMBAD, wide-field NED (14'-25'), OpenAlex, arXiv, NVSS/FIRST/VLASS/RACS/TGSS, AllWISE, and all prior Skydex hi-dark-galaxies submissions
  result: 0 overlap with FASHI DR1, ALFALFA, HIPASS (>5 arcmin clear) or any prior Skydex HI target (>10 arcmin clear); all 9 targets have 0 NED objects within 35 arcsec, 0 NED 3D spectroscopic neighbors within 500 km/s, 0 OpenAlex/arXiv hits, and 0 SGA/HECATE/2MRS/PGC/SIMBAD/SMUDGes/Greco+18 entries. Faint uncataloged AllWISE W1=15.26-17.49 (ex=0) point-source entries within 0.6-4.0 arcsec of the 4 Class A optical centroids are explicitly credited as confirming MIR light.
---

## Evidence

Screening `156,411` FASHI DR2 21-cm sources (excluding FASHI DR1, ALFALFA, HIPASS `< 5'` and prior Skydex targets `< 10'`) leaves `80,761` untouched detections. Enforcing `|b| > 20 deg`, `v_opt = 500-12,000 km/s`, DECam Dec `-14` to `+32 deg`, clean profiles (`SNR >= 8`, `rms <= 1.25 mJy`, `F_peak/rms >= 4`, `W_50 = 18-250 km/s`, `W_20/W_50 <= 2.6`), zero SGA/HECATE/2MRS/SIMBAD galaxies `< 3'`, and 3D isolation `> 500 kpc` (`|dv| < 300 km/s`) yields `1,589` isolated sources (`938` with `|b| >= 30 deg`, `SNR >= 9.5`, zero PGC `< 2'`). Pixel-level LS-DR10 `g, r, z` prescreening (`380` `3.35'` cutouts) and multi-wavelength vetting (`60` beams across NVSS/FIRST/VLASS/RACS/TGSS, Gaia, AllWISE, GLADE+, SMUDGes, SF11 `E(B-V) <= 0.10`, NED) isolated `23` pristine fields.

With single-band compact masking and 36-aperture correlated-sky noise scaling (`f_corr`), we fit four continuous 2D models (`H0` dark sky, `H1` Sersic `r_eff = 3"-45"`, `H2` compact dwarf `<= 2.5"`, `H3` quadratic cirrus/star wing). All `23` corrupt-hidden-data tests (`+1e9` withheld band) yield `0.0` leakage. On `15` real-sky controls, bidirectional transfer recovers `7/8` (`87.5%`) real FASHI DR2 Leisman+17 UDGs vs `1/7` (`14.3%`) real negatives (`0/5` blank, `0/1` satellite trail, `1/1` high-dust `E(B-V)=0.265`; `AUC = 0.964`). On a `40`-field blinded independent-generator challenge (clumpy disks + H II knots on real LS-DR10 cutouts, frozen before unblinding), recovery is `12/20` (`10/11` `mu_0,g <= 26.2`) with `0/20` hard-impostor FPs (`0/8` blank, `0/4` compact, `0/4` cirrus, `0/4` single-band; `AUC = 0.928`, sim-vs-real FPR gap `+0.143`).

## Measured

### Class A — Four Isolated FASHI DR2 HI-Bearing UDGs & LSB Dwarf (`6/6` Perturbation-Invariant)

| Target (`FASHI DR2`) | Opt RA, Dec | `D` / `W50` / `log M_HI` | OOS `(g->r, r->g, g->z)` | `dpos` / PS1 `(g,r)` | `r_eff` (`"`, kpc) | `mu_0,g0` / `(g-r)_0` | `M_HI/L_g` / Iso (kpc) |
|---|---|---|---:|---:|---|---:|---|
| **`J022428.80+235541.1`** | `36.1208, +23.9259` | `136.6` / `29.3` / `9.30` | `41.4, 22.1, 33.4` | `0.22"` / `10.8, 11.5` | `8.61"` (`5.70`) | `24.51` / `+0.37` | `2.1` / `911` (lead giant UDG) |
| **`J022054.51+085028.5`** | `35.2284, +8.8378` | `117.9` / `105.5` / `9.27` | `21.6, 26.9, 17.8` | `0.38"` / `18.6, 7.3` | `8.61"` (`4.92`) | `24.26` / `+0.29` | `2.1` / `1,021` (nucleated UDG) |
| **`J112826.07+235853.9`** | `172.1139, +23.9791` | `109.7` / `42.9` / `8.88` | `16.0, 11.2, 9.1` | `0.91"` / `5.5, 9.8` | `8.77"` (`4.66`) | `25.21` / `+0.81` | `3.5` / `696` (ghostly UDG) |
| **`J122412.11-081516.3`** | `186.0506, -8.2554` | `18.7` / `33.7` / `7.35` | `15.6, 25.5, 19.6` | `1.39"` / `3.3, 18.4` | `11.72"` (`1.06`) | `25.64` / `+0.46` | `2.4` / `532` (19 Mpc LSB) |

### Class B — Five Isolated, Radio-Quiet Starless FASHI DR2 Dark-Halo Candidates

| Target (`FASHI DR2`) | HI RA, Dec | `D` / `W50` / `SNR` | `log M_HI` | OOS `(g->r, r->g)` | `mu_3s(10")` / `mu_0,50%` | `M_HI/L_g` (`50%`) | Iso (kpc) & Radio `<3'` |
|---|---|---|---:|---|---:|---:|---|
| **`J020836.23-103006.0`** | `32.1510, -10.5017` | `79.3` / `142.3` / `30.8` | `9.03` | `0.7, 2.8` | `28.96` / `28.19` | `> 173.8` | `1,015`; `0.0 mJy` (5 surveys) |
| **`J103555.24-091617.6`** | `158.9802, -9.2716` | `35.4` / `98.0` / `16.8` | `8.14` | `0.9, -0.6` | `28.17` / `27.33` | `> 51.0` | `624`; `0 mJy` NVSS/FIRST |
| **`J095135.74-051842.3`** | `147.8989, -5.3118` | `157.6` / `138.3` / `17.3` | `9.63` | `1.7, 2.5` | `27.93` / `27.10` | `> 64.7` | `1,249`; `0 mJy` (`14 mJy` `4.6'`) |
| **`J163400.61+085138.2`** | `248.5025, +8.8606` | `132.9` / `37.0` / `17.2` | `9.26` | `1.0, 1.9` | `27.83` / `26.64` | `> 24.8` | `1,569`; `0 mJy` (`4.8 mJy` `>3'`) |
| **`J021718.17+093239.2`** | `34.3257, +9.5442` | `54.4` / `173.3` / `21.6` | `8.84` | `3.1, 2.3` | `27.37` / `26.36` | `> 44.5` | `906`; `0 mJy` (`7.1 mJy` `>3'`) |

## Inferred

FASHI DR2's `0.57 mJy/beam` depth uncovers isolated gas-rich UDGs and nearby ultra-faint dwarfs missed by catalogs, led by face-on giant UDG `J022428.80+235541.1` (`r_eff = 5.70 kpc`, `W_50 = 29.3 km/s`) and `18.7 Mpc` dwarf `J122412.11-081516.3` (`mu_0,g0 = 25.64`). Five isolated, radio-quiet beams remain dark to `50%` disk limits `mu_0,g0 = 26.36-28.19`, led by `J020836.23-103006.0` (`SNR = 30.8`, `M_HI/L_g > 173.8`, zero continuum across five surveys).

## Confidence

High confidence in the four Class A detections: all beat `H0/H2/H3` (`Delta BIC = +71` to `+679`), pass bidirectional LS-DR10 (`11.2-41.4 sigma`) and `g -> z` (`9.1-33.4 sigma`) transfer (`dpos = 0.22"-1.39"`), pass `6/6` perturbations, confirm on Pan-STARRS1 (`5.5-18.6 sigma`), and pass 2-radius (`2.2"-3.3"`) concealed `r`-band recovery (`0.980 -> 0.937` on `J022428`; audit `pass`, `0` vetoes). Candidate confidence on the five Class B halos pending HI synthesis.

## Left out

- **Visual/bound vetoes:** `J011522.54+103744.4` (`r_eff = 45"` bound), `J100011.86+204433.1` (satellite trail), `J022519.57+115053.4` (star wing), and three masked edge-on disks (`J112757.78+274042.3`, `J014701.86+171354.9`, `J122025.51+043520.9`).
- **Caveats:** Native `0.262"/px` imaging reveals a compact red nucleus in `J022054.51+085028.5` (masked by compact masking, residual `n_w = 0.25`); `J112826.07+235853.9`'s `(g-r)_0 = +0.81` may include faint red background knots.

## Open questions

- **VLA / MeerKAT 21-cm synthesis** on the five Class B halos (led by `J020836.23-103006.0` and `35.4 Mpc` `J103555.24-091617.6`) will localize gas to `< 15"` and test single-dish ripples vs `mu_0 > 28.2` dwarfs.
- **HI synthesis and spectroscopy** on `J022428.80+235541.1` and `J122412.11-081516.3` will verify redshift locks and halo masses.

## Reproduce

Run the pure-stdlib offline verification script:

```bash
python3 findings/code/fashi-dr2-lsdr10-hi-udgs-and-dark-halos/reproduce.py
```

## Corrections

- `2026-12-19`: Initial submission.
