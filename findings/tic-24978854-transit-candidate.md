---
id: tic-24978854-transit-candidate
name: TIC 24978854 b (candidate)
batch_count: null
short_description: "A flat-bottomed 2 per cent dip every 4.317 d on an early M dwarf, 18 transits, 3 TESS sectors; planet candidate"
claim: "TIC 24978854, an early M dwarf, shows a 20.7 ppt dip of 2.0 h every 4.316966 d in TESS sectors 30, 97, 108 (18 epochs, 2020 to 2026), absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, SIMBAD and Gaia eclipsing-binary lists checked on 2026-12-10. The star is a catalogued rotational variable (VSX type ROT, Gaia SOLAR_LIKE); the dip is not catalogued. A limb-darkened transit model gives a full, non-grazing transit by a companion of 0.83 Rjup at a stellar density that matches the star, and the one Gaia DR4 epoch that falls in transit is fainter by the expected amount. It is a planet candidate; a brown dwarf or very-low-mass star of the same radius is not excluded, because no mass measurement exists."
claim_type: new discovery
status: candidate
kind: transiting planet candidate
moving: false
discoverer: "Tim Lantin (@timlantin)"
discovered_date: "2026-12-10"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/tic-24978854-transit-candidate/tic-24978854.png
  figure_caption: "Left: all sectors folded on the period (grey: 10-minute bins; blue: phase bins). Middle: the transit. Right: difference image (out of transit minus in transit) of each sector; + target, x centroid."
coords:
  ra_deg: 29.496100
  dec_deg: -7.428113
  epoch_mjd: 61000.0
identifiers:
  - "TIC 24978854"
  - "Gaia DR3 2466416825501114112"
summary_rows:
  - label: period
    value: "4.3169659 d"
    dim: "+- 0.0000037 d (transit-model fit to 18 transits over 6.0 years)"
  - label: mid-transit
    value: "BTJD 4314.4059"
    dim: "+- 0.0009 d; last observed epoch. Reference epoch BTJD 3571.8878 +- 0.0007"
  - label: depth
    value: "20.71 ppt box depth; 22.3 ppt at mid-transit in the model"
    dim: "+- 0.71 ppt; undiluted"
  - label: duration
    value: "2.01 h first to last contact"
    dim: "+- 0.05 h, transit model (trapezoid fit: 1.85 h)"
  - label: transits seen
    value: "18 in 3 sectors"
  - label: host
    value: "Tmag 14.07, Teff 3701 K (TIC 8.2); 0.59 Rsun and 0.58 Msun from M_Ks; Gaia DR4 G 15.09, parallax 4.493 mas"
  - label: geometry
    value: "not grazing: impact parameter 0.61 (+0.04, -0.05), radius ratio 0.144 +- 0.003"
    dim: "fitted stellar density 3.5 solar (2.5 to 4.9) against 2.8 from M_Ks"
  - label: size if on target and undiluted
    value: "0.83 +- 0.04 Rjup (9.3 Rearth)"
  - label: secondary eclipse
    value: "none: -0.3 +- 0.73 ppt at phase 0.5"
  - label: companion mass
    value: "below 0.38 Msun (3 sigma, no Doppler beaming)"
    dim: "a weak limit: stars above it are excluded, brown dwarfs and small stars are not"
  - label: Gaia DR4 epoch in transit
    value: "one visit (2014-09), G fainter by 25 ppt against the two other visits within 1.5 d; model 21.5 ppt"
    dim: "point-to-point scatter 5 ppt"
  - label: status
    value: "planet candidate; unexcluded false positives listed below"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 4.3169659 d), zoomed to +-6 h around transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 24978854 - TESS sectors 30, 97, 108, 20-minute bins (mean, standard error) within 6 h of mid-transit"
        points: [[-0.0563, 0.99, 1.41], [-0.05309, 1.86, 1.52], [-0.04987, 2.29, 1.36], [-0.04665, 0.4, 1.34], [-0.04343, -0.25, 1.35], [-0.04022, -0.21, 1.43], [-0.037, 1.45, 1.37], [-0.03378, 1.26, 1.13], [-0.03056, 2.52, 1.18], [-0.02735, -0.71, 1.28], [-0.02413, 0.45, 1.37], [-0.02091, 2.41, 1.42], [-0.0177, 3.58, 1.51], [-0.01448, 0.33, 1.61], [-0.01126, 4.42, 1.35], [-0.00804, -5.55, 1.4], [-0.00483, -18.49, 1.36], [-0.00161, -21.09, 1.45], [0.00161, -21.66, 1.37], [0.00483, -18.38, 1.5], [0.00804, -6.03, 1.49], [0.01126, 2.69, 1.45], [0.01448, 1.1, 1.3], [0.0177, 1.89, 1.2], [0.02091, -1.15, 1.44], [0.02413, 0.73, 1.34], [0.02735, -0.21, 1.45], [0.03056, -0.19, 1.52], [0.03378, 0.08, 1.29], [0.037, -0.23, 1.39], [0.04022, 1.67, 1.32], [0.04343, 2.36, 1.29], [0.04665, 0.92, 1.27], [0.04987, 0.38, 1.44], [0.05309, 0.92, 1.23], [0.0563, 1.1, 1.02]]
reproduce:
  command: "python3 findings/code/tic-24978854-transit-candidate/04_tesscut.py 24978854 29.496100 -7.428113 && python3 findings/code/tic-24978854-transit-candidate/06_vet.py 24978854 4.316474206978166 3938.8307305181875 0.0686 0.582913 0.573919 30,97,108 res && python3 findings/code/tic-24978854-transit-candidate/14_centroid.py 24978854 29.496100 -7.428113 4.316973 2117.0675 0.0671 30,97,108"
  files:
    - path: findings/code/tic-24978854-transit-candidate/candidate.json
      label: "Every number on this page"
    - path: findings/code/tic-24978854-transit-candidate/epochs.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/tic-24978854-transit-candidate/fold.csv
      label: "Unbinned points within six durations of mid-transit"
    - path: findings/code/tic-24978854-transit-candidate/centroid_24978854.json
      label: "Sky-frame centroid of the dip per sector, with control phase"
    - path: findings/code/tic-24978854-transit-candidate/novelty_24978854.csv
      label: "Catalogue lookups for this star"
    - path: findings/code/tic-24978854-transit-candidate/novelty_controls.json
      label: "Positive and negative controls of each lookup"
    - path: findings/code/tic-24978854-transit-candidate/vsx_24978854.csv
      label: "VSX lookup (Harvard VizieR mirror) with type and period"
    - path: findings/code/tic-24978854-transit-candidate/gaia_neighbours.csv
      label: "Gaia DR3 sources within 42 arcsec and the eclipse depth each would need"
    - path: findings/code/tic-24978854-transit-candidate/control_toi929_joint.txt
      label: "Positive control: TOI 929.01 recovered with the same scripts"
    - path: findings/code/tic-24978854-transit-candidate/rejected_leads.csv
      label: "Other dropped signals examined in the same pass, with verdicts"
    - path: findings/code/tic-24978854-transit-candidate/03_fetch.py
      label: "Lists and fetches every QLP / SPOC light curve of a TIC"
    - path: findings/code/tic-24978854-transit-candidate/04_tesscut.py
      label: "TESSCut cutouts of every sector, reduced to small cubes"
    - path: findings/code/tic-24978854-transit-candidate/d9lib.py
      label: "Aperture photometry, epoch scan, difference image"
    - path: findings/code/tic-24978854-transit-candidate/06_vet.py
      label: "Multi-sector vetting: scans, joint ephemeris, epochs, odd/even, secondary, shape, apertures, rotation, difference images"
    - path: findings/code/tic-24978854-transit-candidate/09_fig.py
      label: "Figure"
    - path: findings/code/tic-24978854-transit-candidate/10_lcscan.py
      label: "Detection period tested in archive light curves"
    - path: findings/code/tic-24978854-transit-candidate/11_joint_lc.py
      label: "Joint fit with flipped control and leave-one-sector-out"
    - path: findings/code/tic-24978854-transit-candidate/12_vsx.py
      label: "VSX lookups with controls"
    - path: findings/code/tic-24978854-transit-candidate/13_phasecurve.py
      label: "Phase-lock test of the out-of-transit modulation"
    - path: findings/code/tic-24978854-transit-candidate/14_centroid.py
      label: "Sky-frame centroid of the dip"
    - path: findings/code/tic-24978854-transit-candidate/15_prftest.py
      label: "Target-or-neighbour template test"
    - path: findings/code/tic-24978854-transit-candidate/16_ephem_err.py
      label: "Period half-width and last epoch"
    - path: findings/code/tic-24978854-transit-candidate/17_make_finding.py
      label: "Writes this page"
    - path: findings/code/tic-24978854-transit-candidate/01_mine_d2.py
      label: "Selection of dropped signals from the sector-97 search results"
    - path: findings/code/tic-24978854-transit-candidate/lcm.py
      label: "Light-curve reading, detrending and box statistics (from the K/M-dwarf search)"
    - path: findings/code/tic-24978854-transit-candidate/tap.py
      label: "TAP helper (from the K/M-dwarf search)"
    - path: findings/code/tic-24978854-transit-candidate/08_novelty.py
      label: "Catalogue checks (from the K/M-dwarf search)"
    - path: findings/code/tic-24978854-transit-candidate/archival/fit_24978854.json
      label: "Archival follow-up: ephemeris, transit-model posteriors, impact-parameter grid, transit times"
    - path: findings/code/tic-24978854-transit-candidate/archival/phasecurve_24978854.json
      label: "Archival follow-up: phase-curve harmonics, companion-mass limits, secondary eclipse"
    - path: findings/code/tic-24978854-transit-candidate/archival/stellar_24978854.json
      label: "Archival follow-up: stellar parameters from Gaia DR4 and 2MASS, main-sequence comparison"
    - path: findings/code/tic-24978854-transit-candidate/archival/gaia_epochs_24978854.json
      label: "Archival follow-up: Gaia DR4 epoch photometry folded on the ephemeris"
    - path: findings/code/tic-24978854-transit-candidate/archival/gaia_dr4_rows.txt
      label: "Gaia DR3 and DR4 rows from every table queried"
    - path: findings/code/tic-24978854-transit-candidate/archival/ground_24978854.json
      label: "Archival follow-up: ground-survey epochs with transit phases"
    - path: findings/code/tic-24978854-transit-candidate/archival/ground_summary_24978854.json
      label: "In-transit ground points against the model"
    - path: findings/code/tic-24978854-transit-candidate/archival/archives_24978854.json
      label: "Spectroscopic archives and same-day novelty re-check"
    - path: findings/code/tic-24978854-transit-candidate/archival/archives_b_24978854.json
      label: "ESO archive and CRTS lookups"
    - path: findings/code/tic-24978854-transit-candidate/archival/archives_c_24978854.json
      label: "SIMBAD, arXiv and VizieR (Harvard mirror) lookups with controls"
    - path: findings/code/tic-24978854-transit-candidate/archival/gaia_ep_249T.csv
      label: "Gaia DR4 epoch photometry of the star (ESA archive)"
    - path: findings/code/tic-24978854-transit-candidate/archival/ztf_24978854.csv
      label: "ZTF DR light curve of the star (IRSA)"
    - path: findings/code/tic-24978854-transit-candidate/archival/stars.py
      label: "Per-star configuration"
    - path: findings/code/tic-24978854-transit-candidate/archival/01_lcget.py
      label: "MAST product list and TESSCut cutout photometry of every sector"
    - path: findings/code/tic-24978854-transit-candidate/archival/02_fit.py
      label: "Ephemeris, limb-darkened transit model (MCMC), transit times"
    - path: findings/code/tic-24978854-transit-candidate/archival/03_phasecurve.py
      label: "Phase-curve harmonics, injection control, secondary eclipse"
    - path: findings/code/tic-24978854-transit-candidate/archival/04_ground.py
      label: "Ground-survey epoch photometry folded on the ephemeris"
    - path: findings/code/tic-24978854-transit-candidate/archival/05a_irsa.py
      label: "2MASS and CatWISE rows from IRSA"
    - path: findings/code/tic-24978854-transit-candidate/archival/05_stellar.py
      label: "Stellar parameters, main-sequence comparison, dilution"
    - path: findings/code/tic-24978854-transit-candidate/archival/06_gaia_epochs.py
      label: "Gaia epoch photometry against the transit model"
    - path: findings/code/tic-24978854-transit-candidate/archival/07_archives.py
      label: "Spectroscopic archives and novelty re-check"
    - path: findings/code/tic-24978854-transit-candidate/archival/07b_eso_crts.py
      label: "ESO archive and CRTS"
    - path: findings/code/tic-24978854-transit-candidate/archival/07c_more.py
      label: "SIMBAD, arXiv, VizieR mirror with controls"
    - path: findings/code/tic-24978854-transit-candidate/archival/08_fig.py
      label: "Follow-up figure"
    - path: findings/code/tic-24978854-transit-candidate/archival/09_ground_summary.py
      label: "In-transit ground points against the model"
    - path: findings/code/tic-24978854-transit-candidate/archival/10_viewer_points.py
      label: "Phase bins shown in the plot"
    - path: findings/code/tic-24978854-transit-candidate/archival/g1.py
      label: "Gaia TAP helper and source query"
    - path: findings/code/tic-24978854-transit-candidate/archival/g3.py
      label: "Gaia DR4 table queries"
    - path: findings/code/tic-24978854-transit-candidate/archival/g5.py
      label: "Gaia epoch-photometry download"
    - path: findings/code/tic-24978854-transit-candidate/archival/lcm.py
      label: "Light-curve module of the search (copy)"
    - path: findings/code/tic-24978854-transit-candidate/archival/d9lib.py
      label: "Cutout photometry helpers (copy)"
  repo: null
  data_inputs: "TESS full-frame-image cutouts (TESSCut, MAST) and QLP light curves (MAST HLSP), sectors 30, 97, 108; TIC 8.2; Gaia DR3 and DR4 catalogues and DR4 epoch photometry (ESA archive); 2MASS, CatWISE2020 and ZTF light curves (IRSA); Pan-STARRS1 DR2 detections (MAST); NSC DR2 and VHS DR5 (NOIRLab Astro Data Lab); SkyMapper DR4; all public"
credit:
  observed_by: "NASA TESS; ESA Gaia; 2MASS; WISE (CatWISE2020); Zwicky Transient Facility; Pan-STARRS1; DECam (NOIRLab Source Catalog DR2); SkyMapper Southern Survey; VISTA Hemisphere Survey"
  measured_by: "Tim Lantin, from TESS full-frame images served by MAST TESSCut, light curves made by the MIT Quick-Look Pipeline (QLP), Gaia DR4 epoch photometry (ESA/Gaia/DPAC) and ZTF public light curves"
  found_by: "Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "TESSCut cutouts and QLP light curves of sectors 30, 97, 108 as held at MAST on 2026-12-10"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-10"
  sources:
    - "ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), downloaded 2026-12-10 15:00 UTC, by TIC and within 42 arcsec; ExoFOP target page for the TIC; read only"
    - "NASA Exoplanet Archive pscomppars, by TIC and within 42 arcsec"
    - "MAST TESS TCE list for the TIC (exo.mast dvdata)"
    - "AAVSO VSX through VizieR (Harvard mirror), 42 arcsec, with type and period"
    - "SIMBAD (CfA mirror), 15 arcsec: object types and titles of linked papers"
    - "Gaia DR3 phot_variable_flag, vari_classifier_result, vari_eclipsing_binary, vari_planetary_transit, vari_rotation_modulation, nss_two_body_orbit; Gaia DR4 vari_classifier_result and nss_two_body_orbit"
    - "arXiv search for the TIC identifier"
    - "Gaia DR4 exoplanet-candidate list (9,595 entries) and ALeRCE, NED, through the repository checker"
    - "Re-check between 17:54 and 18:40 UTC: ExoFOP TOI and CTOI tables and target page; NASA Exoplanet Archive pscomppars; SIMBAD (CfA mirror, 30 arcsec, control pi Men); arXiv (control TIC 470710327, negative control)"
    - "Gaia DR4 gaia_source flags and the tables vari_classifier_result, vari_eclipsing_binary, vari_planetary_transit, vari_rotation_modulation, vari_short_timescale, vari_flaring_star, vari_compact_companion, nss_two_body_orbit, nss_acceleration_astro, nss_non_linear_spectro, nss_resolved_pair, nss_multiplicity, nss_vim_fl, rvs_two_body_orbit, bh_two_body_orbit, gaia_exoplanet_candidates"
    - "Spectroscopic archives by position: ESO (raw and phase 3), Gemini, Keck (KOA), NOIRLab Astro Data Archive, SDSS DR17 and DR19 (apogeeStar, SpecObjAll), LAMOST, GALAH DR3 and RAVE DR6 (Harvard VizieR mirror), Gaia DR4 RVS tables"
    - "Skydex findings (local clone at the 2026-12-10 13:57 UTC commit), GitHub code search, and the diffs of all open pull requests"
  result: "No transit, eclipse or planet-candidate entry for TIC 24978854 in any source above. VSX lists the star (as Gaia DR3 2466416825501114112) with type ROT and no period. Gaia DR3 flags it VARIABLE with classifier class SOLAR_LIKE (score 0.12) and Gaia DR4 SOLARLIKE (0.98). It is not in Gaia DR3 vari_eclipsing_binary, vari_planetary_transit or vari_rotation_modulation, and has no non-single-star solution in DR3 or DR4. No listed type is eclipsing and no source gives a 4.3 d period. Positive controls passed for every lookup that returned an answer (TOI: pi Men; Exoplanet Archive: TRAPPIST-1; TCE: pi Men against a non-existent TIC; VSX: FU Pup against an empty field; SIMBAD: FU Pup against an empty field; Gaia vari_eclipsing_binary: Gaia DR3 5570310658628027904; arXiv: TIC 470710327 against a non-existent TIC; ExoFOP target page: TOI 929). Archival follow-up, same day: the TOI, CTOI, Exoplanet Archive, SIMBAD (30 arcsec) and arXiv lookups were repeated and are still empty, each with a passing control. Gaia DR4: RUWE 0.96, no excess astrometric noise, no multi-peak images, no entry in the DR4 eclipsing-binary, planetary-transit, exoplanet-candidate, resolved-pair or orbit tables. No spectrum of the star in ESO (no science frame pointed within 1 arcmin; phase 3 holds only VHS and VEXAS imaging products), Gemini, Keck, the NOIRLab archive, SDSS DR17 or DR19, LAMOST, GALAH DR3 or RAVE DR6; the ExoFOP page of the TIC lists no observations. Not checked in the archival follow-up: the main CDS VizieR TAP service (connection timed out), so LAMOST, GALAH DR3 and RAVE rest on the Harvard mirror, where each reply named its tables; GALAH DR4 (table name not found at Data Central); Gaia DR4 per-transit radial velocities (the DataLink listing timed out); the Gaia DR4 vari_summary table (query timed out); CRTS (HTTP 404); ASAS-SN Sky Patrol and ATLAS forced photometry (login or client required). Not checked: the main CDS VizieR site (unavailable) and the AAVSO VSX API (blocked by a browser challenge), so VSX rests on the Harvard VizieR mirror (catalogue version 2026-10-18), which drops its database connection intermittently: an answer was accepted only when it named the table, and the control star was matched in the same run; NASA ADS full text; papers that name the star only inside a table; candidate lists that are not in ExoFOP, SIMBAD or VizieR B/vsx."
reported_to: "not yet"
---

## Evidence

**Origin.** It was detected in the sector-97 K/M-dwarf box-least-squares search run for this project (rules in `search_CRITERIA.txt` in this finding's code folder) (S/N 20.5, SDE 47, 7 epochs, all planet-like rules passed) and dropped there by rule, because the star is listed as a rotational variable. This page asks whether the dip itself is real, on target and uncatalogued.

**Data.** TESS full-frame-image cutouts (TESSCut) of sectors 30 (2020, 10-min), 97 (2025, 200-s) and 108 (2026, 200-s). QLP has a light curve for sector 97 only, so sectors 30 and 108 are independent of the detection. Cutout photometry: 3x3-pixel aperture on the target pixel, per-frame background from the faintest 30 per cent of pixels of a 13x13 cutout, quality flag 0, 1-day running-median detrend, 10-minute bins, symmetric 10-sigma clip.

**The detection period tested sector by sector.** With the period fixed at the sector-97 detection value and the epoch left free (the detection ephemeris cannot be extrapolated over years), the best box in each sector is: s30: S/N 13.3 (elsewhere in phase at most 2.7, flipped flux 3.4); s97: S/N 23.5 (elsewhere in phase at most 3.4, flipped flux 4.3); s108: S/N 12.5 (elsewhere in phase at most 3.1, flipped flux 3.6). The epoch shifts follow one straight line, i.e. a single slightly different period.

**Joint ephemeris.** A box-least-squares fit of all sectors on a period grid of +-0.6 per cent around the detection period gives P = 4.316973 d, with joint depth S/N 31.6 against 6.2 for the same fit on sign-flipped flux. Depth at each predicted transit time with at least three points in the box:

| Epoch | Mid-transit (BTJD) | Sector | Depth (ppt) | Points in box |
|---|---|---|---|---|
| 0 | 2117.0675 | 30 | 19.90 +- 3.75 | 8 |
| 1 | 2121.3845 | 30 | 18.29 +- 3.14 | 7 |
| 4 | 2134.3354 | 30 | 25.03 +- 3.12 | 7 |
| 5 | 2138.6523 | 30 | 25.79 +- 3.30 | 8 |
| 422 | 3938.8301 | 97 | 22.21 +- 2.00 | 7 |
| 423 | 3943.1470 | 97 | 22.79 +- 2.77 | 8 |
| 424 | 3947.4640 | 97 | 24.71 +- 6.88 | 8 |
| 425 | 3951.7810 | 97 | 20.90 +- 2.31 | 8 |
| 426 | 3956.0980 | 97 | 18.66 +- 2.57 | 8 |
| 427 | 3960.4149 | 97 | 15.49 +- 4.30 | 7 |
| 428 | 3964.7319 | 97 | 18.01 +- 2.84 | 8 |
| 429 | 3969.0489 | 97 | 19.09 +- 3.02 | 7 |
| 430 | 3973.3658 | 97 | 22.33 +- 2.51 | 8 |
| 431 | 3977.6828 | 97 | 24.05 +- 4.75 | 7 |
| 433 | 3986.3168 | 97 | 16.36 +- 2.19 | 8 |
| 506 | 4301.4558 | 108 | 21.78 +- 2.60 | 7 |
| 508 | 4310.0897 | 108 | 21.60 +- 3.11 | 8 |
| 509 | 4314.4067 | 108 | 19.31 +- 2.23 | 8 |

18 of 18 epochs are above 2 sigma; reduced chi-square of the epoch depths about their mean is 0.89. Depth by sector (ppt): sector 30: 21.73 +- 1.63; sector 97: 20.33 +- 0.86; sector 108: 20.80 +- 1.58. Odd epochs 20.3 +- 1.09 ppt, even epochs 21.11 +- 0.92 ppt (0.57 sigma apart).

**No secondary eclipse.** At phase 0.5 the box is -0.3 +- 0.73 ppt (3-sigma upper limit 2.2 ppt). The deepest box anywhere between phases 0.1 and 0.9 has S/N 3.1 (largest of 161 trials; the same scan on flipped flux gives 2.9).

**Shape and duration.** A trapezoid fitted to the unbinned fold gives first-to-last-contact duration 1.85 h (1.81 to 1.96) and a flat part that is 0.62 (0.52 to 0.66) of it: flat-bottomed, not V-shaped. A central transit of a star with the TIC density (2.9 solar) would last 2.08 h; the measured duration is 0.89 of that.

**On target.** Difference images (out-of-transit minus in-transit frames) peak on the target in all three sectors. Fractional flux deficit inside the 3x3 aperture in the difference image, in ppt, with the same statistic at phase 0.37 as a control in brackets: s30: 24.9 (0.5); s97: 22.6 (0.2); s108: 21.1 (2.8). Offsets of the difference-image centroid from the target: s30: 5.1 arcsec; s97: 3.1 arcsec; s108: 0.9 arcsec. Converted to sky coordinates with each sector's WCS and averaged over sectors, the dip centroid lies 0.4 +- 0.7 arcsec east and 0.9 +- 1.4 arcsec north of the star's own image centroid (control phase: 4.4 +- 8.4, 6.7 +- 4.8). Gaia DR3 lists one other source within 42 arcsec: G = 20.70 at 27.5 arcsec. Even a total eclipse of it would give a 4 ppt dip, a fifth of what is seen, so no catalogued neighbour can make the signal.

**Not a rotation artefact.** The dip lasts 1.9 h and recurs on a strict linear ephemeris for 2,200 days (509 cycles); spots and flares do neither. Lomb-Scargle periods of the out-of-transit flux differ from sector to sector (s30: 13.0 d, 4.27 ppt; s97: 8.785 d, 3.97 ppt; s108: 5.107 d, 2.7 ppt) and none equals the orbital period, so TESS does not measure a stable rotation period here and there is no sign that the star rotates synchronously. Transits that fall on the brighter half of the fitted modulation are 20.2 +- 0.96 ppt deep, those on the fainter half 20.96 +- 0.92 ppt.

**Radial velocity.** Gaia DR3 gives a mean radial velocity of 24.8 +- 3.2 km/s from 34 transits but no epoch statistics at this magnitude (G = 15.1), so it does not constrain a companion.

**Controls of the method.** The same scripts recover the known planet TOI-929 b (TOI 929.01, TIC 175532955; a signal the sector-97 search had detected and failed on its flatness rule) in every available sector, at P = 5.83011 d against the ExoFOP value 5.830149 d and 1.35 ppt against 1.31 ppt (`control_toi929_joint.txt`). They reject two other dropped signals examined in the same pass, TIC 180973424 (difference image 41 arcsec off target in eight sectors, depth growing with aperture) and TIC 119407189 (18 arcsec off target in five sectors, V-shaped, at the position of a catalogued eclipsing binary).

## Archival follow-up

Added on 2026-12-10 after the page was first staged, from public archives only. Scripts and result tables are in `findings/code/tic-24978854-transit-candidate/archival/`. The sections below this one are updated to match.

![TESS fold with transit model, transit times, Gaia DR4 epoch photometry, and the star in the Gaia colour-magnitude diagram](assets/tic-24978854-transit-candidate/tic-24978854-archival.png)

**Transit model: a full transit, not a grazing one.** Model: batman, quadratic limb darkening with Gaussian priors u1 = 0.28 +- 0.1 and u2 = 0.35 +- 0.1 (round values for an M dwarf in the TESS band, not taken from a table), integrated over each exposure, circular orbit. Free: mid-time, period, radius ratio k (uniform 0.01 to 1), impact parameter b (uniform 0 to 1 + k), stellar density, flux offset. Ensemble MCMC, 32 walkers, 5,000 steps, second half kept. Fitted to the 3,526 unbinned points within 0.2 d of the 18 transits.

- With the stellar density from the infrared brightness (2.81 solar, prior width 0.054 dex; next paragraph): radius ratio k = 0.1437 +- 0.003, impact parameter b = 0.61 (+0.04, -0.05), a/Rs = 15.8 +- 0.6, first-to-last-contact duration 2.01 +- 0.05 h, model depth at mid-transit 22.3 ppt. For a 0.591 +- 0.024 Rsun star the companion radius is 0.83 +- 0.04 Rjup (0.019 from the fit, the rest from the stellar radius).
- With the density left free (uniform in its logarithm): k = 0.142 +- 0.005, b = 0.55 (0.30 to 0.66), density 3.5 solar (2.5 to 4.9). The transit shape alone gives the density the star's brightness implies, as expected for a circular orbit around this star and not around a much larger or much denser one.
- No posterior sample is grazing. The best grazing fit (b = 0.85, k = 0.17) is worse by delta chi-square 13 with the density free and 44 with the stellar density.

**Ephemeris.** P = 4.3169659 +- 0.0000037 d, mid-transit BTJD 3571.8878 +- 0.0007 (last observed epoch BTJD 4314.4059 +- 0.0009). The box-search values on the first version of this page (4.316973 d, 4314.4068) agree within their errors. The 18 individual mid-times scatter by 4.1 min rms; chi-square about the linear ephemeris is 38 for 16 degrees of freedom, more than the formal errors allow. Odd minus even epochs: 5.3 +- 2.6 min (error scaled by the chi-square), with the same sign in sectors 30 (4.6 +- 6.1) and 97 (6.8 +- 3.1) and the opposite in 108 (-2.5 +- 9.7). A 2-sigma difference of this kind would be expected if the true period were twice 4.317 d with a slightly eccentric orbit (e cos w about 0.0007), but in sector 97 the star's rotation signal (8.8 d) is within 2 per cent of twice the orbital period, so spots crossed during transit shift alternate mid-times in the same way. It is noted, not counted as evidence for either.

**Host star.** Gaia DR4: parallax 4.493 +- 0.020 mas (222.5 pc), G = 15.09, BP - RP = 2.10, RUWE 0.96, no excess astrometric noise, no multi-peak images, no neighbour within 27 arcsec. 2MASS Ks = 11.851 gives M_Ks = 5.11: 0.580 +- 0.018 Msun (Mann et al. 2019) and 0.591 +- 0.024 Rsun (Mann et al. 2015), density 2.81 solar; TIC 8.2 has 0.58 Rsun and 0.57 Msun. The star's M_G = 8.38 is 0.43 mag brighter than the median of 427 Gaia DR3 stars within 50 pc of the same colour, brighter than 93 per cent of them: on the bright edge of the main sequence but inside it. An unresolved companion star of lower mass is neither indicated nor excluded by that.

**Gaia DR4 epoch photometry: one visit in transit, and it is faint.** Of 78 field-of-view transits (2014-09 to 2020-01) one falls inside the transit: BTJD -97.547, cycle -850, 0.34 h before mid-transit (ephemeris uncertainty at that epoch 0.08 h). G is 45 +- 5 ppt below the star's median and 25 ppt below the two other visits within 1.5 d, taken out of transit; the model predicts 21.5 ppt. The star varies by rotation at the 5 ppt level (G scatter 5.1 ppt against a formal 1.7), so the comparison with neighbouring visits is the fair one. BP is 18 ppt and RP 34 +- 6 ppt low (RP against the median only). One point is not a confirmation by itself; a dip that large occurs at 1.9 per cent of random phases. Gaia lists a single source here, so the dip is on the object Gaia measures, anything within a few tenths of an arcsecond included.

**Ground-based photometry.** ZTF (IRSA, 385 g and 361 r points, 2018 to 2025): six g points in transit average 8 +- 8 ppt low where the model predicts 18, five r points 14 +- 7 ppt where it predicts 19; together 11.5 +- 5.2 ppt against about 19. That is consistent with the transit (1.4 sigma below) and 2.2 sigma from zero; ZTF precision at this magnitude (16 to 22 mmag per point) cannot do better, and it puts no useful limit on a colour dependence of the depth. Pan-STARRS1 DR2: 83 detections, none in transit. NOIRLab Source Catalog DR2: 17 measurements, none in transit. SkyMapper DR4: 49, none in transit. VHS DR5: 5 epochs, none in transit. SuperWASP: no light curve. No ESO-archive NGTS product. Not checked: ATLAS forced photometry (login), ASAS-SN Sky Patrol (client required; star near its faint limit), CRTS (service returned HTTP 404). MAST holds a TARS light curve of sector 30, another reduction of the same pixels, not used.

**Companion mass: a weak limit.** The cutout light curves were fitted per sector with ellipsoidal (cos 2 phi), beaming (sin phi) and reflection (cos phi) terms plus a quadratic trend, orbit offsets and the sector's rotation sinusoid; errors are inflated for red noise (factors 1.3 to 6.5).

- Beaming: 0.01 +- 0.27 ppt; 3-sigma limit 0.83 ppt. That is a velocity semi-amplitude below 51 km/s and a companion below 0.38 Msun. A 0.1 Msun companion would give 0.28 ppt, so the limit excludes a star of similar mass to the host and nothing smaller.
- Ellipsoidal: 0.21 +- 0.28 ppt (limit 1.0 ppt): no useful limit (1.9 Msun). An injected 0.5 ppt signal is recovered at 0.50 ppt.
- Secondary eclipse, repeated on the new ephemeris: -0.41 +- 0.64 ppt at phase 0.5 (3-sigma limit 1.9 ppt); deepest box between phases 0.3 and 0.7 S/N 3.2 against 3.2 on flipped flux. For a full eclipse on a circular orbit the limit is a surface-brightness ratio below 0.09 in the TESS band: a companion cooler than about 2,500 K (black bodies at 0.8 micron), which disfavours a hydrogen-burning star above about 0.09 Msun and leaves a brown dwarf or a planet. An eccentric orbit can move the secondary eclipse away from phase 0.5; none deeper than 3.2 sigma is seen between phases 0.3 and 0.7.
- Gaia radial velocity: DR4 gives 22.4 +- 2.4 km/s from 38 transits (DR3: 24.8 +- 3.2 from 34). The DR4 summary statistics (20 transits in the robust estimate, interquartile range 25.5 km/s, mean per-transit error 14.1 km/s) show scatter about as large as the errors predict (19 km/s). A 0.3 Msun companion would move the star by 43 km/s and a 0.1 Msun one by 17 km/s, so this supports the beaming limit and reaches no further. No Gaia orbit solution. No spectrum of the star in any archive checked (list in the known-object check).

**Controls of this follow-up.** The cutout photometry recovers the page's own per-sector signal (S/N 14.4, 23.0, 14.2 against 13.3, 23.5, 12.5 on the first version). The MCMC is started from every impact parameter that fits within delta chi-square 4, so the grazing family is sampled and rejected by the data, not by the starting point. The phase-curve fit recovers an injected signal. The Gaia dip is compared with 315 random phases. Each catalogue lookup was run with a control that must match, and a failed lookup is listed as not checked.

**Credits for this section.** ESA Gaia and the Gaia DPAC (DR3, DR4); the Two Micron All Sky Survey; CatWISE2020; the Zwicky Transient Facility and IRSA; Pan-STARRS1 DR2; the SkyMapper Southern Survey DR4; the NOIRLab Source Catalog DR2 and the Astro Data Lab; the VISTA Hemisphere Survey; SuperWASP through the NASA Exoplanet Archive; MAST and TESSCut; ExoFOP-TESS; SIMBAD and VizieR (CDS, Harvard mirrors); the ESO, Gemini, Keck and NOIRLab archives; SDSS SkyServer; batman (Kreidberg 2015); the mass and radius relations of Mann et al. (2015, 2019).

## Measured

Period 4.3169659 +- 0.0000037 d; mid-transit BTJD 3571.8878 +- 0.0007 + n x P (last observed epoch n = 172, BTJD 4314.4059); box depth 20.71 +- 0.71 ppt (S/N 29.2, 18 epochs, scatter 7.79 ppt per 10-minute bin); trapezoid depth 20.27 ppt and duration 1.85 h; transit model: radius ratio 0.1437 +- 0.003, impact parameter 0.61, duration 2.01 +- 0.05 h. Host: Tmag 14.07, Gaia DR4 G 15.09, parallax 4.493 +- 0.020 mas, RUWE 0.96, no Gaia non-single-star solution, Gaia DR4 radial velocity 22.4 +- 2.4 km/s. TIC 8.2 gives Teff 3701 K, radius 0.58 Rsun and mass 0.57 Msun; from M_Ks, 0.59 Rsun and 0.58 Msun.

Catalogue notes: NED lists the WISE and 2MASS sources at this position (WISEA J015759.01-072541.3, 2MASS J01575898-0725414) under its default extragalactic class; the Gaia parallax (4.52 mas) shows they are the star. ALeRCE has one ZTF alert object 0.9 arcsec away (ZTF17aadlhxb, a single detection, classed stellar). In one run the repository checker reported no VSX entry within 20 arcsec, a dropped answer of the VizieR mirror; in a later run it reports the entry (type ROT; see the known-object check).

## Inferred

- If the dip is on TIC 24978854 and undiluted, the transit model gives a companion of 0.83 +- 0.04 Jupiter radii (9.3 Earth radii). Giant planets, brown dwarfs and the smallest stars all have about this radius, so photometry alone cannot tell them apart.
- The transit is full, not grazing (impact parameter 0.61), and its shape gives a stellar density that agrees with the star's own. The radius ratio is therefore well measured.
- The companion is below 0.38 Msun and, on a circular orbit, cooler than about 2,500 K.

## Unexcluded false-positive scenarios

- **A brown dwarf or very-low-mass star on the target.** Same radius as a giant planet. The secondary-eclipse limit (1.9 ppt, 3 sigma) disfavours a hydrogen-burning companion above about 0.09 Msun on a circular orbit, but does not exclude a brown dwarf, nor a small star on an eccentric orbit. The beaming limit (0.38 Msun) and the Gaia velocity scatter do not reach that range. No usable radial velocities exist.
- **Unresolved blend inside about 2 arcsec** that Gaia does not list (a bound companion or a background binary). The pixel centroid cannot see it. RUWE is 0.99 and Gaia reports no multi-peak images, which argues against a bright close companion but does not exclude a faint one.
- **Hierarchical or diluted eclipsing binary**: a fainter eclipsing pair bound to the target would be diluted to a shallow, possibly flat-bottomed dip.
- **Twice the period** with equal primary and secondary eclipses is not excluded by odd and even depths that agree. Odd and even mid-times differ by 5.3 +- 2.6 min, which is what a slightly eccentric orbit at 8.63 d would give, and also what spots give on a star rotating near that period. The flat bottom argues against it: two similar stars eclipsing each other by a few per cent would graze and give a V shape, and the model fit rejects grazing geometries.
- **Dilution**: the depth is not corrected for other light in the aperture, so the radius is a lower limit.

## Confidence

High that a 2 per cent, flat-bottomed dip repeats every 4.317 d on this star or within about 2 arcsec of it: 18 of 18 covered epochs show it, in three sectors spanning six years, two of which the detection never used, and the pixels of all three sectors place it on the star. Moderate that the transiting object is a planet: its radius (0.83 Jupiter radii) is equally that of a brown dwarf or a very small star, and only a mass measurement can tell. The archival follow-up strengthened the case without settling it: the limb-darkened fit excludes a grazing eclipse and returns the star's own density, the single Gaia DR4 epoch in transit and the ZTF points are consistent with the dip, Gaia DR4 shows a single star with clean astrometry, and stellar companions above 0.38 Msun (or hotter than about 2,500 K on a circular orbit) are excluded. Giant planets around M dwarfs are rare, which makes both the planet reading interesting and the stellar-companion reading a serious alternative. This is a judgment, not a computed probability.

## Left out

- The transit model assumes a circular orbit and fixed-width limb-darkening priors.
- Gaia DR4 per-transit radial velocities were not retrieved (the DataLink listing timed out); only their summary statistics were used.
- TESS cutout photometry is not corrected for dilution.
- The second lead from the same search examined with it, TIC 11650366, is staged as its own page. Leads rejected in the same pass are listed in the staging notes.

## Open questions

- Radial velocities: a few spectra would separate a planet from a stellar or brown-dwarf companion.
- A ground-based transit at arcsecond resolution would confirm that the dip is on the star. Predicted mid-transit times: BTJD 4314.4059 + n x 4.3169659 (uncertainty 0.0009 d, growing by 0.3 s per cycle); first-to-last contact 2.0 h.
- Does the depth change with wavelength? ZTF and the single Gaia BP and RP points are too imprecise to say.
- Is the 5-minute difference between odd and even mid-times real?

## Reproduce

Code is in `findings/code/tic-24978854-transit-candidate/`. The scripts fetch everything from public archives. `lcm.py`, `tap.py` and `08_novelty.py` are the light-curve, TAP and catalogue-check modules of that K/M-dwarf search, reused unchanged; its rules, written before any light curve was fetched and with every later amendment and its time, are in `search_CRITERIA.txt`.

This vetting was done after the detection was known, so its choices (aperture, detrending window, period grid) were not fixed in advance; the checks that could have failed are the sectors the detection never used, the sign-flipped control, the control-phase difference image and the positive and negative control stars.

The archival follow-up is in `archival/` under the same directory: `01_lcget.py`, `05a_irsa.py`, `05_stellar.py`, `02_fit.py 24978854 5000`, `03_phasecurve.py 24978854`, `g5.py` (Gaia epoch photometry), `06_gaia_epochs.py 24978854`, `04_ground.py 24978854`, `09_ground_summary.py 24978854`, `07_archives.py`, `07b_eso_crts.py`, `07c_more.py`, `08_fig.py`. They need numpy, scipy, astropy, astroquery, requests, matplotlib and batman-package, and expect `lc/` and `gaia/` subdirectories for downloads. These steps were chosen after the signal was known.

Produced with AI assistance: the vetting, figure and catalogue checks were written and run by Claude Code (Anthropic) under Tim Lantin's direction.

## Corrections

None yet.
