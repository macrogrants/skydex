---
id: tic-235046039-eclipsing-companion
name: TIC 235046039 (eclipsing companion candidate)
batch_count: null
short_description: "Independent recovery and vetting of a 7.7 ppt, 1.589-day eclipse on a K star (Gaia pair) first listed by Planodia"
claim: "Independent recovery and vetting of a signal first listed, without vetting, by the Planodia volunteer-computing TESS search (A. Yavuz, bitboinc; automated, unvetted BLS candidate tables on Zenodo, 2026-10-27), sectors 4, 6, 32 and 33 (doi:10.5281/zenodo.23680623, 23680662, 23680710, 23680760): strongest peak P 1.5887 to 1.5891 d, depth 6.6 to 7.4 ppt, listed with status 'new'. TIC 235046039 (Tmag 13.0, a K star about 420 pc away) shows a V-shaped 7.7 ppt, 1.25 h dip every 1.588813 d in TESS QLP sectors 87 and 98 (2024 and 2025; 34 transits, all individually at 3 sigma or more) and in the TESScut pixels of sectors 31 to 33 (2020) at the same depth. Difference images in 5 sectors centre the dip 0.6 arcsec from the Gaia position of the star; no other Gaia DR3 source lies within 27 arcsec. Odd and even depths agree (1.0 sigma) and there is no eclipse at phase 0.5 (below 0.61 ppt at 3 sigma). The star is absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD, VizieR variable-star and eclipsing-binary tables including Kostov et al. 2025, Gaia eclipsing-binary, orbit and exoplanet tables and Skydex on 2026-12-12. Gaia DR4 resolves a faint companion (G 17.4, 0.65 arcsec, about 260 au; nss_resolved_pair) that TESS cannot separate, and the star has RUWE 3.5 in DR3 and sits 0.6 mag above the main sequence. The limb-darkened fits allow only a grazing chord. The dip is therefore either a grazing eclipse of the K star by a third body or an eclipse in the faint companion, which would make that companion an eclipsing binary; either way this is an eclipsing companion candidate, not a planet candidate."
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
  figure: findings/assets/tic-235046039-eclipsing-companion/tic-235046039.png
  figure_caption: "Left: QLP sectors 87 and 98 folded on the period. Second panel: the dip, 15-minute median bins. Right: difference images (out of transit minus in transit) of sectors 98, 31 and 87, 11x11 TESS pixels (21 arcsec each); x marks the Gaussian centroid of the dip. A second figure (sky centroids, depth by sector, phase 0.5, odd/even) is in the Evidence section."
coords:
  ra_deg: 82.403063
  dec_deg: -48.435819
  epoch_mjd: 51544.5
identifiers:
  - "TIC 235046039"
  - "Gaia DR3 4797018774988969472"
summary_rows:
  - label: period
    value: "1.588813 d"
    dim: "+- 0.000002 d; QLP mid-times of sectors 87 and 98 plus the 2020 TESScut transits (20 +- 2 min later than the 2-sector ephemeris predicts). QLP sectors alone: 1.5888265 +- 0.0000069 d"
  - label: mid-transit
    value: "BTJD 4016.2700"
    dim: "+- 0.0010 d; last observed epoch (BJD - 2457000). Reference BTJD 3846.2656 +- 0.0007"
  - label: depth
    value: "7.7 ppt"
    dim: "+- 0.3 ppt; box depth of the folded QLP light curve. V-shaped: trapezoid depth 9.7 ppt, flat fraction 0.2. Sector 87 7.9 +- 0.4, sector 98 7.0 +- 0.3 ppt (mean of per-transit depths)"
  - label: duration
    value: "1.25 h"
    dim: "1.22 to 1.30 h; first to last contact, limb-darkened MCMC fit with the TIC density prior"
  - label: transits measured
    value: "34 in 2 QLP sectors, all at 3 sigma or more; also in TESScut pixels of sectors 31, 32, 33 (2020)"
    dim: "per-transit chi-square 33.1 for 32 dof (33 transits on the refined timing ephemeris); 200 off-transit null phases give a median reduced chi-square of 1.25 (79 per cent reach the real value). TESScut 2018 sectors 4 to 6 have 30-minute cadence and too few usable points"
  - label: star
    value: "G 13.58, BP-RP 1.10, parallax 2.397 +- 0.029 mas (DR3), RUWE 3.47 (DR3), ipd_frac_multi_peak 49"
    dim: "TIC 8.2: Teff 5054 K, 1.02 Rsun, 0.84 Msun (no errors given); Gaia GSP-Phot 4971 K, log g 4.44; FLAME 0.97 Rsun"
  - label: Gaia DR4 companion
    value: "Gaia DR4 4797018774987344384: G 17.39, 0.65 arcsec south, parallax 2.74 +- 0.11 mas"
    dim: "nss_resolved_pair (DiverseJerk, separation 649 mas = 259 au, flags 0) and nss_multiplicity; not in DR3. Too close for TESS or the centroids to separate. Credit: Gaia DR4"
  - label: host in the colour-magnitude diagram
    value: "0.59 mag above the 50-pc median at its colour (DR3; 0.61 in DR4)"
    dim: "no extinction correction (GSP-Phot A_G 0.02); with RUWE 3.47 this is screen (b): eclipsing-companion track"
  - label: odd/even
    value: "7.44 +- 0.38 ppt odd, 8.01 +- 0.40 ppt even"
    dim: "1.0 sigma apart; an equal-eclipse binary at twice the period is not excluded"
  - label: secondary eclipse
    value: "none at phase 0.5: -0.11 +- 0.20 ppt"
    dim: "3-sigma limit 0.61 ppt. The calibrated scan of all phases peaks at phase 0.66 (0.68 +- 0.21 ppt, 3.22 sigma, p = 0.005); unexplained, see Evidence"
  - label: shape
    value: "grazing: P(b + k > 1) = 1.00 (TIC density prior), 0.99 (free density)"
    dim: "fitted density 1.03 (0.91 to 1.17) solar with the prior (catalogue 0.79), 1.10 (0.96 to 1.30) free. Best non-grazing fit (b = 0.85, about 1.0 Rjup) worse by 12.1 (prior) or 5.7 (free) in -2 ln L; the grid fit allows no non-grazing chord"
  - label: difference image
    value: "on the star in 5 sectors; mean centroid 0.55 arcsec from the Gaia position (0.43 +- 0.31 E, 0.35 +- 0.29 N)"
    dim: "chi-square 24.0 for 10 dof about the star, 35.2 about the 0.65-arcsec companion (not a reliable separation, see Evidence); nearest other Gaia source G 20.3 at 27.6 arcsec. Known TOIs measured the same way in sector 98: 2.5 to 4.9 arcsec"
  - label: ground archive
    value: "ASAS-SN g: 2.5 +- 2.0 ppt at the TESS ephemeris (not significant; 2.4 sigma below the TESS depth)"
    dim: "2017 to 2026, 10,895 points; V 6.6 +- 4.4 ppt; no SuperWASP object within 20 arcsec; no KELT light curve"
  - label: status
    value: "eclipsing companion candidate; one declared rule override (Gaia DR4 NSS entry), see Evidence"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 1.58882 d), within 6 h of mid-transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 235046039 - QLP sectors 87 and 98, 15-minute bins (mean, standard error)"
        points: [[-0.15407, 0.29, 0.5], [-0.14751, 0.01, 0.47], [-0.14096, 0.1, 0.49], [-0.1344, 0.18, 0.55], [-0.12785, -0.15, 0.46], [-0.12129, -0.12, 0.54], [-0.11473, 0.18, 0.51], [-0.10818, 1.02, 0.52], [-0.10162, 0.23, 0.46], [-0.09507, 1.17, 0.58], [-0.08851, 1.02, 0.52], [-0.08195, 0.21, 0.51], [-0.0754, 1.17, 0.53], [-0.06884, -0.17, 0.53], [-0.06228, 0.77, 0.55], [-0.05573, 0.21, 0.57], [-0.04917, 0.86, 0.47], [-0.04262, 0.18, 0.47], [-0.03606, 1.38, 0.48], [-0.0295, -0.39, 0.54], [-0.02295, 0.35, 0.49], [-0.01639, -0.32, 0.57], [-0.00983, -2.45, 0.65], [-0.00328, -7.85, 0.6], [0.00328, -7.86, 0.6], [0.00983, -5.22, 0.5], [0.01639, 0.05, 0.61], [0.02295, 0.74, 0.58], [0.0295, 0.39, 0.56], [0.03606, 1.59, 0.57], [0.04262, 0.38, 0.66], [0.04917, 1.7, 0.59], [0.05573, 0.28, 0.58], [0.06228, 0.99, 0.52], [0.06884, -0.19, 0.55], [0.0754, 0.35, 0.55], [0.08195, 0.96, 0.49], [0.08851, -0.13, 0.59], [0.09507, -0.05, 0.49], [0.10162, 1.38, 0.53], [0.10818, 0.08, 0.52], [0.11473, 0.56, 0.52], [0.12129, 0.53, 0.58], [0.12785, 0.65, 0.48], [0.1344, 0.32, 0.56], [0.14096, 0.61, 0.51], [0.14751, -0.07, 0.55], [0.15407, 0.84, 0.54]]
reproduce:
  command: "bash findings/code/tic-219329329-transit-candidate/proc_sector.sh 98 <dir with the sector-98 search results> && bash findings/code/tic-235046039-eclipsing-companion/run_s98.sh"
  files:
    - path: findings/code/tic-235046039-eclipsing-companion/results_235046039.json
      label: "Every measured number for this star: detection, all-sector check, transit fits (grid and two MCMC runs), per-transit depths and their null calibration, ephemeris, secondary and odd/even, out-of-transit scan, 2020 TESScut time shift, sky centroids, colour-magnitude position, TIC and Gaia FLAME parameters, Gaia DR3/DR4 rows, ground archives"
    - path: findings/code/tic-235046039-eclipsing-companion/novelty_235046039.json
      label: "Catalogue lookups for this star with the result of each positive control, including the hand-run Kostov+ 2025, SIMBAD, Gaia DR4 resolved-pair and Skydex checks"
    - path: findings/code/tic-235046039-eclipsing-companion/search_s98.json
      label: "Sector-98 search: counts at each stage, mirrored-flux control, blind TOI recovery, triage and pixel-vetting counts, TOI/CTOI match of every vetted hit, all-sector check of the 6 unlisted leads, centroid control on known TOIs"
    - path: findings/code/tic-235046039-eclipsing-companion/vetted_s98.csv
      label: "All 49 pixel-vetted sector-98 periodic hits with their verdicts"
    - path: findings/code/tic-235046039-eclipsing-companion/epochs_235046039.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/tic-235046039-eclipsing-companion/fold_235046039.csv
      label: "Folded light curve, 15-minute bins (the viewer data)"
    - path: findings/code/tic-235046039-eclipsing-companion/CRITERIA_transits.txt
      label: "Search rules, the pre-set host screens, every sector-98 change and the one declared override"
    - path: findings/code/tic-235046039-eclipsing-companion/run_s98.sh
      label: "Every post-processing command run for sector 98, in order"
    - path: findings/code/tic-235046039-eclipsing-companion/40_collect_p98.py
      label: "Merges the outputs into the JSON files"
    - path: findings/code/tic-235046039-eclipsing-companion/xmatch_p98.py
      label: "ExoFOP TOI/CTOI match (by TIC and 21 arcsec) of the vetted hits"
    - path: findings/code/tic-235046039-eclipsing-companion/scan_phase_p98.py
      label: "Where the strongest out-of-transit box lies, per sector (diagnostic added after seeing p = 0.005)"
    - path: findings/code/tic-235046039-eclipsing-companion/tesscut_shift_p98.py
      label: "TESScut depth against a time shift from the ephemeris (diagnostic added after seeing shallow 2020 depths)"
    - path: findings/code/tic-235046039-eclipsing-companion/38_fig_p98.py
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
  data_inputs: "TESS QLP light curves (HLSP, sectors 87 and 98) and TESScut FFI cutouts (sectors 4, 5, 6, 31, 32, 33, 87, 98) from MAST; TIC 8.2; Gaia DR3 and DR4 (ESA archive); ExoFOP-TESS TOI and CTOI tables; NASA Exoplanet Archive; ASAS-SN Sky Patrol V3; all public"
credit:
  observed_by: "NASA TESS; ESA Gaia"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP; Huang et al. 2020; Kunimoto et al. 2021) and TESS full-frame images served by MAST TESScut; TESS Input Catalog and SPOC-calibrated full-frame images (TESS Science Processing Operations Center); Gaia DR4 non-single-star resolved-pair solution for the companion (Gaia Collaboration); ASAS-SN Sky Patrol"
  found_by: "First listed, unvetted, by the Planodia search (A. Yavuz and the bitboinc volunteers; Zenodo, 2026-10-27); independently recovered, vetted and classified by Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 87 and 98 and TESScut cutouts as held at MAST on 2026-12-12; Gaia DR3 and DR4"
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
    - "Skydex repository findings including code/ tables (by TIC and the Gaia IDs of the star and its companion), and pull requests of any state (control TIC 349197137)"
    - "Ground archives at the TESS ephemeris: ASAS-SN Sky Patrol V3, SuperWASP DR1, KELT; control WASP-4 b recovered in ASAS-SN (S/N 18.6) and SuperWASP (S/N 36.6)"
  result: "Correction (2026-12-12): this check missed an earlier public listing: the Planodia volunteer-computing TESS search (A. Yavuz, bitboinc; automated, unvetted BLS candidate tables on Zenodo, 2026-10-27), sectors 4, 6, 32 and 33 (doi:10.5281/zenodo.23680623, 23680662, 23680710, 23680760): strongest peak P 1.5887 to 1.5891 d, depth 6.6 to 7.4 ppt, listed with status 'new'. None of the sources below covers Zenodo. Original result as first posted: No entry for TIC 235046039 in the TOI, CTOI, Exoplanet Archive, TCE, VSX, SIMBAD (nothing within 30 arcsec), VizieR, Kostov+ 2025, Villanova, Gaia eclipsing-binary, orbit or exoplanet, arXiv or Skydex lookups; every counted lookup's positive control passed. Gaia DR4 lists the star in nss_resolved_pair and nss_multiplicity with one companion, Gaia DR4 4797018774987344384 (G 17.4, 0.65 arcsec, about 260 au); that wide pair is known from Gaia DR4, the 1.59-day eclipses are not. Gaia DR4 flags the star POSSIBLE (no class). ASAS-SN g gives 2.5 +- 2.0 ppt at the TESS ephemeris; SuperWASP has no object within 20 arcsec and KELT no light curve. Not checked: Gaia DR4 epoch photometry (HTTP 500 in 2 attempts), ATLAS forced photometry, ZTF (Dec -48, south of ZTF coverage), 5 VizieR planet-candidate tables and 1 variability table whose self-tests failed. The Skydex checker's NED match is the star's own AllWISE entry (WISEA J052936.74-482608.8, 0.1 arcsec); its OpenAlex/arXiv literature query found no work naming the TIC or Gaia identifiers (after an HTTP 429 on a first run)."
reported_to: "not yet"
---
## Prior report

This signal was public before our page. The Planodia volunteer-computing TESS search (A. Yavuz, bitboinc; automated, unvetted BLS candidate tables on Zenodo, 2026-10-27), sectors 4, 6, 32 and 33 (doi:10.5281/zenodo.23680623, 23680662, 23680710, 23680760): strongest peak P 1.5887 to 1.5891 d, depth 6.6 to 7.4 ppt, listed with status 'new'. Those tables are automatic box-search detections with no vetting (their README notes that most strong signals are eclipsing binaries, blends or instrumental). Our period (1.588813 d) agrees. Our novelty check did not search Zenodo and missed it. The vetting, ephemeris, centroids and eclipsing-companion classification below are ours.

## Evidence

![Sky-frame centroids per sector, depth by sector and reduction, phase 0.5, odd and even transits](assets/tic-235046039-eclipsing-companion/tic-235046039-checks.png)

**Search and funnel.** Found in the sector-98 Transit Least Squares search of 238,669 dwarfs (TIC radius up to 1.5 Rsun, |b| > 20 deg) at P = 1.5885 d, SDE 26.9, S/N 20.7, 17 transits. In this sector the mirrored-flux control is weak: rule T passed 336 real against 463 mirrored detections (11 in both); the shared-ephemeris rule E removed 208 real and 375 mirrored ones, leaving 117 periodic hits against 88 mirrored. In the blind recovery, of the 158 not-false-positive TOIs with P = 0.6 to 8.9 d on searched stars, the period was found for 102 (95 at SDE >= 9) and 29 passed the full rule T. Catalogue triage queued 49 hits (68 dropped as catalogued, Kostov+ 2025 EBs or their neighbours, Gaia DR3 NSS, or a variable neighbour at the same period; no lookup errors) and pixel vetting (rules V1 to V7, unchanged) passed 7: four known TOIs (842, 2628, 4747, 4288, periods within 0.05 per cent of ExoFOP), TIC 349197137 (already a Skydex finding, recovered blind), TIC 231729075 (all-sector check: secondary 57 sigma at phase 0.34 and depths varying x3 by sector; not followed) and this star. Its all-sector grade is "not staged: RUWE 3.5", which bars planet wording only.

**All sectors.** QLP has only sectors 87 (December 2024) and 98 (November 2025) for this star: box depths 8.4 +- 0.5 and 7.3 +- 0.3 ppt; the means of the per-transit depths are 7.9 +- 0.4 and 7.0 +- 0.3 ppt (chi-square 3.4 for 1 dof, 2.7 after scaling by the null). All 34 transits are individually at 3 sigma or more; the per-transit chi-square (33.1 for 32 dof, 33 transits on the timing ephemeris) is below the same statistic at random off-transit phases in 79 per cent of cases. In the TESScut pixels of sectors 31 to 33 (October 2020 to January 2021, 10-minute cadence) the dip first measured only about 4.9 ppt; a time-shift scan (`tesscut_shift_p98.py`) shows the 2020 dips arrive 20 +- 2 minutes later than the two-sector ephemeris predicts, and at that time their depths are 7.7 to 7.9 ppt, the same as in 2024 and 2025. That offset refines the period to 1.588813 +- 0.000002 d (QLP alone: 1.5888265 +- 0.0000069 d, 1.9 sigma away). The 2018 sectors 4 to 6 (30-minute cadence) give too few usable in-transit points.

**On target, sector by sector** (`33_centroid_sky.py` on the refined ephemeris; offsets east and north in arcsec from the TIC position; the Gaia DR3 position is at 0.08, 0.15 and the DR4 companion at -0.01, -0.49).

| Sector | Transits | Centroid east, north (arcsec) | Depth 1x1 / 3x3 / 5x5 px (ppt) |
|---|---|---|---|
| 31 | 16 | 0.99 +- 0.66, 1.51 +- 1.05 | 8.06 / 7.38 / 7.57 |
| 32 | 15 | 1.19 +- 0.90, -1.12 +- 0.77 | 7.52 / 7.89 / 8.47 |
| 33 | 16 | -1.81 +- 0.79, -0.24 +- 0.55 | 8.07 / 7.75 / 7.45 |
| 87 | 17 | 0.74 +- 0.67, 0.99 +- 0.70 | 7.40 / 7.92 / 8.37 |
| 98 | 34 | 0.97 +- 0.60, 1.31 +- 0.48 | 7.31 / 7.42 / 7.10 |

Weighted mean (0.51 +- 0.31, 0.50 +- 0.29) arcsec, 0.55 arcsec from the Gaia position; chi-square 24.0 for 10 dof about the star. The same code on four known TOIs of sector 98 (TOI 842, 2628, 4747, 4288) and on TIC 349197137 gives 2.5, 4.1, 4.9, 3.3 and 5.3 arcsec from their stars, mostly to the north, so arcsecond-level offsets are normal here and this star is if anything better centred than the controls. The depth does not fall with a larger aperture. The nearest other Gaia DR3 source is G 20.3 at 27.6 arcsec (chi-square 8,669; it would need to dim by far more than 100 per cent). The Gaia DR4 companion 0.65 arcsec to the south gives chi-square 35.2 against 24.0 for the K star; given the few-arcsecond scatter of the controls, this does not separate the two.

**Host star and its Gaia DR4 companion.** Gaia DR3: G 13.58, BP-RP 1.10, parallax 2.397 +- 0.029 mas, RUWE 3.47, ipd_frac_multi_peak 49 (a second peak in half of the scans), non_single_star 0. M_G = 5.48, 0.59 mag above the median of Gaia DR3 stars within 50 pc at that colour (DR4: 0.61 mag). Gaia DR4 resolves the pair: nss_resolved_pair gives a DiverseJerk solution with the companion Gaia DR4 4797018774987344384 (G 17.39, no BP/RP, parallax 2.74 +- 0.11 mas against the pair's 2.51 +- 0.04 mas) at 649 mas, about 260 au, flags 0; nss_multiplicity lists one pair. The companion is not in DR3. At about 3.8 mag fainter in G it gives about 3 per cent of the light in G and probably a little more in the redder TESS band (its colour is not measured), which is enough for an eclipse of about 15 to 25 per cent in it to make the 7.7 ppt dip. An unresolved companion of that brightness does not explain the 0.6 mag excess on its own; the K star may be slightly evolved or have a further unresolved companion. Gaia DR4 gives RV 47.3 +- 1.1 km/s from 33 RVS transits (DR3: 45.2 +- 2.4 km/s, 15 transits), no goodness-of-fit value and rv_assumed_sb2 false; these combined-light velocities set no useful limit on the eclipser's mass.

**Shape, secondary, odd/even.** Limb-darkened fit (quadratic, emcee, 32 walkers x 4,000 steps, QLP sectors 87 and 98; `fit_p93.py`) with the TIC density prior (0.79 solar, +-0.15 dex because the TIC gives no radius or mass error): b = 1.17 (1.01 to 1.42), every sample grazing, fitted density 1.03 (0.91 to 1.17) solar. With the density left free: 99 per cent grazing at 1.10 (0.96 to 1.30) solar. The best non-grazing solution (b = 0.85, k = 0.10, about 1.0 Rjup) is worse than the best grazing one by 12.1 (prior) and 5.7 (free) in -2 ln L, and the grid fit (`28_fit.py`) allows no non-grazing chord; in a grazing geometry the eclipser's size is unconstrained (1.2 to 7.5 Rjup at 2 sigma). These fits treat the eclipser as dark and the K star as the eclipsed star; they do not describe the case where the eclipse is in the faint companion. Autocorrelation times 92 to 173 steps. Odd 7.44 +- 0.38, even 8.01 +- 0.40 ppt (1.0 sigma). Secondary at phase 0.5: -0.11 +- 0.20 ppt (3-sigma limit 0.61 ppt). The calibrated scan of all other phases (`34_secondary.py`) peaks at 3.22 sigma, which shifted copies of the light curve reach only 0.5 per cent of the time (p = 0.005): a box of 0.68 +- 0.21 ppt at phase 0.66 (`scan_phase_p98.py`: 0.95 +- 0.37 ppt in sector 87, 0.43 +- 0.23 ppt in sector 98). A real secondary eclipse at phase 0.66 would need an eccentric orbit, which is unusual at 1.6 days; it may be noise or something unrelated. Under screen (c) it puts the star on the eclipsing-companion track, where it already is.

**Gaia variability.** DR4 phot_variable_flag POSSIBLE (score 0.08), no best class; DR3 NOT_AVAILABLE. Screen (a) does not fire.

**Ground photometry (archival, 2026-12-12).**
- ASAS-SN Sky Patrol V3 (AV3_052936.74-482608.8, 0.2 arcsec; 10,895 g points 2017 to 2026 and 2,214 V points 2014 to 2018): 2.5 +- 2.0 ppt in g at the refined ephemeris (2.3 +- 2.0 with the QLP-only ephemeris), 2.4 sigma below the TESS depth; V 6.6 +- 4.4 ppt (consistent). A shallower dip in the bluer g band would fit an eclipse in a redder companion, but at this significance it is not evidence. Control: WASP-4 b recovered at 22 ppt (S/N 18.6).
- SuperWASP DR1: no object within 20 arcsec (control WASP-4 b at S/N 36.6). KELT: no light curve.
- Not checked: Gaia DR4 epoch photometry (two download attempts, HTTP 500), ATLAS forced photometry.

**Rule overrides.** One, declared conservatively. The pre-set triage drops stars with a Gaia non-single-star entry and used Gaia DR3, where this star has none. Gaia DR4 lists it in nss_resolved_pair and nss_multiplicity; had the triage used DR4 it would have been dropped before vetting. That DR4 entry is a wide pair (about 260 au), not an orbit at the 1.59-day period, so the eclipses show a component that Gaia does not; staging it anyway is counted as one override. The screens (b, twice; c) and the grazing fits put it on the eclipsing-companion track, which is not an override. Every sector-98 change is listed in `CRITERIA_transits.txt`, including the post hoc diagnostics (out-of-transit scan, 2020 time shift and the centroid and archive re-runs on the refined period).

**Sector-98 pre-registration.** Sector 98 is named in two dated notes in `CRITERIA_transits.txt` (2026-12-10, the second at 03:25 EST). The project log records the sector-98 search as already running at 03:20 EST that day, so the second note may postdate the start of the search by a few minutes; it predates any selection, since rules T, S and E were first applied to sector 98 on 2026-12-12.

## Numbers

- Period 1.588813 +- 0.000002 d (QLP sectors 87 and 98 with the 2020 TESScut time offset); QLP alone 1.5888265 +- 0.0000069 d. Mid-transit BTJD 3846.2656 +- 0.0007 (reference), last observed BTJD 4016.2700 +- 0.0010.
- Box depth 7.73 +- 0.28 ppt (folded QLP); trapezoid depth 9.7 ppt, flat fraction 0.2; mean per-transit depth 7.33 ppt (33 transits on the timing ephemeris); duration 1.25 h (1.22 to 1.30 h; MCMC, TIC prior).
- Star: TIC 235046039, Gaia DR3 4797018774988969472, RA 82.403063, Dec -48.435819 (TIC, J2000), Tmag 13.00, G 13.58, BP - RP 1.10, parallax 2.397 +- 0.029 mas (DR3), 2.381 +- 0.009 mas (DR4 main table), 2.509 +- 0.041 mas (DR4 resolved-pair solution); TIC 8.2 Teff 5054 K, 1.02 Rsun, 0.84 Msun, density 0.79 solar.
- Gaia DR4 companion: 4797018774987344384, G 17.39, 0.65 arcsec at position angle about 190 deg, 259 au.

## Derived, with assumptions

If the eclipser orbits the K star (TIC: 1.02 Rsun, 0.84 Msun): orbital distance 0.025 AU (about 5.8 stellar radii from the fitted density). The fits allow only a grazing chord, so the eclipser's size is only bounded below (about 1.2 Rjup at 2 sigma), and anything from a brown dwarf to a low-mass star fits; the system would then be at least a triple (K star, short-period eclipser, the 260-au companion). If instead the eclipse is in the 0.65-arcsec companion (G 17.4, at the pair's distance an early-to-mid M dwarf by its absolute magnitude of about 9.4 in G), that companion is itself a 1.59-day eclipsing binary with eclipses of roughly 15 to 25 per cent; the system is again a hierarchical triple. Neither case is a planet.

## False positives not excluded

An eclipse in the Gaia DR4 companion 0.65 arcsec away (a bound M-dwarf eclipsing binary; the TESS centroids cannot separate it); a further unresolved star closer than about 0.5 arcsec, suggested by the 0.6 mag excess above the main sequence; a stellar eclipsing binary at twice the period with equal eclipses (odd and even agree to 1.0 sigma). A chance background eclipsing binary within an arcsecond is not excluded either, although no other Gaia source is within 27 arcsec.

## Confidence

That the periodic dip exists: high (2 QLP sectors and 3 more TESScut sectors, 2020 to 2025, at a constant depth). That it comes from the K star or its 0.65-arcsec companion rather than another star: high (5 sectors centred within about 0.6 arcsec; nothing else in Gaia within 27 arcsec). Which of the two stars is eclipsed, and what the eclipser is: not established. These are judgments.

## What would settle it

High-resolution imaging resolves the 0.65-arcsec pair; then transit photometry with sub-arcsecond seeing or adaptive optics says which star dims. Multi-colour photometry: an eclipse in the M-dwarf companion would be much deeper in red than in blue light. Radial velocities of the K star at quadrature (semi-amplitude about 19 km/s for 0.1 Msun, about 2 km/s for 10 Mjup). The DR4 epoch photometry, once downloadable, folded on the period. Next transits: BTJD 4016.2700 + n x 1.588813.

## Code

`findings/code/tic-235046039-eclipsing-companion/`: the post-processing commands in order (`run_s98.sh`), the sector-98 scripts that were added (`40_collect_p98.py`, `xmatch_p98.py`, `scan_phase_p98.py`, `tesscut_shift_p98.py`) or changed (`38_fig_p98.py`, label only), the merged result tables, the vetting verdicts and the rules. The search pipeline (`proc_sector.sh`, steps 05 to 30) is the one published in `findings/code/tic-219329329-transit-candidate/`; the centroid, secondary, timing, colour-magnitude, archive and MCMC fit scripts are the ones published in `findings/code/tic-349197137-eclipsing-companion/`, and the per-transit null and lookup scripts the ones in `findings/code/tic-121288508-eclipsing-companion/`, all unchanged (MD5-checked against Skydex main on 2026-12-12).

## Log

- 2026-12-12: staged. Not submitted anywhere; nothing sent to any party. Made with AI assistance (Claude Code), directed by Tim Lantin.
- 2026-12-12: corrected after a novelty audit: the Planodia volunteer TESS search (A. Yavuz, Zenodo, 2026-10-27) listed this signal first, unvetted, at the same period; the page is now a recovery, with discoverer, date, credit and known-object check updated.
