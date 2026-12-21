---
id: vlass-j153859-0234-off-nuclear-radio-transient
name: Optically silent off-nuclear radio brightening in SDSS J153859.43+023455.0
short_description: A luminous radio source brightened off-center inside a nearby starburst galaxy with no detected optical flare.
claim: Coordinated VLASS Epoch 3.2 (1.80 ± 0.14 mJy/beam at 3 GHz, 13.0σ) and ASKAP RACS (2.21 ± 0.19 mJy/beam at 1.37 GHz, +5.84σ rise), supported by steady ASKAP VAST 888 MHz detections through 2025, reveal an unreported off-nuclear radio brightening (superposed on fainter starburst-host emission) 1.5–1.8″ (2.3–2.7 kpc) from the nucleus of SDSS J153859.43+023455.0 (z_spec = 0.075964). Reaching L_3GHz = 2.5 × 10²⁹ erg s⁻¹ Hz⁻¹ with no detected optical transient, it is a candidate obscured luminous supernova, off-nuclear tidal disruption event, or wandering active nucleus.
claim_type: new discovery
status: candidate
kind: radio-transient
uat:
  - Radio transient sources
  - Starburst galaxies
  - Radio continuum emission
moving: false
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-19"
viewer: data-plot
images:
  survey: legacy
  fov_arcsec: 48
coords:
  ra_deg: 234.748141
  dec_deg: 2.581836
  epoch_mjd: 60502.21
identifiers:
  - "VLASS J153859.55+023454.6"
  - "SDSS J153859.43+023455.0"
  - "2MASS J15385945+0234548"
  - "WISEA J153859.50+023454.6"
  - "DESI DR10 2346p025-6048"
  - "PS1 111092347476228892"
summary_rows:
  - label: VLASS 3.2 QL (3 GHz)
    value: 1.80 ± 0.14 mJy/beam (13.0σ)
    dim: 2024-07-11 (forced 1.74 mJy/beam)
  - label: ASKAP 1.37 GHz rise
    value: 2.21 ± 0.19 mJy/beam (+5.84σ)
    dim: RACS_1545+04 (2025-03-15)
  - label: ASKAP VAST 888 MHz
    value: 1.55–2.00 mJy/beam (7 epochs)
    dim: 2023-07 to 2025-07
  - label: 3 GHz luminosity
    value: 2.5 × 10²⁹ erg s⁻¹ Hz⁻¹
    dim: z_spec = 0.075964 (D_L = 355.6 Mpc)
  - label: Host offset
    value: 1.51″ (DR10) / 1.79″ (SDSS)
    dim: BPT star-forming starburst
viewer_data:
  export_pill: Multi-epoch VLASS and ASKAP radio light curve of VLASS J153859.55+023454.6
  plot:
    title: VLASS J153859.55+023454.6 radio turn-on (3 GHz and 0.89–1.66 GHz)
    x_label: Observation start (MJD, UTC)
    y_label: Flux density (mJy/beam)
    series:
      - label: VLASS 3 GHz (QL, forced)
        points:
          - [58597.37, 0.405]
          - [59542.71, 0.123]
          - [60502.21, 1.74]
      - label: ASKAP 0.89-1.66 GHz (RACS + VAST)
        points:
          - [59239.98603, 0.595]
          - [59587.06099, 0.743]
          - [59674.80625, 0.697]
          - [60130.58353, 1.74]
          - [60336.01297, 2.192]
          - [60479.51839, 1.709]
          - [60749.87665, 2.208]
reproduce:
  command: "python3 -I -B findings/code/vlass-j153859-0234-off-nuclear-radio-transient/verify.py"
  files:
    - path: findings/code/vlass-j153859-0234-off-nuclear-radio-transient/verify.py
      label: Standard-library verifier checking ASKAP rise, VLASS flux, spectral index, luminosity, and plot points
    - path: findings/code/vlass-j153859-0234-off-nuclear-radio-transient/radio_photometry.csv
      label: VLASS SE/QL and all ASKAP RACS/VAST forced-photometry measurements
    - path: findings/code/vlass-j153859-0234-off-nuclear-radio-transient/measurements.json
      label: Host SDSS/DR10/BPT parameters, optical limits, blank-sky controls, and derived quantities
    - path: findings/code/vlass-j153859-0234-off-nuclear-radio-transient/searches.json
      label: External archive and literature search log
    - path: findings/code/vlass-j153859-0234-off-nuclear-radio-transient/archive.json
      label: Public CADC, CASDA, SDSS, Legacy DR10, ZTF, and ATLAS identifiers
    - path: findings/code/vlass-j153859-0234-off-nuclear-radio-transient/manifest.json
      label: Byte sizes and integrity digests for bundled files
  data_inputs:
    - CADC VLASS1.2, VLASS2.2, and VLASS3.2 Quick Look (plus E1.2 SE) cutouts (T11t24.J153800+023000)
    - CSIRO CASDA ASKAP RACS and VAST native scheduling-block continuum images (RACS_1545+04, VAST_1531+00)
    - SDSS DR18 spectroscopy (593-52026-39), Legacy DR10 (2346p025), ALeRCE ZTF, and ATLAS forced photometry
credit:
  observed_by: NRAO VLASS, CSIRO ASKAP (RACS, VAST), SDSS, DESI Legacy Survey
  measured_by: "Josh Ludan, with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
data:
  survey: NRAO VLASS, CSIRO ASKAP RACS and VAST, SDSS DR18, Legacy DR10
  release: VLASS1.2–3.2, RACS and VAST native SB images, DR18, DR10
  usage_rules: Public NRAO, CSIRO CASDA, SDSS, NOIRLab, ZTF, and ATLAS archival data; no raw pixels redistributed.
known_check:
  date: "2026-12-18"
  sources: TNS (certified 60″ cone), NASA ADS (prior), arXiv, NED, VizieR (NVSS, FIRST, RACS-DR1, AllWISE, Gaia DR3), ALeRCE, Skydex
  result: |
    Zero TNS (certified 60″ cone, 2026-12-19), ADS, arXiv, NVSS, FIRST, RACS-DR1, ALeRCE, or Skydex transient
    entries exist for SDSS J153859.43+023455.0. Live SIMBAD CfA timed out (prior IDIA returned only the host galaxy).
    See findings/code/vlass-j153859-0234-off-nuclear-radio-transient/searches.json for full logs.
reported_to: not yet
---

## Plain-language summary

A compact radio source brightened off-center inside a nearby star-forming galaxy in 2022–2023 and remained bright into mid-2025, with no optical flash. Dust-hidden starburst transients flag extreme explosions or wandering black holes.

## Introduction

`SDSS J153859.43+023455.0` (`z_spec = 0.075964`, `D_L = 355.6 Mpc`) is a pure BPT star-forming galaxy (`log([N II]/Hα) = −0.70`, `log([O III]/Hβ) = +0.02`, `EW(Hα) = −77.6 Å`, `W1−W2 = +0.29`) with no NVSS, FIRST, or RACS-DR1 catalogue match. It hosted a bright off-nuclear radio brightening.

## Methods

We measured VLASS Epochs 1.2–3.2 (QL, E1.2 SE) and native ASKAP RACS/VAST images, alongside SDSS DR18 lines, Legacy DR10 (`2346p025`), ALeRCE ZTF, and ATLAS forced photometry (`MJD 57229–61311`). Of 200 blank-sky controls (`RACS_1545+04` and VLASS), zero reached `|Δσ| ≥ 5` (max `3.16`; `2.41`).

## Results

ASKAP `RACS_1545+04` (`1367.5 MHz`, `9.8×8.3″` beam) rises `+5.84σ` (`SB21985`→`SB71863`), corroborated by `SB58000` (`943.5 MHz`, `10.3σ`) and seven `VAST_1531+00` `887.5 MHz` epochs (`1.55–2.00 mJy/beam`, `2023-07` to `2025-07`). VLASS 3 GHz jumps from faint host-core emission (`0.41±0.16` forced, `0.51 mJy/beam` SE core peak in 2019; `0.12±0.14` forced at the E3 position in 2021) to `1.74 mJy/beam` forced (`1.80` peak, `2.16 mJy` integrated), giving `L_3GHz = 2.5 × 10²⁹ erg s⁻¹ Hz⁻¹` and a near-flat spectrum (`α = +0.04 ± 0.14` vs VAST, `23 d` gap; `−0.26 ± 0.15` vs `SB71863`, `248 d`). The E3.2 centroid sits `1.51″` (`DR10`, `2.25 kpc`) / `1.79″` (`SDSS`, `2.66 kpc`) off-nuclear and `5.81″` from `Gaia DR3 4424089410377274624`. ZTF has zero alerts; ATLAS shows `0/169` 30-d bins `≥5σ` (median 5σ: `c = 19.55`, `o = 19.02 mag`).

| Date | Survey (GHz) | mJy/beam | S/N |
|---|---|---:|---:|
| 2021-01-25 | RACS SB21985 (1.37) | `0.60±0.20` | `2.9σ` |
| 2021-11-24 | VLASS 2.2 QL (3.0) | `0.12±0.14` | `0.9σ` |
| 2022-04-05 | RACS SB38963 (0.89) | `0.70±0.27` | `2.6σ` |
| 2024-01-27 | RACS SB58000 (0.94) | `2.19±0.21` | `10.3σ` |
| 2024-07-11 | VLASS 3.2 QL (3.0) | `1.80±0.14` | `13.0σ` |
| 2025-03-15 | RACS SB71863 (1.37) | `2.21±0.19` | `11.9σ` |

## Discussion

Sustained flat-spectrum emission at `2.5 × 10²⁹ erg s⁻¹ Hz⁻¹` fits a dust-obscured luminous supernova, off-nuclear TDE, or wandering AGN, while the extended starburst disk (`DR10 shape_r = 8.07″`) warrants a star-forming-region confusion check. Caveats: the `9.8×8.3″` ASKAP beam blends transient and starburst disk (`SB71863` sits `0.73″` from DR10 core, `1.01″` from SDSS, `0.84″` from VLASS E3.2); the 2019 `887.5 MHz` images (`RACS-DR1` `25″` beam, `1.63 ± 0.26 mJy/beam`; native `SB8589`, `2019-04-28`, `21.7×12.9″` beam, `1.54 ± 0.29 mJy/beam`) exceed `RACS-LOW2` (`0.67–0.70`, `~15×13″`) but match within `0.8σ` when smoothed to `25″`, consistent with quiescent starburst emission; no optical transient is seen (nine single-frame `≥5σ` ATLAS spikes rejected, four with `χ²/N < 5`); and live SIMBAD CfA timed out (certified `60″` TNS cone: `0` hits). Two-epoch VLA `A`-config (`1–15 GHz`) imaging will isolate the compact component, measure its spectrum and brightness temperature, and test for fading or evolution against a persistent AGN or star-forming knot.
