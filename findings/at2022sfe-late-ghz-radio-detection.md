---
id: at2022sfe-late-ghz-radio-detection
name: Unreported late-time GHz radio brightening of the slow nova AT 2022sfe
short_description: A slow-rising 2022 classical nova emerged brightly in 1.4–3 GHz radio imaging two to three years after eruption.
claim: Coordinated VLASS Epoch 3.2 (3.24 ± 0.15 mJy/beam at 3 GHz, 22.3σ) and ASKAP RACS (2.92 ± 0.26 mJy/beam at 1.37 GHz, +7.44σ rise) detections reveal the first reported centimeter-wave emission from the heavily reddened, slow-rising classical nova AT 2022sfe (PGIR22akgylf), 2–3 yr after its August 2022 eruption detected by Palomar Gattini-IR, ZTF, and ATLAS. Non-simultaneous 1.37–3 GHz flux densities through August 2025 (α = +0.13 ± 0.13 across 391 d; +0.46 ± 0.18 across 112 d) remain multi-mJy, suggesting the radio emission may still be near peak and motivating immediate follow-up for ejecta-mass and shock diagnostics.
claim_type: new discovery
status: candidate
kind: radio-transient
uat:
  - Classical novae
  - Radio transient sources
  - Common envelope evolution
moving: false
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-19"
viewer: data-plot
images:
  survey: ps1
  fov_arcsec: 48
coords:
  ra_deg: 300.121919
  dec_deg: 34.885890
  epoch_mjd: 60502.49
identifiers:
  - "AT 2022sfe"
  - "PGIR22akgylf"
  - "ZTF22abazrjk"
  - "MASTER OT J200029.27+345309.1"
  - "VLASS J200029.26+345309.2"
summary_rows:
  - label: VLASS 3.2 QL (3 GHz)
    value: 3.24 ± 0.15 mJy/beam (22.3σ)
    dim: 2024-07-11 (+695 d post-disc)
  - label: ASKAP 1.37 GHz rise
    value: 2.92 ± 0.26 mJy/beam (+7.44σ)
    dim: RACS_2004+37 (2025-08-06)
  - label: ASKAP mid epoch
    value: 2.25 ± 0.30 mJy/beam (7.6σ)
    dim: RACS_2004+32 (2024-10-31)
  - label: Optical peak (ATLAS)
    value: o = 12.35 mag (2023-03-26)
    dim: ZTF r = 12.85 (2022-11-20)
  - label: Optical-radio match
    value: 0.10″ (VLASS vs ZTF22abazrjk)
    dim: 0.17″ vs VSX PGIR22akgylf
viewer_data:
  export_pill: Multi-epoch VLASS and ASKAP radio light curve of classical nova AT 2022sfe
  plot:
    title: AT 2022sfe (PGIR22akgylf) radio emergence (1.37–3 GHz)
    x_label: Observation start (MJD, UTC)
    y_label: Flux density (mJy/beam)
    series:
      - label: VLASS 3 GHz (QL, forced)
        points:
          - [58641.33, 0.04]
          - [59550.11, -0.113]
          - [60502.49, 2.927]
      - label: ASKAP 0.94-1.66 GHz (RACS)
        points:
          - [59215.2586, -0.112]
          - [59578.25868, -0.111]
          - [60301.28016, 0.453]
          - [60614.42268, 2.247]
          - [60893.66172, 2.922]
reproduce:
  command: "python3 -I -B findings/code/at2022sfe-late-ghz-radio-detection/verify.py"
  files:
    - path: findings/code/at2022sfe-late-ghz-radio-detection/verify.py
      label: Standard-library verifier checking ASKAP rise, VLASS flux, spectral index, and plot points
    - path: findings/code/at2022sfe-late-ghz-radio-detection/radio_photometry.csv
      label: VLASS QL and all ASKAP RACS/SMART forced-photometry measurements
    - path: findings/code/at2022sfe-late-ghz-radio-detection/measurements.json
      label: Nova literature parameters, astrometry, blank-sky controls, and derived quantities
    - path: findings/code/at2022sfe-late-ghz-radio-detection/searches.json
      label: External archive, literature, and full-text arXiv:2606.12532 keyword check log
    - path: findings/code/at2022sfe-late-ghz-radio-detection/archive.json
      label: Public CADC, CASDA, PS1, ZTF, and ATLAS identifiers
    - path: findings/code/at2022sfe-late-ghz-radio-detection/manifest.json
      label: Byte sizes and integrity digests for bundled files
  data_inputs:
    - CADC VLASS1.2, VLASS2.2, and VLASS3.2 Quick Look cutouts (T19t26.J200224+343000)
    - CSIRO CASDA ASKAP RACS and SMART native scheduling-block continuum images (RACS_2004+37, RACS_2004+32)
    - ALeRCE ZTF22abazrjk, ATLAS forced photometry, Pan-STARRS1, and literature (ATel 15587; arXiv:2606.12532)
credit:
  observed_by: NRAO VLASS, CSIRO ASKAP (RACS), Palomar Gattini-IR, ZTF, ATLAS
  measured_by: "Josh Ludan, with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
data:
  survey: NRAO VLASS, CSIRO ASKAP RACS, ZTF, ATLAS, Pan-STARRS1
  release: VLASS1.2–3.2, RACS native SB images, PS1 DR2
  usage_rules: Public NRAO, CSIRO CASDA, MAST, ZTF, and ATLAS archival data; no raw pixels redistributed.
known_check:
  date: "2026-12-18"
  sources: TNS (prior), NASA ADS (prior), arXiv:2606.12532 full text, ATel 15587, NED, VizieR, Skydex
  result: |
    AT 2022sfe (PGIR22akgylf) is studied optically in ATel 15587 and arXiv:2606.12532, which contain zero
    VLASS, VLA, ASKAP, RACS, or GHz/mJy radio reports. Zero NVSS, FIRST, RACS-DR1, or Skydex entries exist;
    live SIMBAD CfA timed out (prior IDIA returned AT 2022sfe [No*]). See findings/code/at2022sfe-late-ghz-radio-detection/searches.json for full logs.
reported_to: not yet
---

## Plain-language summary

A rare, heavily reddened classical nova in Cygnus that rose slowly over four months in 2022 turned on brightly at centimeter radio wavelengths two to three years later. Because it remained bright into 2025, follow-up now can measure its ejecta mass and test for shock-powered emission.

## Introduction

`AT 2022sfe` (`PGIR22akgylf`, `ZTF22abazrjk`, `b = +2.53°`) erupted in August 2022 with `A_V ≈ 8 mag` and `Hα` P-Cygni absorption near `1050 km s⁻¹` (`ATel 15587`). TESS detected a `0.1802 ± 0.0012 d` modulation during its `~133 d` rise, suggesting common-envelope interaction as a contributor (`arXiv:2606.12532`), with no published radio data.

## Methods

We extracted VLASS Epochs 1.2–3.2 (QL) and native CASDA ASKAP RACS forced photometry alongside ALeRCE `ZTF22abazrjk` (`374` positive alerts) and ATLAS forced photometry. Across 200 blank-sky controls on `RACS_2004+37` (`SB20613`, `SB75397`) and VLASS cutouts, zero reached `|Δσ| ≥ 5` (max `2.28` ASKAP; `1.98` VLASS).

## Results

ASKAP `RACS_2004+37` (`1367.5 MHz`) rises `+7.44σ` (`SB20613`→`SB75397`), independently corroborated by `RACS_2004+32` (`SB20681`→`SB67358`, `+6.57σ`), with `943.5 MHz` non-detections (`SB55736`; `SB60295`, `0.14 ± 0.38 mJy/beam`). VLASS 3 GHz was empty pre-eruption (`0.04±0.13` in 2019; `−0.11±0.15` in 2021 forced) before jumping on `2024-07-11` (`+695 d` post-discovery; `+473 d` after the ATLAS `o = 12.35` peak) to `2.93 mJy/beam` forced (`3.24` peak, `3.89 mJy` integrated), matching `ZTF22abazrjk` to `0.10″` (`0.17″` from VSX). Non-simultaneous indices are `α = +0.46 ± 0.18` (`112 d`) and `+0.13 ± 0.13` (`391 d`).

| Date | Survey (GHz) | mJy/beam | S/N |
|---|---|---:|---:|
| 2021-01-01 | RACS SB20613 (1.37) | `−0.11±0.32` | `−0.4σ` |
| 2021-12-02 | VLASS 2.2 QL (3.0) | `−0.11±0.15` | `−0.8σ` |
| 2023-12-23 | RACS SB55736 (0.94) | `0.45±0.32` | `1.4σ` |
| 2024-07-11 | VLASS 3.2 QL (3.0) | `3.24±0.15` | `22.3σ` |
| 2024-10-31 | RACS SB67358 (1.37) | `2.25±0.30` | `7.6σ` |
| 2025-08-06 | RACS SB75397 (1.37) | `2.92±0.26` | `11.4σ` |

## Discussion

An optically thick `10⁴ K` sphere expanding at `1050 km s⁻¹` for `695 d` matches `3.24 mJy` at `d ≲ 3.4 kpc`; a greater distance requires warmer or non-thermal shock emission. Caveats: Galactic-plane crowding (`b = +2.53°`; steady `1.51–1.54 mJy` source `52.5″` away; `Gaia DR4 2059315910836411520` `0.91″` S has an uncertain `7.17 ± 1.97 mas` parallax, likely unrelated or blended), ASKAP's elongated `21.6×8.0″` N–S beam at `Dec +34.9°`, unknown distance, non-simultaneous epochs, excluded mosaic rows (outside DR10; VLASS E4 and live SIMBAD CfA unavailable), and no VLASS SE image on disk. A simultaneous multi-band VLA `1–22 GHz` observation will separate a thermal free-free shell (`α ≈ +2` optically thick turning over to `α ≈ −0.1` thin) from steeper optically thin synchrotron shocks (`α ≈ −0.5` to `−0.8`) and constrain the ejecta mass.
