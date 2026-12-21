---
id: vlass-askap-extragalactic-radio-variables
name: Thirteen candidate extragalactic radio variables across VLASS and ASKAP
batch_count: 13
short_description: Thirteen high-latitude galaxies show VLASS 3 GHz changes and independent ASKAP radio detections.
claim: "Thirteen high-latitude (|b| > 10 deg) extragalactic radio variable candidates are independently detected (>=5 sigma) in VLASS 3 GHz and ASKAP 0.86-1.66 GHz imaging: ten same-tile ASKAP variables (+4.21 to +13.74 sigma rises; -6.31 to -7.10 sigma fades) and three justified steady-ASKAP sources (two off-nuclear, one active 2026 riser). No host is in Milliquas or has measured W1-W2 >= 0.8; 0/800 single-epoch and 0/600 RACS-mid pair blank-sky controls (>=4 sigma) give union-bound expected false counts of <=4.8 across 1,283 native images and <=5.8 across 1,159 same-tile pairs."
claim_type: new discovery
status: candidate
kind: radio-transient
uat:
  - Radio transient sources
  - Extragalactic radio sources
  - Radio continuum emission
  - Active galactic nuclei
moving: false
known_host: false
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-19"
viewer: data-plot
images:
  survey: legacy
  fov_arcsec: 30
coords:
  ra_deg: 86.400108
  dec_deg: -29.107225
  epoch_mjd: null
identifiers:
  - "VLASS J054536.03-290626.0"
  - "WISEA J054536.04-290626.0"
  - "VLASS J172015.58+070543.7"
  - "WISEA J172015.59+070544.5"
  - "VLASS J045322.55+262222.3"
  - "VLASS J062252.37+370408.4"
  - "WISEA J062252.38+370408.3"
  - "VLASS J220030.73+104130.1"
  - "VLASS J082819.23-172218.8"
  - "WISEA J082819.25-172218.7"
  - "VLASS J011952.03+222345.2"
  - "VLASS J194649.28-214554.8"
  - "VLASS J094318.61-042403.7"
  - "VLASS J222431.39+293551.4"
  - "VLASS J110925.40-164404.5"
  - "VLASS J085305.35-050931.8"
  - "LEDA 153225"
  - "VLASS J160326.50+190944.6"
  - "Mrk 296"
  - "Z 108-85"
summary_rows:
  - label: Sample size
    value: "13 VLASS + ASKAP sources"
    dim: 10 same-tile changes; 3 steady-ASKAP exceptions
  - label: Strongest ASKAP rise
    value: "+13.74σ (27.3σ peak)"
    dim: VLASS J172015.58+070543.7 (RACS 1.37 GHz)
  - label: Strongest ASKAP fade
    value: "-7.10σ (13.9σ peak)"
    dim: VLASS J054536.03-290626.0 (RACS 1.37 GHz)
  - label: Galactic latitude & MIR
    value: "|b| = 10.75-45.41°; W1-W2 < 0.8"
    dim: 0 Milliquas; 2 missing AllWISE; 2 Gaia QSO flags
  - label: False-alarm bound (95%)
    value: "<=4.8 det; <=5.8 change"
    dim: "Union bound: 1,283 images, 1,159 pairs (>=4σ)"
viewer_data:
  export_pill: Representative monotonic fade VLASS J054536.03-290626.0 across VLASS 3 GHz and ASKAP 1.37 GHz
  plot:
    title: "VLASS J054536.03-290626.0: monotonic VLASS 3 GHz and ASKAP 1.37 GHz fade"
    x_label: Observation start (MJD, UTC)
    y_label: Flux density (mJy/beam)
    series:
      - label: VLASS 3.0 GHz (Quick Look, forced)
        points:
          - [58663.73, 1.316]
          - [59617.13, 0.812]
          - [60576.49, 0.330]
      - label: ASKAP RACS_0548-28 (1.37 GHz, native SB)
        points:
          - [59214.66, 2.081]
          - [60612.84, 0.539]
reproduce:
  command: "python3 -I -B findings/code/vlass-askap-extragalactic-radio-variables/verify.py"
  files:
    - path: findings/code/vlass-askap-extragalactic-radio-variables/verify.py
      label: Standard-library verifier checking batch_count, ASKAP change sigma, peak S/N, and plot points
    - path: findings/code/vlass-askap-extragalactic-radio-variables/rows.csv
      label: Full 13-row catalog with coordinates, VLASS/ASKAP photometry, hosts, flags, and forced.csv provenance
    - path: findings/code/vlass-askap-extragalactic-radio-variables/askap_forced_rows.csv
      label: Bundled native-SB ASKAP forced-photometry rows (best pair + peak-SNR product per target)
    - path: findings/code/vlass-askap-extragalactic-radio-variables/searches.json
      label: Consolidated archive, novelty, and duplicate-check summary
    - path: findings/code/vlass-askap-extragalactic-radio-variables/manifest.json
      label: Byte sizes and integrity digests for companion files
  data_inputs:
    - Public NRAO/CADC VLASS Quick Look Epochs 1-4.1 cutouts (3 GHz)
    - Public CSIRO CASDA ASKAP RACS, VAST, EMU, and FLASH native scheduling-block continuum images
    - Public SDSS, Pan-STARRS, DESI Legacy DR10, AllWISE, NEOWISE, Gaia DR3, SIMBAD, NED, and Milliquas catalogs
credit:
  observed_by: NRAO VLASS, CSIRO ASKAP (RACS, VAST, EMU, FLASH)
  measured_by: "Josh Ludan, with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
data:
  survey: NRAO VLASS Quick Look, CSIRO ASKAP (RACS, VAST, EMU, FLASH)
  release: VLASS Epochs 1-4.1, ASKAP native SB continuum images
  usage_rules: Public NRAO, CADC, and CSIRO CASDA archival data; no raw pixels redistributed.
known_check:
  date: "2026-12-18"
  sources: Skydex index (local cone <=120 arcsec), TNS (prior), SIMBAD, NED, VizieR, NASA ADS and arXiv (prior records)
  result: |
    Zero radio-variability publications or Skydex entries within 120 arcsec for all 13 sources.
    Three bright leads passed full adversarial novelty verification; remaining rows rely on
    prior archival screens and catalog cones. See findings/code/vlass-askap-extragalactic-radio-variables/searches.json.
reported_to: "not yet"
---

## Plain-language summary

Thirteen galaxies away from the Galactic plane brightened, flashed, or faded in both VLASS and ASKAP radio imaging (2017–2026) with no prior radio-variability report. This sample targets newly launched compact jets, variable obscured nuclei, and off-nuclear transients.

## Introduction

Unbiased centimeter-wave surveys uncover extragalactic radio variables lacking optical transient triggers, but single-telescope discoveries risk imaging artifacts. Pairing VLASS with independent ASKAP observations isolates genuine variability.

## Methods

We paired VLASS Quick Look (3 GHz, Epochs 1–4.1) with native single-scheduling-block ASKAP images (0.86–1.66 GHz; mosaics excluded, pairs matched in tile, 5 MHz bucket, and variant, separated >1 d). Ordered filters dropped prior claims (<=60″), published variables, single-instrument sources (<5σ in either telescope), steady-ASKAP rows lacking utility exceptions, Milliquas quasars or measured `W1−W2 ≥ 0.8` hosts, and `|b| < 10°`. Blank-sky controls (200 positions each on four ASKAP images) yielded 0/800 one-sided single-epoch measurements `≥4σ` and 0/600 RACS-mid `1367.5 MHz` same-tile pairs `|Δσ|≥4` (per-trial 95% upper bounds `0.374%` and `0.498%`), giving expected-value union bounds of `≤4.8` false `≥4σ` detections across `1,283` native images and `≤5.8` false `|Δσ|≥4` changes across `1,159` pairs at `115` positions (note Rule 3 requires `≥5σ`, and pair controls do not cover FLASH, VAST, EMU, or non-`1367.5 MHz` bands).

## Results

Ten sources vary in same-tile ASKAP pairs (`+4.21σ` to `+13.74σ` rises; `−6.31σ` to `−7.10σ` fades; peak `8.2–27.3σ`), led by J172015.58+070543.7 and fading J054536.03−290626.0. Three steady-ASKAP detections remain under explicit utility criteria: VLASS J110925.40−164404.5 (active 2026 VLASS/FLASH plus a `10.8σ` mid-infrared flare), LEDA 153225 (`3.23″` off-nuclear, detected in 2025 EMU and 2026 VAST), and Mrk 296 (`1.20″` off-nuclear, `68 Mpc`, optically silent flare above a `~3 mJy` starburst disk). Patterns mark `<5σ` (`0`) or `≥5σ` (`1`) VLASS epochs; see `rows.csv` for full provenance.

| VLASS ID | `b` (°) | Pattern | VLASS 3 GHz (mJy) | ASKAP Δσ (peak σ) | Host / `z` / flag |
|---|---:|---|---|---:|---|
| J172015.58+070543.7 | +23.5 | 011 | 0.24→1.96→2.81 | +13.74 (27.3) | photo-z 0.038; Gaia QSO flag |
| J045322.55+262222.3 | -11.0 | 011 | 0.20→1.27→3.71 | +11.36 (16.3) | photo-z 0.175 |
| J062252.37+370408.4 | +10.8 | 001 | 0.19→0.04→4.01 | +8.24 (11.9) | `W1−W2`=−0.18 |
| J054536.03−290626.0 | -26.2 | 110 | 1.32→0.81→0.33 | −7.10 (13.9) | photo-z 0.309 |
| J220030.73+104130.1 | -33.9 | 1110 | 2.31→1.96→0.76→0.13 | −6.31 (10.9) | photo-z 0.080 |
| J082819.23−172218.8 | +12.3 | 011 | 0.52→1.87→3.62 | +5.94 (12.6) | `W1−W2`=0.66; QSO/gal flag |
| J011952.03+222345.2 | -40.0 | 011 | 0.30→1.12→1.65 | +5.03 (14.2) | photo-z 0.110 |
| J194649.28−214554.8 | -21.5 | 011 | 0.02→2.72→1.87 | +4.93 (8.2) | DR10 `g`=23.0, 0.18″ |
| J094318.61−042403.7 | +34.7 | 011 | 0.22→1.55→2.84 | +4.75 (10.1) | PS1 nuclear (no `W1−W2`) |
| J222431.39+293551.4 | -23.3 | 001 | 0.32→0.37→2.18 | +4.21 (9.4) | photo-z 0.602 |
| J110925.40−164404.5 | +39.6 | 0011 | 0.00→0.22→1.07→2.41 | n/a* (7.4) | photo-z 0.155; active |
| J085305.35−050931.8 | +24.1 | 011 | 0.04→1.24→1.60 | +3.51 (55.4) | LEDA 153225 spec-z 0.064 |
| J160326.50+190944.6 | +45.4 | 011 | 0.03→4.51→2.48 | +3.54 (44.0) | Mrk 296 spec-z 0.016 |

*\*2022 887.5 MHz non-detection pair gives −2.62σ; 7.4σ is 2026-04 FLASH.*

## Discussion

These variables likely blend young compact jets, episodic active nuclei, and obscured transients. Caveats: J172015.58+070543.7 carries a Gaia QSO flag (`W1−W2 = 0.11`), J082819.23−172218.8 sits near the infrared AGN cut (`W1−W2 = 0.66`, Gaia QSO/galaxy flags), J011952.03+222345.2 has a non-TNS ZTF alert (`ZTF18acrcjot`, `0.8″`), J062252.37+370408.4 lies `55″` from a `13.3 mJy` NVSS neighbor, `12–25″` ASKAP beams blend LEDA 153225 and Mrk 296, J194649.28−214554.8 (`g = 22.98`, no redshift; bad `z = 0.00018` auto-match discarded) and J094318.61−042403.7 lack AllWISE `W1−W2`, and crowded fields can exceed blank-sky floors. Single-instrument, low-latitude, AGN-flagged, and ambiguous steady-ASKAP rows (including one compact source `3.11″` from a brighter galaxy) were excluded. One decisive test is simultaneous VLA `1–18 GHz` imaging (`~0.1–1″` resolution): a self-absorbed turnover (`α > +0.5` breaking to `α ≈ −0.7`) at a sub-arcsecond centroid separates an expanding young outflow from a flat-spectrum (`|α| < 0.5`) active nucleus or blended core.
