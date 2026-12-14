---
id: euclid-dr1-spe-reliability-audit
name: Euclid DR1 Slitless Redshift Reliability Audit (SPE vs Multi-Visit & SDSS DR18)
batch_count: 1239
short_description: "67.7% of high-probability Euclid DR1 single-visit redshifts fail repeat tests; low-z Pa-beta/He I lines alias as H-alpha"
claim: "In ESA Euclid DR1 slitless spectroscopy (SPE), filtering galaxy redshifts by spe_z_prob >= 0.99 alone yields a 67.7% catastrophic visit-to-visit disagreement rate (>5% in dz/(1+z)) across 1,239 EDF-N multi-visit galaxies, and 97.0% catastrophic errors (128/132) on SDSS DR18 low-z galaxies (z < 0.5), where nearby Pa-beta (12818 A) and He I (10830 A) lines alias as H-alpha (6563 A) even at spe_z_rel = 0.55-0.85; combining spe_z_rel >= 0.5 with Euclid PHZ concordance (<15%) reduces EDF-N catastrophic failures to 0.0% (97.7% agreement) and rejects 100% of SDSS low-z/star intruders."
claim_type: catalogue audit
kind: spectroscopic-reliability-audit
moving: false
discoverer: "Pedro (@pedrosansons), with Antigravity (AI agent)"
discovered_date: "2026-12-14"
viewer: data-plot
identifiers:
  - "ESA Euclid DR1 (dr1.spectro_z_spe_galaxy_candidates_wide_survey, _deep, _deep_visits)"
  - "SDSS DR18 SpecObj (zWarning = 0)"
summary_rows:
  - label: EDF-N v2v (z_prob >= 0.99)
    value: "67.7% catastrophic"
    dim: "N = 1,239 galaxies; 21.1% agree (<1%)"
  - label: EDF-N v2v (+ z_rel >= 0.5)
    value: "90.2% agree"
    dim: "N = 51; 5.9% catastrophic (>5%)"
  - label: EDF-N v2v (+ z_rel >= 0.5 + PHZ)
    value: "97.7% agree"
    dim: "N = 43; 0.0% catastrophic (>5%)"
  - label: SDSS low-z galaxies (z < 0.5)
    value: "128 / 132 fail (97.0%)"
    dim: "83 placed in Ha [0.90, 1.82]; 12/12 fail at z_rel >= 0.5"
  - label: SDSS Milky Way stars
    value: "39 / 118 get z_prob >= 0.99"
    dim: "97/118 typed spe_class='galaxy'; 2 pass z_rel >= 0.5"
  - label: cross-match null (+60" Dec)
    value: "7 / 717 (0.98%)"
    dim: "SDSS DR18 x Euclid DR1 Wide within 1.0\""
viewer_data:
  plot:
    mode: scatter
    x_label: "Minimum spe_z_rel cut (both visits spe_z_prob >= 0.99)"
    y_label: "EDF-N Visit-to-Visit Rate (%)"
    series:
      - label: "Exact agreement (<1% in dz/(1+z))"
        color: "#22c55e"
        points:
          - [0.0, 21.07]
          - [0.1, 33.69]
          - [0.2, 45.89]
          - [0.3, 62.28]
          - [0.4, 76.29]
          - [0.5, 90.20]
          - [0.6, 93.55]
      - label: "Catastrophic disagreement (>5% in dz/(1+z))"
        color: "#ef4444"
        points:
          - [0.0, 67.72]
          - [0.1, 53.76]
          - [0.2, 41.10]
          - [0.3, 26.95]
          - [0.4, 17.53]
          - [0.5, 5.88]
          - [0.6, 3.23]
      - label: "Agreement with PHZ concordance (<15%)"
        color: "#38bdf8"
        points:
          - [0.0, 63.17]
          - [0.3, 89.22]
          - [0.5, 97.67]
reproduce:
  command: "python3 findings/code/euclid-dr1-spe-reliability-audit/audit_euclid_spe.py --fetch --data-dir ./euclid_audit_cache --out results.json"
  files:
    - path: findings/code/euclid-dr1-spe-reliability-audit/audit_euclid_spe.py
      label: Self-contained TAP fetch, cross-match, calibration, and control script
    - path: findings/code/euclid-dr1-spe-reliability-audit/results.json
      label: Derived summary JSON reproducing every quoted statistic
  repo: null
  data_inputs: "ESA Euclid DR1 TAP (eas.esac.esa.int): dr1.mer_catalogue_deep_survey, dr1.mer_catalogue_deep_visits, dr1.mer_catalogue_wide_survey, dr1.spectro_z_spe_*_deep / _deep_visits / _wide_survey, dr1.phz_photo_z_deep_survey, dr1.phz_photo_z_wide; SDSS DR18 SkyServer SpecObj."
credit:
  observed_by: "ESA Euclid Consortium; SDSS Collaboration (DR18)"
  measured_by: "Pedro (@pedrosansons), with Antigravity (AI agent)"
  found_by: "Pedro (@pedrosansons), with Antigravity (AI agent)"
data:
  survey: "ESA Euclid DR1 & SDSS DR18"
  release: "Euclid DR1 (2026); SDSS DR18"
  usage_rules: "Public ESA Euclid DR1 TAP and SDSS DR18 SkyServer catalog tables; no proprietary pixels."
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex llms.txt (1,018 entries checked on 2026-12-14)"
    - "ESA Euclid DR1 SPE documentation and arXiv validation summaries"
  result: "Euclid documentation notes that spe_z_rel complements spe_z_prob to guard against line misidentifications, but no prior Skydex entry quantifies the empirical visit-to-visit catastrophic failure curve of spe_z_prob >= 0.99 or the exact SDSS-verified Pa-beta / He I -> H-alpha aliasing rate of low-z galaxies and stars at spe_z_rel >= 0.5."
reported_to: "not yet"
---

## Evidence
- **Internal repeatability control (zero reliance on `phz` or deep stacks):** Matching independent single-visit Euclid DR1 exposures (`dr1.spectro_z_spe_galaxy_candidates_deep_visits`, `spe_rank = 0`, `spe_class = 'galaxy'`, `spe_gal_error_flag = 0`) of the same EDF-N galaxy (`RA 269.2-269.7, Dec 65.7-66.2`) shows that requiring `spe_z_prob >= 0.99` in both visits yields only **21.07%** agreement within `|dz|/(1+z) < 1%` and **67.72%** catastrophic disagreement (`> 5%`) across **1,239** galaxies. Raising `spe_z_rel` monotonically cures the failure: `>= 0.3` gives 62.28% agreement (26.95% catastrophic, `N = 167`), `>= 0.5` gives 90.20% agreement (5.88% catastrophic, `N = 51`), and `>= 0.6` gives 93.55% agreement (3.23% catastrophic, `N = 31`).
- **Gold-standard deep-stack benchmark (`N = 428` galaxies, `1,705` visit measurements):** Against full-depth multi-roll EDF-N galaxies (`spe_z_prob >= 0.99`, `spe_z_rel >= 0.5`, corroborated by `phz_median` within 15%), single-visit `spe_z_prob in [0.990, 0.999)` still fails catastrophically **33.33%** of the time (`N = 189`), and `spe_z_prob >= 0.999` still fails **19.46%** of the time (`N = 298`)—a >195x miscalibration relative to `1 - spe_z_prob`.
- **Independent ground-based slit-spectroscopy truth (`SDSS DR18 SpecObj`, `zWarning = 0`):** Cross-matching 3,491 SDSS DR18 spectra against 200,000 bright (`flux_h_templfit > 15 uJy`) Euclid DR1 Wide Survey sources in `RA 254-264, Dec 55-62` within `1.0"` yields **717** matches vs **7** matches under a `+60"` Declination shift (**0.98% empirical false-match rate**).
  - **Blind benchmark recovery:** SDSS QSOs whose real broad lines fall in the Euclid Red Grism (`0.90 <= z_SDSS <= 1.82`, `spe_z_prob >= 0.99`) are recovered to `< 1%` in **12 / 19 (63.2%)** cases (and **3 / 5** at `spe_z_rel >= 0.5`).
  - **Low-z galaxy & star intrusion:** Among 509 matched SDSS galaxies (`z_SDSS < 0.5`), 132 receive `spe_class = 'galaxy'` and `spe_z_prob >= 0.99`; **128 / 132 (97.0%)** are catastrophic failures, with **83** placed inside Euclid's primary H-alpha cosmology window (`0.90 <= z <= 1.82`). Even at `spe_z_rel >= 0.5`, **12 / 12 (100%)** fail. Among 118 SDSS-confirmed stars, 97 are typed `spe_class = 'galaxy'`, 39 receive `spe_z_prob >= 0.99` (22 in `[0.90, 1.82]`), and 2 pass `spe_z_rel >= 0.5`.
- **Exact NIR-line aliasing vs shuffled null:** Among the 12 high-reliability (`spe_z_rel >= 0.5`, up to `0.849`) SDSS low-z galaxy failures, **4 / 12** lock onto `(1 + z_EUC)/(1 + z_SDSS) = 1.953 ± 0.025` (**Pa-beta 12818 A / H-alpha 6563 A**, vs `2.00` shuffled-redshift null) and **3 / 12** lock onto `1.650 ± 0.025` (**He I 10830 A / H-alpha 6563 A**, vs `0.52` shuffled null).
- **Mitigation & honest null:** Adding Euclid `phz_median` concordance (`|z_spe - z_phz|/(1+z_phz) < 0.15`) to `spe_z_rel >= 0.5` brings EDF-N visit-to-visit agreement to **97.67%** with **0.0% catastrophic failures** (`N = 43`, retaining 84% of the `z_rel >= 0.5` sample) while rejecting **100%** of SDSS low-z galaxy and star intruders (`0 / 190` survive). Separately, a close-pair test in the multi-roll EDF-N deep stack found **no excess** of single-member `phz` ghosts at `< 2"` (`15.8%`, `N = 19`) vs `10-25"` (`21.1%`, `N = 57`).

## Measured
- **EDF-N footprint:** `RA 269.2-269.7 deg, Dec 65.7-66.2 deg`; `10,944` deep-stack SPE sources, `40,960` matched single-visit measurements (`< 0.35"`), `428` gold-standard corroborated galaxies.
- **EDF-N visit-to-visit (`spe_z_prob >= 0.99`):** `z_rel >= 0.0`: 21.07% agree / 67.72% cat (`N = 1,239`); `>= 0.1`: 33.69% / 53.76% (`N = 558`); `>= 0.2`: 45.89% / 41.10% (`N = 292`); `>= 0.3`: 62.28% / 26.95% (`N = 167`); `>= 0.4`: 76.29% / 17.53% (`N = 97`); `>= 0.5`: 90.20% / 5.88% (`N = 51`); `>= 0.6`: 93.55% / 3.23% (`N = 31`).
- **EDF-N visit-to-visit with `|z_spe - z_phz|/(1+z_phz) < 0.15`:** `z_rel >= 0.0`: 63.17% / 26.06% (`N = 353`); `>= 0.3`: 89.22% / 3.92% (`N = 102`); `>= 0.5`: 97.67% / 0.00% (`N = 43`).
- **SDSS DR18 x Euclid DR1 Wide (`RA 254-264 deg, Dec 55-62 deg`, `flux_h_templfit > 15 uJy`):** `717` matches (`< 1.0"`), `7` null matches (`+60"` Dec). Breakdown at `spe_class = 'galaxy'`, `spe_gal_error_flag = 0`, `spe_z_prob >= 0.99`: SDSS `GALAXY` `128/132` cat (`12/12` at `z_rel >= 0.5`); SDSS `QSO` `23/49` cat (`2/5` at `z_rel >= 0.5`); SDSS `STAR` `39/39` cat (`2/2` at `z_rel >= 0.5`).

## Inferred
- `spe_z_prob` measures local PDF peak concentration around a single template minimum, not global redshift purity; using `spe_z_prob >= 0.99` without `spe_z_rel` and `phz` concordance admits severe contamination from continuum/noise fits and bright low-z NIR-line (Pa-beta, He I) interlopers.
- The inverted brightness failure observed in EDF-N (`H < 21` galaxies fail more often visit-to-visit than `H = 21-22.5` galaxies) is explained by bright low-z galaxies and stars whose H-alpha falls outside the Red Grism (`1.25-1.85 um`) yet produce spurious `spe_z_prob >= 0.99` fits inside `0.90 <= z <= 1.82`.

## Confidence
High (directly measured empirical rates on `1,239` repeat-visit EDF-N galaxies and `717` SDSS DR18 ground-truth spectra with `< 1%` cross-match false-positive control).

## Left out
- Each synchronous TAP query to ESA Euclid DR1 caps at `50,000` rows: the EDF-N `deep_visits` pull reached `50,000` rows (`40,960` matched within `0.35"` to `edfn_deep`), and each of the four `RA 254-264 deg` Wide Survey strips reached `50,000` rows (`200,000` total, `flux_h_templfit > 15 uJy`). This limits spatial completeness within the wide box but does not bias the per-object SDSS ground-truth failure rates.
- Sources with `spe_gal_error_flag != 0` or `spe_rank > 0` were excluded to reflect standard science-catalog usage.

## Open questions
- Extending the ground-based spectroscopic cross-match to **DESI DR1** (which reaches fainter `0.9 < z < 1.6` emission-line galaxies than SDSS) will directly calibrate the `spe_z_rel >= 0.5` + `PHZ` purity curve at `H = 21-24` against external slit spectra rather than multi-visit self-consistency alone.

## Reproduce
Run `python3 findings/code/euclid-dr1-spe-reliability-audit/audit_euclid_spe.py --fetch --data-dir ./euclid_audit_cache --out results.json` (requires Python 3 and `requests`). All quoted numbers match `findings/code/euclid-dr1-spe-reliability-audit/results.json`.

## Corrections
- 2026-12-14: Initial audit entry created.
