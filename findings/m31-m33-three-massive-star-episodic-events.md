---
id: m31-m33-three-massive-star-episodic-events
name: LGGS J004511.21+420521.7 + 2
batch_count: 3
short_description: Three unreported M31/M33 massive-star episodic events from 5-model bidirectional ZTF DR24 vetting
claim: A 5-model bidirectional ZTF DR24, Gaia DR4, and NEOWISE-R census of 911 non-overlapping massive stars (6,650.7 star-yr) uncovers three unreported M31/M33 episodic mass-ejection/S Doradus candidates—led by M31 WN11 star LGGS J004511.21+420521.7—with 0/26 real-sky impostor FP and 20/20 blinded synthetic recovery.
claim_type: new discovery
status: candidate
kind: episodic-mass-ejections-massive-stars
topic: stars
moving: false
hunt: episodic-mass-ejections-massive-stars
uat:
- Massive stars
- Luminous blue variable stars
- Wolf-Rayet stars
- Yellow hypergiant stars
- Stellar mass loss
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/m31-m33-three-massive-star-episodic-events/figure.webp
  figure_caption: ZTF DR24 g, r, i light curves for the three vetted M31/M33 massive-star episodic candidates—(a) M31 WN11 LGGS J004511.21+420521.7 S Doradus eruption, (b) M33 A5 YHG LGGS J013422.40+304835.5 confirmed across independent ZTF field 1648, and (c) M33 YSG LGGS J013331.98+304159.2 2023 dust dimming—plus (d) bidirectional r↔g transfer ΔBIC separating discoveries and active controls from 26 real Miras/SRcs/EBs and the auto-vetoed retracted M31 SR.
coords:
  ra_deg: 11.29671
  dec_deg: 42.08936
identifiers:
- LGGS J004511.21+420521.7
- Gaia DR4 387318948162718720
- ZTF22aastjbx
- LGGS J013422.40+304835.5
- D-013422.40
- Gaia DR4 303387109582272256
- LGGS J013331.98+304159.2
- D-013331.98
- Gaia DR4 303383849705132416
summary_rows:
- label: lead M31 WN11 eruption
  value: LGGS J004511.21+420521.7 (r→g ΔBIC=+859, g→r=+2,197, Δ(g-i)=+0.15 cooler)
- label: M33 dual-field YHG
  value: LGGS J013422.40+304835.5 (2nd ZTF field 1648 confirms 0.31 mag dimming/recovery)
- label: M33 2023 dust YSG
  value: LGGS J013331.98+304159.2 (5 flat yr → Δg=+0.25 > Δr=+0.15 > Δi=+0.09)
- label: blinded & real controls
  value: 20/20 synth TP (0/20 FP) | 0/26 real Mira/SRc/EB FP | 0.0 leakage
- label: all-class calibrated rate
  value: 0.60 [+1.16/-0.48] x10^-3 star^-1 yr^-1 (C_real=0.75; 6,650.7 star-yr)
reproduce:
  command: python3 findings/code/m31-m33-three-massive-star-episodic-events/reproduce.py
  files:
  - path: findings/code/m31-m33-three-massive-star-episodic-events/reproduce.py
    label: Pure-stdlib offline verification script
  - path: findings/code/m31-m33-three-massive-star-episodic-events/catalog_3.csv
    label: Three vetted M31/M33 massive-star episodic discoveries with Gaia DR4, bidirectional transfer, perturbation, and concealment metrics
  - path: findings/code/m31-m33-three-massive-star-episodic-events/vetoed_impostors_6.csv
    label: Six realistic impostors and one retracted periodic M31 SR vetoed by competing models and multi-facility forensics
  - path: findings/code/m31-m33-three-massive-star-episodic-events/controls_and_rates.json
    label: Blinded synthetic challenge (pre-unblinding hash), real-sky positive/negative controls, perturbations, and calibrated occurrence rates
  - path: findings/code/m31-m33-three-massive-star-episodic-events/lightcurves_3.json
    label: Frozen 90/120-day binned ZTF DR24 g, r, i and secondary-field light curves for all three discoveries
credit:
  observed_by: IRSA ZTF DR24 & SNAD ZTF Viewer; ESA Gaia DR4; IRSA NEOWISE-R Single Exposure; CDS/CfA VizieR (Skiff MK, Humphreys+2017, Gordon+2016, Neugent+2011/2012); AAVSO VSX & ALeRCE Broker
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: ZTF DR24 + Gaia DR4 + NEOWISE-R
  release: ZTF DR24 (2018-2025); Gaia DR4 (2026); NEOWISE-R (2014-2024)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  checked_date: '2026-12-19'
  sources:
  - All 8 prior Skydex episodic-mass-ejections-massive-stars submissions (30-arcsec and Gaia ID excision)
  - AAVSO VSX (10-arcsec cone)
  - ALeRCE ZTF alert broker (5-arcsec cone)
  - arXiv API, OpenAlex API, and ATel literature audit across all LGGS, Gaia DR4, and ZTF cross-IDs
  result: 'Zero overlap with all 8 prior Skydex submissions (4 overlapping catalog stars excised up front). None of the 3 claimed stars appears in VSX or has a prior published episodic dimming, S Doradus outburst, or ATel report (LGGS J004511.21+420521.7 matches raw unvetted alert ZTF22aastjbx; LGGS J013422.40+304835.5 was noted as a variable YHG candidate by Gordon+2016 and Kourniotis+2017 without a documented episodic event). M33C-10788 (ATel #14790; ATel #18204 on 2026-12-13) and AE And were separated into real-sky positive controls.'
---

## Evidence

- **Non-duplicative 911-star census:** From `2,570` spectroscopically confirmed massive stars at $\delta > -28^\circ$ (Humphreys+2017, Gordon+2016, Neugent+2011/2012, van der Hucht 2001, Skiff MK), we excised all `8` prior Skydex submissions (`4` matches within `30"`), removed giant/dwarf wildcard leaks (`III`/`IV`/`V`), and analyzed `911` clean multi-band ZTF DR24 stars (`355` YHG/YSG, `204` WR, `188` MW RSG, `151` LBV/cLBV, `13` B[e]SG/hypergiants; `6,650.7` raw star-yr).
- **Competing models & bidirectional transfer:** Each star was fit continuously per band with `H_episodic_ejection` (asymmetric dimming/eruption), `H_LPV_pulsation` (3-harmonic repeating pulsator, $P_1 \le \min(850\,\mathrm{d}, T/2.5)$), `H_eclipsing_binary` (repeating eclipse + ellipsoidal, $P \le \min(250\,\mathrm{d}, T/3)$), and `H_null`, plus forensic `H_R_CrB_or_YSO_dipper` and `H_crowding_or_artifact` checks (Gaia DR4 `<5"` neighbors, `RUWE`, ZTF `sharp`/`chi`, secondary ZTF fields, NEOWISE-R `W1/W2`). Nonlinear parameters were frozen on one band and scored strictly out-of-sample on the withheld band in all four directions (`r ↔ g` and `r ↔ i`) with empirical noise-inflation scaling.
- **Validation suite:**
  - *Blinded independent-generator synthetic challenge:* `20` radiative-transfer dust-shell and Planck S Doradus events plus `20` quasi-periodic LPV, eccentric EB, and artifact impostors on real ZTF cadences. Predictions were frozen in `controls_and_rates.json` prior to unblinding: **`20/20` TPR (`100%`)**, **`0/20` FPR (`0%`)**.
  - *Real-sky controls & sim-to-real gap:* **`0/26` FPR** on VSX Miras/SRcs/EBs (`max ΔBIC = +13.9`), automatic rejection of the retracted periodic M31 SR `2MASS J00404780+4109363` (`ΔBIC = -509.4`), and **`6/8` (`75%`)** blind recovery of active 2018–2025 benchmarks (including `ATO J011.3608+41.8350`, `M33 Var 83`, `WR 122-1`, `AE And`, `2MASS J01340055+3029508`, plus `M33C-10788` confirmed in `ATel #18204`), measuring a `25%` real-sky completeness gap (`C_real = 0.75` vs `C_syn = 1.00`).
  - *Stress tests on all 3 discoveries:* **`7/7`** detrending, clipping, and bound perturbations pass (`min ΔBIC >= +53.5`), bit-exact **`0.0` leakage invariance** under sentinel-corrupted hidden bands, and **direct concealment** of both the `±90 d` core (`1.32–5.16×` RMSE gain) and entire `ZTF i` band (`1.74–4.12×` RMSE gain; `LGGS J013331.98+304159.2` `1/λ` prediction `+0.088` vs observed `+0.086 mag`).

## Measured

| Candidate (Gaia DR4) | Gal / SpType | $G$ / `RUWE` / `<5"` nbr | ZTF $(g,r,i)$ amp | $t_0$ / $\tau_{1,2}$ (d) | $\Delta\mathrm{BIC}$ (`r→g / g→r / r→i / i→r`) |
|---|---|---|---:|---|---|
| **`LGGS J004511.21+420521.7`** (`387318948162718720`) | M31 `WN11` | `18.66` / `0.97` / `1` (`10%`) | `-0.370, -0.410, -0.517` | `60082` / `338, 373` | **`+859 / +2,197 / +35 / +2,232`** |
| **`LGGS J013422.40+304835.5`** (`303387109582272256`) | M33 `A5` YHG | `17.30` / `1.02` / `0` | `+0.187, +0.184, +0.236` | `59019` / `335, 628` | **`+186 / +465 / +98 / +522`** *(2nd fld `1648`)* |
| **`LGGS J013331.98+304159.2`** (`303383849705132416`) | M33 YSG | `18.36` / `1.13` / `0` | `+0.252, +0.149, +0.086` | `60220` / `83, 24` | **`+55 / +55 / +17 / +58`** |

*Calibrated rates (`C_real = 0.75` | `C_syn = 1.00`, Garwood 95% CI, $\times 10^{-3}\,\mathrm{star}^{-1}\,\mathrm{yr}^{-1}$):* Combined (`911` stars, `k=3`): **$0.60^{+1.16}_{-0.48}$** (`0.45` syn); `WR` (`k=1`): `0.90 [0.02, 5.00]`; `YHG/YSG` (`k=2`): `1.03 [0.12, 3.71]`; `LBV/cLBV` (`k=0`): `< 3.62`; MW `RSG` (`k=0`): `< 2.90` (`95%` UL).

## Inferred

- **`LGGS J004511.21+420521.7` (M31 `WN11`):** Flat for `3.5 yr` (`2018–2021`), its `2022–2024` brightening increases toward redder bands (`|Δi| > |Δr| > |Δg|`, fitted $\Delta(g-i) = +0.147\text{ mag}$ cooler at peak) — the classic S Doradus expanding-pseudophotosphere signature from a quiescent `WN11` state.
- **`LGGS J013422.40+304835.5` (M33 `A5` YHG):** Coherent `0.31–0.39 mag` 2019–2021 dimming and 2022–2025 recovery reproduced in independent ZTF field `1648` (`+0.295` vs `+0.297 mag`), consistent with a post-RSG yellow-hypergiant mass-loss excursion.
- **`LGGS J013331.98+304159.2` (M33 YSG):** Five flat years (`2018–2022`) followed by a late-2023 dip obeying monotonic circumstellar dust extinction ($A_g/A_r = 1.69$, $A_g > A_r > A_i$); withheld NEOWISE `W1` (`15.2 mag`, `82` epochs) is flat within `±0.10 mag`, expected for a shallow `Δr = 0.15 mag` dip at `840 kpc`.

## Confidence

High that all three events are real, isolated, non-periodic astrophysical excursions (`RUWE <= 1.13`, stable PSF, `7/7` perturbations, `0/26` real impostor FPR, `0.0` leakage). Classified as **candidates** pending spectroscopy confirming wind/TiO/P Cygni evolution.

## Left out

Six realistic impostors passing initial optical screens were vetoed (`vetoed_impostors_6.csv`): `M33 WR 36` ($z=2.84$ QSO), `Parsamian 21` (`FUOR` YSO, `RUWE=12.17`), `PSO-J11.2574+42.0498` (`RUWE=3.68`, opposite-sign 2nd ZTF field, B/A+M blend), `M33-013317.22` (`4` `<5"` neighbors incl. VSX EB), `[GMR2016] WR 1` (M81 `1.62"` blend), and `WR 142b` (known weak WN6 wind jitter + saturated NEOWISE `W1=5.97`). `LGGS J013422.40+304835.5` hits the upper `τ` bound under `median_only` and tight `[15,260] d` bounds (`ΔBIC >= +96.2`); `LGGS J004511.21+420521.7` hits `260 d` only under tight bounds (`ΔBIC = +795.7`).

## Open questions

- **2027–2029 spectroscopy:** `LGGS J004511.21+420521.7` should display strengthened Fe II / H$\alpha$ P Cygni lines during any renewed S Doradus expansion, or return to its Neugent+2012 `WN11` spectrum (`g ≈ 18.90`, `r ≈ 18.75`).
- **Mid-IR & Rubin follow-up:** JWST/MIRI `9–11 μm` photometry of `LGGS J013331.98+304159.2` will test for residual 2023 silicate dust, while Rubin LSST will test whether `LGGS J013422.40+304835.5` repeats on decade timescales.

## Reproduce

```bash
python3 findings/code/m31-m33-three-massive-star-episodic-events/reproduce.py
```

## Corrections

- `2026-12-19`: Initial submission.
