---
id: tic-349197137-eclipsing-companion
name: TIC 349197137 (eclipsing companion candidate)
batch_count: null
short_description: "Independent recovery and vetting of a grazing 2.5 ppt, 1.637-day eclipse on a G8/K0 star first listed by Planodia"
claim: "Independent recovery and vetting of a signal first listed, without vetting, by the Planodia volunteer-computing TESS search (A. Yavuz, bitboinc; automated, unvetted BLS candidate tables on Zenodo, 2026-10-27), sectors 2, 5, 6, 32, 33 and 34 (e.g. doi:10.5281/zenodo.23680627, 23680792): strongest peak P 1.6350 to 1.6386 d, depth 2.4 to 3.2 ppt, listed with status 'new'. TIC 349197137 (Tmag 12.7, a G8/K0 star about 455 pc away) shows a V-shaped 2.5 ppt, 1.5 h dip every 1.6369198 d in 19 TESS QLP sectors (2023 to 2025; 277 transits) and in TESScut pixels of 8 sectors from 2018 to 2021. Difference images in 17 sectors centre the dip 3 arcsec from the star, inside the scatter of known TOIs measured the same way; every other Gaia source within 42 arcsec is excluded. Odd and even depths agree (0.9 sigma) and there is no secondary eclipse (below 0.22 ppt at 3 sigma). The star is absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD, VizieR variable-star and eclipsing-binary, Villanova, Gaia eclipsing-binary, orbit and exoplanet tables and Skydex on 2026-12-11. The host sits 0.7 mag above the main sequence and the limb-darkened fit favours a grazing geometry, so this is framed as an eclipsing companion candidate, not a planet. If the eclipser orbits this star, Gaia's velocity scatter roughly limits it to below about 34 Mjup; a blended or bound eclipsing binary is not excluded."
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
  figure: findings/assets/tic-349197137-eclipsing-companion/tic-349197137.png
  figure_caption: "Left: 19 QLP sectors (61 to 98) folded on the period. Second panel: the dip, 15-minute median bins. Right: difference images (out of transit minus in transit) of sectors 93, 38 and 87, 11x11 TESS pixels (21 arcsec each); + star, x Gaussian centroid of the dip. A second figure (sky centroids, depth by sector and reduction, phase 0.5, odd/even) is in the Evidence section."
coords:
  ra_deg: 109.053248
  dec_deg: -63.590159
  epoch_mjd: 57388.0
identifiers:
  - "TIC 349197137"
  - "Gaia DR3 5285719395382900480"
summary_rows:
  - label: period
    value: "1.6369198 d"
    dim: "+- 0.0000021 d; straight line through 19 per-sector mid-times, 2023 to 2025"
  - label: mid-transit
    value: "BTJD 4017.6960"
    dim: "+- 0.0007 d; last observed epoch (BJD - 2457000). Reference BTJD 3600.2815 +- 0.0005"
  - label: depth
    value: "2.49 ppt"
    dim: "+- 0.06 ppt; mean box depth of 277 transits. V-shaped: trapezoid depth 3.6 ppt, flat fraction 0.1"
  - label: duration
    value: "1.53 h"
    dim: "+- 0.04 h; first to last contact, limb-darkened MCMC fit with the TIC density prior"
  - label: transits measured
    value: "277 in 19 QLP sectors, 112 at 3 sigma or more; dip also in TESScut pixels of sectors 1, 5, 9, 13, 27, 31, 35, 38"
    dim: "per-transit depth chi-square 414 for 276 dof; 200 off-transit null phases give a median of 358 (13 per cent reach the real value)"
  - label: star
    value: "G 13.18, parallax 2.191 +- 0.010 mas, RUWE 1.08 (DR3) / 1.01 (DR4)"
    dim: "TIC 8.2: Teff 5523 K, 1.083 Rsun, 0.97 Msun; Gaia DR3 GSP-Phot 5254 K, FLAME radius 1.131 Rsun; no Gaia orbit; not double-lined"
  - label: host in the colour-magnitude diagram
    value: "0.69 mag above the 50-pc median at its colour (DR3; 0.73 in DR4)"
    dim: "no extinction correction (Gaia A_G 0.06); screen (b) sends it to the eclipsing-companion track"
  - label: odd/even
    value: "2.64 +- 0.09 ppt odd, 2.53 +- 0.09 ppt even"
    dim: "0.9 sigma apart"
  - label: secondary eclipse
    value: "none: 0.06 +- 0.05 ppt at phase 0.5"
    dim: "3-sigma limit 0.22 ppt; calibrated scan of all phases p = 0.83"
  - label: shape
    value: "grazing favoured: P(b + k > 1) = 0.64 (TIC density prior), 0.85 (Gaia radius prior), 1.0 (free density)"
    dim: "b = 0.934 (0.922 to 0.949) with the TIC prior; a non-grazing fit (b = 0.90, 0.72 Rjup) is worse by only 1.9 (TIC prior) or 4.6 (Gaia prior) in -2 ln L"
  - label: if on this star
    value: "eclipser below about 34 Mjup (rough)"
    dim: "Gaia DR4 velocities: 46 transits, error of the median 0.78 km/s, implied epoch scatter 4.2 km/s; a 0.1 Msun companion would give K = 18 km/s"
  - label: difference image
    value: "on the star in 17 of 17 sectors to within 3.0 arcsec (2.15 +- 0.35 E, 1.90 +- 0.32 N)"
    dim: "5 known TOIs measured the same way in sector 93: 0.7 to 3.1 arcsec; next Gaia sources (G 18.4 to 19.7 at 19 to 26 arcsec) excluded"
  - label: status
    value: "eclipsing companion candidate; one declared rule override (Gaia variability flag on a G8/K0 host)"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 1.6369198 d), within 6 h of mid-transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 349197137 - QLP sectors 61 to 98, 15-minute bins (mean, standard error)"
        points: [[-0.14954, -0.1, 0.16], [-0.14318, 0.01, 0.15], [-0.13682, 0.13, 0.16], [-0.13045, 0.0, 0.16], [-0.12409, 0.09, 0.15], [-0.11773, -0.06, 0.15], [-0.11136, 0.26, 0.15], [-0.105, 0.27, 0.16], [-0.09864, 0.14, 0.15], [-0.09227, 0.04, 0.15], [-0.08591, 0.08, 0.16], [-0.07955, 0.06, 0.15], [-0.07318, 0.3, 0.16], [-0.06682, 0.14, 0.15], [-0.06045, 0.16, 0.16], [-0.05409, 0.3, 0.15], [-0.04773, -0.04, 0.16], [-0.04136, 0.34, 0.16], [-0.035, -0.01, 0.15], [-0.02864, 0.18, 0.16], [-0.02227, 0.13, 0.16], [-0.01591, -0.55, 0.15], [-0.00955, -2.01, 0.16], [-0.00318, -3.02, 0.16], [0.00318, -3.22, 0.16], [0.00955, -2.15, 0.16], [0.01591, -0.64, 0.16], [0.02227, 0.02, 0.15], [0.02864, 0.24, 0.16], [0.035, -0.06, 0.15], [0.04136, -0.03, 0.15], [0.04773, 0.27, 0.16], [0.05409, 0.42, 0.16], [0.06045, 0.27, 0.16], [0.06682, 0.2, 0.16], [0.07318, 0.4, 0.16], [0.07955, -0.0, 0.15], [0.08591, 0.44, 0.16], [0.09227, 0.39, 0.16], [0.09864, 0.16, 0.15], [0.105, 0.14, 0.16], [0.11136, 0.29, 0.16], [0.11773, 0.3, 0.15], [0.12409, 0.25, 0.15], [0.13045, 0.01, 0.15], [0.13682, -0.02, 0.14], [0.14318, 0.05, 0.16], [0.14954, 0.28, 0.16]]
reproduce:
  command: "bash findings/code/tic-219329329-transit-candidate/proc_sector.sh 93 <dir with the sector-93 search results> && bash findings/code/tic-349197137-eclipsing-companion/run_s93.sh"
  files:
    - path: findings/code/tic-349197137-eclipsing-companion/results_349197137.json
      label: "Every measured number for this star: detection, all-sector check, transit fits (grid and density-prior MCMC), per-transit depths and their null calibration, ephemeris, secondary and odd/even, sky centroids, colour-magnitude position, stellar parameters, Gaia DR3/DR4 rows, ground archives"
    - path: findings/code/tic-349197137-eclipsing-companion/novelty_349197137.json
      label: "Catalogue lookups for this star with the result of each positive control"
    - path: findings/code/tic-349197137-eclipsing-companion/search_s93.json
      label: "Sector-93 search: counts at each stage, mirrored-flux control, blind TOI recovery, the 7 unlisted pixel-clean stars, centroid control on known TOIs"
    - path: findings/code/tic-349197137-eclipsing-companion/vetted_s93.csv
      label: "All 205 pixel-vetted sector-93 periodic hits with their verdicts"
    - path: findings/code/tic-349197137-eclipsing-companion/epochs_349197137.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/tic-349197137-eclipsing-companion/fold_349197137.csv
      label: "Folded light curve, 15-minute bins (the viewer data)"
    - path: findings/code/tic-349197137-eclipsing-companion/CRITERIA_transits.txt
      label: "Search rules, the sector-93 changes, and the declared rule override"
    - path: findings/code/tic-349197137-eclipsing-companion/run_s93.sh
      label: "Every post-processing command run for sector 93, in order"
    - path: findings/code/tic-219329329-transit-candidate/proc_sector.sh
      label: "Search post-processing pipeline (published with an earlier finding)"
  repo: null
  data_inputs: "TESS QLP light curves (HLSP, sectors 61 to 69, 87 to 90, 93 to 98) and TESScut FFI cutouts (sectors 1 to 98 as listed) from MAST; TIC 8.2; Gaia DR3 and DR4 (ESA archive); ExoFOP-TESS TOI and CTOI tables; NASA Exoplanet Archive; ASAS-SN Sky Patrol V3; all public"
credit:
  observed_by: "NASA TESS; ESA Gaia"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP) and TESS full-frame images served by MAST TESScut; TESS Input Catalog and SPOC-calibrated full-frame images (TESS Science Processing Operations Center)"
  found_by: "First listed, unvetted, by the Planodia search (A. Yavuz and the bitboinc volunteers; Zenodo, 2026-10-27); independently recovered, vetted and classified by Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 61 to 98 and TESScut cutouts as held at MAST on 2026-12-11; Gaia DR3 and DR4"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-11"
  sources:
    - "ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), fresh downloads, by TIC and within 60 arcsec (controls: pi Men by position; first CTOI row by its own position); read only"
    - "NASA Exoplanet Archive ps and toi tables, by TIC and within 60 arcsec (control pi Men; negative control TIC 123)"
    - "MAST TESS TCE list for the TIC (control pi Men; negative control TIC 123)"
    - "AAVSO VSX live API, 10 and 63 arcsec (control FU Pup)"
    - "SIMBAD, CfA mirror (simbad.cfa.harvard.edu), 10 and 30 arcsec, all object types and linked papers (controls pi Men, FU Pup, an empty field); the Strasbourg server failed its control (HTTP 404) and was not counted"
    - "VizieR (Harvard mirror), 20 variability and eclipsing-binary tables (VSX, GCVS, ASAS-SN, ASAS-3, ATLAS, ZTF, WISE, Prsa+ 2022 TESS EBs, Kostov+ 2025 TESS EB candidates, Gaia DR3 variability, OGLE, Catalina and others) at 21 arcsec, each table self-tested immediately before its cone; an empty or error reply counts as a failed lookup"
    - "Villanova TESS eclipsing-binary catalogue page for the TIC (control TIC 185259483)"
    - "Gaia DR3 vari_eclipsing_binary, vari_classifier_result, nss_two_body_orbit and vari_planetary_transit; Gaia DR4 main-table flags and every DR4 vari_ and nss_ table for the source; DR4 vari_eclipsing_binary, nss_two_body_orbit, gaia_exoplanet_candidates, vari_planetary_transit and nss_multiplicity within 21 arcsec (each cone self-tested on a row of its table)"
    - "arXiv full-text search for the TIC and Gaia identifiers (control TIC 470710327)"
    - "Skydex repository findings (by TIC, Gaia ID and within 300 arcsec), staged batches, and pull requests and issues open and closed (control TIC 69912980)"
    - "Ground archives at the TESS ephemeris: ASAS-SN Sky Patrol V3, SuperWASP DR1 (CERIT-SC), KELT (NASA Exoplanet Archive); control WASP-4 b recovered in ASAS-SN and SuperWASP"
  result: "Correction (2026-12-12): this check missed an earlier public listing: the Planodia volunteer-computing TESS search (A. Yavuz, bitboinc; automated, unvetted BLS candidate tables on Zenodo, 2026-10-27), sectors 2, 5, 6, 32, 33 and 34 (e.g. doi:10.5281/zenodo.23680627, 23680792): strongest peak P 1.6350 to 1.6386 d, depth 2.4 to 3.2 ppt, listed with status 'new'. None of the sources below covers Zenodo. Original result as first posted: No entry for TIC 349197137 or any source within the search radius in the TOI, CTOI, Exoplanet Archive, TCE, VSX, SIMBAD, VizieR, Villanova, Gaia eclipsing-binary, orbit, exoplanet or multiplicity, arXiv or Skydex lookups; every counted lookup's positive control passed. Gaia DR4 flags the star VARIABLE with best class SOLARLIKE (score 0.002) and lists it in vari_rotation_modulation with no valid period (segment periods about 30 d), nothing at 1.64 or 3.27 d. No earlier detection in ASAS-SN (g band 1.9 +- 0.9 ppt at the TESS ephemeris, consistent with TESS but not a detection); no SuperWASP object within 20 arcsec and no KELT light curve. Not checked: 12 VizieR planet-candidate tables (self-tests failed at both tries), Gaia DR4 epoch photometry (data server time-outs), ATLAS forced photometry."
reported_to: "not yet"
---
## Prior report

This signal was public before our page. The Planodia volunteer-computing TESS search (A. Yavuz, bitboinc; automated, unvetted BLS candidate tables on Zenodo, 2026-10-27), sectors 2, 5, 6, 32, 33 and 34 (e.g. doi:10.5281/zenodo.23680627, 23680792): strongest peak P 1.6350 to 1.6386 d, depth 2.4 to 3.2 ppt, listed with status 'new'. Those tables are automatic box-search detections with no vetting (their README notes that most strong signals are eclipsing binaries, blends or instrumental). Our period (1.6369198 d) agrees. Our novelty check did not search Zenodo and missed it. The vetting, ephemeris, centroids and eclipsing-companion classification below are ours.

## Evidence

![Sky-frame centroids per sector, depth by sector and reduction, phase 0.5, odd and even transits](assets/tic-349197137-eclipsing-companion/tic-349197137-checks.png)

**Search and funnel.** Found in the sector-93 Transit Least Squares search of 159,864 dwarfs (TIC radius up to 1.5 Rsun, |b| > 20 deg) at P = 1.6366 d, SDE 16.0, S/N 9.6, depth 3.7 ppt, 14 transits. Rule T passed 232 real against 94 mirrored-flux detections (16 in both); after the shared-ephemeris rule E, 205 against 84. In the blind recovery, of the 128 not-false-positive TOIs with P = 0.6 to 8.9 d on searched stars, the period was found for 79 (68 at SDE >= 9) and 39 passed the full rule T. All 205 periodic hits were pixel-vetted (rules V1 to V7, unchanged); 21 were clean, 14 of them TOIs or CTOIs by TIC. Of the 7 others, 3 are Kostov+ 2025 TESS EB candidates (TIC 276672401, odd/even 5.8 sigma; TIC 150145456, also a TCE; TIC 33864608, also an APOGEE double-lined binary), one is a Gaia SB1 at the same period (TIC 260981962), and two are VSX-listed (TIC 384268936, 231090584). The official pipeline run with all catalogue lookups working (queue 102, 6 clean) gives the same result: 5 TOIs and TIC 349197137. TIC 349197137 is the only one without any catalogue entry, and the only one to reach the pre-set planet-candidate grade of the all-sector check (25_deep.py). In the sector-94 search of the earlier batch the same period was found at SDE 8.8, just under the threshold.

**All sectors.** QLP sectors 61 to 69, 87 to 90 and 93 to 98 joined: dip at >= 4 sigma in all 19 sectors, per-sector depths 1.9 to 2.8 ppt (chi-square 32.3 for 18 dof; 24.9 after rescaling the errors by the off-transit null, p about 0.13). Of 277 transits, 112 are individually at 3 sigma or more; the per-transit chi-square (414 for 276 dof) is matched by the same statistic at 200 random off-transit phases (median 358; 13 per cent reach 414), so the errors, not the depths, explain the excess. QLP files of sectors 1 to 38 use an older format; the TESScut pixels of sectors 1, 5, 9, 13 (2018 to 2019) and 27, 31, 35, 38 (2020 to 2021) show the dip at 1.7 to 3.0 ppt (3x3 pixels) on the 2023 to 2025 ephemeris (about 4 min of ephemeris error at sector 1). Per-sector mid-times scatter by up to 9 min about a straight line (chi-square 28.8 for 17 dof).

**On target, sector by sector** (`33_centroid_sky.py`; offsets east and north in arcsec from the TIC position; the Gaia DR3 position is at -0.19, +0.07).

| Sector | Transits | Centroid east, north (arcsec) | Depth 1x1 / 3x3 / 5x5 px (ppt) |
|---|---|---|---|
| 1 | 6 | 2.2 +- 5.4, 5.0 +- 3.9 | 1.6 / 1.9 / 1.3 |
| 5 | 4 | 2.1 +- 1.9, 2.6 +- 1.6 | 3.0 / 2.4 / 1.6 |
| 9 | 4 | 3.2 +- 2.5, 4.6 +- 1.9 | 2.2 / 2.8 / 2.1 |
| 13 | 5 | 3.7 +- 3.2, 4.6 +- 2.3 | 2.7 / 1.7 / 1.0 |
| 27 | 14 | 2.3 +- 3.0, 0.5 +- 1.4 | 2.8 / 2.4 / 1.6 |
| 31 | 15 | 2.5 +- 1.4, 0.5 +- 1.5 | 2.5 / 2.7 / 2.5 |
| 35 | 11 | -3.5 +- 1.1, 0.8 +- 0.7 | 3.5 / 3.0 / 3.2 |
| 38 | 15 | 1.6 +- 1.4, 0.3 +- 1.4 | 3.1 / 2.6 / 1.9 |
| 61 | 16 | 2.9 +- 1.3, 3.4 +- 2.4 | 2.8 / 2.7 / 2.1 |
| 64 | 15 | 4.5 +- 1.3, 2.7 +- 1.2 | 2.6 / 2.6 / 2.2 |
| 67 | 16 | 4.4 +- 1.4, 0.9 +- 1.7 | 2.3 / 2.7 / 2.1 |
| 69 | 15 | 1.4 +- 3.1, 3.2 +- 6.4 | 2.7 / 2.7 / 3.5 |
| 87 | 16 | 2.9 +- 1.9, 0.7 +- 1.2 | 3.6 / 3.2 / 3.1 |
| 90 | 16 | 2.4 +- 0.9, 1.7 +- 0.9 | 3.2 / 3.0 / 2.9 |
| 93 | 16 | 3.6 +- 1.9, 1.6 +- 1.4 | 3.6 / 3.3 / 3.9 |
| 95 | 13 | 1.6 +- 1.4, -0.2 +- 2.3 | 3.8 / 2.3 / 1.9 |
| 98 | 33 | 3.2 +- 1.0, 4.8 +- 0.9 | 3.0 / 2.4 / 1.7 |

Weighted mean (2.15 +- 0.35, 1.90 +- 0.32) arcsec, 3.0 arcsec from the Gaia position; chi-square 139 for 34 dof about the star. The same code on five known TOIs of sector 93 (TOI 842, 6779, 7649, 738, 5054) gives offsets of 0.7, 0.7, 1.5, 3.1 and 1.7 arcsec, so 3.0 arcsec is at the upper end of the method's systematic error, not beyond it. Gaia DR3 has no source within 19 arcsec; the sources at 19 to 26 arcsec (G 18.4 to 20.0) are excluded (chi-square >= 2,778 for 34 dof) and would need eclipses deeper than 100 per cent. In the single-sector difference images the brightest pixel is the star's in 6 of 7 sectors (sectors 93, 27, 38, 61, 87, 98; in sector 69 the signal is weak, 2.1 times the null scatter). The depth does not fall with aperture size in a way that points to a neighbour.

**Host star.** Gaia DR3 RUWE 1.08, DR4 RUWE 1.01, ipd_frac_multi_peak 1 (DR3) and 0 (DR4), no non-single-star flag, no NSS orbit in DR3 or DR4, no DR4 multiplicity row within 21 arcsec. M_G = 4.89, 0.69 mag above the median of Gaia DR3 stars within 50 pc at its BP - RP of 0.98 (DR4: 0.73 mag), without an extinction correction (Gaia A_G 0.06, which would not change this). That is what a slightly evolved G8/K0 star or an unresolved equal-mass binary looks like; the TIC (1.08 Rsun, log g 4.36) and the Gaia FLAME radius (1.13 Rsun) point to the former. Under screen (b) this puts the star on the eclipsing-companion track.

**Shape, secondary, odd/even.** Limb-darkened fit (quadratic, emcee, 32 walkers x 4,000 steps, all 19 QLP sectors; `fit_p93.py`) with a stellar-density prior of +-0.08 dex: with the TIC value (0.76 solar) b = 0.934 (16th to 84th percentile 0.922 to 0.949), k = 0.072 (0.068 to 0.078), Rp = 0.76 (0.70 to 0.83) Rjup, and 64 per cent of the posterior is grazing (b + k > 1); the fitted density, 0.43 (0.38 to 0.49) solar, sits 0.25 dex (3 sigma of the prior) below the catalogue value. With the Gaia FLAME radius (density 0.67 solar) 85 per cent is grazing, b = 0.948 (0.929 to 1.69), with a tail to stellar-size eclipsers. Left free, the density falls to 0.26 (0.22 to 0.31) solar and the fit prefers b = 1.4 and k = 0.45 (a stellar-size body), every sample grazing; the best non-grazing solution is then worse by 16.5 in -2 ln L. A non-grazing body below 1.3 Rjup is allowed at the catalogued density (b = 0.90, k = 0.068, 0.72 Rjup; worse than the best grazing solution by 1.9 with the TIC prior and 4.6 with the Gaia prior), but it is not favoured. Autocorrelation times are 80 to 140 steps, so the chains are about 30 to 50 autocorrelation times long. Secondary at phase 0.5: 0.06 +- 0.05 ppt (3-sigma limit 0.22 ppt); the deepest box at any other phase is at the 17th percentile of time-shifted copies (p = 0.83). Odd 2.64 +- 0.09, even 2.53 +- 0.09 ppt (0.9 sigma).

**Velocities.** Gaia DR4 gives 31.3 +- 0.78 km/s from 46 transits (DR3: 32.5 +- 1.41 km/s from 28), not treated as double-lined. With the DR3 relation between the error of the median and the epoch scatter, the scatter is about 4.2 km/s; if all of it were orbital, K <= 5.9 km/s, i.e. below about 34 Mjup for a 0.97 Msun star at this period (rough: summary statistics, uneven phase coverage). A 0.1 Msun companion would give K = 18 km/s and a scatter of about 13 km/s. So a stellar eclipser on this star is unlikely; a grazing brown dwarf or planet on it, or a stellar eclipsing binary blended with it (bound or in the background, within about 1 arcsec where Gaia would not separate it), remain.

**Gaia variability.** Gaia DR4 flags the star VARIABLE (score 0.002, best class SOLARLIKE). Its vari_rotation_modulation row has no valid period (two segments at about 30 d, false-alarm probabilities 0.63 and 1e-4), nothing at the eclipse period or twice it. This flag would, under the pre-set screen (a), have stopped the deep-dive for a G or early-K star; see the declared override below.

**Ground photometry (archival, 2026-12-11).** No earlier detection.
- ASAS-SN Sky Patrol V3 (AV3_071612.78-633524.6, 0.2 arcsec; 18,516 g and 3,360 V points, 2014 to 2026): box depth at the TESS ephemeris 1.9 +- 0.9 ppt in g (consistent with the TESS depth, not a detection; a period scan near P has p = 0.30) and -2.2 +- 2.5 ppt in V. Control: WASP-4 b recovered at 22 ppt (S/N 19).
- SuperWASP DR1: no object within 20 arcsec (control WASP-4 b recovered at S/N 37). KELT: no light curve (control position returned its rows).
- Not checked: Gaia DR4 epoch photometry (four plus two download attempts timed out or returned HTTP 500), ATLAS forced photometry (account needed). ZTF is northern only.

**Declared rule override (one).** Screen (a) of 2026-12-10 says a Gaia DR4 VARIABLE flag or a non-transit best class stops the deep-dive; the 21:00 amendment exempts SOLARLIKE flags on M and late-K dwarfs only. This host is G8/K0 (5254 to 5523 K). The deep-dive was done anyway, because the amendment's evidence (SOLARLIKE flags on 70 per cent of confirmed-planet hosts) is not specific to late-K or M stars, and Gaia finds no period here. The framing as an eclipsing-companion candidate (overluminous host, grazing fit) needs no override. Details and every other change made in sector-93 post-processing: `CRITERIA_transits.txt`.

## Numbers

- Period 1.6369198 +- 0.0000021 d; mid-transit BTJD 3600.2815 +- 0.0005 (epoch 388 from BTJD 2965.159), last observed BTJD 4017.6960 +- 0.0007 (epoch 643).
- Box depth 2.49 +- 0.06 ppt (mean of 277 transits); trapezoid depth 3.6 ppt, flat fraction 0.1; duration 1.53 +- 0.04 h (MCMC, TIC prior).
- Star: TIC 349197137, Gaia DR3 5285719395382900480, RA 109.053248, Dec -63.590159 (ICRS, epoch 2016.0), Tmag 12.67, G 13.18, BP - RP 0.98, parallax 2.191 +- 0.010 mas; TIC 8.2 Teff 5523 K, 1.083 Rsun, 0.97 Msun, density 0.76 solar.

## Derived, with assumptions

If the eclipser orbits this star (TIC: 1.083 Rsun, 0.97 Msun): radius 0.76 (0.70 to 0.83) Rjup with the TIC density prior, mostly on a grazing chord, so the radius is a lower limit in the grazing part of the posterior; with the Gaia radius prior 0.86 Rjup (0.76 to 8.2, the upper tail being grazing stellar-size solutions). The free-density fit's preferred stellar-size body (about 4.7 Rjup) on this star would give velocities of tens of km/s, which Gaia does not see (K below about 6 km/s, rough), so that solution points to a blend rather than to a companion of this star. Mass: below about 34 Mjup from the Gaia velocity scatter (rough). Orbital distance 0.026 AU (a/R 4.4 fitted with the TIC prior; 5.3 at the catalogue density). None of this is a planet claim: the grazing geometry and the host's position above the main sequence keep it an eclipsing companion candidate.

## False positives not excluded

A stellar eclipsing binary blended with the star (bound or in the background, closer than Gaia can separate); a grazing stellar eclipse at twice the period (two equal eclipses; odd and even agree to 0.9 sigma, so this cannot be told apart); the star being itself an unresolved binary, which its position above the main sequence allows. The 3-arcsec mean centroid offset is within the method's systematic error but is the largest of the controls.

## Confidence

That the periodic dip exists: high (19 QLP sectors and 8 more in TESScut pixels, 2018 to 2025, two reductions). That it comes from the star or something within a few arcsec of it: high (17 sectors; all catalogued neighbours excluded). That the eclipser is a substellar companion of this star: not established; the grazing shape and the host's position above the main sequence leave an eclipsing binary open. These are judgments.

## What would settle it

Radial velocities at the two quadratures (a 34 Mjup companion gives about 6 km/s; a stellar one tens of km/s), high-resolution imaging for close companions, and multi-colour transit photometry (a blended stellar eclipse would change depth with colour). Next transits: BTJD 4017.6960 + n x 1.6369198.

## Code

`findings/code/tic-349197137-eclipsing-companion/`: the post-processing commands in order (`run_s93.sh`), the sector-93 copies of the scripts that were changed or added (named *_p93.py, with the change stated in each header), the sky-centroid, secondary, timing and figure scripts, the archive and density-prior fit code, and the merged result tables. The search pipeline itself (`proc_sector.sh`, steps 05 to 30) is the one already published in `findings/code/tic-219329329-transit-candidate/`, unchanged.

## Log

- 2026-12-11: staged. Not submitted anywhere; nothing sent to any party.
- 2026-12-12: corrected after a novelty audit: the Planodia volunteer TESS search (A. Yavuz, Zenodo, 2026-10-27) listed this signal first, unvetted, at the same period; the page is now a recovery, with discoverer, date, credit and known-object check updated.
