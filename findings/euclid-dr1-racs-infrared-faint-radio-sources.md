---
id: euclid-dr1-racs-infrared-faint-radio-sources
name: 227 compact radio sources undetected in Euclid DR1 VIS and H (infrared-faint radio source candidates)
batch_count: 227
short_description: 227 bright radio sources whose host galaxy is undetected or barely visible in Euclid's deep images
claim: 227 compact, isolated RACS-mid sources (peak 5 to 66 mJy/beam, compact again in RACS-high) have forced S/N < 3 in both Euclid DR1 VIS and H at the corrected radio position, where the local 5 sigma limits are at least 23.0 and 22.3 AB. 108 show no peak above 5 times the local scatter within 1.5 arcsec and 119 a faint one; the Euclid catalogue holds a source within 1.5 arcsec for 98 of the 227 (47 at control positions), at median H = 24.1. A known class (infrared-faint radio sources), offered as a checked target list.
claim_type: archival candidate
kind: infrared-faint radio source candidates
uat:
- Radio sources
- Radio galaxies
- High-redshift galaxies
moving: false
discoverer: Romain Simon (@romainsimon), independent researcher, with Claude (Anthropic)
discovered_date: '2026-11-19'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 30
  survey: legacy
  blink_surveys: []
  scale_label: 30 arcsec, centred on the brightest blind 'empty' source, RACS-MID1 J030746.3-371558
coords:
  ra_deg: 46.943211
  dec_deg: -37.266218
  epoch_mjd: null
identifiers:
- RACS-MID1 J030746.3-371558
- GLEAM J030746-371551
- NVSS J030746-371558
- SUMSS J030746-371557
- TGSSADR J030746.3-371559
summary_rows:
- label: sources
  value: 227 (108 empty, 119 faint host)
  dim: 12 lie in the development region and are not blind
- label: radio
  value: peak 5 to 66 mJy/beam at 1367.5 MHz
  dim: median index -1.18 between RACS-low and RACS-mid (indicative)
- label: Euclid depth
  value: VIS >= 23.0, H >= 22.3 (5 sigma)
  dim: 1.5 arcsec aperture at the corrected radio position
- label: null control
  value: 'catalogued source < 1.5": 16/108 empty vs 29/108 control'
  dim: control = same position 60 arcsec north; added 2026-12-20, after the selection
- label: faint hosts
  value: 82/119 vs 18/119 control
  dim: catalogued neighbour median H = 24.1, brightest 22.7
viewer_data:
  export_pill: RACS-mid x Euclid DR1 · 227 compact radio sources with no Euclid counterpart
  plot:
    mode: scatter
    x_label: Spectral index, RACS-low (943.5 MHz) to RACS-mid (1367.5 MHz)
    y_label: RACS-mid peak flux (mJy/beam)
    y_log: true
    series:
    - label: empty (108)
      style: points
      points:
      - - -1.37
        - 65.8
      - - -1.5
        - 57.7
      - - -1.24
        - 42.6
      - - -0.57
        - 36.9
      - - -1.15
        - 27.4
      - - -1.04
        - 25.7
      - - -1.0
        - 25.3
      - - -0.97
        - 24.7
      - - -1.32
        - 22.3
      - - -1.23
        - 21.9
      - - 0.02
        - 19.4
      - - -1.58
        - 18.9
      - - -1.36
        - 17.2
      - - -0.82
        - 17.1
      - - -1.37
        - 16.9
      - - -0.05
        - 15.5
      - - -1.47
        - 15.5
      - - -1.17
        - 15.4
      - - -0.81
        - 15.4
      - - -0.68
        - 14.9
      - - -1.34
        - 14.7
      - - -1.4
        - 14.1
      - - -1.11
        - 14.1
      - - -1.41
        - 13.7
      - - -1.36
        - 13.6
      - - -1.8
        - 13.2
      - - -2.28
        - 13.2
      - - 1.69
        - 13.1
      - - -1.55
        - 12.1
      - - -1.24
        - 12.0
      - - -1.41
        - 11.9
      - - 1.41
        - 11.9
      - - -1.41
        - 11.7
      - - -1.3
        - 11.7
      - - -1.48
        - 10.9
      - - -1.66
        - 10.4
      - - -1.35
        - 10.3
      - - -1.4
        - 10.2
      - - -1.24
        - 10.1
      - - -0.84
        - 10.1
      - - -1.29
        - 10.0
      - - -1.59
        - 10.0
      - - -1.84
        - 10.0
      - - -2.13
        - 10.0
      - - -1.38
        - 9.3
      - - -0.6
        - 9.3
      - - -1.59
        - 9.2
      - - -1.1
        - 9.1
      - - -1.53
        - 8.7
      - - -0.89
        - 8.5
      - - -0.73
        - 8.2
      - - -0.55
        - 8.2
      - - -1.25
        - 8.0
      - - -1.33
        - 7.9
      - - -1.8
        - 7.9
      - - 1.23
        - 7.7
      - - -1.27
        - 7.7
      - - -1.39
        - 7.6
      - - -1.46
        - 7.6
      - - -1.76
        - 7.5
      - - -1.22
        - 7.3
      - - -0.19
        - 7.2
      - - -1.96
        - 7.2
      - - -1.61
        - 7.1
      - - -1.65
        - 6.8
      - - -1.82
        - 6.8
      - - -1.12
        - 6.7
      - - -1.14
        - 6.7
      - - -1.1
        - 6.7
      - - -1.57
        - 6.7
      - - -1.22
        - 6.7
      - - -1.65
        - 6.6
      - - -1.37
        - 6.6
      - - -1.08
        - 6.4
      - - -1.23
        - 6.3
      - - -1.28
        - 6.2
      - - 0.37
        - 6.2
      - - -1.08
        - 6.2
      - - -0.89
        - 6.1
      - - -1.47
        - 6.0
      - - -1.13
        - 6.0
      - - -1.23
        - 5.9
      - - -1.39
        - 5.8
      - - -0.77
        - 5.8
      - - -1.39
        - 5.7
      - - 1.37
        - 5.7
      - - -1.17
        - 5.6
      - - -0.92
        - 5.5
      - - -1.78
        - 5.5
      - - -1.52
        - 5.5
      - - -1.96
        - 5.4
      - - -1.14
        - 5.4
      - - -2.06
        - 5.3
      - - -0.96
        - 5.3
      - - -0.98
        - 5.3
      - - -1.37
        - 5.3
      - - -0.9
        - 5.3
      - - -2.03
        - 5.2
      - - -0.29
        - 5.2
      - - -0.31
        - 5.1
      - - -2.15
        - 5.1
      - - -1.29
        - 5.1
      - - -1.42
        - 5.1
      - - -1.6
        - 5.1
      - - -0.99
        - 5.1
      - - -1.26
        - 5.0
      - - -1.75
        - 5.0
      - - -1.08
        - 5.0
    - label: faint host (119)
      style: points
      points:
      - - -1.48
        - 58.3
      - - -1.57
        - 48.2
      - - -1.05
        - 41.9
      - - -0.78
        - 31.5
      - - -1.31
        - 30.2
      - - -1.38
        - 28.8
      - - -0.95
        - 28.6
      - - -1.06
        - 24.6
      - - -1.1
        - 24.4
      - - -1.46
        - 22.4
      - - -1.48
        - 22.1
      - - -0.67
        - 21.2
      - - 0.22
        - 19.4
      - - -0.35
        - 19.3
      - - -1.84
        - 17.1
      - - -1.4
        - 17.0
      - - -1.58
        - 17.0
      - - -1.34
        - 16.9
      - - -1.61
        - 16.9
      - - -0.22
        - 16.8
      - - -0.09
        - 16.8
      - - -1.22
        - 16.0
      - - -1.02
        - 15.9
      - - 0.39
        - 15.9
      - - -1.06
        - 15.8
      - - -1.15
        - 15.7
      - - 0.93
        - 15.4
      - - 0.28
        - 15.3
      - - 0.91
        - 14.9
      - - -0.99
        - 14.1
      - - -1.08
        - 14.0
      - - -1.08
        - 13.8
      - - -1.04
        - 13.6
      - - -0.08
        - 13.1
      - - -0.67
        - 13.1
      - - -0.53
        - 13.0
      - - 1.07
        - 12.4
      - - -1.45
        - 12.3
      - - 0.4
        - 12.3
      - - -1.08
        - 11.9
      - - -1.12
        - 11.7
      - - -1.92
        - 11.6
      - - -1.71
        - 11.6
      - - -0.99
        - 11.3
      - - -1.26
        - 11.2
      - - -1.18
        - 11.2
      - - -1.05
        - 10.7
      - - -1.07
        - 10.3
      - - -1.53
        - 10.2
      - - -0.06
        - 10.2
      - - -1.34
        - 9.9
      - - -1.13
        - 9.7
      - - -1.92
        - 9.6
      - - -1.17
        - 9.5
      - - -1.56
        - 9.3
      - - -1.56
        - 9.1
      - - 0.4
        - 9.0
      - - -1.15
        - 8.7
      - - -1.69
        - 8.7
      - - -0.94
        - 8.6
      - - -1.78
        - 8.6
      - - -1.08
        - 8.5
      - - -1.03
        - 8.5
      - - -1.44
        - 8.5
      - - -1.15
        - 8.2
      - - 0.99
        - 8.1
      - - 0.92
        - 8.0
      - - 1.88
        - 7.8
      - - -0.4
        - 7.8
      - - -1.29
        - 7.7
      - - -1.69
        - 7.7
      - - -1.17
        - 7.5
      - - -0.84
        - 7.4
      - - -0.93
        - 7.2
      - - -0.68
        - 7.1
      - - -0.97
        - 7.1
      - - -1.07
        - 6.9
      - - 0.09
        - 6.8
      - - -0.81
        - 6.8
      - - 0.23
        - 6.8
      - - -1.47
        - 6.8
      - - -1.0
        - 6.7
      - - -0.24
        - 6.7
      - - -1.49
        - 6.5
      - - -0.99
        - 6.5
      - - -1.51
        - 6.5
      - - -1.51
        - 6.5
      - - -1.0
        - 6.3
      - - -1.58
        - 6.3
      - - -1.66
        - 6.1
      - - -1.7
        - 6.1
      - - -1.6
        - 6.1
      - - -0.09
        - 6.1
      - - -1.63
        - 6.1
      - - -1.17
        - 5.9
      - - -1.59
        - 5.7
      - - -1.57
        - 5.7
      - - -0.93
        - 5.6
      - - -1.19
        - 5.6
      - - -0.78
        - 5.6
      - - -1.47
        - 5.5
      - - -1.62
        - 5.5
      - - -1.25
        - 5.4
      - - -1.37
        - 5.3
      - - -1.38
        - 5.3
      - - -0.11
        - 5.3
      - - -0.71
        - 5.3
      - - -1.05
        - 5.3
      - - -1.28
        - 5.2
      - - -1.9
        - 5.2
      - - -1.12
        - 5.2
      - - -0.84
        - 5.2
      - - -1.19
        - 5.2
      - - -1.15
        - 5.1
      - - -1.11
        - 5.1
      - - -0.76
        - 5.1
      - - -0.92
        - 5.0
      - - -1.53
        - 5.0
      - - -1.04
        - 5.0
reproduce:
  command: python3 findings/code/euclid-dr1-racs-infrared-faint-radio-sources/ctrl_r.py findings/code/euclid-dr1-racs-infrared-faint-radio-sources/catalog.csv r_cones.jsonl
  files:
  - path: findings/code/euclid-dr1-racs-infrared-faint-radio-sources/catalog.csv
    label: '227 sources: radio, Euclid limits and forced S/N, class, control counts'
  - path: findings/code/euclid-dr1-racs-infrared-faint-radio-sources/ctrl_r.py
    label: 'Null control: Euclid catalogue sources around each source and 60 arcsec north'
  - path: findings/code/euclid-dr1-racs-infrared-faint-radio-sources/r_cones.jsonl
    label: Raw answers of the null control (454 cones, 0 errors)
  - path: findings/code/euclid-dr1-racs-infrared-faint-radio-sources/build.py
    label: Builds the catalogue and the plot
  repo: https://github.com/romainsimon/euclid-oddities/tree/v1.2
  data_inputs: 'RACS-mid and RACS-high (CASDA TAP), RACS-low, Euclid DR1 MER catalogue and VIS / NIR_H mosaics (ESA TAP and SAS cutouts). Rules: track-r-radio-dark/PREREG_R.md, frozen before the main run; Zenodo DOI 10.5281/zenodo.24304792'
credit:
  observed_by: CSIRO ASKAP (RACS-low, -mid, -high), ESA Euclid (DR1)
  measured_by: 'Romain Simon with Claude Fable 5.2 and Claude Opus 5.5 (Anthropic) in Claude Code: measurements by pre-registered scripts; Claude Fable 5.2 checked the image sheets for data faults only and removed 2 of 229'
  found_by: Romain Simon (@romainsimon), independent researcher, with Claude (Anthropic)
data:
  survey: RACS, Euclid DR1 wide survey
  release: RACS-mid DR1 (AS110.racs_mid_sources_v01); Euclid DR1
  usage_rules: 'Catalogue values only; no Euclid pixels are attached. Euclid DR1: CC BY-NC 3.0 IGO, Data from ESA Euclid/Euclid Consortium/NASA/DR1-2026, DOI 10.57780/esa-d079c51. Gaia DR3/DR4, Legacy Surveys DR10, VISTA VHS DR5, RACS, GLEAM, VLASS and SIMBAD are public archival datasets.'
known_check:
  date: '2026-12-20'
  sources:
  - De Breuck et al. 2000, 2004; Broderick et al. 2007; Collier et al. 2014 (VizieR, 30 arcsec, 2026-11-20)
  - Bryant et al. 2009; Broderick et al. 2022, 2024 (names, 2026-11-20)
  - SIMBAD 15 arcsec, NED, ATNF pulsars 30 arcsec, VLASS Quick Look (2026-11-20)
  - skydex.org findings and attached catalogues, 20 arcsec (2026-12-20)
  result: None in the published samples of distant radio galaxy candidates or infrared-faint radio sources checked; 185 of 227 have no SIMBAD object, the others only survey detections; no known pulsar; none on Skydex.
reported_to: not yet; first published 2026-11-19 in Euclid Oddities (Zenodo DOI 10.5281/zenodo.24304792)
---

## Plain-language summary
Some bright radio sources have no visible galaxy behind them, even in deep images; most of those with a measured redshift are distant galaxies with active black holes. We list 227 radio sources with no galaxy detected at their position in Euclid's deep optical and infrared images, although a very faint one is catalogued for many of them.

## Introduction
Infrared-faint radio sources are a known class, mostly radio-loud galaxies at z = 2 to 4. Euclid DR1 adds deep VIS and H imaging over a wide southern area, so the radio-only selection can be tested against much fainter hosts.

## Methods
From RACS-mid, we kept compact, isolated sources with peak >= 5 mJy/beam and S/N >= 20, corrected their positions field by field against bright Euclid matches (99 % within 1.36 arcsec), and measured forced 1.5 arcsec aperture photometry on the Euclid VIS and H mosaics; the rules were frozen before the main run. Controls: at 129 empty control positions the forced S/N has median -0.4, and none exceeds 3 in VIS (one does in H). Claude checked the image sheets for data faults and removed 2 sources. Added on 2026-12-20, after the selection: Euclid catalogue sources around each selected source and 60 arcsec north (454 cones, no failed query; the query path recovers a catalogued source at 0.0 arcsec).

## Results
Of 5,791 positions deep enough, 245 have S/N < 3 in both bands, 229 are also compact in RACS-high, and 227 survive an image check for data faults. The 108 "empty" ones have a catalogued source within 1.5 arcsec less often than control positions (16 against 29), while 82 of the 119 "faint host" ones have one against 18 for controls, at median H = 24.1. So most "faint host" sources have a real host below our aperture limit, and some "empty" ones too; hosts offset by 1.5 to 4 arcsec are not excluded.

## Discussion
No known infrared-faint radio source was recovered blind: none of the published samples we checked has a member in this selection, and we did not test whether any lay in the parent sample. GLEAM shows that most spectra steepen above 1 GHz rather than being ultra-steep at low frequency, 12 sources lie in the development region, and a compact steep source with no counterpart can also be a pulsar. Redshifts, from deep K-band imaging or millimetre spectroscopy, are the decisive next step.
