---
id: roman-j151849p720715-transient
name: Roman J151849.06+720715.2
short_description: 'New point source in Roman program 1028: absent in Euclid DR1, AB 23.18 on 20 Oct 2026, faded 4.25x
  by 4 Dec'
claim: 'Candidate supernova (SNU_055) discovered in untouched high-latitude Roman WFI commissioning program 1028 (RA
  229.704408 deg, Dec +72.120890 deg, b = +40.7 deg): absent in pre-2026 Euclid DR1 Wide Survey VIS/Y/J/H imaging (J
  > 25.29 AB, < 278 nJy; VIS > 26.62 AB, < 82 nJy), detected across 11 consecutive F129 exposures spanning 14.1 hr on
  2026-10-20/21 at 1950.1 ± 8.0 nJy (AB 23.175 ± 0.005, flat to -3.5 nJy/hr across 109 px of WFI09 dither), and faded
  by a factor of 4.253 ± 0.108 (1.572 ± 0.028 mag) to 458.6 ± 11.5 nJy (AB 24.746 ± 0.027) across all 3 F146 exposures
  44.6 days later on 2026-12-04 (WFI07, rotated 44 deg in roll), stationary to 1.1 mas (< 0.0003 arcsec/day, 2 sigma).
  Because F146 (0.927-2.000 um) strictly encloses F129 (1.131-1.454 um), the measured flux drop exceeds the mathematical
  Dirac-delta upper bound for any steady non-negative spectrum (3.034) by +11.3 sigma (same-chip WFI stars measure F129/F146
  = 1.029 ± 0.013). Consistent with a post-peak stripped-envelope SN Ibc at z ≈ 0.25 or SN Ia at z ≈ 0.45; no spectrum
  exists, so classification remains candidate.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j151849p720715-transient/f129_oct2021.webp
    label: 2026-10-20/21 · F129 proton-clipped median of 11 exposures (6610 s, WFI09) · 1950.1 ± 8.0 nJy
  - src: findings/assets/roman-j151849p720715-transient/f146_dec04.webp
    label: 2026-12-04 · F146 median of 3 exposures (361 s, WFI07, identical linear flux scale) · 458.6 ± 11.5 nJy
  - src: findings/assets/roman-j151849p720715-transient/diff_f146_minus_f129.webp
    label: Difference (2026-12-04 F146 minus 2026-10-20/21 F129) · Δf = −1491.6 ± 14.0 nJy
  - src: findings/assets/roman-j151849p720715-transient/diagnostic_lc_and_bound.webp
    label: Light curve, Euclid DR1 pre-2026 J ceiling, SN template fits, and +11.3σ bandpass-containment test
  - src: findings/assets/roman-j151849p720715-transient/at2026amvq_1031_precovery.webp
    label: 'Multi-program search validation: 75-day blind recovery of AT 2026amvq and P1084_F07 back to WFSC program
      1031 (2026-09-23)'
  cutout_label: Roman WFI program 1028 · 6.7" × 6.7" (N up, E left) · identical linear flux stretch in F129 and F146
    · do-not-use, saturated, dead, hot and off-core proton-jump pixels masked · green ticks mark Roman J151849.06+720715.2;
    five surrounding Euclid DR1 galaxies (2.2"–4.2" away) stay constant and vanish in the difference
  fov_arcsec: 6.7
  scale_label: 1" scale bar (9.1 Roman native pixels)
coords:
  ra_deg: 229.704408
  dec_deg: 72.12089
  epoch_mjd: 61334.17
identifiers:
- Roman J151849.06+720715.2
- SNU_055
- ICRS 229.704408 +72.120890
summary_rows:
- label: brightness
  value: AB 23.175 ± 0.005 (F129, 2026-10-20/21)
  dim: 1950.1 ± 8.0 nJy across 11 WFI09 exposures (14.1 hr, slope −3.5 nJy/hr); faded to AB 24.746 ± 0.027 (458.6 ± 11.5
    nJy, F146, 2026-12-04)
- label: before (Euclid DR1)
  value: 'absent: J > 25.29 AB (< 278 nJy)'
  dim: Euclid DR1 Wide Survey VIS > 26.62 AB (< 82 nJy), Y > 26.04 AB, H > 25.02 AB; 22 neighbour galaxies within 12"
    detected cleanly
- label: steady-SED proof
  value: f(F129)/f(F146) = 4.253 ± 0.108 (+11.3σ)
  dim: F146 (0.93–2.00 µm) strictly contains F129 (1.13–1.45 µm), capping any steady spectrum ≥0 at ≤3.034 (T9 dwarf
    1.97; same-chip stars 1.029 ± 0.013)
- label: detections
  value: 14 clean exposures, 2 filters, 2 detectors
  dim: WFI09 (3 visits, 109 px dither) and WFI07 (3 dithers, 44° roll rotation); PASS_CLEAN on release-wide predecessor
    latent check (0/12 pairs)
- label: motion
  value: 1.1 mas shift over 44.6 d (< 0.0003"/d)
  dim: stationary across 14.1 hr at Sun-Earth L2 and 44.6 d inter-epoch baseline; 0 JPL sbident matches; b = +40.7°,
    β = +80.7°
- label: environment & class
  value: fits post-peak SN Ibc (z≈0.25) or Ia (z≈0.45)
  dim: no host resolved at <0.2" to AB ~26.5 (faint dwarf host or 2.24" offset from Euclid J=23.50 galaxy); candidate
    pending spectrum
viewer_data:
  export_pill: Euclid DR1 pre-2026 <278 nJy · 2026-10-20/21 F129 1950 nJy (14.1 hr flat) · 2026-12-04 F146 459 nJy (−1.57
    mag)
  plot:
    mode: timeseries
    x_label: Days since 2026-10-20 21:36 UT (MJD 61333.90)
    y_label: Forced point-source flux (nJy)
    x_min: -3.0
    x_max: 48.0
    y_min: -50
    y_max: 2350
    y_ref: 278.4
    legend_pos: top-right
    series:
    - label: SNU_055 · F129 (WFI09, 11 exps)
      color: '#16a34a'
      style: points
      points:
      - - -0.0005
        - 2043.6
        - 21.8
      - - 0.0447
        - 1928.9
        - 21.4
      - - 0.0973
        - 1959.8
        - 21.2
      - - 0.1424
        - 1958.0
        - 21.0
      - - 0.2225
        - 1973.9
        - 21.6
      - - 0.2676
        - 1892.2
        - 21.0
      - - 0.3203
        - 1936.5
        - 20.9
      - - 0.3654
        - 1942.3
        - 21.0
      - - 0.4455
        - 1936.5
        - 21.1
      - - 0.5431
        - 1958.4
        - 21.1
      - - 0.5881
        - 1929.4
        - 20.8
    - label: SNU_055 · F146 (WFI07, 3 exps)
      color: '#dc2626'
      style: points
      points:
      - - 44.7214
        - 484.7
        - 20.3
      - - 44.7233
        - 458.6
        - 19.7
      - - 44.7251
        - 439.8
        - 19.9
    - label: SNU_055 · epoch medians
      color: '#0f172a'
      style: line+points
      points:
      - - 0.27
        - 1950.1
        - 8.1
      - - 44.72
        - 458.6
        - 11.5
    - label: Same-chip star REF_1 (scaled ×0.861)
      color: '#64748b'
      style: line+points
      points:
      - - 0.27
        - 1950.1
        - 6.5
      - - 44.72
        - 1897.8
        - 15.6
reproduce:
  command: sh findings/code/roman-j151849p720715-transient/run_all.sh
  files:
  - path: findings/code/roman-j151849p720715-transient/RULES.md
    label: Pre-registered selection rules and dated amendment AM1 frozen before unblinding
  - path: findings/code/roman-j151849p720715-transient/f1a_18exp_deep_photometry.csv
    label: Per-exposure forced L2 photometry (r=0.22, 0.39, 0.55 arcsec), DQ flags, and centroids for Roman J151849.06+720715.2
      and same-chip reference stars
  - path: findings/code/roman-j151849p720715-transient/f1a_deep_verification_summary.csv
    label: Summary of F129/F146 flux ratios, 14.1-hr intra-visit slopes, aperture growth, and astrometric shifts for
      Program 1028 candidates and same-chip stars
  - path: findings/code/roman-j151849p720715-transient/wfi_f129_f146_spectral_bounds.json
    label: Exact WFI F129/F146 steady-spectrum mathematical bounds across blackbodies, power laws, T9/Y0 brown dwarfs,
      red galaxies, and Dirac-delta lines
  - path: findings/code/roman-j151849p720715-transient/SNU_055_fit.json
    label: Supernova template fit results (SN Ibc, SN Ia, SN IIP, SLSN-I) for Roman J151849.06+720715.2
  - path: findings/code/roman-j151849p720715-transient/euclid_dr1_cone12.json
    label: Euclid DR1 Wide Survey (VIS, Y, J, H and photo-z) 12-arcsec cone queries establishing pre-2026 non-detection
      down to J=25.29 AB, VIS=26.62 AB
  - path: findings/code/roman-j151849p720715-transient/ls_dr9_north_cone12.json
    label: Legacy Survey DR9 North (g, r, z, W1, W2) 12-arcsec cone queries
  - path: findings/code/roman-j151849p720715-transient/crossval_summary.csv
    label: 56+1 public archive and live alert-broker cross-validation matrix
  - path: findings/code/roman-j151849p720715-transient/crossval_details.csv
    label: Detailed archive match rows including Fink TNS mirror and VizieR VII/292/north
  - path: findings/code/roman-j151849p720715-transient/skydex_matches.csv
    label: Skydex 15-arcsec cone match table (0 hits for Roman J151849.06+720715.2; positive-control hit for AT 2026amvq)
  - path: findings/code/roman-j151849p720715-transient/roman_dispersed_coverage.csv
    label: Check of Roman WFI grism and prism dispersed-exposure coverage
  - path: findings/code/roman-j151849p720715-transient/pixel_and_latent_vetting_summary.csv
    label: Master L2 pixel-level and release-wide predecessor latent-persistence vetting table for all 33 top candidates
      across all five untouched fields
  - path: findings/code/roman-j151849p720715-transient/latent_check_pairs.csv
    label: Per-exposure predecessor persistence audit pairs from latent_check_agy.py
  - path: findings/code/roman-j151849p720715-transient/forced_lc_AT2026amvq_1031_1084.csv
    label: 75-day cross-program forced F158 light curve of blind positive control AT 2026amvq extending back to untouched
      WFSC program 1031 (2026-09-23)
  - path: findings/code/roman-j151849p720715-transient/forced_lc_P1084_F07_1031_1084.csv
    label: 75-day cross-program forced F158 light curve of P1084_F07 extending back to untouched WFSC program 1031 (2026-09-23)
  - path: findings/code/roman-j151849p720715-transient/field_search_summary.csv
    label: Exposure counts, MJD baselines, overlap areas, galaxy counts, and 5-sigma depths across all five untouched
      Roman commissioning search fields
  - path: findings/code/roman-j151849p720715-transient/cut_flow_real_vs_controls.csv
    label: Selection cut flow comparing real epoch pairs against scrambled-epoch and split-visit empirical null controls
  - path: findings/code/roman-j151849p720715-transient/synthetic_injection_recovery.csv
    label: Synthetic point-source supernova injection completeness across magnitude and host surface brightness (15,600
      trials)
  - path: findings/code/roman-j151849p720715-transient/blind_positive_control_recovery.csv
    label: Blind positive-control census and recovery audit across high-latitude commissioning footprints
  - path: findings/code/roman-j151849p720715-transient/flag_cost_audit.json
    label: Empirical Roman WFI data-quality flag-cost audit on 43.5 million S/N>10 detections
  - path: findings/code/roman-j151849p720715-transient/wfsc_tweakreg_calibration.csv
    label: Astrometric tweakreg and focus-PSF calibration of WFSC programs 1035 and 1031 against program 1084
  - path: findings/code/roman-j151849p720715-transient/run_all.sh
    label: End-to-end reproducible command sequence
  - path: findings/code/roman-j151849p720715-transient/01_inventory.py
    label: 'Step 01: bucket & visit inventory across programs 1028, 1013, 1016, 1033, 1034, 1031, 1035, 1036, 1037'
  - path: findings/code/roman-j151849p720715-transient/02_positive_controls_census.py
    label: 'Step 02: WFSC footprint mapping and known-transient positive-control census'
  - path: findings/code/roman-j151849p720715-transient/03_fetch_and_extract_cats.py
    label: 'Step 03: L4 parquet retrieval and streaming L2 point-source extraction for WFSC program 1031'
  - path: findings/code/roman-j151849p720715-transient/03b_tweakreg_wfsc.py
    label: 'Step 03b: tangent-plane astrometric alignment and photometric zero-point tie for program 1031'
  - path: findings/code/roman-j151849p720715-transient/04_search_controls_injections.py
    label: 'Step 04: multi-epoch transient search, scrambled/split controls, DQ flag audit, and synthetic SN injections'
  - path: findings/code/roman-j151849p720715-transient/04b_catalog_triage.py
    label: 'Step 04b: cross-extractor and solar-proton-storm catalog triage'
  - path: findings/code/roman-j151849p720715-transient/04c_deep_lc_and_spike_audit.py
    label: 'Step 04c: multi-epoch catalog light-curve and bright-star spike audit'
  - path: findings/code/roman-j151849p720715-transient/05_pixel_vet_and_latents.py
    label: 'Step 05: L2 pixel forced photometry, difference stamps, motion bound, and release-wide predecessor latent
      persistence check'
  - path: findings/code/roman-j151849p720715-transient/05b_deep_f1a_and_merge.py
    label: 'Step 05b: 15-exposure proton-clipped deep verification, same-chip reference-star tie, and F129/F146 spectral-bound
      calculation'
  - path: findings/code/roman-j151849p720715-transient/06_crossval_and_sn_fit.py
    label: 'Step 06: 56-archive cross-validation and redshifted supernova light-curve template fitting'
  - path: findings/code/roman-j151849p720715-transient/06b_euclid_and_spec_check.py
    label: 'Step 06b: Euclid DR1 Wide Survey VIS/Y/J/H cone check, Legacy DR9 North check, and dispersed-exposure audit'
  - path: findings/code/roman-j151849p720715-transient/07_build_skydex_package.py
    label: 'Step 07: builds cutouts, diagnostic figures, and this Skydex finding entry'
  repo: null
  data_inputs: Public NASA Roman Space Telescope WFI commissioning archive s3://stpubdata/roman/public/ across previously
    unsearched long-baseline extragalactic programs 1028 (L2 _cal/_wcs.asdf & L4 _cat.parquet, 2026-10-05 to 2026-12-04),
    1013 + 1016 (2026-11-01 to 2026-12-01), 1033 + 1034 (2026-10-01 to 2026-11-07), and WFSC early-PFAC program 1031
    (2026-09-23 to 2026-09-29) paired with 1084 (2026-10-01 to 2026-12-07), plus IRSA Euclid DR1 Wide Survey and NOIRLab
    Legacy Survey DR9 North public catalogues.
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope, Wide Field Instrument (commissioning programs 1028, 1013, 1016,
    1033, 1034, 1031, 1084) and ESA Euclid Wide Survey (DR1)
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with agy (AI agents)'
data:
  survey: NASA Roman Space Telescope WFI Commissioning & ESA Euclid DR1 Wide Survey
  release: Roman public commissioning data release (December 2026) and Euclid DR1 Wide Survey via IRSA
  usage_rules: Public NASA/STScI and ESA/IRSA archival products; no proprietary period.
known_check:
  date: '2026-12-12'
  sources:
  - IAU Transient Name Server via Fink TNS mirror (10" and 30' cones, verified with AT 2026amvq positive control)
  - Skydex live findings & attached tables index (528 findings, commit 214c31f)
  - ESA Euclid DR1 Wide Survey & Q1 MER + PHZ catalogues via IRSA TAP (12" cone)
  - Gaia DR3 & Gaia DR4 (gaia_source, vari_agn, qso_candidates, galaxy_candidates, science_alerts, compact_companion)
  - NOIRLab Legacy Survey DR8/DR9 North (cat.fits & VizieR VII/292/north), Pan-STARRS1 DR1/DR2, SDSS DR18, DESI DR1
  - ALeRCE & Fink ZTF + Rubin/LSST alert brokers, ANTARES broker, and 26 live SCiMMA Hopskotch streams
  - AllWISE, CatWISE2020, unWISE, NEOWISE-R single-exposure time series, 2MASS, Spitzer SEIP
  - SIMBAD, NED, Chandra CSC2, XMM-Newton, Swift, eROSITA DR1, LoTSS DR2, VLASS, FIRST, AAVSO VSX, ASAS-SN
  - JPL Small-Body Identification API (sb_ident) evaluated at exact Roman Sun-Earth L2 state vector
  result: 0 matches within 60" on Skydex and 0 within 1642" (27.4') on TNS (nearest AT 2024cef; positive control AT 2026amvq
    recovered blind at 0.007"). Covered by Euclid DR1 Wide Survey, which detects 22 neighbour galaxies within 12" down
    to VIS = 26.62 AB (82 nJy) and J = 25.29 AB (278 nJy) but shows empty sky at 229.704408, +72.120890 (< 2.24"). 0
    matches in Gaia DR3/DR4, PS1, Legacy DR9 North (< 9.1"), ZTF/LSST/Hopskotch brokers, WISE/2MASS, radio/X-ray catalogues,
    SIMBAD, NED, or JPL sb_ident.
---

## Summary of the Untouched Multi-Epoch Roman Search

Previous transient searches in the Roman Space Telescope commissioning release examined programs `1049`, `1062`, `1084`, `1089`, `1020`, and `1042`. We carried out a pre-registered multi-epoch supernova and extragalactic transient search (`RULES.md`, frozen `2026-12-12T12:23:30Z` with one dated solar-proton-storm & cross-extractor amendment `AM1` prior to pixel unblinding) across four previously unsearched high-latitude long-baseline commissioning program groups totaling **419 exposures** and **2.31 million multi-exposure extended galaxies**:

| Field group | Programs | Filters & baseline | Area ($\mathrm{deg}^2$) | Multi-exp galaxies | Single-exp $5\sigma$ (AB) | Injection $m_{50}$ (isol / outsk / inner) | Scrambled null (T / F) | Verified novel SNe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `F1A_1028_229p72` | `1028` | `F129` (Oct 20/21) $\to$ `F146` (Dec 04), **44.72 d** | 0.2537 | 281,596 | 27.08 | 26.25 / 27.50 / 25.70 | 4 / 85 (proton storm) | **1 (`Roman J151849.06+720715.2`)** |
| `F2_1013_1016_205p70` | `1013+1016` | `F158` (Nov 01 $\to$ Dec 01), **30.77 d** | 0.0615 | 30,066 | 25.01 | 24.24 / 24.78 / 24.19 | 0 / 0 | 0 (2 L2-vetted false positives) |
| `F3_1033_1034_1028NEP` | `1033+1034+1028` | `F146` (Oct 01 $\to$ Nov 29), **58.32 d** | 0.2344 | 303,876 | 27.93 | 25.66 / 25.97 / 25.58 | 0 / 0 | 0 (10 L2-vetted false positives) |
| `F4A_PFAC_EARLY_F158` | `1031+1084` | `F158` (Sep 23 $\to$ Dec 07), **74.99 d** | 0.2539 | 1,113,754 | 26.71 | 25.28 / 25.74 / 25.50 | 2 / 10 (cross-extractor) | 0 new; **2 blind PFAC recoveries** |
| `F4B_PFAC_1028_1033` | `1028+1033+1084` | `F129`/`F146` (Oct 03 $\to$ Dec 01), **58.30 d** | 0.3138 | 580,418 | 26.83 | 26.25 / 26.71 / 25.95 | 0 / 0 (`F146`) | 0 (1 L2-vetted sub-threshold) |

Direct L2 pixel extraction of Wavefront Sensing & Control (`WFI_WFSC`) programs `1035` and `1031` showed that `1035` Visit 01 (`2026-09-14`) was a coarse secondary-mirror defocus sweep (`144 px` doughnut rings) and Visit 02 (`2026-09-21`) remained partially defocused, whereas **`1031` (`2026-09-23` and `2026-09-29`, MJD `61306.06` and `61312.50`) achieved full diffraction-limited focus** (`20.6–21.1 mas` astrometric RMS against `1084`), extending the usable PFAC `F158` baseline **8.3 days earlier** than program `1084` (`74.99 days` total). Across all five fields, we audited data-quality flag costs on `43.5 million` $\mathrm{S/N}>10$ detections (confirming `OTHER_BAD_PIXEL` bit 30 is set on `10.7%–12.7%` of clean high-$\mathrm{S/N}$ sources including known positive control `AT 2026amvq`, so it was never blindly cut), ran `15,600` synthetic point-source injections across three host-surface-brightness regimes, and vetted **33 top candidates directly on streamed L2 `_cal.asdf` pixels** with `latent_check_agy.py`.

---

## Evidence for `Roman J151849.06+720715.2` (`SNU_055`)

1. **Three-epoch space-telescope rise and decline (`Euclid DR1 Wide` $\to$ `Roman F129` $\to$ `Roman F146`).**
   - **Pre-2026 baseline (ESA Euclid DR1 Wide Survey):** Covered by `euclid_dr1_mer_catalogue_wide_survey`, which detects **22 faint galaxies within `12"`** of the transient down to `VIS = 26.62 AB` (`81.7 nJy`), `Y = 26.00 AB` (`144.9 nJy`), `J = 25.29 AB` (`278.4 nJy`), and `H = 25.02 AB` (`357.0 nJy`), including four surrounding galaxies visible in our `6.7" × 6.7"` cutouts at `2.24"` ESE (`J = 23.50 AB`), `2.83"` N (`J = 24.33 AB`), `3.14"` WNW (`J = 24.70 AB`), and `4.24"` ENE (`J = 21.50 AB`). **No pre-2026 source is present within `2.24"` of `Roman J151849.06+720715.2`**, requiring a pre-eruption flux `< 278 nJy` in $J$ (`> 25.29 AB`) and `< 82 nJy` in `VIS` (`> 26.62 AB`) — more than **7.0× (`> 2.1 mag`) fainter** than our October 2026 Roman $J$-band (`F129`) measurement.
   - **October 2026 high state (`2026-10-20/21`, MJD `61333.900–61334.488`):** Detected at $\mathrm{S/N} = 90\text{--}94$ per exposure on **11 clean `600.87 s` `F129` exposures** spanning **14.1 continuous hours** across three visits (`r0102814015`, `r0102814016`, `r0102814017`) on detector `WFI09` as the dither pattern stepped **109.2 pixels** from `(2339.7, 2743.8)` to `(2393.1, 2839.6)`. Forced PSF-aperture photometry yields a median flux of **`1950.1 ± 8.0 nJy` (`AB 23.175 ± 0.005`)** and an intra-epoch linear slope of **`−3.45 nJy/hr` (`< 0.18%/hr`)**, excluding cosmic-ray/proton hits (which plagued 48.5% of single `F129` frames during the 2026-10-20 solar proton storm), hot pixels, fast M/ultracool-dwarf flares, and short-period variables.
   - **December 2026 faded state (`2026-12-04`, MJD `61378.621–61378.625`):** Re-observed **44.6 days later** in all **3 `120.17 s` `F146` dithers** (`r0102820029001001001..003001`) on a different detector (**`WFI07`**, `(1302.8, 427.2)` to `(1300.9, 434.5)`) at a **`44.0°` rotated telescope roll angle** (`160.2°` vs `203.6°–204.2°`), yielding `484.7 ± 20.3`, `458.6 ± 19.7`, and `439.8 ± 19.9 nJy` (median **`458.6 ± 11.5 nJy`, `AB 24.746 ± 0.027`**).

2. **Bandpass-containment theorem excludes any steady physical spectrum at `+11.3σ` independent of Euclid.**
   - Roman's wide `F146` filter (`0.927–2.000 µm`, $\int T_{\mathrm{F146}}\,d\ln\lambda = 0.7208$) **completely encloses** `F129` (`1.131–1.454 µm`, $\int T_{\mathrm{F129}}\,d\ln\lambda = 0.2303$). Because every photon inside `F129` also passes through `F146` with nearly identical peak throughput, no steady non-negative spectral energy distribution $f_\nu(\lambda) \ge 0$ can exceed the Dirac-delta kernel supremum:
     $$\sup_{f_\nu(\lambda) \ge 0} \frac{\langle f_\nu \rangle_{\mathrm{F129}}}{\langle f_\nu \rangle_{\mathrm{F146}}} = 3.034 \quad (\Delta m_{\max} = -1.205\ \mathrm{mag}\ \text{at}\ \lambda = 1.281\ \mu\mathrm{m}).$$
   - Realistic extreme steady spectra lie well below this mathematical ceiling: blackbodies (`400–25,000 K`) give `0.007–1.066`, power laws ($f_\nu \propto \nu^\alpha$, $\alpha \in [-4, +4]$) give `0.570–1.039`, and a realistic T9 methane brown dwarf gives `1.971` (`0.737 mag`).
   - Six unresolved same-chip reference stars measured identically on the exact same `WFI09`/`WFI07` (`REF_SNU_055_1`, `REF_SNU_055_2`), `WFI16`/`WFI18`, and `WFI11`/`WFI12` exposures yield **`f(F129)/f(F146) = 1.028 ± 0.009` and `0.980 ± 0.007`** on `WFI09`/`WFI07` (six-star mean **`1.029 ± 0.013`**), confirming relative `F129`/`F146` calibration on these chips to `< 3%` (`f1a_deep_verification_summary.csv`).
   - `Roman J151849.06+720715.2` faded by **`f(F129)/f(F146) = 4.253 ± 0.108` (`−1.572 ± 0.028 mag`)** — exceeding the strict Dirac-delta steady-spectrum bound (`3.034`) by **`+11.3σ`** and any realistic T9 brown dwarf (`1.971`) by **`+21.1σ`**. Measuring inside a wide `r = 0.385"` (`3.5 px`) un-aperture-corrected circle gives the same drop (`1672 nJy` $\to$ `409 nJy`, ratio `4.09×`), ruling out PSF or aperture-loss artifacts.

3. **Persistence, detector defects, diffraction spikes, and moving objects all ruled out.**
   - **Predecessor persistence (`latent_check_agy.py`):** Checked all 12 release-wide same-detector predecessor exposures prior to the `WFI09` and `WFI07` detections (`latent_check_pairs.csv`): **`PASS_CLEAN`** (`0` flagged predecessors; brightest prior source within `8 px` was `AB 21.99`, `> 8 mag` below saturation).
   - **Data quality & PSF shape:** `dq_center = 0` and `dq_3x3 = 0` on 13 of 14 exposures (one Visit 17 exposure crossed an isolated bad pixel bit `32769` and is masked automatically). Peak-to-`3×3` flux concentration is `0.361–0.391`, matching unresolved field stars, and no bright star or diffraction spike lies near the field.
   - **Stationarity at Sun-Earth L2:** Centroid offset between the `2026-10-20/21` `WFI09` median (`229.704408°, +72.120889°`) and `2026-12-04` `WFI07` median (`229.704408°, +72.120890°`) is **`1.1 mas` (`0.0011"` over `44.6 d`, `< 0.0003"/day` at `2σ`)**. At ecliptic latitude `+80.7°`, Roman's L2 motion over `14.1 hr` and `44.6 d` excludes bound Solar System objects out to `> 40,000 AU`, and JPL `sb_ident` queried with Roman's exact L2 state vector returns `0` minor planets.

---

## Measured Photometry

Representative per-visit and per-epoch forced L2 measurements (`r = 0.22"` aperture with WFI PSF aperture corrections `1.43` in `F129` and `1.46` in `F146`; full 150-row exposure table including same-chip reference stars in `f1a_18exp_deep_photometry.csv`):

| Epoch (UTC) | MJD | Program / Visit | Det | Filter | Clean exps | Forced flux (nJy) | AB mag | Raw $r=0.385"$ (nJy) | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pre-2026 | — | Euclid DR1 Wide | — | `VIS` / `J` | — | $< 82$ / $< 278$ | $> 26.62$ / $> 25.29$ | — | 22 neighbours $< 12"$ detected; empty at $< 2.24"$ |
| `2026-10-20 21:35–01:01` | 61333.971 | `1028` / `v14015` | `WFI09` | `F129` | 4 × 601 s | $1958.9 \pm 10.7$ | $23.170 \pm 0.006$ | $1783.5 \pm 10.2$ | Dither shift 31 px; `dq_3x3 = 0` |
| `2026-10-21 02:56–06:22` | 61334.194 | `1028` / `v14016` | `WFI09` | `F129` | 4 × 601 s | $1939.4 \pm 10.6$ | $23.181 \pm 0.006$ | $1652.7 \pm 9.7$ | Post-proton-storm; `dq_3x3 = 0` |
| `2026-10-21 08:17–11:43` | 61334.426 | `1028` / `v14017` | `WFI09` | `F129` | 3 × 601 s | $1936.6 \pm 12.1$ | $23.182 \pm 0.007$ | $1673.8 \pm 11.3$ | 14.1 hr total span; flat `−3.5 nJy/hr` |
| `2026-12-04 14:54–15:00` | 61378.623 | `1028` / `v20029` | `WFI07` | `F146` | 3 × 120 s | $458.6 \pm 11.5$ | $24.746 \pm 0.027$ | $408.9 \pm 12.7$ | Roll rotated $44^\circ$; `−1.572 ± 0.028 mag` |

---

## Inferred Nature and Caveats

- **Supernova template fits (`SNU_055_fit.json`):** Fitting redshifted cooling + $^{56}\mathrm{Co}$-tail supernova templates (`06_crossval_and_sn_fit.py`) shows good agreement with a post-peak **stripped-envelope `SN Ibc` at $z \approx 0.25$** ($M_{\mathrm{peak}} = -17.32$, explosion near MJD `61314` / `2026-10-01`, $\chi^2/\mathrm{dof} = 0.28/1$) or a **Type `Ia` supernova at $z \approx 0.45$** ($M_{\mathrm{peak}} = -19.31$, explosion near MJD `61281`, $\chi^2/\mathrm{dof} = 0.51/1$). Plateau `SN IIP` models fade too slowly ($\chi^2 = 5.88$) unless caught right at plateau drop-off, and `SLSN-I` templates at $z \gtrsim 1$ evolve too slowly in observer frame ($\chi^2 = 682.6$).
- **Host environment:** No extended host galaxy is resolved directly beneath the point source to `AB ~ 26.5` (`VIS > 26.62` in Euclid DR1; slight widening of the `r = 0.385"`/`r = 0.22"` flux ratio from `0.863` in `F129` to `0.892` in `F146` is consistent with a faint `AB ~ 27` underlying dwarf host contributing `~30–60 nJy`, or an outskirts explosion `2.24"` / `~8–13 kpc` from the neighbouring Euclid galaxy `2297061824721205873` at `J = 23.50 AB`).
- **Caveats (measured vs. inferred):** While **real temporal fading of a stationary non-stellar point source is established at `> 11.3σ`**, Roman program `1028` sampled this sky position on only two epochs (`2026-10-20/21` in `F129` and `2026-12-04` in `F146`) with no dispersed grism/prism exposure on `F1A`. Without a spectrum or multi-band rise curve, a rare fast extragalactic nuclear/relativistic transient or an extreme outer-halo cataclysmic outburst at `d > 25 kpc` cannot be ruled out purely from two Roman epochs plus Euclid's pre-2026 upper limit; hence we report `status: candidate` and `kind: transient-candidate`.

---

## Blind Positive Controls and Left-Out Candidates Across All Four Program Groups

- **Early-PFAC `1031` (`2026-09-23` & `2026-09-29`) blind recoveries:** Our streaming L2 search on WFSC program `1031` paired with `1084` (`F4A_PFAC_EARLY_F158`) recovered known TNS supernova candidate **`AT 2026amvq` (`SNU_610`)** blind at `0.007"` (`816 ± 39 nJy` on `2026-09-23` $\to$ `1290 ± 21 nJy` on `2026-12-07`, `diff_SN = 14.7`) and independently recovered PFAC candidate **`P1084_F07` (`SNU_659`, `263.028279, +73.156938`)**, extending its flat pre-rise `F158` baseline 8.3 days earlier (`355 ± 33` and `385 ± 34 nJy` on `2026-09-23/29`, peaking at `744 ± 17 nJy` on `2026-10-29`, and declining to `569–584 nJy` in December; listed in `cat_candidates_pfac1084.csv` of `roman-j173931p725738-transient` and not claimed as a new discovery here). Other known `1084`/`1042` transients either lay outside `1031`'s single-pointing footprint (`AT 2026amvp`, `SN 149014`, `1042` NEP SNe) or were fainter (`26.2–26.9 AB`) than `1031`'s single-`136 s` exposure completeness (`m_{50} = 25.28–25.74 AB`).
- **Held-back two-epoch cross-band candidates in Program `1028` (`Left out`):** Three additional pixel-clean `F1A_1028_229p72` sources with large `F129` vs `F146` differences are documented in `f1a_deep_verification_summary.csv` and deliberately **left out** of discovery claims because two-epoch cross-band `F129`/`F146` data alone cannot mathematically exclude steady extreme SEDs for them:
  - `SNU_090` (`228.547103, +71.517466`): `58.3 ± 6.1 nJy` (`F129`) $\to$ `334.0 ± 10.2 nJy` (`F146`, `F146/F129 = 5.73×`, absent in Euclid DR1 Wide); because `F146` extends to `2.00 µm` outside `F129`, an extreme `VIS`-dropout $z \sim 2.8\text{--}3.2$ Balmer-break galaxy (`F146/F129 = 4.4–6.5`) cannot be strictly excluded without a second `F146` epoch.
  - `SNU_153` (`228.665598, +71.827019`): `130.7 ± 6.5 nJy` (`F129`) $\to$ `486.7 ± 11.1 nJy` (`F146`, `F146/F129 = 3.72×`, outside Euclid DR1 footprint); likewise compatible with a steady $z \sim 2.6$ Balmer-break galaxy.
  - `SNU_150` (`228.926464, +71.927432`): `490.0 ± 5.1 nJy` (`F129`) $\to$ `169.8 ± 9.9 nJy` (`F146`, `F129/F146 = 2.886 ± 0.170`, outside Euclid DR1 footprint); sits just below the `3.034` strict steady-spectrum bound.
- **Pixel-diagnosed false-transient modes (`pixel_and_latent_vetting_summary.csv`):** All remaining 28 L2-vetted candidates across `1013+1016` (`F2`), `1033+1034+1028NEP` (`F3`), `1031+1084` (`F4A`), and `1028+1033` (`F4B`) were cleanly rejected as rotating bright-star diffraction spikes (`8`), `DO_NOT_USE` dead-pixel galaxy-core dropouts at one dither (`3`), single-exposure `HOT`/`JUMP_DET` hits (`2`), or steady galaxies with cross-extractor aperture offsets (`15`).
