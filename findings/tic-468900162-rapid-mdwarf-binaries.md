---
id: tic-468900162-rapid-mdwarf-binaries
name: TIC 468900162
batch_count: 2
short_description: "Two uncataloged rapid beating M-dwarf binaries: 2-hour near-breakup pair TIC 468900162 and X-ray binary 4XMM J184249.7"
claim: "Joint Gaia DR4 variability screening, multi-sector 200-second TESS FFI photometry, and Gaia DR4 R=11,500 RVS spectroscopy identify two uncataloged close M-dwarf binaries showing twin on-target beating modulations: isolated 170 pc M2/M3V pair TIC 468900162 (P1 = 2.10650 ± 0.00004 hr, P2 = 1.95989 ± 0.00004 hr, Teff_RVS = 3,536 K, 0/28 valid narrow-line RVs) and 73 pc M3/M4V X-ray binary 4XMM J184249.7-321246 (P1 = 11.0514 ± 0.0002 hr, P2 = 11.6918 ± 0.0003 hr, Teff_RVS = 3,363 K, Ca II chromospheric emission fill-in, and 216.3 km/s RVS range)."
claim_type: new discovery
kind: binary-variable
uat:
  - M dwarf stars
  - Close binary stars
  - Stellar rotation
moving: false
discoverer: "Maddie D. Reese (@maddiedreese)"
discovered_date: "2026-12-18"
viewer: data-plot

images:
  cutouts:
    - src: findings/assets/tic-468900162-rapid-mdwarf-binaries/tic468900162_ps1.webp
      label: "TIC 468900162 · Pan-STARRS1 g/z (54″, N up, E left)"
    - src: findings/assets/tic-468900162-rapid-mdwarf-binaries/xmm184249_skymapper.webp
      label: "4XMM J184249.7-321246 · SkyMapper color (54″, N up, E left)"
  fov_arcsec: 54
  survey: ps1
  scale_label: '10" (~1,700 AU at 170 pc / ~730 AU at 73 pc)'

coords:
  ra_deg: 57.135319
  dec_deg: 9.350737
  epoch_mjd: 60235.0

identifiers:
  - "TIC 468900162"
  - "Gaia DR4 3302561745884137600"
  - "AllWISE J034832.45+092102.8"
  - "4XMM J184249.7-321246"
  - "Gaia DR4 6736910431485570560"
  - "TIC 1825002550"
  - "1RXS J184249.3-321251"

summary_rows:
  - label: TIC 468900162 P1 / P2
    value: "2.1065 / 1.9599 hr"
    dim: "P_beat = 28.16 hr · RUWE 16.3 · d = 170 pc"
  - label: TIC 468900162 RVS
    value: "Teff 3,536 K (M3V)"
    dim: "SNR 11.1 · 0/28 valid RVs · 8664 FWHM 182 km/s"
  - label: 4XMM J184249 P1 / P2
    value: "11.051 / 11.692 hr"
    dim: "P_beat = 8.41 d · RUWE 6.3 · d = 73 pc"
  - label: 4XMM J184249 RVS
    value: "Teff 3,363 K (M4V)"
    dim: "SNR 46.4 · Ca II fill-in · −90.6 km/s 4.2-hr jump"

viewer_data:
  plot:
    mode: phase
    x_label: "Normalized phase (each pre-whitened TESS 200-s component, offset vertically)"
    y_label: "Relative flux + vertical offset (ppt)"
    series:
      - label: "TIC 468900162 P1 = 2.1065 hr (+22 ppt offset)"
        style: line
        color: "#38bdf8"
        points:
          - [0.0139, 27.013]
          - [0.0417, 26.38]
          - [0.0694, 27.057]
          - [0.0972, 25.349]
          - [0.125, 25.69]
          - [0.1528, 26.056]
          - [0.1806, 25.63]
          - [0.2083, 24.692]
          - [0.2361, 24.045]
          - [0.2639, 23.001]
          - [0.2917, 21.116]
          - [0.3194, 20.709]
          - [0.3472, 20.711]
          - [0.375, 18.753]
          - [0.4028, 16.87]
          - [0.4306, 16.833]
          - [0.4583, 16.468]
          - [0.4861, 16.195]
          - [0.5139, 16.995]
          - [0.5417, 16.538]
          - [0.5694, 16.151]
          - [0.5972, 18.813]
          - [0.625, 18.933]
          - [0.6528, 19.389]
          - [0.6806, 21.185]
          - [0.7083, 21.964]
          - [0.7361, 22.994]
          - [0.7639, 23.612]
          - [0.7917, 24.279]
          - [0.8194, 24.868]
          - [0.8472, 26.035]
          - [0.875, 26.279]
          - [0.9028, 26.637]
          - [0.9306, 26.376]
          - [0.9583, 26.16]
          - [0.9861, 27.682]
      - label: "TIC 468900162 P2 = 1.9599 hr (+8 ppt offset)"
        style: line
        color: "#818cf8"
        points:
          - [0.0139, 12.948]
          - [0.0417, 12.535]
          - [0.0694, 11.63]
          - [0.0972, 12.541]
          - [0.125, 11.736]
          - [0.1528, 10.77]
          - [0.1806, 11.261]
          - [0.2083, 9.595]
          - [0.2361, 8.682]
          - [0.2639, 8.579]
          - [0.2917, 8.478]
          - [0.3194, 6.7]
          - [0.3472, 5.672]
          - [0.375, 5.748]
          - [0.4028, 3.679]
          - [0.4306, 3.63]
          - [0.4583, 4.718]
          - [0.4861, 3.725]
          - [0.5139, 3.917]
          - [0.5417, 4.124]
          - [0.5694, 4.149]
          - [0.5972, 4.499]
          - [0.625, 5.643]
          - [0.6528, 6.186]
          - [0.6806, 6.547]
          - [0.7083, 7.845]
          - [0.7361, 8.414]
          - [0.7639, 9.453]
          - [0.7917, 9.256]
          - [0.8194, 9.244]
          - [0.8472, 10.038]
          - [0.875, 11.861]
          - [0.9028, 12.229]
          - [0.9306, 12.313]
          - [0.9583, 12.648]
          - [0.9861, 12.639]
      - label: "4XMM J184249.7 P1 = 11.051 hr (−12 ppt offset)"
        style: line
        color: "#f97316"
        points:
          - [0.0139, 5.665]
          - [0.0417, 5.521]
          - [0.0694, 4.537]
          - [0.0972, 1.679]
          - [0.125, -3.796]
          - [0.1528, -7.853]
          - [0.1806, -10.217]
          - [0.2083, -11.866]
          - [0.2361, -13.408]
          - [0.2639, -18.317]
          - [0.2917, -22.65]
          - [0.3194, -27.687]
          - [0.3472, -27.424]
          - [0.375, -24.028]
          - [0.4028, -21.161]
          - [0.4306, -18.38]
          - [0.4583, -17.382]
          - [0.4861, -20.488]
          - [0.5139, -21.989]
          - [0.5417, -20.599]
          - [0.5694, -19.079]
          - [0.5972, -18.664]
          - [0.625, -18.682]
          - [0.6528, -18.604]
          - [0.6806, -19.011]
          - [0.7083, -21.104]
          - [0.7361, -25.177]
          - [0.7639, -25.451]
          - [0.7917, -19.857]
          - [0.8194, -12.173]
          - [0.8472, -5.479]
          - [0.875, -1.76]
          - [0.9028, 2.18]
          - [0.9306, 5.048]
          - [0.9583, 5.858]
          - [0.9861, 5.643]
      - label: "4XMM J184249.7 P2 = 11.692 hr (−34 ppt offset)"
        style: line
        color: "#facc15"
        points:
          - [0.0139, -27.25]
          - [0.0417, -27.095]
          - [0.0694, -27.043]
          - [0.0972, -26.941]
          - [0.125, -26.799]
          - [0.1528, -27.448]
          - [0.1806, -28.221]
          - [0.2083, -29.06]
          - [0.2361, -29.205]
          - [0.2639, -31.262]
          - [0.2917, -32.835]
          - [0.3194, -35.127]
          - [0.3472, -38.944]
          - [0.375, -42.103]
          - [0.4028, -45.254]
          - [0.4306, -48.368]
          - [0.4583, -49.847]
          - [0.4861, -50.752]
          - [0.5139, -50.066]
          - [0.5417, -48.516]
          - [0.5694, -45.918]
          - [0.5972, -42.491]
          - [0.625, -40.907]
          - [0.6528, -38.066]
          - [0.6806, -33.9]
          - [0.7083, -32.261]
          - [0.7361, -30.96]
          - [0.7639, -30.048]
          - [0.7917, -29.526]
          - [0.8194, -28.586]
          - [0.8472, -28.332]
          - [0.875, -28.418]
          - [0.9028, -28.463]
          - [0.9306, -27.254]
          - [0.9583, -27.701]
          - [0.9861, -27.762]

reproduce:
  command: "python3 findings/code/tic-468900162-rapid-mdwarf-binaries/analyze_mdwarf_pair.py"
  files:
    - path: findings/code/tic-468900162-rapid-mdwarf-binaries/analyze_mdwarf_pair.py
      label: Verification script for periods, beat intervals, amplitudes, and Gaia DR4 epochs (Python stdlib)
    - path: findings/code/tic-468900162-rapid-mdwarf-binaries/catalog_mdwarf_pair.csv
      label: Complete two-object catalog with Gaia DR4 astrometry, TESS periods, centroids, and X-ray fluxes
    - path: findings/code/tic-468900162-rapid-mdwarf-binaries/tess_phase_curves_pair.csv
      label: Pre-whitened phase-binned 200-s TESS light curves for all four periods (S70+S71 and S92+S94)
    - path: findings/code/tic-468900162-rapid-mdwarf-binaries/gaia_dr4_epochs_pair.csv
      label: Raw Gaia DR4 VOParquet EpochPhotometry for both targets
    - path: findings/code/tic-468900162-rapid-mdwarf-binaries/gaia_dr4_mdwarf_rvs_epochs.csv
      label: Gaia DR4 RvsEpochParametersSingle radial velocities and nearest Gaia G-band offsets for both targets
  data_inputs: "MAST TESSCut 200-s FFI cutouts (Sectors 70–71 for TIC 468900162; Sectors 92 & 94 for 4XMM J184249.7-321246), ESA Gaia DR4 bulk VOParquet EpochPhotometry, RvsEpochParametersSingle, and RvsMeanSpectrum, plus MAST HST ACS/WFC M70-field archival frames (programs 12516, 13297)."

credit:
  observed_by: "NASA TESS Mission (MAST/TESSCut), ESA Gaia Mission (DR4), XMM-Newton 4XMM-DR13, and NASA/ESA HST ACS/WFC"
  measured_by: "Maddie D. Reese (@maddiedreese)"
  found_by: "Maddie D. Reese (@maddiedreese)"

data:
  survey: "TESS 200-s FFI + Gaia DR4 (Photometry & RVS)"
  release: "TESS Sectors 70, 71, 92, 94 and Gaia DR4 (2026)"
  usage_rules: "Public NASA/MAST and ESA Gaia archive data; Pan-STARRS1 and SkyMapper cutouts via CDS HiPS2FITS."

known_check:
  date: "2026-12-20"
  sources:
    - "SIMBAD (CfA & CDS TAP; 0 hits for TIC 468900162; 1RXS J184249.3-321251 listed only as X-ray source X with 0 references)"
    - "AAVSO VSX (B/vsx/vsx, 20 arcsec)"
    - "ASAS-SN (II/366/catalog), ATLAS (J/AJ/156/241), ZTF variables (J/ApJS/249/18), Prsa+22 TESS EBs"
    - "NASA Exoplanet Archive (TOI & confirmed planets)"
    - "ALeRCE/ZTF alerts (3 unclassified ZTF detections on TIC 468900162; 0 on 4XMM J184249.7)"
    - "ESO Phase-3 + raw TAP, ExoFOP-TESS, SDSS DR18, NOIRLab SPARCL, MAST spectroscopy/HST (0 external ground/space spectra; 16 saturated HST ACS/WFC M70 frames on 4XMM J184249.7; Gemini 0 hits on TIC 468900162 and rate-limited on 4XMM J184249.7)"
    - "OpenAlex, arXiv, Skydex llms.txt, and GitHub Code Search"
  result: "0 prior variability, period, binary-star, ground-spectrum, literature, Skydex, or GitHub hits for either target. SIMBAD has 0 entries for TIC 468900162 and lists 4XMM J184249.7-321246 only as an unreferenced ROSAT X-ray source (1RXS J184249.3-321251, otype X). Gaia DR4 flags both only generically as vari_short_timescale (class S) with no published period or NSS orbit."

reported_to: "not yet"
---

## Plain-language summary
We found two uncataloged close pairs of small red-dwarf stars in Gaia DR4 and 200-second NASA TESS movies where both stars in each pair produce distinct, beating brightness cycles on the exact same pixel. The standout pair, `TIC 468900162`, spins at two nearly identical periods of 2.11 and 1.96 hours—close to the rotational breakup limit for an M dwarf—while the second, `4XMM J184249.7-321246`, is a bright X-ray-emitting M-dwarf binary beating at 11.05 and 11.69 hours.

## Introduction
Close M-dwarf binaries hosting two independently rotating or tidally active components near the ~2-hour rapid-rotation floor are valuable probes of magnetic braking, angular-momentum transfer, and coronal X-ray saturation. Cross-matching high-skewness Gaia DR4 variable stars against unbinned 200-second TESS full-frame images surfaced two uncataloged beating systems absent from VSX, SIMBAD variable lists, and prior literature.

## Methods
We extracted orbit-detrended 200-second aperture photometry from TESSCut cutouts (Sectors 70–71 for `TIC 468900162`, 19,414 cadences over 51.0 d; Sectors 92 and 94 for `4XMM J184249.7-321246`, 18,625 cadences over 78.5 d) and fitted simultaneous two-frequency, two-harmonic models to separate both signals. As a spatial control against background blends, we computed 60-arcsecond Gaia DR4 PRF contamination and ran simultaneous per-pixel Fourier centroiding for each frequency independently relative to the exact FITS WCS target coordinates, alongside inspecting raw 5.5-year Gaia DR4 VOParquet `EpochPhotometry`.

## Results
Both beating periods localize cleanly onto each target in every sector (`0.045–0.226 px` for `TIC 468900162`, cross-sector correlation `r = 0.966`, only `6.4%` PRF contamination; `0.024–0.295 px` for `4XMM J184249.7-321246`, `r = 0.984`, `27.5%` contamination, with 4XMM-DR13 flux `2.82e-13 erg s^-1 cm^-2`). Both stars exhibit high Gaia DR4 astrometric perturbation (`RUWE = 16.31` with `IPD_mp = 19%` on `TIC 468900162`; `RUWE = 6.29` on `4XMM J184249.7-321246`) and rare achromatic `+0.3` to `+0.99 mag` Gaia epoch drops (`6/55` and `4/68` epochs >0.20 mag, `Δ(BP−RP) ≈ 0.00`), consistent with Gaia's 1D scan window partially resolving close (~0.1–0.3″) M+M binaries; `TIC 468900162` also shows independent Gaia DR4 two-harmonic power at `P1` (`P_2h = 0.386`, `p = 0.0012`).

**Gaia DR4 `R = 11,500` RVS spectroscopy and archival HST imaging:** Direct extraction of Gaia DR4 `RvsMeanSpectrum` and `RvsEpochParametersSingle` confirms both stars as cool M dwarfs. For **`4XMM J184249.7-321246`** (`SNR = 46.4`), Gaia `ap_rvs` yields `Teff = 3,363 K` (M3/M4V), replacing the extinction-corrupted `ap_xp` value (`6,490 K`), and all three Ca II infrared triplet cores show severe chromospheric emission fill-in (depths `9.7–16.4%`, `EW = 0.36–0.58 Å`). Its 14 valid RVS epochs span `216.3 km/s` (`−88.1` to `+128.2 km/s`, median `−16.5 km/s`), including a `−90.6 km/s` shift in `4.23 hr` (`+2.4 ± 6.2` to `−88.1 ± 3.7 km/s`, `SNR = 12.1`) at quiet Gaia brightness (`ΔG = −0.031 mag`), ruling out a simple flare artifact. Sixteen archival HST ACS/WFC frames from the NGC 6681 / M70 field (`F475W`, `F606W`, `F814W`; programs 12516, 13297) cover the star; inspection of the `F475W` (730 s) and `F606W` (182 s) FITS cutouts confirms core saturation inside `~0.5″`—excluding bright companions beyond `~0.6″` while leaving the inner `RUWE = 6.29` pair unresolved. For **`TIC 468900162`** (`SNR = 11.1`, 28 transits), Gaia `ap_rvs` confirms an M2/M3V dwarf (`Teff = 3,536 K`), `0/28` transits pass Gaia's narrow-line single-star RV validator (raw unvalidated `std = 442.5 km/s`), and Ca II 8664 Å is broadened to `FWHM = 181.7 km/s`, consistent with extreme rotational or double-lined smearing.

| Target (Gaia DR4 ID) | Dist (pc) | G / Teff_RVS (K) | P1 / P2 (hr) | P_beat | Undil. A1 / A2 (ppt) | Gaia DR4 RVS summary |
|---|---|---|---|---|---|---|
| `TIC 468900162` (`3302561745884137600`) | 170 | 14.75 / 3,536 | 2.1065 / 1.9599 | 28.16 hr | 5.66 / 4.74 | SNR 11.1; 0/28 valid RVs; Ca II 8664 FWHM 182 km/s |
| `4XMM J184249.7` (`6736910431485570560`) | 73 | 12.66 / 3,363 | 11.051 / 11.692 | 8.41 d | 18.09 / 14.42 | SNR 46.4; Ca II fill-in; 14 RVs (−88..+128 km/s), −90.6 km/s in 4.2 hr |

![Gaia DR4 RVS Ca II spectra and 4XMM J184249.7 radial-velocity epochs](findings/assets/tic-468900162-rapid-mdwarf-binaries/mdwarf_rvs_confirmation.webp)

## Discussion
**What remains open:** In both systems, twin frequencies could reflect two rapidly rotating M dwarfs in a close binary (favored by `RUWE = 16.3` / `6.3`, achromatic scan-angle drops, and `4XMM`'s non-flare RV jump) or differential rotation on one active star. Neither system has a solved spectroscopic orbital period: `4XMM J184249.7-321246`'s 14 valid RVs do not phase-fold uniquely onto `11.05 hr`, `11.69 hr`, or any single period (leaving open an unresolved short-period SB2 inner binary vs. CCF peak switching across filled-in lines), and `TIC 468900162`'s low-SNR (`11.1`) broadened spectrum yields zero valid per-epoch RVs. Positive-controlled archive checks confirm zero ground optical/NIR spectra in ESO (Phase-3 + raw), ExoFOP-TESS, SDSS DR18, NOIRLab SPARCL, or MAST spectroscopy (plus zero Gemini hits on `TIC 468900162`; Gemini rate-limited queries on `4XMM`). Ground red/NIR high-resolution spectroscopy and sub-arcsecond speckle/AO imaging are needed to separate SB2 lines, solve orbits, and resolve both inner pairs.

## Corrections
- **2026-12-20:** Added Gaia DR4 `R = 11,500` RVS spectra and per-epoch radial velocities (`gaia_dr4_mdwarf_rvs_epochs.csv`), calibrated ground-spectroscopy null checks, and inspection of 16 archival HST ACS/WFC frames on `4XMM J184249.7-321246`. Confirmed M-dwarf temperatures (`3,363 K` on `4XMM`, replacing the `6,490 K` XP misfit; `3,536 K` on `TIC 468900162`), documented Ca II emission fill-in, `4XMM`'s quiet-photometry `−90.6 km/s` 4.23-hr jump, `TIC 468900162`'s `0/28` valid RVs, and HST core saturation (`~0.5″`), while noting both RV orbits remain unsolved.
