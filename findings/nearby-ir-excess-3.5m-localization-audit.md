---
id: nearby-ir-excess-3.5m-localization-audit
name: "3.5-Million-Star Nearby Gaia DR3 / AllWISE Mid-Infrared Localization Audit"
batch_count: 70
short_description: "3.5M-star (<300 pc) Gaia DR3 / AllWISE IR audit: 70 localized, 63 audited, 0 confirmed, 2 imaging leads"
claim: "Across 15 disjoint nearby (<300 pc) Gaia DR3 draws screened against AllWISE 12 and 22 micron imaging (3,254,340 deeply forensic-audited sources across Pilot and Samples 1–13 plus 250,000 Stage-2 screened sources in Sample 14 = 3,504,340 cumulative distinct DR3 IDs), 70 fields survived catalog vetting and <3 arcsec dual-band localization; detailed uniform native-image review of all 63 audited fields confirms zero new stellar excesses or technosignatures (one-sided 95% binomial upper limit 0.921 per million raw sources, 2.459 per million eligible, 3.610 per million strict eligible), retains two unconfirmed high-resolution imaging leads (Gaia DR3 3061588035898344064 and Gaia DR3 133847437396606720), and blinds-recovers the known extreme excess Gaia DR3 4404112795931977984."
claim_type: archival audit
kind: infrared-excess-localization-census
moving: false

discoverer: "Ronak Patel (@ronak14p)"
discovered_date: "2026-12-13"

viewer: figure

images:
  figure: "findings/assets/nearby-ir-excess-3.5m-localization-audit/forensic-outcomes.webp"
  figure_caption: "Uniform 10-point native-image forensic outcomes across all 63 deeply audited localized fields from 3,254,340 disjoint nearby Gaia DR3 sources (Pilot and Samples 1–13). Orange marks prior infrared reports or rejections; teal marks the two retained imaging priorities."

identifiers:
  - "doi:10.5281/zenodo.25174396"
  - "doi:10.5281/zenodo.25174395"

summary_rows:
  - label: "Cumulative screened / audited"
    value: "3,504,340 / 3,254,340"
    dim: "15 disjoint Gaia DR3 random_index draws (<300 pc); 105 strictly separated interval pairs"
  - label: "Localized survivors (<3″ W3 & W4)"
    value: "70 (63 audited + 7 pending)"
    dim: "Out of 1,314,247 eligible, 1,831 Stage 1, 627 Stage 2, and 82 pre-veto <3″ fields"
  - label: "Confirmed new excesses"
    value: "0"
    dim: "95% binomial upper limits per 10^6: 0.921 raw · 2.459 eligible · 3.610 strict eligible"
  - label: "Audited forensic dispositions (63)"
    value: "23 diffuse · 10 optical · 8 close Gaia · 8 unstable · 7 prior · 5 radio · 2 leads"
    dim: "Two unconfirmed leads previously posted individually (Gaia DR3 3061588035898344064 & 133847437396606720)"
  - label: "Blind positive-control recovery"
    value: "7/7 Hephaistos every draw + Gaia DR3 4404112795931977984 (9/10, 45.1σ W4)"
    dim: "Mizuki et al. (2024) rank 2 of 373 W3 candidates recovered blindly in Sample 13"

reproduce:
  command: "sha256sum -c SHA256SUMS.txt && python3 verify_primary.py && python3 verify_independent.py"
  files:
    - path: "findings/code/nearby-ir-excess-3.5m-localization-audit/census_15_draws.csv"
      label: "15-draw disjoint Gaia DR3 census ledger (3,504,340 sources)"
    - path: "findings/code/nearby-ir-excess-3.5m-localization-audit/forensic_survivors_s1_s13.csv"
      label: "All 63 deeply audited localized survivors (Samples 1–13) with 10-point scores & dispositions"
    - path: "findings/code/nearby-ir-excess-3.5m-localization-audit/sample14_stage2_survivors.csv"
      label: "7 Sample 14 Stage-2 localized survivors awaiting detailed native-image review"
  repo: "https://github.com/ronak14p/nearby-ir-excess-3.5m-localization-audit/tree/v1.0.0"
  data_inputs: "Gaia DR3, AllWISE, CatWISE2020, NEOWISE-R, Pan-STARRS DR2, Legacy Surveys DR10, LAMOST DR5/DR11, LoTSS DR3, MeerKAT, AKARI; continues Zenodo 10.5281/zenodo.25165126, 10.5281/zenodo.25166661, and 10.5281/zenodo.25167858"

credit:
  observed_by: "ESA Gaia/DPAC, NASA/IPAC WISE & NEOWISE, Pan-STARRS, Legacy Surveys, LAMOST, LoTSS, MeerKAT, AKARI"
  measured_by: "Ronak Patel (@ronak14p), Avon Labs"
  found_by: "Ronak Patel (@ronak14p), Avon Labs"

data:
  survey: "Gaia DR3 + AllWISE + multi-survey archival vetting"
  release: "Public archival releases (DR3 / AllWISE / CatWISE2020 / NEOWISE-R / PS1 / DR10 / LAMOST / LoTSS DR3)"
  usage_rules: "Public archival survey data; manuscript and tables CC BY 4.0, verification code MIT"

known_check:
  date: "2026-12-13"
  sources: ["SIMBAD", "NED", "VizieR", "Zenodo", "Skydex", "Mizuki et al. 2024", "Theissen & West 2014/2017", "Sgro & Song 2021", "Luhman 2022/2024", "El-Badry et al. 2021", "Hernandez et al. 2014", "Young et al. 2015", "Yao et al. 2018"]
  result: "Capstone synthesis of 15 disjoint draws. Seven of 63 deeply audited survivors matched prior infrared reports or rejections (including blind recovery of Gaia DR3 4404112795931977984). The two surviving novel imaging leads were previously registered on Skydex individually (gaia-dr3-133847437396606720-ir-excess and gaia-dr3-3061588035898344064-ir-excess)."

reported_to: "Zenodo DOI 10.5281/zenodo.25174396 and GitHub v1.0.0"
---

## Evidence
- Synthesizes our complete 15-draw nearby (`< 300 pc` nominal) Gaia DR3 / AllWISE mid-infrared excess localization campaign, extending Patel (2026a, `10.5281/zenodo.25165126`), Patel (2026b, `10.5281/zenodo.25166661`), and Patel (2026c, `10.5281/zenodo.25167858`) by eleven additional disjoint `250,000`-star draws.
- Strictly separates the **deeply forensic-audited tier** (`Pilot` + `Samples 1–13`: `3,254,340` distinct Gaia DR3 IDs, all `63` localized survivors scored on a uniform 10-point native-pixel localization rubric) from the **cumulative Stage-2 screened tier** (`+Sample 14`: `3,504,340` distinct IDs, adding `7` Stage-2 localized survivors pending deep image review).
- End-to-end sensitivity is validated by recovering `7/7` Hephaistos comparison fields in every draw plus blindly recovering the previously reported extreme mid-IR excess **Gaia DR3 4404112795931977984** (Sample 13: `9/10`, W3/W4 S/N `62.4 / 45.1`, neighbor-fit radii `0.54″ / 0.48″`; Mizuki et al. 2024 rank 2 of 373 W3 candidates; Fomichev Zenodo `24047564`; Skydex `gaia-dr4-4404112795931977984`).
- Full 13-page preprint PDF (`10.5281/zenodo.25174396`) and offline verification bundle (`https://github.com/ronak14p/nearby-ir-excess-3.5m-localization-audit/tree/v1.0.0`) pass `22/22` SHA-256 checks and two independent verifiers rejecting `48/48` and `55/55` semantic negative mutation controls.

## Measured

| Measure | Deeply audited (Pilot + Samples 1–13) | Cumulative screened (+Sample 14) |
|---|---:|---:|
| Distinct Gaia DR3 IDs | 3,254,340 | 3,504,340 |
| Strict parent | 1,460,181 | 1,572,682 |
| Eligible | 1,218,050 | 1,314,247 |
| Strict eligible | 829,821 | 893,984 |
| Stage 1 (red W1−W3 ≥ 1, W3 ≥ 5σ, W4 ≥ 3σ) | 1,705 | 1,831 |
| Stage 2 (catalog-vetted, large draws) | 575 | 627 |
| Both W3 & W4 grid peaks < 3″ | 74 | 82 |
| Localized survivors (post population/companion checks) | 63 | 70 |
| Confirmed new stellar excesses / technosignatures | 0 | — |

### Forensic dispositions across all 63 deeply audited fields
- **Diffuse emission:** 23
- **Optical confusion:** 10
- **Close Gaia neighbor (`< 2″`):** 8
- **Weak or unstable localization:** 8
- **Prior infrared report or rejection:** 7
- **Radio confusion (including LoTSS DR3 & MeerKAT):** 5
- **Retained unconfirmed follow-up leads:** 2 — **#1 Gaia DR3 3061588035898344064** (`9/10`, W3/W4 neighbor fit `0.29″ / 2.30″`, `8/13` W4 frames > 3σ; Skydex `gaia-dr3-3061588035898344064-ir-excess`) and **#2 Gaia DR3 133847437396606720** (`7/10`, W3/W4 neighbor fit `1.30″ / 0.70″`, `0/11` W4 frames > 3σ; Skydex `gaia-dr3-133847437396606720-ir-excess`).

### Exact one-sided 95% and 99% upper limits (0 confirmations, audited tier)

| Denominator | n | Poisson 95% (per 10⁶) | Binomial 95% (per 10⁶) | Poisson 99% (per 10⁶) | Binomial 99% (per 10⁶) |
|---|---:|---:|---:|---:|---:|
| Raw | 3,254,340 | 0.920535 | 0.920534 | 1.415086 | 1.415085 |
| Eligible | 1,218,050 | 2.459449 | 2.459446 | 3.780773 | 3.780766 |
| Strict eligible | 829,821 | 3.610095 | 3.610088 | 5.549595 | 5.549579 |

## Inferred
- Under the Gaia DR3 / AllWISE selection and localization criteria tested here, apparent mid-infrared excesses around nearby stars overwhelmingly resolve into structured diffuse sky emission, optical/Gaia companions, radio-coincident background sources, or previously cataloged disks once native-pixel multi-source fitting is applied.
- Upper limits are strictly conditional on the photometric, quality, and localization selection function; they constrain the yield of this search rather than an uncalibrated astrophysical or technosignature population fraction.

## Open questions
- Sub-arcsecond 10–25 micron imaging (matched to contemporary near-infrared astrometry) is required to determine whether the southeast W4 light near Gaia DR3 3061588035898344064 and the southern W3 residual near Gaia DR3 133847437396606720 co-move with their stars or arise from stationary background contaminants.
- The seven Sample 14 Stage-2 localized survivors tabulated in `sample14_stage2_survivors.csv` remain unreviewed at the native-pixel level and are excluded from all confirmation and follow-up yield denominators.
