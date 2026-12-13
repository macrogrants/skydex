---
id: tic-355579149-transit-candidate
name: TIC 355579149 (eclipsing companion candidate)
batch_count: null
short_description: "Independent recovery of a 2.41-day, 0.7 per cent dip on an overluminous G star first listed by eumemic"
claim: "Independent recovery and characterisation of a transit candidate first listed by eumemic (github.com/eumemic/exoplanets, results_public/candidates_allsky.csv and candidate folder candidates/allsky/TIC355579149_P2.411, commit eb32417, 2026-10-09T03:34:54Z: P 2.411017 d, depth 7938 ppm, tier C, flagged 'grazing') and relisted by Foundation-0/exoplanets-frontier (2026-11-13). TIC 355579149 (Tmag 13.3, G-type) shows a 7.0 ppt, 1.7 h dip every 2.41102 d in TESS QLP sectors 67, 94, 95, 102, 104, 105 (51 transits measured), centred on the star in difference images of all 6 sectors examined. It is absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD and Gaia transit and eclipsing-binary lists checked on 2026-12-10, but that check missed the earlier GitHub listings. Our archival characterisation: a limb-darkened fit of TESScut photometry of 8 sectors (2018 to 2026) gives b = 0.86 and 1.13 Rjup if on target and undiluted, grazing disfavoured by delta chi-square 8; no secondary eclipse (< 0.58 ppt) and no ellipsoidal signal (companion below about 0.07 Msun if on the target, undiluted); the sector-to-sector depth change of the first pass disappears when every sector is reduced with the same 3x3 aperture; two Gaia DR4 epochs in transit are low. But the host is 0.69 mag brighter than the median 50-pc star of its colour (brighter than 97 per cent), as an unresolved companion star would make it, so the page is framed as an eclipsing companion candidate: a hot Jupiter or brown dwarf on the brighter star is favoured by the tests of the eclipsing body, and a stellar eclipse in an unresolved multiple is not excluded."
claim_type: recovery
status: candidate
kind: eclipsing companion candidate
moving: false
discoverer: "eumemic (@eumemic); independent recovery: Tim Lantin (@timlantin)"
discovered_date: "2026-10-09"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/tic-355579149-transit-candidate/tic-355579149.png
  figure_caption: "Left: all QLP sectors folded on the period, within 0.5 d of mid-transit. Second panel: the transit with 15-minute median bins. Right: difference images (out of transit minus in transit) of three sectors; + target, x centroid."
coords:
  ra_deg: 320.999473
  dec_deg: -54.901286
  epoch_mjd: 57388.0
identifiers:
  - "TIC 355579149"
  - "Gaia DR3 6463295902052743296"
summary_rows:
  - label: period
    value: "2.41102 d"
    dim: "straight line through one mid-time per sector; no formal error"
  - label: mid-transit
    value: "BTJD 3128.6101"
  - label: depth
    value: "7.04 ppt"
    dim: "+- 0.19 ppt; box depth, undiluted"
  - label: duration
    value: "1.7 h"
    dim: "trapezoid, first to last contact"
  - label: transits measured
    value: "51 in 6 sectors, 47 at 3 sigma or more"
  - label: host
    value: "Tmag 13.29, Teff 5457 K, 1.16 Rsun, 0.95 Msun (TIC 8.2)"
  - label: impact parameter
    value: "0.86 (0.84 to 0.87)"
    dim: "batman MCMC on TESScut photometry of 8 sectors, 68 per cent (archival follow-up); first pass 0.80 to 0.90"
  - label: size if on target and undiluted
    value: "1.13 Rjup (1.08 to 1.20)"
    dim: "radius ratio 0.103, 95 per cent, star 1.13 Rsun; stellar-radius range widens it to 1.05 to 1.32; larger if a companion star dilutes the dip"
  - label: grazing or not
    value: "not grazing preferred, delta chi-square 7.7 to 8.7"
    dim: "best grazing against best non-grazing fit; 2 per cent of posterior samples grazing"
  - label: stellar density from the transit
    value: "0.94 solar (0.81 to 1.13)"
    dim: "star: 0.66 (Gaia luminosity) and 0.61 (TIC 8.2)"
  - label: secondary eclipse
    value: "< 0.58 ppt (3 sigma)"
    dim: "companion cooler than about 3,000 K for a circular orbit"
  - label: companion mass limits
    value: "< 0.07 Msun (ellipsoidal, if on the target and undiluted), < 0.18 Msun (beaming), about 79 Mjup (Gaia RV scatter)"
    dim: "phase curve 3-sigma limits; Gaia DR4 velocity summary statistics, rough"
  - label: depth by sector
    value: "constant in the 3x3 cutout photometry (chi-square 7.7 for 7 dof)"
    dim: "QLP 12.6 for 6; larger and smaller apertures vary with the background, not with contamination (Gaia neighbours add < 0.2 per cent)"
  - label: host in the colour-magnitude diagram
    value: "0.69 mag above the 50-pc median at its colour (brighter than 97 per cent)"
    dim: "unresolved companion star or a metal-rich, slightly evolved single star"
  - label: Gaia DR4 epoch photometry
    value: "2 G-band visits in transit, scale 0.75 +- 0.24 of the TESS depth"
  - label: difference image
    value: "on target in 6 of 6 sectors: centroid 1.1 to 5.8 arcsec from the star"
  - label: Gaia
    value: "RUWE 1.15 (DR4), 1.21 (DR3); DR4 variability flag VARIABLE"
  - label: status
    value: "eclipsing companion candidate: hot Jupiter or brown dwarf favoured; a stellar eclipse in an unresolved multiple not excluded"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 2.41102 d), within 6 h of mid-transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 355579149 - QLP sectors 67, 94, 95, 102, 104, 105, 15-minute bins (median)"
        points: [[-0.10153, -0.39, 0.43], [-0.09721, 0.88, 0.47], [-0.09289, 0.29, 0.47], [-0.08857, 0.73, 0.47], [-0.08425, -0.37, 0.43], [-0.07993, 0.28, 0.44], [-0.07561, 0.37, 0.46], [-0.07129, 1.27, 0.45], [-0.06697, -0.18, 0.49], [-0.06265, 0.42, 0.48], [-0.05833, 1.33, 0.51], [-0.05401, 0.98, 0.44], [-0.04969, 0.54, 0.46], [-0.04536, 0.19, 0.46], [-0.04104, 0.82, 0.47], [-0.03672, 1.47, 0.47], [-0.0324, 1.03, 0.44], [-0.02808, 0.8, 0.47], [-0.02376, 1.2, 0.46], [-0.01944, 0.9, 0.49], [-0.01512, 1.3, 0.47], [-0.0108, -2.87, 0.48], [-0.00648, -6.08, 0.48], [-0.00216, -6.68, 0.45], [0.00216, -6.62, 0.5], [0.00648, -6.49, 0.49], [0.0108, -3.81, 0.51], [0.01512, 0.79, 0.45], [0.01944, 1.09, 0.51], [0.02376, 1.49, 0.49], [0.02808, 1.15, 0.45], [0.0324, 1.1, 0.5], [0.03672, 1.07, 0.46], [0.04104, 0.45, 0.49], [0.04536, 0.69, 0.48], [0.04969, 1.24, 0.43], [0.05401, 0.0, 0.45], [0.05833, 0.8, 0.46], [0.06265, 0.71, 0.44], [0.06697, 0.85, 0.43], [0.07129, 1.37, 0.51], [0.07561, 1.06, 0.52], [0.07993, 0.72, 0.46], [0.08425, 1.04, 0.46], [0.08857, 0.74, 0.47], [0.09289, 0.63, 0.48], [0.09721, 0.05, 0.47], [0.10153, 0.36, 0.48]]
reproduce:
  command: "python3 findings/code/tic-355579149-transit-candidate/local_run.py 102 && bash findings/code/tic-355579149-transit-candidate/proc_sector.sh 102 . && python3 findings/code/tic-355579149-transit-candidate/24_planet_lists.py clean.csv planet_lists.csv && python3 findings/code/tic-355579149-transit-candidate/25_deep.py clean_unlisted.csv deep && python3 findings/code/tic-355579149-transit-candidate/28_fit.py 355579149 deep 1.15718 0.95 5457 && python3 findings/code/tic-355579149-transit-candidate/30_candidate.py 355579149 320.999473 -54.901286 deep 67,94,95,102,104,105 cand"
  files:
    - path: findings/code/tic-355579149-transit-candidate/CRITERIA_transits.txt
      label: "Selection rules, written before any search output existed, with dated notes"
    - path: findings/code/tic-355579149-transit-candidate/local_run.py
      label: "Streamed search of one QLP sector: star selection, Transit Least Squares on real and mirrored flux, single-event search"
    - path: findings/code/tic-355579149-transit-candidate/tlscore.py
      label: "The Transit Least Squares call and the single-event box search"
    - path: findings/code/tic-355579149-transit-candidate/core.py
      label: "Light-curve cleaning and binning"
    - path: findings/code/tic-355579149-transit-candidate/22_select_stream.py
      label: "Rules T, S and E, mirrored-flux control counts, blind recovery of TOIs"
    - path: findings/code/tic-355579149-transit-candidate/proc_sector.sh
      label: "Driver: selection, catalogue triage, pixel vetting for one sector"
    - path: findings/code/tic-355579149-transit-candidate/05_known_hits.py
      label: "Catalogue triage of hits (VizieR variability tables, Gaia DR3 variability and NSS)"
    - path: findings/code/tic-355579149-transit-candidate/05b_wide.py
      label: "Period match against catalogued variables within 150 arcsec"
    - path: findings/code/tic-355579149-transit-candidate/05c_kostov.py
      label: "Kostov+ 2025 eclipsing-binary candidate list"
    - path: findings/code/tic-355579149-transit-candidate/08_triage.py
      label: "Combines the triage"
    - path: findings/code/tic-355579149-transit-candidate/06_vet.py
      label: "Pixel vetting: difference image, centroid, own aperture, second sector, Gaia neighbours"
    - path: findings/code/tic-355579149-transit-candidate/vetlib.py
      label: "TESScut and image helpers"
    - path: findings/code/tic-355579149-transit-candidate/10_assemble.py
      label: "Pixel rules V1 to V7"
    - path: findings/code/tic-355579149-transit-candidate/24_planet_lists.py
      label: "TOI, CTOI, Exoplanet Archive and TCE lookups with controls"
    - path: findings/code/tic-355579149-transit-candidate/25_deep.py
      label: "All-sector check and grading"
    - path: findings/code/tic-355579149-transit-candidate/09_novelty_final.py
      label: "Novelty check on the day with positive controls"
    - path: findings/code/tic-355579149-transit-candidate/novx.py
      label: "Exoplanet Archive and TCE lookups"
    - path: findings/code/tic-355579149-transit-candidate/26_planet_tables.py
      label: "Planet-candidate tables at VizieR, Gaia DR3 planetary transits"
    - path: findings/code/tic-355579149-transit-candidate/27_positional.py
      label: "Positional TOI, CTOI, Exoplanet Archive and SIMBAD check"
    - path: findings/code/tic-355579149-transit-candidate/29_gaia_dr4.py
      label: "Gaia DR4 main-table flags, DR4 variability and NSS tables, neighbours"
    - path: findings/code/tic-355579149-transit-candidate/29b_dr4_rows.py
      label: "Rows of the DR4 variability tables that hold the star"
    - path: findings/code/tic-355579149-transit-candidate/28_fit.py
      label: "Limb-darkened fit on a grid of impact parameters"
    - path: findings/code/tic-355579149-transit-candidate/30_candidate.py
      label: "Per-transit depths, difference image in every sector, figure"
    - path: findings/code/tic-355579149-transit-candidate/31_make_finding.py
      label: "Writes this page from the tables"
    - path: findings/code/tic-355579149-transit-candidate/tap.py
      label: "TAP helper"
    - path: findings/code/tic-355579149-transit-candidate/candidate.json
      label: "Ephemeris, depth, per-sector pixel results"
    - path: findings/code/tic-355579149-transit-candidate/fit.json
      label: "Fit grid: chi-square, radius ratio and density at each impact parameter"
    - path: findings/code/tic-355579149-transit-candidate/epochs.csv
      label: "Depth at every predicted transit time"
    - path: findings/code/tic-355579149-transit-candidate/fold.csv
      label: "The folded bins shown on this page"
    - path: findings/code/tic-355579149-transit-candidate/deep_s102.csv
      label: "All-sector check of the sector-102 pixel-clean, unlisted hits, with grade and reason"
    - path: findings/code/tic-355579149-transit-candidate/deep_s94.csv
      label: "The same for sector 94"
    - path: findings/code/tic-355579149-transit-candidate/vetted_s102.csv
      label: "Pixel vetting of every queued sector-102 hit, with verdict"
    - path: findings/code/tic-355579149-transit-candidate/vetted_s94.csv
      label: "The same for sector 94"
    - path: findings/code/tic-355579149-transit-candidate/planet_lists_s102.csv
      label: "Planet-list lookups for the sector-102 pixel-clean hits"
    - path: findings/code/tic-355579149-transit-candidate/planet_lists_s94.csv
      label: "The same for sector 94"
    - path: findings/code/tic-355579149-transit-candidate/counts_s102.json
      label: "Counts: selection, control, rule E, TOI recovery (sector 102)"
    - path: findings/code/tic-355579149-transit-candidate/counts_s94.json
      label: "The same for sector 94"
    - path: findings/code/tic-355579149-transit-candidate/novelty.csv
      label: "Novelty lookups for the stars that reached the last step"
    - path: findings/code/tic-355579149-transit-candidate/novelty_log.json
      label: "Positive and negative controls of each novelty path"
    - path: findings/code/tic-355579149-transit-candidate/planet_tables.json
      label: "VizieR planet-candidate tables and controls"
    - path: findings/code/tic-355579149-transit-candidate/positional.json
      label: "Positional planet-list and SIMBAD check with controls"
    - path: findings/code/tic-355579149-transit-candidate/gaia_dr4.json
      label: "Gaia DR4 and DR3 rows and neighbours"
    - path: findings/code/tic-355579149-transit-candidate/dr4_rows.json
      label: "Rows of the DR4 variability tables"
    - path: findings/code/tic-355579149-transit-candidate/extra.json
      label: "Period error, Gaia radial-velocity scatter and the companion mass it allows"
    - path: findings/code/tic-355579149-transit-candidate/skydex_check.csv
      label: "Skydex repository and pull-request check"
    - path: findings/code/tic-355579149-transit-candidate/archival/fit_355579149.json
      label: "Archival follow-up: ephemeris, transit-model posteriors (density free and with prior), impact-parameter grid, transit times"
    - path: findings/code/tic-355579149-transit-candidate/archival/phasecurve_355579149.json
      label: "Archival follow-up: phase-curve harmonics, companion-mass limits, secondary eclipse (sector 68 excluded)"
    - path: findings/code/tic-355579149-transit-candidate/archival/oddeven_355579149.json
      label: "Archival follow-up: odd and even depths on the fitted ephemeris"
    - path: findings/code/tic-355579149-transit-candidate/archival/stellar_355579149.json
      label: "Archival follow-up: stellar radius, density and place against the 50-pc main sequence"
    - path: findings/code/tic-355579149-transit-candidate/archival/gaia_epochs_355579149.json
      label: "Archival follow-up: Gaia DR4 epoch photometry folded on the ephemeris"
    - path: findings/code/tic-355579149-transit-candidate/archival/gaia_ep_355T.csv
      label: "Archival follow-up: Gaia DR4 epoch photometry of the star (ESA archive data server)"
    - path: findings/code/tic-355579149-transit-candidate/archival/dr4_feat.json
      label: "Archival follow-up: Gaia DR4 vari_summary, vari_classifier_feature and vari_gvd_classifier_feature rows of both stars of the batch"
    - path: findings/code/tic-355579149-transit-candidate/archival/aper_355579149.json
      label: "Archival follow-up: depth by sector, aperture and background estimate (sector 68 cutout is empty)"
    - path: findings/code/tic-355579149-transit-candidate/archival/depth_sectors_355579149.json
      label: "Archival follow-up: chi-square of the per-sector depths for each reduction, correlation with background and PSF fraction"
    - path: findings/code/tic-355579149-transit-candidate/archival/contam_355579149.json
      label: "Archival follow-up: TIC row and Gaia DR3 neighbours, contamination by aperture radius"
    - path: findings/code/tic-355579149-transit-candidate/archival/ground_355579149.json
      label: "Archival follow-up: ground-survey epochs with transit phases"
    - path: findings/code/tic-355579149-transit-candidate/archival/ground_summary_355579149.json
      label: "Archival follow-up: ground-survey points in or near transit (none)"
    - path: findings/code/tic-355579149-transit-candidate/archival/archives_355579149.json
      label: "Archival follow-up: spectral archives, ExoFOP, Exoplanet Archive"
    - path: findings/code/tic-355579149-transit-candidate/archival/archives_b_355579149.json
      label: "Archival follow-up: ESO archive and CRTS"
    - path: findings/code/tic-355579149-transit-candidate/archival/archives_c_355579149.json
      label: "Archival follow-up: SIMBAD, arXiv, LAMOST, GALAH, RAVE, VSX with controls"
    - path: findings/code/tic-355579149-transit-candidate/archival/archives_d_355579149.json
      label: "Archival follow-up: TOI, CTOI, Exoplanet Archive by position, ground-survey candidate lists"
    - path: findings/code/tic-355579149-transit-candidate/archival/skydex_check_archival.txt
      label: "Archival follow-up: Skydex repository and pull-request search with control"
    - path: findings/code/tic-355579149-transit-candidate/archival/stars.py
      label: "Archival follow-up script (stars.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/01_lcget.py
      label: "Archival follow-up script (01_lcget.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/02_fit.py
      label: "Archival follow-up script (02_fit.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/03_phasecurve.py
      label: "Archival follow-up script (03_phasecurve.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/04_ground.py
      label: "Archival follow-up script (04_ground.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/05c_stellar_fgk.py
      label: "Archival follow-up script (05c_stellar_fgk.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/06_gaia_epochs.py
      label: "Archival follow-up script (06_gaia_epochs.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/07_archives.py
      label: "Archival follow-up script (07_archives.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/07b_eso_crts.py
      label: "Archival follow-up script (07b_eso_crts.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/07c_more.py
      label: "Archival follow-up script (07c_more.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/07d_groundlists.py
      label: "Archival follow-up script (07d_groundlists.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/08b_fig.py
      label: "Archival follow-up script (08b_fig.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/09_ground_summary.py
      label: "Archival follow-up script (09_ground_summary.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/11_aper.py
      label: "Archival follow-up script (11_aper.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/12_contam.py
      label: "Archival follow-up script (12_contam.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/13_depth_sectors.py
      label: "Archival follow-up script (13_depth_sectors.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/14_oddeven.py
      label: "Archival follow-up script (14_oddeven.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/g5.py
      label: "Archival follow-up script (g5.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/g6_dr4feat.py
      label: "Archival follow-up script (g6_dr4feat.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/g1.py
      label: "Archival follow-up script (g1.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/tap.py
      label: "Archival follow-up script (tap.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/lcm.py
      label: "Archival follow-up script (lcm.py)"
    - path: findings/code/tic-355579149-transit-candidate/archival/d9lib.py
      label: "Archival follow-up script (d9lib.py)"
  repo: null
  data_inputs: "TESS QLP light curves (HLSP, sectors 67, 94, 95, 102, 104, 105) and TESScut FFI cutouts from MAST; TIC 8.2 (MAST); Gaia DR3 and DR4 incl. DR4 epoch photometry (ESA archive); SkyMapper DR4, NOIRLab Source Catalog DR2, VHS DR5; ExoFOP-TESS TOI and CTOI tables; NASA Exoplanet Archive; ESO, Gemini, NOIRLab and SDSS archives; all public"
credit:
  observed_by: "NASA TESS; ESA Gaia"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP) and TESS full-frame images served by MAST TESScut"
  found_by: "First listed by eumemic (@eumemic; github.com/eumemic/exoplanets, 2026-10-09); independently recovered and characterised by Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 67, 94, 95, 102, 104, 105 and TESScut cutouts as held at MAST on 2026-12-10; Gaia DR3 and DR4"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-10"
  sources:
    - "ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), by TIC and within 60 arcsec, and the ExoFOP target page; read only"
    - "NASA Exoplanet Archive ps and toi tables, by TIC and within 60 arcsec (control pi Men)"
    - "MAST TESS TCE list for the TIC (control pi Men; negative control TIC 123)"
    - "AAVSO VSX live API, 10 and 63 arcsec (control FU Pup)"
    - "SIMBAD (CfA mirror), 10 and 30 arcsec, all object types and linked papers (controls FU Pup, pi Men, an empty field); the Strasbourg server failed its control and was not counted"
    - "VizieR (Harvard mirror), 10 arcsec, 20 variability tables each self-tested: VSX, GCVS, ASAS-SN, ASAS-3, ATLAS, ZTF, WISE, Prsa+ 2022 TESS EBs, Gaia DR3 variability tables, OGLE, Kostov+ 2025, IJspeert+ 2021, Fetherolf+ 2023, Catalina and others (list and control results in novelty_log.json)"
    - "VizieR planet-candidate tables, 10 arcsec, 7 tables self-tested (J/AJ/167/203, J/MNRAS/498/1726, J/AJ/161/273, J/ApJS/255/6, J/ApJS/254/39, J/ApJS/265/4, J/A+A/619/A97); 5 more table names failed their self-test and were not counted"
    - "Villanova TESS eclipsing-binary catalogue page for the TIC (control TIC 185259483)"
    - "Gaia DR3 vari_planetary_transit, variability flag and non_single_star; Gaia DR4 main-table variability flag and 38 DR4 variability, NSS, two-body-orbit and exoplanet-candidate tables"
    - "arXiv full-text search for the TIC and Gaia DR3 identifiers (control TIC 470710327)"
    - "Skydex findings, follow-ups, staged batches and pull requests (control TIC 69912980)"
    - "Archival follow-up, same day: ExoFOP TOI/CTOI by TIC and 60 arcsec, Exoplanet Archive by TIC and position, SIMBAD CfA 30 arcsec, arXiv, Skydex repository and PRs, each with a control; VizieR (Harvard) ground-survey and TESS candidate lists: KELT and SuperWASP false positives, SuperWASP variables, DIAmante, QLP faint-star, TOI catalogue, TESS hot Jupiters, ASAS-SN, ATLAS, WISE variables, VSX; spectra: ESO, Gemini, NOIRLab, SDSS DR17/DR19, GALAH DR3, RAVE DR6, LAMOST; Gaia DR4 vari_classifier_feature (no row)"
  result: "Correction (2026-12-12): this check missed an earlier public listing. eumemic (github.com/eumemic/exoplanets, results_public/candidates_allsky.csv and candidate folder candidates/allsky/TIC355579149_P2.411, commit eb32417, 2026-10-09T03:34:54Z: P 2.411017 d, depth 7938 ppm, tier C, flagged 'grazing'). Foundation-0/exoplanets-frontier relisted it (results/platinum_followup_targets.csv, commit 4059fc1, 2026-11-13). None of the sources below covers GitHub repositories. Original result as first posted: No entry for TIC 355579149 or within the search radius in the TOI, CTOI, Exoplanet Archive, TCE, VSX, SIMBAD, Villanova, VizieR and arXiv lookups; every counted lookup's positive control passed and none returned an error. Gaia: DR3 gives no variability flag and non_single_star = 0. The Gaia DR4 main table flags the star VARIABLE (score 0.13, best class SOLARLIKE). DR4 rows exist in vari_gvd_classifier_feature, vari_rad_vel_statistics, vari_rotation_modulation, vari_summary; there is no row in vari_planetary_transit, vari_eclipsing_binary, any NSS or two-body-orbit table, or gaia_exoplanet_candidates. The DR4 rotation-modulation table gives a period of 27.0 d with amplitude 6.1 mmag: the star is spotted and rotates slowly. Nothing in DR4 gives the 2.41 d period. So the star is a catalogued Gaia DR4 variable; the periodic transit is what is not catalogued. Archival follow-up (same day): all repeated lookups still empty with passing controls; no row in vari_classifier_result or vari_classifier_feature; no spectrum in ESO, Gemini, NOIRLab, SDSS, GALAH DR3 or RAVE DR6 (LAMOST does not reach this declination). Not checked: the Gaia DR4 vari_summary row (query aborted twice), HATNet/HATSouth, NGTS and Planet Hunters TESS lists (VizieR self-test failed), TEPCat (connection failed), the main CDS VizieR service (timed out), GALAH DR4, ATLAS and ASAS-SN light curves, CRTS (HTTP 404), NASA ADS full text."
reported_to: "not yet"
---
## Prior reports

This candidate was not new when we posted it. eumemic listed it first in the public repository github.com/eumemic/exoplanets (`results_public/candidates_allsky.csv`, candidate folder `candidates/allsky/TIC355579149_P2.411`, commit eb32417, 2026-10-09T03:34:54Z): P = 2.411017 d, depth 7938 ppm, tier C, flagged as grazing. Foundation-0/exoplanets-frontier relisted it in `results/platinum_followup_targets.csv` (commit 4059fc1, 2026-11-13). Our novelty check of 2026-12-10 did not search GitHub and missed both. Our period (2.4110199 +- 0.0000013 d) matches eumemic's. On one point our characterisation differs: our limb-darkened fit disfavours a grazing geometry by delta chi-square 7.7 to 8.7 (about 2.8 sigma; Archival follow-up below), where eumemic's pipeline flagged it as grazing. Everything below is our independent recovery and characterisation.

The signal also appears, unvetted, in the automated candidate table of the Planodia volunteer TESS search (A. Yavuz, Zenodo, 2026-10-27), sector 27 (doi:10.5281/zenodo.23680714): P 2.411 d, 7.6 ppt.

## Evidence

![Folded light curve and difference images](assets/tic-355579149-transit-candidate/tic-355579149.png)

**Search.** Transit Least Squares on TESS QLP light curves of dwarfs (TIC radius up to 1.5 Rsun) at galactic latitude |b| > 20 deg, with rules written down before any search output existed (`CRITERIA_transits.txt`): SDE >= 9, S/N >= 8, depth 0.05 to 1 per cent, at least 3 transits, odd/even within 3 sigma, no dip at phase 0.5, duration consistent with the star's density. Sector 102: 165,074 dwarfs searched. Sector 94: 261,385. TIC 355579149 was found in sectors 94 and 102 (two independent searches); sector-102 detection: P = 2.4114 d, SDE 16.3, 8 transits.

**All sectors.** Every QLP sector with a 200-second light curve of the star was then joined (67, 94, 95, 102, 104, 105) and the dip measured at each predicted time: 51 transits measured, 47 of them at 3 sigma or more. Chi-square of the individual depths about their weighted mean is 88.3 for 50 degrees of freedom, so the individual depths scatter more than their errors; per-sector depths run from 6.0 to 8.1 ppt (ratio 1.34). Spots (Gaia finds 27 d rotation), red noise or sector-dependent dilution could do this, and so could a blend. Odd transits 6.49 ppt, even 6.39 ppt (0.3 sigma apart). The deepest box anywhere between phases 0.15 and 0.85 is 0.5 ppt at phase 0.39, with S/N 2.5 to 4.0 depending on the box width used (two runs), the largest of 71 trials: not a detection, but not nothing either. It is not at phase 0.5. A box of the same width at 2,000 random phases gives at most 0.61 ppt (rms 0.278 ppt) against 7.04 ppt at the transit.

**On target, sector by sector.** Difference image (out-of-transit minus in-transit frames, TESScut 11x11 pixels) with a Gaussian centroid, and the difference at the target pixel compared with the same statistic at 40 other phases. A TESS pixel is 21 arcsec.

| Sector | Box depth (ppt) | Difference-image centroid from star (arcsec) | Target pixel / null scatter | Transits in image |
|---|---|---|---|---|
| 67 | 6.39 +- 0.61 | 1.9 | 11.2 | 8 |
| 94 | 5.24 +- 0.41 | 1.1 | 9.1 | 9 |
| 95 | 7.38 +- 0.43 | 1.7 | 6.9 | 10 |
| 102 | 7.06 +- 0.46 | 2.8 | 10.4 | 10 |
| 104 | 6.08 +- 0.37 | 2.5 | 12.9 | 10 |
| 105 | 6.55 +- 0.42 | 5.8 | 4.7 | 9 |

Gaia DR3 neighbours: no other Gaia DR3 source within 42 arcsec. The first-pass pixel vetting of the detection sector also passed the split-half centroid test and an independent 3x3-pixel aperture light curve from the cutout (depth 9.1 ppt, S/N 15).

**Limb-darkened fit.** Own numerical model (quadratic law, u = 0.39, 0.22, integrated over the exposure; checked against the analytic small-planet depth), 12,827 points near transit, circular orbit. For each impact parameter on a grid the radius ratio, stellar density (Gaussian prior on log density from the TIC, 0.2 dex) and mid-time were optimised. Best fit: b = 0.85, radius ratio 0.0922, density 0.9 solar (TIC: 0.61), reduced chi-square 1.04. Allowed within delta chi-square 9: b = 0.8 to 0.9, radius ratio 0.0886 to 0.099, i.e. 1.0 to 1.12 Rjup for the TIC radius of 1.16 Rsun. The grid step is 0.05 between 0.75 and 1 and 0.1 elsewhere in b, so the limits are that coarse. The transit is far from central; b + k stays just below 1 in the allowed range, so a fully grazing geometry is not required, but it is close.

**Gaia.** RUWE 1.15 in DR4 and 1.21 in DR3, both unremarkable. ipd_frac_multi_peak = 0. DR4 radial velocity 7.9 +- 1.2 km/s from 36 transits, not flagged SB2. Gaia DR4 vari_rad_vel_statistics: 32 epoch velocities over 1924 d, standard deviation 8.8 km/s (MAD 6.1), which is 1.04 times the rms of their errors, so Gaia sees no velocity variation above its noise. If all of that scatter were orbital motion at this period (circular, edge-on) the semi-amplitude would be at most about 12 km/s, i.e. a companion of at most about 79 Mjup; a 0.1 Msun star would give K = 16 km/s and by itself an rms of 12 km/s. This is a rough bound from summary statistics, not a fit to the epoch velocities.

**Control and blind recovery.** Mirrored-flux control, same rules: sector 102, 132 real detections against 155 mirrored; sector 94, 562 against 480. The detection rule alone does not separate real from control. Most hits share one ephemeris across unrelated stars (instrumental); a rule added after seeing this (rule E, stated as post hoc in `22_select_stream.py`) removes hits whose period and epoch are shared by three or more other stars: sector 94 keeps 171 real against 121 mirrored, sector 102 keeps 112 real (the 117 that passed the mirrored-flux exclusion, less 5) against 79 mirrored. What carries this candidate is therefore not the detection statistic but the pixels, the repeat in 6 sectors and the catalogue checks. Blind recovery of TOIs not dispositioned as false positives, periods 0.6 to 8.9 d, on searched dwarfs: sector 102, period recovered for 64 of 86 and 29 pass the full rule; sector 94, 103 of 179 and 45.

**What happened to the other hits.** Sector 102: 112 periodic hits after rule E; 52 dropped as catalogued or next to a catalogued variable; 60 pixel-vetted, 11 clean; 3 of those are known TOIs; of the 8 left, 5 fail the all-sector check (odd/even, RUWE, depth changing by sector, or a single sector), 1 (TIC 311893194) is a Gaia DR4 spectroscopic binary at the same period and was dropped, and 2 are staged. Sector 94: 171 hits, 87 vetted, 11 clean, 7 known TOIs, 3 fail the all-sector check, 1 is this batch's TIC 355579149 again. Every star and its reason is in `vetted_s*.csv` and `deep_s*.csv`. Single-event hits (rule S) show no excess over the control (sector 94: 183 real, 382 mirrored; sector 102: 199 and 310) and were not followed.

## Archival follow-up

Added on 2026-12-10 after the page was first staged, from public archives only. Scripts and result tables are in `findings/code/tic-355579149-transit-candidate/archival/`; they reuse the archival scripts of the sibling batch `tess-dropped-signal-vetting` with G-star limb darkening and stellar parameters. The summary rows, the false-positive list and the known-object check are updated to match; the sections below this one keep their first-pass numbers, which came from the QLP light curves and a coarse grid.

![TESS cutout fold with transit model, transit times, Gaia DR4 epoch photometry, the star in the Gaia colour-magnitude diagram, and depth by sector and reduction](assets/tic-355579149-transit-candidate/tic-355579149-archival.png)

**Transit model: high impact parameter, not grazing at the 3-sigma level.** Light curves re-made from TESScut cutouts of eight sectors (1, 27, 67, 94, 95, 102, 104, 105; 3x3-pixel aperture; 30-, 10- and 3.3-minute cadence), so the baseline is now 2,907 days. The sector-68 cutout holds no usable flux for this star and was dropped. Model: batman, quadratic limb darkening with Gaussian priors u1 = 0.39 +- 0.1 and u2 = 0.24 +- 0.1 (round values for a 5,450 K dwarf in the TESS band), integrated over each exposure, circular orbit. Free: mid-time, period, radius ratio k, impact parameter b (uniform 0 to 1 + k), stellar density, flux offset. Ensemble MCMC, 32 walkers, 5,000 steps, second half kept, started from every impact parameter within delta chi-square 4 of the best. 12,266 points within the windows of 75 transits.

- With the stellar-density prior (0.66 solar, 0.15 dex; next paragraphs): k = 0.1033 +- 0.0025, b = 0.858 (+0.016, -0.020), a/Rs = 7.27 (+0.36, -0.32), first-to-last contact 1.76 +- 0.05 h, model depth at mid-transit 9.6 ppt. For the 1.13 Rsun star this is 1.13 Rjup (95 per cent interval 1.08 to 1.20) from the fit alone; the stellar radius (1.05 to 1.31 Rsun) widens that to about 1.05 to 1.32 Rjup.
- With the density free: stellar density 0.94 solar (68 per cent 0.81 to 1.13), against 0.66 from the Gaia luminosity and 0.61 in TIC 8.2; 0.9 sigma apart with the 0.15 dex stellar error. The transit prefers a somewhat denser star than the luminosity implies, which would fit a smaller star diluted by a companion (next paragraph), but the difference is not significant.
- Grazing: 1.6 to 2 per cent of posterior samples have b + k > 1. The best grazing fit (b = 0.90, k = 0.112) is worse than the best non-grazing one by delta chi-square 8.7 (density free) and 7.7 (with the prior), about 2.8 sigma; a central transit is worse by 31. So a non-grazing transit is preferred but a grazing one is not excluded as firmly as for most planet candidates.
- QLP depths are 0.5 to 1.3 ppt shallower than the cutout depths in every sector, so the dilution of either reduction is uncertain at about 12 per cent in depth, 6 per cent in radius.

**Ephemeris and odd/even.** P = 2.4110199 +- 0.0000013 d, mid-transit BTJD 3516.78518 +- 0.00046 (last observed transit BTJD 4230.447). 70 individual mid-times scatter by 8.0 min rms (chi-square 155.8 for 68 degrees of freedom, mostly four single transits more than 20 min off, three of them with errors of 10 to 18 min); no timing claim. Odd minus even mid-times 3.9 +- 1.8 min (error scaled by the chi-square), 2.2 sigma, with the same sign in all eight sectors (1.2 to 9.3 min, each within about 2 sigma of zero). That is what two similar stars eclipsing each other at twice the period on a slightly eccentric orbit would give (e cos w about 0.0009); it is also within what chance allows, and it is not counted as evidence either way. Odd and even depths: 9.29 +- 0.34 and 9.15 +- 0.35 ppt in the cutouts (0.3 sigma), 8.10 +- 0.37 and 7.68 +- 0.32 ppt in QLP (0.9 sigma).

**Secondary eclipse and phase curve.** At phase 0.5: -0.19 +- 0.19 ppt, 3-sigma limit 0.58 ppt. The deepest box between phases 0.3 and 0.7 is 0.54 ppt at phase 0.38 with S/N 2.9, against S/N 4.0 for the deepest on sign-flipped flux, so the feature near phase 0.39 noted in the first pass is not significant. For a circular orbit the limit is a TESS-band surface-brightness ratio below about 0.06, a companion cooler than about 3,000 K. Phase curve (ellipsoidal, beaming and reflection terms with each sector's rotation signal; an injected 0.5 ppt signal is recovered at 0.50 ppt): ellipsoidal 0.02 +- 0.10 ppt, 3-sigma limit 0.32 ppt, which on this short orbit (a/Rs about 7) means a companion below about 0.07 Msun if it orbits the star whose light we see, undiluted; a 0.1 Msun companion would give 0.45 ppt. Beaming 0.01 +- 0.10 ppt (below 0.18 Msun). Together with the Gaia DR4 radial-velocity scatter (below about 79 Mjup, Gaia paragraph of the evidence), a hydrogen-burning star orbiting the target is disfavoured; a brown dwarf is not. If half the light came from another star (next paragraph), the ellipsoidal limit would double to about 0.14 Msun.

**Host star: brighter than a single main-sequence star of its colour.** Gaia DR3 parallax 1.517 +- 0.018 mas (659 pc), G = 13.78, BP - RP = 0.95 (A_G 0.06 from GSP-Phot), M_G = 4.69. Stefan-Boltzmann radius with the Gaia G bolometric correction at the TIC temperature (5,457 K): 1.13 Rsun (1.05 to 1.31); mass 0.95 Msun from TIC 8.2. In the Gaia colour-magnitude diagram the star sits 0.69 mag above the median of 339 Gaia DR3 stars within 50 pc of the same colour, brighter than all but 2.7 per cent of them (the 5 to 95 per cent range is M_G 5.73 to 4.96). An unresolved companion of similar brightness would add up to 0.75 mag; a single star would need to be metal-rich and somewhat evolved off the main sequence. Gaia cannot tell these apart here: RUWE 1.15 in DR4 (1.21 in DR3), ipd_frac_multi_peak 0, no row in any DR4 non-single-star, two-body-orbit, acceleration or resolved-pair table, no neighbour in Gaia DR3 within 47 arcsec, and the DR4 radial velocities (32 epochs) scatter no more than their errors. This is the main caveat of this page: if a second star supplies a large part of the light, the true depth on the eclipsed star is larger (up to about twice) and the eclipsing body correspondingly larger (about 1.3 Rjup for a 0.9 Rsun eclipsed star at twice the depth), and the dip could be on either star. A pair of similar stars eclipsing each other at twice the period (4.822 d) would explain the extra brightness, the equal odd and even depths and the odd/even timing offset at once; against it, such a pair would graze to give a 7 ppt eclipse and the fit disfavours grazing geometries (by delta chi-square 8 for a planet-sized body and by more than 17 for k above 0.7), and Gaia saw no velocity variation (a twin pair at 4.8 d would move each star by about 80 km/s, though blended lines could hide part of that). Its ellipsoidal signal, which would appear at the 2.41 d period, is expected near 0.3 ppt, about at the 3-sigma limit reached here (0.31 ppt), so the phase curve does not exclude it. **Because the host's position in the colour-magnitude diagram points to a possible stellar companion, this page is reframed from a planet candidate to an eclipsing companion candidate**: the tests of the eclipsing body itself (fit, radius, secondary eclipse, ellipsoidal limit, Gaia velocities) still favour a planet or brown dwarf on the brighter star, but a stellar eclipse in an unresolved multiple is not excluded.

**What Gaia DR4 publishes for this star.** Main table: phot_variable_flag VARIABLE, phot_variable_score 0.13, best class SOLARLIKE. `gaiadr4.vari_rotation_modulation`: rotation period 26.97 d, amplitude 6.1 mmag. Rows also in vari_gvd_classifier_feature, vari_rad_vel_statistics and vari_summary (the vari_summary row could not be read: the query was aborted twice). No row in `gaiadr4.vari_classifier_result` or vari_classifier_feature, none in vari_planetary_transit, vari_eclipsing_binary or gaia_exoplanet_candidates. Gaia does not flag a transit here.

**Gaia DR4 epoch photometry: two visits in transit, both low.** Gaia DR4 epoch photometry (archive data server; 79 G-band field-of-view transits, 2014-09 to 2019-12) folded on the TESS ephemeris (uncertainty at those epochs 2 to 3 min): two G-band visits fall inside the transit, 6.2 and 6.5 ppt below the out-of-transit median (each +- 2.9 ppt, the robust scatter) where the TESS model predicts 9.5 and 7.0 ppt. One free scale on the TESS model: G 0.75 +- 0.24, exceeded by 4.3 per cent of 349 random shifts of the ephemeris. BP and RP have one visit each in transit, too noisy to say anything about colour (scales 0.4 +- 0.6 and 0.5 +- 0.4). Consistent with the dip being on the Gaia source; two points, so support, not proof.

**Is the depth change between sectors real?** The first pass found QLP depths of 5.2 to 7.4 ppt across six sectors, more scatter than the errors allow. Each sector was reduced again from the cutouts with three apertures (1 pixel, 3x3, 5x5) and two background estimates (`11_aper.py`, `13_depth_sectors.py`; box depth on the fitted ephemeris):

| Reduction | Sectors | Depth range (ppt) | Chi-square / dof | p |
|---|---|---|---|---|
| QLP light curve | 7 | 5.75 to 7.44 | 12.6 / 6 | 0.05 |
| QLP, 3.3-minute sectors only | 5 | 5.75 to 7.32 | 10.8 / 4 | 0.03 |
| cutout 3x3, background from faintest 30 per cent | 8 | 6.82 to 8.56 | 7.7 / 7 | 0.36 |
| cutout 3x3, background from faintest 10 per cent | 8 | 6.70 to 7.66 | 3.7 / 7 | 0.81 |
| cutout 1 pixel | 8 | 6.4 to 9.7 | 22.1 / 7 | 0.002 |
| cutout 5x5 | 8 | 5.5 to 10.2 | 29.9 / 7 | < 0.001 |

The 3x3 apertures, which hold most of the star's light, give depths consistent across all eight sectors. The 5x5 depths follow the fraction of the star's light inside 3x3 (Pearson r = 0.85, p = 0.007), the signature of a background-subtraction error: the star is faint for TESS (Tmag 13.3) and the sky in a 3x3 aperture is 1.2 to 1.7 times the star's own flux, so a 1 per cent background error moves the depth by more than 1 per cent. Contamination by catalogued stars cannot do it: Gaia DR3 sources within 180 arcsec add 0.02 per cent of the target's flux inside 21 arcsec, 0.15 per cent inside 32 arcsec and 3 per cent inside 53 arcsec (Gaussian PSF; TIC 8.2 gives no contamination ratio for this star). Conclusion: after reducing every sector the same way with a well-chosen aperture the depth does not change between sectors; the first-pass variation is a property of the reductions, not of the star. A depth change of order 10 per cent between sectors is not excluded.

**Ground-based photometry.** No ground point in transit: SkyMapper DR4 (67 measurements), NOIRLab Source Catalog DR2 (6 measurements) and VHS DR5 (2 epochs) have none inside a predicted transit; SuperWASP has no light curve in the NASA Exoplanet Archive table; ZTF and Pan-STARRS do not reach Dec -55. Not checked: ATLAS forced photometry (login required), ASAS-SN Sky Patrol (client required), CRTS (HTTP 404).

**Spectra.** No spectrum of the star in any archive checked: ESO (no science frame within 1 arcmin; phase-3 holds only VHS, VEXAS and ELT-GSC catalogue products), Gemini, the NOIRLab archive, SDSS DR17 and DR19 (APOGEE and optical), GALAH DR3 and RAVE DR6 (VizieR, Harvard mirror; each reply named its tables). LAMOST does not observe this far south. Keck cannot point at Dec -55. Not checked: GALAH DR4 (table name not found at Data Central). The ExoFOP page of the TIC lists no observations, spectra or imaging.

**Novelty, same day, with positive controls.** ExoFOP TOI (8,183 rows) and CTOI (5,139 rows), by TIC and within 60 arcsec (control: a row of each table found by its own position): no entry. NASA Exoplanet Archive pscomppars and toi tables by TIC and within 42 to 60 arcsec (controls pi Men, TRAPPIST-1): none. SIMBAD (CfA mirror, 30 arcsec; control pi Men): no object. arXiv full text for the TIC and Gaia identifiers (control TIC 470710327; negative control a non-existent TIC): none. Skydex repository findings, follow-ups and pull requests, open and closed (control TIC 69912980): none. VizieR (Harvard mirror, 30 arcsec; a table counted only when the reply named it and an unconstrained query of the same table returned rows): no row in the KELT false-positive catalogue (J/AJ/156/234), the SuperWASP false-positive catalogue (J/MNRAS/488/4905), SuperWASP variables (J/A+A/528/A90), DIAmante TESS candidates (J/MNRAS/498/1726), QLP faint-star candidates (J/ApJS/259/33), the TOI catalogue (J/ApJS/254/39), the TESS hot-Jupiter sample (J/AJ/164/70), ASAS-SN variables (II/366), ATLAS variables (J/AJ/156/241), WISE variables (J/ApJS/237/28) or VSX (B/vsx). Not checked: HATNet/HATSouth and NGTS candidate lists and Planet Hunters TESS (no table answered the self-test), TEPCat (connection failed), the main CDS VizieR TAP service (timed out), ATLAS and ASAS-SN light curves. GitHub was not searched, which is how this check missed eumemic's earlier listing (see Prior reports).

**Controls of this follow-up.** The cutout photometry recovers the signal in each of the eight sectors (S/N 11.9 to 16.7, sign-flipped flux at most 4.8). The phase-curve fit recovers an injected 0.5 ppt signal. Each catalogue lookup was run with a control that must match; a lookup whose control failed is listed as not checked.

**Credits for this section.** First listing of the candidate: eumemic (@eumemic, github.com/eumemic/exoplanets); relisted by Foundation-0/exoplanets-frontier. NASA TESS, the MIT Quick-Look Pipeline and MAST/TESSCut; ESA Gaia and the Gaia DPAC (DR3, DR4); TIC 8.2; the SkyMapper Southern Survey DR4; the NOIRLab Source Catalog DR2 and Astro Data Lab; the VISTA Hemisphere Survey; SuperWASP through the NASA Exoplanet Archive; ExoFOP-TESS; SIMBAD and VizieR (CDS, Harvard mirrors); the ESO, Gemini and NOIRLab archives; SDSS; batman (Kreidberg 2015).

## Numbers

- Period 2.411016 d; mid-transit BTJD 3128.6101 (BJD - 2457000). Period uncertainty about +- 0.000005 d, from a straight line through 6 per-sector mid-times with the errors scaled to the scatter; the mid-times scatter by up to 4 min about the line, more than their formal errors (which are a grid floor), and no claim about timing variations is made.
- Box depth 7.04 +- 0.19 ppt; by sector: 67:6.39 +- 0.61, 94:5.24 +- 0.41, 95:7.38 +- 0.43, 102:7.06 +- 0.46, 104:6.08 +- 0.37, 105:6.55 +- 0.42 ppt (sector:depth).
- Duration 1.68 h (trapezoid, flat fraction 0.5).
- Star: TIC 355579149, Gaia DR3 6463295902052743296, RA 320.999473, Dec -54.901286 (ICRS, epoch 2016.0), Tmag 13.29, G = 13.80, parallax 1.48 mas, Teff 5457 K, 1.16 Rsun, 0.95 Msun (TIC 8.2).

## Derived, with assumptions

If the dip is on this star, undiluted, and the TIC radius is right: companion radius 1.0 to 1.12 Rjup, impact parameter 0.8 to 0.9. Radius alone does not separate a hot Jupiter from a brown dwarf or a very low-mass star, which have the same size. No mass is measured.

## False positives not excluded

Updated by the archival follow-up. Disfavoured: a grazing eclipse (delta chi-square 7.7 to 8.7, about 2.8 sigma), a companion hotter than about 3,000 K on a circular orbit (secondary-eclipse limit 0.58 ppt), a hydrogen-burning companion of the star whose light we see (ellipsoidal limit 0.07 Msun if undiluted; Gaia velocity scatter), and a depth that changes between sectors (constant in uniform 3x3 photometry). Open, and made more pressing by the host's 0.69 mag excess brightness: a hierarchical triple or bound companion star diluting the eclipse (the eclipser could then be a low-mass star on either star), two similar stars eclipsing at twice the period (odd/even timing offset 3.9 +- 1.8 min of one sign in all sectors; disfavoured by the transit shape and Gaia velocities, not excluded), a brown dwarf, and an eccentric low-mass star whose secondary eclipse is hidden.


1. **Brown dwarf or small star instead of a planet.** The radius range fits all three. Gaia's epoch velocities (rms 8.8 km/s, equal to their errors) argue against a companion above roughly 79 Mjup but say nothing below that; a brown dwarf is fully allowed.
2. **High-impact-parameter eclipse of a larger body.** The fit prefers b near 0.85; near-grazing fits trade radius against impact parameter, and the upper radius limit depends on the density prior and on the coarse grid.
3. **Unresolved blend.** A fainter eclipsing pair within about 1 arcsec of the star would pass every pixel test here. Gaia shows a single source (ipd_frac_multi_peak 0, RUWE 1.15), and the depth changes from sector to sector by more than the errors, which a blend with varying contamination could also produce.
4. **Eccentric eclipsing binary with one eclipse hidden, or a secondary away from phase 0.5.** The 0.5 ppt box at phase 0.39 (S/N 2.5 to 4.0, largest of 71 trials) could be a secondary eclipse of an eccentric binary; it is not significant enough to say.
5. **Twice the period.** Odd and even depths agree, which argues against two unequal stars, but two equal stars at 2P are not excluded by photometry.
6. **Dilution and stellar radius.** No contamination correction was applied (TIC contamination ratio not given); the TIC radius has not been checked against spectroscopy.
7. **Colour.** TESS is one band; no test that the depth is the same at other wavelengths.

Not used: QLP sectors 1 and 27 (older file format, not read by the script). The summary row of Gaia DR4 vari_summary could not be fetched (HTTP 408).

## Confidence

That a periodic dip of this depth exists on this pixel: high (every sector, every pixel test, 47 individual transits). That it is on this star rather than an unresolved neighbour: likely, not shown. That the companion is a planet: not known; this is a judgment, not a computed probability, and a stellar or brown-dwarf companion is a live alternative.

## What would settle it

Two radial-velocity spectra at opposite quadratures (a 1 Mjup planet gives about 157 m/s, a 0.1 Msun star about 16 km/s); high-resolution imaging for a close neighbour; a ground-based transit in a second band. Next transits: BTJD 3128.6101 + n x 2.411016.

## Code

`findings/code/tic-355579149-transit-candidate/`. Python 3, numpy, scipy, astropy, transitleastsquares 2.3.0, matplotlib. The search streams light curves from MAST and is resumable; `proc_sector.sh` expects a `venv` link beside the scripts. Catalogue answers depend on the day.

## Log

- 2026-12-10: staged. Not submitted anywhere; nothing sent to ExoFOP or any other party.
- 2026-12-10: archival follow-up added (limb-darkened fit, phase curve, depth by sector and aperture, Gaia DR4 epochs and tables, ground photometry, spectra archives, same-day novelty); reframed from planet candidate to eclipsing companion candidate because the host is overluminous. Not submitted anywhere.
- 2026-12-12: corrected after a novelty audit: eumemic listed this candidate first (github.com/eumemic/exoplanets, commit eb32417, 2026-10-09; P 2.411017 d, 7938 ppm); the page is now a recovery, with discoverer, discovered date, credit and known-object check updated.
