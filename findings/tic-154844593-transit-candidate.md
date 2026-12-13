---
id: tic-154844593-transit-candidate
name: TIC 154844593 b (candidate)
batch_count: null
short_description: "A flat-bottomed 1.4 per cent dip every 5.031 d on an early M dwarf, five TESS sectors, 8 years; planet candidate"
claim: "TIC 154844593, an early M dwarf, shows a 14 ppt dip of 2.3 h every 5.031182 d in TESS sectors 2, 29, 69, 96 and 106 (2018 to 2026), absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD and Gaia eclipsing-binary lists checked on 2026-12-10. Gaia DR4 epoch photometry, which separates the star from its 1.6 arcsec companion (a known bound wide binary, El-Badry, Rix & Heintz 2021, MNRAS 506, 2269), shows the star itself fainter by the expected amount at both visits that fall in transit and no deep eclipse of the companion, so the dip is on the bright star. A limb-darkened transit model gives a full, non-grazing transit at a stellar density that matches the star; after correcting for the light of the 1.6 arcsec companion and other field stars the depth on the star is 15.2 +- 0.9 ppt and the transiting body is 0.67 +- 0.04 Rjup. It is a planet candidate; a brown dwarf or very-low-mass star of the same radius is not excluded, because no mass measurement exists."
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
  figure: findings/assets/tic-154844593-transit-candidate/tic-154844593.png
  figure_caption: "Left: all sectors folded on the period (grey: 10-minute bins; blue: phase bins). Middle: the transit. Right: difference image (out of transit minus in transit) of each sector; + target, x centroid."
coords:
  ra_deg: 345.948043
  dec_deg: -30.136657
  epoch_mjd: 61000.0
identifiers:
  - "TIC 154844593"
  - "Gaia DR3 6605089814922920192"
summary_rows:
  - label: period
    value: "5.0311818 d"
    dim: "+- 0.0000059 d (transit-model fit to 18 transits over 8.0 years)"
  - label: mid-transit
    value: "BTJD 4260.5255"
    dim: "+- 0.0017 d; last observed epoch. Reference epoch BTJD 3214.0397 +- 0.0012"
  - label: depth
    value: "15.2 +- 0.9 ppt on the star"
    dim: "model depth 14.42 +- 0.70 ppt (weighted mean of 5 sectors) x 1.05 +- 0.02 for companion and field light; first-pass box depth 13.97 ppt"
  - label: duration
    value: "2.34 h first to last contact"
    dim: "+- 0.06 h, transit model (trapezoid fit: 2.25 h)"
  - label: transits seen
    value: "18 in 5 sectors"
  - label: host
    value: "Tmag 14.18, Teff 3780 K (TIC 8.2); 0.60 Rsun and 0.59 Msun from M_Ks; Gaia DR4 G 15.17, parallax 3.866 mas"
  - label: geometry
    value: "not grazing: impact parameter 0.36 (+0.12, -0.19), radius ratio 0.111 +- 0.004"
    dim: "fitted stellar density 2.4 solar (1.5 to 3.2) against 2.7 from M_Ks"
  - label: size if on target
    value: "0.67 +- 0.04 Rjup (7.5 Rearth)"
    dim: "after dilution correction: k = 0.114 +- 0.0045, star 0.604 +- 0.024 Rsun; uncorrected fit 0.65 +- 0.03 Rjup"
  - label: which star
    value: "the bright star: Gaia DR4 G fainter by 11 and 19 ppt (+- 5) at the two visits in transit; model 14"
    dim: "the 1.6 arcsec companion shows no eclipse: +22 and -56 ppt (+- 32) where at least 230 ppt is needed"
  - label: secondary eclipse
    value: "not significant: 1.49 +- 0.71 ppt at phase 0.5"
  - label: status
    value: "planet candidate; unexcluded false positives listed below"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 5.0311818 d), zoomed to +-6 h around transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 154844593 - TESS sectors 2, 29, 69, 96, 106, 20-minute bins (mean, standard error) within 6 h of mid-transit"
        points: [[-0.04831, 0.72, 1.64], [-0.04555, 2.36, 1.88], [-0.04279, 0.07, 1.53], [-0.04003, 1.26, 1.3], [-0.03727, 0.14, 1.61], [-0.03451, 2.24, 1.56], [-0.03175, 3.33, 1.58], [-0.02899, -1.19, 1.48], [-0.02623, 0.36, 1.63], [-0.02346, 0.52, 1.4], [-0.0207, 2.3, 1.48], [-0.01794, 1.42, 1.39], [-0.01518, -1.64, 1.35], [-0.01242, -0.12, 1.26], [-0.00966, 0.1, 1.48], [-0.0069, -7.83, 1.52], [-0.00414, -11.98, 1.47], [-0.00138, -13.25, 1.54], [0.00138, -12.19, 1.49], [0.00414, -13.13, 1.27], [0.0069, -9.86, 1.56], [0.00966, 1.57, 1.55], [0.01242, -1.75, 1.6], [0.01518, 2.18, 1.42], [0.01794, 2.61, 1.34], [0.0207, 0.31, 1.41], [0.02346, 2.9, 1.28], [0.02623, 2.04, 1.39], [0.02899, -0.75, 1.57], [0.03175, 2.25, 1.36], [0.03451, 5.73, 1.67], [0.03727, 2.22, 1.39], [0.04003, -0.04, 1.46], [0.04279, -0.53, 1.71], [0.04555, -0.48, 1.41], [0.04831, 2.8, 1.5]]
reproduce:
  command: "python3 findings/code/tic-154844593-transit-candidate/04_tesscut.py 154844593 345.948043 -30.136657 && python3 findings/code/tic-154844593-transit-candidate/06_vet.py 154844593 5.032955914387186 3913.3748166913024 0.0686 0.610272 0.59639 2,29,69,96,106 res && python3 findings/code/tic-154844593-transit-candidate/14_centroid.py 154844593 345.948043 -30.136657 5.031201 1357.5271 0.0671 2,29,69,96,106"
  files:
    - path: findings/code/tic-154844593-transit-candidate/candidate.json
      label: "Every number on this page"
    - path: findings/code/tic-154844593-transit-candidate/epochs.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/tic-154844593-transit-candidate/fold.csv
      label: "Unbinned points within six durations of mid-transit"
    - path: findings/code/tic-154844593-transit-candidate/centroid_154844593.json
      label: "Sky-frame centroid of the dip per sector, with control phase"
    - path: findings/code/tic-154844593-transit-candidate/novelty_154844593.csv
      label: "Catalogue lookups for this star"
    - path: findings/code/tic-154844593-transit-candidate/novelty_controls.json
      label: "Positive and negative controls of each lookup"
    - path: findings/code/tic-154844593-transit-candidate/vsx_154844593.csv
      label: "VSX lookup (Harvard VizieR mirror) with type and period"
    - path: findings/code/tic-154844593-transit-candidate/gaia_neighbours.csv
      label: "Gaia DR3 sources within 42 arcsec and the eclipse depth each would need"
    - path: findings/code/tic-154844593-transit-candidate/control_toi929_joint.txt
      label: "Positive control: TOI 929.01 recovered with the same scripts"
    - path: findings/code/tic-154844593-transit-candidate/rejected_leads.csv
      label: "Other dropped signals examined in the same pass, with verdicts"
    - path: findings/code/tic-154844593-transit-candidate/03_fetch.py
      label: "Lists and fetches every QLP / SPOC light curve of a TIC"
    - path: findings/code/tic-154844593-transit-candidate/04_tesscut.py
      label: "TESSCut cutouts of every sector, reduced to small cubes"
    - path: findings/code/tic-154844593-transit-candidate/d9lib.py
      label: "Aperture photometry, epoch scan, difference image"
    - path: findings/code/tic-154844593-transit-candidate/06_vet.py
      label: "Multi-sector vetting: scans, joint ephemeris, epochs, odd/even, secondary, shape, apertures, rotation, difference images"
    - path: findings/code/tic-154844593-transit-candidate/09_fig.py
      label: "Figure"
    - path: findings/code/tic-154844593-transit-candidate/10_lcscan.py
      label: "Detection period tested in archive light curves"
    - path: findings/code/tic-154844593-transit-candidate/11_joint_lc.py
      label: "Joint fit with flipped control and leave-one-sector-out"
    - path: findings/code/tic-154844593-transit-candidate/12_vsx.py
      label: "VSX lookups with controls"
    - path: findings/code/tic-154844593-transit-candidate/13_phasecurve.py
      label: "Phase-lock test of the out-of-transit modulation"
    - path: findings/code/tic-154844593-transit-candidate/14_centroid.py
      label: "Sky-frame centroid of the dip"
    - path: findings/code/tic-154844593-transit-candidate/15_prftest.py
      label: "Earlier single-amplitude template test"
    - path: findings/code/tic-154844593-transit-candidate/16_ephem_err.py
      label: "Period half-width and last epoch"
    - path: findings/code/tic-154844593-transit-candidate/17_make_finding.py
      label: "Writes this page"
    - path: findings/code/tic-154844593-transit-candidate/01_mine_d2.py
      label: "Selection of dropped signals from the sector-97 search results"
    - path: findings/code/tic-154844593-transit-candidate/23_mine_s96.py
      label: "Selection of dropped signals from the sector-96 search results"
    - path: findings/code/tic-154844593-transit-candidate/d2_s96_p6only.csv
      label: "Sector-96 detections failing only the flatness rule"
    - path: findings/code/tic-154844593-transit-candidate/22_leads_s96.py
      label: "Gaia neighbours of the sector-96 leads"
    - path: findings/code/tic-154844593-transit-candidate/lcm.py
      label: "Light-curve reading, detrending and box statistics (from the K/M-dwarf search)"
    - path: findings/code/tic-154844593-transit-candidate/tap.py
      label: "TAP helper (from the K/M-dwarf search)"
    - path: findings/code/tic-154844593-transit-candidate/08_novelty.py
      label: "Catalogue checks (from the K/M-dwarf search)"
    - path: findings/code/tic-154844593-transit-candidate/archival/fit_154844593.json
      label: "Archival follow-up: ephemeris, transit-model posteriors, impact-parameter grid, transit times"
    - path: findings/code/tic-154844593-transit-candidate/archival/phasecurve_154844593.json
      label: "Archival follow-up: phase-curve harmonics, companion-mass limits, secondary eclipse"
    - path: findings/code/tic-154844593-transit-candidate/archival/stellar_154844593.json
      label: "Archival follow-up: stellar parameters from Gaia DR4 and 2MASS, main-sequence comparison"
    - path: findings/code/tic-154844593-transit-candidate/archival/gaia_epochs_154844593.json
      label: "Archival follow-up: Gaia DR4 epoch photometry folded on the ephemeris"
    - path: findings/code/tic-154844593-transit-candidate/archival/gaia_dr4_rows.txt
      label: "Gaia DR3 and DR4 rows from every table queried"
    - path: findings/code/tic-154844593-transit-candidate/archival/ground_154844593.json
      label: "Archival follow-up: ground-survey epochs with transit phases"
    - path: findings/code/tic-154844593-transit-candidate/archival/ground_summary_154844593.json
      label: "In-transit ground points against the model"
    - path: findings/code/tic-154844593-transit-candidate/archival/archives_154844593.json
      label: "Spectroscopic archives and same-day novelty re-check"
    - path: findings/code/tic-154844593-transit-candidate/archival/archives_b_154844593.json
      label: "ESO archive and CRTS lookups"
    - path: findings/code/tic-154844593-transit-candidate/archival/archives_c_154844593.json
      label: "SIMBAD, arXiv and VizieR (Harvard mirror) lookups with controls"
    - path: findings/code/tic-154844593-transit-candidate/archival/gaia_ep_154T.csv
      label: "Gaia DR4 epoch photometry of the star (ESA archive)"
    - path: findings/code/tic-154844593-transit-candidate/archival/gaia_ep_154N.csv
      label: "Gaia DR4 epoch photometry of the 1.6 arcsec companion (ESA archive)"
    - path: findings/code/tic-154844593-transit-candidate/archival/stars.py
      label: "Per-star configuration"
    - path: findings/code/tic-154844593-transit-candidate/archival/01_lcget.py
      label: "MAST product list and TESSCut cutout photometry of every sector"
    - path: findings/code/tic-154844593-transit-candidate/archival/02_fit.py
      label: "Ephemeris, limb-darkened transit model (MCMC), transit times"
    - path: findings/code/tic-154844593-transit-candidate/archival/03_phasecurve.py
      label: "Phase-curve harmonics, injection control, secondary eclipse"
    - path: findings/code/tic-154844593-transit-candidate/archival/04_ground.py
      label: "Ground-survey epoch photometry folded on the ephemeris"
    - path: findings/code/tic-154844593-transit-candidate/archival/05a_irsa.py
      label: "2MASS and CatWISE rows from IRSA"
    - path: findings/code/tic-154844593-transit-candidate/archival/05_stellar.py
      label: "Stellar parameters, main-sequence comparison, dilution"
    - path: findings/code/tic-154844593-transit-candidate/archival/06_gaia_epochs.py
      label: "Gaia epoch photometry against the transit model"
    - path: findings/code/tic-154844593-transit-candidate/archival/07_archives.py
      label: "Spectroscopic archives and novelty re-check"
    - path: findings/code/tic-154844593-transit-candidate/archival/07b_eso_crts.py
      label: "ESO archive and CRTS"
    - path: findings/code/tic-154844593-transit-candidate/archival/07c_more.py
      label: "SIMBAD, arXiv, VizieR mirror with controls"
    - path: findings/code/tic-154844593-transit-candidate/archival/08_fig.py
      label: "Follow-up figure"
    - path: findings/code/tic-154844593-transit-candidate/archival/09_ground_summary.py
      label: "In-transit ground points against the model"
    - path: findings/code/tic-154844593-transit-candidate/archival/10_viewer_points.py
      label: "Phase bins shown in the plot"
    - path: findings/code/tic-154844593-transit-candidate/archival/g1.py
      label: "Gaia TAP helper and source query"
    - path: findings/code/tic-154844593-transit-candidate/archival/g3.py
      label: "Gaia DR4 table queries"
    - path: findings/code/tic-154844593-transit-candidate/archival/g5.py
      label: "Gaia epoch-photometry download"
    - path: findings/code/tic-154844593-transit-candidate/archival/lcm.py
      label: "Light-curve module of the search (copy)"
    - path: findings/code/tic-154844593-transit-candidate/archival/d9lib.py
      label: "Cutout photometry helpers (copy)"
  repo: null
  data_inputs: "TESS full-frame-image cutouts (TESSCut, MAST) and QLP light curves (MAST HLSP), sectors 2, 29, 69, 96, 106; TIC 8.2; Gaia DR3 and DR4 catalogues and DR4 epoch photometry (ESA archive); 2MASS and CatWISE2020 (IRSA); SkyMapper DR4; NSC DR2 (NOIRLab Astro Data Lab); all public"
credit:
  observed_by: "NASA TESS; ESA Gaia; 2MASS; WISE (CatWISE2020); SkyMapper Southern Survey; DECam (NOIRLab Source Catalog DR2)"
  measured_by: "Tim Lantin, from TESS full-frame images served by MAST TESSCut, light curves made by the MIT Quick-Look Pipeline (QLP) and Gaia DR4 epoch photometry (ESA/Gaia/DPAC)"
  found_by: "Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "TESSCut cutouts and QLP light curves of sectors 2, 29, 69, 96, 106 as held at MAST on 2026-12-10"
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
  result: "No transit, eclipse or planet-candidate entry for TIC 154844593 in any source above. VSX has no entry within 42 arcsec. Gaia DR3 has no variability flag for the star (phot_variable_flag NOT_AVAILABLE); Gaia DR4 classifies it SOLARLIKE (score 0.95), a rotational-variability class, with no period. It is not in Gaia DR3 vari_eclipsing_binary or vari_planetary_transit and has no orbital or acceleration non-single-star solution in DR3 or DR4; it is, however, listed in Gaia DR4 nss_resolved_pair with its 1.6 arcsec companion (G = 19.41, Gaia DR3), and the pair is a known bound wide binary (El-Badry, Rix & Heintz 2021, MNRAS 506, 2269: separation about 419 au, chance-alignment probability 2e-5). Corrected 2026-12-12: this sentence first said only that there was no non-single-star solution. SIMBAD has no object within 15 arcsec. Positive controls passed for every lookup that returned an answer (TOI: pi Men; Exoplanet Archive: TRAPPIST-1; TCE: pi Men against a non-existent TIC; VSX: FU Pup against an empty field; SIMBAD: FU Pup against an empty field; Gaia vari_eclipsing_binary: Gaia DR3 5570310658628027904; arXiv: TIC 470710327 against a non-existent TIC; ExoFOP target page: TOI 929). Archival follow-up, same day: the TOI, CTOI, Exoplanet Archive, SIMBAD (30 arcsec) and arXiv lookups were repeated and are still empty, each with a passing control. Gaia DR4: flagged VARIABLE (class SOLARLIKE), RUWE 1.03, no excess astrometric noise, no entry in the DR4 eclipsing-binary, planetary-transit, exoplanet-candidate or orbit tables; the star and its 1.6 arcsec companion are listed as a resolved pair (nss_resolved_pair, linear solution, 1.64 arcsec). No spectrum of the star in ESO (no science frame pointed within 1 arcmin; phase 3 holds only KiDS, VIKING, VST-ATLAS and VEXAS imaging products), Gemini, Keck, the NOIRLab archive, SDSS DR17 or DR19, LAMOST, GALAH DR3 or RAVE DR6; the ExoFOP page of the TIC lists no observations. Not checked in the archival follow-up: the main CDS VizieR TAP service (connection timed out), so LAMOST, GALAH DR3 and RAVE rest on the Harvard mirror, where each reply named its tables; GALAH DR4 (table name not found at Data Central); Gaia DR4 per-transit radial velocities (the DataLink listing timed out); the Gaia DR4 vari_summary table (query timed out); CRTS (HTTP 404); ASAS-SN Sky Patrol and ATLAS forced photometry (login or client required). Not checked: the main CDS VizieR site (unavailable) and the AAVSO VSX API (blocked by a browser challenge), so VSX rests on the Harvard VizieR mirror (catalogue version 2026-10-18), which drops its database connection intermittently: an answer was accepted only when it named the table, and the control star was matched in the same run; NASA ADS full text; papers that name the star only inside a table; candidate lists that are not in ExoFOP, SIMBAD or VizieR B/vsx."
reported_to: "not yet"
---

## Evidence

**Origin.** It was detected in the sector-96 run of the K/M-dwarf box-least-squares search run for this project (rules in `search_CRITERIA.txt` in this finding's code folder) (S/N 10.6, SDE 13.3, 3 epochs) and dropped there because it failed one rule, P6: the out-of-transit fold was not flat enough (depth 2.3 times the out-of-transit range, threshold 4). This page asks whether the dip is real, on target and uncatalogued.

**Data.** TESS full-frame-image cutouts (TESSCut) of sectors 2 (2018, 30-min), 29 (2020, 10-min), 69 (2023, 200-s), 96 (2025, 200-s) and 106 (2026, 200-s). QLP has light curves for sectors 69 and 96 only. The detection used sector 96, so four of the five sectors are independent of it; sectors 2, 29 and 106 were fetched only after the signal had been seen in 69 and 96. Cutout photometry: 3x3-pixel aperture on the target pixel, per-frame background from the faintest 30 per cent of pixels of a 13x13 cutout, quality flag 0, 1-day running-median detrend, 10-minute bins, symmetric 10-sigma clip.

**The detection period tested sector by sector.** With the period fixed at the sector-96 detection value and the epoch left free (the detection ephemeris cannot be extrapolated over years), the best box in each sector is: s2: S/N 11.7 (elsewhere in phase at most 3.7, flipped flux 3.8); s29: S/N 9.2 (elsewhere in phase at most 3.0, flipped flux 3.0); s69: S/N 9.1 (elsewhere in phase at most 4.4, flipped flux 2.9); s96: S/N 10.1 (elsewhere in phase at most 3.4, flipped flux 3.9); s106: S/N 10.1 (elsewhere in phase at most 4.0, flipped flux 3.9). The epoch shifts follow one straight line, i.e. a single slightly different period.

**Joint ephemeris.** A box-least-squares fit of all sectors on a period grid of +-0.6 per cent around the detection period gives P = 5.031201 d, with joint depth S/N 20.4 against 6.6 for the same fit on sign-flipped flux. Depth at each predicted transit time with at least three points in the box:

| Epoch | Mid-transit (BTJD) | Sector | Depth (ppt) | Points in box |
|---|---|---|---|---|
| 1 | 1362.5583 | 2 | 14.81 +- 3.04 | 3 |
| 3 | 1372.6207 | 2 | 14.75 +- 3.57 | 3 |
| 146 | 2092.0824 | 29 | 12.54 +- 2.60 | 8 |
| 149 | 2107.1760 | 29 | 10.99 +- 2.09 | 7 |
| 150 | 2112.2072 | 29 | 19.36 +- 3.55 | 8 |
| 364 | 3188.8842 | 69 | 16.01 +- 3.24 | 7 |
| 366 | 3198.9466 | 69 | 9.01 +- 3.04 | 8 |
| 367 | 3203.9778 | 69 | 18.32 +- 2.37 | 8 |
| 508 | 3913.3771 | 96 | 14.27 +- 2.45 | 7 |
| 509 | 3918.4083 | 96 | 14.53 +- 2.45 | 8 |
| 511 | 3928.4707 | 96 | 13.69 +- 2.70 | 8 |
| 572 | 4235.3740 | 106 | 13.81 +- 3.71 | 8 |
| 573 | 4240.4052 | 106 | 9.83 +- 2.60 | 8 |
| 574 | 4245.4364 | 106 | 16.79 +- 2.20 | 8 |
| 576 | 4255.4988 | 106 | 11.45 +- 3.06 | 8 |
| 577 | 4260.5300 | 106 | 12.14 +- 3.34 | 8 |

16 of 16 epochs are above 2 sigma; reduced chi-square of the epoch depths about their mean is 1.09. Depth by sector (ppt): sector 2: 16.07 +- 1.51; sector 29: 14.51 +- 1.67; sector 69: 14.41 +- 1.72; sector 96: 14.19 +- 1.50; sector 106: 12.80 +- 1.35. Odd epochs 13.47 +- 0.99 ppt, even epochs 14.37 +- 0.97 ppt (0.65 sigma apart).

**No significant secondary eclipse.** At phase 0.5 the box is 1.49 +- 0.71 ppt (3-sigma upper limit 3.64 ppt); that is 2.1 sigma, and a box twice as wide gives 0.55 +- 0.49 ppt, so it is not counted as a detection, but a shallow secondary is not excluded. The deepest box anywhere between phases 0.1 and 0.9 has S/N 2.8 (largest of 161 trials; the same scan on flipped flux gives 3.0).

**Shape and duration.** A trapezoid fitted to the unbinned fold gives first-to-last-contact duration 2.25 h (2.08 to 2.36) and a flat part that is 0.66 (0.54 to 0.74) of it: flat-bottomed, not V-shaped. A central transit of a star with the TIC density (2.62 solar) would last 2.26 h; the measured duration is 1.0 of that.

**On target.** Difference images (out-of-transit minus in-transit frames) peak within about half a pixel (11 arcsec) of the target in all five sectors. Fractional flux deficit inside the 3x3 aperture in the difference image, in ppt, with the same statistic at phase 0.37 as a control in brackets: s2: 16.5 (-1.9); s29: 14.1 (1.2); s69: 16.3 (-1.8); s96: 15.9 (2.8); s106: 13.0 (1.3). Offsets of the difference-image centroid from the target: s2: 4.6 arcsec; s29: 9.6 arcsec; s69: 10.8 arcsec; s96: 8.2 arcsec; s106: 3.0 arcsec. Converted to sky coordinates with each sector's WCS and averaged over sectors, the dip centroid lies -1.1 +- 2.0 arcsec east and -2.6 +- 1.6 arcsec north of the star's own image centroid (control phase: -2.0 +- 2.9, -4.9 +- 3.7). Gaia DR3 lists one other source within 42 arcsec: G = 19.41 at 1.6 arcsec (DR3 6605089814922594944), 4.2 mag fainter than the target, with the same proper motion (22.2, -2.0 against 22.3, -1.0 mas/yr) and a parallax that agrees (4.18 +- 0.41 against 3.92 +- 0.03 mas): a bound companion, already catalogued as a wide binary by El-Badry, Rix & Heintz (2021, MNRAS 506, 2269; separation about 419 au, chance-alignment probability 2e-5). It has no Gaia colour. With 2 per cent of the target's flux in G it would need a 72 per cent eclipse to make the dip, less if it is redder than the target, as a fainter companion would be. TESS pixels (21 arcsec) cannot separate the two stars, so every statement here about the position means 'on the pair'.

**Not a rotation artefact.** The dip lasts 2.2 h and recurs on a strict linear ephemeris for 2,898 days (576 cycles); spots and flares do neither. Lomb-Scargle periods of the out-of-transit flux differ from sector to sector (s2: 7.951 d, 2.44 ppt; s29: 11.985 d, 2.26 ppt; s69: 4.368 d, 4.5 ppt; s96: 13.0 d, 5.35 ppt; s106: 7.29 d, 4.81 ppt) and none equals the orbital period. Transits that fall on the brighter half of the fitted modulation are 12.81 +- 0.92 ppt deep, those on the fainter half 15.19 +- 1.04 ppt.

**Radial velocity.** Gaia DR3 gives a mean radial velocity of -28.2 +- 6.3 km/s from 9 transits but no epoch statistics at this magnitude (G = 15.2), so it does not constrain a companion.

**Controls of the method.** The same scripts recover the known planet TOI-929 b (TOI 929.01, TIC 175532955; a signal the sector-97 search had detected and failed on its flatness rule) in every available sector, at P = 5.83011 d against the ExoFOP value 5.830149 d and 1.35 ppt against 1.31 ppt (`control_toi929_joint.txt`). They reject two other dropped signals examined in the same pass, TIC 180973424 (difference image 41 arcsec off target in eight sectors, depth growing with aperture) and TIC 119407189 (18 arcsec off target in five sectors, V-shaped, at the position of a catalogued eclipsing binary).

## Archival follow-up

Added on 2026-12-10 after the page was first staged, from public archives only. Scripts and result tables are in `findings/code/tic-154844593-transit-candidate/archival/`. The sections below this one are updated to match.

![TESS fold with transit model, transit times, Gaia DR4 epoch photometry of the star and its companion, and the star in the Gaia colour-magnitude diagram](assets/tic-154844593-transit-candidate/tic-154844593-archival.png)

**Which star: the bright one.** The first version of this page left open whether the dip is on TIC 154844593 or on its companion 1.6 arcsec away, which TESS cannot separate. Gaia separates them and Gaia DR4 publishes the epoch photometry of both: 77 field-of-view transits of the star and 60 of the companion (2014-10 to 2019-12). Folded on the ephemeris below (uncertainty at those epochs 0.07 h), two visits fall inside the transit:

| Visit (BTJD) | Cycle | Hours from mid-transit | Model dip (ppt) | Star, G (ppt below median) | Companion, G (ppt below median) |
|---|---|---|---|---|---|
| 1035.539 (2017-10) | -433 | +0.01 | 14.3 | 11.4 +- 4.9 | 21.6 +- 31.9 |
| 1080.841 (2017-11) | -424 | +0.54 | 13.6 | 18.7 +- 4.9 | -55.7 +- 31.9 |

Errors are each source's own point-to-point scatter (4.9 and 31.9 ppt), not the smaller formal errors. Against the ten other visits within 1.5 d of the first one, the star is 16.3 ppt low. The star's two points give 1.07 +- 0.25 times the model depth; a value that large occurs at 2.8 per cent of 285 random phases. The companion holds 2.0 per cent of the pair's light in G and an estimated 6.5 per cent in Ks, so it would have to dim by 23 to 70 per cent (16 to 50 times the TESS depth, at least 230 ppt) to make the signal. Its two in-transit points average 17 +- 23 ppt brighter than its median: -1.2 +- 1.6 times the model depth where at least 16 is required. A deep eclipse of the companion at these two epochs is excluded at about 10 sigma. Caveats: this rests on two visits; the companion is faint (G = 19.42) and only 1.6 arcsec from a star 50 times brighter, and if part of the flux Gaia assigns to it were the bright star's, a real eclipse would be diluted in its light curve. Its Gaia flux is what a 0.17 Msun star at the same distance should have, so large contamination is unlikely. A ground-based transit at arcsecond resolution remains the direct test.

The companion: Gaia DR4 parallax 3.57 +- 0.31 mas against 3.866 +- 0.021 for the star, M_G = 12.35, about 0.17 Msun, 425 au in projection; listed with the star in Gaia DR4 nss_resolved_pair (linear solution, 1.641 arcsec, position angle 176 deg, needing 0.11 mas of extra jitter). The pair is a known wide binary: El-Badry, Rix & Heintz (2021, MNRAS 506, 2269) list it in their Gaia EDR3 binary catalogue at about 419 au with a chance-alignment probability of 2e-5.

**Transit model: a full transit, not a grazing one.** Model: batman, quadratic limb darkening with Gaussian priors u1 = 0.28 +- 0.1 and u2 = 0.35 +- 0.1 (round values for an M dwarf in the TESS band, not taken from a table), integrated over each exposure, circular orbit. Free: mid-time, period, radius ratio k (uniform 0.01 to 1), impact parameter b (uniform 0 to 1 + k), stellar density, flux offset. Ensemble MCMC, 32 walkers, 5,000 steps, second half kept. Fitted to the 3,397 unbinned points within 0.2 d of the 18 transits.

- With the stellar density from the infrared brightness (2.68 solar, prior width 0.054 dex; next paragraph): radius ratio k = 0.111 +- 0.004, impact parameter b = 0.36 (+0.12, -0.19), a/Rs = 17.3 +- 0.7, first-to-last-contact duration 2.34 +- 0.06 h, model depth at mid-transit 14.6 ppt. For a 0.604 +- 0.024 Rsun star the companion radius is 0.65 +- 0.03 Rjup (0.020 from the fit, the rest from the stellar radius). The companion star's light is not removed in this fit; the dilution-corrected value, 0.67 +- 0.04 Rjup, is in the depth paragraph below.
- With the density left free (uniform in its logarithm): k = 0.113 +- 0.005, b = 0.46 (0.16 to 0.67), density 2.4 solar (1.5 to 3.2), in agreement with the star's own.
- No posterior sample is grazing. The best grazing fit (b = 0.90, k = 0.15) is worse by delta chi-square 10 with the density free and 94 with the stellar density.

**Depth: reconciling independent reductions.** Added 2026-12-12. An outside check by Gilang Adam (@bO-05) with the VULTUR vetting stack (Skydex entry `tic-154844593-vultur-confirmation`) measured about 5.5 ppt from the QLP light curves of sectors 69 and 96, far below this page's 14 ppt. We reproduced that number (5.3 ppt, z 2.8 against VULTUR's 5.5 ppt, z 3.1) by using QLP SAP flux with the cadences QLP flags for scattered light kept (in-transit windows of epoch -4 in sector 69 and epochs 138 and 141 in sector 96, where the background is several times nominal) and a full-width median box. With the QLP-flagged cadences masked and the depth measured as the amplitude of a fixed-shape limb-darkened transit model, QLP gives 12 to 14 ppt (sectors 69 and 96 jointly: 12.2 ppt detrended, 12.8 ppt SAP, against 13.7 ppt from our cutouts, each +- 1.1). Per-sector model depths from the TESSCut 3x3 photometry: 16.0 +- 1.4 (s2), 15.1 +- 2.2 (s29), 15.0 +- 1.9 (s69), 12.5 +- 1.7 (s96) and 13.9 +- 1.2 ppt (s106); chi-square 3.0 for 4 degrees of freedom, so the sectors agree; weighted mean 14.42 +- 0.70 ppt. The companion and other field stars add 3 to 5 per cent of the light in the 3x3 aperture (TIC sources within 2.5 arcmin, PRF from sectors 2 and 29); correcting by 1.05 +- 0.02 gives 15.2 +- 0.9 ppt on the star, radius ratio k = 0.114 +- 0.0045 and, for R* = 0.604 +- 0.024 Rsun, Rp = 0.67 +- 0.04 Rjup (7.5 Rearth). Kishore Hariharan (@khariha) independently found 11 to 14 ppt in sectors 2, 29 and 69 (Skydex follow-up `independent-recovery`). Folding on the sector-96 detection ephemeris instead of the final one misplaces sector 69 by 6 h and sector 2 by 21 h and gives only 3 to 5 ppt (see Reproduce).

**Ephemeris.** P = 5.0311818 +- 0.0000059 d, mid-transit BTJD 3214.0397 +- 0.0012 (last observed epoch BTJD 4260.5255 +- 0.0017). The box-search values on the first version of this page (5.031201 d, last epoch 4260.5301) differ by 3.3 s per cycle and 6.6 min, inside the half-width quoted there; the model values replace them. The 18 individual mid-times scatter by 5.4 min rms about the linear ephemeris (chi-square 5.7 for 16 degrees of freedom): no transit-timing variation. Odd minus even epochs: 0.1 +- 3.2 min. If the true period were twice 5.03 d with two equal eclipses, the 10.06 d orbit would have to be circular to |e cos w| < 0.001 (3 sigma).

**Host star.** Gaia DR4: parallax 3.866 +- 0.021 mas (258.7 pc), G = 15.17, BP - RP = 1.99, RUWE 1.03, no excess astrometric noise. 2MASS Ks = 12.036 for both stars; with the companion removed M_Ks = 5.04: 0.591 +- 0.018 Msun (Mann et al. 2019) and 0.604 +- 0.024 Rsun (Mann et al. 2015), density 2.68 solar; TIC 8.2 has 0.61 Rsun and 0.60 Msun. M_G = 8.13 is 0.33 mag brighter than the median of 391 Gaia DR3 stars within 50 pc of the same colour (brighter than 94 per cent of them): on the bright edge of the main sequence but inside it.

**Companion mass: no useful limit.** The phase-curve fit (ellipsoidal, beaming and reflection terms per sector, red-noise-inflated errors, injected 0.5 ppt signal recovered at 0.50) gives beaming -0.6 +- 0.8 ppt and ellipsoidal -0.05 +- 0.27 ppt; the 3-sigma limits (2.4 and 0.8 ppt) correspond to more than 2 Msun and exclude nothing. Secondary eclipse on the new ephemeris: 0.7 +- 0.6 ppt at phase 0.5 (3-sigma limit 2.5 ppt); deepest box between phases 0.3 and 0.7 S/N 2.7 against 4.0 on flipped flux. For a full eclipse on a circular orbit that is a surface-brightness ratio below 0.17 in the TESS band, a companion cooler than about 2,800 K (black bodies at 0.8 micron), i.e. below about 0.11 Msun if it is a star. Gaia DR4 radial velocity: -28.3 +- 2.4 km/s from 28 transits (DR3: -28.2 +- 6.3 from 9); the DR4 summary statistics (13 transits in the robust estimate, interquartile range 31 km/s, mean per-transit error 13.9 km/s) are too coarse to detect a companion below about 0.3 Msun (40 km/s). No Gaia orbit solution. No spectrum of the star in any archive checked (list in the known-object check).

**Other photometry.** SkyMapper DR4: 111 epochs in u, v, g, r, i, z (2014 to 2021); one pair of exposures falls in transit (MJD 58638.75, 0.67 h before mid-transit): r is 48 +- 16 ppt and z 17 +- 10 ppt below their medians where the model predicts 13. Both are low, r by more than expected (2.2 sigma); one visit, both stars together, not counted for or against a colour dependence. Gaia BP and RP at the in-transit visits: BP 49 +- 14 ppt (one point), RP 22 and 28 +- 13 ppt. No usable constraint on colour. NOIRLab Source Catalog DR2: 9 measurements, none in transit. Pan-STARRS1 DR2: no detections (the star is at the southern edge of the survey). ZTF: outside the footprint. SuperWASP: no light curve. VHS DR5: no detection table entry; the ESO archive holds only imaging catalogues (KiDS, VIKING, VST-ATLAS), no NGTS product. Not checked: ATLAS forced photometry (login), ASAS-SN Sky Patrol (client required; star near its faint limit), CRTS (service returned HTTP 404). MAST also holds GSFC-ELEANOR-LITE, T16 and TARS light curves, other reductions of the same pixels, not used.

**Controls of this follow-up.** The cutout photometry recovers the page's own per-sector signal (S/N 11.0, 9.9, 11.3, 9.3, 10.3). The MCMC is started from every impact parameter that fits within delta chi-square 4, so the grazing family is sampled and rejected by the data. The phase-curve fit recovers an injected signal. The Gaia dips are compared with random phases, and the companion's light curve is the control for the star's. Each catalogue lookup was run with a control that must match, and a failed lookup is listed as not checked.

**Credits for this section.** ESA Gaia and the Gaia DPAC (DR3, DR4); El-Badry, Rix & Heintz (2021, MNRAS 506, 2269) for the wide-binary identification of the pair; Gilang Adam (@bO-05, VULTUR) and Kishore Hariharan (@khariha) for the independent depth measurements reconciled above; the Two Micron All Sky Survey; CatWISE2020; the SkyMapper Southern Survey DR4; the NOIRLab Source Catalog DR2 and the Astro Data Lab; the VISTA Hemisphere Survey; SuperWASP through the NASA Exoplanet Archive; MAST and TESSCut; ExoFOP-TESS; SIMBAD and VizieR (CDS, Harvard mirrors); the ESO, Gemini, Keck and NOIRLab archives; SDSS SkyServer; batman (Kreidberg 2015); the mass and radius relations of Mann et al. (2015, 2019).

## Measured

Period 5.0311818 +- 0.0000059 d; mid-transit BTJD 3214.0397 +- 0.0012 + n x P (last observed epoch n = 208, BTJD 4260.5255); box depth 13.97 +- 0.70 ppt (S/N 19.8, 16 epochs with at least three points in the box, scatter 7.6 ppt per 10-minute bin); trapezoid depth 12.63 ppt and duration 2.25 h; transit model: radius ratio 0.111 +- 0.004, impact parameter 0.36, duration 2.34 +- 0.06 h. Gaia DR4 G-band dips of the star at the two in-transit visits: 11.4 +- 4.9 and 18.7 +- 4.9 ppt. Host: Tmag 14.18, Gaia DR4 G 15.17, parallax 3.866 +- 0.021 mas, RUWE 1.03, no Gaia orbit solution, Gaia DR4 radial velocity -28.3 +- 2.4 km/s. TIC 8.2 gives Teff 3780 K, radius 0.61 Rsun and mass 0.60 Msun; from M_Ks, 0.60 Rsun and 0.59 Msun.

Catalogue notes: NED lists the WISE source at this position (WISEA J230347.50-300812.0) under its default extragalactic class; the Gaia parallax (3.92 mas) shows it is the star. The ExoFOP page of the TIC has no planet parameters, files or observations.

## Inferred

- The dip is on TIC 154844593 itself, not on its 1.6 arcsec companion (Gaia DR4 epoch photometry, two visits).
- After correcting the depth for the companion star's and field light, the transiting body is 0.67 +- 0.04 Jupiter radii (7.5 Earth radii); the uncorrected fit gives 0.65 +- 0.03. Giant planets, brown dwarfs and the smallest stars all have about this radius, so photometry alone cannot tell them apart.
- The transit is full, not grazing (impact parameter 0.36), and its shape gives a stellar density that agrees with the star's own.

## Unexcluded false-positive scenarios

- **A brown dwarf or very-low-mass star on the target.** Same radius as a giant planet. The secondary-eclipse limit (2.5 ppt, 3 sigma, on the new ephemeris) disfavours a hydrogen-burning companion above about 0.11 Msun on a circular orbit; a brown dwarf, a star at the bottom of the main sequence, or a small star on an eccentric orbit are not excluded. The phase curve and the Gaia velocity scatter give no useful mass limit. No usable radial velocities exist.
- **The dip is on the 1.6 arcsec companion**, not on the brighter star: now disfavoured. That star would have to be eclipsed by 23 to 70 per cent, and its Gaia DR4 light curve shows no dip at the two visits in transit (limit about 10 sigma), while the bright star's does. It rests on two Gaia visits of a faint source beside a bright one; a single ground-based transit at arcsecond resolution would settle it.
- **Unresolved blend inside about 1 arcsec** that Gaia does not list. RUWE is 0.97 and 2 per cent of Gaia's images are multi-peaked.
- **Hierarchical or diluted eclipsing binary**: a fainter eclipsing pair bound to the target would be diluted to a shallow, possibly flat-bottomed dip.
- **Twice the period** with equal primary and secondary eclipses is not excluded by odd and even depths that agree. It would need a circular orbit (|e cos w| < 0.001), and the flat bottom argues against two similar stars, which would graze.
- **Dilution**: the depth is now corrected for the companion and field light in the aperture (x 1.05 +- 0.02, depth paragraph); a further unresolved source would make the radius larger.

## Confidence

High that a 1.4 per cent, flat-bottomed dip repeats every 5.031 d on this pair of stars: 16 of 16 covered epochs show it, in five sectors spanning eight years, four of which the detection never used, each at S/N 9 to 12 by itself, and the pixels place it within a few arcsec of the target. The archival follow-up answered the main open question of the first version: Gaia DR4 epoch photometry puts the dip on the bright star and not on its faint companion 1.6 arcsec away (two in-transit visits; the companion shows no eclipse). The limb-darkened fit excludes a grazing eclipse and returns the star's own density. Moderate that the transiting object is a planet: its radius (0.65 Jupiter radii) is that of a giant planet, a brown dwarf or a very small star, the photometry gives no mass limit, and only radial velocities can tell. This is a judgment, not a computed probability.

## Left out

- The transit model assumes a circular orbit and fixed-width limb-darkening priors.
- Gaia DR4 per-transit radial velocities were not retrieved (the DataLink listing timed out); only their summary statistics were used.
- The light curves and transit fit are not corrected for dilution; the correction (x 1.05 +- 0.02) is applied to the depth and radius afterwards (depth paragraph).
- The sector-96 search output available here lists real-flux detections only, so the number of sign-flipped detections failing only the flatness rule is not known for this sector (in sector 97 it was 6 against 3 real). The candidate rests on the four other sectors, not on that selection.
- No calibrated injection test of the centroid was made for this star; the per-sector control-phase centroids are given instead.
- Other sector-96 leads examined in the same pass (one known TOI, three rejected, one left as a lead) are in `rejected_leads.csv`.

## Open questions

- Radial velocities: a few spectra would separate a planet from a stellar or brown-dwarf companion.
- A ground-based transit at arcsecond resolution would confirm directly that the dip is on the bright star. Predicted mid-transit times: BTJD 4260.5255 + n x 5.0311818 (uncertainty 0.0017 d, growing by 0.5 s per cycle); first-to-last contact 2.3 h.
- Does the depth change with wavelength? The single SkyMapper visit and the Gaia BP and RP points are too imprecise to say.

## Reproduce

Code is in `findings/code/tic-154844593-transit-candidate/`. The reproduce command passes P = 5.032955914387186 d and T0 = BTJD 3913.3748: that is the sector-96 detection ephemeris, used for the per-sector vetting with the epoch left free in each sector. To fold all sectors together use the final ephemeris, P = 5.0311818 d, T0 = BTJD 3214.0397; folding every sector on the detection ephemeris misplaces the early sectors by hours and gives a much shallower dip. The scripts fetch everything from public archives. `lcm.py`, `tap.py` and `08_novelty.py` are the light-curve, TAP and catalogue-check modules of that K/M-dwarf search, reused unchanged; its rules, written before any light curve was fetched and with every later amendment and its time, are in `search_CRITERIA.txt`.

This vetting was done after the detection was known, so its choices (aperture, detrending window, period grid) were not fixed in advance; the checks that could have failed are the sectors the detection never used, the sign-flipped control, the control-phase difference image and the positive and negative control stars.

The archival follow-up is in `archival/` under the same directory: `01_lcget.py`, `05a_irsa.py`, `05_stellar.py`, `02_fit.py 154844593 5000`, `03_phasecurve.py 154844593`, `g5.py` (Gaia epoch photometry), `06_gaia_epochs.py 154844593`, `04_ground.py 154844593`, `09_ground_summary.py 154844593`, `07_archives.py`, `07b_eso_crts.py`, `07c_more.py`, `08_fig.py`. They need numpy, scipy, astropy, astroquery, requests, matplotlib and batman-package, and expect `lc/` and `gaia/` subdirectories for downloads. These steps were chosen after the signal was known.

Produced with AI assistance: the vetting, figure and catalogue checks were written and run by Claude Code (Anthropic) under Tim Lantin's direction.

## Corrections

- 2026-12-12: corrected after a novelty audit: the known-object check now says the star is in Gaia DR4 nss_resolved_pair with its 1.6 arcsec companion, a known wide binary (El-Badry, Rix & Heintz 2021); added a paragraph reconciling the depth with the VULTUR (G. Adam) and K. Hariharan reductions, with the radius corrected for dilution to 0.67 +- 0.04 Rjup; noted that the reproduce command's ephemeris is the sector-96 detection ephemeris.
