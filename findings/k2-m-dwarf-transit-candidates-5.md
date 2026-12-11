---
id: k2-m-dwarf-transit-candidates-5
name: 5 K2 Transit Candidates Around 4 M Dwarfs, Led by EPIC 248731669 (2.62 d and 21.95 d)
batch_count: 5
short_description: 5 small-planet transit candidates (1.3-2.0 Earth radii) around 4 K2 M dwarfs, all from one campaign each
claim: 5 candidate transiting planets (1.3 to 2.0 Earth radii, periods 2.6 to 22 d) on 4 M dwarfs observed by K2 (EPIC 248731669 b and c, 247455141, 247335183, 248780202), found in an archival blind search of K2 dwarfs, each seen in two photometric reductions, each with odd/even, secondary-eclipse, density, Gaia-neighbour and pixel checks run, none carrying a planet or candidate designation in the NASA K2 planet table, the TOI/CTOI lists or SIMBAD as of 2026-12-11. All five are single-campaign signals with no independent confirmation; planet probabilities of 70-85% are judgment calls, not computed false-positive probabilities.
claim_type: new discovery
status: candidate
kind: exoplanet-candidates
moving: false
discoverer: Alhwyn Geonzon (@Alhwyn) with Grok Bot
github:
- Alhwyn
discovered_date: '2026-12-11'
viewer: data-plot
images:
  survey: auto
  fov_arcsec: 60
coords:
  ra_deg: 157.839774
  dec_deg: 9.054213
  epoch_mjd: 57909.0
identifiers:
- EPIC 248731669
- Gaia DR3 3864009800778459264
- EPIC 247455141
- Gaia DR3 144850112816196992
- EPIC 247335183
- Gaia DR3 3412604614801424512
- EPIC 248780202
- Gaia DR3 3882150333887721856
summary_rows:
- label: candidates
  value: 5 signals, 4 stars
  dim: all on M dwarfs, single K2 campaign each
- label: EPIC 248731669 b
  value: P 2.6242 d, 1.9 Earth radii
  dim: about 85% (judgment); depth 1.2 ppt; star R 0.53 Rsun, 262 pc
- label: EPIC 248731669 c
  value: P 21.95 d, 2.0 Earth radii
  dim: about 70% (judgment); 4 events; pixel test inconclusive
- label: EPIC 247455141
  value: P 3.0749 d, 1.3 Earth radii
  dim: about 80% (judgment); 25 events; 147 pc
- label: EPIC 247335183
  value: P 8.3934 d, 1.4 Earth radii
  dim: about 78% (judgment); 9 events; 117 pc
- label: EPIC 248780202
  value: P 3.0483 d, 1.5 Earth radii
  dim: about 70% (judgment); 26 events; 157 pc
- label: known objects
  value: 0 of 5 known
  dim: K2 planet table, TOI/CTOI, SIMBAD, VSX checked
- label: confirmation
  value: none yet
  dim: TESS stacks uninformative; ground transit photometry would test it
viewer_data:
  export_pill: 5 K2 small-planet candidates around 4 M dwarfs
  plot:
    mode: phase
    x_label: Hours from mid-transit
    y_label: Flux change (ppm)
    y_ref: 0
    series:
    - label: EPIC 248731669 b, 2.62 d
      color: '#d97706'
      style: points
      points:
      - - -6.9
        - 70.0
        - 90.0
      - - -6.3
        - 109.0
        - 97.0
      - - -5.7
        - -13.0
        - 104.0
      - - -5.1
        - 40.0
        - 113.0
      - - -4.5
        - -61.0
        - 92.0
      - - -3.9
        - 160.0
        - 77.0
      - - -3.3
        - 1271.0
        - 1124.0
      - - -2.7
        - 213.0
        - 221.0
      - - -2.1
        - 42.0
        - 88.0
      - - -1.5
        - 55.0
        - 102.0
      - - -0.9
        - -367.0
        - 106.0
      - - -0.3
        - -1077.0
        - 95.0
      - - 0.3
        - -976.0
        - 93.0
      - - 0.9
        - 84.0
        - 99.0
      - - 1.5
        - 330.0
        - 78.0
      - - 2.1
        - 55.0
        - 102.0
      - - 2.7
        - 211.0
        - 107.0
      - - 3.3
        - 390.0
        - 337.0
      - - 3.9
        - 54.0
        - 76.0
      - - 4.5
        - -6.0
        - 74.0
      - - 5.1
        - 509.0
        - 258.0
      - - 5.7
        - 37.0
        - 96.0
      - - 6.3
        - -40.0
        - 119.0
      - - 6.9
        - -30.0
        - 87.0
    - label: EPIC 248731669 c, 21.95 d
      color: '#2563eb'
      style: points
      points:
      - - -6.3
        - -107.0
        - 112.0
      - - -5.7
        - 37.0
        - 202.0
      - - -5.1
        - 249.0
        - 161.0
      - - -3.3
        - 73.0
        - 165.0
      - - -2.7
        - 827.0
        - 355.0
      - - -2.1
        - 352.0
        - 224.0
      - - -1.5
        - 228.0
        - 325.0
      - - -0.9
        - -1154.0
        - 104.0
      - - -0.3
        - -1156.0
        - 343.0
      - - 0.3
        - -1071.0
        - 212.0
      - - 0.9
        - -1060.0
        - 79.0
      - - 1.5
        - -417.0
        - 190.0
      - - 2.1
        - 43.0
        - 187.0
      - - 2.7
        - 667.0
        - 259.0
      - - 4.5
        - 478.0
        - 178.0
      - - 5.7
        - 201.0
        - 200.0
      - - 6.3
        - -125.0
        - 88.0
      - - 6.9
        - 315.0
        - 245.0
    - label: EPIC 247455141, 3.07 d
      color: '#16a34a'
      style: points
      points:
      - - -6.9
        - -160.0
        - 95.0
      - - -6.3
        - 7.0
        - 92.0
      - - -5.7
        - -54.0
        - 87.0
      - - -5.1
        - 192.0
        - 107.0
      - - -4.5
        - 43.0
        - 93.0
      - - -3.9
        - -28.0
        - 101.0
      - - -3.3
        - 8.0
        - 116.0
      - - -2.7
        - 168.0
        - 91.0
      - - -2.1
        - 625.0
        - 648.0
      - - -1.5
        - 395.0
        - 245.0
      - - -0.9
        - -125.0
        - 98.0
      - - -0.3
        - -824.0
        - 114.0
      - - 0.3
        - -887.0
        - 114.0
      - - 0.9
        - 393.0
        - 426.0
      - - 1.5
        - -157.0
        - 100.0
      - - 2.1
        - 199.0
        - 86.0
      - - 2.7
        - 96.0
        - 79.0
      - - 3.3
        - 107.0
        - 88.0
      - - 3.9
        - 248.0
        - 100.0
      - - 4.5
        - 191.0
        - 111.0
      - - 5.1
        - 113.0
        - 76.0
      - - 5.7
        - 641.0
        - 523.0
      - - 6.3
        - -11.0
        - 78.0
      - - 6.9
        - -88.0
        - 83.0
    - label: EPIC 247335183, 8.40 d
      color: '#9333ea'
      style: points
      points:
      - - -6.9
        - 29.0
        - 42.0
      - - -6.3
        - 118.0
        - 67.0
      - - -5.7
        - -88.0
        - 60.0
      - - -5.1
        - 44.0
        - 53.0
      - - -4.5
        - -41.0
        - 41.0
      - - -3.9
        - -10.0
        - 52.0
      - - -3.3
        - 42.0
        - 60.0
      - - -2.7
        - -30.0
        - 60.0
      - - -2.1
        - 73.0
        - 95.0
      - - -1.5
        - 39.0
        - 58.0
      - - -0.9
        - -198.0
        - 77.0
      - - -0.3
        - -559.0
        - 51.0
      - - 0.3
        - -549.0
        - 145.0
      - - 0.9
        - -140.0
        - 94.0
      - - 1.5
        - 65.0
        - 80.0
      - - 2.1
        - 0.0
        - 76.0
      - - 2.7
        - 90.0
        - 49.0
      - - 3.3
        - 65.0
        - 48.0
      - - 3.9
        - 63.0
        - 42.0
      - - 4.5
        - 14.0
        - 56.0
      - - 5.1
        - 95.0
        - 58.0
      - - 5.7
        - 73.0
        - 45.0
      - - 6.3
        - -6.0
        - 31.0
      - - 6.9
        - -38.0
        - 49.0
    - label: EPIC 248780202, 3.05 d
      color: '#dc2626'
      style: points
      points:
      - - -6.9
        - 137.0
        - 181.0
      - - -6.3
        - 66.0
        - 81.0
      - - -5.7
        - -49.0
        - 77.0
      - - -5.1
        - -6.0
        - 78.0
      - - -4.5
        - 125.0
        - 69.0
      - - -3.9
        - 13.0
        - 54.0
      - - -3.3
        - 216.0
        - 104.0
      - - -2.7
        - 1.0
        - 65.0
      - - -2.1
        - 137.0
        - 68.0
      - - -1.5
        - -87.0
        - 71.0
      - - -0.9
        - -53.0
        - 75.0
      - - -0.3
        - -880.0
        - 124.0
      - - 0.3
        - -736.0
        - 166.0
      - - 0.9
        - 204.0
        - 127.0
      - - 1.5
        - -23.0
        - 90.0
      - - 2.1
        - -128.0
        - 98.0
      - - 2.7
        - 95.0
        - 82.0
      - - 3.3
        - 128.0
        - 77.0
      - - 3.9
        - 104.0
        - 74.0
      - - 4.5
        - -9.0
        - 62.0
      - - 5.1
        - -82.0
        - 88.0
      - - 5.7
        - 38.0
        - 74.0
      - - 6.3
        - -127.0
        - 84.0
      - - 6.9
        - 17.0
        - 93.0
reproduce:
  command: python3 findings/code/k2-m-dwarf-transit-candidates-5/pipeline/fold_data.py
  files:
  - path: findings/code/k2-m-dwarf-transit-candidates-5/README.md
    label: How the pieces fit, inputs, what is not committed
  - path: findings/code/k2-m-dwarf-transit-candidates-5/catalog.csv
    label: 'The 5 signals: star, ephemeris, depth, events, S/N, radius, judgment probability'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/summary.json
    label: Aggregate numbers quoted in this entry
  - path: findings/code/k2-m-dwarf-transit-candidates-5/fold_data.json
    label: Binned phase folds plotted on this page (hours, ppm, error)
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248b_phot.json
    label: 'EPIC 248731669 b, 2.62 d: per-event depths, odd/even, secondary, roll-phase controls'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248b_fit_gaia.json
    label: 'EPIC 248731669 b, 2.62 d: batman+emcee fit with Gaia-density prior'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248b_fit_free.json
    label: 'EPIC 248731669 b, 2.62 d: batman+emcee fit with free stellar density'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248b_tpf.json
    label: 'EPIC 248731669 b, 2.62 d: target-pixel pixel test'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248b_tess.json
    label: 'EPIC 248731669 b, 2.62 d: TESS stack at the K2 ephemeris'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248d_phot.json
    label: 'EPIC 248731669 c, 21.95 d: per-event depths, odd/even, secondary, roll-phase controls'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248d_fit_gaia.json
    label: 'EPIC 248731669 c, 21.95 d: batman+emcee fit with Gaia-density prior'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248d_fit_free.json
    label: 'EPIC 248731669 c, 21.95 d: batman+emcee fit with free stellar density'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248d_tpf.json
    label: 'EPIC 248731669 c, 21.95 d: target-pixel pixel test'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e247_phot.json
    label: 'EPIC 247455141: per-event depths, odd/even, secondary, roll-phase controls'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e247_fit_gaia.json
    label: 'EPIC 247455141: batman+emcee fit with Gaia-density prior'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e247_fit_free.json
    label: 'EPIC 247455141: batman+emcee fit with free stellar density'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e247_tpf.json
    label: 'EPIC 247455141: target-pixel pixel test'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e247_tess.json
    label: 'EPIC 247455141: TESS stack at the K2 ephemeris'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e335_phot.json
    label: 'EPIC 247335183: per-event depths, odd/even, secondary, roll-phase controls'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e335_fit_gaia.json
    label: 'EPIC 247335183: batman+emcee fit with Gaia-density prior'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e335_fit_free.json
    label: 'EPIC 247335183: batman+emcee fit with free stellar density'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e335_tpf.json
    label: 'EPIC 247335183: target-pixel pixel test'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e335_tess.json
    label: 'EPIC 247335183: TESS stack at the K2 ephemeris'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248_phot.json
    label: 'EPIC 248780202: per-event depths, odd/even, secondary, roll-phase controls'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248_fit_gaia.json
    label: 'EPIC 248780202: batman+emcee fit with Gaia-density prior'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248_fit_free.json
    label: 'EPIC 248780202: batman+emcee fit with free stellar density'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248_tpf.json
    label: 'EPIC 248780202: target-pixel pixel test'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/results/e248_tess.json
    label: 'EPIC 248780202: TESS stack at the K2 ephemeris'
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/03_batch.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/05_inject.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/07_vet.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/07b_folded.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/08_select.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/10_triage.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/11_density.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e247_fit.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e247_phot.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e247_tess.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e247_tpf.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248_fit.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248_k2sff.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248_phot.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248_tess.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248_tpf.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248b_fit.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248b_k2sff.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248b_phot.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248b_tess.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248b_tpf.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248d_fit.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248d_phot.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e248d_tpf.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e335_fit.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e335_k2sff.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e335_phot.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e335_tess.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/e335_tpf.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/fold_data.py
    label: Pipeline / stress-suite script
  - path: findings/code/k2-m-dwarf-transit-candidates-5/pipeline/k2lib.py
    label: Pipeline / stress-suite script
  repo: null
  data_inputs: 'Public K2 data from MAST: EVEREST v2 light curves (C19: K2SFF), K2SFF light curves, target pixel files (C13, C14), Kepler/K2 EPIC catalogue; Gaia DR3; TESS FFI cutouts (TESScut) for sectors 43-46, 70-72. Scripts read from a local working directory (/workspace layout) and need the search helpers k2lib.py (included) and exolib (Exoplanet search helpers, not committed). Large intermediates (chains, TPF cutouts, TESS light curves) are not committed.'
credit:
  observed_by: NASA K2 mission (Kepler spacecraft, campaigns 13 and 14); EVEREST light curves by Luger et al.; K2SFF light curves by Vanderburg and Johnson; public data from MAST/STScI; Gaia DR3 (ESA); TESS (NASA)
  measured_by: Blind search, vetting, pixel, density and fit analysis by Alhwyn Geonzon with Grok Bot using the public light curves
  found_by: Alhwyn Geonzon (@Alhwyn)
data:
  survey: K2 (Kepler spacecraft) campaigns 13 (EPIC 247455141, 247335183) and 14 (EPIC 248731669, 248780202); EVEREST v2 and K2SFF light curves; target pixel files
  release: MAST high-level science products, public
  usage_rules: Public, non-embargoed archival data. Only derived binned light curves and measurements are republished.
known_check:
  date: '2026-12-11'
  sources:
  - 'NASA Exoplanet Archive K2 planets and candidates table (4,086 rows, pulled 2026-12-10, local cone search 2026-12-11; positive control K2-18 recovered at 3 arcsec): nearest row 3,701 arcsec (248731669), 2,766 arcsec (247455141), 1,844 arcsec (247335183), 4,342 arcsec (248780202), all different stars'
  - 'NASA Exoplanet Archive confirmed planets (live TAP via scripts/check_finding.py, 2026-12-11, 60 arcsec; control K2-18 recovered): 0 within 60 arcsec of any of the four hosts'
  - 'ExoFOP TOI and CTOI lists downloaded 2026-12-11 12:25 PT: nearest TOI is 3,520 to 8,941 arcsec and nearest CTOI 4,907 to 15,091 arcsec from the four hosts'
  - 'SIMBAD TAP, 30 arcsec, 2026-12-11: 248731669 is UCAC4 496-056267 (star), 247335183 is LP 416-477 (high proper motion star), 247455141 and 248780202 have no SIMBAD object. No planet, variable or eclipsing-binary type at any host'
  - 'AAVSO VSX and ASAS-SN II: no entry for 247455141 (checked by hand during vetting on 2026-12-11); the VSX lookup was unavailable on 2026-12-11 for the other three, so they were not re-checked there'
  - 'Gaia DR3 neighbours and RUWE for each host (2026-12-10 and 12-11): no neighbour within 36 arcsec (248731669), 18.9 arcsec (247455141, G 17.5), 11.6 arcsec (247335183, G 20.8), 38 arcsec (248780202, G 19.7), RUWE 0.88-1.09'
  - 'Literature (OpenAlex search by EPIC name via scripts/check_finding.py, 2026-12-11, flagship star only): one paper, Gore et al. 2024 (ApJS 271, 48; arXiv:2402.13223). It lists EPIC 248731669 as a control star with an IRTF/SpeX spectrum and no planet or candidate flag, and gives Teff 3700 +- 72 K, R 0.534 +- 0.016 Rsun, M 0.532 +- 0.021 Msun, [Fe/H] -0.03 +- 0.10, matching the 0.53 Rsun used here. The other three EPIC names were searched by hand on 2026-12-10 and 12-11 (SIMBAD, VSX, ASAS-SN II, VizieR) with no hits'
  - 'VizieR K2 candidate catalogues (Kruse+2019, Zink+2021, Mayo+2018, Petigura+2018, Dressing+2017, Vanderburg+2016) cone searches, 2026-12-10: empty, but the K2-18 control also returned empty, so this is weak evidence'
  result: 0 of 5 signals match a known planet, candidate, TOI/CTOI or variable star in these sources. The only paper found (Gore et al. 2024) reports no planet candidate on the flagship star. A literature search is not exhaustive, and the VSX caveat above applies.
reported_to: not yet
---

## Evidence

**How the signals were found.** An archival, blind search of K2 dwarf stars (R below 0.75 Rsun, log g above 4.3, 27,463 targets; about 24,400 searched when this was written, and the search continues) in EVEREST v2 light curves (K2SFF for campaign 19). Per star: bad-cadence masking from common-mode events, periodic box least squares at 0.5-20 d (three iterations), a single-event search, a long-period search at 10-40 d, and linking across campaigns. Candidates were triaged at star-count checkpoints with rules fixed and logged in advance (gap proximity, raw-flux depth under 40% of the detrended depth, K2SFF depth under 40%, bump asymmetry, SkyBoT asteroids, centroid and TPF motion, red noise, inconsistent epochs), then inspected by eye, then each survivor got the stress suite below. Typical rejections were fast-rotator spot dips, EVEREST-only artifacts, ramps next to thruster firings, eclipsing binaries at twice the period, and signals that are not periodic after the first epochs.

**Recovery of known planets, run before looking for new ones.** Blind recovery of 77 of the 81 confirmed planets in 59 M-dwarf hosts (K2-18 c is non-transiting and not counted; misses: EPIC 201170410.02, K2-251 b, K2-148 b). Injected transits (480 injections into 80 stars) are recovered for periodic planets at 72% (1-2 Earth radii), 91% (2-3) and 94% (3-4), and for single transits at 74%. The search is therefore only partly complete for 1.3-1.5 Earth-radius planets, and the smaller candidates below sit near its limit.

**Stress suite on each candidate** (scripts in pipeline/, numbers in results/):
- Two reductions, EVEREST and K2SFF, with random-phase and random-period nulls.
- Odd/even depths, secondary eclipse at phase 0.5, a 2P fold, halves and quarters, leave-one-out, per-event depths and chi2.
- Roll-phase controls: depths in windows with the same K2 roll phase as the transits, to test for a thruster-cycle artifact (none of the periods is resonant with the roll period).
- Stellar density: a batman plus emcee fit with free density compared with the Gaia/Mann density, plus the observed duration T14 against the expected one.
- Gaia DR3 neighbours, RUWE and astrometric flags, and a bound on what a background eclipsing binary would need.
- Target-pixel test: per-event pixel dip with pointing decorrelation, random-offset controls, depth versus aperture radius, and a free-position fit.
- A TESS stack at the K2 ephemeris (FFI cutouts).

| signal | events | S/N EVEREST / K2SFF | odd vs even depth (ppm) | secondary at phase 0.5 (ppm) | density: observed T14 vs expected, free-density fit vs Gaia | pixel test | TESS stack |
|---|---|---|---|---|---|---|---|
| 248731669 b, 2.624 d | 29, all positive | 17.8 / 11.3 | 1108 +- 127 / 1118 +- 124 | -33 +- 62 | 1.50 h vs 1.71 h; rho 3.8 (2.2-5.0) vs 3.5 | on target, 4.0 sigma above controls, free-position offset 2.5 arcsec, depth stable 1400-1500 ppm for r 1.2-2.5 px | 3409 +- 1119 ppm, weak support |
| 248731669 c, 21.95 d | 4, all positive in both reductions | 11.1 / 8.6 | 1071 +- 159 / 1363 +- 151 (EVEREST) | -3 +- 124 | 3.12 h vs 3.46 h; rho 3.1 (1.8-4.3) vs 3.5 | inconclusive: a pointing dipole on the core pixels dominates the pixel stack | not useful (ephemeris error exceeds the transit duration) |
| 247455141, 3.075 d | 25, all positive | 13.8 / not run | 1075 +- 166 / 887 +- 152 | -55 +- 77 | 1.37 h vs 1.47 h; rho 6.1 (2.8-9.1) vs 6.4 | on target but not localised: 1.1 sigma above controls | 2-sigma upper limit 4.7 ppt, uninformative |
| 247335183, 8.393 d | 9, all positive | 15.2 / 10.0 | 623 +- 70 / 556 +- 61 | -131 +- 47 (a brightening, not an eclipse) | 2.22 h vs 2.41 h (density tool); rho 6.7 (2.4-10.8) vs 4.0 | on target, 3.3 sigma above controls, depth flat with aperture | 1289 +- 516 ppm (2.5 sigma), weak support |
| 248780202, 3.048 d | 26 (24 positive) | 14.5 / 6.6 | 713 +- 115 / 920 +- 128 | 5 +- 64 | 1.47 h vs 1.51 h; rho 7.1 (2.7-11) vs 5.9 | inconclusive and slightly unfavourable (see Confidence) | 429 +- 337 ppm, uninformative |

Figures (stress-suite panels, in findings/assets/k2-m-dwarf-transit-candidates-5/): EPIC248731669_b_fold.webp, EPIC248731669_c_events.webp, EPIC247455141_stress.webp, EPIC247335183_stress.webp, EPIC248780202_stress.webp. The plot on this page is the binned EVEREST fold of each signal.

## Measured

Each row is in catalog.csv. Periods and mid-transit times (BKJD = BJD - 2454833) are medians and 1-sigma scatter of the batman plus emcee chains with the Gaia-density prior. For 247335183 the box scan gives 8.39525 d and the fit 8.39336 +- 0.00083 d; the fit is used. For 248731669 c the box scan gives 21.950 d and the fit 21.9459 +- 0.0039 d. Depths are the mean in-transit depths of the EVEREST light curve. Stellar radii come from Gaia parallax and Mann et al. relations (the EPIC catalogue radii of 0.25-0.36 Rsun are smaller and were not used). For 248731669 the radius 0.53 Rsun agrees with the independent spectroscopic value of Gore et al. 2024, 0.534 +- 0.016 Rsun (Teff 3700 +- 72 K), from IRTF/SpeX spectra.

| signal | host (Gaia DR3) | distance | camp | Kp | R* (Rsun) | P (d) | T0 (BKJD) | depth (ppm) | T14 (h) | Rp (Earth radii) |
|---|---|---|---|---|---|---|---|---|---|---|
| 248731669 b | 3864009800778459264 | 262 pc | 14 | 15.64 | 0.53 | 2.62415 +- 0.00015 | 3076.0376 +- 0.0026 | 1193 | 1.55 (1.48-1.62) | 1.90 (1.83-1.99) |
| 248731669 c | 3864009800778459264 | 262 pc | 14 | 15.64 | 0.53 | 21.9459 +- 0.0039 | 3077.9737 +- 0.0060 | 1214 | 3.33 (3.13-3.54) | 2.02 (1.91-2.12) |
| 247455141 | 144850112816196992 | 147 pc | 13 | 15.29 | 0.391 | 3.07490 +- 0.00023 | 2989.9556 +- 0.0034 | 973 +- 112 | 1.37 (1.27-1.44) | 1.29 (1.24-1.36) |
| 247335183 | 3412604614801424512 | 117 pc | 13 | 14.46 | 0.50 | 8.39336 +- 0.00083 | 2990.5851 +- 0.0035 | 585 +- 46 | 1.78 (1.64-1.91) | 1.36 (1.28-1.45) |
| 248780202 | 3882150333887721856 | 157 pc | 14 | 15.16 | 0.41 | 3.04829 +- 0.00017 | 3074.9073 +- 0.0025 | 806 +- 86 | 1.27 (1.19-1.36) | 1.45 (1.37-1.54) |

## Inferred

- **Planet radii** assume the host radius above and a planet, so they are only as good as R* and the planet interpretation. Impact parameters are weakly constrained (b about 0.3-0.7); 247335183 prefers a high impact parameter in the Gaia-density mode (b 0.70, 0.56-0.79).
- **Equilibrium temperature and insolation** are given only for 247455141 (about 590 K and 29 S_earth, from a/R* 16.5). The 21.95 d and 2.62 d signals on 248731669 have a period ratio of 8.37, not near a low-order resonance.
- **Planet probabilities** (about 85%, 70%, 80%, 78% and 70%, with ranges in catalog.csv) are my judgment after the checks, not computed false-positive probabilities. Do not read them as statistics.

## Confidence

Judgment, per signal, with the reasons for and against:

- **EPIC 248731669 b (about 85%).** For: 29 of 29 events positive, two independent reductions, density and pixel tests pass, no secondary, clean Gaia field to 36 arcsec, and a second consistent signal on the same star. Against: one K2 campaign, and TESS is not independently significant.
- **EPIC 248731669 c (about 70%).** For: the density agreement is excellent for a duration that was not tuned, both reductions show all 4 events, and it is the same star as b. Against: only 4 events, the pixel test is inconclusive (a pointing dipole dominates), and odd/even is weak (2 events each). A blended or misidentified host would change both b and c.
- **EPIC 247455141 (about 80%).** For: 25 of 25 events positive, odd/even and secondary clean, duration consistent with the Gaia density, the free-density fit agrees, not tied to the roll period, and no neighbour within 18.9 arcsec. Against: one campaign, a 1 ppt dip, and the pixel test cannot localise the source (1.1 sigma above controls, with formal errors understating scatter about 3x), so an unresolved background source cannot be excluded.
- **EPIC 247335183 (about 78%).** For: 9 of 9 events positive, two reductions, the pixel dip is on target (3.3 sigma above controls, flat with aperture), and the Gaia field is clean except a G 20.8 source at 11.6 arcsec that the flat aperture dependence disfavours. Against: a 0.5 ppt dip, one campaign, slightly over-dispersed per-event scatter (chi2 19.4 for 8 dof), a shape that prefers a high impact parameter, and a brightening of 131 +- 47 ppm at phase 0.5 (2.8 sigma) that is unexplained.
- **EPIC 248780202 (about 70%).** For: two reductions, a duration that matches the Gaia density (ratio 0.97), and 26 events. Against: this is the weakest of the five. K2SFF S/N is only 6.6. The first half of the data shows 566 +- 116 ppm and the second half 1097 +- 127 ppm (3.1 sigma), driven by one anomalous epoch (n=11, a 1565 ppm brightening in the fold). The pixel test is inconclusive and slightly unfavourable (a 6.4 +- 2.3 e/s brightening in the aperture where a 6.5 e/s dip was expected, with a pointing dipole in the core pixels). Per-event chi2 is 82.8 for 25 dof.

**Remaining false-positive risks, stated plainly:**
1. Every signal comes from a single K2 campaign with no independent transit observation and no TESS detection (the TESS stacks are uninformative or only weakly supportive, mostly because K2 ephemerides are two to five years old and the stars are faint in TESS).
2. None has pixel-level proof of the source, and two have inconclusive or unfavourable pixel tests.
3. Depths of 0.5-1.2 ppt could come from a blended eclipsing binary within an arcsecond or two that Gaia cannot resolve, or from an unresolved faint background source.
4. The search used the same data for finding and vetting, though the rules were logged before the candidates were examined.
5. The false-positive rate of the whole search is not computed and is not claimed. From about 24,400 stars searched, hundreds of periodic and single-event candidates were flagged and these five survived the whole chain; a catalogue-level false-positive estimate would have to model exactly that selection.

## Left out

- **Below the bar.** Every other candidate rated below 70% in this search is not in this entry. A further, weaker periodic signal on EPIC 248731669 is left out as tentative (its transits are masked when folding the 21.95 d signal, see pipeline/fold_data.py).
- **Rejected after inspection** (examples, all logged): EPIC 246216349 (a smooth dip beside thruster firings, a background shift), 211480284 (only the first two epochs dip), 245949535 (events on the end-of-campaign ramp), 211625080 (a known artifact epoch), 246069739 (eclipsing binary at twice the period).
- No data points were dropped from the folds beyond the bad-cadence mask applied to every star.

## Open questions

- **Ground-based transit photometry** at the K2 ephemeris would test 248731669 b (1.2 ppt, 1.55 h), 247455141 (1.0 ppt, 1.4 h) and 248780202 (0.9 ppt, 1.3 h). The ephemerides have aged: with period errors of 0.00015-0.0008 d over 800-2000 cycles, predicted mid-transit times are uncertain by hours, so a wide observing window is needed.
- **A later TESS sector** or a deeper TESS stack of 247335183 (the brightest of the four, Kp 14.5) could independently confirm the period.
- **High-resolution imaging** to rule out a near neighbour, and spectra for an M-dwarf-calibrated radius.
- **An independent pipeline** on the same pixels.

## Reproduce

All code, per-candidate results and the binned folds are in findings/code/k2-m-dwarf-transit-candidates-5/. The plotted folds rebuild with python3 findings/code/k2-m-dwarf-transit-candidates-5/pipeline/fold_data.py given the search helpers (k2lib.py is included; the exolib detrending helper and the data directory are not committed, and the paths in the scripts point at the working directory used). Public inputs: MAST EVEREST v2, K2SFF, target pixel files (C13, C14), Gaia DR3, TESScut. Checker: scripts/check_finding.py from macrogrants/skydex main.

## Corrections

None yet (first posting).
