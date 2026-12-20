---
id: euclid-dr1-karp2026-einstein-rings-spiral-lens-j1744-j0919
name: "Euclid DR1 VIS & Per-Dither NISP Follow-Up of Karp+2026 Strong-Lens Candidates: DESI J1744+5925 & Spiral-Galaxy Lens Candidate DESI J0919+6643"
short_description: "Euclid DR1 VIS+NISP follow-up of 44 Karp+2026 DESI lens candidates: Einstein ring J1744+5925 & spiral J0919+6643 (A·E1)"
subtitle: "Euclid DR1 VIS/NISP + DESI DR1 · 44-MER Census A · E2 | J1744 / J0919 Spiral / <=38 Cohort A · E1 | K08/K02/K15/K09 B · E1 | K10C B · E2 [NULL]"
claim: "Following up the 4,110 spectroscopic dual-redshift DESI strong-lens candidates of Karp et al. (2026, ApJ 999, 198) in ESA Euclid DR1 yields a verified 44-counterpart MER positional inventory (40/44 within 0.3 arcsec vs 0/176 displaced 30-arcsec controls; A · E2 · [POP]) with <= 38 counterparts lacking prior space visualization or catalog entries after accounting for 6 prior entries (Karp Fig. 12 panels a/b/d/e/f and K10C in ECLIPSE; GLUE I ground-based rows 2 and 33 cited; 32/44 have Euclid spe_rank=0 solutions, of which 5 match Karp z_s within 0.003; A · E1 · [POP]). Zero new overlaps appear on macrogrants/skydex (main 6c2efc43 + 14 open + 60 recent PRs through 2026-12-20 19:02 UTC) or CosViewer Euclid DR1 (4,432 A+B) for our six priority candidates. Two Grade-A follow-up priorities emerge from joint deflector+SIE+shear modeling (14/14 roots reproduced to 9.64e-11 arcsec, TAN WCS PAs verified) against standard and asymmetric two-knot ring rivals (p=18..21): (1) DESI J1744+5925 (K04, z=0.5298->1.4678, b=0.943 arcsec, sigma_SIE=247.0 km/s vs VDISP=238.5 +/- 17.1 km/s, PA=352.18/130.16 deg, AsymRing19 dBIC_eff=+4.33, NISP Halpha usable +8.96s / gap +9.64s / strict +13.31s, 0/99 nulls, 4/4 opposing grisms usable Stouffer 8.61/9.78s [strict 9.63/9.37s], [O III] 5008 +5.04s / doublet +4.48s; A · E1 · [OBJ]); and (2) spiral-galaxy lens candidate DESI J0919+6643 (K06, Zoobot=56.6, B/T_VIS=0.24, z=0.5336->1.1760, b=0.915 arcsec, PA=250.62/63.34 deg, AsymRing20 dBIC_eff=+4.45, public DESI DR1 [O II] +30.91s, dBIC_1L=+216.87, F3729/F3726=1.259 +/- 0.083, 0/99 nulls, NISP Halpha usable +3.90s / strict +2.19s; A · E1 · [OBJ]). Secondary candidates K08/K02/K15/K09 grade B · E1 · [OBJ], K10C grades B · E2 · [NULL] strictly as a NISP extraction veto (-14.66s raw vs +9.96s AR(1) at 14,519.45 A, 41/99 nulls; ECLIPSE candidacy open), and Q1 precedent CTRL grades C · E1 · [OBJ] under the unified rule. All 10 grades confirmed across GPT-6.3 Astra (max) R1-R2 audits (29/29 cold replay, 294,912 monotonic classifier checks; minor R2 errata disclosed verbatim)."
claim_type: characterization
status: candidate
known_host: true
kind: strong-gravitational-lens-followup
uat:
  - "Strong gravitational lensing"
  - "Einstein rings"
  - "Spiral galaxies"
  - "Infrared spectroscopy"
moving: false
hunt: einstein-spirals-multiply-lensed
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-20"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/euclid-dr1-karp2026-einstein-rings-spiral-lens-j1744-j0919"
coords:
  ra_deg: 266.172786
  dec_deg: 59.421086
identifiers:
  - "DESI J1744+5925"
  - "DESI 39633381683629253"
  - "Euclid DR1 2661727434594210800"
  - "DESI J0919+6643"
  - "DESI 39633460276495420"
  - "Euclid DR1 1398993872667322320"
  - "DESI J0929+6844"
  - "DESI J0859+6837"
  - "DESI J1734+5516"
  - "DESI J1736+5839"
  - "DESI J1726+5755"
images:
  figure: findings/assets/euclid-dr1-karp2026-einstein-rings-spiral-lens-j1744-j0919/fig1_flagship_4band_and_sie_models.webp
  crosshair: false
  scale_label: "Euclid DR1 4-band VIS/Y/J/H cutouts, joint deflector+SIE+shear lens models, fit-noise residuals, and strongest unlensed rivals (AsymRing19/20 and G2) for K04, K06, K08, and CTRL"
  cutout_label: "Euclid VIS Joint Lens Models, Dual-Observatory DESI+NISP Spectra & K10C Veto, Secondary Candidates & Mass-Velocity Check, and Rival BIC / Null / Color Diagnostics"
  cutouts:
    - src: findings/assets/euclid-dr1-karp2026-einstein-rings-spiral-lens-j1744-j0919/fig1_flagship_4band_and_sie_models.webp
      label: "Euclid DR1 RGB cutouts, D1-subtracted VIS with model-predicted roots (+/x), joint SIE+shear models, fit-noise residuals, and strongest unlensed rivals (AsymRing19/20, G2)"
    - src: findings/assets/euclid-dr1-karp2026-einstein-rings-spiral-lens-j1744-j0919/fig2_dual_observatory_opposing_grism_spectra.webp
      label: "K04 Euclid NISP Halpha & [O III] opposing dithers, K06 public DESI DR1 [O II] doublet (+30.91s) & NISP Halpha, CTRL unified mask check, and K10C extraction veto at 14519.45 A"
    - src: findings/assets/euclid-dr1-karp2026-einstein-rings-spiral-lens-j1744-j0919/fig3_secondary_spirals_and_mass_budget.webp
      label: "Secondary candidates K02/K15/K09 (bold >=3s roots vs open weak roots) and harmonized h=0.674 FastSpecFit stellar vs enclosed lensing mass diagnostics"
    - src: findings/assets/euclid-dr1-karp2026-einstein-rings-spiral-lens-j1744-j0919/fig4_rivals_bic_and_null_calibration.webp
      label: "Effective dBIC against standard and asymmetric two-knot ring rivals, 0/99 circular-shift null distributions, and PSF-matched VIS-H color contrast sensitivity (H_D2 vs H_D1)"
summary_rows:
  - label: desi-j1744+5925 (k04)
    value: "b = 0.943 arcsec · A · E1 · [OBJ]"
    dim: "z=0.5298->1.4678; PA=352.18/130.16 deg; sig_SIE=247 vs VDISP=239 km/s; AsymRing19 dBIC=+4.33; NISP Ha +8.96s (M0 +13.31s)"
  - label: desi-j0919+6643 (k06 spiral)
    value: "b = 0.915 arcsec · A · E1 · [OBJ]"
    dim: "Zoobot=56.6, B/T=0.24; PA=250.62/63.34 deg; AsymRing20 dBIC=+4.45; DESI [O II] +30.91s; NISP Ha +3.90s (M0 +2.19s)"
  - label: 44-mer positional census
    value: "40/44 < 0.3 arcsec · A · E2 · [POP]"
    dim: "0/176 displaced 30-arcsec controls; <= 38 without prior space entry (6 prior: Karp Fig. 12 + ECLIPSE) -> A · E1 · [POP]"
  - label: k10c extraction veto
    value: "-14.66s RGS180 · B · E2 · [NULL]"
    dim: "Scoped strictly to NISP extraction veto at 14,519.45 A (41/99 nulls); ECLIPSE candidacy remains open"
---

## Summary

We perform an independent **ESA Euclid DR1 VIS/Y/J/H + per-dither NISP** follow-up of the `4,110` spectroscopic dual-redshift DESI strong-lens candidates from **Karp et al. (2026, ApJ 999, 198)** for **`/hunt: einstein-spirals-multiply-lensed`**. All `44` Euclid DR1 MER counterparts are verified (`40/44 < 0.3"` vs `0/176` cardinal `30"` controls; **`A · E2 · [POP]`**), with **`<= 38`** lacking prior space visualization or catalog entries after accounting for `6` prior entries (`Karp` Fig. 12 `12a/b/d/e/f` and `K10C` in `ECLIPSE`; **`A · E1 · [POP]`**).

- **Permanent Zenodo Archive (`v1.0.0`, 29 sealed files + Astra R1-R2 audits):** [10.5281/zenodo.25460764](https://doi.org/10.5281/zenodo.25460764)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/euclid-dr1-karp2026-einstein-rings-spiral-lens-j1744-j0919/releases/tag/v1.0.0](https://github.com/Belzedar94/euclid-dr1-karp2026-einstein-rings-spiral-lens-j1744-j0919/releases/tag/v1.0.0)

## Priority Systems & Audited Grades (`GPT-6.3 Astra max` R1 & R2 Confirmed)

| System | `z_d -> z_s` | `b` (`arcsec`) / `PA` (`deg`) | `sig_SIE / VDISP` (`km/s`) | Min `AsymRing dBIC_eff` | Spectroscopy (`AR(1)`) | Audited Grade |
|---|---|---|---:|---:|---|---|
| **`DESI J1744+5925` (`K04`)** | `0.5298 -> 1.4678` | `0.943` / `352.18, 130.16` | `247.0 / 238.5` | `+4.33` (`p=19`) | NISP `Ha +8.96s` (`M0 +13.31s`), `[O III] +5.04s`, `0/99` | **`A · E1 · [OBJ]`** |
| **`DESI J0919+6643` (`K06`)** | `0.5336 -> 1.1760` | `0.915` / `250.62, 63.34` | `262.7 / 169.4` | `+4.45` (`p=20`) | DESI `[O II] +30.91s`, NISP `Ha +3.90s` (`M0 +2.19s`), `0/99` | **`A · E1 · [OBJ]`** |
| `K08 / K02 / K15 / K09` | `0.35-0.93 -> 1.00-1.33` | `0.25-1.03` | `150-329` | `< 0` (`G2/D2` win) | Secondary follow-up candidates | `B · E1 · [OBJ]` |
| `K10C_J1726+5755` | `0.6209 -> 1.2118` | `ECLIPSE B` | - | - | `-14.66s` raw vs `+9.96s` AR(1) at `14519.45 A`, `41/99` | **`B · E2 · [NULL]`** |
| `CTRL_J1746+6628` (`Q1`) | `0.6263 -> 1.3031` | `0.713` | `241.8 / 281.8` | `-23.25` (`G2`) | DESI `[O II] +15.70s`, NISP `Ha +4.63s` (unified rule) | `C · E1 · [OBJ]` |

## Independent Verification & Transparent R2 Disclosures

Two independent `GPT-6.3 Astra (max)` audits (archived verbatim in GitHub/Zenodo) verified `29/29` cold-replay outputs (`rc = 0`, `0` warnings, `0 B` stderr), `14/14` lens roots (`max resid = 9.64e-11"`), `24/24` counterfactuals, `0` monotonicity regressions across `294,912` single-step classifier comparisons, and `0` new SkyDex overlaps across the six priority targets through `2026-12-20 19:02 UTC`.

Minor R2 errata are disclosed transparently: (1) Euclid publishes `spe_rank=0` solutions for `32/44` counterparts, of which **5** (including `K04` `1.4688` and `K06` `1.1757`) match Karp's background `z_s` within `|dz|/(1+z_s) < 0.003`; (2) the combined Q1 input list has `2,753` rows (`2,584 + 97 + 72`), and `12` NED `Redshift` fields reflect `n_zdf` counts (`SIMBAD` pending outage, thematic `VizieR` partial); (3) `K04` opposing-grism Stouffer `8.61/9.78s` uses usable pixels (`9.63/9.37s` under strict `MASK=0`), and `K06 PTG 18565` lacks line coverage; (4) `fig4C` omits `K09 r1` (`-2.231/-1.247 mag`) and plots `H_D1` diamonds without upper-limit arrows on `K04 r1/r2` and `K06 r2` (`<-2.419 mag`). Integral-field spectroscopy resolving the TAN WCS positions above (`K04` `[O II] 9198/9204 A`, `Halpha 1.6200 um`; `K06` `[O II] 8110/8116 A`, `Halpha 1.4285 um` at `0.48"`) provides the decisive next test.
