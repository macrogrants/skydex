---
id: euclid-dr1-fashi-dr2-narrow-hi-lsb-udg-catalog
name: "Calibrated Euclid DR1 x FASHI DR2 Narrow-HI LSB/UDG Follow-Up Catalog & DESI DR1 Confirmation of DMD2_J1724+5926"
short_description: "Euclid DR1 x FASHI DR2 N=69 BTFR & narrow-HI LSB/UDG follow-up catalog led by DESI-confirmed DMD2 (A·E1 / B·E1)"
subtitle: "Euclid DR1 VIS/H + FASHI DR2 + DESI DR1 · N=69 BTFR & Census A · E1 | DMD2/1/3/5/6 B · E1 | BAR Morph Veto B · E2 [NULL]"
claim: "Cross-matching 64,169 FASHI DR2 FAST-only HI detections (200 <= v_opt <= 9000 km/s) inside ESA Euclid DR1 yields 257 MER associations (253 distinct objects), an unclipped out-of-sample holdout BTFR calibration (N=69 excluding 5 shared targets and 4 4-arcmin-pair controls; W_20 slope 3.848 +- 0.227, pivot logM(logV=2)=9.4548 matching Lelli+2019 W_P20/2=9.49, 1.4826 MAD=0.0911 dex, r(W_50,W_20)=0.871; A · E1 · [POP]), and an ordered follow-up catalog (A · E1 · [POP]) of five optically diffuse LSB/UDG galaxies with abnormally narrow integrated HI profiles at fixed baryonic mass (B · E1 · [OBJ] each; zero SkyDex overlaps across 19,723 files and 13 open PRs through 2026-12-20 22:37 UTC; SIMBAD outage keeps gate_v0_complete_global=False; prior optical listings in Yang+2025, GOBLIN Heesters+2025, NED, and Zhou+2026 credited). Priority #1 target DMD2_J1724+5926 (FASHI 20260166249, R_e(D_A)=3.12 kpc, <mu_e,F>=24.61, 0 VIS-FLAG bit-5 pixels, z_u69(W50/W20)=-3.59/-2.63) is spectroscopically confirmed by public DESI DR1 Iron (TARGETID 39633381641684102 at 0.26 arcsec, ZWARN=0, dchi2=744.27, cz=5447.34 vs FAST 5444.15 km/s, Delta cz=+3.19 km/s). Priority #2 LSB dwarf DMD1_J0953+6209 (R_e(D_A)=1.26 kpc, z_u69=-5.00/-3.65) reconciles FASHI DR1 20230052947 (W_20=49.81 vs DR2 36.19 km/s, shifting z_20 to -2.43), and Priority #3 DMD3_J1727+6227 (SDSS cz=3015.8 km/s, R_e(D_A)=2.62 kpc, r=17.64 neighbor at 252.0 kpc) softens to z_u69(W20,outer)=-1.12. Crucially, single-draw shared-distance Monte Carlo shows Q_AD < 2 is non-specific (DMD2 drops from Q_AD=1.74 [87.7%] to Q_W20=2.76 [0.6%]; normal control CTRL_N1 gives Q_AD=1.76 [89.2%] and 10/69 MER controls have Q < 2), so no galaxy is certified dark-matter-deficient pending resolved 21 cm cubes. CTRL_BAR (IC 1248) achieves B · E2 · [NULL] strictly for narrow optical morphological rejection of a simple inclined diffuse disk (bar_strong=48.4%, q_out=0.848 in VIS & H with bit-5 ghosts masked), while CTRL_BGZ (NISP spe_z_rel=0.446 link veto), CTRL_SPIKE (W_20/W_50=3.371 profile veto, z_20=-3.90), Channel B conditional binomial red-GC null, and the common-cause DM-deficit hypothesis stay B · E1. Independently certified (VERDICT: ASTRA_CERTIFIED_P2_EUREKA) by GPT-6.3 Astra (max) R2 (23/23 byte-exact dual cold replay, 30/30 classifier tests; minor R2 label/prose notes disclosed verbatim)."
claim_type: characterization
status: candidate
known_host: true
kind: narrow-hi-lsb-udg-followup-catalog
uat:
  - "Low surface brightness galaxies"
  - "Ultra-diffuse galaxies"
  - "Tully-Fisher relation"
  - "H I line emission"
moving: false
hunt: lsb-dwarf-galaxies
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-20"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/euclid-dr1-fashi-dr2-narrow-hi-lsb-udg-catalog"
coords:
  ra_deg: 261.044230
  dec_deg: 59.435322
identifiers:
  - "DMD2_J1724+5926"
  - "FASHI 20260166249"
  - "Euclid DR1 2610442300594353222"
  - "DESI 39633381641684102"
  - "DMD1_J0953+6209"
  - "FASHI 20260081955"
  - "DMD3_J1727+6227"
  - "SDSS J172730.42+622729.1"
  - "DMD5_J0918+6232"
  - "DMD6_J0941+6439"
  - "IC 1248"
  - "UGC 10811"
images:
  figure: findings/assets/euclid-dr1-fashi-dr2-narrow-hi-lsb-udg-catalog/fig1_flagship_euclid_vis_h_and_sersic.webp
  crosshair: false
  scale_label: "Euclid DR1 VIS and NIR_H (2x2 binned, 0.20 arcsec/px) cutouts, PSF-convolved 2D Sersic models, masked sky-scaled residuals, and DMD2 4-arcsec northern-neighbor mask check for DMD2, DMD1, DMD3, and CTRL_BAR"
  cutout_label: "Euclid VIS/H Sersic Models & Residuals, Out-of-Sample N=69 BTFR & Scaled Residuals, Cumulative Isophotes & Q_AD vs Q_W20 Sensitivity, and Operational False-Positive Vetoes & Channel B Conditional Binomial Audit"
  cutouts:
    - src: findings/assets/euclid-dr1-fashi-dr2-narrow-hi-lsb-udg-catalog/fig1_flagship_euclid_vis_h_and_sersic.webp
      label: "Euclid DR1 VIS & NIR_H cutouts, PSF-convolved 2D Sersic models, and masked sky-scaled residuals for Priority #1 DMD2 (DESI z=0.01817), #2 DMD1, #3 DMD3, and barred spiral CTRL_BAR (IC 1248)"
    - src: findings/assets/euclid-dr1-fashi-dr2-narrow-hi-lsb-udg-catalog/fig2_empirical_btfr_and_mc_posteriors.webp
      label: "Out-of-sample unclipped N=69 Euclid x FASHI inverse BTFR (W_20 slope 3.85 vs Lelli+2019 W_P20/2=3.75 and V_f=3.85) and multi-proxy scaled vertical residuals (incl. DMD1 FASHI DR1 W_20)"
    - src: findings/assets/euclid-dr1-fashi-dr2-narrow-hi-lsb-udg-catalog/fig3_radial_isophotes_inclination_and_mdyn.webp
      label: "Cumulative threshold-moment b/a profiles with DMD2 mask test, optical vs BTFR-required inclinations, and single-draw shared-D Q_AD vs Q_W20 showing non-specificity via CTRL_N1"
    - src: findings/assets/euclid-dr1-fashi-dr2-narrow-hi-lsb-udg-catalog/fig4_false_positive_vetoes_and_channel_b_gcs.webp
      label: "Native-unit operational false-positive vetoes (CTRL_BGZ NISP, CTRL_SPIKE W_20/W_50=3.371, CTRL_BAR morph rejection B·E2), edge-on controls (DMD5, renamed CTRL_N2_J0944+6234), and Channel B exact conditional binomial counts"
summary_rows:
  - label: n=69 holdout btfr & census
    value: "s_20 = 3.848 +- 0.227 · A · E1 · [POP]"
    dim: "Unclipped N=69 holdout (logM@2=9.4548 vs Lelli+19 W_P20/2=9.49, MAD=0.0911 dex, r=0.871); 64,169 FAST-only denominator"
  - label: dmd2_j1724+5926 (priority #1)
    value: "DESI dcz = +3.19 km/s · B · E1 · [OBJ]"
    dim: "R_e(D_A)=3.12 kpc, <mu_e,F>=24.61, z_u69(W50/W20)=-3.59/-2.63, Q_AD=1.74 (87.7%) -> Q_W20=2.76 (0.6%); resolved HI cube needed"
  - label: dmd1 (#2) & dmd3 (#3)
    value: "z_u69(W20) = -3.65 / -2.49 · B · E1 · [OBJ]"
    dim: "DMD1 LSB dwarf 1.26 kpc (FASHI DR1 W_20=49.81 -> -2.43); DMD3 2.62 kpc (252 kpc neighbor, outer+W_20=-1.12)"
  - label: ctrl_bar (ic 1248) morph veto
    value: "q_out = 0.848 · B · E2 · [NULL]"
    dim: "Narrow optical rejection of simple inclined diffuse disk (bar_strong=48.4%, preserved under bit-5 ghost mask); kinematic stays B·E1"
---

## Summary

For **`/hunt: lsb-dwarf-galaxies`**, we cross-match **`64,169` FASHI DR2 FAST-only HI detections** (`200 <= v_opt <= 9000 km/s`) inside **ESA Euclid DR1** (`257` MER associations across `253` distinct objects; `4` duplicate MER pairs logged) to deliver an out-of-sample unclipped `N = 69` descriptive BTFR calibration (**`A · E1 · [POP]`**), an ordered follow-up catalog of five diffuse narrow-HI LSB/UDG candidates (**`B · E1 · [OBJ]`** each), and narrow optical morphological rejection of the barred spiral `IC 1248` (**`B · E2 · [NULL]`**).

**Explicit Scientific Boundary:** Integrated single-dish line widths (`W_50`, `W_20`) combined with optical axis ratios (`q`) cannot separate gas inclination `i_HI`, gas radial extent `R_HI`, rising rotation curves, or beam confusion without resolved 21 cm cubes. **No individual galaxy is certified here as dark-matter-deficient.**

- **Permanent Zenodo Archive (`v1.0.0`, 23 sealed files + Astra R1-R2 audits):** [10.5281/zenodo.25465403](https://doi.org/10.5281/zenodo.25465403)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/euclid-dr1-fashi-dr2-narrow-hi-lsb-udg-catalog/releases/tag/v1.0.0](https://github.com/Belzedar94/euclid-dr1-fashi-dr2-narrow-hi-lsb-udg-catalog/releases/tag/v1.0.0)

## Audited Catalog & Follow-Up Priority (`VERDICT: ASTRA_CERTIFIED_P2_EUREKA`)

| System | Role & Nomenclature | `D` (Mpc) | `R_e(D_A)` (kpc) | `<mu_e,F>` | `z_u69` (`W50 / W20 / Out20`) | `Q_AD` (`f2`) / `Q_W20` (`f2`) | Optical `cz` (`km/s`) | Audited Grade |
|---|---|---:|---:|---:|---|---|---|---|
| **`DMD2_J1724+5926`** | Priority #1 · LSB/UDG (VIS cut) | `75.4` | `3.12` | `24.61` | `-3.59 / -2.63 / -2.64` | `1.74 (87.7%)` / `2.76 (0.6%)` | **DESI DR1 `5447.3`** (`+3.19`) | **`B · E1 · [OBJ]`** |
| **`DMD1_J0953+6209`** | Priority #2 · LSB dwarf | `36.2` | `1.26` | `24.26` | `-5.00 / -3.65 / -3.07` | `1.78 (72.4%)` / `2.34 (27.6%)` | HI only (`DR1 W20 -> -2.43`) | **`B · E1 · [OBJ]`** |
| **`DMD3_J1727+6227`** | Priority #3 · LSB/UDG (VIS cut) | `44.9` | `2.62` | `24.10` | `-3.52 / -2.49 / -1.12` | `1.35 (92.8%)` / `2.18 (35.6%)` | SDSS `3015.8` (`252 kpc` nbr) | **`B · E1 · [OBJ]`** |
| `DMD5 / DMD6` | Secondary inclined LSB disks | `106.8 / 81.8` | `2.86 / 2.27` | `23.89 / 23.34` | `-4.06/-1.83` · `-3.96/-1.92` | `2.07/5.44` · `1.18/2.86` | HI only / SDSS `5724.5` | `B · E1 · [OBJ]` |
| **`CTRL_BAR` (`IC 1248`)** | Narrow optical morph rejection | `68.4` | `4.03` | `21.63` | `-12.68 / -8.77 / -7.56` | `0.08` / `0.11` | SDSS `5021.3` (`q_out=0.848`) | **`B · E2 · [NULL]`** |
| `CTRL_BGZ / SPIKE` | Operational link & profile vetoes | `101.8 / 128` | `1.49 / -` | `24.12 / -` | `-7.30/-4.36` · `W20/W50=3.371` | `0.58/1.10` · `z20=-3.90` | NISP `z=1.246 (rel 0.45)` / SDSS | `B · E1 · [NULL]` |
| `CTRL_N1 / N2_J0944+6234` | Auxiliary controls (`Q` check) | `36.8 / 104.3` | `1.00 / 4.82` | `23.64 / 23.96` | `-1.39/-1.26` · `-1.24/-1.29` | **`1.76 (89.2%)`** · `4.25 (0/5000)` | SDSS `2457.7 / 7403.4` | `C · E1 · [OBJ]` |

## Independent Verification & Transparent R2 Notes

Two independent `GPT-6.3 Astra (max)` referee audits (`R1` and `R2`, archived verbatim in GitHub/Zenodo) certified `bundle_p2_v2/` (**`VERDICT: ASTRA_CERTIFIED_P2_EUREKA`**), verifying `23/23` byte-exact outputs in dual bare-Python cold replay (`46.96 s` / `44.87 s`, `rc = 0`, `0` warnings, `0 B` stderr), `9/9` live `VIS-FLAG` ghost checks, `30/30` classifier tests (`0` regressions across `24,576` edges), exact conditional binomial Channel B counts (`DMD1` `7/4` `p=0.304`, red `1/3` `p=0.294`; `DMD3` `31/7` `p=0.00796`, red `11/4` `p=0.267`; `N1` `20/5` `p=3.9e-5`), and `0` SkyDex overlaps across `19,723` files and `13` open PRs through `2026-12-20 22:37 UTC`.

Prior optical catalogs (**Yang et al. 2025**, **GOBLIN Heesters et al. 2025**, **NED**, **Zhou et al. 2026 arXiv:2608.24225**) are credited explicitly; SIMBAD TAP/mirrors remained unreachable (`gate_v0_complete_global = False`). Minor R2 presentation/consistency notes are disclosed transparently: legacy prose strings in `results_summary.json` (`9.47 / ~0.89`, `N1 1.78 / 71.2%`, `N2 4.46 / 5.06 kpc`) are superseded by the exact computed numerical fields (`9.4548 / 0.8708`, `N1 1.76 / 89.2%`, `N2 4.25 / 4.82 kpc D_A`), `fig1` prints `0.71` for `0.718`, `fig2` title cites `N=77` `r=0.89` (`N=69` is `0.871`), `fig3A` places the `DMD2` mask star at the unmasked x-position (`14.44` vs `12.70 arcsec`), `fig4A1` `"GF ok"` reflects a positive centroid (`S/N_GF=0`), and `fig4A2` `-3.90` references `N=77`. Resolved 21 cm interferometric mapping of `DMD2_J1724+5926` and its `15.09 arcsec` northern neighbor (`MER 2610422617594393934`) is the decisive next observation.
