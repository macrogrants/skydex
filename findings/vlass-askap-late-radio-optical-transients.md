---
id: vlass-askap-late-radio-optical-transients
name: Late GHz radio detections of eleven known optical transients in VLASS and ASKAP
batch_count: 11
short_description: Eleven optical transients from ZTF and ATLAS show unreported late GHz radio emission in VLASS and ASKAP imaging.
claim: Eleven previously reported optical transients detected by ZTF and ATLAS show unreported centimeter-wave radio emission independently confirmed (>=5 sigma) in both VLASS 3 GHz and ASKAP 0.86-1.66 GHz imaging, comprising seven same-tile ASKAP variables (-6.33 to +15.63 sigma) and four post-optical steady-ASKAP detections including SN 2021aadd and AT 2025nfh. Blank-sky controls (0/800 single-epoch, 0/600 RACS-mid pairs at >=4 sigma) yield union-bound expected false counts of <=4.8 across 1,283 native images and <=5.8 across 1,159 same-tile pairs (115 positions), before applying the <=0.45 arcsec optical coincidence.
claim_type: new observation
status: candidate
kind: radio-transient
uat:
  - Radio transient sources
  - Supernovae
  - Transient sources
  - Time domain astronomy
moving: false
known_host: true
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-19"
viewer: data-plot
images:
  survey: legacy
  fov_arcsec: 30
coords:
  ra_deg: 236.538653
  dec_deg: -20.630519
  epoch_mjd: null
identifiers:
  - "AT 2022ho"
  - "AT 2020fyx"
  - "ZTF20aatutya"
  - "AT 2022rx"
  - "ZTF22aaafbtr"
  - "ZTF22aaayihv"
  - "AT 2020mxi"
  - "ZTF20abfyvub"
  - "AT 2021ahvo"
  - "ZTF17aadqidc"
  - "SDSS J100313.78+283944.6"
  - "AT 2019aaam"
  - "ZTF19abxrrcj"
  - "AT 2021acpc"
  - "ZTF21acjntuy"
  - "AT 2025nfh"
  - "ZTF25aaukruv"
  - "SN 2021aadd"
  - "Z 426-36"
  - "AT 2019df"
  - "ZTF19aaagneg"
  - "AT 2019csp"
  - "ZTF19aaodsgj"
summary_rows:
  - label: Sample size
    value: "11 optical transients"
    dim: 7 ASKAP same-tile changes; 4 post-optical steady
  - label: Lead detection
    value: "AT 2022ho (+15.63σ ASKAP)"
    dim: 0011 rise to 2.63 mJy VLASS, 5.35 mJy RACS
  - label: Notable inclusion
    value: "AT 2025nfh (FLASH 6.30σ)"
    dim: Only dual-radio survivor of SN 2022yjl/AT 2023prl trio
  - label: Optical coincidence
    value: "0.05-0.45″ offsets"
    dim: 10 unclassified ATs + 1 Type Ib supernova
  - label: False-alarm bound (95%)
    value: "<=4.8 det; <=5.8 change"
    dim: "Union bound: 1,283 images, 1,159 pairs (>=4σ)"
viewer_data:
  export_pill: Lead target AT 2022ho multi-epoch VLASS 3 GHz and ASKAP 1.37 GHz rise
  plot:
    title: "AT 2022ho: delayed VLASS 3 GHz and ASKAP 1.37 GHz radio rise"
    x_label: Observation start (MJD, UTC)
    y_label: Flux density (mJy/beam)
    series:
      - label: VLASS 3.0 GHz (Quick Look, forced)
        points:
          - [58164.55, -0.070]
          - [59156.77, 0.037]
          - [60108.17, 1.511]
          - [61074.53, 2.634]
      - label: ASKAP RACS_1556-18 (1.37 GHz, native SB)
        points:
          - [59275.92, 0.448]
          - [60655.14, 5.345]
reproduce:
  command: "python3 -I -B findings/code/vlass-askap-late-radio-optical-transients/verify.py"
  files:
    - path: findings/code/vlass-askap-late-radio-optical-transients/verify.py
      label: Standard-library verifier checking batch_count, ASKAP change sigma, peak S/N, and plot points
    - path: findings/code/vlass-askap-late-radio-optical-transients/rows.csv
      label: Full 11-row table with optical transients, VLASS/ASKAP photometry, timing, hosts, and forced.csv paths
    - path: findings/code/vlass-askap-late-radio-optical-transients/askap_forced_rows.csv
      label: Bundled native-SB ASKAP forced-photometry rows (best pair + peak-SNR product per target)
    - path: findings/code/vlass-askap-late-radio-optical-transients/searches.json
      label: Consolidated archive, optical light-curve, novelty, and duplicate-check summary
    - path: findings/code/vlass-askap-late-radio-optical-transients/manifest.json
      label: Byte sizes and integrity digests for companion files
  data_inputs:
    - Public NRAO/CADC VLASS Quick Look Epochs 1-4.1 cutouts (3 GHz)
    - Public CSIRO CASDA ASKAP RACS and FLASH native scheduling-block continuum images
    - Public ZTF (ALeRCE), ATLAS forced photometry, SDSS, Pan-STARRS, AllWISE, SIMBAD, NED, and TNS records
credit:
  observed_by: NRAO VLASS, CSIRO ASKAP (RACS, FLASH), ZTF, ATLAS
  measured_by: "Josh Ludan, with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
data:
  survey: NRAO VLASS Quick Look, CSIRO ASKAP (RACS, FLASH), ZTF, ATLAS
  release: VLASS Epochs 1-4.1, ASKAP native SB continuum images, ZTF/ATLAS light curves
  usage_rules: Public NRAO, CADC, CSIRO CASDA, ZTF, and ATLAS archival data; no raw pixels redistributed.
known_check:
  date: "2026-12-18"
  sources: Skydex index (local cone <=120 arcsec), TNS (prior), SIMBAD, NED, NASA ADS and arXiv (prior records)
  result: |
    All eleven optical transients have prior optical reports only; zero prior radio detections,
    VLASS variability papers, or Skydex entries within 120 arcsec appear in our archival logs.
    See findings/code/vlass-askap-late-radio-optical-transients/searches.json.
reported_to: "not yet"
---

## Plain-language summary

Eleven ZTF and ATLAS optical transients (2019–2025) later brightened in both VLASS and ASKAP radio imaging with no prior radio detections reported. Several are off-nuclear or hostless, pointing to delayed shocks or energetic outflows years after the optical outburst.

## Introduction

Few optical transients receive late-time centimeter-wave follow-up, leaving delayed circumstellar interaction poorly sampled. Archival VLASS and ASKAP imaging recovers these radio counterparts without new telescope time.

## Methods

We cross-matched VLASS Quick Look (3 GHz, Epochs 1–4.1) and native single-scheduling-block ASKAP images (0.86–1.66 GHz; mosaics excluded, pairs matched in tile, 5 MHz bucket, and variant, >1 d apart) against ZTF and ATLAS optical positions. Six filters excluded prior claims (<=60″), published radio detections, single-instrument radio sources, steady-ASKAP rows unless post-optical with utility exceptions, AGN hosts where measured, and `|b| < 10°` sightlines unless clearly extragalactic. Four 200-position blank-sky ASKAP controls yielded 0/800 one-sided single-epoch detections `≥4σ` and 0/600 RACS-mid `1367.5 MHz` same-tile pairs `|Δσ|≥4` (per-trial 95% upper bounds `0.374%` and `0.498%`), giving expected-value union bounds of `≤4.8` across `1,283` native images and `≤5.8` across `1,159` pairs (`115` positions) before `≤0.45″` optical coincidence (note Rule 3 requires `≥5σ`, and pair controls do not cover FLASH or non-`1367.5 MHz` bands).

## Results

Seven transients vary in same-tile ASKAP pairs (`+4.27σ` to `+15.63σ`; one `−6.33σ` fade; peak `7.6–22.6σ`), led by AT 2022ho (`6.15″` off-nuclear). Four post-optical steady-ASKAP detections remain: AT 2025nfh (`FLASH` `6.30σ`, 2026-10-10, after a `−0.5σ` pre-optical limit; `0/200` blank-sky), Type Ib SN 2021aadd (`1367.5 MHz` pre-SN `2.92σ` and Dec 2024 `1.99σ`, bracketing post-SN `10.83σ` at `943.5 MHz` and `7.48σ` at `887.5 MHz`), AT 2019df (`5.01″` off-nuclear, `9.84σ`), and hostless AT 2019csp (`+35 d` VLASS flash, `6.40σ` ASKAP fading `−3.43σ`). Full provenance lives in `rows.csv`.

| Optical ID | `b` (°) | Opt. epoch | VLASS 3 GHz (mJy) | ASKAP Δσ (peak σ) | Offset / `z` |
|---|---:|---|---|---:|---|
| AT 2022ho | +26.2 | 2022-01 | −0.07→0.04→1.51→2.63 | +15.63 (22.6) | 6.15″; photo-z 0.047 |
| AT 2020fyx | +22.7 | 2020-03 | 0.08→1.00→1.63 | +10.73 (16.7) | 10.14″ outskirts |
| AT 2022rx | +53.5 | 2022-02 | −0.07→0.06→5.56 | +9.31 (12.5) | 0.27″ nuclear |
| AT 2020mxi | +9.4 | 2020-06 | −0.01→1.98→0.14 | −6.33 (12.2) | 1.25″; ext. PS1 |
| AT 2021ahvo | +53.0 | 2021-01 | 0.43→1.94→1.37 | +5.78 (10.7) | 0.40″; spec-z 0.087 |
| AT 2019aaam | -24.5 | 2019-09 | 0.10→−0.01→1.20 | +5.49 (9.2) | 0.24″ compact |
| AT 2021acpc | +9.0 | 2021-10 | 0.00→0.20→2.64 | +4.27 (7.6) | 0.09″; ext. PS1 |
| AT 2025nfh | -37.0 | 2025-05 | 0.08→−0.00→−0.03→0.90 | n/a (6.3) | Active 2026-10 |
| SN 2021aadd | -24.1 | 2021-10 | −0.03→−0.35→1.40→0.06 | +2.56 (10.8) | 10.23″; spec-z 0.017 |
| AT 2019df | -31.6 | 2019-01 | −0.02→1.19→0.62 | +2.28 (9.8) | 5.01″; photo-z 0.047 |
| AT 2019csp | +18.1 | 2019-04 | 2.53→0.40→0.24 | −3.43 (6.4) | Hostless (21.1″) |

## Discussion

These detections favor delayed circumstellar shocks, stripped-envelope outflows, or nuclear outbursts. Caveats: ten lack spectroscopic classes and seven lack redshifts; AT 2020mxi (`b = +9.4°`, ALeRCE auto-tagged `stellar` in a crowded field) and AT 2021acpc (`b = +9.0°`) stay because Pan-STARRS shows extended galaxies; SN 2021aadd lies `8.99–10.23″` from `Z 426-36` (probable-AGN tag), risking `15″` ASKAP blending; AT 2025nfh's `2026-10` FLASH rise over `2025-12` is `+2.3σ`; and AT 2019df and AT 2019csp (only 2 same-night ZTF detections) lack pre-optical ASKAP epochs. Strict two-instrument filtering dropped SN 2022yjl (`3.15σ`), AT 2023prl (`b = +7.1°`, `17″` blend, `4.12σ`), AT 2022fbz (pre-optical `5.68σ` mosaic host core), and AT 2021ckr (`b = +6.4°`, pre-optical `4.03σ`, dwarf-nova tag), plus northern single-instrument transients and standalones. One decisive test is two-epoch VLA `1–12 GHz` imaging (`~0.2–1″`, `3–6` months apart): a fading optically thin spectrum (`α ≈ −0.7`) within `0.5″` of the optical site separates transient ejecta from steady flat-spectrum (`|α| < 0.5`) host-core emission.
