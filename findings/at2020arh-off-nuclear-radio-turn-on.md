---
id: at2020arh-off-nuclear-radio-turn-on
name: Long-delayed off-nuclear GHz radio rise of AT 2020arh
short_description: An off-nuclear 2020 optical transient grew into a bright, inverted-spectrum radio source over five years.
claim: Coordinated VLASS (6.76 ± 0.12 mJy/beam at 3 GHz, 57.3σ), ASKAP RACS (2.59 ± 0.29 mJy/beam at 1.37 GHz, +6.80σ rise), and ASKAP FLASH (0.76 ± 0.12 mJy/beam at 856 MHz, 6.4σ) detections reveal an unreported, inverted-spectrum (non-simultaneous α = +1.22 ± 0.14 between 1.37 and 3 GHz) radio transient rising 4.4–6.0 yr after the ZTF and ATLAS optical transient AT 2020arh. At the host galaxy's photometric redshift (z_phot = 0.060 ± 0.021), it sits 2.1–2.3″ (2.5–2.7 kpc) off-nuclear and reaches L_3GHz ≈ 5.9 × 10²⁹ erg s⁻¹ Hz⁻¹ (1σ range 2.5–10.7 × 10²⁹), making it a candidate extreme CSM-interacting supernova or off-nuclear tidal disruption event.
claim_type: new discovery
status: candidate
kind: radio-transient
uat:
  - Radio transient sources
  - Supernovae
  - Circumstellar matter
  - Tidal disruption
moving: false
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-19"
viewer: data-plot
images:
  survey: legacy
  fov_arcsec: 48
coords:
  ra_deg: 359.739042
  dec_deg: 18.215512
  epoch_mjd: 60489.45092
identifiers:
  - "AT 2020arh"
  - "ZTF20aahirup"
  - "VLASS J235857.37+181255.8"
  - "SDSS J235857.46+181257.5"
  - "WISEA J235857.45+181257.4"
  - "DESI DR10 3598p182-81"
  - "PS1 129853597393499563"
summary_rows:
  - label: VLASS 3.2 SE (3 GHz)
    value: 6.76 ± 0.12 mJy/beam (57.3σ)
    dim: 2024-06-28 (QL 6.86 mJy/beam)
  - label: ASKAP 1.37 GHz rise
    value: 2.59 ± 0.29 mJy/beam (+6.80σ)
    dim: RACS_0011+18 (2025-04-04)
  - label: ASKAP FLASH 855.5 MHz
    value: 0.76 ± 0.12 mJy/beam (6.4σ)
    dim: 2026-01-10 (SB80980)
  - label: Non-sim spectral index
    value: α = +1.22 ± 0.14 (1.37–3 GHz)
    dim: 280 d separation
  - label: Host offset
    value: 2.13″ from SDSS/DR10 center
    dim: z_phot = 0.060 ± 0.021
viewer_data:
  export_pill: Multi-epoch VLASS and ASKAP radio light curve of AT 2020arh
  plot:
    title: AT 2020arh multi-band radio rise (3 GHz, 1.37 GHz, 0.86 GHz)
    x_label: Observation start (MJD, UTC)
    y_label: Flux density (mJy/beam)
    series:
      - label: VLASS 3 GHz (SE iter3, forced)
        points:
          - [58594.8051, 0.051]
          - [59525.24271, 2.218]
          - [60489.45092, 6.761]
      - label: ASKAP 0.86-1.66 GHz (RACS_0011+18 + FLASH)
        points:
          - [59216.41184, -0.098]
          - [59587.41776, 0.527]
          - [60306.43872, 0.451]
          - [60769.18312, 2.594]
          - [61050.39969, 0.757]
reproduce:
  command: "python3 -I -B findings/code/at2020arh-off-nuclear-radio-turn-on/verify.py"
  files:
    - path: findings/code/at2020arh-off-nuclear-radio-turn-on/verify.py
      label: Standard-library verifier checking ASKAP rise, VLASS flux, spectral index, luminosity, and plot points
    - path: findings/code/at2020arh-off-nuclear-radio-turn-on/radio_photometry.csv
      label: VLASS SE/QL and all ASKAP RACS/FLASH forced-photometry measurements
    - path: findings/code/at2020arh-off-nuclear-radio-turn-on/measurements.json
      label: Host photometry, ZTF/ATLAS optical transient summary, blank-sky controls, and derived quantities
    - path: findings/code/at2020arh-off-nuclear-radio-turn-on/searches.json
      label: External archive and literature search log with controls and gaps
    - path: findings/code/at2020arh-off-nuclear-radio-turn-on/archive.json
      label: Public CADC, CASDA, SDSS, Legacy DR10, ZTF, and ATLAS identifiers
    - path: findings/code/at2020arh-off-nuclear-radio-turn-on/manifest.json
      label: Byte sizes and integrity digests for bundled files
  data_inputs:
    - CADC VLASS1.2, VLASS2.2, and VLASS3.2 Quick Look and Single-Epoch iter3 cutouts (T15t32.J235831+183000)
    - CSIRO CASDA ASKAP RACS and FLASH native scheduling-block continuum images (RACS_0011+18, FLASH_698)
    - SDSS DR18 Photoz, DESI Legacy Imaging Surveys DR10 (3598p182), ALeRCE ZTF20aahirup, and ATLAS forced photometry
credit:
  observed_by: NRAO VLASS, CSIRO ASKAP (RACS, FLASH), ZTF, ATLAS, SDSS, DESI Legacy Survey
  measured_by: "Josh Ludan, with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
data:
  survey: NRAO VLASS, CSIRO ASKAP RACS and FLASH, ZTF, ATLAS, SDSS DR18, Legacy DR10
  release: VLASS1.2–3.2, RACS and FLASH native SB images, DR18, DR10
  usage_rules: Public NRAO, CSIRO CASDA, SDSS, NOIRLab, ZTF, and ATLAS archival data; no raw pixels redistributed.
known_check:
  date: "2026-12-18"
  sources: TNS (prior), NASA ADS (prior), arXiv, NED, VizieR (NVSS, FIRST, RACS-DR1, AllWISE, Gaia DR3), Skydex
  result: |
    AT 2020arh (ZTF20aahirup) appears only in its TNS discovery report (2020TNSTR.243), with zero arXiv,
    radio-catalogue, or Skydex entries. Live SIMBAD CfA timed out (prior IDIA 15″ query returned zero
    objects). See findings/code/at2020arh-off-nuclear-radio-turn-on/searches.json for full logs.
reported_to: not yet
---

## Plain-language summary

A faint optical transient seen in January 2020 on the outskirts of a nearby galaxy brightened steadily in radio waves over more than four years, reaching nearly 7 mJy at 3 GHz. Its off-nuclear location and inverted spectrum point to an energetic shockwave or delayed outflow hitting dense gas rather than a typical active nucleus.

## Introduction

AT 2020arh (`ZTF20aahirup`) had only a TNS discovery report (`2020TNSTR.243`) and no spectrum or follow-up. Archival centimeter-wave surveys now reveal a bright, years-delayed radio rise at its optical position.

## Methods

We extracted forced and Gaussian-fitted fluxes from CADC VLASS Epochs 1.2–3.2 (QL and SE `iter3`) and native CASDA ASKAP RACS and FLASH images, referenced to SDSS DR18, Legacy DR10, ALeRCE ZTF, and ATLAS forced photometry. Across 200 blank-sky controls on the headline `RACS_0011+18` pair and VLASS cutouts, zero reached `|Δσ| ≥ 5` (max `2.89` ASKAP; `2.84` VLASS).

## Results

ASKAP `RACS_0011+18` (`1367.5 MHz`, `14.4×8.2″` beam) rises `+6.80σ` (`SB20696`→`SB72566`), corroborated by `FLASH_698 SB80980` (`855.5 MHz`, `6.4σ`) and a continuous VLASS 3 GHz SE `iter3` rise (`QL 6.862 mJy/beam`, `7.22 mJy` integrated). The radio centroid sits `0.15″` from `ZTF20aahirup` (`10/10` positive alerts, `MJD 58872–58892`, peak `r = 18.63`; ATLAS `o`-band `16.5σ`, `c`-band `6.5σ` 30-d bins) and `2.13″` (`2.55 kpc`, `1.08 R₅₀`; ZTF sits `2.27–2.29″`, `2.7 kpc`, `1.16 R₅₀`) from `SDSS J235857.46+181257.5` (`W1−W2 = −0.20`). Non-simultaneous indices are inverted (`α = +1.22 ± 0.14`, `1.37–3.0 GHz`, `280 d` gap; `α = +2.63 ± 0.41`, `0.86–1.37 GHz`, `281 d` gap), giving `L_3GHz = 5.9 × 10²⁹ erg s⁻¹ Hz⁻¹` (`1σ` range `2.5–10.7 × 10²⁹`) at `z_phot = 0.0598 ± 0.0205` (`D_L = 277 Mpc`; `1.7–3.3 kpc` for `2.13″`).

| Date | Survey (GHz) | mJy/beam | S/N |
|---|---|---:|---:|
| 2019-04-21 | VLASS 1.2 SE (3.0) | `0.05±0.12` | `0.4σ` |
| 2021-01-02 | RACS SB20696 (1.37) | `−0.10±0.27` | `−0.4σ` |
| 2021-11-07 | VLASS 2.2 SE (3.0) | `2.22±0.11` | `20.1σ` |
| 2024-06-28 | VLASS 3.2 SE (3.0) | `6.76±0.12` | `57.3σ` |
| 2025-04-04 | RACS SB72566 (1.37) | `2.59±0.29` | `9.0σ` |
| 2026-01-10 | FLASH SB80980 (0.86) | `0.76±0.12` | `6.4σ` |

## Discussion

This multi-year rise and inverted non-simultaneous spectrum suggest a self-absorbed dense-CSM supernova or off-nuclear tidal disruption event (consistent with the 1.66 GHz non-detection `SB35526` `62 d` after Epoch 2.2, implying `α ≳ +1.5`), though a wandering or background AGN remains possible. Caveats: the redshift is photometric (SDSS `0.060 ± 0.021`; DR10 `0.058`, 68% `0.048–0.072`), DR10 models a faint `r = 21.50` patch `2.78″` W (`z_phot = 0.18`), no optical spectrum exists, spectral indices span ~280 d gaps (a post-2024 peak and decline could mimic inversion), the FLASH `27.2×12.7″` beam blends the host (peak `4.35″` SE), and mosaic/off-edge ASKAP rows were excluded (live SIMBAD CfA timed out; VLASS Epoch 4 unavailable). A simultaneous multi-band VLA `1–22 GHz` observation—plus a host spectroscopic redshift—will measure the instantaneous self-absorption turnover and optically thin slope, separating an expanding blastwave from a flat-spectrum AGN core.
