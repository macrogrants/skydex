---
id: tic-201816114-transit-candidate
name: TIC 201816114 eclipsing companion candidate
batch_count: null
short_description: "Eclipsing companion candidate: a grazing 2 per cent eclipse every 10.848 d on an M dwarf, 13 seen in five TESS sectors"
claim: "TIC 201816114 is an eclipsing companion candidate: an M dwarf with a V-shaped, grazing eclipse of about 20 ppt every 10.848452 d, seen 13 times in TESS sectors 29, 30, 69, 96 and 97 (2020 to 2025), by a companion of about 1.9 Rjup (1.3 to 2.9, at least 0.9, no upper limit from the photometry), most likely a low-mass star or a brown dwarf. A grazing giant planet is not excluded but is not favoured. Three facts set this reading: the transit model is grazing in every sample (impact parameter 1.18; the best non-grazing fit is worse by delta chi-square 28); the host is 1.44 mag above the main sequence with Gaia DR4 RUWE 1.54, so it may be an unresolved multiple; and Gaia DR4 flags the star VARIABLE (short timescale), which the search's own rule would have dropped had the flag been read. The eclipse is centred on the star in difference images and is absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD and Gaia eclipsing-binary lists checked on 2026-12-10. Which star of the 1.1 arcsec pair is eclipsed is not determined."
claim_type: new discovery
status: candidate
kind: eclipsing-binary-candidate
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
  figure: findings/assets/tic-201816114-transit-candidate/tic-201816114.png
  figure_caption: "Left: QLP sectors 96 and 97 folded on the period. Middle: the eclipse. Right: sector-97 difference image (out of eclipse minus in eclipse); + target, x centroid."
coords:
  ra_deg: 36.783221
  dec_deg: -54.415871
  epoch_mjd: 57388.0
identifiers:
  - "TIC 201816114"
  - "Gaia DR3 4743048520888926336"
summary_rows:
  - label: what it is
    value: "eclipsing companion candidate: grazing eclipse by a companion of about 1.9 Rjup"
    dim: "most likely a low-mass star or brown dwarf; a grazing giant planet is not excluded but not favoured"
  - label: period
    value: "10.848452 d"
    dim: "+- 0.000012 d (model fit to 13 eclipses over 5.2 years)"
  - label: mid-eclipse
    value: "BTJD 3984.4850"
    dim: "+- 0.0013 d; last observed eclipse. Reference epoch BTJD 3192.5480 +- 0.0010"
  - label: depth
    value: "19.9 ppt box depth; 22 ppt at mid-eclipse in the model"
    dim: "+- 1.2 ppt; not corrected for the neighbour, which adds 11 to 18 per cent of the light"
  - label: duration
    value: "1.79 h first to last contact"
    dim: "+- 0.07 h, model; the box search gave 1.08 h"
  - label: eclipses seen
    value: "13 in five sectors"
    dim: "sectors 29, 30, 69, 96, 97; not recovered in the 30-minute data of sector 2"
  - label: geometry
    value: "grazing: impact parameter 1.18 (+0.20, -0.14), radius ratio 0.39 (+0.18, -0.12)"
    dim: "best non-grazing fit worse by delta chi-square 28, for the M_Ks stellar density"
  - label: companion size if on target
    value: "1.9 Rjup (1.3 to 2.9); at least 0.9 Rjup"
    dim: "grazing, so the photometry gives no upper limit"
  - label: host
    value: "Tmag 14.26, Teff 3431 K (TIC 8.2); 1.44 mag above the main sequence, Gaia DR4 RUWE 1.54"
    dim: "possible unresolved multiple; 0.52 Rsun and 0.52 Msun from M_Ks only if single"
  - label: Gaia DR4 variability flag
    value: "VARIABLE, short timescale; no period, eclipse or transit class"
    dim: "the search's drop rule was not applied to this flag: a pipeline lapse, see below"
  - label: secondary eclipse
    value: "none: below 2.3 ppt (3 sigma) at phase 0.5"
  - label: which star
    value: "not determined"
    dim: "no Gaia DR4 epoch of the target (103) or the 1.1 arcsec neighbour (64) falls in eclipse"
  - label: difference image
    value: "on target: 9.7 arcsec (sector 96), 13.4 arcsec (sector 97)"
  - label: status
    value: "eclipsing companion candidate; companion mass unmeasured"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 10.848452 d), zoomed to +-6 h around the eclipse"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 201816114 - TESS sectors 29, 30, 69, 96, 97 (cutout photometry), 20-minute bins (mean, standard error) within 6 h of mid-eclipse"
        points: [[-0.0224, 3.39, 1.43], [-0.02112, -1.69, 1.58], [-0.01984, 1.35, 1.81], [-0.01856, 2.81, 1.93], [-0.01728, 1.53, 1.9], [-0.016, -2.23, 1.89], [-0.01472, 4.72, 2.0], [-0.01344, -0.06, 1.65], [-0.01216, -2.59, 1.5], [-0.01088, 3.61, 1.66], [-0.0096, 3.51, 1.55], [-0.00832, -0.41, 1.82], [-0.00704, 2.37, 1.64], [-0.00576, 0.85, 1.69], [-0.00448, -0.31, 1.5], [-0.0032, 0.92, 1.83], [-0.00192, -11.22, 1.97], [-0.00064, -20.43, 1.45], [0.00064, -21.72, 1.82], [0.00192, -8.82, 1.63], [0.0032, -0.54, 1.64], [0.00448, 0.65, 1.63], [0.00576, 2.36, 1.58], [0.00704, 0.66, 1.6], [0.00832, 2.72, 1.67], [0.0096, 0.03, 1.6], [0.01088, 0.06, 1.48], [0.01216, -2.68, 1.37], [0.01344, -1.99, 1.47], [0.01472, 2.06, 1.74], [0.016, 2.99, 1.77], [0.01728, 1.43, 1.74], [0.01856, -0.5, 1.81], [0.01984, 5.35, 1.97], [0.02112, -2.67, 1.95], [0.0224, -1.53, 1.91]]
reproduce:
  command: "python3 findings/code/tic-201816114-transit-candidate/03_search.py 3 && python3 findings/code/tic-201816114-transit-candidate/04_select.py && python3 findings/code/tic-201816114-transit-candidate/05_vet.py planetlike.csv && python3 findings/code/tic-201816114-transit-candidate/06_novelty.py vet.csv && python3 findings/code/tic-201816114-transit-candidate/08_candidate.py 201816114 96,97 cand"
  files:
    - path: findings/code/tic-201816114-transit-candidate/CRITERIA.txt
      label: "Search, planet-like and vetting rules, written before any light curve was fetched, with every later amendment and its time"
    - path: findings/code/tic-201816114-transit-candidate/candidate.json
      label: "Every number on this page"
    - path: findings/code/tic-201816114-transit-candidate/epochs.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/tic-201816114-transit-candidate/fold.csv
      label: "Unbinned points within six durations of mid-transit"
    - path: findings/code/tic-201816114-transit-candidate/summary_s97.json
      label: "Sector 97 counts: real, control, recovery (run still in progress when staged)"
    - path: findings/code/tic-201816114-transit-candidate/summary_s96.json
      label: "Sector 96 counts: real, control, recovery (complete)"
    - path: findings/code/tic-201816114-transit-candidate/recovery_s97.csv
      label: "Blind recovery of known transiting planets and TOIs, sector 97"
    - path: findings/code/tic-201816114-transit-candidate/recovery_s96.csv
      label: "Blind recovery, sector 96"
    - path: findings/code/tic-201816114-transit-candidate/vetted_s97.csv
      label: "All planet-like signals of sector 97 with vetting results"
    - path: findings/code/tic-201816114-transit-candidate/novelty_s97.csv
      label: "Catalogue lookups for the same signals"
    - path: findings/code/tic-201816114-transit-candidate/novelty_controls.json
      label: "Positive and negative controls of each lookup"
    - path: findings/code/tic-201816114-transit-candidate/01_sample.py
      label: "K/M-dwarf sample from the MAST CTL"
    - path: findings/code/tic-201816114-transit-candidate/02_sysmask.py
      label: "Per-camera systematics time mask"
    - path: findings/code/tic-201816114-transit-candidate/lcm.py
      label: "Light-curve reading, detrending, BLS and statistics"
    - path: findings/code/tic-201816114-transit-candidate/03_search.py
      label: "Streamed search, real and sign-flipped"
    - path: findings/code/tic-201816114-transit-candidate/04_select.py
      label: "Detection and planet-like rules, blind recovery"
    - path: findings/code/tic-201816114-transit-candidate/05_vet.py
      label: "Difference image, Gaia neighbours, second sector"
    - path: findings/code/tic-201816114-transit-candidate/06_novelty.py
      label: "Catalogue checks"
    - path: findings/code/tic-201816114-transit-candidate/07_figs.py
      label: "Figure"
    - path: findings/code/tic-201816114-transit-candidate/08_candidate.py
      label: "Joint two-sector ephemeris and per-epoch depths"
    - path: findings/code/tic-201816114-transit-candidate/09_make_finding.py
      label: "Writes this page"
    - path: findings/code/tic-201816114-transit-candidate/tap.py
      label: "TAP helper"
    - path: findings/code/tic-201816114-transit-candidate/archival/fit_201816114.json
      label: "Archival follow-up: per-sector recovery, ephemeris, transit-model posteriors, impact-parameter grid, transit times"
    - path: findings/code/tic-201816114-transit-candidate/archival/phasecurve_201816114.json
      label: "Archival follow-up: phase-curve harmonics per sector and secondary-eclipse limits"
    - path: findings/code/tic-201816114-transit-candidate/archival/stellar_201816114.json
      label: "Archival follow-up: stellar parameters from Gaia DR4 and 2MASS, main-sequence comparison, dilution"
    - path: findings/code/tic-201816114-transit-candidate/archival/gaia_epochs_201816114.json
      label: "Archival follow-up: Gaia DR4 epoch photometry of target and neighbour folded on the ephemeris"
    - path: findings/code/tic-201816114-transit-candidate/archival/gaia_ep_201T.csv
      label: "Gaia DR4 epoch photometry of the target (ESA archive)"
    - path: findings/code/tic-201816114-transit-candidate/archival/gaia_ep_201N.csv
      label: "Gaia DR4 epoch photometry of the 1.1 arcsec neighbour (ESA archive)"
    - path: findings/code/tic-201816114-transit-candidate/archival/gaia_dr4_rows.txt
      label: "Gaia DR3 and DR4 rows of target and neighbour from every table queried"
    - path: findings/code/tic-201816114-transit-candidate/archival/ground_201816114.json
      label: "Archival follow-up: NSC DR2, SkyMapper DR4, VHS and SuperWASP epochs with transit phases"
    - path: findings/code/tic-201816114-transit-candidate/archival/archives_201816114.json
      label: "Archival follow-up: spectroscopic archives and same-day novelty re-check"
    - path: findings/code/tic-201816114-transit-candidate/archival/archives_b_201816114.json
      label: "ESO archive and CRTS lookups"
    - path: findings/code/tic-201816114-transit-candidate/archival/archives_c_201816114.json
      label: "SIMBAD, arXiv and VizieR (Harvard mirror) lookups with controls"
    - path: findings/code/tic-201816114-transit-candidate/archival/stars.py
      label: "Per-star configuration"
    - path: findings/code/tic-201816114-transit-candidate/archival/01_lcget.py
      label: "MAST product list, QLP files and TESSCut cutout photometry of every sector"
    - path: findings/code/tic-201816114-transit-candidate/archival/02_fit.py
      label: "Per-sector recovery, ephemeris, limb-darkened transit model (MCMC), transit times"
    - path: findings/code/tic-201816114-transit-candidate/archival/03_phasecurve.py
      label: "Phase-curve harmonics, injection control, secondary eclipse"
    - path: findings/code/tic-201816114-transit-candidate/archival/04_ground.py
      label: "Ground-survey epoch photometry folded on the ephemeris"
    - path: findings/code/tic-201816114-transit-candidate/archival/05a_irsa.py
      label: "2MASS and CatWISE rows from IRSA"
    - path: findings/code/tic-201816114-transit-candidate/archival/05_stellar.py
      label: "Stellar parameters, main-sequence comparison, dilution"
    - path: findings/code/tic-201816114-transit-candidate/archival/06_gaia_epochs.py
      label: "Gaia epoch photometry of target and neighbour against the transit model"
    - path: findings/code/tic-201816114-transit-candidate/archival/07_archives.py
      label: "Spectroscopic archives and novelty re-check"
    - path: findings/code/tic-201816114-transit-candidate/archival/07b_eso_crts.py
      label: "ESO archive and CRTS"
    - path: findings/code/tic-201816114-transit-candidate/archival/07c_more.py
      label: "SIMBAD, arXiv, VizieR mirror with controls"
    - path: findings/code/tic-201816114-transit-candidate/archival/08_fig.py
      label: "Follow-up figure"
    - path: findings/code/tic-201816114-transit-candidate/archival/09_ground_summary.py
      label: "In-transit ground points against the model"
    - path: findings/code/tic-201816114-transit-candidate/archival/10_viewer_points.py
      label: "Phase bins shown in the plot"
    - path: findings/code/tic-201816114-transit-candidate/archival/g1.py
      label: "Gaia TAP helper and source query"
    - path: findings/code/tic-201816114-transit-candidate/archival/g3.py
      label: "Gaia DR4 table queries"
    - path: findings/code/tic-201816114-transit-candidate/archival/g5.py
      label: "Gaia epoch-photometry download"
    - path: findings/code/tic-201816114-transit-candidate/archival/lcm.py
      label: "Light-curve module of the search (copy)"
    - path: findings/code/tic-201816114-transit-candidate/archival/d9lib.py
      label: "Cutout photometry helpers of the dropped-signal vetting (copy)"
  repo: null
  data_inputs: "TESS QLP light curves (sectors 69, 96, 97) and TESSCut FFI cutouts (sectors 2, 3, 29, 30, 69, 96, 97) from MAST; TIC 8.2 CTL (MAST); Gaia DR3 and DR4 catalogues and DR4 epoch photometry (ESA archive); 2MASS and CatWISE2020 (IRSA); NSC DR2 and VHS DR5 (NOIRLab Astro Data Lab); SkyMapper DR4; SuperWASP (NASA Exoplanet Archive); all public"
credit:
  observed_by: "NASA TESS; ESA Gaia; 2MASS; WISE (CatWISE2020); DECam (NOIRLab Source Catalog DR2); SkyMapper Southern Survey; VISTA Hemisphere Survey"
  measured_by: "Tim Lantin, from TESS full-frame images served by MAST TESSCut, light curves made by the MIT Quick-Look Pipeline (QLP), and Gaia DR4 epoch photometry (ESA/Gaia/DPAC)"
  found_by: "Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 69, 96, 97 and TESSCut cutouts of sectors 2, 3, 29, 30, 69, 96, 97 as held at MAST on 2026-12-10; Gaia DR4"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-10"
  sources:
    - "ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), by TIC and within 42 arcsec; read only"
    - "NASA Exoplanet Archive pscomppars, by TIC and within 42 arcsec"
    - "MAST TESS TCE list for the TIC (exo.mast dvdata)"
    - "AAVSO VSX through VizieR (Harvard mirror), 20 arcsec"
    - "SIMBAD (CfA mirror), 15 arcsec: object types and titles of linked papers"
    - "Gaia DR3 vari_classifier_result and phot_variable_flag; Gaia DR4 vari_classifier_result and nss_two_body_orbit"
    - "arXiv title and abstract search for the TIC identifier"
    - "Skydex findings and pull requests"
    - "Re-check between 17:54 and 18:10 UTC: ExoFOP TOI (8,183 rows) and CTOI (5,139 rows) tables and the ExoFOP target page; NASA Exoplanet Archive pscomppars; SIMBAD (CfA mirror, 30 arcsec, control pi Men); arXiv (control TIC 470710327, negative control); VSX through the Harvard VizieR mirror (reply named B/vsx/vsx)"
    - "Gaia DR4 gaia_source flags and the tables vari_classifier_result, vari_eclipsing_binary, vari_planetary_transit, vari_rotation_modulation, vari_short_timescale, vari_flaring_star, vari_compact_companion, nss_two_body_orbit, nss_acceleration_astro, nss_non_linear_spectro, nss_resolved_pair, nss_multiplicity, nss_vim_fl, rvs_two_body_orbit, bh_two_body_orbit, gaia_exoplanet_candidates"
    - "Spectroscopic archives by position: ESO (raw and phase 3), Gemini, NOIRLab Astro Data Archive, SDSS DR17 and DR19 (apogeeStar, SpecObjAll), LAMOST, GALAH DR3 and RAVE DR6 (Harvard VizieR mirror), Gaia DR4 RVS tables"
  result: "No entry for TIC 201816114 or within the search radius in the TOI, CTOI, Exoplanet Archive, TCE, VSX, SIMBAD and arXiv lookups, at the first check and again between 17:54 and 18:10 UTC; each of those lookups' positive control passed. Gaia: the DR3 lookups and the DR4 classifier table give no class, but the Gaia DR4 main table flags the star VARIABLE (score 0.98, best class S, short timescale; vari_short_timescale amplitude estimate 0.086 mag from 103 transits). That is a variability flag without period, eclipse or transit: the star is not in the DR4 eclipsing-binary, planetary-transit, rotation, flare, exoplanet-candidate or orbit tables. DR4 lists the target and its 1.1 arcsec neighbour as a resolved pair (nss_resolved_pair, linear solution, 1.07 arcsec, 225 au). Spectroscopic archives: no spectrum of this star in ESO (no science frame pointed within 1 arcmin; phase 3 holds only VHS and VEXAS imaging products), Gemini, the NOIRLab archive, SDSS DR17 or DR19, LAMOST, GALAH DR3 or RAVE DR6; the ExoFOP page of the TIC lists no observations. Skydex: no finding and no pull request, open or closed, names the TIC. Not checked: NASA ADS full text (no API key); the repository checker's OpenAlex lookup (rate-limited, HTTP 429); the main CDS VizieR TAP service (connection timed out), so LAMOST, GALAH and RAVE rest on the Harvard mirror, where each reply named its tables; GALAH DR4 (table name not found at Data Central); Gaia DR4 per-transit radial velocities (the DataLink listing timed out four times); the Gaia DR4 vari_summary table (query timed out); CRTS (HTTP 404); ASAS-SN Sky Patrol and ATLAS forced photometry (login or client required); Keck (Dec -54 is not observable); papers that name the star only inside a table."
reported_to: "not yet"
---

## What this is

An eclipsing companion candidate, not a planet claim. A dip of about 2 per cent recurs every 10.848452 d on this M dwarf: 13 eclipses in five TESS sectors over 5.2 years, on a strict linear ephemeris, centred on the star in difference images, and not catalogued anywhere checked. It was found by a search for transiting planets and was first staged as one. Three facts from the archival follow-up changed the reading:

1. **The fit is grazing.** With the stellar density the star's infrared brightness implies, every posterior sample of a limb-darkened model is grazing (impact parameter 1.18; the best non-grazing fit is worse by delta chi-square 28). The companion's radius is then 1.9 Rjup (1.3 to 2.9), at least 0.9 Rjup, with no upper limit from the photometry. Most of that range is stellar.
2. **The host is not an ordinary single M dwarf.** It is 1.44 mag brighter than main-sequence stars of its colour and Gaia DR4 gives RUWE 1.54. It may be an unresolved multiple, in which case the eclipse is deeper than it looks on one of the components.
3. **Gaia DR4 flags the star VARIABLE (short timescale).** The search's own rule drops stars with a Gaia variability flag. The search's catalogue script read the Gaia DR3 flag and the DR4 classifier table, where this star has no class, but not the DR4 main-table flag, so the rule was not applied. This is a lapse of the pipeline and is disclosed here: under the rule as written, this star would have been dropped before it was ever vetted. The flag carries no period and no eclipse or transit class, so the eclipse itself is still uncatalogued.

The companion is most likely a low-mass star or a brown dwarf. A grazing giant planet is not excluded but is not favoured. Radial velocities would settle it: a stellar companion moves the star by tens of km/s, a brown dwarf by a few km/s, a planet by less than 1 km/s. High-resolution imaging would show whether the host is an unresolved pair and which star of the 1.1 arcsec pair is eclipsed.

Words: the search and its rule files call a signal "planet-like" when it passes the search's shape rules; that is the name of a rule set, not a statement about this object. "Transit" in the older parts of this page means the same event as "eclipse".

## Evidence

**Search.** A box-least-squares search of TESS QLP light curves of K and M dwarfs (TIC Teff < 4500 K, radius < 0.75 Rsun), with rules written down before any light curve was fetched (`CRITERIA.txt`). Sector 97: 26,131 stars searched so far, brightest first (the run was still going when this was staged). Sector 96: 55,945 stars, complete. TIC 201816114 was detected in sector 97 with S/N 10.7 and SDE 25.0 at P = 10.850 d.

**Six transits in two sectors.** The sector-97 ephemeris was then applied to the sector-96 light curve of the same star, which the sector-97 search never used. Dips appear at both predicted times in sector 96. A joint fit of the two sectors gives P = 10.8490 d. Depth at each predicted transit time:

| Epoch | Mid-transit (BTJD) | Sector | Depth (ppt) | Points in box |
|---|---|---|---|---|
| 0 | 3919.3931 | 96 | 20.43 +- 2.17 | 5 |
| 1 | 3930.2421 | 96 | 16.0 +- 3.26 | 5 |
| 2 | 3941.0912 | 97 | 15.95 +- 3.04 | 6 |
| 3 | 3951.9402 | 97 | 23.9 +- 2.66 | 5 |
| 4 | 3962.7892 | gap | no data | 0 |
| 5 | 3973.6382 | 97 | 22.83 +- 3.85 | 5 |
| 6 | 3984.4873 | 97 | 20.63 +- 2.72 | 5 |

Odd epochs 21.0 +- 2.1 ppt, even epochs 18.8 +- 1.4 ppt. At half the period the box is -2.5 +- 1.8 ppt, so the period is not double-counted. The deepest box anywhere between phases 0.2 and 0.8 has S/N 3.5, which is the largest of about 60 trials and is not a detection of a secondary eclipse.

**On target.** The difference image (out-of-transit minus in-transit frames, TESSCut 15x15 pixels) peaks 9.7 arcsec from the star in sector 96 (peak 47 times the null scatter) and 13.4 arcsec in sector 97 (42 times). A TESS pixel is 21 arcsec.

**Independent re-measurement.** A separate script, written during review, read the raw QLP files for both sectors (SAP flux, quality flag 0, 1-day running-median detrend) and measured the box depth at each predicted time: 19.4, 15.6, 14.9, 20.8, 19.1 and 14.3 ppt for the six covered epochs. The folded box depth is 16.6 ppt. Boxes of the same width at 2,000 random phases give at most 3.6 ppt, and the box at phase 0.5 is -2.3 ppt.

**Control and blind recovery.** In sector 97 the same search on sign-flipped light curves gives 845 detections against 883 real, and 13 planet-like against 10 real: at this magnitude the planet-like rules alone do not separate real from control, and what carries this candidate is the second sector and the pixels. In sector 96 the counts are 799 against 1112, and 4 against 10. Blind recovery of known transiting planets and TOIs with periods in range: 9 of 47 in sector 97 and 14 of 57 in sector 96; the search finds the deep, short-period ones and misses most small planets (S/N threshold 10).

**Other planet-like signals.** Of the 10 planet-like signals in sector 97, the others are known TOIs, confirmed planets, known variables, or fail the difference image; all are in `vetted_s97.csv`. Sector 96 produced no uncatalogued on-target signal.

## Archival follow-up

Added on 2026-12-10 after the page was first staged, from public archives only. Scripts and result tables are in `findings/code/tic-201816114-transit-candidate/archival/`. The sections below this one are updated to match.

![TESS fold with transit model, transit times, Gaia DR4 epoch photometry of target and neighbour, and the star in the Gaia colour-magnitude diagram](assets/tic-201816114-transit-candidate/tic-201816114-archival.png)

**Three more TESS sectors show the dip.** TESS observed the position in sectors 2, 3, 29, 30, 69, 96 and 97; the search and the first version of this page used QLP sectors 96 and 97 only. Photometry from TESSCut cutouts of each sector (3x3-pixel aperture, 1-day running-median detrend), scanned at the staged period with the epoch left free:

| Sector | Year | Cadence | Best box S/N | Depth (ppt) | Next best elsewhere in phase | Best on flipped flux |
|---|---|---|---|---|---|---|
| 2 | 2018 | 30 min | 9.0 | 7.3 | 8.9 | 7.1 |
| 29 | 2020 | 10 min | 10.4 | 17.6 | 3.3 | 4.7 |
| 30 | 2020 | 10 min | 11.4 | 21.0 | 4.4 | 4.0 |
| 69 | 2023 | 200 s | 10.7 | 23.9 | 4.2 | 4.7 |
| 96 | 2025 | 200 s | 6.7 | 17.7 | 3.4 | 4.3 |
| 97 | 2025 | 200 s | 11.4 | 20.2 | 3.5 | 5.9 |

Sectors 29, 30 and 69 were never used by the search. In each the best box stands clear of the rest of the phase and of the flipped control, and the three mid-times lie on the straight line through sectors 96 and 97 (one period, cycle counts fixed sector by sector starting from the nearest). Sector 2 is not a recovery: its 30-minute data put two points in a transit and the best box is no better than the next best. Sector 3 has bad frames that pass the quality flag and was not used. The sector-97 transit that falls in a QLP gap (BTJD 3962.79) is covered by the cutout photometry and shows the dip, so 13 transits are now measured.

**Ephemeris.** A transit model fitted to the 1,763 points within 0.2 d of the 13 transits (below) gives P = 10.848452 +- 0.000012 d and mid-transit BTJD 3192.5480 +- 0.0010 (a sector-69 transit; the last observed one is BTJD 3984.4850 +- 0.0013). The staged period of 10.8490 d was 49 s too long, inside its quoted half-width. The 13 individual mid-times scatter by 3.8 min rms about the linear ephemeris (chi-square 9.3 for 11 degrees of freedom): no transit-timing variation at that level. Odd minus even transits: 0.3 +- 2.5 min. If the true period were twice 10.85 d, with two similar stars eclipsing each other, alternate eclipses would be displaced unless |e cos w| < 0.0004 (3 sigma), i.e. the 21.7 d orbit would have to be circular.

**Transit geometry.** Model: batman, quadratic limb darkening with Gaussian priors u1 = 0.28 +- 0.1 and u2 = 0.35 +- 0.1 (round values for an M dwarf in the TESS band, not taken from a table), integrated over each exposure, circular orbit. Free: mid-time, period, radius ratio k (uniform 0.01 to 1), impact parameter b (uniform 0 to 1 + k), stellar density, flux offset. Sampled with an ensemble MCMC (32 walkers, 6,000 steps, second half kept).

- With the stellar density from the infrared brightness (3.69 solar, prior width 0.054 dex; see the next paragraph): b = 1.18 (+0.20, -0.14), k = 0.39 (+0.18, -0.12), a/Rs = 33.7 +- 1.2, first-to-last-contact duration 1.79 +- 0.07 h. Every posterior sample is grazing (b + k > 1 with the companion's disc never fully on the star). The best non-grazing fit is worse by delta chi-square 28. For a 0.52 Rsun star the companion radius is 1.9 Rjup (1.3 to 2.9; 95 per cent interval 1.0 to 3.9). The upper end comes from the prior limit k < 1, not from the data: fits within delta chi-square 4 of the best run from k = 0.20 (1.0 Rjup, b = 0.95) to k = 0.68 (3.4 Rjup, b = 1.50). Below 0.9 Rjup the fit degrades (delta chi-square 5.1 at k = 0.17).
- With the density left free (uniform in its logarithm): 7.0 solar (5.7 to 8.8), and a non-grazing transit with k = 0.15, b = 0.8 fits as well as any grazing one (delta chi-square 0.8, at 11 solar). So the light curve alone does not prove a grazing transit; it is grazing if, and only if, the eclipsed star is as large as its infrared brightness says.
- The neighbour's light (11 to 18 per cent of the TESS flux, below) is not removed. If the dip is on the target, removing it raises k by 6 to 11 per cent.

**The host star is not an ordinary single M dwarf.** Gaia DR4 gives parallax 4.793 +- 0.027 mas (208.6 pc), G = 15.561 and BP - RP = 2.53; 2MASS gives Ks = 11.904 +- 0.027 for the two stars together. The neighbour has 12 per cent of the target's flux in G and, with a main-sequence G - Ks relation, about 22 per cent in Ks. That leaves M_Ks = 5.53 for the target: 0.517 +- 0.016 Msun (Mann et al. 2019) and 0.519 +- 0.021 Rsun (Mann et al. 2015), density 3.69 solar, close to the TIC values (0.55 and 0.55). These relations assume one main-sequence star. Against that, the star's M_G = 8.96 is 1.44 mag brighter than the median of the 802 Gaia DR3 stars within 50 pc that have the same colour (+-0.05 mag, RUWE < 1.2), and brighter than 99.5 per cent of them. BP and RP include the neighbour, which can redden the colour by about 0.05 mag and explain about 0.2 mag of the offset; an unresolved equal-mass binary would explain 0.75 mag. The rest needs a pre-main-sequence star, a third unresolved star, or an unusual metallicity. Gaia DR4 also reports RUWE 1.54 (1.17 in DR3), an image-fit harmonic amplitude of 0.45, and a resolved-pair solution for target and neighbour that needs 0.40 mas of extra astrometric jitter on the target (0.11 mas for the pair of TIC 154844593). These can come from the 1.1 arcsec neighbour disturbing the image fits or from another, unresolved companion; they do not decide it. Consequence: if the eclipsed star is smaller and denser than 0.52 Rsun, as its colour suggests, the transit need not be grazing, but then other unresolved light dilutes it and the radius ratio is larger than 0.15; either way the companion comes out near or above 1 Rjup.

The neighbour itself: Gaia DR4 6-parameter solution, parallax 4.754 +- 0.072 mas (DR3: 4.56 +- 0.13), M_G = 11.26, about 0.24 Msun, 223 au in projection; listed with the target in Gaia DR4 nss_resolved_pair (linear solution, 1.071 arcsec, position angle 196 deg).

**Which star is eclipsed: not determined.** Gaia DR4 epoch photometry has 103 field-of-view transits of the target and 64 of the neighbour between 2014-08 and 2019-12. Folded on the ephemeris above (uncertainty at those epochs 0.1 h or less), none falls inside the transit. The nearest are 1.33 h and 1.25 h before mid-transit, where first contact is at 0.90 h; the neighbour was measured in the second of them. So Gaia cannot say which star dims. Two corrections to the first version: the neighbour holds 11 to 18 per cent of the TESS light, so a dip on it would be 11 to 19 per cent deep in its own light, not 60 per cent (that figure compared the neighbour's G magnitude with the target's TESS magnitude); and the neighbour's DR4 parallax now agrees with the target's within 0.5 sigma.

Other things in the Gaia light curves, none at transit phase: the target's G scatter is 11.8 ppt, 4.5 times its formal error (Gaia DR4 flags it VARIABLE, class S, short timescale), and its three faintest points (48 to 60 ppt low) lie within one day in 2014-08, 83 to 107 h after a transit. One neighbour point is 35 per cent low (BTJD 1415.55, phase 0.20); TESS shows nothing above 4 ppt of the combined light at that phase, so it is treated as an outlier. Scan-angle-dependent blending of two stars 1.1 arcsec apart can produce both.

**Companion mass: no limit from the present data.**

- Secondary eclipse: at phase 0.5 the box is -0.57 +- 0.76 ppt (six sectors; 3-sigma upper limit 2.3 ppt). The deepest box between phases 0.3 and 0.7 has S/N 4.9 (3.7 ppt at phase 0.372, 291 trials) against 4.8 on flipped flux, and its per-transit depths disagree, so it is not a detection. For a grazing eclipse on a circular orbit the secondary-to-primary depth ratio is about the surface-brightness ratio of the two bodies; a ratio below 0.10 means a companion cooler than about 2,400 K (black bodies at 0.8 micron). A grazing companion that is an ordinary M dwarf on a circular orbit is therefore disfavoured. An eccentric orbit, common at 10.8 d, can move the secondary or remove it altogether in a grazing geometry, so this is not an exclusion.
- Phase curve: the cutout light curves were fitted per sector with ellipsoidal (cos 2 phi), beaming (sin phi) and reflection (cos phi) terms plus a quadratic trend, orbit offsets and the sector's rotation sinusoid. At 10.85 d these terms cannot be separated from TESS systematics on the 14 d spacecraft orbit: the beaming term ranges from -0.6 to +15.8 ppt between sectors. Formal 3-sigma limits are 1.2 ppt (ellipsoidal) and 9.1 ppt (beaming) against 0.007 and 0.23 ppt expected for a 0.1 Msun companion. An injected 0.5 ppt signal is recovered at 0.50 ppt, so the method works; the data are not good enough at this period.
- Radial velocity: Gaia DR4 has a combined velocity of -24.1 +- 4.9 km/s from 41 transits, flagged invalid (the template used was 5,500 K); the per-transit velocities at G_RVS = 13.8 scatter by hundreds of km/s. No constraint. No spectrum of the star was found in any archive checked (list in the known-object check).

**Other photometry.** SkyMapper DR4: 27 epochs in g, r, i, z, v (2014 to 2021), none inside the transit. NOIRLab Source Catalog DR2 (DECam): 20 measurements (2013 to 2018); one g-band point 0.78 h after mid-transit, just inside last contact, is 18 +- 6 ppt below the median of the other g points where the model predicts 1.6 ppt (seeing 2.0 arcsec, both stars together); a single 2.9-sigma point, not counted. VHS DR5: its only J and Ks epochs (MJD 56232.34 and 56232.33) fall 0.49 and 0.70 h before a mid-transit (ephemeris uncertainty 0.12 h), but with no second VHS epoch and percent-level differences between VISTA and 2MASS photometry they give no depth. SuperWASP: one entry with two points. Outside the Pan-STARRS and ZTF footprints. No ESO-archive NGTS product. Not checked: ATLAS forced photometry (login), ASAS-SN Sky Patrol (client required; the star is near its faint limit), CRTS (service returned HTTP 404). MAST also holds GSFC-ELEANOR-LITE, TGLC, T16 and TASOC light curves of sectors 2 and 3 and TARS light curves of sectors 2 to 96; they are other reductions of the same pixels and were not used. There is no 2-minute or 20-second target-pixel data.

**Controls of this follow-up.** The cutout photometry recovers the page's own signal in sectors 96 and 97 at the staged phase (S/N 6.7 and 11.4). Sign-flipped flux is scanned in every sector. Odd and even transits and the five sectors are compared separately. The phase-curve fit recovers an injected signal. Each catalogue lookup was run with a control that must match, and a failed lookup is listed as not checked.

**Credits for this section.** ESA Gaia and the Gaia DPAC (DR3, DR4); the Two Micron All Sky Survey; CatWISE2020; the SkyMapper Southern Survey DR4; the NOIRLab Source Catalog DR2 and the Astro Data Lab; the VISTA Hemisphere Survey; SuperWASP through the NASA Exoplanet Archive; MAST and TESSCut; ExoFOP-TESS; SIMBAD and VizieR (CDS, Harvard mirrors); the ESO, Gemini and NOIRLab archives; SDSS SkyServer; batman (Kreidberg 2015); the mass and radius relations of Mann et al. (2015, 2019).

## Measured

Period 10.848452 +- 0.000012 d; mid-transit BTJD 3192.5480 +- 0.0010 + n x P (last observed transit n = 73, BTJD 3984.4850); 13 transits in sectors 29, 30, 69, 96 and 97. Box depth 19.9 +- 1.2 ppt and box duration 1.08 h from the two QLP sectors (S/N 16.4, 10-minute bins, scatter 6.7 ppt per bin); joint box fit of the five cutout sectors 18.3 ppt at S/N 20.9 (7.4 on flipped flux); model depth at mid-transit 22 ppt and first-to-last-contact duration 1.79 +- 0.07 h. Secondary eclipse at phase 0.5: -0.57 +- 0.76 ppt. Host: Tmag 14.26; Gaia DR4 G = 15.561, BP - RP = 2.53, parallax 4.793 +- 0.027 mas, RUWE 1.54 (DR3: 1.17), no Gaia DR3 or DR4 orbit solution, DR4 resolved-pair solution with the 1.07 arcsec neighbour (G = 17.856). 2MASS Ks = 11.904 for both stars. TIC 8.2 gives Teff 3431 K, radius 0.55 Rsun and mass 0.55 Msun; from M_Ks with the neighbour removed, 0.52 Rsun and 0.52 Msun if the star is single and on the main sequence.

## Inferred

- If the dip is on TIC 201816114 and the star has the radius its infrared brightness implies (0.52 Rsun), the eclipse is grazing and the companion radius is 1.9 Rjup (1.3 to 2.9), at least 0.9 Rjup, with no upper limit from the photometry. Giant planets, brown dwarfs and the smallest stars are about 1 Rjup; anything much above 1.2 Rjup at field ages is a star. Most of the allowed range is stellar, so the companion is most likely a low-mass star or a brown dwarf; a grazing giant planet is allowed only at the bottom of the range.
- If instead the eclipsed star is smaller and denser (6 to 9 solar, an ordinary mid-M dwarf), the transit can be non-grazing with a radius ratio of 0.15, but the star's excess brightness must then come from other unresolved stars whose light dilutes the dip, and the true radius ratio is larger.
- The star is 1.4 mag brighter than main-sequence stars of its colour. It is young, or multiple, or both.

## Unexcluded false-positive scenarios

What the companion is, and where, is open. None of the following is excluded:

- **A low-mass star or brown dwarf grazing TIC 201816114.** The favoured reading: the allowed radius ratio runs from 0.2 to the prior limit. No radial velocities exist and the phase curve gives no mass limit. Against an ordinary M-dwarf companion on a circular orbit: no secondary eclipse at phase 0.5 (below 2.3 ppt); an eccentric orbit removes that argument.
- **A grazing giant planet.** Allowed only if the companion is at the bottom of the radius range (0.9 to about 1.2 Rjup). Not favoured.
- **A stellar or brown-dwarf companion to either star of an unresolved pair.** The star is 1.44 mag above the main sequence and Gaia DR4 shows excess astrometric noise (RUWE 1.54). If the host is an unresolved binary or triple, the dip is a deeper eclipse on one component, diluted by the others.
- **The 1.1 arcsec neighbour.** Gaia DR4 lists a G = 17.86 source 1.07 arcsec away, at the same parallax (4.754 +- 0.072 against 4.793 +- 0.027 mas) and with a proper motion 1.5 mas/yr different, as expected for a bound pair 225 au apart; it is a later M dwarf of about 0.24 Msun. TESS cannot separate the two. If the dip is on the neighbour it is 11 to 19 per cent deep there: an eclipsing binary. No Gaia epoch falls in eclipse, so this is untested.
- **Twice the period**, with two similar stars and equal eclipses: not excluded by depths, but it needs a circular 21.7 d orbit (|e cos w| < 0.0004).
- **Unresolved blends inside one TESS pixel** that Gaia does not list.
- **Dilution**: the depth is not corrected for the neighbour's light (11 to 18 per cent).
- **Catalogue note.** NED lists the WISE source at this position (WISEA J022707.98-542457.3) under its default extragalactic class; the Gaia parallax shows it is the star. SIMBAD has no entry within 30 arcsec.

## Confidence

High that a dip of about 20 ppt repeats every 10.848 d within about one TESS pixel of this star: 13 of 13 covered eclipses show it, in five sectors over 5.2 years, three of which neither the search nor the first version of this page had used, and in the pixels of the two sectors tested. Moderate that the eclipsing body is a low-mass star or brown dwarf and not a planet: the model fit is grazing for the catalogued star, most of the allowed radius range is stellar, and the host is too bright for a single main-sequence star of its colour. The missing secondary eclipse is the only thing that speaks for a cool, substellar companion, and an eccentric orbit removes that argument. Low on which star is eclipsed. Nothing here is a mass measurement. This is a judgment, not a computed probability.

## Left out

- Single transits were not searched. Stars fainter than the point the sector-97 run had reached, and sector 95, were not yet searched.
- Signals on stars already listed as variable in VSX, SIMBAD or Gaia were dropped by rule even when their transit is not catalogued (for example TIC 24978854, a known rotational variable with a 4.32 d dip that passes the pixel test).
- Transits falling in the systematics mask (4 to 7 of 52 days in sector 97) are lost.
- Pipeline lapse: the search's catalogue script read the Gaia DR3 variability flag and the Gaia DR4 classifier table, where this star has no class, and not the Gaia DR4 main-table flag, which marks it VARIABLE (short timescale). The drop rule above was therefore not applied to this star; had it been, the star would have been dropped. `CRITERIA.txt` is unchanged. Other stars in the search were not re-screened against the DR4 flag.
- Sector 3 (bad frames) was not used and sector 2 (30-minute cadence) does not recover the dip by itself. The difference image was not repeated for sectors 29, 30 and 69.
- The transit model assumes a circular orbit and fixed-width limb-darkening priors; the stellar density prior assumes a single main-sequence star, which the star's brightness contradicts.
- Gaia DR4 per-transit radial velocities were not retrieved (the DataLink listing timed out); at G_RVS = 13.8 their summary statistics show only noise.

## Open questions

- Radial velocities would settle what the companion is. Two spectra at opposite quadratures separate a stellar companion (tens of km/s) from a brown dwarf (a few km/s) and a planet (below 1 km/s); a precision of 1 to 2 km/s is enough for the first two. One spectrum would also show whether the host is double-lined or young (lithium, H-alpha).
- High-resolution imaging (speckle or adaptive optics) would show whether the host is an unresolved pair.
- A ground-based eclipse at arcsecond resolution would show whether the dip is on the star or on the 1.1 arcsec neighbour, where it would be 11 to 19 per cent deep. Predicted mid-eclipse times: BTJD 3984.4850 + n x 10.848452 (uncertainty 0.0013 d, growing by 1.0 s per cycle); first-to-last contact 1.8 h.
- Is there a secondary eclipse away from phase 0.5?

## Reproduce

Code is in `findings/code/tic-201816114-transit-candidate/`. The scripts fetch everything from public archives; `CRITERIA.txt` lists the rules and four amendments with times, two of them made after the first results (a common-ephemeris rule and a systematics time mask; both only remove signals).

The archival follow-up is in `archival/` under the same directory: `01_lcget.py 201816114 36.783221 -54.415871`, `05a_irsa.py`, `05_stellar.py`, `02_fit.py 201816114 6000`, `03_phasecurve.py 201816114`, `g5.py` (Gaia epoch photometry), `06_gaia_epochs.py 201816114`, `04_ground.py 201816114`, `09_ground_summary.py 201816114`, `07_archives.py`, `07b_eso_crts.py`, `07c_more.py`, `08_fig.py`. They need numpy, scipy, astropy, astroquery, requests, matplotlib and batman-package, and expect `lc/` and `gaia/` subdirectories for downloads. These steps were chosen after the signal was known.

Produced with AI assistance: the search, vetting and catalogue checks were written and run by Claude Code (Anthropic) under Tim Lantin's direction. The figure was looked at after the rules were fixed.

## Corrections

None yet.
