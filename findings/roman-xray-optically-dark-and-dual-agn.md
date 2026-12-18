---
id: roman-xray-optically-dark-and-dual-agn
name: Nine Gaia-dark hard X-ray AGN and two sub-arcsecond dual-nucleus mergers resolved by Roman WFI
batch_count: 9
short_description: Nine uncataloged optically dark hard X-ray AGN (two 0.49-1.06 arcsec dual nuclei) in Roman WFI coadds
claim: 'A pre-registered cross-match of Chandra CSC 2.2, XMM-Newton 5XMM-DR15, and eROSITA eRASS1 across 113 Roman
  Space Telescope WFI imaging fields (24,594 raw X-ray overlaps; 1,245 exact L3 optical+NIR skycell matches) unblinds
  122 pure-extragalactic X-ray sources across 21 drizzled (0.055 arcsec/px) skycells alongside 442 4x displaced-sky
  (+-30 arcsec) null controls and 171 empirical single-star PSF controls. Chandra sources show a 54x sub-0.5 arcsec
  Roman NIR counterpart excess over displaced sky (75.0% real vs 1.4% null). Nine previously uncharacterized, Gaia-dark,
  SIMBAD-free hard X-ray AGN candidates in Programs 1060 and 1061 emerge brightly in Roman F213 (20.06-23.26 AB
  mag, SNR 69-288) with extreme optical-to-NIR colors (F062-F213 = 2.60-3.58 mag, calibrated P_chance = 0.0001-0.0011),
  including two Roman-resolved dual-nucleus mergers: 5XMM J032212.4-370847 (sep = 0.492 arcsec, PA = 26.6 deg across
  F062, F158, and F213) and 2CXO J032211.3-371748 (sep = 1.058 arcsec, PA = 332.1 deg, HR = +1.00). Four COSMOS
  blind positive controls are recovered blindly: the recoiling/dual SMBH CID-42 (2CXO J100043.1+020637 at sep =
  0.507 arcsec, PA = 220.6 deg) and three F062-dropout hard X-ray AGN confirmed at z = 0.999, 2.164, and 2.322 (100%
  purity).'
claim_type: new discovery
status: candidate
kind: obscured-and-dual-xray-agn-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-xray-optically-dark-and-dual-agn/fig2_dual_nucleus_flagships.webp
    label: 'Multi-band Roman WFI (0.055"/px) dual-nucleus flagships: blind positive control CID-42 (0.51") and novel
      dual+dark mergers 5XMM J032212.4-370847 (0.49") and 2CXO J032211.3-371748 (1.06")'
  - src: findings/assets/roman-xray-optically-dark-and-dual-agn/fig3_optically_dark_agn_mosaic.webp
    label: Six novel Gaia-dark, SIMBAD-free hard X-ray AGN in Programs 1060 and 1061 emerging brightly in Roman
      F213 (2.13 um) vs faint/clumpy F062 (0.62 um)
  - src: findings/assets/roman-xray-optically-dark-and-dual-agn/fig4_blind_positive_controls_cosmos.webp
    label: 'COSMOS (Program 1049) blind positive controls: 3/3 F062-undetected hard X-ray detections are confirmed
      z = 1.00-2.32 obscured AGN'
  cutout_label: Roman WFI L3 drizzled (0.055"/px) multi-band cutouts (asinh stretch) with 1-sigma X-ray positional
    error circles
  fov_arcsec: 3.0
  scale_label: 3.0 arcsec cutouts at 0.055 arcsec/px
  figure: findings/assets/roman-xray-optically-dark-and-dual-agn/fig1_astrometric_null_calibration.webp
  figure_caption: '(A) X-ray to Roman NIR separation distribution for 122 real extragalactic X-ray sources vs 442
    4x displaced-sky null controls (Chandra <=0.5": 75.0% real vs 1.4% null, 54x excess); (B) Optical-NIR color
    (F062 - F_NIR) vs X-ray hardness ratio (HR) highlighting the 9 novel obscured/dual AGN discoveries and 3 COSMOS
    z=1.0-2.3 blind positive controls.'
coords:
  ra_deg: 50.551823
  dec_deg: -37.146671
  epoch_mjd: 61350.0
identifiers:
- 5XMM J032212.4-370847
- 2CXO J032211.3-371748
- 2CXO J032206.6-371908
- 2CXO J032215.0-371412
- 2CXO J032212.6-371211
- 2CXO J032159.1-371456
- 2CXO J032933.4-522923
- 5XMM J033111.2-522216
- 5XMM J033020.5-523130
summary_rows:
- label: X-ray x Roman overlap
  value: 24,594 raw -> 1,245 exact L3 opt+NIR skycell matches
  dim: Chandra CSC 2.2 (576), XMM 5XMM-DR15 (571), eROSITA eRASS1 (98) across 113 Roman imaging fields
- label: Unblinded & null controls
  value: 122 real X-ray AGN vs 442 4x displaced-sky nulls
  dim: 21 pure-extragalactic skycells (Programs 1009, 1049, 1060, 1061, 1062) + 171 single-star PSF controls
- label: Astrometric lock excess
  value: 75.0% real vs 1.4% null (54x) for Chandra <= 0.5"
  dim: 'All-mission <= 1.0": 59.8% real (73/122) vs 6.1% null (27/442); 7,069 arcsec^2 displaced sky calibrated'
- label: Novel discoveries
  value: 9 Gaia-dark hard X-ray AGN (2 dual-nucleus mergers)
  dim: F062-F213 = 2.60-3.58 mag, P_chance = 0.0001-0.0011, 0 Gaia/SIMBAD/Skydex matches, 0 latent failures
- label: Blind positive controls
  value: CID-42 (0.507", PA 220.6 deg) + 3/3 COSMOS z=1.0-2.3 AGN
  dim: ACS-GC 20145641 (z=0.999), ACS-GC 20063999 (z=2.164), COSMOS2015 736288 (z=2.322) recovered blind
viewer_data:
  export_pill: Nine Gaia-dark hard X-ray AGN & two sub-arcsecond dual nuclei in Roman WFI
  plot:
    mode: scatter
    x_label: X-Ray Hardness Ratio (HR)
    y_label: Roman Optical-NIR Color (F062 - F_NIR, AB mag)
    series:
    - label: Novel Dual-Nucleus + Dark AGN (N=2)
      color: '#ff7f0e'
      points:
      - x: 0.27
        y: 3.41
        label: 5XMM J032212.4-370847 (0.49" dual (PA 26.6 deg, 3 bands))
      - x: 1.0
        y: 3.368
        label: 2CXO J032211.3-371748 (1.06" dual (PA 332.1 deg, F158+F213))
    - label: Novel Optically Dark Hard X-Ray AGN (N=7)
      color: '#d62728'
      points:
      - x: 1.0
        y: 3.417
        label: 2CXO J032206.6-371908 (F213=22.131, P_ch=0.00023)
      - x: 1.0
        y: 3.086
        label: 2CXO J032215.0-371412 (F213=21.528, P_ch=0.00013)
      - x: 1.0
        y: 3.182
        label: 2CXO J032212.6-371211 (F213=23.256, P_ch=0.00024)
      - x: 1.0
        y: 3.58
        label: 2CXO J032159.1-371456 (F213=22.259, P_ch=0.00069)
      - x: 0.54
        y: 2.596
        label: 2CXO J032933.4-522923 (F213=20.326, P_ch=0.0002)
      - x: 0.44
        y: 2.758
        label: 5XMM J033111.2-522216 (F213=21.277, P_ch=0.00108)
      - x: 0.22
        y: 2.688
        label: 5XMM J033020.5-523130 (F213=20.058, P_ch=0.00032)
    - label: COSMOS z=1.0-2.3 Blind Controls (N=3)
      color: '#2ca02c'
      points:
      - x: 0.97
        y: 3.154
        label: 2CXO J100100.5+023133 (ACS-GC 20145641 (rG, z=0.999); F062 undetected, HR=+0.97)
      - x: 0.81
        y: 2.847
        label: 2CXO J100047.0+020709 (ACS-GC 20063999 (AGN, z=2.164); F062 undetected, W1-W2=+1.80)
      - x: 1.0
        y: 2.416
        label: 2CXO J100107.5+022456 (COSMOS2015 736288 (AGN, z=2.322); F062 undetected, HR=+1.00)
reproduce:
  command: python3 findings/code/roman-xray-optically-dark-and-dual-agn/05_analyze_candidates.py
  files:
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/RULES.md
    label: Pre-registered protocol frozen before unblinding
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/novel_9_discoveries.csv
    label: Nine novel obscured & dual-nucleus X-ray AGN candidates
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/blind_positive_controls.csv
    label: Four COSMOS blind positive controls (CID-42 + 3 z=1.0-2.3 AGN)
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/unblind_real.csv
    label: All 122 unblinded extragalactic X-ray sources
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/unblind_null4x.csv
    label: All 442 4x displaced-sky null control measurements
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/star_psf_controls.csv
    label: 171 empirical same-skycell single-star PSF controls
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/vet_skydex.csv
    label: Skydex internal deduplication report (0 novel collisions)
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/vet_latent_15.csv
    label: Predecessor-exposure persistence/latent check report
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/01_query_xray_catalogs.py
    label: HEASARC TAP query for CSC 2.2, 5XMM-DR15, and eRASS1
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/04_unblind_skycells.py
    label: Roman L3 streaming photometry, empirical PSF, and 4x null pipeline
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/05_analyze_candidates.py
    label: P_chance calibration and two-peak valley-dip dual-nucleus analysis
  - path: findings/code/roman-xray-optically-dark-and-dual-agn/06_make_figures.py
    label: WebP figure generator
  data_inputs: Public Roman Space Telescope WFI L3 skycell coadds (stpubdata.s3.amazonaws.com), HEASARC TAP (csc,
    xmmssc, erass1main), ESA Gaia TAP, IRSA CatWISE2020, and SIMBAD TAP.
credit:
  observed_by: NASA Roman Space Telescope WFI, Chandra X-ray Observatory, ESA XMM-Newton, eROSITA-DE
  measured_by: Anna Cao, Alex Cao, Phuong Cao (with agy AI research agents)
  found_by: Anna Cao, Alex Cao, Phuong Cao (with agy AI research agents)
data:
  survey: Roman Space Telescope WFI Commissioning / Public L3 Coadds x Chandra CSC 2.2 x 5XMM-DR15 x eRASS1
  release: Roman Public Release (Dec 2026), CSC 2.2, 5XMM-DR15, eRASS1, Gaia DR3/DR4, CatWISE2020
  usage_rules: Public NASA/ESA/HEASARC/CDS archival data; no proprietary or gated data used.
known_check:
  date: '2026-12-13'
  sources:
  - Skydex (750+ entries)
  - SIMBAD TAP
  - ESA Gaia DR3/DR4
  - Legacy Survey DR10
  - IRSA CatWISE2020
  - Predecessor-exposure latent check
  result: All 9 novel candidates in Programs 1060 and 1061 have 0 Skydex matches, 0 Gaia counterparts within 2.5",
    0 Legacy Survey DR10 optical detections, and 0 SIMBAD optical/IR counterparts or redshifts (2CXO J032212.6-371211
    has only an uncharacterized X-ray-only catalog entry CXOU J032212.6-371212). One initial dual-peak candidate
    in Program 1009 (5XMM J170218.1+341024) was rejected as a foreground Tycho binary star (TYC 2598-428-1). All
    4 COSMOS blind positive controls (CID-42 and 3 z=1.0-2.3 obscured AGN) matched their known literature classifications.
---

# Nine Gaia-Dark Hard X-Ray AGN and Two Sub-Arcsecond Dual-Nucleus Mergers Resolved by Roman WFI

## Summary
Using a pre-registered multi-wavelength protocol (`RULES.md`, frozen before Roman pixel unblinding), we cross-matched **Chandra CSC 2.2**, **XMM-Newton 5XMM-DR15**, and **eROSITA eRASS1** across all 113 Roman Space Telescope WFI imaging sky fields (**24,594** raw X-ray overlaps; **1,245** exact L3 optical+NIR skycell matches across 422 skycells). Unblinding **122** pure-extragalactic X-ray sources across **21** drizzled (`0.055"/px`) multi-band skycells (Programs `1009`, `1049`, `1060`, `1061`, `1062`) alongside **442** 4x displaced-sky (`+-30"` RA/Dec) null controls and **171** empirical single-star PSF controls yields:

1. **54x Sub-Arcsecond Astrometric Lock**: Within `<= 0.5"`, **75.0%** (`45/60`) of Chandra sources have an `SNR >= 10` Roman NIR counterpart vs **1.4%** (`3/217`) in the 4x displaced-sky null control (`59.8%` vs `6.1%` within `<= 1.0"` across all missions).
2. **Nine Novel Optically Dark Hard X-Ray AGN Candidates (`P_chance = 0.0001–0.0011`)**: All nine sit in Roman's southern multi-band fields (Programs `1060` and `1061`, 4–5 filters including `F062` and `F213`), have **zero Gaia counterparts** within `2.5"`, **zero SIMBAD optical/IR counterparts or redshifts**, **zero Skydex collisions**, and **zero persistence/latent failures**. Three show red CatWISE mid-IR AGN torus colors (`W1 - W2 = +0.67` to `+0.79 mag`), and five have ultra-hard Chandra spectra (`HR = +1.00`, zero soft photons — Compton-thick candidates).
3. **Two Roman-Resolved Dual-Nucleus Obscured Mergers**:
   - **`5XMM J032212.4-370847`** (Program `1060`): `sep = 0.492"`, `PA = 26.6 deg` resolved across all three bands (`F062`, `F158`, `F213`) with `F213 = 20.89 AB` and `F062 - F213 = 3.41 mag` (`P_chance = 0.0002`).
   - **`2CXO J032211.3-371748`** (Program `1060`): ultra-hard (`HR = +1.00`), `0.12"` Chandra-locked obscured nucleus (`F213 = 22.75 AB`, `F062 - F213 = 3.37 mag`) paired with a distinct optical/NIR companion at `sep = 1.058"`, `PA = 332.1 deg` (`P_chance = 0.0002`).
4. **100% Blind Positive Control Recovery (COSMOS `1049`)**: Our pipeline blindly recovered the iconic recoiling/dual SMBH **CID-42** (`2CXO J100043.1+020637`, `z = 0.3596`) at `sep = 0.507"`, `PA = 220.6 deg` across `F062` and `F158`, and all three `F062`-undetected hard Chandra dropouts in COSMOS are confirmed `z = 0.999–2.322` obscured AGN (`100%` purity).

## Novel Discovery Catalog (Programs 1060 & 1061)

| X-Ray Source | Channel | Prog | RA (deg) | Dec (deg) | Sep (") | F213 (AB) | F062-F213 | HR | W1-W2 | P_chance | Roman Morphology / Notes |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `5XMM J032212.4-370847` | Dual+Dark | 1060 | 50.551823 | -37.146671 | 0.322 | 20.888 | 3.41 | 0.27 | — | 0.00017 | 0.49" dual (PA 26.6 deg, 3 bands) |
| `2CXO J032211.3-371748` | Dual+Dark | 1060 | 50.546613 | -37.296387 | 0.124 | 22.747 | 3.368 | 1.0 | -0.13 | 0.00024 | 1.06" dual (PA 332.1 deg, F158+F213) |
| `2CXO J032206.6-371908` | Dark | 1060 | 50.527754 | -37.319125 | 0.511 | 22.131 | 3.417 | 1.0 | 0.75 | 0.00023 | CatWISE W1-W2=+0.75, HR=+1.00 |
| `2CXO J032215.0-371412` | Dark | 1060 | 50.562859 | -37.236608 | 0.378 | 21.528 | 3.086 | 1.0 | -0.26 | 0.00013 | Compact red host, HR=+1.00 |
| `2CXO J032212.6-371211` | Dark | 1060 | 50.552884 | -37.203272 | 0.076 | 23.256 | 3.182 | 1.0 | — | 0.00024 | 76 mas Chandra lock, HR=+1.00 |
| `2CXO J032159.1-371456` | Dark | 1060 | 50.495996 | -37.248976 | 0.882 | 22.259 | 3.58 | 1.0 | — | 0.00069 | Reddest F062-F213=3.58, HR=+1.00 |
| `2CXO J032933.4-522923` | Dark | 1061 | 52.389538 | -52.489714 | 0.665 | 20.326 | 2.596 | 0.54 | 0.67 | 0.0002 | CatWISE W1-W2=+0.67, 5 Roman bands |
| `5XMM J033111.2-522216` | Dark | 1061 | 52.797121 | -52.371115 | 0.902 | 21.277 | 2.758 | 0.44 | 0.79 | 0.00108 | Disturbed F062 merger, W1-W2=+0.79 |
| `5XMM J033020.5-523130` | Dark | 1061 | 52.585596 | -52.525085 | 0.101 | 20.058 | 2.688 | 0.22 | 0.32 | 0.00032 | 101 mas XMM lock, 5 Roman bands |

## Blind Positive Controls (COSMOS Program 1049)

| X-Ray Source | Control Type | RA (deg) | Dec (deg) | Sep (") | F158 (AB) | F062-F158 | HR | Literature Match |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `2CXO J100043.1+020637` | Ch1 Dual Control | 150.179702 | 2.110392 | 0.492 | 19.38 | 0.675 | 0.42 | CID-42 (Sy1, z=0.360); recovered at sep=0.507", PA=220.6 deg |
| `2CXO J100100.5+023133` | Ch2 Dark Control | 150.252185 | 2.526031 | 0.253 | 22.039 | 3.154 | 0.97 | ACS-GC 20145641 (rG, z=0.999); F062 undetected, HR=+0.97 |
| `2CXO J100047.0+020709` | Ch2 Dark Control | 150.196 | 2.11925 | 0.155 | 22.392 | 2.847 | 0.81 | ACS-GC 20063999 (AGN, z=2.164); F062 undetected, W1-W2=+1.80 |
| `2CXO J100107.5+022456` | Ch2 Dark Control | 150.281249 | 2.415826 | 0.304 | 23.154 | 2.416 | 1.0 | COSMOS2015 736288 (AGN, z=2.322); F062 undetected, HR=+1.00 |

## Controls, Anti-Artifact Vetting & Caveats
- **4x Displaced-Sky Null Calibration**: Across `7,069.2 arcsec^2` of displaced sky (`442` apertures offset by `+-30"` in RA/Dec on the exact same skycells), chance-alignment probabilities for all nine novel discoveries are `P_chance = 0.0001–0.0011` (`< 0.02` pre-registered threshold).
- **Foreground Contaminant Rejection**: External cross-validation immediately rejected one initial `0.38"` dual-peak candidate (`5XMM J170218.1+341024`, Program `1009`) as a foreground Tycho binary star (`TYC 2598-428-1`, `W1 = 10.14`, `W1 - W2 = -0.02`).
- **Persistence / Latent Check**: `latent_check_agy.py` returned zero `FAIL_LATENT` flags across all candidates; all Program `1060` discoveries are `PASS_CLEAN` (`PASS_FIRST_AFTER_GAP`), and every candidate is confirmed across multiple Roman bands (`F062`, `F158`, `F213`) and independent X-ray (and for four sources, CatWISE) detections.
- **Follow-up Needed**: Near-infrared spectroscopy (JWST/NIRSpec, VLT/KMOS, or Magellan/FIRE) is needed to measure exact redshifts, confirm Compton-thick column densities (`N_H > 10^24 cm^-2`), and test whether both nuclei in `5XMM J032212.4-370847` and `2CXO J032211.3-371748` host active black holes.
