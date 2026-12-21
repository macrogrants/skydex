---
id: tyche-2026-toi-hj-outer-giants
name: "TOI-4449.01 + 4: Gaia DR4 Outer Giant Companion Candidates Around Unconfirmed TESS Hot Jupiters"
batch_count: 5
short_description: "1.69x Gaia DR4 acceleration excess in 2,232 TESS HJ PCs & 5 raw-FoV + SPOC-vetted outer giant candidates"
claim: "An all-sky Gaia DR4 astrometric sweep of 2,232 unconfirmed TESS TOI Hot-Jupiter candidates (P <= 10 d, 8 <= R_p <= 22 R_Earth, T <= 14.0, purged of all pscomppars confirmed planets) reveals a 1.69x clean >=5-sigma acceleration excess (99/2,232 = 4.44% vs 11/420 = 2.62% in TESS small-planet PCs, one-sided Fisher p = 0.0514; matching confirmed TESS HJs at 27/580 = 4.66%) and establishes 5 brand-new planetary-regime outer-companion candidates (TOI-4449.01 / Gaia-TROI-00712, TOI-3822.01, TOI-3099.01, TOI-6706.01, TOI-5625.01; M_min(5 AU) = 4.64-7.48 M_Jup) that survive raw Gaia DR4 bit-15 FoV1/FoV2 cosine (>= 0.857), 2018-12-03 refocus-step (dchi2 = 15.4-26.5), 2psi/3psi scan-law harmonic (dchi2 = 24.4-65.5), and TESS SPOC/TESS-SPOC flat-bottom, odd-even, and secondary-eclipse vetting."
claim_type: candidate
kind: exoplanet-outer-companion-catalog
uat:
  - Hot Jupiters
  - Astrometric exoplanet detection
  - Exoplanet systems
  - Transit photometry
moving: false
hunt: hot-jupiter-outer-giant-companions
discoverer: "Chris Korhonen (@ckorhonen)"
orcid: "0009-0005-5840-6649"
discovered_date: "2026-12-20"
reported_to: "not yet"
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: "findings/assets/tyche-2026-toi-hj-outer-giants/summary_figure.webp"
  figure_caption: "A: Clean Gaia DR4 >=5-sigma acceleration rates across unconfirmed TESS HJ PCs (4.44%), confirmed TESS HJs (4.66%), and TESS small-planet PCs (2.62%) with 68% Wilson intervals. B: Minimum companion mass loci M_min(r) for the 5 airtight Gold candidates below 13 M_Jup out to 6.6-8.4 AU. C: Raw Gaia DR4 FoV1/FoV2 cosine vs min(dchi2_refocus, dchi2_harmonics) separating the 5 Gold discoveries from 2 Silver and 5 vetoed leads. D: Phase-folded TESS SPOC 2-min transit of flagship TOI-4449.01 (Gaia-TROI-00712; 7,001 ppm, OE=0.03 sigma, Sec=0.26 sigma, 0/4 EB branches)."
coords:
  ra_deg: 278.326026
  dec_deg: 25.395158
  epoch_mjd: null
identifiers:
  - "TOI-4449.01"
  - "TIC 322046084"
  - "Gaia DR4 4536923904960152576"
  - "Gaia-TROI-00712"
  - "TOI-3822.01"
  - "Gaia DR4 1002542261348598528"
  - "TOI-3099.01"
  - "Gaia DR4 5375946144193489664"
  - "TOI-6706.01"
  - "Gaia DR4 5895478616856264320"
  - "TOI-5625.01"
  - "Gaia DR4 1526006626210159872"
  - "Software: tyche-space/tyche-1 (DOI 10.57967/hf/12508)"
summary_rows:
  - label: TOI HJ PCs swept
    value: "2,232"
    dim: "purged of 4,578 pscomppars confirmed TICs"
  - label: clean accel excess
    value: "1.69x"
    dim: "4.44% HJ PC vs 2.62% Small-Planet PC (p=0.0514)"
  - label: airtight Gold leads
    value: "5 systems"
    dim: "cos_FoV 0.857-0.993, flat SPOC transits, 0 AO blends"
  - label: flagship lead
    value: "TOI-4449.01"
    dim: "Gaia-TROI-00712; M_min(5 AU)=4.64 M_J; cos_FoV=0.993"
  - label: explicit vetoes
    value: "7 / 12 leads"
    dim: "5 raw-Gaia/TESS vetoes + 2 Silver held out"
viewer_data: {}
reproduce:
  repo: "https://doi.org/10.57967/hf/12508"
  command: "python3 findings/code/tyche-2026-toi-hj-outer-giants/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-toi-hj-outer-giants/reproduce.py"
      label: "Pure-stdlib offline Fisher, mass-locus, and raw 1D-AL FoV/refocus/harmonic verifier"
    - path: "findings/code/tyche-2026-toi-hj-outer-giants/vetted_toi_hj_candidates.csv"
      label: "All 12 raw-vetted TOI HJ PC leads (5 Gold, 2 Silver, 5 explicit vetoes)"
    - path: "findings/code/tyche-2026-toi-hj-outer-giants/gold_gaia_transits.csv"
      label: "Frozen raw Gaia DR4 AGIS transits (661 epochs) for the 5 Gold candidates"
    - path: "findings/code/tyche-2026-toi-hj-outer-giants/summary.json"
      label: "Population control counts, Silent-NULL audit, and vetting thresholds"
---

## Evidence

Prior Gaia DR4 sweeps on this hunt targeted confirmed hot and warm Jupiters in the NASA Exoplanet Archive `pscomppars` table. Here we sweep **2,232 unconfirmed TESS TOI Hot-Jupiter Planet Candidates** (`tfopwg_disp = PC`, `P <= 10 d`, `8 <= R_p <= 22 R_Earth`, `T <= 14.0`, strictly purged of all 4,578 confirmed `pscomppars` TICs and all 1,804 published Skydex findings) against ESA Gaia DR4 (`nss_acceleration_astro`, `nss_two_body_orbit`, `gaia_exoplanet_candidates`, `nss_resolved_pair`, and `gaia_source`), benchmarked against **580 confirmed TESS HJs** (`KP`/`CP`) and **420 TESS Small-Planet PCs** (`R_p < 4 R_Earth`).

Unconfirmed TOI HJ PCs show a **1.69x clean (>=5σ, unblended, non-SB2, non-resolved-pair) Gaia DR4 acceleration excess** over TESS small-planet PCs (`99/2,232 = 4.44%` vs `11/420 = 2.62%`, one-sided Fisher `p = 0.0514`), closely matching confirmed TESS HJs (`27/580 = 4.66%`). Across 12 planetary-regime leads triaged after CfA VizieR (`< 5"` / `< 21"`) neighbor checks, live ExoFOP-TESS SG3 AO companion checks, and OpenAlex/arXiv/Zenodo prior-art checks, we performed full raw Gaia DR4 `EPOCH_ASTROMETRY` 1D-AL vetting (bit-15 `FoV1 <-> FoV2` cosine `>= 0.85`, 2018-12-03 refocus-step `Δχ² >= 15`, and `2ψ + 3ψ + FoV` scan-law harmonic survival `Δχ² >= 15`) plus MAST TESS SPOC/TESS-SPOC light-curve vetting (`flatness >= 0.55`, odd-even `< 3.5σ`, secondary eclipse `< 3.5σ`).

## Measured

| Candidate (`Gaia DR4`) | `T` / `d` (pc) | `P_in` / `R_p` | `σ_DR4` | `M_min(3/5 AU)` (`r_<13Mj`) | `cos_FoV` | `Δχ²_step` / `Δχ²_H3` | TESS Flat / OE / Sec |
|---|---:|---|---:|---|---:|---:|---|
| **`TOI-4449.01`** (`4536923904960152576`)* | 10.34 / 216.1 | 2.75 d / 13.4 R_E | 7.1 | 1.67 / 4.64 M_J (8.37 AU) | +0.993 | 15.4 / 65.5 | 0.74 / 0.03σ / +0.26σ |
| **`TOI-3822.01`** (`1002542261348598528`)* | 12.34 / 356.6 | 3.12 d / 13.3 R_E | 5.9 | 2.69 / 7.48 M_J (6.59 AU) | +0.898 | 26.5 / 35.2 | 0.82 / 1.20σ / -0.13σ |
| **`TOI-3099.01`** (`5375946144193489664`) | 12.59 / 458.1 | 2.55 d / 13.6 R_E | 6.3 | 2.32 / 6.45 M_J (7.10 AU) | +0.857 | 23.0 / 24.4 | 0.85 / 1.23σ / -2.62σ |
| **`TOI-6706.01`** (`5895478616856264320`) | 8.24 / 168.4 | 7.58 d / 12.6 R_E | 10.3 | 2.22 / 6.16 M_J (7.26 AU) | +0.975 | 24.5 / 64.8 | 0.58 / 1.52σ / +1.37σ |
| **`TOI-5625.01`** (`1526006626210159872`) | 9.12 / 268.3 | 3.46 d / 10.5 R_E | 8.1 | 2.32 / 6.43 M_J (7.11 AU) | +0.876 | 20.7 / 44.4 | 0.75 / 1.07σ / +1.96σ |

*\*Also independently detected as Gaia DR4 transiting planet candidates in `gaiadr4.gaia_exoplanet_candidates` (`TOI-4449.01` = `Gaia-TROI-00712`).*

## Inferred

All five Gold hosts have zero `< 5"` Gaia neighbors, zero ExoFOP SG3 AO companions (with 1–4 AO images already recorded for four of the five), and astrometric accelerations consistent with giant-planet companions (`< 13 M_J`) out to 6.6–8.4 AU (or faint M-dwarf/brown-dwarf companions at wider separations). Bright leads `TOI-6706.01` (`T = 8.24`), `TOI-5625.01` (`T = 9.12`), and flagship `TOI-4449.01` (`T = 10.34`, `0/4` EB branches) are immediate high-priority radial-velocity and high-contrast imaging targets.

## Left out

Seven of the 12 raw-vetted leads were explicitly excluded: `TOI-2696.01` (`cos_FoV=0.593`, TESS `OE=6.92σ`) and `TOI-7256.01` (`cos_FoV=0.769`, `OE=4.47σ`) failed both Gaia and TESS gates; `TOI-1532.01`, `TOI-5698.01`, and `TOI-6824.01` failed raw Gaia refocus/FoV gates; `TOI-6246.01` passed raw Gaia (`cos_FoV=0.993`) but showed a V-shaped TESS transit (`flat=0.423`, held as Silver); and `TOI-7035.01` passed TESS (`flat=0.838`) but sat just below our FoV threshold (`cos_FoV=0.820`, held as Silver). All 12 appear in `vetted_toi_hj_candidates.csv`.
