---
id: gaia-dr4-rvs-rsg-faint-state-spectroscopy-non-specificity
name: "Gaia DR4 RVS Faint-State Ca II/Velocity Non-Specificity Challenge (143 Stars) & 4,295-Star Cool-Supergiant Census"
short_description: "Gaia DR4 RVS faint-state Ca II/velocity audit across 143 red supergiants & 4,295-star census (A·E2 / A·E1)"
subtitle: "5,166 Gaia DR4 RVS Transits · Non-Specificity Proof & 10-Target Catalog A · E2 | Calibrated Rates A · E1"
claim: "Time-resolved Gaia DR4 EPOCH_SPECTRUM_RVS (R=11,500, verified vacuum Ca II IRT 850.036/854.444/866.452 nm and Fe I 869.101 nm), EPOCH_SPECTRUM_XP, and IPAC Table 2 saturation-corrected single-exposure NEOWISE-R analysis across 4,295 cool supergiants (1,648 LMC, 1,369 SMC, 1,278 MW) confirms a real faint-state Ca II EW weakening (-28.70% nominal, -26.41% sideband, -28.00% gap-free; 16/16 negative vs -0.55% in 10 matched quiescent controls, p=2.79e-05) and positive relative metal-minus-Ca II velocity mask shift (+9.00 km/s, 16/16 > 0; 10,000-draw cyclic timing null 0/10,000, p=1.43e-06); however, expanding to 5,166 archive-verified RVS transits across 143 stars proves this two-sign pattern is NOT specific to Betelgeuse-like episodic mass ejections (A · E2 · [PHYS]): 66/83 variability-matched periodic red variables (-33.79%, +8.50 km/s; Mann-Whitney p=0.374/0.307), 26/31 luminous Cloud comparison variables (p=0.918/0.161), and 8/8 rejected Mira/RV Tau/VV Cep vetoes exhibit the same signature, and a stationary absorber plus asymmetric red-side emission infill reproduces -21.49% EW and -4.75 km/s apparent Ca II shift with zero layer motion. We release an audited 10-target focal follow-up catalog (A · E2 · [POP], 0 overlaps across live SkyDex main 575a87e1dcb8 and 19 open PRs; prior SkyDex HV 2649 and disclosed HV 1001/V397 Cen separated; internal Wave 6 HV 12185 and ADS HTTP 401 scope disclosed), verify real matched-rank XP dTiO_7050 contrast (+0.0313 vs -0.0001 across 10 quiescent nulls, p=4.42e-05), withdraw confirmed NEOWISE dust echoes (IPAC Table 2 parity 4.5e-7 mag; individual circular p >= 0.190), document a 38.15x high-luminosity selection enrichment after symmetric prospective OGLE-III AGB removal (A · E2 · [POP] descriptive enrichment; A · E1 · [POP] calibrated absolute rates; LMC/SMC = 1.179x [0.401, 4.182]; smooth vs step GLM p=0.0586 / bootstrap p=0.0679; 0/1,575 misassigned strata; 45/45 live detector parity; 0/300 negatives), and quarantine LMC V0409 (unphysical 1.617 d DR4 SB1 orbit) and Y21_LMC_94955 (24/24 contaminated quiescent RVS spectra) at B · E1 · [OBJ]."
claim_type: characterization
status: candidate
known_host: true
kind: red-supergiant-spectroscopic-audit
uat:
  - "Red supergiant stars"
  - "Mass loss"
  - "High resolution spectroscopy"
  - "Stellar atmospheres"
  - "Magellanic Clouds"
moving: false
hunt: episodic-mass-ejections-massive-stars
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-21"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/gaia-dr4-rvs-rsg-faint-state-spectroscopy-non-specificity"
coords:
  ra_deg: 77.431547
  dec_deg: -65.366475
identifiers:
  - "Gaia DR4 4663596474973113088"
  - "SV* HV 12185"
  - "Gaia DR4 4655373296211945216"
  - "SV* HV 2236"
  - "Gaia DR4 4660121051844855040"
  - "W61 19-24"
  - "Gaia DR4 4655118411353986688"
  - "SV* HV 12420"
  - "Gaia DR4 2206826700034196480"
  - "V386 Cep"
  - "Gaia DR4 5241766074516592512"
  - "BZ Car"
  - "Gaia DR4 4686455764056822016"
  - "SV* HV 2232"
  - "Gaia DR4 4661877491594670208"
  - "SV* HV 888"
  - "Gaia DR4 4660247637435835904"
  - "W60 D44"
  - "Gaia DR4 4688988660900813952"
  - "SV* HV 1652"
images:
  figure: findings/assets/gaia-dr4-rvs-rsg-faint-state-spectroscopy-non-specificity/fig2_gaia_dr4_rvs_variability_challenge.webp
  crosshair: false
  scale_label: "Gaia DR4 RVS (R=11,500) vacuum Ca II 854.444 nm & Fe I 869.101 nm profiles, 143-star variability-matched non-specificity challenge (66/83 periodic red variables show the same two-sign pattern), per-epoch EW vs dG, and real matched-rank XP dTiO_7050"
  cutout_label: "Focal Fading Light Curves + IPAC Table 2 NEOWISE Audit, 143-Star Gaia DR4 RVS Non-Specificity Challenge, Diagnostic Planes + Zero-Motion Emission-Infill Counterexample, and 4,295-RSG Census + 5 Poisson GLMs"
  cutouts:
    - src: findings/assets/gaia-dr4-rvs-rsg-faint-state-spectroscopy-non-specificity/fig1_flagship_lightcurves_and_ir_audit.webp
      label: "Six focal fading supergiants with Gaia DR4 optical curves, RVS Nq/Nd counts, shaded IR search windows, and official IPAC Table 2 saturation-corrected NEOWISE-R color (individual circular p >= 0.190)"
    - src: findings/assets/gaia-dr4-rvs-rsg-faint-state-spectroscopy-non-specificity/fig2_gaia_dr4_rvs_variability_challenge.webp
      label: "Gaia DR4 RVS Ca II 854.444 nm & Fe I 869.101 nm profiles, unobstructed 117-star plotted variability challenge (66/83 periodic red variables match both signs, p=0.374/0.307), per-epoch EW, and real matched-rank XP dTiO_7050"
    - src: findings/assets/gaia-dr4-rvs-rsg-faint-state-spectroscopy-non-specificity/fig3_diagnostic_planes_and_counterexample.webp
      label: "Diagnostic planes with real measured control XP indices (close pairs resolved by hollow rings) and standalone zero-motion asymmetric emission-infill counterexample (-21.5% EW, -4.75 km/s Ca II shift)"
    - src: findings/assets/gaia-dr4-rvs-rsg-faint-state-spectroscopy-non-specificity/fig4_census_injections_and_poisson_models.webp
      label: "2,895-star LMC+SMC CMD highlighting prospectively OGLE-AGB-cleaned hosts, live offline high-L injection completeness (0 misassigned strata), and full-support smooth vs smooth+step Poisson GLMs (extra step p=0.0586)"
summary_rows:
  - label: rvs non-specificity
    value: "66/83 periodic · A · E2 · [PHYS]"
    dim: "5,166 DR4 RVS transits (143 stars): 16/16 selected (-28.7%, +9.0 km/s) overlap 66/83 periodic vars (p=0.37/0.31) & zero-motion infill"
  - label: focal follow-up list
    value: "10 targets · A · E2 · [POP]"
    dim: "0 live SkyDex overlaps (main 575a87e1 + 19 PRs); prior HV 2649/HV 1001/V397 Cen separated; real XP p=4.42e-05; NEOWISE dust withdrawn"
  - label: luminosity trend
    value: "38.15x · A · E2 desc / A · E1 rate"
    dim: "Prospective symmetric OGLE-AGB mask (0 AGBs); 45/45 live detector parity, 0/300 neg FP; LMC/SMC 1.18x [0.40, 4.18]; step p=0.059"
  - label: quarantined objects
    value: "V0409 & Y21 · B · E1 · [OBJ]"
    dim: "LMC V0409 has unphysical 1.617 d DR4 SB1 orbit; Y21_LMC_94955 is ~480 d variable with 24/24 contaminated quiescent RVS spectra"
---

## Summary

For **`/hunt: episodic-mass-ejections-massive-stars`**, we present a 100%-offline-reproducible `Gaia DR4` (`EPOCH_PHOTOMETRY`, `EPOCH_SPECTRUM_XP`, and `R = 11,500` `EPOCH_SPECTRUM_RVS`) and single-exposure `NEOWISE-R` study across `4,295` cool supergiants (`1,648` LMC, `1,369` SMC, `1,278` MW) and `5,166` archive-verified `RVS` transits spanning `143` stars.

- **Permanent Zenodo Archive (`v1.0.0`, 26 sealed files + Astra R1-R3 audits):** [10.5281/zenodo.25472772](https://doi.org/10.5281/zenodo.25472772)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/gaia-dr4-rvs-rsg-faint-state-spectroscopy-non-specificity/releases/tag/v1.0.0](https://github.com/Belzedar94/gaia-dr4-rvs-rsg-faint-state-spectroscopy-non-specificity/releases/tag/v1.0.0)

## Key Audited Results (`GPT-6.3 Astra max` R3 Verified Grades)

| Claim ID | Audited Grade | Summary & Exact Boundaries |
|---|---|---|
| **`phys` (RVS Response & Non-Specificity)** | **`A · E2 · [PHYS]`** | Real faint-state vacuum `Ca II` IRT EW weakening (`-28.70%` nominal, `-26.41%` sideband, `-28.00%` gap-free; `16/16` negative vs `-0.55%` in `10` quiescent controls, `p = 2.79e-05`) and metal-minus-`Ca II` displacement (`+9.00 km/s`, `16/16 > 0`; cyclic timing null `0/10,000`, `p = 1.43e-06`) **are NOT specific to episodic mass ejections**: `66/83` periodic red variables (`-33.79%`, `+8.50 km/s`; `p = 0.374 / 0.307`), `26/31` luminous Cloud variables (`p = 0.918 / 0.161`), and `8/8` rejected vetoes reproduce both signs, and asymmetric red-side emission infill mimics `-21.49%` EW and `-4.75 km/s` `Ca II` shift with zero layer motion. |
| **`cat` (10-Target Focal Catalog)** | **`A · E2 · [POP]`** | Ten audited follow-up supergiants (`LMC V1242`, `LMC V0061`, `ASAS J0532-6732`, `LMC V0397`, `V386 Cep`, `BZ Car`, `SMC 083593`, `LMC V0852`, `J053528-6656`, `SMC 033610`; `0` overlaps across live SkyDex `main = 575a87e1dcb8` + `19` open PRs; prior SkyDex `HV 2649` & disclosed `HV 1001`/`V397 Cen` separated; internal Wave 6 `HV 12185` and `ADS HTTP 401` scope disclosed). Real matched-rank `XP dTiO_7050` contrast (`+0.0313` vs `-0.0001`, `p = 4.42e-05`). Confirmed unsaturated `NEOWISE` dust echoes withdrawn (official IPAC Table 2 `0.001 mag` parity `4.5e-7 mag`; individual circular `p >= 0.190`). |
| **`rates` (Luminosity Trend & Clean Census)** | **`A · E2 · [POP]`** (descriptive) / **`A · E1 · [POP]`** (calibrated rate) | Prospective symmetric mask (`0` OGLE-III AGBs remaining, `0/1,575` misassigned injection strata, `45/45` live offline detector parity, `0/300` variable-star negative FPs) yields `38.15x` high-luminosity (`M_Ks <= -9.5`) selection enrichment (`k = 19` vs `2`, `p = 6.83e-12`; `LMC / SMC = 1.179x [0.401, 4.182]`). Smooth log-linear Poisson GLM (`AIC = 195.79`) vs smooth+step (`AIC = 194.22`) leaves any extra step unresolved (`p = 0.0586`; 100k bootstrap `p = 0.0679`). Per Astra R3, calibrated absolute-rate inference stays `A · E1 · [POP]` pending full unscanned-host & parameter-migration calibration. |
| **`v0409` & `y21` (Quarantined Objects)** | **`B · E1 · [OBJ]`** | `LMC V0409 / HV 2255` (`4655117762852823296`) has an unphysical `P = 1.617148 d` Gaia DR4 `SB1` orbit incompatible with an `M_Ks = -11.13` RSG. `Y21_LMC_94955` (`4660490659529887744`) is a ~480 d recurring variable with `24/24` quiescent `RVS` spectra flagged `is_contaminated = True` (P-Cygni eclipser / disk claims withdrawn). |

## Independent Verification & Transparent Round-3 Disclosures

Three independent `GPT-6.3 Astra (max)` referee audits (`R1-R3`, archived verbatim in GitHub/Zenodo) verified cold 1T and 4T bare-Python 3.12 offline replays (`26/26` byte-exact SHA-256 hashes twice, identical stdout, `0 B` stderr), `30/30` R2 + bonus semantic regression fixtures (`rc = 2`), `0/1,575` misassigned strata, `0` OGLE AGBs remaining, `45/45` live detector parity, `0/300` negatives, `5,166/5,166` archive transit IDs & flags, `4.5e-7 mag` IPAC Table 2 parity, exact likelihood statistics (`38.15x`, `1.179x`, `p = 0.058613`), and `0` live focal SkyDex overlaps through `2026-12-21 05:25 UTC`.

Minor R3 errata & scope disclosures from `ASTRA_AUDIT_R3.md` are recorded transparently (leaving all 26 manifest-sealed hashes untouched): (1) missing fitted FWHMs defaulted to `200 d` in `reproduce_all.py` line 1442, so actual injection-box coverage is **`11/19` high-L and `1/2` low-L** rather than `14/19` and `2/2` (keeping calibrated absolute rates at `A · E1 · [POP]`); (2) frozen `XP` arrays match DataLink epochs/gates/window classes rather than storing raw archive `xp_tid` integers; (3) Astra R3's 14 newly invented synthetic verifier probes passed `13/14` beyond the `30/30` R2 suite; (4) minor wording differences exist in `HV 12185` quiescent EW baseline notes and `NEOWISE h000` descriptions while all IPAC values match archive frames to `4.5e-7 mag`; (5) Fig. 2B omits `9` extreme-EW periodic points (annotated) and Fig. 4C's smooth exponential curve reaches `8.62` above `ylim = 8.5` with `9` extreme-magnitude stars outside the plotting grid; and (6) `RED_TEAM_AUDIT.md` Box 14 dated falsifiers retained the earlier v2 `41x` ratio in prose (`REPORT.md` & `results_summary.json` carry the exact `38.15x` v3 result).
