---
id: lmc-bar-four-massive-star-episodic-events
name: 2MASS J05202362-6933268 + 3
batch_count: 4
short_description: Four unreported LMC Bar massive-star episodic events from 5-model Gaia DR4, NEOWISE-R, and Roman WFI vetting
claim: A 5-model bidirectional Gaia DR4, 10-year NEOWISE-R, and Roman WFI P1018 census of 465 non-overlapping LMC Bar massive stars (2,454.5 Gaia and 3,119.1 NEOWISE star-yr) uncovers four unreported episodic mass-ejection and disk-outburst candidates—led by M3 I red supergiant 2MASS J05202362-6933268 and K/M supergiant SP77 39-21—with 0/72 real OGLE impostor FP, 7/10 real Magellanic benchmark recovery, and 20/20 blinded synthetic recovery.
claim_type: new discovery
status: candidate
kind: episodic-mass-ejections-massive-stars
topic: stars
moving: false
hunt: episodic-mass-ejections-massive-stars
uat:
- Massive stars
- Red supergiant stars
- Be stars
- Stellar mass loss
- Large Magellanic Cloud
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/lmc-bar-four-massive-star-episodic-events/figure.webp
  figure_caption: Multi-facility light curves for the four vetted LMC Bar massive-star episodic events—(a) M3 I red supergiant 2MASS J05202362-6933268 2017–2018 Great Dimming with concurrent NEOWISE W1−W2 warm dust excess, (b) K/M supergiant SP77 39-21 isolated chromatic dimming (modeling gate PASS, 0 bound hits), (c) hot B-SG/Be star Gaia22dyn 2022–2024 post-Gaia mid-IR outburst after 8.5 flat years, and (d) Be star UCAC4 102-012036 inverted-color disk dissipation and rebuild—plus (e) bidirectional ΔBIC separation from 72 real OGLE negative controls and 10 real Magellanic benchmarks.
coords:
  ra_deg: 80.09841
  dec_deg: -69.55748
identifiers:
- 2MASS J05202362-6933268
- LMC V2148
- SP77 47-5
- Gaia DR4 4658173713648984576
- SP77 39-21
- ASAS J051500-6940.4
- Gaia DR4 4658155335545061888
- Gaia22dyn
- 2MASS J05171504-6932405
- Gaia DR4 4658182548474536960
- UCAC4 102-012036
- 2MASS J05253672-6947267
- Gaia DR4 4657968865282709504
summary_rows:
- label: lead M3 I RSG Great Dimming
  value: 2MASS J05202362-6933268 (BP↔RP +56/+77, G↔W1 +9/+51, Δ(W1−W2)=+0.28–0.38)
- label: audit-PASS K/M RSG dimming
  value: SP77 39-21 (BP↔RP +72/+63, 0/7 bound hits, 2.8x core concealment gain)
- label: post-Gaia 2022–24 MIR eruption
  value: Gaia22dyn (8.5 yr flat → W1 −0.54, W2 −0.76, W1↔W2 +977/+1,428)
- label: blinded & real controls
  value: 20/20 blind TP (0/20 FP) | 7/10 real Magellanic TP | 0/72 real OGLE FP | 0.0 leakage
- label: LMC Bar calibrated rates (C_real=0.70)
  value: all 1.75 [0.36, 5.10] | RSG 4.47 [0.54, 16.13] x10^-3 star^-1 yr^-1
reproduce:
  command: python3 findings/code/lmc-bar-four-massive-star-episodic-events/reproduce.py
  files:
  - path: findings/code/lmc-bar-four-massive-star-episodic-events/reproduce.py
    label: Pure-stdlib offline verification script
  - path: findings/code/lmc-bar-four-massive-star-episodic-events/catalog_4.csv
    label: Four vetted LMC Bar massive-star episodic discoveries with Gaia DR4, NEOWISE-R, Roman P1018 crowding, bidirectional transfer, perturbation, and concealment metrics
  - path: findings/code/lmc-bar-four-massive-star-episodic-events/vetoed_impostors_12.csv
    label: Twelve realistic impostors, known X-ray/prior stars, and Gaia MJD 57148 decontamination-glitch artifacts vetoed by competing models and forensics
  - path: findings/code/lmc-bar-four-massive-star-episodic-events/controls_and_rates.json
    label: SHA-256 frozen blinded synthetic challenge, 10 real Magellanic positive controls, 72 real OGLE negative controls, 96-injection completeness grid, calibrated Garwood rates, and modeling audit receipts
  - path: findings/code/lmc-bar-four-massive-star-episodic-events/lightcurves_4.json
    label: Frozen Gaia DR4 G, BP, RP epoch photometry and 10-year NEOWISE-R W1, W2 seasonal visit light curves for all four discoveries
credit:
  observed_by: ESA Gaia DR4 (GaiaSource, LmcSmcMembers, EpochPhotometry, Variability, SpuriousSignal, ApClass); IRSA NEOWISE-R Single Exposure & AllWISE / 2MASS; NASA Roman WFI Program 1018 L4 Catalogs; NOIRLab SMASH DR2; OGLE-III/IV OCVS, AAVSO VSX, ASAS-SN, and CDS VizieR (Bonanos+2009, Massey+2003, Neugent+2012, Skiff MK)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: Gaia DR4 + NEOWISE-R + Roman WFI P1018 + SMASH DR2
  release: Gaia DR4 (2014–2020); NEOWISE-R (2014–2024); Roman WFI P1018 (2026); SMASH DR2
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  checked_date: '2026-12-19'
  sources:
  - All 8 prior Skydex episodic-mass-ejections-massive-stars submissions plus M31/M33 batch (30-arcsec and Gaia ID excision)
  - OGLE-III/IV OCVS (LPV, ECL, CEP, RRLYR, RCB, DPV), AAVSO VSX, ASAS-SN, and SIMBAD
  - OpenAlex literature sweep across all 2MASS, SP77, LMC V, ASAS, UCAC4, Gaia Alerts, and Gaia DR4 cross-IDs
  result: 'Zero overlap with all prior Skydex submissions (1 overlapping LMC Bar RSG, ASAS J052419-6938.7, excised up front). None of the 4 claimed stars appears in OGLE OCVS or has any prior astronomical paper on OpenAlex documenting an episodic dimming or mass-ejection outburst (Gaia22dyn was logged only as an unstudied 2022 Gaia alert / VSX GCAS: entry; UCAC4 102-012036 was classified Be in 2013IBVS.6088 without time-domain eruption analysis). Known supersoft Be+WD binary XMMU J052016.0-692505 (14 papers) was vetoed.'
---

## Evidence

- **Non-duplicative LMC Bar census:** Across the LMC Bar overlap ($\alpha \in [78.73^\circ, 81.59^\circ]$, $\delta \in [-70.16^\circ, -69.05^\circ]$) of Gaia DR4 `EpochPhotometry`, 10-year `NEOWISE-R`, `SMASH DR2`, and `Roman WFI P1018` (`0.11"/px`), we cross-matched `28,282` kinematic LMC members ($G \le 16.8$) with `LmcSmcMembers`, `SIMBAD`, and `6,499` spectroscopic massive stars (Bonanos+2009, Massey+2003, Neugent+2012/2018, Skiff MK). Excising prior Skydex submissions (`1` match: `ASAS J052419-6938.7`) and OGLE Cepheids, EBs, and carbon AGBs leaves `465` clean massive stars (`240` BSG/Be, `121` RSG, `94` YSG, `8` WR, `2` LBV; `2,454.5` Gaia and `3,119.1` NEOWISE star-yr across `312` MIR stars).
- **Competing models & bidirectional transfer:** Each star was fit continuously across five rivals: `H1` asymmetric episodic dimming/outburst, `H2` multi-harmonic LPV/SRc pulsator ($P \in [75, \min(850\,\mathrm{d}, T/2.2)]$, excluding Gaia's `63.1 d`/`31.55 d` precession beat aliases), `H3` periodic eclipsing/ellipsoidal binary, `H4` single-band glitch or blend (`Roman P1018`, `RUWE`, `SpuriousSignal`, `NssTwoBodyOrbit`), and `H5` linear red-noise null. Nonlinear parameters were frozen on one band and scored out-of-sample on the withheld band in both directions (`Gaia BP ↔ RP`, `Gaia G ↔ NEOWISE W1`, and `NEOWISE W1 ↔ W2` over `1,093` raw exposures).
- **Controls & stress tests:**
  - *Blinded independent-generator challenge (`N = 40`):* Log-normal dust shells, `sech` S Doradus events, and Lorentzian Be-disk events on real quiet LMC Bar cadences vs real OGLE Miras/SRVs/EBs, red-noise drifts, and G-only glitches (frozen in `controls_and_rates.json` before unblinding): **`20/20` TP (`100%`)**, **`0/20` FP (`0%`)**, **`ROC-AUC = 1.000`**.
  - *Real-sky controls & sim-to-real gap:* **`0/72` (`0%`) FPR** on real OGLE-OCVS Miras, SRVs, EBs, Cepheids, RR Lyrae, Heartbeats, and R CrB stars (`max ΔBIC = +4.8`), and **`7/10` (`70%`)** blind recovery of confirmed ESA Gaia DR4 Magellanic Great Dimmings (`[W60] A80`, `PMMR 116`, `PMMR 83`, `[MG73] 59`, `SV* HV 916`, `SP77 45-62`, `PMMR 10`; misses: edge `SV* HV 1004`, SRc `SP77 44-13`, borderline `W61 7-8`), measuring a `30%` sim-to-real gap (`C_real = 0.70` vs `C_grid = 0.896`, `96` injections).
  - *Perturbations, leakage & audit gate:* All four discoveries pass **`7/7`** perturbations with **`0.0`** sentinel-corruption leakage. Under the `modeling-experiment/v1` gate, **`SP77 39-21`** achieves `verdict: pass` (`0` bound hits, `2.68–2.83×` concealment gain); the other three remain `open_lead`.

## Measured

| Candidate (`Gaia DR4`) | Class / $M_{K_s}$ | $G$ / `RUWE` / $p_{\rm LMC}$ | Amp (`BP, G, RP` / `W1, W2`) | $t_0$ / $\tau_{\rm in,out}$ (d) | Bidir $\Delta\mathrm{BIC}$ |
|---|---|---|---:|---|---|
| **`2MASS J05202362-6933268`** (`4658173713648984576`) | `M3 I` RSG / `-10.49` | `11.84` / `1.10` / `0.954` | `+1.00, +0.83, +0.74` / `+0.35, +0.08` | `57778` / `15, 513` | **`+55.6 / +76.7`** (`G↔W1 +9.2/+51.0`) |
| **`SP77 39-21`** (`4658155335545061888`) | `K/M I` RSG / `-10.45` | `11.88` / `1.02` / `0.918` | `+0.31, +0.20, +0.15` / — | `57960` / `226, 232` | **`+72.1 / +63.4`** (`PASS`) |
| **`Gaia22dyn`** (`4658182548474536960`) | B-SG/Be / `-3.96` | `14.09` / `1.05` / `1.000` | flat / `-0.54, -0.76` | `59916` / `58, 214` | **`+977 / +1,428`** (`W1↔W2`) |
| **`UCAC4 102-012036`** (`4657968865282709504`) | `Be` / `-3.77` | `14.74` / `1.19` / `0.999` | `+0.26, +0.38, +0.43` / `+0.07, +0.11` | `58017` / `650, 181` | **`+42.0 / +98.2`** (`W1→G +7.5`) |

*Calibrated rates (`C_real = 0.70` | `C_grid = 0.896`, Garwood 95% CI, $\times 10^{-3}\,\mathrm{star}^{-1}\,\mathrm{yr}^{-1}$):* All Gaia (`465`, `k=3`): **$1.75^{+3.35}_{-1.39}$** (`1.36` grid); RSG (`121`, `k=2`): **`4.47 [0.54, 16.13]`**; BSG/Be (`k=1`): `1.13 [0.03, 6.28]`; 10-yr NEOWISE (`312`, `k=2`): **`0.92 [0.11, 3.31]`**; YSG `< 10.63`; WR `< 127.7` (`95%` UL).

## Inferred

- **`2MASS J05202362-6933268` (`M3 I`):** Steep 2017–2018 `+1.16 mag` plunge (`ASAS-SN L`) follows monotonic dust extinction ($\Delta BP > \Delta G > \Delta RP > \Delta W1$, power-law `RP` `+0.69` vs `+0.75 mag`) with a **`+0.28–0.38 mag` `W1 − W2` warm dust excess**; `647` Roman `P1018` exposures exclude `<1.30"` blends (`<0.24%` flux).
- **`SP77 39-21` (`K/M` RSG):** Zero `<3"` Gaia neighbors, `0/7` bound hits, and monotonic reddening (`RP` `+0.13` vs `+0.15 mag`), consistent with a 2017–2018 dust/TiO dimming (`ASAS-SN L`).
- **`Gaia22dyn` (`27.3 kK` B-SG/Be):** Flat `8.5 yr` across Gaia and NEOWISE, then erupts Oct 2022 (`ΔW1 = −0.54`, `ΔW2 = −0.76`, `Δ(W1−W2) = +0.22`) with `58 d` rise, `214 d` decay, and May 2024 recovery.
- **`UCAC4 102-012036` (`Be`):** Inverted color (`ΔRP > ΔG > ΔBP`) traces 2015–2019 disk dissipation and rebuild; its `1.26"` neighbor is constant over `48` Gaia epochs (`std = 0.026 mag`).

## Confidence

High that all four events are real, isolated, non-periodic excursions (`7/7` perturbations, `0/72` OGLE FPR, `0.0` leakage). Graded **candidates** (`SP77 39-21` `pass`; three `open_lead`) pending spectroscopy.

## Left out

Twelve vetoed stars sit in `vetoed_impostors_12.csv`: known supersoft Be+WD `XMMU J052016.0-692505` (`14` papers), `4` MJD `57148` G-only Gaia glitches, blend `LH 41-69` (`RUWE = 8.36`), one-way failures `LHA 120-S 103` and `2MASS J05190509-6939234`, prior star `ASAS J052419-6938.7`, narrow dipper `4658161107983855488`, and secondary leads `SV* HV 2440` and `RM 1-287`. Bright $G < 13.5$ RSGs saturate `SMASH DR2` (unconstraining null). `2MASS J05202362-6933268` hits the `15 d` $\tau_{\rm in}$ bound, `Gaia22dyn`'s 180-day cadence hides the peak under core masking, and `UCAC4 102-012036` hits the `650 d` $\tau_{\rm in}$ bound (`1.51 → 0.13` mask drop).

## Open questions

- **JWST/MIRI & spectroscopy:** `8–12 μm` imaging of `2MASS J05202362-6933268` and `SP77 39-21` can resolve 2017–2018 dust shells; optical/NIR spectra of `Gaia22dyn` will test H$\alpha$/Br$\gamma$ return to quiescence.
- **Rubin LSST:** Decade monitoring will test recurrence in `2MASS J05202362-6933268` and `UCAC4 102-012036`.

## Reproduce

```bash
python3 findings/code/lmc-bar-four-massive-star-episodic-events/reproduce.py
```

## Corrections

- `2026-12-19`: Initial submission.
