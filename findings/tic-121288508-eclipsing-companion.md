---
id: tic-121288508-eclipsing-companion
name: TIC 121288508 (eclipsing companion candidate)
batch_count: null
short_description: "Independent recovery and vetting of an 11 ppt, 3.027-day grazing eclipse on an F/G star first listed by Planodia"
claim: "Independent recovery and vetting of a signal first listed, without vetting, by the Planodia volunteer-computing TESS search (A. Yavuz, bitboinc; automated, unvetted BLS candidate tables on Zenodo, 2026-10-27), sector 34 (doi:10.5281/zenodo.23680792): strongest peak P 3.0249 d, depth 11.3 ppt, 5 transits, listed with status 'new'. TIC 121288508 (Tmag 13.5, an F/G star about 1.1 kpc away) shows a V-shaped 10.7 ppt, 2.2 h dip every 3.0270769 d in 3 TESS QLP sectors (2023, 2025 and 2026; 19 transits, 18 at 3 sigma or more) and in the TESScut pixels of sectors 7 (2019) and 34 (2021). Difference images in all 5 sectors centre the dip within 0.2 arcsec of the Gaia position of the star; the only Gaia source closer than 27 arcsec (G 20.8 at 2.8 arcsec) is disfavoured by the centroids and too faint to make the dip. Odd and even depths agree (0.5 sigma) and there is no significant secondary eclipse (below 2.0 ppt at 3 sigma). ASAS-SN g-band photometry shows a dip of 8.9 +- 2.4 ppt at the TESS ephemeris. The star is absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD, VizieR variable-star and eclipsing-binary (including the Kostov et al. 2025 TESS list), Villanova, Gaia eclipsing-binary, orbit and exoplanet tables and Skydex on 2026-12-11. Every limb-darkened fit with the catalogued stellar density puts the chord on the stellar limb (grazing; no non-grazing solution below 1.58 Rjup) and the host sits 0.6 to 0.7 mag above the main sequence, so this is an eclipsing companion candidate, not a planet. A blended or bound eclipsing binary is not excluded."
claim_type: recovery
status: candidate
kind: eclipsing companion candidate
moving: false
discoverer: "Planodia (A. Yavuz and bitboinc volunteers), unvetted listing; independent recovery and vetting: Tim Lantin (@timlantin)"
discovered_date: "2026-10-27"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/tic-121288508-eclipsing-companion/tic-121288508.png
  figure_caption: "Left: QLP sectors 61, 88 and 99 folded on the period. Second panel: the dip, 15-minute median bins. Right: difference images (out of transit minus in transit) of sectors 99, 34 and 88, 11x11 TESS pixels (21 arcsec each); x marks the Gaussian centroid of the dip. A second figure (sky centroids, depth by sector and reduction, phase 0.5, odd/even) is in the Evidence section."
coords:
  ra_deg: 128.687210
  dec_deg: -4.941374
  epoch_mjd: 57388.0
identifiers:
  - "TIC 121288508"
  - "Gaia DR3 3065433199855457792"
summary_rows:
  - label: period
    value: "3.0270769 d"
    dim: "+- 0.0000058 d; straight line through the mid-times of sectors 61, 88 and 99 (2023 to 2026)"
  - label: mid-transit
    value: "BTJD 4063.2240"
    dim: "+- 0.0013 d; last observed epoch (BJD - 2457000). Reference BTJD 3581.9188 +- 0.0009"
  - label: depth
    value: "10.7 ppt"
    dim: "+- 0.45 ppt; mean box depth of 19 transits. V-shaped: trapezoid depth 15.2 ppt, flat fraction 0.1"
  - label: duration
    value: "2.27 h"
    dim: "2.18 to 2.36 h; first to last contact, limb-darkened MCMC fit with the TIC density prior"
  - label: transits measured
    value: "19 in 3 QLP sectors, 18 at 3 sigma or more; dip also in TESScut pixels of sectors 7 and 34"
    dim: "per-transit chi-square 25.0 for 18 dof; 200 off-transit null phases give a median reduced chi-square of 1.09 (24 per cent reach the real value)"
  - label: star
    value: "G 13.87, BP-RP 0.73, parallax 0.925 +- 0.018 mas, RUWE 0.91 (DR3) / 0.95 (DR4)"
    dim: "TIC 8.2: Teff 6178 K, 1.40 Rsun, 1.18 Msun; Gaia DR3 GSP-Phot 5925 K, [M/H] -0.5; FLAME 1.43 Rsun, 1.07 Msun; no Gaia orbit"
  - label: host in the colour-magnitude diagram
    value: "0.59 mag above the 50-pc median at its colour (DR3; 0.70 in DR4)"
    dim: "no extinction correction (Gaia A_G 0.015); screen (b) sends it to the eclipsing-companion track"
  - label: odd/even
    value: "10.9 +- 0.6 ppt odd, 10.4 +- 0.7 ppt even"
    dim: "0.5 sigma apart"
  - label: secondary eclipse
    value: "none significant: 0.77 +- 0.41 ppt at phase 0.5"
    dim: "3-sigma limit 2.0 ppt; calibrated scan of all phases, maximum 3.1 sigma, p = 0.05"
  - label: shape
    value: "grazing: P(b + k > 1) = 1.00 (TIC density prior), 1.00 (Gaia FLAME prior), 0.93 (free density)"
    dim: "b = 1.25 (1.03 to 1.50) with the TIC prior; the best non-grazing fit (b = 0.85, 1.69 Rjup) is worse by 9.7 (TIC prior), 13.4 (Gaia prior) or 2.5 (free density) in -2 ln L"
  - label: difference image
    value: "on the star in 5 of 5 sectors; mean centroid 0.15 +- 0.31 arcsec from the Gaia position"
    dim: "chi-square 8.0 for 10 dof about the star, 101 about the G 20.8 source at 2.8 arcsec; 5 known TOIs measured the same way in sector 99: 2.0 to 3.2 arcsec (4 of 5)"
  - label: ground archive
    value: "ASAS-SN g: 8.9 +- 2.4 ppt at the TESS ephemeris"
    dim: "2017 to 2026; period scan near P: S/N 5.2, p = 0.025 against random trial periods; consistent with the TESS depth"
  - label: status
    value: "eclipsing companion candidate; no rule overrides"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 3.0270769 d), within 6 h of mid-transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 121288508 - QLP sectors 61, 88, 99, 15-minute bins (mean, standard error)"
        points: [[-0.08087, -0.89, 1.29], [-0.07743, 2.37, 1.19], [-0.07399, 0.26, 1.38], [-0.07054, 1.99, 1.29], [-0.0671, -0.3, 1.12], [-0.06366, 1.5, 1.38], [-0.06022, 1.56, 1.28], [-0.05678, 0.61, 1.32], [-0.05334, 3.29, 1.36], [-0.0499, 2.7, 1.17], [-0.04646, 0.71, 1.49], [-0.04301, 1.84, 1.4], [-0.03957, 1.77, 1.25], [-0.03613, 0.15, 1.32], [-0.03269, 3.9, 1.09], [-0.02925, -0.35, 1.17], [-0.02581, 1.35, 1.44], [-0.02237, 0.0, 1.34], [-0.01893, 1.01, 1.35], [-0.01549, 1.9, 1.22], [-0.01204, -1.57, 1.3], [-0.0086, -8.47, 1.07], [-0.00516, -10.27, 1.33], [-0.00172, -14.58, 1.29], [0.00172, -11.66, 1.3], [0.00516, -9.59, 1.09], [0.0086, -5.78, 1.27], [0.01204, -1.09, 1.23], [0.01549, -0.1, 1.35], [0.01893, 2.1, 1.42], [0.02237, 1.63, 1.23], [0.02581, 0.62, 1.41], [0.02925, 2.2, 1.37], [0.03269, 0.83, 1.29], [0.03613, 1.24, 1.27], [0.03957, 2.8, 1.37], [0.04301, 0.34, 1.36], [0.04646, -0.03, 1.23], [0.0499, -0.17, 1.25], [0.05334, 1.69, 1.15], [0.05678, 0.81, 1.22], [0.06022, 0.49, 1.29], [0.06366, 0.07, 1.3], [0.0671, 0.5, 1.16], [0.07054, 0.78, 1.41], [0.07399, 0.7, 1.17], [0.07743, 0.36, 1.46], [0.08087, 2.03, 1.2]]
reproduce:
  command: "bash findings/code/tic-219329329-transit-candidate/proc_sector.sh 99 <dir with the sector-99 search results> && bash findings/code/tic-121288508-eclipsing-companion/run_s99.sh"
  files:
    - path: findings/code/tic-121288508-eclipsing-companion/results_121288508.json
      label: "Every measured number for this star: detection, all-sector check, transit fits (grid and three density-prior MCMC runs), per-transit depths and their null calibration, ephemeris, secondary and odd/even, sky centroids, colour-magnitude position, TIC and Gaia FLAME parameters, Gaia DR3/DR4 rows, ground archives"
    - path: findings/code/tic-121288508-eclipsing-companion/novelty_121288508.json
      label: "Catalogue lookups for this star with the result of each positive control, including the hand-run Kostov+ 2025, SIMBAD and Skydex checks"
    - path: findings/code/tic-121288508-eclipsing-companion/search_s99.json
      label: "Sector-99 search: counts at each stage, mirrored-flux control, blind TOI recovery, triage and pixel-vetting counts, all-sector check of the 4 unlisted leads, centroid control on known TOIs"
    - path: findings/code/tic-121288508-eclipsing-companion/vetted_s99.csv
      label: "All 23 pixel-vetted sector-99 periodic hits with their verdicts"
    - path: findings/code/tic-121288508-eclipsing-companion/epochs_121288508.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/tic-121288508-eclipsing-companion/fold_121288508.csv
      label: "Folded light curve, 15-minute bins (the viewer data)"
    - path: findings/code/tic-121288508-eclipsing-companion/CRITERIA_transits.txt
      label: "Search rules, the pre-set host screens and every sector-99 change"
    - path: findings/code/tic-121288508-eclipsing-companion/run_s99.sh
      label: "Every post-processing command run for sector 99, in order"
    - path: findings/code/tic-121288508-eclipsing-companion/40_collect_p99.py
      label: "Merges the outputs into the three JSON files"
    - path: findings/code/tic-121288508-eclipsing-companion/43_pertransit_null_p99.py
      label: "Null calibration of the per-transit depth chi-square"
    - path: findings/code/tic-121288508-eclipsing-companion/38_fig_p99.py
      label: "Second figure (centroids, depth by sector, phase 0.5, odd/even)"
    - path: findings/code/tic-121288508-eclipsing-companion/26_planet_tables_p93.py
      label: "VizieR planet-candidate tables and Gaia DR3 planetary-transit lookup"
    - path: findings/code/tic-121288508-eclipsing-companion/27_positional_p93.py
      label: "60-arcsec positional check in the TOI/CTOI tables, Exoplanet Archive and SIMBAD"
    - path: findings/code/tic-219329329-transit-candidate/proc_sector.sh
      label: "Search post-processing pipeline (published with an earlier finding)"
    - path: findings/code/tic-349197137-eclipsing-companion/fit_p93.py
      label: "Density-prior MCMC transit fit (published with an earlier finding, unchanged)"
    - path: findings/code/tic-349197137-eclipsing-companion/33_centroid_sky.py
      label: "Sky-frame difference-image centroids (published with an earlier finding, unchanged)"
  repo: null
  data_inputs: "TESS QLP light curves (HLSP, sectors 61, 88, 99) and TESScut FFI cutouts (sectors 7, 34, 61, 88, 99) from MAST; TIC 8.2; Gaia DR3 and DR4 (ESA archive); ExoFOP-TESS TOI and CTOI tables; NASA Exoplanet Archive; ASAS-SN Sky Patrol V3; all public"
credit:
  observed_by: "NASA TESS; ESA Gaia"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP; Huang et al. 2020; Kunimoto et al. 2021) and TESS full-frame images served by MAST TESScut; TESS Input Catalog and SPOC-calibrated full-frame images (TESS Science Processing Operations Center); ASAS-SN Sky Patrol"
  found_by: "First listed, unvetted, by the Planodia search (A. Yavuz and the bitboinc volunteers; Zenodo, 2026-10-27); independently recovered, vetted and classified by Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 61, 88 and 99 and TESScut cutouts as held at MAST on 2026-12-11; Gaia DR3 and DR4"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-11"
  sources:
    - "ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), fresh downloads, by TIC and within 21 and 60 arcsec (controls: pi Men by position; first CTOI row by its own position); read only"
    - "NASA Exoplanet Archive ps and toi tables, by TIC and within 60 arcsec (control pi Men; negative control TIC 123)"
    - "MAST TESS TCE list for the TIC (control pi Men; negative control TIC 123)"
    - "AAVSO VSX live API, 10 and 63 arcsec (control FU Pup)"
    - "SIMBAD, CfA mirror TAP (simbad.cfa.harvard.edu), 30-arcsec cone and identifier lookup, with pi Men before and after and an empty-field negative control; the pipeline's first SIMBAD attempt failed its controls (CfA time-out, Strasbourg HTTP 404) and was not counted"
    - "VizieR (Harvard mirror), 20 variability and eclipsing-binary tables (VSX, GCVS, ASAS-SN, ASAS-3, ATLAS, ZTF, WISE, Prsa+ 2022 TESS EBs, Kostov+ 2025 TESS EB candidates, Gaia DR3 variability, OGLE and others) at 21 arcsec, each table self-tested immediately before its cone; one table (J/MNRAS/503/200) failed its self-test and is not counted"
    - "Kostov+ 2025 TESS EB candidates (J/ApJS/279/50) again by hand at 21 arcsec, with control TIC 1051 recovered before and after"
    - "Villanova TESS eclipsing-binary catalogue page for the TIC (control TIC 185259483)"
    - "Gaia DR3 vari_eclipsing_binary, vari_classifier_result, nss_two_body_orbit and vari_planetary_transit; Gaia DR4 main-table flags and every DR4 vari_ and nss_ table for the source; DR4 vari_eclipsing_binary, nss_two_body_orbit, gaia_exoplanet_candidates, vari_planetary_transit and nss_multiplicity within 21 arcsec (each cone self-tested on a row of its table)"
    - "7 VizieR planet-candidate tables (5 others failed their self-tests and are not counted)"
    - "arXiv full-text search for the TIC and Gaia identifiers (control TIC 470710327)"
    - "Skydex repository findings including code/ tables (by TIC and Gaia ID), and pull requests open and closed (control TIC 349197137)"
    - "ALeRCE ZTF alert broker, object detections of ZTF19aabxbqg (0.1 arcsec), folded on the TESS ephemeris"
    - "Ground archives at the TESS ephemeris: ASAS-SN Sky Patrol V3, SuperWASP DR1 (CERIT-SC), KELT (NASA Exoplanet Archive); control WASP-4 b recovered in ASAS-SN and SuperWASP"
  result: "Correction (2026-12-12): this check missed an earlier public listing: the Planodia volunteer-computing TESS search (A. Yavuz, bitboinc; automated, unvetted BLS candidate tables on Zenodo, 2026-10-27), sector 34 (doi:10.5281/zenodo.23680792): strongest peak P 3.0249 d, depth 11.3 ppt, 5 transits, listed with status 'new'. None of the sources below covers Zenodo. Original result as first posted: No entry for TIC 121288508 or any source within the search radius in the TOI, CTOI, Exoplanet Archive, TCE, VSX, SIMBAD (nearest object a G 18.1 field star at 29.6 arcsec), VizieR, Kostov+ 2025, Villanova, Gaia eclipsing-binary, orbit, exoplanet or multiplicity, arXiv or Skydex lookups; every counted lookup's positive control passed. Gaia DR4 flags the star POSSIBLE (score 0.12) with no best class; DR3 has no variability flag. ALeRCE lists the star as ZTF19aabxbqg (3 alerts in 2019 and 2020 of mixed sign, classified stellar); none falls within 9 h of a predicted mid-transit, so they are not eclipse detections. ASAS-SN g shows the dip at 8.9 +- 2.4 ppt; SuperWASP has no object within 20 arcsec and KELT no light curve. Not checked: Gaia DR4 epoch photometry (data server HTTP 500 / no data in 3 attempts), ATLAS forced photometry, 5 VizieR planet-candidate tables and 1 variability table whose self-tests failed."
reported_to: "not yet"
---
## Prior report

This signal was public before our page. The Planodia volunteer-computing TESS search (A. Yavuz, bitboinc; automated, unvetted BLS candidate tables on Zenodo, 2026-10-27), sector 34 (doi:10.5281/zenodo.23680792): strongest peak P 3.0249 d, depth 11.3 ppt, 5 transits, listed with status 'new'. Those tables are automatic box-search detections with no vetting (their README notes that most strong signals are eclipsing binaries, blends or instrumental). Our period (3.0270769 d) agrees. Our novelty check did not search Zenodo and missed it. The vetting, ephemeris, centroids and eclipsing-companion classification below are ours.

## Evidence

![Sky-frame centroids per sector, depth by sector and reduction, phase 0.5, odd and even transits](assets/tic-121288508-eclipsing-companion/tic-121288508-checks.png)

**Search and funnel.** Found in the sector-99 Transit Least Squares search of 81,685 dwarfs (TIC radius up to 1.5 Rsun, |b| > 20 deg) at P = 3.0254 d, SDE 13.7, S/N 17.6, depth 9.9 ppt, 5 transits. Rule T passed 54 real against 29 mirrored-flux detections (2 in both); the shared-ephemeris rule E dropped none, leaving 52 periodic hits. In the blind recovery, of the 42 not-false-positive TOIs with P = 0.6 to 8.9 d on searched stars, the period was found for 27 (26 at SDE >= 9) and 11 passed the full rule T. Catalogue triage queued 23 hits (29 dropped as catalogued, Kostov+ 2025 EBs or their neighbours, Gaia NSS, or a variable neighbour at the same period; no lookup errors) and pixel vetting (rules V1 to V7, unchanged) passed 1: TIC 121288508. None of the 4 TOIs in the queue passed pixel vetting (two on a capable neighbour within 10.5 arcsec, two off target), so this sector gives no pixel-level TOI recovery; the centroid method itself was tested on 5 known planets (below). Three unlisted stars that failed exactly one pixel rule were also taken to the all-sector check; none is staged (an 11-sigma odd/even binary, an 81-sigma secondary, and a planet-like signal with a capable Gaia neighbour 3.4 arcsec away).

**All sectors.** QLP sectors 61 (2023), 88 (2025) and 99 (2026) joined: the dip is at >= 4 sigma in each (box depths 12.2 +- 0.8, 10.7 +- 0.8 and 9.9 +- 0.5 ppt; chi-square 5.9 for 2 dof after rescaling by the off-transit null, p about 0.05). Of 19 transits, 18 are individually at 3 sigma or more; the per-transit chi-square (25.0 for 18 dof) is matched by the same statistic at 200 random off-transit phases in 24 per cent of cases. QLP files of sectors 7 and 34 use an older format; the TESScut pixels show the dip at 11.9 ppt (sector 7, 2019) and 10.8 ppt (sector 34, 2021) in 3x3 pixels on the 2023 to 2026 ephemeris. The three QLP mid-times lie on a straight line (chi-square 0.1 for 1 dof).

**On target, sector by sector** (`33_centroid_sky.py`; offsets east and north in arcsec from the TIC position; the Gaia DR3 position is at -0.02, -0.17).

| Sector | Transits | Centroid east, north (arcsec) | Depth 1x1 / 3x3 / 5x5 px (ppt) |
|---|---|---|---|
| 7 | 8 | 1.05 +- 0.90, 0.40 +- 0.45 | 12.6 / 11.9 / 8.6 |
| 34 | 7 | -0.56 +- 0.41, 0.18 +- 1.03 | 11.6 / 10.8 / 8.3 |
| 61 | 7 | -0.49 +- 0.54, -0.24 +- 0.71 | 11.1 / 11.0 / 6.8 |
| 88 | 7 | 0.06 +- 0.78, -1.00 +- 0.68 | 12.1 / 10.3 / 5.5 |
| 99 | 6 | 1.33 +- 1.17, 0.66 +- 1.37 | 10.4 / 10.6 / 6.6 |

Weighted mean (-0.14 +- 0.30, -0.05 +- 0.32) arcsec, 0.15 arcsec from the Gaia position; chi-square 8.0 for 10 dof about the star. The same code on five known TOIs in sector 99 (TOI 674, 567, 3422 and 2642 with 3 to 9 transits each) gives offsets of 3.2, 2.5, 2.0 and 2.1 arcsec; the fifth (TOI 6275, 3 transits) is 16.6 arcsec off with a 7.5-arcsec error in one axis. So the method's systematic error is a few arcsec per sector; the five sectors here, taken in five different years (2019 to 2026), scatter consistently around the star. The only Gaia DR3 source within 27 arcsec is a G 20.8 object 2.8 arcsec to the north-east (RP 18.5, probably contaminated by the star): its chi-square is 101 for 10 dof, and at about 1 per cent of the star's flux it would need an eclipse deeper than 100 per cent. The sources at 27.7 and 27.9 arcsec (G 18.1 and 18.5) are excluded (chi-square > 8,000). The brightest difference-image pixel is the star's in all 4 sectors tested; the depth falls in the 5x5 aperture as expected when more neighbour light is added, not as for an off-target source.

**Host star.** Gaia DR3 RUWE 0.91, DR4 RUWE 0.95, ipd_frac_multi_peak 0 in both, no non-single-star flag, no NSS orbit in DR3 or DR4, no DR4 multiplicity row within 21 arcsec. M_G = 3.70, 0.59 mag above the median of Gaia DR3 stars within 50 pc at its BP - RP of 0.73 (DR4: 0.70 mag), without an extinction correction (Gaia A_G 0.015). Gaia FLAME gives 1.43 Rsun, 1.07 Msun and an evolutionary stage at the end of the main sequence (age about 7 Gyr), and GSP-Phot a metal-poor ([M/H] -0.5) 5925 K star; a slightly evolved star, or an unresolved binary, fits that position. Under screen (b) this puts the star on the eclipsing-companion track.

**Shape, secondary, odd/even.** Limb-darkened fit (quadratic, emcee, 32 walkers x 4,000 steps, QLP sectors 61, 88, 99; `fit_p93.py`) with a stellar-density prior of +-0.08 dex: with the TIC value (0.43 solar), every posterior sample is grazing, b = 1.25 (16th to 84th percentile 1.03 to 1.50), k = 0.40 (0.21 to 0.64); the fitted density 0.45 (0.40 to 0.52) solar agrees with the catalogue. With the Gaia FLAME density (0.36 solar) every sample is grazing as well. Left free, the density stays at 0.48 (0.40 to 0.60) solar and 93 per cent of samples are grazing. The best non-grazing solution (b = 0.85, k = 0.125, 1.69 Rjup) is worse than the best grazing one by 9.7 (TIC prior), 13.4 (Gaia prior) and 2.5 (free) in -2 ln L, and the pipeline grid fit (`28_fit.py`) allows no non-grazing body smaller than 1.58 Rjup. In a grazing geometry the size of the eclipser is poorly constrained (k from 0.2 to 0.6, i.e. a few Jupiter radii to a low-mass star). Autocorrelation times are 80 to 170 steps (the second half of each chain is 12 to 25 of them). Secondary at phase 0.5: 0.77 +- 0.41 ppt (1.9 sigma; 3-sigma limit 2.0 ppt); the deepest box at any other phase reaches 3.1 sigma, matched by time-shifted copies of the light curve 5 per cent of the time. Odd 10.9 +- 0.6, even 10.4 +- 0.7 ppt (0.5 sigma).

**Velocities.** Gaia DR4 gives 28.5 +- 3.5 km/s from 25 transits and DR3 46.0 +- 7.4 km/s from 22 (2.1 sigma apart). At G_RVS about 13 these come from combined spectra and do not constrain an orbit; no mass limit is derived.

**Gaia variability.** Gaia DR4 phot_variable_flag POSSIBLE (score 0.12), no best class; DR3 NOT_AVAILABLE. Screen (a) does not fire.

**Ground photometry (archival, 2026-12-11).**
- ASAS-SN Sky Patrol V3 (AV3_083444.93-045628.9, 0.16 arcsec; 5,356 g and 1,005 V points, 2017 to 2026): box depth at the TESS ephemeris 8.9 +- 2.4 ppt in g (3.8 sigma, consistent with the TESS depth); a box scan within 0.2 per cent of P gives S/N 5.2, above the 95th percentile (5.1) of 40 random trial periods (p = 0.025). V: -8.8 +- 7.3 ppt (15 points in transit, not informative). Control: WASP-4 b recovered at 22 ppt (S/N 18.6).
- SuperWASP DR1: no object within 20 arcsec (control WASP-4 b recovered at S/N 36.6). KELT: no light curve (control position returned its rows).
- ALeRCE: the star is ZTF alert object ZTF19aabxbqg with 3 alerts (MJD 58491.43, 59192.40, 59192.48; two negative, one positive difference), at 31, 10 and 12 h from the nearest predicted mid-transit; not eclipse-related.
- Not checked: Gaia DR4 epoch photometry (three download attempts; HTTP 500 or no data), ATLAS forced photometry (account needed), ZTF light curves (only the ZTF variable-star catalogue was checked, in the triage).

**Rule overrides.** None. The all-sector check grades the star "not staged: radius 1.7 Rjup", which bars planet wording; it is framed as an eclipsing-companion candidate (grazing fit, host above the main sequence). The changes made in sector-99 post-processing (a gated pipeline run, a T14 fix in a copied script, the deep check of three single-rule failures) are listed in `CRITERIA_transits.txt`.

## Numbers

- Period 3.0270769 +- 0.0000058 d; mid-transit BTJD 3581.9188 +- 0.0009 (epoch 204 from BTJD 2964.398), last observed BTJD 4063.2240 +- 0.0013 (epoch 363).
- Box depth 10.7 +- 0.45 ppt (mean of 19 transits); trapezoid depth 15.2 ppt, flat fraction 0.1; duration 2.27 h (2.18 to 2.36 h; MCMC, TIC prior); a/R 6.8.
- Star: TIC 121288508, Gaia DR3 3065433199855457792, RA 128.687210, Dec -4.941374 (ICRS, epoch 2016.0), Tmag 13.49, G 13.87, BP - RP 0.73, parallax 0.925 +- 0.018 mas (DR3), 0.883 +- 0.012 mas (DR4); TIC 8.2 Teff 6178 K, 1.40 Rsun, 1.18 Msun, density 0.43 solar.

## Derived, with assumptions

If the eclipser orbits this star (TIC: 1.40 Rsun, 1.18 Msun): orbital distance 0.044 AU (a/R 6.8). The chord is grazing in every fit with the catalogued density, so only a lower limit on the eclipser's size follows: no solution smaller than about 1.6 Rjup fits, and the grazing posterior runs from about 2 to 9 Rjup (k 0.2 to 0.6), i.e. from a brown dwarf or an inflated giant planet to an M dwarf. A non-grazing planet is disfavoured. If instead the dip comes from an unresolved background or bound eclipsing binary, its true depth is larger and nothing about its components follows.

## False positives not excluded

A stellar eclipsing binary blended with the star (bound or in the background, closer than about 1 arcsec, where Gaia would not separate it); a grazing stellar eclipse at twice the period (two equal eclipses; odd and even agree to 0.5 sigma, so this cannot be told apart); a grazing low-mass star on this star, which the Gaia velocities do not limit. The host's position above the main sequence also allows the star itself to be an unresolved binary.

## Confidence

That the periodic dip exists: high (3 QLP sectors and 2 more in TESScut pixels, 2019 to 2026, two reductions; also seen in ASAS-SN g at 3.8 sigma). That it comes from the star or something within about an arcsecond of it: high (5 sectors; every catalogued neighbour disfavoured or too faint). That the eclipser is a substellar companion of this star: not established; the grazing shape leaves stellar eclipsers open. These are judgments.

## What would settle it

Radial velocities at the two quadratures (semi-amplitude about 10 km/s for an 80 Mjup brown dwarf, 12 km/s for a 0.1 Msun star, 50 km/s for a 0.5 Msun star), multi-colour transit photometry (a blended stellar eclipse changes depth with colour) and high-resolution imaging for close companions. Next transits: BTJD 4063.2240 + n x 3.0270769.

## Code

`findings/code/tic-121288508-eclipsing-companion/`: the post-processing commands in order (`run_s99.sh`), the sector-99 copies of scripts that were changed or added (`*_p99.py`, with the change stated in each header), two sector-93 lookup scripts not published before (`26_planet_tables_p93.py`, `27_positional_p93.py`), the merged result tables, the vetting verdicts and the rules. The search pipeline (`proc_sector.sh`, steps 05 to 30) is the one published in `findings/code/tic-219329329-transit-candidate/`; the centroid, secondary, timing, colour-magnitude, archive and MCMC fit scripts are the ones published in `findings/code/tic-349197137-eclipsing-companion/` (and `37_gaia_epochs.py` in `findings/code/tic-379195818-eclipsing-companion/`), all unchanged.

## Log

- 2026-12-11: staged. Not submitted anywhere; nothing sent to any party.
- 2026-12-12: corrected after a novelty audit: the Planodia volunteer TESS search (A. Yavuz, Zenodo, 2026-10-27) listed this signal first, unvetted, at the same period; the page is now a recovery, with discoverer, date, credit and known-object check updated.
