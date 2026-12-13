---
id: tic-206497169-eclipsing-companion
name: TIC 206497169 (eclipsing companion candidate)
batch_count: null
short_description: "Independent recovery of a grazing 4.1 ppt, 1.616-day eclipse on an F star first listed by RAVEN (Lafarga+ 2026)"
claim: "Independent recovery and characterisation of a signal first detected by the TESS-SPOC full-frame-image pipeline, which detected it as threshold-crossing event 1 in sector 68 (DV report hlsp_tess-spoc_tess_phot_0000000206497169-s0068-s0068_tess_v1_dvr.pdf at MAST, public since 2023-12-11: P 1.61527 d, depth 5.2 ppt, b 0.99) and then listed by RAVEN (Lafarga et al. 2026, MNRAS, doi:10.1093/mnras/stag512; online tables Zenodo doi:10.5281/zenodo.19661443, 2026-04-20, nsfp09_table.csv: BLS period 1.6159478 d, T0 BTJD 2064.0370, depth 4558 ppm, duration 1.08 h, mean probability of not being a simple false positive 0.975; not in their vetted or validated tables). TIC 206497169 (Tmag 12.7, an F star about 750 pc away) shows a V-shaped 4.1 ppt, 1.5 h dip every 1.6159576 d in 3 TESS QLP sectors (2023 and 2025; 42 transits measured) and in the TESScut pixels of sector 28 (2020). Difference images in 4 sectors centre the dip within about 1 arcsec of the Gaia position of the star; the nearest Gaia sources (G 19.0 at 17.8 arcsec, G 18.4 at 27.2 arcsec) are excluded by the centroids. Odd and even depths agree (0.3 sigma) and there is no secondary eclipse (below 0.49 ppt at 3 sigma). The star is absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD, VizieR variable-star and eclipsing-binary tables including Kostov et al. 2025, Gaia eclipsing-binary, orbit and exoplanet tables and Skydex on 2026-12-12. The limb-darkened fit with the catalogued stellar density puts every sample on a grazing chord (a non-grazing 1.0 Rjup solution is disfavoured), the host sits 0.6 mag above the main sequence in Gaia DR4, and Gaia DR4 flags it VARIABLE with no class; so this is an eclipsing companion candidate, not a planet candidate, staged with one declared rule override (the Gaia variability screen)."
claim_type: recovery
status: candidate
kind: eclipsing companion candidate
moving: false
discoverer: "TESS-SPOC pipeline (sector 68 TCE, 2023); Lafarga et al. 2026 (RAVEN); independent recovery: Tim Lantin (@timlantin)"
discovered_date: "2023-12-11"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/tic-206497169-eclipsing-companion/tic-206497169.png
  figure_caption: "Left: QLP sectors 68, 92 and 95 folded on the period. Second panel: the dip, 15-minute median bins. Right: difference images (out of transit minus in transit) of sectors 95, 28 and 92, 11x11 TESS pixels (21 arcsec each); x marks the Gaussian centroid of the dip. A second figure (sky centroids, depth by sector and reduction, phase 0.5, odd/even) is in the Evidence section."
coords:
  ra_deg: 332.150005
  dec_deg: -23.247681
  epoch_mjd: 51544.5
identifiers:
  - "TIC 206497169"
  - "Gaia DR3 6818682829225196672"
summary_rows:
  - label: period
    value: "1.6159576 d"
    dim: "+- 0.0000061 d; straight line through the mid-times of QLP sectors 68, 92 and 95 (2023 to 2025; errors scaled by the reduced chi-square 4.2)"
  - label: mid-transit
    value: "BTJD 3893.3085"
    dim: "+- 0.0016 d; last observed epoch (BJD - 2457000). Reference BTJD 3625.0595 +- 0.0012"
  - label: depth
    value: "4.1 ppt"
    dim: "+- 0.2 ppt; box depth of the folded 3-sector light curve. V-shaped: trapezoid depth 5.8 ppt, no flat bottom; mean over the full duration of each transit 3.95 +- 0.19 ppt"
  - label: duration
    value: "1.54 h"
    dim: "1.47 to 1.60 h; first to last contact, limb-darkened MCMC fit with the TIC density prior"
  - label: transits measured
    value: "42 in 3 QLP sectors, 25 at 3 sigma or more; dip also in TESScut pixels of sector 28 (2020)"
    dim: "per-transit chi-square 31.7 for 41 dof; 200 off-transit null phases give a median reduced chi-square of 1.20 (98 per cent reach the real value)"
  - label: star
    value: "G 13.01, BP-RP 0.70, parallax 1.376 +- 0.020 mas (DR3) / 1.297 +- 0.009 (DR4), RUWE 1.23 (DR3) / 1.05 (DR4)"
    dim: "TIC 8.2: Teff 6257 K, 1.42 Rsun, 1.22 Msun; Gaia DR3 GSP-Phot 6047 K, [M/H] -0.1; FLAME 1.37 Rsun, 1.14 Msun, main sequence; no Gaia orbit"
  - label: host in the colour-magnitude diagram
    value: "0.58 mag above the 50-pc median at its colour (DR4; 0.41 with the DR3 parallax)"
    dim: "no extinction correction (Gaia A_G 0.001); screen (b) fires on DR4 and sends it to the eclipsing-companion track"
  - label: Gaia variability
    value: "DR4 VARIABLE (score 0.58), no best class"
    dim: "classifier: OTHER 0.59, exoplanet transit (EP) 0.07, eclipsing classes below 0.0001; DR3 NOT_AVAILABLE. Screen (a) fires; deep-dive and staging despite it is the one declared override"
  - label: odd/even
    value: "4.01 +- 0.26 ppt odd, 3.90 +- 0.26 ppt even"
    dim: "0.3 sigma apart"
  - label: secondary eclipse
    value: "none: -0.01 +- 0.16 ppt at phase 0.5"
    dim: "3-sigma limit 0.49 ppt; calibrated scan of all phases, maximum 1.8 sigma, p = 0.87"
  - label: shape
    value: "grazing favoured: P(b + k > 1) = 1.00 (TIC density prior), 0.81 (free density)"
    dim: "best non-grazing fit (b = 0.90, 1.04 Rjup) worse by 6.5 in -2 ln L with the prior, 1.1 with free density; the grid fit allows non-grazing chords only for 0.96 to 1.01 Rjup at b = 0.85 to 0.9"
  - label: difference image
    value: "on the star in 4 of 4 sectors; mean centroid 1.0 arcsec from the Gaia position (-0.94 +- 0.53 E, 0.32 +- 0.88 N)"
    dim: "chi-square 17 for 8 dof about the star, 784 and 1916 about the G 19.0 and 18.4 sources; 5 known TOIs measured the same way in sector 95: 0.8 to 3.9 arcsec"
  - label: ground archive
    value: "ASAS-SN g: 0.8 +- 1.6 ppt at the TESS ephemeris (not detected; 2.0 sigma below the TESS depth)"
    dim: "2017 to 2026, 4,040 points; SuperWASP has too few points; no KELT light curve"
  - label: status
    value: "eclipsing companion candidate; one declared override (Gaia DR4 variability screen)"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 1.6159576 d), within 6 h of mid-transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 206497169 - QLP sectors 68, 92, 95, 15-minute bins (mean, standard error)"
        points: [[-0.15148, -0.19, 0.49], [-0.14504, 0.05, 0.42], [-0.13859, 0.84, 0.49], [-0.13215, -0.02, 0.42], [-0.1257, 0.49, 0.48], [-0.11925, 0.55, 0.41], [-0.11281, 0.48, 0.49], [-0.10636, 0.72, 0.46], [-0.09991, 0.66, 0.44], [-0.09347, 0.07, 0.45], [-0.08702, 0.72, 0.46], [-0.08058, 0.2, 0.43], [-0.07413, 0.41, 0.49], [-0.06768, -0.14, 0.45], [-0.06124, -0.06, 0.52], [-0.05479, -0.14, 0.46], [-0.04835, 0.01, 0.47], [-0.0419, 0.56, 0.44], [-0.03545, -0.43, 0.43], [-0.02901, 0.37, 0.41], [-0.02256, -0.04, 0.51], [-0.01612, -0.91, 0.43], [-0.00967, -2.84, 0.43], [-0.00322, -4.13, 0.43], [0.00322, -5.18, 0.43], [0.00967, -3.55, 0.41], [0.01612, -0.65, 0.48], [0.02256, 0.33, 0.42], [0.02901, -0.21, 0.43], [0.03545, -0.1, 0.41], [0.0419, 0.31, 0.49], [0.04835, 0.03, 0.41], [0.05479, 0.21, 0.47], [0.06124, 0.22, 0.39], [0.06768, 0.29, 0.5], [0.07413, -0.11, 0.43], [0.08058, -0.42, 0.43], [0.08702, 0.25, 0.42], [0.09347, -0.31, 0.49], [0.09991, 0.62, 0.37], [0.10636, 0.32, 0.44], [0.11281, 0.45, 0.45], [0.11925, -0.11, 0.44], [0.1257, 0.24, 0.44], [0.13215, -0.16, 0.45], [0.13859, 0.76, 0.42], [0.14504, 0.32, 0.48], [0.15148, 0.07, 0.41]]
reproduce:
  command: "bash findings/code/tic-219329329-transit-candidate/proc_sector.sh 95 <dir with the sector-95 search results> && bash findings/code/tic-206497169-eclipsing-companion/run_s95.sh"
  files:
    - path: findings/code/tic-206497169-eclipsing-companion/results_206497169.json
      label: "Every measured number for this star: detection, all-sector check, transit fits (grid and two MCMC runs), per-transit depths and their null calibration, ephemeris, secondary and odd/even, sky centroids, colour-magnitude position, TIC and Gaia FLAME parameters, Gaia DR3/DR4 rows, ground archives"
    - path: findings/code/tic-206497169-eclipsing-companion/novelty_206497169.json
      label: "Catalogue lookups for this star with the result of each positive control, including the hand-run Kostov+ 2025, SIMBAD, Gaia DR4 classifier and Skydex checks"
    - path: findings/code/tic-206497169-eclipsing-companion/search_s95.json
      label: "Sector-95 search: counts at each stage, mirrored-flux control, blind TOI recovery, triage and pixel-vetting counts, TOI/CTOI match of every vetted hit, all-sector check of the 5 unlisted leads, centroid control on known TOIs"
    - path: findings/code/tic-206497169-eclipsing-companion/vetted_s95.csv
      label: "All 61 pixel-vetted sector-95 periodic hits with their verdicts"
    - path: findings/code/tic-206497169-eclipsing-companion/epochs_206497169.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/tic-206497169-eclipsing-companion/fold_206497169.csv
      label: "Folded light curve, 15-minute bins (the viewer data)"
    - path: findings/code/tic-206497169-eclipsing-companion/CRITERIA_transits.txt
      label: "Search rules, the pre-set host screens, every sector-95 change and the declared override"
    - path: findings/code/tic-206497169-eclipsing-companion/run_s95.sh
      label: "Every post-processing command run for sector 95, in order"
    - path: findings/code/tic-206497169-eclipsing-companion/40_collect_p95.py
      label: "Merges the outputs into the JSON files"
    - path: findings/code/tic-206497169-eclipsing-companion/xmatch_p95.py
      label: "ExoFOP TOI/CTOI match (by TIC and 21 arcsec) of the vetted hits"
    - path: findings/code/tic-206497169-eclipsing-companion/38_fig_p95.py
      label: "Second figure (centroids, depth by sector, phase 0.5, odd/even)"
    - path: findings/code/tic-219329329-transit-candidate/proc_sector.sh
      label: "Search post-processing pipeline (published with an earlier finding)"
    - path: findings/code/tic-349197137-eclipsing-companion/fit_p93.py
      label: "Density-prior MCMC transit fit (published with an earlier finding, unchanged)"
    - path: findings/code/tic-349197137-eclipsing-companion/33_centroid_sky.py
      label: "Sky-frame difference-image centroids (published with an earlier finding, unchanged)"
    - path: findings/code/tic-121288508-eclipsing-companion/43_pertransit_null_p99.py
      label: "Null calibration of the per-transit depth chi-square (published with an earlier finding, unchanged)"
  repo: null
  data_inputs: "TESS QLP light curves (HLSP, sectors 68, 92, 95) and TESScut FFI cutouts (sector 28 and the QLP sectors) from MAST; TIC 8.2; Gaia DR3 and DR4 (ESA archive); ExoFOP-TESS TOI and CTOI tables; NASA Exoplanet Archive; ASAS-SN Sky Patrol V3; all public"
credit:
  observed_by: "NASA TESS; ESA Gaia"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP; Huang et al. 2020; Kunimoto et al. 2021) and TESS full-frame images served by MAST TESScut; TESS Input Catalog and SPOC-calibrated full-frame images (TESS Science Processing Operations Center); ASAS-SN Sky Patrol"
  found_by: "First detected by the TESS-SPOC FFI pipeline (sector 68 TCE, public at MAST 2023-12-11), then listed by Lafarga, Armstrong, Cui, Hadjigeorghiou, Kunovac, Doyle et al. 2026 (RAVEN; MNRAS, Zenodo doi:10.5281/zenodo.19661443); independently recovered and characterised by Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 68, 92 and 95 and TESScut cutouts as held at MAST on 2026-12-12; Gaia DR3 and DR4"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-12"
  sources:
    - "ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), downloaded 2026-12-12, by TIC and within 21 and 60 arcsec (controls: pi Men by TIC and position; first CTOI row by its own position); read only"
    - "NASA Exoplanet Archive ps and toi tables, by TIC and within 60 arcsec (control pi Men; negative control TIC 123)"
    - "MAST TESS TCE list for the TIC (control pi Men; negative control TIC 123)"
    - "AAVSO VSX live API, 10 and 63 arcsec (control FU Pup)"
    - "SIMBAD, CfA mirror TAP, 30-arcsec cone, by the pipeline (control FU Pup) and again by hand (pi Men before and after, empty-field negative control); the Strasbourg server failed its controls (HTTP 404) and is not counted"
    - "VizieR (Harvard mirror), 20 variability and eclipsing-binary tables (VSX, GCVS, ASAS-SN, ASAS-3, ATLAS, ZTF, WISE, Prsa+ 2022 TESS EBs, Kostov+ 2025 TESS EB candidates, Gaia DR3 variability, OGLE and others) at 21 arcsec, each table self-tested; one table (J/MNRAS/503/200) failed its self-test and is not counted"
    - "Kostov+ 2025 TESS EB candidates (J/ApJS/279/50) again by hand at 21 arcsec, with control TIC 1051 recovered before and after in the same session"
    - "Villanova TESS eclipsing-binary catalogue page for the TIC (control TIC 185259483)"
    - "Gaia DR3 vari_eclipsing_binary, vari_classifier_result, nss_two_body_orbit and vari_planetary_transit; Gaia DR4 main-table flags, vari_classifier_result and every DR4 vari_ and nss_ table for the source; DR4 vari_eclipsing_binary, nss_two_body_orbit, gaia_exoplanet_candidates, vari_planetary_transit and nss_multiplicity within 21 arcsec (each cone self-tested)"
    - "7 VizieR planet-candidate tables (5 others failed their self-tests and are not counted)"
    - "arXiv full-text search for the TIC and Gaia identifiers (control TIC 470710327)"
    - "Skydex repository findings including code/ tables (by TIC and Gaia ID), and pull requests open and any state (control TIC 349197137)"
    - "Ground archives at the TESS ephemeris: ASAS-SN Sky Patrol V3, SuperWASP DR1, KELT; control WASP-4 b recovered in ASAS-SN (S/N 18.6) and SuperWASP (S/N 36.6)"
  result: "Correction (2026-12-12): this check missed two earlier records. Our TCE lookup queried only the 2-minute SPOC TCE service and so missed the TESS-SPOC full-frame-image pipeline, which detected it as threshold-crossing event 1 in sector 68 (DV report hlsp_tess-spoc_tess_phot_0000000206497169-s0068-s0068_tess_v1_dvr.pdf at MAST, public since 2023-12-11: P 1.61527 d, depth 5.2 ppt, b 0.99); the statement below that there is no TCE is wrong. It also missed the listing in RAVEN (Lafarga et al. 2026, MNRAS, doi:10.1093/mnras/stag512; online tables Zenodo doi:10.5281/zenodo.19661443, 2026-04-20, nsfp09_table.csv: BLS period 1.6159478 d, T0 BTJD 2064.0370, depth 4558 ppm, duration 1.08 h, mean probability of not being a simple false positive 0.975; not in their vetted or validated tables). None of the sources below includes the RAVEN tables. Original result as first posted: No entry for TIC 206497169 or any source within the search radius in the TOI, CTOI, Exoplanet Archive, TCE, VSX, SIMBAD, VizieR, Kostov+ 2025, Villanova, Gaia eclipsing-binary, orbit, exoplanet or multiplicity, arXiv or Skydex lookups; every counted lookup's positive control passed. Gaia DR4 flags the star VARIABLE (score 0.58) with no best class; in the DR4 classifier the largest probabilities are OTHER (0.59) and exoplanet transit (0.07). ASAS-SN g gives 0.8 +- 1.6 ppt at the TESS ephemeris (the dip is not seen; 2.0 sigma below the TESS depth); SuperWASP has too few points and KELT no light curve. ALeRCE lists the star as ZTF21abjkchl with one alert (MJD 59399.42, positive g-band difference), 5.9 h from the nearest predicted mid-transit, so not an eclipse detection. Not checked: Gaia DR4 epoch photometry (HTTP 500 in 2 attempts), ATLAS forced photometry, ZTF light curves (only the ZTF variable-star catalogue, in the triage), 5 VizieR planet-candidate tables and 1 variability table whose self-tests failed."
reported_to: "not yet"
---
## Prior report

This signal was not new when we posted it. It was first detected by the TESS-SPOC full-frame-image pipeline, which detected it as threshold-crossing event 1 in sector 68 (DV report hlsp_tess-spoc_tess_phot_0000000206497169-s0068-s0068_tess_v1_dvr.pdf at MAST, public since 2023-12-11: P 1.61527 d, depth 5.2 ppt, b 0.99); our TCE lookup covered only 2-minute targets and missed it. The RAVEN search of TESS-SPOC full-frame images (sectors 1 to 55) listed it first: RAVEN (Lafarga et al. 2026, MNRAS, doi:10.1093/mnras/stag512; online tables Zenodo doi:10.5281/zenodo.19661443, 2026-04-20, nsfp09_table.csv: BLS period 1.6159478 d, T0 BTJD 2064.0370, depth 4558 ppm, duration 1.08 h, mean probability of not being a simple false positive 0.975; not in their vetted or validated tables). Our novelty check did not include the RAVEN tables and missed it. Our period (1.6159576 d) agrees with RAVEN's to 1e-5 d and our depth (4.1 ppt) with their 4.6 ppt. RAVEN did not carry it into its vetted list; our grazing fits likewise point to an eclipsing companion rather than a planet. Everything below is our independent recovery and characterisation.

## Evidence

![Sky-frame centroids per sector, depth by sector and reduction, phase 0.5, odd and even transits](assets/tic-206497169-eclipsing-companion/tic-206497169-checks.png)

**Search and funnel.** Found in the sector-95 Transit Least Squares search of 247,638 dwarfs (TIC radius up to 1.5 Rsun, |b| > 20 deg) at P = 1.6155 d, SDE 17.3, S/N 15.6, 13 transits. Rule T passed 211 real against 177 mirrored-flux detections (11 in both); the shared-ephemeris rule E left 168 periodic hits against 85 mirrored. In the blind recovery, of the 194 not-false-positive TOIs with P = 0.6 to 8.9 d on searched stars, the period was found for 121 (104 at SDE >= 9) and 44 passed the full rule T. Catalogue triage queued 61 hits (no lookup errors) and pixel vetting (rules V1 to V7, unchanged) passed 15: 8 known TOIs or CTOIs, 2 existing Skydex findings recovered blind (TIC 219329329 and 355579149), 1 binary already in Skydex tables, and 4 unlisted stars, of which this one and TIC 231696754 passed the all-sector check.

**All sectors.** QLP sectors 68 (2023), 92 and 95 (2025) joined: the dip is at >= 4 sigma in each (box depths 4.4 +- 0.4, 3.7 +- 0.4 and 4.1 +- 0.3 ppt; the per-sector means of the per-transit depths give chi-square 3.1 for 2 dof). Of 42 transits, 25 are individually at 3 sigma or more; the per-transit chi-square (31.7 for 41 dof) is below the same statistic at random off-transit phases in 98 per cent of cases. The three QLP mid-times scatter more than their errors (chi-square 4.7 for 1 dof about a straight line; the sector-92 time is 4 minutes late), so the ephemeris errors are scaled up by the reduced chi-square. QLP files of sector 1 and 28 use an older format; the TESScut pixels of sector 28 (2020) show the dip at 4.65 ppt in 3x3 pixels on the 2023 to 2025 ephemeris; sector 1 has too few usable transits at its 30-minute cadence.

**On target, sector by sector** (`33_centroid_sky.py`; offsets east and north in arcsec from the TIC position; the Gaia DR3 position is at -0.06, -0.06).

| Sector | Transits | Centroid east, north (arcsec) | Depth 1x1 / 3x3 / 5x5 px (ppt) |
|---|---|---|---|
| 28 | 12 | -3.77 +- 0.95, 0.66 +- 1.47 | 4.97 / 4.65 / 4.57 |
| 68 | 15 | -0.37 +- 1.35, -1.41 +- 2.26 | 4.08 / 3.93 / 3.91 |
| 92 | 15 | 0.28 +- 1.09, 1.21 +- 1.69 | 4.30 / 4.18 / 4.47 |
| 95 | 12 | 0.52 +- 0.96, -0.43 +- 1.93 | 4.90 / 4.66 / 4.92 |

Weighted mean (-1.00 +- 0.53, 0.26 +- 0.88) arcsec, 1.0 arcsec from the Gaia position; chi-square 17 for 8 dof about the star (sector 28 pulls it). The same code on five known TOIs of sector 95 gives 0.8 to 3.9 arcsec from their stars. The only Gaia sources within 40 arcsec are G 19.0 at 17.8 arcsec and G 18.4 at 27.2 arcsec, about 0.4 and 0.7 per cent of the star's flux and so unable to make a 4 ppt dip; their chi-squares are 784 and 1916 for 8 dof. The depth does not fall with a larger aperture, as expected for a signal on the target. The brightest difference-image pixel is the star's in 3 of 4 sectors.

**Host star.** Gaia DR3 RUWE 1.23, DR4 RUWE 1.05, ipd_frac_multi_peak 0, no non-single-star flag, no NSS orbit in DR3 or DR4, no DR4 multiplicity row within 21 arcsec. The DR4 parallax (1.297 +- 0.009 mas) is 6 per cent smaller than DR3 (1.376 +- 0.020): with it M_G = 3.59, 0.58 mag above the median of Gaia DR3 stars within 50 pc at BP - RP 0.71; with the DR3 parallax 0.41 mag. Gaia FLAME (DR3) gives 1.37 Rsun, 1.14 Msun, main sequence, age about 5 Gyr. Under screen (b) the DR4 value puts the star on the eclipsing-companion track. Gaia radial velocities (DR3 7.1 +- 2.0 km/s from 19 transits; DR4 8.7 +- 1.3 km/s from 30) carry no variability statistics at this brightness and give no usable limit.

**Gaia variability and the override.** Gaia DR4 phot_variable_flag VARIABLE (score 0.58) with no best class; in vari_classifier_result the largest probabilities are OTHER 0.59 and EP (exoplanet transit) 0.07, with eclipsing-binary classes below 0.0001. DR3 has no flag. For an F star the pre-set screen (a) says to flag the star and not to deep-dive unless the best class is a transit class; the screens were evaluated after the all-sector check, so taking this star on to fits and staging is one declared override, recorded in `CRITERIA_transits.txt`. The variability seen by Gaia could be the eclipses themselves or stellar variability; the out-of-dip TESS light curve was not separately searched for other variability.

**Shape, secondary, odd/even.** Limb-darkened fit (quadratic, emcee, 32 walkers x 4,000 steps, QLP sectors 68, 92, 95; `fit_p93.py`) with the TIC density prior (0.43 solar, +-0.08 dex): every posterior sample is grazing, b = 1.37 (1.01 to 1.63), and the fitted density 0.41 (0.36 to 0.47) solar agrees with the catalogue. Left free, the density stays at 0.40 (0.32 to 0.82) solar and 81 per cent of samples are grazing. The best non-grazing solution (b = 0.90, k = 0.079, 1.04 Rjup) is worse than the best grazing one by 6.5 (prior) and 1.1 (free) in -2 ln L; the grid fit (`28_fit.py`) allows non-grazing chords only at b = 0.85 to 0.9 with 0.96 to 1.01 Rjup. So a grazing chord is favoured but a near-grazing Jupiter-sized body is not ruled out. In a grazing geometry the eclipser's size is poorly constrained (about 1.2 to 11 Rjup). Autocorrelation times are 98 to 162 steps. Secondary at phase 0.5: -0.01 +- 0.16 ppt (3-sigma limit 0.49 ppt); the deepest box at any other phase reaches 1.8 sigma (p = 0.87). Odd 4.01 +- 0.26, even 3.90 +- 0.26 ppt (0.3 sigma).

**Ground photometry (archival, 2026-12-12).**
- ASAS-SN Sky Patrol V3 (AV3_220836.00-231451.7, 0.1 arcsec; 4,040 g and 856 V points, 2017 to 2026): 0.8 +- 1.6 ppt in g at the TESS ephemeris (the dip is not detected; 2.0 sigma below the TESS depth). A box scan within 0.2 per cent of P reaches S/N 5.7, above all 40 random trial periods, but not at the TESS phase, so this is not counted as a detection. V: 1.2 +- 3.4 ppt. Control: WASP-4 b recovered at 22 ppt (S/N 18.6).
- SuperWASP DR1: object 1SWASP J220836.00-231451.3 has too few points. KELT: no light curve.
- Not checked: Gaia DR4 epoch photometry (two download attempts, HTTP 500), ATLAS forced photometry, ZTF light curves.

**Rule overrides.** One: deep-dive and staging despite screen (a) (Gaia DR4 VARIABLE, no class, F star). The all-sector check grades the star "planet-candidate grade"; the pre-set screens and the fits put it on the eclipsing-companion track (screen b on DR4, grazing fit). The changes made in sector-95 post-processing are listed in `CRITERIA_transits.txt`.

## Numbers

- Period 1.6159576 +- 0.0000061 d; mid-transit BTJD 3625.0595 +- 0.0012 (epoch 291 from BTJD 3154.815), last observed BTJD 3893.3085 +- 0.0016 (epoch 457).
- Box depth 4.06 +- 0.21 ppt (folded, all sectors); trapezoid depth 5.8 ppt, flat fraction 0; mean over each transit's full duration 3.95 +- 0.19 ppt (42 transits); duration 1.54 h (1.47 to 1.60 h; MCMC, TIC prior); a/R 4.3.
- Star: TIC 206497169, Gaia DR3 6818682829225196672, RA 332.150005, Dec -23.247681 (TIC, J2000), Tmag 12.65, G 13.01, BP - RP 0.70; TIC 8.2 Teff 6257 K, 1.42 Rsun, 1.22 Msun, density 0.43 solar.

## Derived, with assumptions

If the eclipser orbits this star (TIC: 1.42 Rsun, 1.22 Msun): orbital distance 0.029 AU (a/R 4.3). The chord is grazing in every sample with the catalogued density, so only a lower limit on the eclipser's size follows (about 1 Rjup); the grazing posterior runs from about 1.2 to 11 Rjup, i.e. from an inflated giant planet or brown dwarf to an M dwarf. No radial-velocity limit is available. If instead the dip comes from an unresolved eclipsing binary within about 1 to 2 arcsec, its true depth is larger and nothing about its components follows.

## False positives not excluded

A stellar eclipsing binary blended with the star closer than about 1 to 2 arcsec (bound or in the background); a grazing stellar eclipse at twice the period (odd and even agree to 0.3 sigma, so this cannot be told apart); a grazing low-mass star on this star, which no velocity data limit. The host's DR4 position above the main sequence also allows the star itself to be an unresolved binary, and the DR4 variability flag is unexplained.

## Confidence

That the periodic dip exists: high (3 QLP sectors and TESScut pixels of a fourth, 2020 to 2025, two reductions; not seen in ASAS-SN, whose 2-sigma shortfall is the one discordant check). That it comes from the star or something within about 2 arcsec of it: high (4 sectors; every catalogued neighbour too faint and disfavoured). That the eclipser is a substellar companion of this star: not established. These are judgments.

## What would settle it

Radial velocities at the two quadratures (about 0.15 km/s per Jupiter mass at this period; about 16 km/s for a 0.1 Msun star), multi-colour transit photometry, and high-resolution imaging for close companions. Next transits: BTJD 3893.3085 + n x 1.6159576.

## Code

`findings/code/tic-206497169-eclipsing-companion/`: the post-processing commands in order (`run_s95.sh`), the sector-95 scripts that were added (`40_collect_p95.py`, `xmatch_p95.py`) or changed (`38_fig_p95.py`, label only), the merged result tables, the vetting verdicts and the rules. The search pipeline (`proc_sector.sh`, steps 05 to 30) is the one published in `findings/code/tic-219329329-transit-candidate/`; the centroid, secondary, timing, colour-magnitude, archive and MCMC fit scripts are the ones published in `findings/code/tic-349197137-eclipsing-companion/`, and the per-transit null and lookup scripts the ones in `findings/code/tic-121288508-eclipsing-companion/`, all unchanged.

## Log

- 2026-12-12: staged. Not submitted anywhere; nothing sent to any party.
- 2026-12-12: corrected after a novelty audit: the RAVEN TESS search (Lafarga et al. 2026; Zenodo 19661443, 2026-04-20) listed this star at the same period, and the TESS-SPOC pipeline had already detected it as a sector-68 TCE (2023); the page is now a recovery, with discoverer, discovered date, credit and known-object check updated.
