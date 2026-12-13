---
id: tic-379195818-eclipsing-companion
name: TIC 379195818 (eclipsing companion candidate)
batch_count: null
short_description: "Independent recovery of a 0.5 per cent, 3.594-day eclipse on an overluminous F star first listed by eumemic"
claim: "Independent recovery and characterisation of an eclipsing signal first listed by eumemic (github.com/eumemic/exoplanets, results_public/candidates_allsky.csv, commit 20d5a2a, 2026-10-09T00:22:39Z: P 3.593524 d, 5.0 ppt, tier 'likely EB'). TIC 379195818 (Tmag 13.2, Teff about 6,100 K, 960 pc) shows a 5.1 ppt, 2.4 h dip every 3.593515 d in TESS QLP sectors 66, 93, 94, 103 and 104 (33 transits measured, 2023 to 2026) and in TESScut pixels of sector 13 (2019). The dip is centred on the star in difference images of the sectors with usable pixels, and Gaia DR4 G-band epochs taken during predicted transits are low by 1.10 +- 0.28 times the TESS depth, which places the dip on this Gaia source. Odd and even depths agree, there is no secondary eclipse, and the per-transit depths are consistent. The star is absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD and Gaia DR4 eclipsing-binary, orbit and exoplanet lists checked on 2026-12-11; that check missed eumemic's earlier GitHub listing. The host sits 0.85 mag above the main sequence at its colour, so under the pre-set screen this is framed as an eclipsing companion candidate, not a planet candidate: a limb-darkened fit allows a non-grazing 1.1 to 1.2 Rjup body, but grazing fits by larger bodies fit equally well, and the Gaia velocity scatter only limits the companion to below about 100 Mjup."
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
  figure: findings/assets/tic-379195818-eclipsing-companion/tic-379195818.png
  figure_caption: "Left: QLP sectors 66, 93, 94, 103 and 104 folded on the period. Second panel: the dip, 15-minute median bins. Right: difference images (out of transit minus in transit) of sectors 103, 104 and 66, 11x11 TESS pixels (21 arcsec each); x marks the Gaussian centroid of the dip. A second figure (centroids, depth by sector, phase 0.5, odd/even) is in the Evidence section."
coords:
  ra_deg: 282.869173
  dec_deg: -57.245987
  epoch_mjd: 57388.0
identifiers:
  - "TIC 379195818"
  - "Gaia DR3 6637000184985022592"
summary_rows:
  - label: period
    value: "3.593515 d"
    dim: "+- 0.000012 d; weighted line through 5 per-sector mid-times, 2023 to 2026 (chi-square 2.2 for 3 dof)"
  - label: mid-transit
    value: "BTJD 4190.6314"
    dim: "+- 0.0011 d; last observed epoch (BJD - 2457000). Reference BTJD 4007.3622 +- 0.0009"
  - label: depth
    value: "5.1 ppt"
    dim: "+- 0.26 ppt; box depth on the joined QLP light curve, undiluted; trapezoid depth 6.6 ppt"
  - label: duration
    value: "2.4 h"
    dim: "trapezoid, first to last contact; 0.67 of a central transit for the TIC radius"
  - label: transits measured
    value: "33 in 5 QLP sectors (22 at 3 sigma or more), plus 5 in sector-13 pixels"
    dim: "chi-square of the 33 individual depths about their mean 31.1 for 32 dof; five sector depths 4.74 to 5.88 ppt (max/min 1.24, chi-square 5.0 for 4 dof)"
  - label: host
    value: "F-type: Tmag 13.23, TIC Teff 6202 K, 1.45 Rsun; Gaia DR4 G 13.64, parallax 1.043 +- 0.010 mas (960 pc)"
    dim: "Gaia DR3 GSP-Phot Teff 6096 K, log g 3.99, [M/H] -0.56, A_G 0.17"
  - label: host in the colour-magnitude diagram
    value: "0.85 mag above the 50-pc median at its colour (DR4; 0.80 with DR3)"
    dim: "above the 0.5 mag screen, so eclipsing-companion framing. Slightly evolved star or unresolved binary; 4 of 10 known TOIs of sector 103 also exceed this screen"
  - label: impact parameter
    value: "b = 0.915 to 1.185 (68 per cent), median 1.0"
    dim: "profile-likelihood posterior on the fit grid; probability of a non-grazing geometry 0.14; central transits (b < 0.7) excluded"
  - label: size if on target and undiluted
    value: "1.12 to 1.19 Rjup if not grazing (b = 0.85 to 0.9)"
    dim: "grazing fits up to 5.5 Rjup are within delta chi-square 2.7 of the best fit (b = 0.95, 1.43 Rjup); the light curve does not set the size"
  - label: secondary eclipse
    value: "none: 0.12 +- 0.22 ppt at phase 0.5"
    dim: "3-sigma limit 0.78 ppt; calibrated scan of phases 0.15 to 0.85: p = 0.88"
  - label: odd/even
    value: "4.88 +- 0.39 ppt odd, 5.31 +- 0.35 ppt even"
    dim: "0.8 sigma apart"
  - label: Gaia DR4 epochs in transit
    value: "4 G visits within the predicted transits: depth scale 1.10 +- 0.28 of the TESS model"
    dim: "0.6 per cent of 400 random ephemeris shifts give as large a G signal; BP 1.11 +- 0.81, RP 1.60 +- 0.71"
  - label: difference image
    value: "on target: weighted mean centroid 1.6 +- 0.6 arcsec from the star (7 sectors)"
    dim: "known TOIs of sector 103 measured the same way sit 0.4 to 3.0 arcsec off; every other Gaia source (all G >= 18.6) excluded"
  - label: companion mass
    value: "below about 100 Mjup if all Gaia velocity scatter were orbital"
    dim: "Gaia DR4: 51 RV transits, error of the median 1.46 km/s; rough bound from summary statistics; a low-mass star is not excluded"
  - label: Gaia
    value: "RUWE 0.96 (DR4 and DR3), ipd_frac_multi_peak 0; DR4 phot_variable_flag NON_VARIABLE; no DR4 NSS, EB or exoplanet row"
  - label: status
    value: "eclipsing companion candidate (overluminous host); planet not excluded"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 3.593504 d, fit value), within 6 h of mid-transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 379195818 - QLP sectors 66, 93, 94, 103, 104, 15-minute bins (mean, standard error)"
        points: [[-0.06812, -0.13, 0.79], [-0.06522, 0.46, 0.75], [-0.06232, -0.56, 0.77], [-0.05942, 0.04, 0.82], [-0.05653, 0.37, 0.74], [-0.05363, -0.85, 0.7], [-0.05073, 0.8, 0.75], [-0.04783, 0.66, 0.75], [-0.04493, 1.24, 0.7], [-0.04203, 0.53, 0.8], [-0.03913, 2.04, 0.71], [-0.03623, 0.16, 0.77], [-0.03334, -0.74, 0.69], [-0.03044, -0.45, 0.76], [-0.02754, 1.56, 0.75], [-0.02464, -0.38, 0.87], [-0.02174, 0.58, 0.89], [-0.01884, 1.05, 0.87], [-0.01594, 1.34, 0.74], [-0.01304, -0.79, 0.85], [-0.01015, -2.03, 0.84], [-0.00725, -3.97, 0.72], [-0.00435, -5.51, 0.8], [-0.00145, -6.61, 0.72], [0.00145, -5.85, 0.77], [0.00435, -4.33, 0.78], [0.00725, -3.61, 0.74], [0.01015, -2.08, 0.73], [0.01304, 0.48, 0.77], [0.01594, 2.01, 0.76], [0.01884, 0.66, 0.8], [0.02174, 1.02, 0.76], [0.02464, 0.02, 0.75], [0.02754, 0.69, 0.76], [0.03044, 1.34, 0.7], [0.03334, 0.71, 0.89], [0.03623, 1.27, 0.72], [0.03913, 0.43, 0.75], [0.04203, -0.43, 0.79], [0.04493, 1.09, 0.8], [0.04783, 0.64, 0.64], [0.05073, 1.09, 0.71], [0.05363, 0.32, 0.71], [0.05653, 0.31, 0.75], [0.05942, -0.23, 0.74], [0.06232, 0.07, 0.76], [0.06522, 1.17, 0.67], [0.06812, 1.29, 0.87]]
reproduce:
  command: "bash findings/code/tic-219329329-transit-candidate/proc_sector.sh 103 <dir with the sector-103 search results> && python3 findings/code/tic-219329329-transit-candidate/06_vet.py pending_lookup.csv 1 && python3 findings/code/tic-219329329-transit-candidate/25_deep.py deep_in2.csv deep && python3 findings/code/tic-219329329-transit-candidate/28_fit.py 379195818 deep 1.44551 1.15 6202 && python3 findings/code/tic-219329329-transit-candidate/30_candidate.py 379195818 282.869174 -57.245967 deep 103,104,66,13,67,93,94 cand && python3 findings/code/tic-379195818-eclipsing-companion/33_centroid_sky.py 379195818 282.869174 -57.245967 3.5935042792832186 3098.2064212331265 0.10 103,13,66,67,93,94,104 cand/centroid_379195818.json && python3 findings/code/tic-379195818-eclipsing-companion/34_secondary.py 379195818 0.10 cand/secondary_379195818.json && python3 findings/code/tic-379195818-eclipsing-companion/35_timing.py 379195818 cand/timing_379195818.json && python3 findings/code/tic-379195818-eclipsing-companion/45_ephem.py 379195818 && python3 findings/code/tic-379195818-eclipsing-companion/41_bpost.py 379195818 cand/bpost_379195818.json && python3 findings/code/tic-379195818-eclipsing-companion/37_gaia_epochs.py 379195818 6637000184985022592 cand/gaia_epochs_379195818.json && python3 findings/code/tic-379195818-eclipsing-companion/42_archives.py 379195818 282.869174 -57.245967 3.5935151877399703 4007.3621664842026 1.17e-05 0.00095 0.10 0.0066 cand/archives_379195818.json && python3 findings/code/tic-379195818-eclipsing-companion/43_viz_bracketed.py 21 cand/viz21.json 379195818:282.869174:-57.245967"
  files:
    - path: findings/code/tic-379195818-eclipsing-companion/results_379195818.json
      label: "Every measured number for this star: detection, all-sector check, transit fit grid and b posterior, per-transit depths, ephemeris, secondary and odd/even, sky centroids, colour-magnitude position, Gaia DR3/DR4 rows, Gaia epoch photometry, ground archives"
    - path: findings/code/tic-379195818-eclipsing-companion/novelty_379195818.json
      label: "Catalogue lookups for this star with the result of each positive control, including the bracketed VizieR checks"
    - path: findings/code/tic-379195818-eclipsing-companion/epochs_379195818.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/tic-379195818-eclipsing-companion/fold_379195818.csv
      label: "Folded light curve, 15-minute bins (the viewer data)"
    - path: findings/code/tic-379195818-eclipsing-companion/search_s103.json
      label: "Sector-103 search: counts at each stage, mirrored-flux control, blind TOI recovery, centroid control on known TOIs, the held star TIC 344585824"
    - path: findings/code/tic-379195818-eclipsing-companion/vetted_s103.csv
      label: "All 78 pixel-vetted sector-103 hits with their verdicts"
    - path: findings/code/tic-379195818-eclipsing-companion/deep_s103.csv
      label: "All-sector check of the 10 unlisted stars taken forward"
    - path: findings/code/tic-379195818-eclipsing-companion/CRITERIA_transits.txt
      label: "Search rules (fixed before the search), the sector-101 changes, and every change made in sector-103 post-processing, with post hoc steps marked"
    - path: findings/code/tic-379195818-eclipsing-companion/32_extra.py
      label: "Rough Gaia radial-velocity bound (its period part is superseded by 35_timing.py and 45_ephem.py)"
    - path: findings/code/tic-379195818-eclipsing-companion/33_centroid_sky.py
      label: "Sky-frame centroid per sector with bootstrap errors; depth against aperture"
    - path: findings/code/tic-379195818-eclipsing-companion/34_secondary.py
      label: "Secondary eclipse at phase 0.5, calibrated phase scan, odd/even"
    - path: findings/code/tic-379195818-eclipsing-companion/35_timing.py
      label: "Per-sector mid-times"
    - path: findings/code/tic-379195818-eclipsing-companion/36_hr.py
      label: "Position against the 50-pc main sequence (Gaia DR3 and DR4)"
    - path: findings/code/tic-379195818-eclipsing-companion/37_gaia_epochs.py
      label: "Gaia DR4 epoch photometry folded on the ephemeris"
    - path: findings/code/tic-379195818-eclipsing-companion/38_fig.py
      label: "Second figure"
    - path: findings/code/tic-379195818-eclipsing-companion/39_dr4_cone.py
      label: "Gaia DR4 eclipsing-binary, orbit and exoplanet tables within 21 arcsec, with controls"
    - path: findings/code/tic-379195818-eclipsing-companion/40_collect.py
      label: "Merges the outputs into the result files"
    - path: findings/code/tic-379195818-eclipsing-companion/41_bpost.py
      label: "Impact-parameter posterior from the fit grid"
    - path: findings/code/tic-379195818-eclipsing-companion/42_archives.py
      label: "ASAS-SN Sky Patrol V3, SuperWASP and KELT at the TESS ephemeris, with a WASP-4 b positive control"
    - path: findings/code/tic-379195818-eclipsing-companion/43_viz_bracketed.py
      label: "VizieR cone searches with a positive control immediately before and after each cone"
    - path: findings/code/tic-379195818-eclipsing-companion/45_ephem.py
      label: "Ephemeris from the per-sector mid-times"
    - path: findings/code/tic-219329329-transit-candidate/proc_sector.sh
      label: "Search post-processing pipeline (published with the earlier batch; byte-identical scripts in that folder)"
  repo: null
  data_inputs: "TESS QLP light curves (HLSP, sectors 66, 93, 94, 103, 104) and TESScut FFI cutouts (sectors 13, 66, 67, 93, 94, 103, 104) from MAST; TIC 8.2; Gaia DR3 and DR4 incl. DR4 epoch photometry (ESA archive); ASAS-SN Sky Patrol V3; SuperWASP DR1 (CERIT-SC archive); KELT inventory (NASA Exoplanet Archive); ExoFOP-TESS TOI and CTOI tables; NASA Exoplanet Archive; all public"
credit:
  observed_by: "NASA TESS; ESA Gaia; ASAS-SN"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP) and TESS full-frame images served by MAST TESScut; SPOC calibrated the full-frame images; ASAS-SN Sky Patrol V3 light curves (Shappee et al. 2014; Kochanek et al. 2017)"
  found_by: "First listed by eumemic (@eumemic; github.com/eumemic/exoplanets, 2026-10-09); independently recovered and characterised by Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 66, 93, 94, 103, 104 and TESScut cutouts as held at MAST on 2026-12-11; Gaia DR3 and DR4"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-11"
  sources:
    - "ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), fresh downloads, by TIC and within 60 arcsec (controls: pi Men by position; first CTOI row by its own position); read only"
    - "NASA Exoplanet Archive ps and toi tables, by TIC and within 60 arcsec (control pi Men; negative control TIC 123)"
    - "MAST TESS TCE list for the TIC (control pi Men; negative control TIC 123)"
    - "AAVSO VSX live API, 10 and 63 arcsec (control FU Pup)"
    - "SIMBAD, CfA mirror (simbad.cfa.harvard.edu), 10 and 30 arcsec, all object types and linked papers (controls pi Men, FU Pup, an empty field); the Strasbourg server failed its control and was not counted"
    - "VizieR, Harvard mirror (Strasbourg down), 28 tables at 21 arcsec, every cone bracketed by a positive control on the same table immediately before and after it (43_viz_bracketed.py): VSX, GCVS, ASAS-SN variables, ASAS-3, ATLAS variables, ZTF and WISE periodic variables, Prsa+ 2022 TESS EBs, Kostov+ 2025 TESS EB candidates, Gaia DR3 variability (classifier, EB, summary, rotation), OGLE, IJspeert+ 2021 and others, plus 7 planet-candidate tables; list in novelty_379195818.json. The first-pass VizieR triage of the pipeline was not used for this star (its lookups failed on the night, and the pipeline's own VizieR reader can count an empty reply as no match)"
    - "Villanova TESS eclipsing-binary catalogue page for the TIC (control TIC 185259483)"
    - "Gaia DR3 vari_eclipsing_binary and classifier via the DR4 dr3_neighbourhood; Gaia DR4 main-table flags and every DR4 vari_, nss_, two-body and exoplanet table for the source; DR4 vari_eclipsing_binary, nss_two_body_orbit, gaia_exoplanet_candidates, vari_planetary_transit and nss_multiplicity within 21 arcsec (each cone self-tested on a row of its table)"
    - "ASAS-SN Sky Patrol V3, SuperWASP DR1 and the KELT inventory at the TESS ephemeris (control WASP-4 b recovered in ASAS-SN g, V and SuperWASP; KELT control row returned)"
    - "arXiv full-text search for the TIC and Gaia identifiers (control TIC 470710327)"
    - "Skydex repository findings and follow-ups, staged batches, and pull requests open and closed, by TIC and Gaia ID (control TIC 69912980)"
  result: "Correction (2026-12-12): this check missed an earlier public listing: eumemic (github.com/eumemic/exoplanets, results_public/candidates_allsky.csv, commit 20d5a2a, 2026-10-09T00:22:39Z: P 3.593524 d, depth 5.0 ppt, Rp 25.8 R_earth, b 1.04, tier 'likely EB'). None of the sources below covers GitHub repositories. Original result as first posted: No entry for TIC 379195818 or any source within the search radius in the TOI, CTOI, Exoplanet Archive, TCE, VSX (live API and VizieR), Villanova, arXiv, Gaia DR4 table cones or 27 of 28 bracketed VizieR tables; every counted lookup's positive control passed. Not checked: VizieR J/MNRAS/503/200 (its own-row self-test failed), SIMBAD Strasbourg (down). Every Gaia DR4 vari_, nss_, two-body and exoplanet table was queried for the source itself with no row and no error. SIMBAD (CfA) has nothing within 10 arcsec; within 30 arcsec only WISE J185126.33-571459.3, a Gaia DR3 galaxy candidate 23.1 arcsec away (G 20.4, excluded as the source by the centroids). Within 150 arcsec VSX lists one RS CVn variable (Gaia DR3 6636999772668232064, G 16, about 100 arcsec, no period) and no catalogued variable at this period. On Skydex the star appears only as a sector-94 row 'V3_halves' in vetted_s94.csv of tic-219329329-transit-candidate (and the same table in tic-355579149-transit-candidate). Gaia DR3 phot_variable_flag NOT_AVAILABLE, non_single_star 0; Gaia DR4 phot_variable_flag NON_VARIABLE, no row in vari_eclipsing_binary, nss_two_body_orbit, gaia_exoplanet_candidates, vari_planetary_transit or nss_multiplicity within 21 arcsec."
reported_to: "not yet"
---
## Prior report

This signal was not new when we posted it. eumemic listed it first (github.com/eumemic/exoplanets, results_public/candidates_allsky.csv, commit 20d5a2a, 2026-10-09T00:22:39Z: P 3.593524 d, depth 5.0 ppt, Rp 25.8 R_earth, b 1.04, tier 'likely EB'). Our novelty check did not search GitHub and missed it. Our period (3.593515 +- 0.000012 d) and depth (5.1 ppt) agree with eumemic's, and eumemic's grazing fit (b 1.04) and 'likely EB' label agree with our own reading that grazing fits by a larger body fit as well as a non-grazing one. Everything below is our independent recovery and characterisation.

## Evidence

![Sky-frame centroids per sector, depth by sector and reduction, phase 0.5, odd and even transits](assets/tic-379195818-eclipsing-companion/tic-379195818-checks.png)

**Search.** Transit Least Squares on TESS QLP light curves of sector 103: 1,722,931 light curves listed, 156,726 dwarfs selected (TIC radius up to 1.5 Rsun, galactic latitude |b| > 20 deg), 156,653 searched, with the rules written down before any search output existed (`CRITERIA_transits.txt`, rule T: SDE >= 9, S/N >= 8, depth 0.05 to 1 per cent, at least 3 transits, odd/even within 3 sigma, no dip at phase 0.5, duration consistent with the star's density, shallowest transit >= 0.3 of the mean). TIC 379195818 was found at P = 3.5938 d, SDE 12.8, S/N 11.8, 6 transits.

**What the search statistic does and does not show.** Mirror-image flux (every real dip becomes a bump), same rules: 281 real against 263 mirrored detections. After rule E (hits sharing one ephemeris across unrelated stars, an instrumental signature; added after seeing sector-94 output, declared post hoc in the earlier batch) 94 real against 41 mirrored. Blind recovery: of 100 TOIs (not false positives, P = 0.6 to 8.9 d) on searched stars, the period of 75 was found (64 at SDE >= 9) and 29 passed the full rule T. The case for this star rests on the pixel, multi-sector and Gaia evidence below.

**Funnel and an earlier sighting.** 94 periodic hits; 51 queued for pixel vetting after catalogue triage, 16 dropped as catalogued, NSS or next to a catalogued variable, and 27 whose VizieR lookups failed (the Harvard mirror returned empty or error replies through the night). Those 27 were pixel-vetted before their catalogue check (an order change, declared in `CRITERIA_transits.txt`); TIC 379195818 is one of them, and its catalogue checks were then run on their own with a control around every cone. 78 stars vetted in all (difference-image centroid, split-half centroid, Gaia neighbours able to make the dip, an independent 3x3-pixel aperture light curve, a second sector); 17 passed every rule: 11 TOIs, 1 star already on Skydex (TIC 219329329) and 5 unlisted stars, of which this is the only one that survived the all-sector check (`deep_s103.csv`). This star passed every pre-set pixel rule and the pre-set all-sector grade (`25_deep.py`: "planet-candidate grade"). It was also a hit of the earlier sector-94 search (P = 3.5911 d), where it failed the split-half centroid rule (halves 48.8 arcsec apart) and was not followed; that row is published in `findings/code/tic-219329329-transit-candidate/vetted_s94.csv`. Every vetted star and its verdict is in `vetted_s103.csv`.

**All sectors.** Every QLP sector with the star that the reader handles (66, 93, 94, 103, 104) was joined: 33 transits measured, 22 at 3 sigma or more; chi-square of the individual depths 31.1 for 32 dof. Per-sector depths (ppt): 66: 4.98 +- 0.67, 93: 4.74 +- 0.69, 94: 5.88 +- 0.43, 103: 4.80 +- 0.41, 104: 5.73 +- 0.47 (chi-square 5.0 for 4 dof). QLP sector 13 uses an older format; its TESScut pixels (30-minute cadence, 2019) show a 4.7 ppt dip in the central pixel over 5 transits. QLP has no sector-67 light curve for the star, and the sector-67 TESScut difference image is dominated by an artefact (not used).

**On target.** For each sector, one difference image per transit (TESScut 11x11 pixels), their mean, a 2-D Gaussian centroid converted to RA/Dec with the cutout WCS, and errors from 300 bootstrap resamplings (`33_centroid_sky.py`).

| Sector | Transits | Centroid east, north (arcsec) | Target pixel / null | Depth 1x1 / 3x3 / 5x5 px (ppt) |
|---|---|---|---|---|
| 13 | 5 | -2.6 +- 2.5, -3.3 +- 1.2 | not measured | 4.7 / 2.5 / 1.2 |
| 66 | 8 | -0.8 +- 2.1, 0.7 +- 1.1 | 5.3 | 6.5 / 5.2 / 3.2 |
| 67 | 8 | 12.9 +- 20.7, -20.2 +- 25.5 | 0.3 | artefact |
| 93 | 7 | -11.2 +- 5.6, -4.1 +- 1.2 | 4.3 | 11.1 / 10.8 / 10.3 |
| 94 | 6 | 3.2 +- 4.4, 0.6 +- 5.1 | 5.6 | 4.3 / 5.4 / 3.2 |
| 103 | 6 | -1.3 +- 0.9, 0.3 +- 1.7 | 8.3 | 6.5 / 5.6 / 4.3 |
| 104 | 7 | 0.5 +- 1.0, 0.2 +- 1.4 | 2.1 | 5.2 / 4.1 / 2.7 |

Offsets are from the TIC position. Weighted mean (-0.7 +- 0.6, -1.4 +- 0.6), 1.6 +- 0.6 arcsec from the star (chi-square 28.5 for 14 dof about the star). The same code on 7 known TOIs pixel-clean in sector 103 gives offsets of 0.4 to 3.0 arcsec (formally 0.6 to 6.1 sigma). Every other Gaia DR3 source within 42 arcsec is excluded (chi-square 531 or more for 14 dof); all are G >= 18.6, 5 mag or more fainter than the star, and would need eclipses of 50 per cent or deeper. In all 6 usable sectors the depth is smaller in the 5x5-pixel aperture than in the central pixel, as expected for a dip on the central star. Sector 93 is the weak point: its centroid is 11 arcsec east at 2 sigma and its pixel depth is twice the QLP depth of that sector. Gaia sees a single source (RUWE 0.96, ipd_frac_multi_peak 0, no NSS solution).

**Gaia DR4 epoch photometry.** 82 G-band field-of-view transits (DR4 span, 2014 to 2020) folded on the TESS ephemeris (uncertainty at those epochs about 15 min). Four visits fall inside predicted transits; a single scale fitted to the TESS trapezoid gives 1.10 +- 0.28 of the TESS depth in G (0.6 per cent of 400 random ephemeris shifts give as much), 1.11 +- 0.81 in BP and 1.60 +- 0.71 in RP. The two most informative visits, 0.7 h before mid-transit in 2014 and 2017, are 3.8 and 3.5 ppt low where the model predicts 2.8 and 2.7 ppt (G scatter 1.2 ppt). Gaia resolves the field at a fraction of an arcsec, so this places the dip on this source, at about 4 sigma.

**Ground archives at the TESS period (2026-12-11).** No earlier detection.
- ASAS-SN Sky Patrol V3 (star AV3 at 0.07 arcsec; g 4,955 points, V 849 points, 2014 to 2026): box at the TESS ephemeris 0.6 +- 2.1 ppt in g and -0.7 +- 4.5 ppt in V; the strongest box within 0.2 per cent of P is not significant (scan p = 0.18 and 0.20). The g value is 2.1 sigma below the TESS box depth; the ASAS-SN aperture (about 16 arcsec) adds only faint neighbours. Same code on WASP-4 b: recovered at S/N 18.6 (g) and 14.8 (V).
- SuperWASP DR1 (CERIT-SC archive): no object within 20 arcsec (control WASP-4 b recovered at S/N 36.6).
- KELT (NASA Exoplanet Archive inventory): no light curve within 30 arcsec (control row returned).
- ATLAS: only the ATLAS variable-star catalogue was checked (in the VizieR list); ATLAS forced photometry needs an account and was not checked.

**Limb-darkened fit.** Own numerical model (quadratic law, u = 0.31, 0.22, integrated over the exposure), 7,993 points near transit from 5 QLP sectors, circular orbit. For each impact parameter on a grid, radius ratio, stellar density (Gaussian prior on log density from the TIC radius and 1.15 Msun assumed, 0.2 dex) and mid-time were optimised. Best: b = 0.95 (grazing), k = 0.102, 1.43 Rjup, density 0.24 solar (TIC 0.38), reduced chi-square 1.05. Non-grazing solutions at b = 0.85 to 0.9 give 1.12 to 1.19 Rjup (delta chi-square 5.9 and 0.3); grazing ones up to 5.5 Rjup are within delta chi-square 2.7; central transits (b < 0.7) are excluded (delta chi-square > 17). Read as a posterior on the grid (profile likelihood, uniform prior on b; `41_bpost.py`): b = 0.995 median, 0.915 to 1.185 at 68 per cent, probability of a non-grazing geometry 0.14. Grazing solutions fit as well as non-grazing ones.

**Secondary eclipse and odd/even.** At phase 0.5: 0.12 +- 0.22 ppt (3-sigma limit 0.78 ppt). The deepest box anywhere between phase 0.15 and 0.85 is 2.0 sigma, below the median of the same scan on 200 time-shifted copies (p = 0.88). Odd transits 4.88 +- 0.39 ppt, even 5.31 +- 0.35 ppt, 0.8 sigma apart.

**Host.** Gaia DR4: G = 13.64, BP - RP = 0.79, parallax 1.043 +- 0.010 mas (960 pc), M_G = 3.74, 0.85 mag brighter than the median of Gaia DR3 stars within 50 pc at the same colour (no extinction correction; GSP-Phot A_G = 0.17 would make it bluer and the offset larger, not smaller). GSP-Phot gives log g 3.99 and [M/H] = -0.56: a metal-poor star of this colour should sit below the median, so the star is probably slightly evolved, or an unresolved binary. Under the pre-set screen (b) this sends it to the eclipsing-companion track. RUWE 0.96 (DR4 and DR3); DR4 phot_variable_flag NON_VARIABLE (score 0.0009); no row in any DR4 variability, NSS or exoplanet table. TIC 8.2: Teff 6202 K, 1.45 Rsun, no mass.

**Radial velocity, rough.** Gaia DR4 radial velocity 25.36 +- 1.46 km/s from 51 transits. With the DR3 relation between that error and the epoch scatter, the epoch scatter is about 8.3 km/s, the expected per-epoch precision at this magnitude and temperature. If all of it were orbital, K <= 11.8 km/s, a companion below about 97 Mjup (sin i = 1, circular, 1.15 Msun). A 0.1 Msun star would give K = 12.7 km/s, so a low-mass star is only marginally disfavoured. Summary statistics, not epoch velocities.

## Numbers

- Period 3.593515 +- 0.000012 d; mid-transit BTJD 4007.3622 +- 0.0009 (BJD - 2457000; epoch 253 from the fit reference), last observed BTJD 4190.6314 +- 0.0011.
- Box depth 5.1 +- 0.26 ppt (QLP, joined); trapezoid depth 6.6 ppt, flat fraction 0.2; duration 2.4 h.
- Star: TIC 379195818, Gaia DR3/DR4 6637000184985022592, RA 282.869173, Dec -57.245987 (ICRS, epoch 2016.0), Tmag 13.23, G 13.64, parallax 1.043 mas, TIC Teff 6202 K, 1.45 Rsun; mass not in the TIC, 1.15 Msun assumed.

## Derived, with assumptions

If the dip is on this star, undiluted, with the TIC radius and a circular orbit: a body of 1.12 to 1.19 Rjup on a high-impact-parameter transit (b = 0.85 to 0.9), or a larger body on a grazing one. If the star is larger than the TIC radius, as its brightness suggests, every size scales up with it. Gaia's velocities limit the companion only to below about 100 Mjup (rough). No mass is measured.

## False positives not excluded

1. **Stellar or brown-dwarf companion on a grazing orbit.** Grazing fits are as good as non-grazing ones, and the velocity bound does not exclude a late M dwarf.
2. **Unresolved binary host.** The star is 0.85 mag above the main sequence; if it is a near-equal binary, the eclipsed star could be either one, and the true depth on it about twice as large.
3. **Blend within about 1 arcsec.** A faint eclipsing star within the Gaia resolution limit would pass every test here except the Gaia epoch visits, which favour this source at about 4 sigma.
4. **Sector 93.** One sector of seven puts the centroid 11 arcsec east (2 sigma) with a doubled pixel depth.
5. **Earlier split-half failure.** In sector 94 the earlier search found this star and dropped it for split-half centroids 48.8 arcsec apart; the sector-94 sky centroid measured here (3.2 +- 4.4, 0.6 +- 5.1 arcsec) does not repeat that.
6. **ASAS-SN.** The ASAS-SN g fold is 2.1 sigma shallower than TESS; noise or a different aperture is the plain reading, but it is not a confirmation.

Not used or not checked: QLP sectors 13 and 67 (format, absent); ATLAS forced photometry; spectroscopic archives; NASA ADS full text.

## Confidence

That a periodic dip of this depth exists on this pixel: high (5 QLP sectors 2023 to 2026, 33 transits, consistent depths, plus sector-13 pixels). That it is on this star: likely (centroids on target in the sectors with good pixels, every Gaia neighbour excluded, Gaia epochs low at the predicted times). That the companion is substellar: not known. This is a judgment, not a computed probability.

## What would settle it

Two radial-velocity spectra at opposite quadratures (a 1 Mjup companion gives about 120 m/s, a 0.1 Msun star about 13 km/s), which also test whether the host is double-lined; a ground-based transit at higher cadence for the shape (grazing or not) and the depth in a second band; a spectroscopic log g. Next transits: BTJD 4190.6314 + n x 3.593515.

## Code

`findings/code/tic-379195818-eclipsing-companion/`: steps 32 to 45 used here (33 to 39 copied from the sector-101 batch, star lists edited in 36 and 39), the CRITERIA file and the result tables. The search and the post-processing pipeline (`proc_sector.sh`, steps 05 to 30) are the byte-identical scripts already published in `findings/code/tic-219329329-transit-candidate/`. Python 3, numpy, scipy, astropy, transitleastsquares 2.3.0, matplotlib, requests. Catalogue answers depend on the day.

## Log

- 2026-12-11: staged. Not submitted anywhere; nothing sent to ExoFOP or any other party.
- 2026-12-12: corrected after a novelty audit: eumemic listed this star first (github.com/eumemic/exoplanets, commit 20d5a2a, 2026-10-09) at the same period, as a likely eclipsing binary; the page is now a recovery, with discoverer, discovered date, credit and known-object check updated.
