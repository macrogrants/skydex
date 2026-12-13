---
id: tic-219329329-transit-candidate
name: TIC 219329329 (planet candidate)
batch_count: null
short_description: "Independent recovery of a 3.48-day, 0.7 per cent transit on a late-F star first reported by eumemic"
claim: "Independent recovery and characterisation of a planet candidate first reported by eumemic (github.com/eumemic/exoplanets, commit eb32417, 2026-10-09: P 3.48114 +- 0.00047 d, 7239 ppm, top-ranked tier S, TRICERATOPS FPP 0.10, 0.18 with MOLUSC) and reported again by Walter R. Romero (Zenodo doi:10.5281/zenodo.25018812, 2026-12-09: P 3.481581 d, 8.84 ppt). TIC 219329329 (Tmag 12.4, late-F) shows a 7.2 ppt, 1.9 h dip every 3.48157 d in TESS QLP sectors 68, 95, 102, 103, 104, 105 (37 transits measured), centred on the star in difference images of all 6 sectors examined. Our novelty check of 2026-12-10 missed both earlier reports. It is a planet candidate (about 1.1 to 1.2 Rjup if on target and undiluted); a high-impact-parameter eclipse by a brown dwarf or small star and an unresolved blend are not excluded. Gaia DR4 also flags the star as a probable transit host: its variability classifier (table vari_classifier_result) gives the exoplanet-transit class EP probability 0.93 (multiclass) and 0.81 (one-vs-rest) without assigning a best class, and its periodogram features hold a frequency at 3/2 of the transit frequency; Gaia publishes no period, epoch or transit-table entry. Our archival characterisation: a limb-darkened fit gives b = 0.86 and 1.16 Rjup and disfavours a grazing eclipse (delta chi-square 11.7), no secondary eclipse is seen (< 0.34 ppt), and four Gaia DR4 epochs inside transits are low by about the TESS depth."
claim_type: recovery
status: candidate
kind: transiting planet candidate
moving: false
discoverer: "eumemic (@eumemic); Walter R. Romero; independent recovery: Tim Lantin (@timlantin)"
discovered_date: "2026-10-09"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/tic-219329329-transit-candidate/tic-219329329.png
  figure_caption: "Left: all QLP sectors folded on the period, within 0.5 d of mid-transit. Second panel: the transit with 15-minute median bins. Right: difference images (out of transit minus in transit) of three sectors; + target, x centroid."
coords:
  ra_deg: 335.349506
  dec_deg: -55.837411
  epoch_mjd: 57388.0
identifiers:
  - "TIC 219329329"
  - "Gaia DR3 6507925182103208960"
summary_rows:
  - label: period
    value: "3.48157 d"
    dim: "straight line through one mid-time per sector; no formal error"
  - label: mid-transit
    value: "BTJD 3157.5346"
  - label: depth
    value: "7.21 ppt"
    dim: "+- 0.11 ppt; box depth, undiluted"
  - label: duration
    value: "1.9 h"
    dim: "trapezoid, first to last contact"
  - label: transits measured
    value: "37 in 6 sectors, 37 at 3 sigma or more"
  - label: host
    value: "Tmag 12.41, Teff 6093 K, 1.21 Rsun, 1.14 Msun (TIC 8.2)"
  - label: impact parameter
    value: "0.86 (0.84 to 0.87)"
    dim: "batman MCMC on TESScut photometry of 6 sectors, 68 per cent (archival follow-up); first pass 0.85 to 0.90"
  - label: size if on target and undiluted
    value: "1.16 Rjup (1.12 to 1.21)"
    dim: "radius ratio 0.102, 95 per cent, star 1.17 Rsun; stellar-radius range widens it to 1.09 to 1.33; QLP depth gives about 6 per cent less"
  - label: grazing or not
    value: "not grazing preferred, delta chi-square 11.7"
    dim: "best grazing against best non-grazing fit; 0.2 per cent of posterior samples grazing"
  - label: stellar density from the transit
    value: "0.85 solar (0.76 to 0.95)"
    dim: "star: 0.70 (Gaia luminosity) and 0.65 (TIC 8.2)"
  - label: secondary eclipse
    value: "< 0.34 ppt (3 sigma)"
    dim: "companion cooler than about 2,900 K for a circular orbit"
  - label: companion mass limits
    value: "< 0.26 Msun (ellipsoidal), about 55 Mjup (Gaia RV scatter)"
    dim: "phase curve 3-sigma limit; Gaia DR4 velocity summary statistics, rough"
  - label: Gaia DR4 epoch photometry
    value: "4 G-band visits in transit, scale 0.78 +- 0.08 of the TESS depth"
    dim: "exceeded at 3 per cent of random ephemeris shifts"
  - label: difference image
    value: "on target in 6 of 6 sectors: centroid 0.8 to 4.8 arcsec from the star"
  - label: Gaia
    value: "RUWE 1.38 (DR4), 1.27 (DR3); DR4 variability flag VARIABLE"
  - label: Gaia DR4 classifier
    value: "class EP (exoplanet transit) probability 0.93"
    dim: "table vari_classifier_result: Multiclass 0.925, one-vs-rest 0.81 (and OTHER 0.86), no best class; vari_classifier_feature hybrid frequency 0.4308 per day = 1.5 x the transit frequency; no period, not in vari_planetary_transit"
  - label: host in the colour-magnitude diagram
    value: "on the main sequence, 0.11 mag above the 50-pc median"
  - label: status
    value: "planet candidate; a brown-dwarf companion and a blend are not excluded"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 3.48157 d), within 6 h of mid-transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 219329329 - QLP sectors 68, 95, 102, 103, 104, 105, 15-minute bins (median)"
        points: [[-0.07031, 0.22, 0.29], [-0.06732, 0.05, 0.26], [-0.06433, -0.02, 0.29], [-0.06133, 0.91, 0.28], [-0.05834, 0.32, 0.27], [-0.05535, 0.54, 0.3], [-0.05236, 0.32, 0.26], [-0.04937, 0.41, 0.27], [-0.04638, 0.63, 0.27], [-0.04338, 0.17, 0.24], [-0.04039, 0.49, 0.28], [-0.0374, 0.38, 0.27], [-0.03441, 0.99, 0.26], [-0.03142, 0.93, 0.28], [-0.02842, 0.99, 0.28], [-0.02543, 0.45, 0.25], [-0.02244, 0.87, 0.26], [-0.01945, 0.68, 0.28], [-0.01646, 1.02, 0.28], [-0.01346, 0.27, 0.32], [-0.01047, -0.6, 0.32], [-0.00748, -4.44, 0.31], [-0.00449, -6.99, 0.32], [-0.0015, -7.28, 0.26], [0.0015, -7.56, 0.3], [0.00449, -7.01, 0.26], [0.00748, -4.38, 0.3], [0.01047, -1.09, 0.3], [0.01346, 0.66, 0.28], [0.01646, 0.35, 0.29], [0.01945, 1.0, 0.28], [0.02244, 0.95, 0.25], [0.02543, 1.01, 0.3], [0.02842, 1.17, 0.28], [0.03142, 0.63, 0.31], [0.03441, 0.99, 0.3], [0.0374, 0.17, 0.26], [0.04039, 0.56, 0.27], [0.04338, 0.62, 0.3], [0.04638, 0.53, 0.3], [0.04937, 0.77, 0.31], [0.05236, 0.7, 0.31], [0.05535, 1.1, 0.3], [0.05834, 0.12, 0.28], [0.06133, 0.75, 0.29], [0.06433, 0.15, 0.29], [0.06732, 0.32, 0.24], [0.07031, -0.11, 0.28]]
reproduce:
  command: "python3 findings/code/tic-219329329-transit-candidate/local_run.py 102 && bash findings/code/tic-219329329-transit-candidate/proc_sector.sh 102 . && python3 findings/code/tic-219329329-transit-candidate/24_planet_lists.py clean.csv planet_lists.csv && python3 findings/code/tic-219329329-transit-candidate/25_deep.py clean_unlisted.csv deep && python3 findings/code/tic-219329329-transit-candidate/28_fit.py 219329329 deep 1.20668 1.14 6093 && python3 findings/code/tic-219329329-transit-candidate/30_candidate.py 219329329 335.349506 -55.837411 deep 68,95,102,103,104,105 cand"
  files:
    - path: findings/code/tic-219329329-transit-candidate/CRITERIA_transits.txt
      label: "Selection rules, written before any search output existed, with dated notes"
    - path: findings/code/tic-219329329-transit-candidate/local_run.py
      label: "Streamed search of one QLP sector: star selection, Transit Least Squares on real and mirrored flux, single-event search"
    - path: findings/code/tic-219329329-transit-candidate/tlscore.py
      label: "The Transit Least Squares call and the single-event box search"
    - path: findings/code/tic-219329329-transit-candidate/core.py
      label: "Light-curve cleaning and binning"
    - path: findings/code/tic-219329329-transit-candidate/22_select_stream.py
      label: "Rules T, S and E, mirrored-flux control counts, blind recovery of TOIs"
    - path: findings/code/tic-219329329-transit-candidate/proc_sector.sh
      label: "Driver: selection, catalogue triage, pixel vetting for one sector"
    - path: findings/code/tic-219329329-transit-candidate/05_known_hits.py
      label: "Catalogue triage of hits (VizieR variability tables, Gaia DR3 variability and NSS)"
    - path: findings/code/tic-219329329-transit-candidate/05b_wide.py
      label: "Period match against catalogued variables within 150 arcsec"
    - path: findings/code/tic-219329329-transit-candidate/05c_kostov.py
      label: "Kostov+ 2025 eclipsing-binary candidate list"
    - path: findings/code/tic-219329329-transit-candidate/08_triage.py
      label: "Combines the triage"
    - path: findings/code/tic-219329329-transit-candidate/06_vet.py
      label: "Pixel vetting: difference image, centroid, own aperture, second sector, Gaia neighbours"
    - path: findings/code/tic-219329329-transit-candidate/vetlib.py
      label: "TESScut and image helpers"
    - path: findings/code/tic-219329329-transit-candidate/10_assemble.py
      label: "Pixel rules V1 to V7"
    - path: findings/code/tic-219329329-transit-candidate/24_planet_lists.py
      label: "TOI, CTOI, Exoplanet Archive and TCE lookups with controls"
    - path: findings/code/tic-219329329-transit-candidate/25_deep.py
      label: "All-sector check and grading"
    - path: findings/code/tic-219329329-transit-candidate/09_novelty_final.py
      label: "Novelty check on the day with positive controls"
    - path: findings/code/tic-219329329-transit-candidate/novx.py
      label: "Exoplanet Archive and TCE lookups"
    - path: findings/code/tic-219329329-transit-candidate/26_planet_tables.py
      label: "Planet-candidate tables at VizieR, Gaia DR3 planetary transits"
    - path: findings/code/tic-219329329-transit-candidate/27_positional.py
      label: "Positional TOI, CTOI, Exoplanet Archive and SIMBAD check"
    - path: findings/code/tic-219329329-transit-candidate/29_gaia_dr4.py
      label: "Gaia DR4 main-table flags, DR4 variability and NSS tables, neighbours"
    - path: findings/code/tic-219329329-transit-candidate/29b_dr4_rows.py
      label: "Rows of the DR4 variability tables that hold the star"
    - path: findings/code/tic-219329329-transit-candidate/28_fit.py
      label: "Limb-darkened fit on a grid of impact parameters"
    - path: findings/code/tic-219329329-transit-candidate/30_candidate.py
      label: "Per-transit depths, difference image in every sector, figure"
    - path: findings/code/tic-219329329-transit-candidate/31_make_finding.py
      label: "Writes this page from the tables"
    - path: findings/code/tic-219329329-transit-candidate/tap.py
      label: "TAP helper"
    - path: findings/code/tic-219329329-transit-candidate/candidate.json
      label: "Ephemeris, depth, per-sector pixel results"
    - path: findings/code/tic-219329329-transit-candidate/fit.json
      label: "Fit grid: chi-square, radius ratio and density at each impact parameter"
    - path: findings/code/tic-219329329-transit-candidate/epochs.csv
      label: "Depth at every predicted transit time"
    - path: findings/code/tic-219329329-transit-candidate/fold.csv
      label: "The folded bins shown on this page"
    - path: findings/code/tic-219329329-transit-candidate/deep_s102.csv
      label: "All-sector check of the sector-102 pixel-clean, unlisted hits, with grade and reason"
    - path: findings/code/tic-219329329-transit-candidate/deep_s94.csv
      label: "The same for sector 94"
    - path: findings/code/tic-219329329-transit-candidate/vetted_s102.csv
      label: "Pixel vetting of every queued sector-102 hit, with verdict"
    - path: findings/code/tic-219329329-transit-candidate/vetted_s94.csv
      label: "The same for sector 94"
    - path: findings/code/tic-219329329-transit-candidate/planet_lists_s102.csv
      label: "Planet-list lookups for the sector-102 pixel-clean hits"
    - path: findings/code/tic-219329329-transit-candidate/planet_lists_s94.csv
      label: "The same for sector 94"
    - path: findings/code/tic-219329329-transit-candidate/counts_s102.json
      label: "Counts: selection, control, rule E, TOI recovery (sector 102)"
    - path: findings/code/tic-219329329-transit-candidate/counts_s94.json
      label: "The same for sector 94"
    - path: findings/code/tic-219329329-transit-candidate/novelty.csv
      label: "Novelty lookups for the stars that reached the last step"
    - path: findings/code/tic-219329329-transit-candidate/novelty_log.json
      label: "Positive and negative controls of each novelty path"
    - path: findings/code/tic-219329329-transit-candidate/planet_tables.json
      label: "VizieR planet-candidate tables and controls"
    - path: findings/code/tic-219329329-transit-candidate/positional.json
      label: "Positional planet-list and SIMBAD check with controls"
    - path: findings/code/tic-219329329-transit-candidate/gaia_dr4.json
      label: "Gaia DR4 and DR3 rows and neighbours"
    - path: findings/code/tic-219329329-transit-candidate/dr4_rows.json
      label: "Rows of the DR4 variability tables"
    - path: findings/code/tic-219329329-transit-candidate/extra.json
      label: "Period error, Gaia radial-velocity scatter and the companion mass it allows"
    - path: findings/code/tic-219329329-transit-candidate/skydex_check.csv
      label: "Skydex repository and pull-request check"
    - path: findings/code/tic-219329329-transit-candidate/archival/fit_219329329.json
      label: "Archival follow-up: ephemeris, transit-model posteriors (density free and with prior), impact-parameter grid, transit times"
    - path: findings/code/tic-219329329-transit-candidate/archival/phasecurve_219329329.json
      label: "Archival follow-up: phase-curve harmonics, companion-mass limits, secondary eclipse"
    - path: findings/code/tic-219329329-transit-candidate/archival/oddeven_219329329.json
      label: "Archival follow-up: odd and even depths on the fitted ephemeris"
    - path: findings/code/tic-219329329-transit-candidate/archival/stellar_219329329.json
      label: "Archival follow-up: stellar radius, density and place against the 50-pc main sequence"
    - path: findings/code/tic-219329329-transit-candidate/archival/gaia_epochs_219329329.json
      label: "Archival follow-up: Gaia DR4 epoch photometry folded on the ephemeris"
    - path: findings/code/tic-219329329-transit-candidate/archival/gaia_ep_219T.csv
      label: "Archival follow-up: Gaia DR4 epoch photometry of the star (ESA archive data server)"
    - path: findings/code/tic-219329329-transit-candidate/archival/dr4_feat.json
      label: "Archival follow-up: Gaia DR4 vari_summary, vari_classifier_feature and vari_gvd_classifier_feature rows of both stars of the batch"
    - path: findings/code/tic-219329329-transit-candidate/archival/aper_219329329.json
      label: "Archival follow-up: depth by sector, aperture and background estimate"
    - path: findings/code/tic-219329329-transit-candidate/archival/depth_sectors_219329329.json
      label: "Archival follow-up: chi-square of the per-sector depths for each reduction"
    - path: findings/code/tic-219329329-transit-candidate/archival/contam_219329329.json
      label: "Archival follow-up: TIC row and Gaia DR3 neighbours, contamination by aperture radius"
    - path: findings/code/tic-219329329-transit-candidate/archival/ground_219329329.json
      label: "Archival follow-up: ground-survey epochs with transit phases"
    - path: findings/code/tic-219329329-transit-candidate/archival/ground_summary_219329329.json
      label: "Archival follow-up: ground-survey points in or near transit"
    - path: findings/code/tic-219329329-transit-candidate/archival/skymapper_night_219329329.json
      label: "Archival follow-up: the SkyMapper night in transit, combined"
    - path: findings/code/tic-219329329-transit-candidate/archival/archives_219329329.json
      label: "Archival follow-up: spectral archives, ExoFOP, Exoplanet Archive"
    - path: findings/code/tic-219329329-transit-candidate/archival/archives_b_219329329.json
      label: "Archival follow-up: ESO archive and CRTS"
    - path: findings/code/tic-219329329-transit-candidate/archival/archives_c_219329329.json
      label: "Archival follow-up: SIMBAD, arXiv, LAMOST, GALAH, RAVE, VSX with controls"
    - path: findings/code/tic-219329329-transit-candidate/archival/archives_d_219329329.json
      label: "Archival follow-up: TOI, CTOI, Exoplanet Archive by position, ground-survey candidate lists"
    - path: findings/code/tic-219329329-transit-candidate/archival/skydex_check_archival.txt
      label: "Archival follow-up: Skydex repository and pull-request search with control"
    - path: findings/code/tic-219329329-transit-candidate/archival/stars.py
      label: "Archival follow-up script (stars.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/01_lcget.py
      label: "Archival follow-up script (01_lcget.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/02_fit.py
      label: "Archival follow-up script (02_fit.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/03_phasecurve.py
      label: "Archival follow-up script (03_phasecurve.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/04_ground.py
      label: "Archival follow-up script (04_ground.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/05c_stellar_fgk.py
      label: "Archival follow-up script (05c_stellar_fgk.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/06_gaia_epochs.py
      label: "Archival follow-up script (06_gaia_epochs.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/07_archives.py
      label: "Archival follow-up script (07_archives.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/07b_eso_crts.py
      label: "Archival follow-up script (07b_eso_crts.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/07c_more.py
      label: "Archival follow-up script (07c_more.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/07d_groundlists.py
      label: "Archival follow-up script (07d_groundlists.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/08b_fig.py
      label: "Archival follow-up script (08b_fig.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/09_ground_summary.py
      label: "Archival follow-up script (09_ground_summary.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/11_aper.py
      label: "Archival follow-up script (11_aper.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/12_contam.py
      label: "Archival follow-up script (12_contam.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/13_depth_sectors.py
      label: "Archival follow-up script (13_depth_sectors.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/14_oddeven.py
      label: "Archival follow-up script (14_oddeven.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/15_skymapper_night.py
      label: "Archival follow-up script (15_skymapper_night.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/g5.py
      label: "Archival follow-up script (g5.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/g6_dr4feat.py
      label: "Archival follow-up script (g6_dr4feat.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/g1.py
      label: "Archival follow-up script (g1.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/tap.py
      label: "Archival follow-up script (tap.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/lcm.py
      label: "Archival follow-up script (lcm.py)"
    - path: findings/code/tic-219329329-transit-candidate/archival/d9lib.py
      label: "Archival follow-up script (d9lib.py)"
  repo: null
  data_inputs: "TESS QLP light curves (HLSP, sectors 68, 95, 102, 103, 104, 105) and TESScut FFI cutouts from MAST; TIC 8.2 (MAST); Gaia DR3 and DR4 incl. DR4 epoch photometry (ESA archive); SkyMapper DR4, NOIRLab Source Catalog DR2, VHS DR5; ExoFOP-TESS TOI and CTOI tables; NASA Exoplanet Archive; ESO, Gemini, NOIRLab and SDSS archives; all public"
credit:
  observed_by: "NASA TESS; ESA Gaia"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP) and TESS full-frame images served by MAST TESScut"
  found_by: "First reported by eumemic (@eumemic; github.com/eumemic/exoplanets, 2026-10-09), then by Walter R. Romero (Zenodo doi:10.5281/zenodo.25018812, 2026-12-09); independently recovered and characterised by Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 68, 95, 102, 103, 104, 105 and TESScut cutouts as held at MAST on 2026-12-10; Gaia DR3 and DR4"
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
    - "Archival follow-up, same day: ExoFOP TOI/CTOI by TIC and 60 arcsec, Exoplanet Archive by TIC and position, SIMBAD CfA 30 arcsec, arXiv, Skydex repository and PRs, each with a control; VizieR (Harvard) ground-survey and TESS candidate lists: KELT and SuperWASP false positives, SuperWASP variables, DIAmante, QLP faint-star, TOI catalogue, TESS hot Jupiters, ASAS-SN, ATLAS, WISE variables, VSX; spectra: ESO, Gemini, NOIRLab, SDSS DR17/DR19, GALAH DR3, RAVE DR6, LAMOST; Gaia DR4 vari_summary and vari_classifier_feature"
  result: "Correction (2026-12-12): this check missed two earlier public reports of the same candidate. eumemic listed it first in github.com/eumemic/exoplanets (candidates/allsky/TIC219329329_P3.481 and results_public/candidates_allsky.csv, commit eb32417, 2026-10-09T03:34:54Z: P 3.48114 +- 0.00047 d, depth 7239 ppm, top-ranked tier S, TRICERATOPS FPP 0.10, 0.18 with MOLUSC); Foundation-0/exoplanets-frontier relisted that candidate on 2026-11-13; Walter R. Romero reported it on Zenodo (doi:10.5281/zenodo.25018812, 2026-12-09 17:23 UTC: P 3.481581 +- 0.000007 d, 8.84 ppt, Gaia DR4 RV limit K < 2.6 km/s). None of the sources below covers GitHub repositories or Zenodo, and Romero's record was already cited in the prior-check file of another Skydex entry (findings/code/gaia-dr4-2025509879656895616/research/prior-check.json) before this page was merged; we did not search for it. Original result as first posted: No entry for TIC 219329329 or within the search radius in the TOI, CTOI, Exoplanet Archive, TCE, VSX, SIMBAD, Villanova, VizieR and arXiv lookups; every counted lookup's positive control passed and none returned an error. Gaia: DR3 gives no variability flag and non_single_star = 0. The Gaia DR4 main table flags the star VARIABLE (score 0.97, best class none). DR4 rows exist in vari_classifier_feature, vari_classifier_result, vari_gvd_classifier_feature, vari_rad_vel_statistics, vari_summary, vari_unsupervised; there is no row in vari_planetary_transit, vari_eclipsing_binary, any NSS or two-body-orbit table, or gaia_exoplanet_candidates. The DR4 classifier table gives this star a high probability for the class EP (exoplanet transit): 0.93 from the multiclass classifier and 0.81 from the one-vs-rest classifier, with no best class assigned, no period and no entry in the DR4 planetary-transit table. Gaia therefore already hints at transit-like dips here; it publishes no ephemeris. So the star is a catalogued Gaia DR4 variable; the periodic transit is what is not catalogued. Archival follow-up (same day): all repeated lookups still empty with passing controls; no spectrum in ESO, Gemini, NOIRLab, SDSS, GALAH DR3 or RAVE DR6 (LAMOST does not reach this declination). Gaia DR4 vari_summary (now read): 95 G transits, magnitude skewness +2.1, in_vari_planetary_transit false; vari_classifier_feature: hybrid frequency 0.430801 per day, 1.5 times the TESS transit frequency within Gaia's resolution. Not checked: HATNet/HATSouth, NGTS and Planet Hunters TESS lists (VizieR self-test failed), TEPCat (connection failed), the main CDS VizieR service (timed out), GALAH DR4, ATLAS and ASAS-SN light curves, CRTS (HTTP 404), NASA ADS full text."
reported_to: "not yet"
---
## Prior reports

This candidate was not new when we posted it. eumemic reported it first, in the public repository github.com/eumemic/exoplanets (candidate folder `candidates/allsky/TIC219329329_P3.481` and `results_public/candidates_allsky.csv`, commit eb32417, 2026-10-09T03:34:54Z): P = 3.48114 +- 0.00047 d, depth 7239 ppm, ranked in the top tier (S), TRICERATOPS false-positive probability 0.10 (0.18 with MOLUSC). Foundation-0/exoplanets-frontier relisted eumemic's candidate on 2026-11-13. Walter R. Romero then reported it independently on Zenodo ("TIC 219329329: a new transiting planet candidate from TESS full-frame images", doi:10.5281/zenodo.25018812, 2026-12-09 17:23 UTC): P = 3.481581 +- 0.000007 d, depth 8.84 ppt, and a Gaia DR4 radial-velocity limit K < 2.6 km/s. Our novelty check of 2026-12-10 did not search GitHub or Zenodo and missed both; Romero's record was already cited in the prior-check file of another Skydex entry (`findings/code/gaia-dr4-2025509879656895616/research/prior-check.json`) before this page was merged. Everything below is our independent recovery and characterisation of their candidate. Our period (3.4815884 +- 0.0000032 d) agrees with both earlier periods within about 1 sigma.

## Evidence

![Folded light curve and difference images](assets/tic-219329329-transit-candidate/tic-219329329.png)

**Search.** Transit Least Squares on TESS QLP light curves of dwarfs (TIC radius up to 1.5 Rsun) at galactic latitude |b| > 20 deg, with rules written down before any search output existed (`CRITERIA_transits.txt`): SDE >= 9, S/N >= 8, depth 0.05 to 1 per cent, at least 3 transits, odd/even within 3 sigma, no dip at phase 0.5, duration consistent with the star's density. Sector 102: 165,074 dwarfs searched. Sector 94: 261,385. TIC 219329329 was found in sector 102; sector-102 detection: P = 3.4835 d, SDE 19.0, 6 transits.

**All sectors.** Every QLP sector with a 200-second light curve of the star was then joined (68, 95, 102, 103, 104, 105) and the dip measured at each predicted time: 37 transits measured, 37 of them at 3 sigma or more. Chi-square of the individual depths about their weighted mean is 43.9 for 36 degrees of freedom, so the transits are consistent with one depth. Odd transits 7.11 ppt, even 7.20 ppt (0.4 sigma apart). The deepest box anywhere between phases 0.15 and 0.85 has S/N 3.1 (at phase 0.33), the largest of 71 trials: no secondary eclipse is detected. A box of the same width at 2,000 random phases gives at most 0.49 ppt (rms 0.152 ppt) against 7.21 ppt at the transit.

**On target, sector by sector.** Difference image (out-of-transit minus in-transit frames, TESScut 11x11 pixels) with a Gaussian centroid, and the difference at the target pixel compared with the same statistic at 40 other phases. A TESS pixel is 21 arcsec.

| Sector | Box depth (ppt) | Difference-image centroid from star (arcsec) | Target pixel / null scatter | Transits in image |
|---|---|---|---|---|
| 68 | 7.01 +- 0.33 | 1.2 | 14.5 | 8 |
| 95 | 7.30 +- 0.27 | 0.8 | 8.0 | 6 |
| 102 | 7.38 +- 0.28 | 3.7 | 15.4 | 6 |
| 103 | 7.06 +- 0.25 | 2.0 | 21.4 | 8 |
| 104 | 7.47 +- 0.26 | 4.8 | 2.6 | 7 |
| 105 | 6.71 +- 0.28 | 3.1 | 13.0 | 6 |

Gaia DR3 neighbours: 2 other Gaia DR3 sources within 42 arcsec, the brightest G = 20.5 at 41 arcsec; none is bright enough to produce the dip even if fully eclipsed. The first-pass pixel vetting of the detection sector also passed the split-half centroid test and an independent 3x3-pixel aperture light curve from the cutout (depth 8.4 ppt, S/N 26).

**Limb-darkened fit.** Own numerical model (quadratic law, u = 0.32, 0.22, integrated over the exposure; checked against the analytic small-planet depth), 9,003 points near transit, circular orbit. For each impact parameter on a grid the radius ratio, stellar density (Gaussian prior on log density from the TIC, 0.2 dex) and mid-time were optimised. Best fit: b = 0.9, radius ratio 0.0985, density 0.6 solar (TIC: 0.65), reduced chi-square 1.02. Allowed within delta chi-square 9: b = 0.85 to 0.9, radius ratio 0.0926 to 0.0985, i.e. 1.09 to 1.16 Rjup for the TIC radius of 1.21 Rsun. The grid step is 0.05 between 0.75 and 1 and 0.1 elsewhere in b, so the limits are that coarse. The transit is far from central; b + k stays just below 1 in the allowed range, so a fully grazing geometry is not required, but it is close.

**Gaia.** RUWE 1.38 in DR4 and 1.27 in DR3, below the usual 1.4 limit but not far below it in DR4; an unresolved companion is not ruled out by astrometry. ipd_frac_multi_peak = 0. DR4 radial velocity -0.9 +- 0.6 km/s from 60 transits, not flagged SB2. Gaia DR4 vari_rad_vel_statistics: 57 epoch velocities over 1903 d, standard deviation 4.8 km/s (MAD 5.0), which is 1.01 times the rms of their errors, so Gaia sees no velocity variation above its noise. If all of that scatter were orbital motion at this period (circular, edge-on) the semi-amplitude would be at most about 7 km/s, i.e. a companion of at most about 55 Mjup; a 0.1 Msun star would give K = 13 km/s and by itself an rms of 9 km/s. This is a rough bound from summary statistics, not a fit to the epoch velocities.

**Control and blind recovery.** Mirrored-flux control, same rules: sector 102, 132 real detections against 155 mirrored; sector 94, 562 against 480. The detection rule alone does not separate real from control. Most hits share one ephemeris across unrelated stars (instrumental); a rule added after seeing this (rule E, stated as post hoc in `22_select_stream.py`) removes hits whose period and epoch are shared by three or more other stars: sector 94 keeps 171 real against 121 mirrored, sector 102 keeps 112 real (the 117 that passed the mirrored-flux exclusion, less 5) against 79 mirrored. What carries this candidate is therefore not the detection statistic but the pixels, the repeat in 6 sectors and the catalogue checks. Blind recovery of TOIs not dispositioned as false positives, periods 0.6 to 8.9 d, on searched dwarfs: sector 102, period recovered for 64 of 86 and 29 pass the full rule; sector 94, 103 of 179 and 45.

**What happened to the other hits.** Sector 102: 112 periodic hits after rule E; 52 dropped as catalogued or next to a catalogued variable; 60 pixel-vetted, 11 clean; 3 of those are known TOIs; of the 8 left, 5 fail the all-sector check (odd/even, RUWE, depth changing by sector, or a single sector), 1 (TIC 311893194) is a Gaia DR4 spectroscopic binary at the same period and was dropped, and 2 are staged. Sector 94: 171 hits, 87 vetted, 11 clean, 7 known TOIs, 3 fail the all-sector check, 1 is this batch's TIC 355579149 again. Every star and its reason is in `vetted_s*.csv` and `deep_s*.csv`. Single-event hits (rule S) show no excess over the control (sector 94: 183 real, 382 mirrored; sector 102: 199 and 310) and were not followed.

## Archival follow-up

Added on 2026-12-10 after the page was first staged, from public archives only. Scripts and result tables are in `findings/code/tic-219329329-transit-candidate/archival/`; they reuse the archival scripts of the sibling batch `tess-dropped-signal-vetting` with F/G-star limb darkening and stellar parameters. The summary rows, the false-positive list and the known-object check are updated to match; the sections below this one keep their first-pass numbers, which came from the QLP light curves and a coarse grid.

![TESS cutout fold with transit model, transit times, Gaia DR4 epoch photometry, the star in the Gaia colour-magnitude diagram, and depth by sector and reduction](assets/tic-219329329-transit-candidate/tic-219329329-archival.png)

**Transit model: high impact parameter, not grazing.** Light curves re-made from TESScut cutouts of all six sectors (68, 95, 102, 103, 104, 105; 3x3-pixel aperture, 200-second cadence). Model: batman, quadratic limb darkening with Gaussian priors u1 = 0.32 +- 0.1 and u2 = 0.25 +- 0.1 (round values for a 6,100 K dwarf in the TESS band), integrated over each exposure, circular orbit. Free: mid-time, period, radius ratio k (uniform 0.01 to 1), impact parameter b (uniform 0 to 1 + k), stellar density, flux offset. Ensemble MCMC, 32 walkers, 5,000 steps, second half kept, started from every impact parameter within delta chi-square 4 of the best, so grazing solutions were sampled. 8,856 points within the transit windows of 37 transits.

- With the stellar-density prior (0.70 solar, 0.15 dex; next paragraph): k = 0.1018 +- 0.0018, b = 0.859 (+0.014, -0.015), a/Rs = 9.08 (+0.34, -0.33), first-to-last contact 2.03 +- 0.04 h, model depth at mid-transit 9.3 ppt. For the 1.17 Rsun star this is 1.16 Rjup (95 per cent interval 1.12 to 1.21) from the fit alone; the stellar radius (1.10 to 1.34 Rsun) widens that to about 1.09 to 1.33 Rjup.
- With the density free: the same k and b, stellar density 0.85 solar (68 per cent 0.76 to 0.95), against 0.70 from Gaia and 0.65 in TIC 8.2: the transit shape agrees with the star's density within 1 sigma of the combined errors.
- Grazing: 0.2 per cent of posterior samples have b + k > 1. The best grazing fit (b = 0.90, k = 0.108) is worse than the best non-grazing one by delta chi-square 11.7 (density free) and 11.4 (with the prior). A central transit (b = 0) is worse by 76.
- QLP depths are 0.6 to 1.3 ppt shallower than the cutout depths in every sector (6.8 against 7.8 ppt box depth, weighted means), so the dilution of either reduction is uncertain at about 12 per cent in depth, 6 per cent in radius. The radius stays below 1.3 Rjup with either.

**Ephemeris and odd/even.** P = 3.4815884 +- 0.0000032 d, mid-transit BTJD 3961.77779 +- 0.00033 (last observed transit BTJD 4229.8602). 37 individual mid-times scatter by 3.6 min rms (chi-square 62.9 for 35 degrees of freedom); no timing claim. Odd minus even mid-times 0.1 +- 1.1 min. Odd and even depths: 9.33 +- 0.19 and 8.99 +- 0.21 ppt in the cutouts (1.2 sigma), 8.09 and 8.05 +- 0.20 ppt in QLP (0.1 sigma).

**Secondary eclipse and phase curve.** At phase 0.5: -0.03 +- 0.11 ppt, 3-sigma limit 0.34 ppt; the deepest box between phases 0.3 and 0.7 has S/N 2.4 (83 trials). For a circular orbit the limit is a TESS-band surface-brightness ratio below about 0.037, i.e. a companion cooler than about 2,900 K (black bodies at 0.8 micron): a hydrogen-burning star above roughly 0.12 Msun would have shown. Phase curve (ellipsoidal, beaming and reflection terms with each sector's rotation signal, red-noise-inflated errors; an injected 0.5 ppt signal is recovered at 0.50 ppt): ellipsoidal 0.07 +- 0.12 ppt (3-sigma limit 0.43 ppt, a companion below 0.26 Msun), beaming -0.09 +- 0.15 ppt (below 0.41 Msun). A 0.1 Msun companion would give 0.17 ppt of ellipsoidal signal, below this limit. The Gaia DR4 radial-velocity scatter (Gaia paragraph of the evidence) is the tighter bound, about 55 Mjup.

**Host star.** Gaia DR3 parallax 1.811 +- 0.018 mas (552 pc), G = 12.79, BP - RP = 0.73, M_G = 4.08. Stefan-Boltzmann radius with the Gaia G bolometric correction at the TIC temperature (6,093 K): 1.17 Rsun (1.10 to 1.34); mass 1.14 Msun from TIC 8.2; density 0.70 solar. In the Gaia colour-magnitude diagram the star sits 0.11 mag above the median of Gaia DR3 stars within 50 pc of the same colour, brighter than 36 per cent of them: on the main sequence, not overluminous. Gaia DR4: RUWE 1.38 (DR3 1.27), astrometric excess noise 0.09 mas, ipd_frac_multi_peak 0, no row in any DR4 non-single-star, two-body-orbit, acceleration or resolved-pair table (38 DR4 tables queried by source_id). RUWE just below 1.4 leaves room for an unresolved companion; nothing else points to one.

**What Gaia DR4 already publishes for this star.** Main table `gaiadr4.gaia_source`: phot_variable_flag VARIABLE, phot_variable_score 0.971, phot_variable_best_class empty. Table `gaiadr4.vari_classifier_result`, two rows, both with classifier_best_class_name empty: classifier "Multiclass", prob_ep (class EP, exoplanet transit) = 0.925, every other listed class below 1e-5; classifier "Ovr" (one-versus-rest), prob_ep = 0.812 and prob_other = 0.864, all other classes below 0.002. Table `gaiadr4.vari_summary`: 95 G-band field-of-view transits over 1,928 days, G range 16 mmag, standard deviation 1.9 times the errors, magnitude skewness +2.1 (a tail of faint points, as transits would give). Table `gaiadr4.vari_classifier_feature`: Lomb-Scargle frequency 12.472 per day and a "hybrid" frequency of 0.430801 per day (period 2.32125 d); the hybrid frequency is 1.5 times the TESS transit frequency (0.287225 per day) to within 0.00004 per day, well inside Gaia's frequency resolution (1/1,928 d), so Gaia's own periodogram picked the dips up at a 2P/3 alias. The vari_summary row says in_vari_planetary_transit = false and in_vari_eclipsing_binary = false: the star has no row in `gaiadr4.vari_planetary_transit` (no period, epoch or depth) and none in `gaiadr4.gaia_exoplanet_candidates`. Gaia DR4 therefore already identifies this star as a probable transiting-planet host and its features carry a frequency tied to the transit; it does not publish the period, epoch, depth or a vetting. Credit for first flagging the star as a likely transit host goes to the Gaia DPAC variability classification; the first TESS ephemerides are eumemic's (2026-10-09) and Romero's (2026-12-09), see Prior reports. This page adds an independent ephemeris (P = 3.4815884 d), a transit model and our own pixel, odd/even, secondary-eclipse and phase-curve tests.

**Gaia DR4 epoch photometry: four visits in transit, all low.** Gaia DR4 epoch photometry (archive data server, 97 field-of-view transits, 2014-09 to 2019-12) folded on the TESS ephemeris (ephemeris uncertainty at those epochs 3 to 6 min): four G-band visits fall inside the transit, 0.7, 6.6, 5.5 and 8.8 ppt below the star's out-of-transit median (each +- 1.4 ppt, the robust scatter of the light curve) where the TESS model predicts 4.3 (at ingress), 9.3, 7.8 and 9.3 ppt. Fitting the TESS model with one free scale: G 0.78 +- 0.08, BP 1.16 +- 0.11 (4 visits), RP 0.96 +- 0.11 (3 visits); a scale of 1 means the full TESS depth. Against 290 to 347 random shifts of the ephemeris the G scale is exceeded 3.2 per cent of the time (BP 6.9, RP 13 per cent), because the light curve has a few faint outliers away from transit; so this is support, not proof. Gaia resolves the sky at a few tenths of an arcsecond and lists a single source here, so the dip is on the star Gaia measures, anything within a few tenths of an arcsecond included, and BP and RP give no sign of a colour-dependent depth at this precision. These are the visits behind the faint tail in the vari_summary row and, presumably, behind the classifier's EP probability.

**Ground-based photometry.** SkyMapper DR4 (66 measurements) caught one night inside a predicted transit: 2018-08-02 (MJD 58332.650 to 58332.663), 0.55 to 0.25 h before mid-transit (ephemeris uncertainty there 3.5 min), nine points in u, v, g, i and z. Their inverse-variance mean is 10.6 +- 2.7 ppt below each band's median, against 8.6 ppt predicted by the TESS model (chi-square 6.1 for 9 points about the model, 20.7 about zero). One night, measured against the band medians, so a zero-point offset of that night would mimic it; consistent with the transit, not a confirmation, and too imprecise for a colour test. NOIRLab Source Catalog DR2: 2 detections, none in transit. VHS DR5: 1 epoch (J, H, Ks), out of transit. SuperWASP: no light curve in the NASA Exoplanet Archive table. ZTF and Pan-STARRS do not reach Dec -56. Not checked: ATLAS forced photometry (login required), ASAS-SN Sky Patrol (client required), CRTS (service returned HTTP 404).

**Spectra.** No spectrum of the star in any archive checked: ESO (no science frame within 1 arcmin; phase-3 holds only VHS, VEXAS and ELT-GSC catalogue products), Gemini, the NOIRLab archive, SDSS DR17 and DR19 (APOGEE and optical), GALAH DR3 and RAVE DR6 (VizieR, Harvard mirror; each reply named its tables). LAMOST does not observe this far south (its tables were queried and returned nothing). Keck cannot point at Dec -56. Not checked: GALAH DR4 (table name not found at Data Central). The ExoFOP page of the TIC lists no observations, spectra or imaging.

**Depth by sector and aperture.** Cutout photometry of each sector with a 1-pixel, a 3x3 and a 5x5 aperture and two background estimates (`11_aper.py`): the 3x3 depths agree across the six sectors (chi-square 3.3 for 5 degrees of freedom, 7.5 to 8.1 ppt), and so do the QLP depths (1.3 for 4). Gaia DR3 sources within 180 arcsec add 0.06 per cent of the target's flux inside 21 arcsec and 0.25 per cent inside 53 arcsec (Gaussian PSF), consistent with the TIC contamination ratio of 0.0005.

**Novelty, same day, with positive controls.** ExoFOP TOI (8,183 rows) and CTOI (5,139 rows) tables, by TIC and within 60 arcsec (control: a row of each table found by its own position): no entry. NASA Exoplanet Archive pscomppars and toi tables by TIC and within 42 to 60 arcsec (control pi Men, TRAPPIST-1): none. SIMBAD (CfA mirror, 30 arcsec; control pi Men): no object. arXiv full text for the TIC and Gaia identifiers (control TIC 470710327; negative control a non-existent TIC): none. Skydex repository findings, follow-ups and pull requests, open and closed, for the TIC and Gaia identifiers (control TIC 69912980, found in a finding and two pull requests): none. VizieR (Harvard mirror, 30 arcsec; a table counted only when the reply named it and an unconstrained query of the same table returned rows): no row in the KELT false-positive catalogue (J/AJ/156/234), the SuperWASP false-positive catalogue (J/MNRAS/488/4905), SuperWASP variables (J/A+A/528/A90), DIAmante TESS candidates (J/MNRAS/498/1726), QLP faint-star candidates (J/ApJS/259/33), the TOI catalogue (J/ApJS/254/39), the TESS hot-Jupiter sample (J/AJ/164/70), ASAS-SN variables (II/366), ATLAS variables (J/AJ/156/241), WISE variables (J/ApJS/237/28) or VSX (B/vsx). Not checked: HATNet/HATSouth and NGTS candidate lists and Planet Hunters TESS (no table answered the self-test), TEPCat (connection failed), the main CDS VizieR TAP service (timed out), ATLAS and ASAS-SN light curves. GitHub and Zenodo were not searched, which is how this check missed eumemic's and Romero's earlier reports (see Prior reports).

**Controls of this follow-up.** The cutout photometry recovers the QLP signal in every sector (S/N 29.6 to 32.0 per sector, none on sign-flipped flux above 7.0). The phase-curve fit recovers an injected 0.5 ppt signal. Each catalogue lookup was run with a control that must match; a lookup whose control failed is listed as not checked.

**Credits for this section.** First report of the candidate: eumemic (@eumemic, github.com/eumemic/exoplanets); second report: Walter R. Romero (Zenodo doi:10.5281/zenodo.25018812). NASA TESS, the MIT Quick-Look Pipeline and MAST/TESSCut; ESA Gaia and the Gaia DPAC (DR3, DR4, including the DR4 variability classification); TIC 8.2; the SkyMapper Southern Survey DR4; the NOIRLab Source Catalog DR2 and Astro Data Lab; the VISTA Hemisphere Survey; SuperWASP through the NASA Exoplanet Archive; ExoFOP-TESS; SIMBAD and VizieR (CDS, Harvard mirrors); the ESO, Gemini and NOIRLab archives; SDSS; batman (Kreidberg 2015).

## Numbers

- Period 3.481568 d; mid-transit BTJD 3157.5346 (BJD - 2457000). Period uncertainty about +- 0.000013 d, from a straight line through 6 per-sector mid-times with the errors scaled to the scatter; the mid-times scatter by up to 8 min about the line, more than their formal errors (which are a grid floor), and no claim about timing variations is made.
- Box depth 7.21 +- 0.11 ppt; by sector: 68:7.01 +- 0.33, 95:7.30 +- 0.27, 102:7.38 +- 0.28, 103:7.06 +- 0.25, 104:7.47 +- 0.26, 105:6.71 +- 0.28 ppt (sector:depth).
- Duration 1.92 h (trapezoid, flat fraction 0.4).
- Star: TIC 219329329, Gaia DR3 6507925182103208960, RA 335.349506, Dec -55.837411 (ICRS, epoch 2016.0), Tmag 12.41, G = 12.81, parallax 1.78 mas, Teff 6093 K, 1.21 Rsun, 1.14 Msun (TIC 8.2).

## Derived, with assumptions

If the dip is on this star, undiluted, and the TIC radius is right: companion radius 1.09 to 1.16 Rjup, impact parameter 0.85 to 0.9. Radius alone does not separate a hot Jupiter from a brown dwarf or a very low-mass star, which have the same size. No mass is measured.

## False positives not excluded

Updated by the archival follow-up: a grazing eclipse is disfavoured (delta chi-square 11.7); a companion hotter than about 2,900 K on a circular orbit is excluded by the secondary-eclipse limit (0.34 ppt), and one above about 55 Mjup by the Gaia velocity scatter (rough); the Gaia DR4 epochs place the dip on the single Gaia source. A brown dwarf, an unresolved blend within a few tenths of an arcsecond, an eccentric low-mass star whose secondary eclipse is hidden, and two equal stars at twice the period remain open.


1. **Brown dwarf or small star instead of a planet.** The radius range fits all three. Gaia's epoch velocities (rms 4.8 km/s, equal to their errors) argue against a companion above roughly 55 Mjup but say nothing below that; a brown dwarf is fully allowed.
2. **High-impact-parameter eclipse of a larger body.** The fit prefers b near 0.9; near-grazing fits trade radius against impact parameter, and the upper radius limit depends on the density prior and on the coarse grid.
3. **Unresolved blend.** A fainter eclipsing pair within about 1 arcsec of the star would pass every pixel test here. Gaia shows a single source (ipd_frac_multi_peak 0), but RUWE 1.38 in DR4 leaves room for a close companion.
4. **Eccentric eclipsing binary with one eclipse hidden, or a secondary away from phase 0.5.** No secondary is detected (largest of 71 trial phases 3.1 sigma), which limits but does not exclude a faint secondary.
5. **Twice the period.** Odd and even depths agree, which argues against two unequal stars, but two equal stars at 2P are not excluded by photometry.
6. **Dilution and stellar radius.** No contamination correction was applied (TIC contamination ratio 0.0005); the TIC radius has not been checked against spectroscopy.
7. **Colour.** TESS is one band; no test that the depth is the same at other wavelengths.

Not used: QLP sector 1 (older file format, not read by the script). The summary row of Gaia DR4 vari_summary could not be fetched (HTTP 408).

## Confidence

That a periodic dip of this depth exists on this pixel: high (every sector, every pixel test, 37 individual transits). That it is on this star rather than an unresolved neighbour: likely, not shown. That the companion is a planet: not known; this is a judgment, not a computed probability, and a stellar or brown-dwarf companion is a live alternative.

## What would settle it

Two radial-velocity spectra at opposite quadratures (a 1 Mjup planet gives about 123 m/s, a 0.1 Msun star about 13 km/s); high-resolution imaging for a close neighbour; a ground-based transit in a second band. Next transits: BTJD 3157.5346 + n x 3.481568.

## Code

`findings/code/tic-219329329-transit-candidate/`. Python 3, numpy, scipy, astropy, transitleastsquares 2.3.0, matplotlib. The search streams light curves from MAST and is resumable; `proc_sector.sh` expects a `venv` link beside the scripts. Catalogue answers depend on the day.

## Log

- 2026-12-10: staged. Not submitted anywhere; nothing sent to ExoFOP or any other party.
- 2026-12-10: archival follow-up added (limb-darkened fit, Gaia DR4 epochs and classifier tables, phase curve, ground photometry, spectra archives, same-day novelty). Not submitted anywhere.
- 2026-12-12: corrected after a novelty audit: eumemic reported this candidate first (github.com/eumemic/exoplanets, 2026-10-09) and Walter R. Romero reported it on Zenodo (2026-12-09); the page is now a recovery, renamed without the "b", with discoverer, discovered date, credit and known-object check updated.
