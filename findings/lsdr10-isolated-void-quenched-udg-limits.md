---
id: lsdr10-isolated-void-quenched-udg-limits
name: Calibrated Null-Result Upper Limits on Isolated Quenched Field UDGs in 92.56 deg² of LS-DR10 Cosmic Voids
short_description: Calibrated 95% CL upper limits on isolated quenched UDGs across 92.56 deg² of LS-DR10 cosmic voids
claim: A five-hypothesis continuous 2D image-modelling search across 1,481 unique strictly isolated cosmic-void bricks (92.5625 deg², ~7.46M unique / 7.70M nominal Tractor rows, plus 33 blind pixel tiles across 0.2864 deg² yielding 29 positive vs 0 sign-inverted null triggers) in Blanco DECam Legacy Surveys DR10 finds 0 new isolated quenched ultra-diffuse galaxies after auditing all 14 uncatalogued void candidates (5 compact HSB blends, 3 M2 background groups, 3 M0/M1 sky/star-halo wings, 2 masked E/S0 outer halos, 1 M4 tidal tail). Calibrated on 32 real controls (10/12 UDGs recovered, 10/10 at mu_0,g <= 26.0, 0/20 real impostors, ROC AUC = 0.9833), two real isolated/field quenched UDG anchors passing full 7/7 perturbation and 2-radius concealment audits with 0.0 bit-exact leakage (modeling-experiment/v1 audit pass, 0 vetoes), and a 40-stamp pre-unblinding sealed non-Sersic blind challenge (8/8 < 25.5, 10/11 = 90.9% at mu_0,g <= 26.0, 1/8 = 12.5% at 26.2-27.5, 1/20 = 5% FPR, AUC = 0.8200), we place calibrated Poisson 95% CL upper limits of Sigma_95 < 0.0356 deg^-2 and n_95(D < 40/60/80 Mpc) < 5.48e-3 / 1.62e-3 / 6.85e-4 Mpc^-3 for uncatalogued mu_0,g <= 26.0 systems, and Sigma_95 < 0.1679 deg^-2 (n_95(D < 80 Mpc) < 3.23e-3 Mpc^-3) for the total population in 19.625 deg² of virgin SMUDGes=0, DES=0 Southern void sky.
claim_type: null-result
status: verified
kind: ultra-diffuse-galaxy-null-limits
topic: extragalactic
moving: false
hunt: lsb-dwarf-galaxies
uat:
- Low surface brightness galaxies
- Dwarf galaxies
- Voids
- Quenched galaxies
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/lsdr10-isolated-void-quenched-udg-limits/figure.webp
  figure_caption: 'Top: native 67 arcsec DECam LS-DR10 RGB cutouts for two real isolated/field quenched UDG anchors (Hedgehog dw1322m2053 and SMDG 0954046+013225; both pass 7/7 perturbations, 2-radius concealment, and 0.0 leakage) alongside three rejected void impostors (LSV-13 M4 tidal tail with 10 arcmin wide inset showing its parent merging elliptical pair ~2 arcmin West; LSV-08 masked E/S0 outer halo with unmasked mu_1"=19.91; LSV-09 M2 z~0.4 background group). Bottom: (A) 5-model score vs bidirectional transfer across 32 real controls (AUC=0.983) and all 14 vetoed void candidates; (B) 40-stamp blinded completeness plane and LS-DR10 mu_0,g > 26.0 sensitivity wall (including missed real control Zangetsu at mu_0,g=26.50); (C) calibrated Poisson 95% CL volumetric upper limits n_95(D) vs TNG50/ROMULUS25 backsplash predictions and DGSAT I.'
summary_rows:
- label: void footprint
  value: "1,481 unique bricks (92.56 deg², ~7.46M rows; 19.63 deg² virgin SMUDGes=0, DES=0) + 33 pixel tiles (29 pos vs 0 null)"
- label: null result
  value: "0 new isolated quenched UDGs (14/14 uncatalogued candidates vetted and rejected across 5 impostor classes)"
- label: real controls
  value: "10/12 known UDGs (10/10 at mu_0,g<=26.0; 2 missed >26.1), 0/20 real impostors (AUC = 0.9833); 2 anchors 7/7 PASS"
- label: blind completeness
  value: "40-stamp frozen challenge: 8/8 (<25.5), 10/11 (90.9%, <=26.0), 1/8 (12.5%, 26.2-27.5), 1/20 FP (AUC = 0.8200)"
- label: 95% CL upper limits
  value: "Sigma_95 < 0.0356 deg^-2, n_95(80 Mpc) < 6.85e-4 Mpc^-3 (92.56 deg²); < 0.1679 deg^-2 virgin total (mu_0,g<=26.0)"
reproduce:
  command: python3 findings/code/lsdr10-isolated-void-quenched-udg-limits/reproduce.py
  files:
  - path: findings/code/lsdr10-isolated-void-quenched-udg-limits/reproduce.py
    label: Pure-stdlib offline verifier recomputing all 14 candidate rejections, 32 real controls, 40-stamp blind completeness, canonical file commitments, anchor deep audits, and exact Poisson 95% CL limits.
  - path: findings/code/lsdr10-isolated-void-quenched-udg-limits/candidates_14.csv
    label: Complete table of all 14 uncatalogued void candidates (LSV-01 to LSV-14) with 5-model scores, bidirectional transfer, multi-wavelength metrics, unmasked core checks, and exact rejection classes.
  - path: findings/code/lsdr10-isolated-void-quenched-udg-limits/benchmarks_and_limits.json
    label: Deduplicated footprint ledger, 32 real controls, 40-stamp blind challenge truth/predictions and sim-real gap, both anchor deep audits, Wave-2 8-object VizieR dedup proof, and Poisson 95% CL tables.
  - path: findings/code/lsdr10-isolated-void-quenched-udg-limits/blind_predictions_frozen.json
    label: Frozen pre-unblinding predictions for the 40-stamp independent-generator non-Sersic blind challenge.
  - path: findings/code/lsdr10-isolated-void-quenched-udg-limits/modeling_experiment.json
    label: Sealed modeling-experiment/v1 bundle anchored on Hedgehog (dw1322m2053), passing the modeling audit gate with verdict pass, 0 vetoes, and explicit GALEX_AIS_shallow unconstraining-null documentation.
  data_inputs: Blanco DECam Legacy Surveys DR10 g,r,i,z + invvar cutouts and Tractor catalogs, Pan-STARRS1 DR2 gri cutouts, GALEX AIS/MIS NUV, unWISE W1/W3, ALFALFA/HIPASS 21-cm, 2MRS/HECATE, Abell/MCXC/eRASS1/redMaPPer, SIMBAD CfA, and 15 VizieR galaxy catalogs.
credit:
  observed_by: DESI Legacy Imaging Surveys DR10 (Blanco DECam), Pan-STARRS1 DR2, NASA GALEX, unWISE/AllWISE, ESA Gaia DR3, ALFALFA, HIPASS
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent adversarial vetting; not human peer-reviewed)'
data:
  survey: DESI Legacy Surveys DR10 (DECam g,r,i,z)
  release: LS-DR10 Tractor & image stacks, PS1 DR2, GALEX AIS/MIS, unWISE W1/W3, 15 VizieR galaxy/UDG catalogs, SIMBAD CfA
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  sources: SIMBAD CfA TAP (45 arcsec), 15 VizieR CfA catalogs (SMUDGes V/III/I, DES Y3 Tanoglidis+21, Greco+18 HSC, Paudel+23, MATLAS, ELVES, Karachentsev LVG, SGA-2020, HyperLEDA, HECATE, GLADE+, ESO-Uppsala, 6dFGS), Gaia DR3 bright-star masks, and all 7 prior Skydex lsb-dwarf-galaxies submissions
  result: 0.0% spatial overlap with all 7 prior Skydex LSB footprints (nearest >= 0.65 deg; NGC 7793-Euclid-dw1 explicitly masked out). In virgin SMUDGes=0, DES=0 Southern void zone X5_AqrS, an explicit audit of all 8 VizieR-deduplicated raw hits confirms 0/8 belong to any UDG catalog (all are catalogued HSB galaxies in HyperLEDA/GLADE+/6dFGS or tidal fragments). All 14 uncatalogued candidates have 0 SIMBAD/UDG matches and 0 survived 5-model plus visual/core vetting.
---

## Evidence

Quenched ultra-diffuse galaxies (UDGs) far outside massive-halo virial radii—such as `DGSAT I`, `Hedgehog (dw1322m2053)`, and `Zangetsu`—test whether backsplash orbits, early mergers, or internal feedback quench dwarfs in cosmic voids. We searched high-latitude (`|b| > 35°`), low-dust (`E(B-V) <= 0.05`) Legacy Surveys DR10 (LS-DR10) bricks strictly isolated from massive galaxies (`> 1.5 Mpc` projected and `> 2.5 R_vir` from all `M_K < -23`, `D < 140 Mpc` `2MRS + HECATE` hosts) and low-z clusters (`> 1.25°` from `Abell`, `MCXC`, `eRASS1`, `redMaPPer`).

Three search waves scanned `1,526` nominal bricks (`95.38 deg²`, `7.70M` rows). Brick-level auditing caught `45` cross-wave duplicates (`44` `CapS`/`X4_CapPsA`; `1` `X4_CapPsA`/`W3_SGP_West`), leaving **`1,481` unique isolated void bricks (`92.5625 deg²`, `~7.46M` unique rows)**, including **`314` unique bricks (`19.625 deg²`)** in virgin Southern sky (`SMUDGes=0`, `DES Y3=0`; `31.875 deg²` adding unique `DR10Only_Void_CapS`). A `33`-tile (`0.2864 deg²`) blind pixel scan yielded `29` positive vs `0` sign-inverted null triggers.

On native masked `g, r/i, z` cutouts with correlated-sky scaling (`kappa`), we pit `M3_isolated_udg` (`n in [0.35, 2.20]`) against four rivals (`M0_sky`, `M1_cirrus_halo`, `M2_bg_group`, `M4_tidal_shred`) with bidirectional transfer (`g <-> r/i`) and unmasked-core (`mu_1"`) checks. Across `32` real controls, frozen rules recover `10/12` known UDGs (`10/10` at `mu_0,g <= 26.0`, missing only faint `Zangetsu` at `26.50` and `SMDG 0110-4556` at `26.19`) with `0/20` real false positives (`AUC = 0.9833`). On a `40`-stamp pre-unblinding sealed non-Sersic blind challenge, unblinding yields `12/20` overall (`8/8 = 100%` `< 25.5`, `10/11 = 90.9%` `<= 26.0`, `1/8 = 12.5%` `26.2-27.5`), `1/20 = 5%` FPR (`BLIND_39`, curved tidal arc), and `AUC = 0.8200` (SB-matched `<= 26.0` sim-vs-real TPR gap `-0.091`).

## Measured

Deduplication against `15` VizieR catalogs, SIMBAD, and Gaia DR3 left `14` uncatalogued void candidates (`LSV-01` to `LSV-14`). Every candidate failed 5-model, unmasked-core, or wide-field vetting (**`0/14` survived**): `5` compact HSB blends (`LSV-04, 05, 06, 10, 14`; `r_eff = 3.5-4.4"`, `mu_1" = 17.7-21.4`), `3` `M2` background groups (`LSV-01, 03, 09`; `dBIC_g = -36` to `-382`), `3` `M0/M1` sky/star-halo wings (`LSV-02, 11, 12`), `2` masked E/S0 halos (`LSV-07, 08`; initial scores `+7.2, +12.0` overturned by unmasked `mu_1" = 22.16, 19.91`), and `1` `M4` tidal plume (`LSV-13`; `dBIC_i = -126.6`, `OOS = -125.5`, linked in `10'` imaging to a merging elliptical pair `~2'` West).

Both real isolated/field quenched UDG anchors—`Hedgehog (dw1322m2053)` (`S = +14.1`, `r_eff = 15.3"`, `mu_0,g = 24.73`) and `SMDG 0954046+013225` (`S = +21.3`, `r_eff = 7.7"`, `mu_0,g = 24.47`)—pass `7/7` perturbations (`0` bound hits), `4/4` quadrants, `2/2` core and `2/2` halo concealment tests, `0.0` sentinel leakage, and the modeling audit (`verdict: pass`, `0` vetoes). Using exact Poisson `lambda_95 = -ln(0.05) = 2.99573` and blind completeness `C = 10/11` (`mu_0,g <= 26.0`):

| Footprint & Population Scope | Area (`deg²`) | `C_eff` | `Sigma_95` (`deg⁻²`) | `n_95` (`<40 Mpc`) | `n_95` (`<60 Mpc`) | `n_95` (`<80 Mpc`) |
|---|---:|---:|---:|---:|---:|---:|
| **Unique voids (uncat., `mu_0,g<=26.0`)** | `92.5625` | `0.9091` | `< 0.03560` | `< 5.48e-3` | `< 1.62e-3` | `< 6.85e-4` |
| **Unique voids (uncat., `mu_0,g<25.5`)** | `92.5625` | `1.0000` | `< 0.03236` | `< 4.98e-3` | `< 1.48e-3` | `< 6.23e-4` |
| **Virgin `SMUDGes=0, DES=0` (total, `<=26.0`)** | `19.6250` | `0.9091` | `< 0.16791` | `< 2.58e-2` | `< 7.66e-3` | `< 3.23e-3` |
| **Virgin + `CapS` (`<=26.0`)** | `31.8750` | `0.9091` | `< 0.10338` | `< 1.59e-2` | `< 4.71e-3` | `< 1.99e-3` |

## Inferred

In isolated cosmic voids (`> 1.5 Mpc`, `> 2.5 R_vir`), uncatalogued `mu_0,g <= 26.0` quenched UDGs have sky density `< 0.0356 deg⁻²` (`< 10%` of all-environment `SMUDGes V` at `~0.35 deg⁻²`) and abundance `< 6.85e-4 Mpc⁻³` within `80 Mpc`. This bound sits directly above `TNG50` backsplash predictions (`5e-5` to `3e-4 Mpc⁻³` at `1-2.5 R_vir`) and agrees with extreme-void (`> 2.5 R_vir`) `TNG50`/`ROMULUS25` rates (`1e-5` to `1e-4 Mpc⁻³`) and `DGSAT I` rarity (`~10⁻⁵ Mpc⁻³`).

## Confidence

High confidence for `mu_0,g <= 26.0`: `10/10` real-control recovery, `10/11` pre-unblinding blind completeness, `0` missed UDGs across visual inspection of all `14/14` candidates, exact brick deduplication (`45` removed), and Wave-2 VizieR verification (`0/8` deduplicated hits in `X5_AqrS` are UDG catalog objects) eliminate optimistic area or catalog-filtering bias.

## Left out

- **LS-DR10 sensitivity wall (`mu_0,g > 26.0`):** Blind (`1/8 = 12.5%` at `26.2-27.5`) and real-control tests (`Zangetsu` at `26.50` missed) confirm LS-DR10 cannot constrain ultra-faint `Zangetsu` analogs.
- **Shallow GALEX AIS:** `GALEX AIS` (`m_lim ~ 20.7-21.6` NUV; `DGSAT I` `SNR = 1.82`) cannot prove quiescence for faint UDGs and is logged as an unconstraining null channel.

## Open questions

- **Euclid Wide & Rubin LSST (`mu_0,g ~ 27-28`)** over `> 1,000 deg²` of cosmic voids are needed to reach `n_95 ~ 10⁻⁵ Mpc⁻³` and probe the `Zangetsu` (`mu_0,g > 26.2`) regime.
- **Deep NUV/H-alpha or MeerKAT/WALLABY 21-cm** follow-up will separate truly quenched systems from gas-rich dwarfs once deeper candidates emerge.

## Reproduce

```bash
python3 findings/code/lsdr10-isolated-void-quenched-udg-limits/reproduce.py
```

## Corrections

- `2026-12-19`: Initial submission.
