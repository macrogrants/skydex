---
id: tic-231696754-eclipsing-companion
name: TIC 231696754 (eclipsing companion candidate)
batch_count: null
short_description: "Independent recovery of a grazing 2.4 ppt, 1.884-day eclipse on a G star first listed by eumemic"
claim: "Independent recovery and characterisation of an eclipsing signal first listed by eumemic (github.com/eumemic/exoplanets, results_public/candidates_allsky.csv, commit 20d5a2a, 2026-10-09T00:22:39Z: P 1.883643 d, 2310 ppm). TIC 231696754 (Tmag 12.2, a G star about 540 pc away) shows a V-shaped 2.4 ppt, 1.8 h dip every 1.8836500 d in 7 TESS QLP sectors (2023, 2025 and 2026; 84 transits measured) and in the TESScut pixels of sectors 1, 27 and 28 (2018 and 2020). Difference images in 10 sectors centre the dip about 2 arcsec from the Gaia position of the star, within the scatter of known planets measured the same way; the only neighbour bright enough to make it (G 13.7 at 17.9 arcsec) is excluded by the centroids. Odd and even depths agree to 2.0 sigma and there is no secondary eclipse (below 0.22 ppt at 3 sigma). Gaia DR3 and DR4 (50 RVS transits, renormalised goodness of fit -1.2) and GALAH DR3 give consistent radial velocities near 61 km/s, which disfavours a stellar-mass companion of this star. The star is absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD (no variability), VizieR variable-star and eclipsing-binary tables including Kostov et al. 2025, Gaia eclipsing-binary, orbit and exoplanet tables and Skydex on 2026-12-12; that check missed eumemic's earlier GitHub listing. The limb-darkened fits favour a grazing chord (a non-grazing fit needs a stellar density 2 to 3 times below the catalogue value) and the host sits 0.6 to 0.7 mag above the main sequence, so this is an eclipsing companion candidate, not a planet candidate. A blended eclipsing binary within about 2 arcsec is not excluded."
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
  figure: findings/assets/tic-231696754-eclipsing-companion/tic-231696754.png
  figure_caption: "Left: QLP sectors 67, 68, 95 and 102 to 105 folded on the period. Second panel: the dip, 15-minute median bins. Right: difference images (out of transit minus in transit) of sectors 95, 102 and 27, 11x11 TESS pixels (21 arcsec each); x marks the Gaussian centroid of the dip. A second figure (sky centroids, depth by sector and reduction, phase 0.5, odd/even) is in the Evidence section."
coords:
  ra_deg: 327.785062
  dec_deg: -55.620724
  epoch_mjd: 51544.5
identifiers:
  - "TIC 231696754"
  - "Gaia DR3 6460664044877147520"
  - "UCAC4 172-204862"
summary_rows:
  - label: period
    value: "1.8836500 d"
    dim: "+- 0.0000036 d; straight line through the mid-times of 7 QLP sectors (2023 to 2026; chi-square 5.6 for 5 dof)"
  - label: mid-transit
    value: "BTJD 4216.6010"
    dim: "+- 0.0010 d; last observed epoch (BJD - 2457000). Reference BTJD 3900.1478 +- 0.0008"
  - label: depth
    value: "2.4 ppt"
    dim: "+- 0.09 ppt; box depth of the folded 7-sector light curve. V-shaped: trapezoid depth 3.2 ppt, no flat bottom; mean over the full duration of each transit 1.95 +- 0.08 ppt"
  - label: duration
    value: "1.76 h"
    dim: "1.69 to 1.83 h; first to last contact, limb-darkened MCMC fit with the TIC density prior"
  - label: transits measured
    value: "84 in 7 QLP sectors, 45 at 3 sigma or more; dip also in TESScut pixels of sectors 1, 27, 28"
    dim: "per-transit chi-square 104.8 for 83 dof; 200 off-transit null phases give a median reduced chi-square of 2.24 (92 per cent reach the real value)"
  - label: star
    value: "G 12.65, BP-RP 0.81, parallax 1.920 +- 0.012 mas (DR3), RUWE 0.95 (DR3) / 1.01 (DR4)"
    dim: "TIC 8.2: Teff 5827 K, 1.37 Rsun, 1.05 Msun; GALAH DR3 5869 K, log g 4.21, [Fe/H] +0.13; FLAME 1.35 Rsun, 0.97 Msun; no Gaia orbit for the star"
  - label: radial velocity
    value: "61.09 +- 0.56 km/s (Gaia DR4, 50 transits), 61.31 +- 1.02 (DR3, 32), 60.72 +- 0.09 (GALAH DR3, 2014)"
    dim: "DR4 renormalised goodness of fit -1.19, rv_assumed_sb2 false; GALAH flag_sp 0. Disfavours a stellar companion of this star (expected semi-amplitude about 15 km/s for 0.1 Msun); no formal mass limit"
  - label: host in the colour-magnitude diagram
    value: "0.61 mag above the 50-pc median at its colour (DR3; 0.73 in DR4)"
    dim: "no extinction correction (Gaia A_G 0.001); screen (b) sends it to the eclipsing-companion track; FLAME puts it at the end of the main sequence (age about 12 Gyr)"
  - label: odd/even
    value: "2.10 +- 0.11 ppt odd, 1.78 +- 0.11 ppt even"
    dim: "2.0 sigma apart"
  - label: secondary eclipse
    value: "none: 0.02 +- 0.07 ppt at phase 0.5"
    dim: "3-sigma limit 0.22 ppt; calibrated scan of all phases, maximum 4.4 sigma, p = 0.10"
  - label: shape
    value: "grazing favoured: P(b + k > 1) = 0.86 (TIC density prior), 0.99 (free density)"
    dim: "with the prior the fitted density is pulled to 0.26 solar (catalogue 0.41); left free it goes to 0.16 solar. Best non-grazing fit (b = 0.90, 0.80 Rjup) worse by 6.5 (prior) or 16.5 (free) in -2 ln L; the grid fit allows no non-grazing chord"
  - label: difference image
    value: "on the star in 10 sectors; mean centroid 2.1 arcsec from the Gaia position (-1.45 +- 0.43 E, 1.56 +- 0.53 N)"
    dim: "chi-square 91 for 20 dof about the star, 1440 about the G 13.7 neighbour at 17.9 arcsec; 5 known TOIs measured the same way in sector 95: 0.8 to 3.9 arcsec"
  - label: ground archive
    value: "ASAS-SN g: 1.6 +- 1.1 ppt at the TESS ephemeris (consistent, not significant)"
    dim: "2017 to 2026, 5,162 points; no SuperWASP object within 20 arcsec; no KELT light curve"
  - label: status
    value: "eclipsing companion candidate; no rule overrides"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 1.8836500 d), within 6 h of mid-transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 231696754 - QLP sectors 67, 68, 95, 102-105, 15-minute bins (mean, standard error)"
        points: [[-0.12996, 0.34, 0.2], [-0.12443, -0.02, 0.2], [-0.1189, 0.1, 0.2], [-0.11337, 0.1, 0.2], [-0.10784, 0.04, 0.19], [-0.10231, -0.09, 0.19], [-0.09678, 0.05, 0.19], [-0.09125, 0.11, 0.2], [-0.08572, 0.5, 0.2], [-0.08019, 0.34, 0.2], [-0.07466, 0.14, 0.2], [-0.06913, 0.23, 0.2], [-0.0636, 0.62, 0.19], [-0.05807, 0.18, 0.19], [-0.05254, 0.28, 0.2], [-0.04701, 0.5, 0.2], [-0.04148, 0.19, 0.2], [-0.03595, 0.08, 0.2], [-0.03042, 0.35, 0.21], [-0.02489, 0.42, 0.22], [-0.01936, 0.16, 0.2], [-0.01383, -0.59, 0.2], [-0.0083, -1.68, 0.21], [-0.00277, -2.22, 0.21], [0.00277, -2.59, 0.19], [0.0083, -1.85, 0.21], [0.01383, -0.89, 0.21], [0.01936, -0.29, 0.2], [0.02489, 0.74, 0.2], [0.03042, 0.21, 0.21], [0.03595, 0.74, 0.22], [0.04148, 0.36, 0.2], [0.04701, 0.33, 0.21], [0.05254, 0.45, 0.21], [0.05807, 0.32, 0.2], [0.0636, 0.57, 0.21], [0.06913, 0.4, 0.21], [0.07466, 0.22, 0.2], [0.08019, 0.18, 0.22], [0.08572, 0.18, 0.2], [0.09125, 0.61, 0.21], [0.09678, 0.12, 0.2], [0.10231, 0.45, 0.21], [0.10784, -0.07, 0.2], [0.11337, 0.06, 0.22], [0.1189, -0.34, 0.2], [0.12443, 0.21, 0.21], [0.12996, 0.11, 0.22]]
reproduce:
  command: "bash findings/code/tic-219329329-transit-candidate/proc_sector.sh 95 <dir with the sector-95 search results> && bash findings/code/tic-231696754-eclipsing-companion/run_s95.sh"
  files:
    - path: findings/code/tic-231696754-eclipsing-companion/results_231696754.json
      label: "Every measured number for this star: detection, all-sector check, transit fits (grid and two MCMC runs), per-transit depths and their null calibration, ephemeris, secondary and odd/even, sky centroids, colour-magnitude position, TIC and Gaia FLAME parameters, Gaia DR3/DR4 rows, ground archives"
    - path: findings/code/tic-231696754-eclipsing-companion/novelty_231696754.json
      label: "Catalogue lookups for this star with the result of each positive control, including the hand-run Kostov+ 2025, SIMBAD, GALAH, Gaia neighbour-orbit and Skydex checks"
    - path: findings/code/tic-231696754-eclipsing-companion/search_s95.json
      label: "Sector-95 search: counts at each stage, mirrored-flux control, blind TOI recovery, triage and pixel-vetting counts, TOI/CTOI match of every vetted hit, all-sector check of the 5 unlisted leads, centroid control on known TOIs"
    - path: findings/code/tic-231696754-eclipsing-companion/vetted_s95.csv
      label: "All 61 pixel-vetted sector-95 periodic hits with their verdicts"
    - path: findings/code/tic-231696754-eclipsing-companion/epochs_231696754.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/tic-231696754-eclipsing-companion/fold_231696754.csv
      label: "Folded light curve, 15-minute bins (the viewer data)"
    - path: findings/code/tic-231696754-eclipsing-companion/CRITERIA_transits.txt
      label: "Search rules, the pre-set host screens and every sector-95 change"
    - path: findings/code/tic-231696754-eclipsing-companion/run_s95.sh
      label: "Every post-processing command run for sector 95, in order"
    - path: findings/code/tic-231696754-eclipsing-companion/40_collect_p95.py
      label: "Merges the outputs into the JSON files"
    - path: findings/code/tic-231696754-eclipsing-companion/xmatch_p95.py
      label: "ExoFOP TOI/CTOI match (by TIC and 21 arcsec) of the vetted hits"
    - path: findings/code/tic-231696754-eclipsing-companion/38_fig_p95.py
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
  data_inputs: "TESS QLP light curves (HLSP, sectors 67, 68, 95, 102, 103, 104, 105) and TESScut FFI cutouts (sectors 1, 27, 28 and the QLP sectors) from MAST; TIC 8.2; Gaia DR3 and DR4 (ESA archive); GALAH DR3 (VizieR); ExoFOP-TESS TOI and CTOI tables; NASA Exoplanet Archive; ASAS-SN Sky Patrol V3; all public"
credit:
  observed_by: "NASA TESS; ESA Gaia"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP; Huang et al. 2020; Kunimoto et al. 2021) and TESS full-frame images served by MAST TESScut; TESS Input Catalog and SPOC-calibrated full-frame images (TESS Science Processing Operations Center); GALAH survey DR3 (Buder et al. 2021); ASAS-SN Sky Patrol"
  found_by: "First listed by eumemic (@eumemic; github.com/eumemic/exoplanets, 2026-10-09); independently recovered and characterised by Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 67, 68, 95 and 102 to 105 and TESScut cutouts as held at MAST on 2026-12-12; Gaia DR3 and DR4; GALAH DR3"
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
    - "Gaia DR3 vari_eclipsing_binary, vari_classifier_result, nss_two_body_orbit and vari_planetary_transit; Gaia DR4 main-table flags and every DR4 vari_ and nss_ table for the source; DR4 vari_eclipsing_binary, nss_two_body_orbit, gaia_exoplanet_candidates, vari_planetary_transit and nss_multiplicity within 21 arcsec (each cone self-tested)"
    - "7 VizieR planet-candidate tables (5 others failed their self-tests and are not counted)"
    - "arXiv full-text search for the TIC and Gaia identifiers (control TIC 470710327)"
    - "GALAH DR3 main catalogue (VizieR J/MNRAS/506/150) at 5 arcsec"
    - "Skydex repository findings including code/ tables (by TIC and Gaia IDs of the star and its neighbour), and pull requests open and any state (control TIC 349197137)"
    - "Ground archives at the TESS ephemeris: ASAS-SN Sky Patrol V3, SuperWASP DR1, KELT; control WASP-4 b recovered in ASAS-SN (S/N 18.6) and SuperWASP (S/N 36.6)"
  result: "Correction (2026-12-12): this check missed an earlier public listing: eumemic (github.com/eumemic/exoplanets, results_public/candidates_allsky.csv, commit 20d5a2a, 2026-10-09T00:22:39Z: P 1.883643 +- 0.000003 d, epoch BJD 2458327.08866, Rp 11.33 R_earth, b 0.98, duration 1.78 h, depth 2310 ppm). None of the sources below covers GitHub repositories. Original result as first posted: No entry for TIC 231696754 in the TOI, CTOI, Exoplanet Archive, TCE, VSX, VizieR, Kostov+ 2025, Villanova, Gaia eclipsing-binary, exoplanet or multiplicity, arXiv or Skydex lookups; every counted lookup's positive control passed. SIMBAD lists the star only as UCAC4 172-204862 (type *, 3 references, all GALAH data releases). The only Gaia orbit within 21 arcsec belongs to the neighbour Gaia DR3 6460664049172809728 (17.9 arcsec, G 13.7, parallax 0.50 mas, a background star): a poorly constrained 2,500-day astrometric orbit, unrelated to the 1.88-day signal, which the centroids place away from that star. Gaia DR4 flags the target NON_VARIABLE. ASAS-SN g gives 1.6 +- 1.1 ppt at the TESS ephemeris; SuperWASP has no object within 20 arcsec and KELT no light curve. Not checked: Gaia DR4 epoch photometry (HTTP 500 in 2 attempts), ATLAS forced photometry, ZTF (the field is at Dec -55.6, south of ZTF coverage), 5 VizieR planet-candidate tables and 1 variability table whose self-tests failed."
reported_to: "not yet"
---
## Prior report

This signal was not new when we posted it. eumemic listed it first (github.com/eumemic/exoplanets, results_public/candidates_allsky.csv, commit 20d5a2a, 2026-10-09T00:22:39Z: P 1.883643 +- 0.000003 d, epoch BJD 2458327.08866, Rp 11.33 R_earth, b 0.98, duration 1.78 h, depth 2310 ppm). Our novelty check did not search GitHub and missed it. Our period (1.8836500 +- 0.0000036 d) is 1.5 sigma from eumemic's 1.883643 +- 0.000003 d; depth (2.4 against 2.31 ppt) and duration (1.8 against 1.78 h) agree, and eumemic's near-grazing impact parameter (b 0.98) matches our grazing-favoured fits. Everything below is our independent recovery and characterisation.

The signal also appears, unvetted, in the automated candidate table of the Planodia volunteer TESS search (A. Yavuz, Zenodo, 2026-10-27), sector 27 (doi:10.5281/zenodo.23680714): P 1.88271 d, 2.3 ppt.

## Evidence

![Sky-frame centroids per sector, depth by sector and reduction, phase 0.5, odd and even transits](assets/tic-231696754-eclipsing-companion/tic-231696754-checks.png)

**Search and funnel.** Found in the sector-95 Transit Least Squares search of 247,638 dwarfs (TIC radius up to 1.5 Rsun, |b| > 20 deg) at P = 1.8831 d, SDE 11.4, S/N 11.0, 12 transits. Rule T passed 211 real against 177 mirrored-flux detections (11 in both); the shared-ephemeris rule E left 168 periodic hits against 85 mirrored. In the blind recovery, of the 194 not-false-positive TOIs with P = 0.6 to 8.9 d on searched stars, the period was found for 121 (104 at SDE >= 9) and 44 passed the full rule T. Catalogue triage queued 61 hits (107 dropped as catalogued, Kostov+ 2025 EBs or their neighbours, Gaia NSS, or a variable neighbour at the same period; no lookup errors) and pixel vetting (rules V1 to V7, unchanged) passed 15. Eight of the 15 are known TOIs or CTOIs (TOI 842, 2308, 2628, 4288, 2226, 908, 2648 and CTOI 29756364.01), two are already Skydex findings (TIC 219329329 and 355579149, both recovered blind), one is a sector-102 odd/even binary already in Skydex tables. The four unlisted ones went to the all-sector check; two (this star and TIC 206497169) passed it, two failed it (RUWE 4.0; secondary and RUWE 2.8).

**All sectors.** QLP sectors 67, 68 (2023), 95 (2025) and 102 to 105 (2026) joined: the dip is at >= 4 sigma in each of the 7 (box depths 2.1 to 2.6 ppt, ratio of largest to smallest 1.25; the per-sector means of the per-transit depths give chi-square 7.1 for 6 dof). Of 84 transits, 45 are individually at 3 sigma or more; the per-transit chi-square (104.8 for 83 dof) is below the same statistic at random off-transit phases in 92 per cent of cases, so the transit-to-transit scatter is noise-like. The mid-times of the 7 sectors lie on a straight line (chi-square 5.6 for 5 dof). The TESScut pixels show the dip in 2018 (sector 1, 9 transits) and 2020 (sectors 27 and 28) at 1.5 to 2.3 ppt in 3x3 pixels, shallower than in QLP because more neighbour light falls in the plain aperture (TIC contamination ratio 0.32).

**On target, sector by sector** (`33_centroid_sky.py`; offsets east and north in arcsec from the TIC position; the Gaia DR3 position is at -0.31, 0.00).

| Sector | Transits | Centroid east, north (arcsec) | Depth 1x1 / 3x3 / 5x5 px (ppt) |
|---|---|---|---|
| 1 | 9 | -4.30 +- 1.75, -0.99 +- 1.70 | 2.33 / 1.52 / 0.99 |
| 27 | 12 | 2.69 +- 1.73, 1.34 +- 2.52 | 1.67 / 1.51 / 1.43 |
| 28 | 12 | -3.81 +- 1.11, 1.35 +- 1.48 | 2.28 / 1.82 / 1.81 |
| 67 | 13 | 0.99 +- 2.84, 2.79 +- 1.88 | 1.69 / 2.00 / 1.70 |
| 68 | 11 | -3.39 +- 1.84, -1.16 +- 4.72 | 1.75 / 1.50 / 1.29 |
| 95 | 13 | -1.44 +- 1.80, -0.69 +- 2.00 | 1.91 / 2.20 / 1.96 |
| 102 | 12 | -4.51 +- 0.93, 1.55 +- 1.09 | 2.19 / 2.01 / 1.96 |
| 103 | 12 | -4.91 +- 2.10, 2.65 +- 1.57 | 1.51 / 1.62 / 1.47 |
| 104 | 12 | 3.59 +- 0.92, 3.16 +- 1.19 | 2.42 / 1.87 / 1.60 |
| 105 | 13 | -3.71 +- 1.20, -15.61 +- 9.23 | 2.59 / 1.47 / -0.90 |

Weighted mean (-1.76 +- 0.43, 1.56 +- 0.53) arcsec, 2.1 arcsec from the Gaia position. The scatter between sectors is larger than the formal errors (chi-square 91 for 20 dof about the star), so the error of the mean is underestimated; the same code on five known TOIs of sector 95 (TOI 842, 2308, 4288, 908, 2648; 4 to 9 transits each) gives 0.8, 1.0, 3.3, 3.9 and 2.6 arcsec from their stars, so a 2-arcsec mean and 3 to 5 arcsec per sector are what this method gives for signals on target. The only neighbour able to make the dip is Gaia DR3 6460664049172809728 (G 13.7, 17.9 arcsec west; it would need an eclipse of about 0.8 per cent): its chi-square is 1440 for 20 dof. The other Gaia sources within 40 arcsec (G 16.5 and fainter) give chi-square > 1,600 and would need deeper eclipses. The brightest difference-image pixel is the star's in 5 of the 9 sectors with a measurement.

**Host star.** Gaia DR3 RUWE 0.95, DR4 RUWE 1.01, ipd_frac_multi_peak 0, no non-single-star flag, no NSS orbit and no DR4 multiplicity row for the star. M_G = 4.06, 0.61 mag above the median of Gaia DR3 stars within 50 pc at BP - RP 0.81 (DR4: 0.73 mag), without an extinction correction. GALAH DR3 gives Teff 5869 K, log g 4.21, [Fe/H] +0.13, vbroad 6.1 km/s with no spectral flag; FLAME gives 1.35 Rsun, 0.97 Msun and an age of about 12 Gyr at the end of the main sequence. A slightly evolved star, or an unresolved binary, fits that position. Under screen (b) this puts the star on the eclipsing-companion track.

**Velocities.** Gaia DR4: 61.09 +- 0.56 km/s from 50 RVS transits, renormalised goodness of fit -1.19 (no excess scatter); DR3: 61.31 +- 1.02 km/s from 32 transits (chi-square p = 0.14); GALAH DR3 (a single spectrum, 2014): 60.72 +- 0.09 km/s. If the eclipser were a star of 0.1 Msun on this star, the semi-amplitude would be about 15 km/s at this period, which 50 Gaia epochs at a few km/s each would very likely have shown as excess scatter. A rough reading (per-epoch precision assumed about 4 km/s from the mean error and the number of transits) allows a semi-amplitude of only a few km/s, i.e. a companion up to a few tens of Jupiter masses. That is an estimate, not a fit; the DR4 epoch velocities were not retrieved. A stellar eclipsing binary blended with the star is not limited by these velocities.

**Shape, secondary, odd/even.** Limb-darkened fit (quadratic, emcee, 32 walkers x 4,000 steps, QLP sectors 67 to 105; `fit_p93.py`) with the TIC density prior (0.41 solar, +-0.08 dex): b = 0.96 (0.94 to 1.67), 86 per cent of samples grazing, and the fitted density is pulled to 0.26 (0.23 to 0.30) solar, 2.3 sigma below the prior. With the density left free it goes to 0.16 (0.13 to 0.19) solar and 99 per cent of samples are grazing. The dip is too short and too V-shaped for a central transit across a star of the catalogued density. The best non-grazing solution (b = 0.90, k = 0.060, 0.80 Rjup) is worse than the best grazing one by 6.5 (prior) and 16.5 (free) in -2 ln L, and the grid fit (`28_fit.py`) allows no non-grazing chord. In a grazing geometry the eclipser's size is poorly constrained (0.8 to 10 Rjup). Autocorrelation times are 104 to 157 steps. Secondary at phase 0.5: 0.02 +- 0.07 ppt (3-sigma limit 0.22 ppt); the deepest box at any other phase reaches 4.4 sigma, matched by time-shifted copies of the light curve 10 per cent of the time. Odd 2.10 +- 0.11, even 1.78 +- 0.11 ppt (2.0 sigma).

**Gaia variability.** DR4 phot_variable_flag NON_VARIABLE (score 0.001); DR3 NOT_AVAILABLE. Screen (a) does not fire.

**Ground photometry (archival, 2026-12-12).**
- ASAS-SN Sky Patrol V3 (AV3_215108.38-553714.6, 0.3 arcsec; 5,162 g and 974 V points, 2017 to 2026): 1.6 +- 1.1 ppt in g at the TESS ephemeris (consistent with the TESS depth, not significant); V -0.6 +- 2.5 ppt. Control: WASP-4 b recovered at 22 ppt (S/N 18.6).
- SuperWASP DR1: no object within 20 arcsec (control WASP-4 b at S/N 36.6). KELT: no light curve.
- Not checked: Gaia DR4 epoch photometry (two download attempts, HTTP 500), ATLAS forced photometry.

**Rule overrides.** None. The all-sector check grades the star "planet-candidate grade", but the pre-set screens and fits put it on the eclipsing-companion track (screen b, grazing fit). The changes made in sector-95 post-processing are listed in `CRITERIA_transits.txt`.

## Numbers

- Period 1.8836500 +- 0.0000036 d; mid-transit BTJD 3900.1478 +- 0.0008 (epoch 410 from BTJD 3127.849), last observed BTJD 4216.6010 +- 0.0010 (epoch 578).
- Box depth 2.41 +- 0.09 ppt (folded, all sectors); trapezoid depth 3.2 ppt, flat fraction 0; mean over each transit's full duration 1.95 +- 0.08 ppt (84 transits); duration 1.76 h (1.69 to 1.83 h; MCMC, TIC prior).
- Star: TIC 231696754, Gaia DR3 6460664044877147520, RA 327.785062, Dec -55.620724 (TIC, J2000), Tmag 12.23, G 12.65, BP - RP 0.81, parallax 1.920 +- 0.012 mas (DR3), 1.848 +- 0.007 mas (DR4); TIC 8.2 Teff 5827 K, 1.37 Rsun, 1.05 Msun, density 0.41 solar.

## Derived, with assumptions

If the eclipser orbits this star (TIC: 1.37 Rsun, 1.05 Msun): orbital distance 0.030 AU (about 4.7 stellar radii from the catalogued density). The fits favour a grazing chord, so only a lower limit on the eclipser's size follows (about 0.8 Rjup); the grazing posterior runs to about 10 Rjup. The Gaia and GALAH velocities make a stellar-mass eclipser of this star unlikely; a grazing giant planet or brown dwarf remains possible. If instead the dip comes from an unresolved eclipsing binary within about 2 arcsec (background or bound; the star's position above the main sequence allows a companion), its true depth is larger and nothing about its components follows.

## False positives not excluded

A stellar eclipsing binary blended with the star closer than about 2 arcsec (bound or in the background), which neither Gaia nor the TESS centroids would separate; a grazing stellar eclipse at twice the period (odd and even differ by 2.0 sigma, not significant); a non-grazing transit with a strongly underestimated stellar radius (the free fit needs 0.16 solar density, which would require a star of about 1.9 Rsun at the catalogued mass, inconsistent with the Gaia radius of 1.35 Rsun).

## Confidence

That the periodic dip exists: high (7 QLP sectors and 3 more in TESScut pixels, 2018 to 2026). That it comes from the star or something within about 2 arcsec of it: moderate to high (10 sectors; the only capable neighbour is excluded; the centroid scatter matches known planets). That the eclipser is a companion of this star: not established; a blended eclipsing binary remains open. These are judgments.

## What would settle it

High-resolution imaging for close companions; multi-colour transit photometry (a blended stellar eclipse changes depth with colour); radial velocities at quadrature (about 0.15 km/s for a Jupiter mass, 1.6 km/s for 10 Mjup, 15 km/s for 0.1 Msun); Gaia DR4 epoch velocities folded on the TESS period. Next transits: BTJD 4216.6010 + n x 1.8836500.

## Code

`findings/code/tic-231696754-eclipsing-companion/`: the post-processing commands in order (`run_s95.sh`), the sector-95 scripts that were added (`40_collect_p95.py`, `xmatch_p95.py`) or changed (`38_fig_p95.py`, label only), the merged result tables, the vetting verdicts and the rules. The search pipeline (`proc_sector.sh`, steps 05 to 30) is the one published in `findings/code/tic-219329329-transit-candidate/`; the centroid, secondary, timing, colour-magnitude, archive and MCMC fit scripts are the ones published in `findings/code/tic-349197137-eclipsing-companion/`, and the per-transit null and lookup scripts the ones in `findings/code/tic-121288508-eclipsing-companion/`, all unchanged.

## Log

- 2026-12-12: staged. Not submitted anywhere; nothing sent to any party.
- 2026-12-12: corrected after a novelty audit: eumemic listed this star first (github.com/eumemic/exoplanets, commit 20d5a2a, 2026-10-09) at the same period (P 1.883643 d, 2310 ppm); the page is now a recovery, with discoverer, discovered date, credit and known-object check updated.
