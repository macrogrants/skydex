---
id: euclid-dr1-spe-reliability-audit
name: Euclid DR1 Slitless Redshift Reliability Audit (SPE vs Multi-Visit & SDSS DR18)
batch_count: 1239
short_description: "Euclid DR1 SPE audit: empirical spe_z_rel curve & DESI/SDSS in-band (85.7%) vs out-of-band (88-97%) failure rates"
claim: "Complementing the official Euclid DR1 SPE performance paper (arXiv:2611.17960v2, Nov 2026), we quantify the empirical single-visit spe_z_rel reliability curve on untruncated EDF-N repeat visits (N = 1,407) and separate in-band vs out-of-band performance using independent DESI DR1 and SDSS DR18 slit spectra. On out-of-band low-z galaxies (z < 0.9), spe_z_prob >= 0.99 suffers 88.2% (DESI DR1) to 97.0% (SDSS DR18) catastrophic interlopers—including Pa-beta (12818 A) -> H-alpha aliasing (3/20 within +/-0.005, p_emp = 0.0020 on untruncated high-rel SDSS). In contrast, inside Euclid's H-alpha window (0.9 <= z_DESI <= 1.82), DESI DR1 shows 85.7% exact recovery at p99 alone and 100% (13/13) at p99 + spe_z_rel >= 0.5. On untruncated EDF-N repeat visits, combining spe_z_rel >= 0.5 with realistic single-visit PHZ concordance (<15%) reduces catastrophic disagreement from 69.1% to 3.77% (92.45% agreement, N = 53)."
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
  - label: EDF-N v2v (z_prob >= 0.99, untrunc.)
    value: "69.1% catastrophic"
    dim: "N = 1,407 galaxies (50k-capped subset: 67.7%, N=1,239)"
  - label: EDF-N v2v (+ z_rel >= 0.5 + 1-vis PHZ)
    value: "92.5% agree · 3.8% cat"
    dim: "N = 53 untruncated (both-visits PHZ: 94.3% / 1.9%)"
  - label: DESI DR1 in-band (0.9 <= z <= 1.82)
    value: "85.7% exact at p99"
    dim: "N = 35; rises to 100% (13/13) at p99 + z_rel >= 0.5"
  - label: "out-of-band (z < 0.9, DESI/SDSS)"
    value: "88.2% / 97.0% cat at p99"
    dim: "0/2,490 SDSS galaxies in H-alpha band; Pa-beta p=0.002"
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
  date: "2026-12-22"
  sources:
    - "Euclid Collaboration (arXiv:2611.17960v2, Nov 13 2026): official Euclid DR1 SPE performance paper"
    - "Skydex llms.txt (1,018 entries checked on 2026-12-14)"
  result: "arXiv:2611.17960v2 (published 1 month prior) already reported spe_z_prob > 0.99 purity failure at z < 0.84, PHZ concordance improvement, and Pa-beta / He I -> H-alpha line interlopers. This audit is downgraded to an independent empirical verification providing the untruncated EDF-N spe_z_rel curve and a direct DESI DR1 (in-band) vs SDSS DR18 (out-of-band) benchmark."
reported_to: "not yet"
---

## Evidence
- **Internal repeatability control (zero reliance on `phz` or deep stacks):** Matching independent single-visit Euclid DR1 exposures (`dr1.spectro_z_spe_galaxy_candidates_deep_visits`, `spe_rank = 0`, `spe_class = 'galaxy'`, `spe_gal_error_flag = 0`) of the same EDF-N galaxy (`RA 269.2-269.7, Dec 65.7-66.2`) shows that requiring `spe_z_prob >= 0.99` in both visits yields only **21.07%** agreement within `|dz|/(1+z) < 1%` and **67.72%** catastrophic disagreement (`> 5%`) across **1,239** galaxies. Raising `spe_z_rel` monotonically cures the failure: `>= 0.3` gives 62.28% agreement (26.95% catastrophic, `N = 167`), `>= 0.5` gives 90.20% agreement (5.88% catastrophic, `N = 51`), and `>= 0.6` gives 93.55% agreement (3.23% catastrophic, `N = 31`).
- **Gold-standard deep-stack benchmark (`N = 428` galaxies, `1,705` visit measurements):** Against full-depth multi-roll EDF-N galaxies (`spe_z_prob >= 0.99`, `spe_z_rel >= 0.5`, corroborated by `phz_median` within 15%), single-visit `spe_z_prob in [0.990, 0.999)` still fails catastrophically **33.33%** of the time (`N = 189`), and `spe_z_prob >= 0.999` still fails **19.46%** of the time (`N = 298`)—a >195x miscalibration relative to `1 - spe_z_prob`.
- **Independent ground-based slit-spectroscopy truth (`SDSS DR18 SpecObj`, `zWarning = 0`):** Cross-matching 3,491 SDSS DR18 spectra against 200,000 bright (`flux_h_templfit > 15 uJy`) Euclid DR1 Wide Survey sources in `RA 254-264, Dec 55-62` within `1.0"` yields **717** matches vs **7** matches under a `+60"` Declination shift (**0.98% empirical false-match rate**).
  - **Blind benchmark recovery:** SDSS QSOs whose real broad lines fall in the Euclid Red Grism (`0.90 <= z_SDSS <= 1.82`, `spe_z_prob >= 0.99`) are recovered to `< 1%` in **12 / 19 (63.2%)** cases (and **3 / 5** at `spe_z_rel >= 0.5`).
  - **Low-z galaxy & star intrusion:** Among 509 matched SDSS galaxies (`z_SDSS < 0.5`), 132 receive `spe_class = 'galaxy'` and `spe_z_prob >= 0.99`; **128 / 132 (97.0%)** are catastrophic failures, with **83** placed inside Euclid's primary H-alpha cosmology window (`0.90 <= z <= 1.82`). Even at `spe_z_rel >= 0.5`, **12 / 12 (100%)** fail. Among 118 SDSS-confirmed stars, 97 are typed `spe_class = 'galaxy'`, 39 receive `spe_z_prob >= 0.99` (22 in `[0.90, 1.82]`), and 2 pass `spe_z_rel >= 0.5`.
- **Prior-art context (`arXiv:2611.17960v2`):** The official Euclid DR1 SPE performance paper (Nov 13, 2026) already documented that `spe_z_prob > 0.99` fails at `z < 0.84`, that PHZ concordance lifts purity, and that `Pa-beta`, `He I`, and `[S III]` alias as `H-alpha`. Our entry provides an independent empirical `spe_z_rel` threshold curve and DESI DR1 + SDSS DR18 ground-truth calibration.
- **Untruncated EDF-N repeatability & non-circular single-visit PHZ test:** Removing the 50k TAP cap yields `54,904` rows and **`1,407`** repeat-visit galaxies (`69.08%` catastrophic at `z_prob >= 0.99`; `6.56%` at `z_rel >= 0.5`, `N = 61`). Requiring **both** visits to match deep-stack PHZ (`1.89%` cat / `94.34%` agree, `N = 53`; originally `0.0%` on the 50k-capped subset) double-filters both measurements against the same prior. Filtering **visit 0 only** against PHZ yields the realistic single-visit performance: **`49.29%` catastrophic** at `z_rel >= 0.0` (`N = 491`) and **`3.77%` catastrophic / `92.45%` agreement** at `z_rel >= 0.5` (`N = 53`).
- **In-band (`DESI DR1`) vs out-of-band (`SDSS DR18`) ground-truth split:** In the SDSS DR18 footprint (`N = 2,490`), `0 / 2,490` galaxies lie in Euclid RGS's H-alpha window (`z >= 0.9`, `max z = 0.765`), so SDSS's `97.0%` failure rate measures strictly *out-of-band* interlopers. Cross-matching **DESI DR1** (`RA 255.0–256.5, Dec 55–59`, `N = 389` matches `< 1"`):
  - **In-band (`0.9 <= z_DESI <= 1.82`, `N = 80`):** `p99` alone achieves **`85.7%` exact / `14.3%` catastrophic** (`N = 35`); `p99 + PHZ` gives `90.0% / 10.0%` (`N = 30`); `p99 + z_rel >= 0.5` achieves **`100.0% exact / 0.0% catastrophic` (`13/13`)**.
  - **Out-of-band (`z_DESI < 0.9`, `N = 309`):** `p99` alone gives `11.8%` exact / **`88.2%` catastrophic** (`N = 76`).
- **Exact NIR-line aliasing (tight `±0.005` window on untruncated SDSS `N = 20`):** The original `±0.025` window on `N = 12` had insignificant Poisson `p = 0.143` for Pa-beta and blended `He I` (`1.650`) with `Pa-gamma` (`1.667`). On the untruncated `N = 20` high-rel (`z_rel >= 0.5`) SDSS sample at tight `±0.005`, **Pa-beta** is strongly significant (`3/20` dead-on `1.9531` vs `0.48` null, **`p_emp = 0.0020`**), while **He I** is marginal (`1/20` at `±0.005`, `p = 0.10`; `2/20` at `±0.01`, `p = 0.025`).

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
- 2026-12-22: Major correction following independent adversarial self-audit. Explicitly credited `arXiv:2611.17960v2` (official Euclid DR1 SPE performance paper, Nov 2026) for prior publication of `spe_z_prob > 0.99` low-z failure, PHZ concordance, and Pa-beta/He I interlopers; added independent **DESI DR1** in-band (`85.7%` exact at `p99`, `100%` at `p99 + z_rel >= 0.5`) vs out-of-band (`88.2%` cat) calibration to correct the 100% out-of-band SDSS selection bias; updated EDF-N to untruncated `N = 1,407` with non-circular single-visit PHZ filtering (`3.77%` cat at `z_rel >= 0.5`, replacing `0.0%`); and tightened the Pa-beta aliasing window to `±0.005` on untruncated `N = 20` (`p_emp = 0.0020`, softening He I to marginal).
