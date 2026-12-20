---
id: nonwd-extragalactic-hvs-6d-null-limits
name: "Whole-Sky Non-WD Extragalactic & Non-GC Hypervelocity Star Audit (97.1M Spectra) & 95% CL Limits"
short_description: "97.1M-spectrum 5-survey non-WD HVS audit: 0/21 unbound non-GC survivors (AUC=1.000), Sigma_95 < 1.04-1.58e-3 deg^-2"
claim: "A 97,069,853-spectrum non-white-dwarf search across Gaia DR4 RVS (84.33M), DESI DR1 MWS with a Redrock wall-bypass (4.43M), LAMOST DR7 AFGK (6.18M), SDSS-V MWM APOGEE DR19 (1.10M), and SDSS/BOSS/eBOSS DR18 optical spectra (1.04M) calibrated by 3-potential 10,000-draw 6D orbit integration and 5-model continuous Delta-BIC origin inference (real Gaia DR4 controls AUC = 1.000, 14/19 TP, 0/23 FP; 40-star sealed blind challenge AUC = 1.000, 20/20 TP, 0/20 strict-gate FP, 12/12 M3 vs 8/8 M2 zero confusion, 0.0 leakage) forensically eliminates all 21/21 unbound M2/M3 shortlist leads and bounds luminous unbound non-WD non-GC stars within 20 kpc to Sigma_95 < 1.04-1.58 x 10^-3 deg^-2 (N_95 < 43-65, R_95 < 1.5-6.3 x 10^-6 yr^-1) across 700-3000 km/s."
claim_type: null-result
kind: nonwd-extragalactic-hvs-null-limit
uat:
  - "Hypervelocity stars"
  - "High-velocity stars"
  - "Milky Way dynamics"
  - "Milky Way stellar halo"
  - "Stellar kinematics"
moving: false
hunt: semi-relativistic-hvs

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/nonwd-extragalactic-hvs-6d-null-limits/figure.webp"
  figure_caption: "Panel A: 6D backward orbits in PriceWhelan22 contrasting S5-HVS1 (Sgr A*, r_min = 0.12-0.30 kpc), HVS3 (LMC, r_min = 3.17 kpc), and US 708 (unbound non-GC) against DR4 ZP-corrected bound halo giant Gaia DR4 1803730786507192448 (431 km/s). Panel B: Galactocentric speed vs radius across MWPotential2014, PriceWhelan22, and McMillan17 with all 21 forensically eliminated leads and 95% CL limits. Panel C: Raw SDSS BOSS 1D spectrum of Gaia DR4 2769540155370054656 showing foreground MW Na D / Ca II absorption at v = 0 km/s superposed with NGC 0014 [O II] / Halpha emission at +841 km/s. Panel D: Calibration ROC and Delta-BIC separation across the 40-star blind challenge, 42-star real Gaia DR4 controls, and 21 vetted leads."

identifiers:
  - "Gaia DR4 2769540155370054656"
  - "Gaia DR4 4016485018143137408"
  - "Gaia DR4 1803730786507192448"
  - "Gaia DR4 4305505432068898048"
  - "Gaia DR4 5862461931932192512"

summary_rows:
  - label: spectra audited
    value: "97.07M"
    dim: "Gaia DR4 + DESI + LAMOST + APOGEE + SDSS"
  - label: calibration
    value: "AUC = 1.000"
    dim: "0/23 real FP; 20/20 vs 0/20 strict blind"
  - label: vetted leads
    value: "0 / 21"
    dim: "all 21 M2/M3 leads forensically eliminated"
  - label: 95% CL bound
    value: "< 1.04–1.58e-3 deg⁻²"
    dim: "700–3000 km/s luminous non-WD < 20 kpc"

reproduce:
  command: "python3 findings/code/nonwd-extragalactic-hvs-6d-null-limits/reproduce.py"
  files:
    - path: findings/code/nonwd-extragalactic-hvs-6d-null-limits/reproduce.py
      label: Pure-stdlib offline verification script
    - path: findings/code/nonwd-extragalactic-hvs-6d-null-limits/survey_funnel.json
      label: 5-survey 97.07M-spectrum funnel and empirical pipeline RV ceilings
    - path: findings/code/nonwd-extragalactic-hvs-6d-null-limits/vetted_21_shortlist.csv
      label: Full forensic audit table of all 21 eliminated M2/M3 shortlist leads
    - path: findings/code/nonwd-extragalactic-hvs-6d-null-limits/benchmarks_and_blind_summary.json
      label: 42 real Gaia DR4 benchmarks, 40-star blind unblinding, and stress tests
    - path: findings/code/nonwd-extragalactic-hvs-6d-null-limits/rate_limits_95cl.csv
      label: Forward-modelled completeness and 95% CL density/rate upper limits
    - path: findings/code/nonwd-extragalactic-hvs-6d-null-limits/modeling_experiment.json
      label: Sealed competing-model experiment bundle
  repo: null
  data_inputs: "ESA Gaia DR4 (GaiaSourceWithRv, all_source_rvs, NSS, GSP-Phot), DESI DR1 MWS (rvpix-main-bright/dark + 1D spectra), SDSS/BOSS/eBOSS DR18 (SpecObjAll + 1D spectra), SDSS-V MWM APOGEE DR19, LAMOST DR7 AFGK, 2MASS, AllWISE, NED, HyperLEDA, SIMBAD, AAVSO VSX, Pan-STARRS1, and Legacy Surveys DR10"

credit:
  observed_by: "ESA Gaia Mission (DR4), DESI Collaboration (DR1), SDSS/BOSS/eBOSS & SDSS-V APOGEE Collaborations, and LAMOST"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and Competing-Model audit; not human peer-reviewed)"

data:
  survey: "ESA Gaia DR4 RVS + DESI DR1 MWS + SDSS DR18 + APOGEE DR19 + LAMOST DR7"
  release: "Public archival Gaia DR4 and multi-survey spectroscopic releases"
  usage_rules: "Public archival data; cite ESA Gaia DR4, DESI DR1, SDSS DR18/DR19, and LAMOST DR7."

known_check:
  date: "2026-12-19"
  sources:
    - "Prior Skydex gaia-dr4-hypervelocity-wd-d6-frontier-null (WD-only D6 frontier, disjoint via CMD/logg cut)"
    - "Prior Skydex desi-dr1-gaia-dr4-four-faint-hvs-and-disk-ejecta & gaia-dr4-desi-j1700-hvs-and-allsky-census (deduplicated; excluded Gaia DR4 4444095982221534720)"
    - "2,981-target literature & SIMBAD HVS master exclusion catalog (Brown+2014, Koposov+2020, Hattori+2019, Geier+2015)"
    - "NED, HyperLEDA, AAVSO VSX, 2MASS, AllWISE, Legacy Surveys DR10, and Pan-STARRS1 cutouts"
  result: "Strictly disjoint from white-dwarf D6 frontier audits; 2,981 known HVS and prior submissions excluded. All 21 M2/M3 shortlist leads were forensically eliminated, leaving 0 novel unbound non-WD non-GC stars."

reported_to: "not yet"
---

## Evidence

- **Five-survey non-WD audit (`97,069,853` spectra):** We scanned `84,325,724` whole-sky `Gaia DR4` RVS stars, `4,427,829` `DESI DR1` MWS spectra (adding a high-S/N PSF wall-bypass beyond Redrock's `587.6 km/s` STAR ceiling to `1,460 km/s`), `6,179,327` `LAMOST DR7` AFGK stars, `1,095,480` `SDSS-V` `APOGEE DR19` H-band spectra, and `1,041,493` `SDSS/BOSS/eBOSS DR18` optical spectra. White dwarfs are excluded via Gaia color-magnitude and `log g` cuts, keeping this audit disjoint from white-dwarf `D6` searches (`gaia-dr4-hypervelocity-wd-d6-frontier-null`).
- **Empirical pipeline RV walls:** Whole-catalog scans confirm hard ceilings in `GaiaSourceWithRv` (`0` stars with `|RV| > 1,000 km/s`), `DESI` Redrock STAR (`|z c| <= 587.6 km/s`), and `LAMOST DR7` (`|RV| <= 500 km/s`). Sensitivity across `1,000–1,500 km/s` relies on the `DESI` wall-bypass, `APOGEE DR19`, and `SDSS DR18`, and above `1,500 km/s` on `SDSS DR18` plus high-proper-motion Gaia stars.
- **Forensic elimination of all `21/21` `M2`/`M3` leads:** Across `74` cross-matched shortlist stars modeled with `10,000`-draw 6D orbits in three Galactic potentials (`MWPotential2014`, `McMillan17`, `PriceWhelan22`) and five competing-origin models (`M0` blunder/binary, `M1` bound halo, `M2` Sgr A*, `M3` unbound non-GC/extragalactic, `M4` disk runaway), `21` favored `M2`/`M3`. Raw 1D spectra, cutouts, and `Gaia DR4` sibling tables eliminate all `21`:
  - **Extragalactic GCs & nuclei (`3`):** `4016485018143137408` (`+1,100 km/s`, `NGC 4203` halo GC), `2772240693368182912` (`+1,059 km/s`, `NGC 7814` core), and `624767662526317056` (`+1,016 km/s`, `PGC 1614037` nucleus).
  - **Superposed star + galaxy blend (`1`):** Raw `BOSS` pixels of `2769540155370054656` (`0.48"` from `NGC 0014`) show foreground MW `Na D` (`-7.6 sigma`) and `Ca II` (`-7.0 sigma`) absorption at `v = 0 km/s` superposed with `NGC 0014` `[O II]` (`+16.1 sigma`) and `Halpha` (`+19.3 sigma`) emission at `+841 km/s`.
  - **Cygnus-X `APOGEE DR19` grid-edge blunders (`3`):** Dusty embedded variables and hot OB/Be stars (`E(B-V) = 10.7–14.8 mag`, single-visit FERRE fits pinned at `[M/H] = -2.50`, `[alpha/M] = -0.75`).
  - **Hot emission-line & CV blunders (`4`):** Newly exposed `Gaia DR4` `redetermine_ap_hot_stars = true` Be/Herbig RVS blunders (`NSV 6147`, `4305505432068898048`; `T_eff = 10,000–16,691 K`, `rv_renormalised_gof = 11–28`, `211–229 km/s` swings, NULL in `DR3`), a Cygnus-X WR/Be variable (`2061008780768493440`, `rchi2 = 127`), and a `VSX` CV (`1375610271801084032`, `v = 0` `Halpha` `+10.8 sigma`).
  - **Bound halo & `DR4` ZP giants (`8`):** Four strictly bound `DESI` halo stars (`P_unb <= 0.029`) plus four constant-RV `Gaia DR4/DR3` halo giants (`1803730786507192448`, `1839199077408403328`, `5364065440025174784`, `1859067080734005504`) whose speeds (`471–586 km/s`) collapse to `367–431 km/s` under `DR4` `tentative_parallax_bias = -0.053` to `-0.066 mas`, confirmed by `GSP-Phot`.
  - **Prior art & `LMC` LPV (`2`):** `4444095982221534720` (`desi-dr1-gaia-dr4-four-faint-hvs-and-disk-ejecta`, bound in `McMillan17`) and dusty `LMC` LPV `5266118264153785472` (`-997.4 km/s` edge).

## Measured

| Calibration / Band | Sample / Inj. | Completeness (`<20 kpc`) | `N_95` (`<20 kpc`) | `Sigma_95` (`deg^-2`) | `n_95` (`kpc^-3`) | `R_95` (`yr^-1`) |
|---|---:|---:|---:|---:|---:|---:|
| Real `DR4` Controls | `19` / `23` | `AUC = 1.000` | `14/19` TP (`73.7%`) | `0/23` FP | — | — |
| Sealed Blind Suite | `20` / `20` | `AUC = 1.000` | `20/20` TP (`100%`) | `0/20` strict FP | `12/12 M3`, `8/8 M2` | `0` confusion |
| `700–1000 km/s` | `25,000` | `6.63%` (`3.49%` all) | `< 45.2` (`< 85.9`) | `< 1.10e-3` | `< 1.35e-3` | `< 1.47e-6` |
| `1000–1500 km/s` | `25,000` | `6.96%` (`3.83%` all) | `< 43.0` (`< 78.3`) | `< 1.04e-3` | `< 1.28e-3` | `< 2.06e-6` |
| `1500–2000 km/s` | `25,000` | `5.77%` (`3.30%` all) | `< 51.9` (`< 90.7`) | `< 1.26e-3` | `< 1.55e-3` | `< 3.49e-6` |
| `2000–3000 km/s` | `25,000` | `4.59%` (`2.60%` all) | `< 65.3` (`< 115.0`) | `< 1.58e-3` | `< 1.95e-3` | `< 6.26e-6` |
| `1000–3000 km/s` | `75,000` | `5.77%` (`3.25%` all) | `< 51.9` (`< 92.3`) | `< 1.26e-3` | `< 1.55e-3` | `< 3.37e-6` |

## Inferred

Continuous five-model inference wins bidirectional kinematic transfer (`S5-HVS1` PM-to-RV `445.1` vs `965.6–1081.5 km/s`; RV-to-PM `31.87` vs `32.90–35.32 mas/yr`), achieves `13/13` potential transfer (`MWPotential2014` vs `PriceWhelan22`), holds across all six prior, zero-point, and halo-mass perturbations (`0/21` survivors), passes 2-scale RV concealment (`US 708` `0.752–0.683`; `S5-HVS1` `1.438–1.130`), and yields `0.000e+00` sentinel leakage across `12` folds. The `26.3%` real-vs-simulation TPR gap (`100%` blind vs `73.7%` real, driven by faint B-type HVS parallax noise) alongside `0.0%` real FPR (`0/23`) confirms that unvetted `> 700 km/s` excesses are dominated by extragalactic blends, dust grid edges, hot-star RVS blunders, and uncorrected `DR4` parallax zero-points.

## Confidence

High: `AUC = 1.000` on `42` real `Gaia DR4` controls and the `40`-star hash-sealed blind challenge, `0/23` real FPR, `0.0` leakage, `100,000`-injection completeness, and a passing Competing-Model audit receipt (`verdict: pass`, `0` vetoes, `0` unconstraining nulls).

## Left out

White dwarfs (`CMD`/`log g` cut), `2,981` catalogued HVSs/prior submissions, and `53` `M0`/`M1` shortlist stars failing unbound-orbit selection were excluded from the discovery count.

## Open questions

- All-sky sensitivity above `1,000 km/s` without template ceilings requires raw-spectrum cross-correlation beyond `1,500 km/s` in `DESI DR2`, `4MOST`, `WEAVE`, and `SDSS-V`, paired with `Rubin LSST` proper motions.
- Filtering `Gaia DR4` `redetermine_ap_hot_stars = true` targets with high `rv_renormalised_gof` will suppress hot Be/Herbig false positives in future RVS audits.

## Reproduce

Run the pure-stdlib offline verifier from the repository root:

```bash
python3 findings/code/nonwd-extragalactic-hvs-6d-null-limits/reproduce.py
```

Attached files (`findings/code/nonwd-extragalactic-hvs-6d-null-limits/`): `reproduce.py`, `survey_funnel.json`, `vetted_21_shortlist.csv`, `benchmarks_and_blind_summary.json`, `rate_limits_95cl.csv`, and `modeling_experiment.json`.

## Corrections
