---
id: ep261114a-tess-optical-flare
name: "EP261114a: TESS catches the optical superflare of the M dwarf behind the X-ray flash"
short_description: "TESS saw an M dwarf flare by ~50% at the moment Einstein Probe saw its X-ray flash"
claim: >-
  TESS Sector 110 full-frame images (200 s cadence) show a white-light flare on UCAC4 433-006766 (TIC 138760757,
  Gaia DR3 3204512555957444352, M dwarf at 57.9 pc), the star the Einstein Probe team proposed as the source of the
  X-ray transient EP261114a. The flare rises in the 200-s exposure centred 2.6 min before the EP-WXT trigger
  (2026-11-14T19:40:35.6 UTC), peaks in the exposure spanning −1.0 to +2.3 min at about 0.54 times the star's
  quiescent TESS flux, and decays over ~30 min, with a TESS-band energy of about 7×10^33 erg. This confirms the
  stellar-flare identification optically; ground-based follow-up could not test it because the star was saturated.
claim_type: confirmation
kind: stellar flare (X-ray transient counterpart)
uat:
  - Stellar flares
  - M dwarf stars
  - X-ray transient sources
moving: false

discoverer: "Danielius Stasiulis (@xndanius)"
discovered_date: "2026-12-20"

viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  figure: "findings/assets/ep261114a-tess-optical-flare/fig_tess_flare.webp"
  figure_caption: "Left: whole Sector 110 at the star (3×3 px, detrended). Right: flare flux relative to the quiescent star around the EP-WXT trigger (red line)."

coords:
  ra_deg: 68.34373
  dec_deg: -3.50395
  epoch_mjd: 61358.8199

identifiers: ["EP261114a", "UCAC4 433-006766", "TIC 138760757", "Gaia DR3 3204512555957444352", "GCN 46284", "GCN 46291", "GCN 46293"]

summary_rows:
  - label: flare peak
    value: "ΔF/F ≈ 0.54 (TESS band, 3×3 px)"
    dim: "exposure −1.0 to +2.3 min from EP trigger"
  - label: rise
    value: "already +0.23 in exposure centred −2.6 min"
  - label: decay
    value: "e-folding ~10 min; >5σ for ~2 h"
  - label: energy (TESS band)
    value: "≈ 7×10³³ erg (ED ≈ 480 s)"
  - label: star
    value: "G = 13.8, BP−RP = 2.66, 57.9 pc, Teff ≈ 3350 K"
  - label: other flares, same sector
    value: "2 more >10σ (BTJD ≈ 4355.6, 4358.8)"

viewer_data:
  plot:
    mode: timeseries
    x_label: "minutes from EP-WXT trigger (2026-11-14 19:40:35.6 UTC)"
    y_label: "flare flux / quiescent star flux (TESS, 200 s)"
    highlight_x: 0
    series:
      - label: "TESS Sector 110, 3×3 px at UCAC4 433-006766"
        points: [[-59.3, -0.001], [-56.0, -0.006], [-52.6, -0.005], [-49.3, -0.007], [-36.0, -0.009], [-32.6, -0.009], [-29.3, -0.007], [-26.0, -0.009], [-22.6, -0.012], [-19.3, -0.011], [-16.0, -0.009], [-12.7, -0.008], [-9.3, -0.011], [-6.0, -0.006], [-2.6, 0.229], [0.7, 0.544], [4.0, 0.415], [7.3, 0.328], [10.7, 0.222], [24.0, 0.052], [27.4, 0.043], [30.7, 0.031], [34.0, 0.024], [37.4, 0.018], [40.7, 0.015], [44.0, 0.013], [47.4, 0.01], [50.7, 0.009], [54.0, 0.003], [57.4, 0.007], [60.7, 0.003], [64.0, -0.002], [67.3, 0.009], [70.7, 0.004], [84.0, 0.005], [87.3, 0.029], [90.7, 0.037], [94.0, 0.023], [97.3, 0.015], [100.7, 0.016], [104.0, 0.015], [107.3, 0.011], [110.7, 0.007], [114.0, 0.005], [117.3, -0.005]]

reproduce:
  command: "python3 findings/code/ep261114a-tess-optical-flare/ep_flare.py ep261114a 68.34373 -3.50395 2026-11-14T19:40:35.649"
  files:
    - path: findings/code/ep261114a-tess-optical-flare/ep_flare.py
      label: "Light-curve extraction at the star, peak timing, off-star control, figure"
    - path: findings/code/ep261114a-tess-optical-flare/knpipe.py
      label: "TESScut loader and systematics regression (same pipeline as the kilonovae-in-tess entries)"
    - path: findings/code/ep261114a-tess-optical-flare/ep261114a_tess_s110_lc.csv
      label: "Light curve ±3.6 h around the trigger (BTJD, raw 3×3 flux, pre-flare baseline, excess/quiescent)"
  repo: null
  data_inputs: "MAST TESScut 15×15 px cutout, Sector 110, camera 1 CCD 4, centred on RA 68.3436, Dec −3.50425 (expects it under cutouts/ep261114a/)"

credit:
  observed_by: "NASA TESS (FFIs via MAST TESScut); X-ray transient: Einstein Probe (EP-WXT/FXT, GCN 46284, 46291)"
  measured_by: "Danielius Stasiulis, with AI assistance (Anthropic Claude) for code and analysis"
  found_by: "Danielius Stasiulis, with AI assistance (Anthropic Claude), in the round-4 kilonovae-in-tess trigger pass"

data:
  survey: "TESS FFIs; Gaia DR3; TIC 8.2"
  release: "TESS Sector 110"
  usage_rules: "public archival data"

known_check:
  date: "2026-12-20"
  sources: ["GCN circulars archive (all circulars to #46518) for EP261114a, UCAC4 433-006766, TIC 138760757, Gaia DR3 3204512555957444352", "ATel search 'EP261114a'", "arXiv API 'EP261114a'", "SIMBAD 10\"", "AAVSO VSX 60\"", "Gaia DR3 60\" neighbours"]
  result: "EP proposed the star (GCN 46291); NOT could not test variability because the star was saturated (GCN 46293); MASTER gave upper limits 7 h later (GCN 46285). No TESS report of this event found. The star is not in VSX. Nearest Gaia neighbour brighter than G = 19 is G = 16.7 at 36″, ~15× fainter than the flare excess. NED lists the star's WISE/2MASS counterparts as generic catalogue entries; Gaia parallax 17.3 mas and proper motion 92 mas/yr make it a nearby star."

reported_to: "not yet"
---

## Plain-language summary
On 14 November 2026 the Einstein Probe X-ray satellite saw a brief X-ray flash and suggested it came from a small red dwarf star 190 light-years away throwing off a flare. The TESS satellite happened to be staring at that patch of sky, and its images show the same star suddenly brightening by about half at the same moment, which confirms the X-ray team's explanation.

## Introduction
Einstein Probe finds many fast X-ray transients; some are distant cosmic explosions and some are flares on nearby stars. For EP261114a the EP team pointed to the high proper-motion star UCAC4 433-006766 (GCN 46291), but optical follow-up with the Nordic Optical Telescope 8 h later could not check the star because it was saturated (GCN 46293). We found TESS was observing during our search of high-energy triggers for kilonovae.

## Methods
- **Data.** A 15×15 px TESScut cutout of Sector 110 (camera 1, CCD 4, 200 s cadence), the same cutouts and systematics regression used in the earlier `kilonovae-in-tess` entries.
- **Measurement.** Summed 3×3 px flux at the star's Gaia position, a linear baseline fitted from −6 h to −15 min, and the TESS time stamps (exposure mid-times in BTJD/TDB) compared with the EP-WXT trigger converted to TDB.
- **Checks.** The brightest residual pixel at the peak is the star's pixel. The off-star pixels show only PSF-wing leakage. No Gaia neighbour within 60″ is bright enough to produce the excess.

## Results
- The rise starts in the exposure centred 2.6 min before the trigger (+0.23 of the quiescent flux). The peak (+0.54) is in the next exposure, which spans −1.0 to +2.3 min. The decay is fast, back to a few per cent by +25 min.
- Equivalent duration is about 480 s. With the star's TESS-band luminosity of 1.5×10^31 erg s⁻¹ (T = 12.58, 57.9 pc), that is about 7×10^33 erg in the TESS band.
- Two more >10σ flares appear on the same star in Sector 110, so it is an active flare star.

| | Value |
|---|---|
| Peak ΔF/F (TESS) | ≈ 0.54 |
| Peak exposure | −1.0 to +2.3 min from trigger |
| TESS-band energy | ≈ 7×10³³ erg |
| X-ray luminosity (EP, GCN 46291) | ≈ 5.6×10³¹ erg s⁻¹ |

## Discussion
- **What it shows.** Optical and X-ray flaring at the same minute from the star EP proposed. The X-ray flash was a stellar superflare, not an extragalactic transient.
- **Caveats.** The 3×3 aperture includes faint neighbours and loses some of the star's PSF, so ΔF/F is approximate (±20%). The 200-s cadence cannot say whether optical or X-ray came first. The energy is in the TESS band only, not bolometric.
- **What would add to it.** Simultaneous X-ray light curve from EP-WXT, to compare the X-ray and optical rise and decay times.
- **AI assistance.** Code, analysis and this text were produced with AI assistance (Anthropic Claude), under the direction of Danielius Stasiulis.
