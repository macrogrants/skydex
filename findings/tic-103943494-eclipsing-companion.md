---
id: tic-103943494-eclipsing-companion
name: TIC 103943494 (eclipsing companion candidate)
batch_count: null
short_description: "A 0.4 per cent dip every 4.098 days in a 0.4-arcsec pair that Gaia DR4 resolves; eclipsing companion candidate"
claim: "TIC 103943494 (Tmag 11.9, G-type) shows a 3.85 ppt, 1.7 h dip every 4.098457 d in TESS QLP sectors 64, 101 and 102 (16 transits, all at 3 sigma or more) and in TESScut pixels of sector 37. The dip is centred on the star in difference images of all four sectors examined and is absent from the TOI, CTOI, NASA Exoplanet Archive, MAST TCE, VSX, SIMBAD, Gaia eclipsing-binary and orbit lists and the other catalogues checked on 2026-12-11. Gaia DR3 has one source with RUWE 10.6; Gaia DR4 resolves it into two co-moving stars 0.41 arcsec apart (G = 12.51 and 14.75, linked in nss_multiplicity), and the brighter one sits 1.1 mag above the main sequence. TESS cannot tell which star eclipses. Odd and even depths agree and there is no secondary eclipse. If the dip is on the bright star, Gaia's velocity scatter roughly limits the eclipser to below about 27 Mjup; if it is on the faint star, a stellar eclipse of about 3 per cent fits. Framed as an eclipsing companion candidate in a resolved pair, not a planet."
claim_type: new discovery
status: candidate
kind: eclipsing companion candidate
moving: false
discoverer: "Tim Lantin (@timlantin)"
discovered_date: "2026-12-11"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/tic-103943494-eclipsing-companion/tic-103943494.png
  figure_caption: "Left: QLP sectors 64, 101, 102 folded on the period. Second panel: the dip, 15-minute median bins. Right: difference images (out of transit minus in transit) of sectors 101, 37 and 64, 11x11 TESS pixels (21 arcsec each); + star, x Gaussian centroid of the dip. A second figure (centroids, depth by sector, phase 0.5, odd/even) is in the Evidence section."
coords:
  ra_deg: 195.409468
  dec_deg: -35.702622
  epoch_mjd: 57388.0
identifiers:
  - "TIC 103943494"
  - "Gaia DR3 6155060113697092864"
  - "Gaia DR4 6155060117993122304"
  - "Gaia DR4 6155060117993122176"
summary_rows:
  - label: period
    value: "4.098457 d"
    dim: "+- 0.000005 d; straight line through 3 per-sector mid-times, 2023 to 2026"
  - label: mid-transit
    value: "BTJD 4138.6601"
    dim: "+- 0.0017 d; last observed epoch (BJD - 2457000). Reference BTJD 3044.3721 +- 0.0010"
  - label: depth
    value: "3.85 ppt"
    dim: "+- 0.15 ppt; box depth of the combined light of both stars"
  - label: duration
    value: "1.68 h"
    dim: "trapezoid, first to last contact"
  - label: transits measured
    value: "16 in 3 QLP sectors, all at 3 sigma or more (chi-square 13.4 for 15 dof); plus 6 in sector-37 pixels"
  - label: stars
    value: "Gaia DR4 A: G 12.51, parallax 2.270 +- 0.024 mas, RUWE 2.3; B: G 14.75, parallax 2.354 +- 0.037 mas, RUWE 3.7; 0.41 arcsec apart"
    dim: "same proper motion within 0.5 mas/yr; projected separation about 180 au. Gaia DR3 saw one source, RUWE 10.6"
  - label: host in the colour-magnitude diagram
    value: "A is 1.09 mag above the 50-pc median at its colour (DR4); DR3 blend 0.64 mag"
    dim: "A is evolved or itself unresolved; Gaia DR4 gives A Teff 5745 K, log g 4.17, which fits a slightly evolved star"
  - label: odd/even
    value: "3.87 +- 0.24 ppt odd, 3.84 +- 0.20 ppt even"
    dim: "0.1 sigma apart"
  - label: secondary eclipse
    value: "none: 0.18 +- 0.12 ppt at phase 0.5"
    dim: "3-sigma limit 0.54 ppt"
  - label: shape
    value: "best fit grazing (b = 0.95); non-grazing allowed for b = 0.85 to 0.9"
    dim: "0.69 to 0.73 Rjup if non-grazing, on A and undiluted by B; grazing fits up to 2.9 Rjup"
  - label: if on A
    value: "eclipser below about 27 Mjup (rough)"
    dim: "Gaia DR4 velocities of A: 18 epochs over 1,502 d, standard deviation 2.5 km/s = 0.94 times their errors"
  - label: if on B
    value: "about 3 per cent deep on B"
    dim: "B gives about 11 per cent of the G-band light; a stellar eclipse fits"
  - label: difference image
    value: "on the pair in 4 of 4 sectors: mean centroid 0.5 +- 0.6 arcsec from it"
    dim: "the only other source able to make the dip (G 17.2 at 10.8 arcsec) is excluded"
  - label: status
    value: "eclipsing companion candidate in a resolved pair; eclipsing star unknown"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 4.098457 d), within 6 h of mid-transit"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 103943494 - QLP sectors 64, 101, 102, 15-minute bins (mean, standard error)"
        points: [[-0.05973, -0.1, 0.41], [-0.05719, 0.23, 0.32], [-0.05464, 0.34, 0.4], [-0.0521, -0.35, 0.34], [-0.04956, 0.25, 0.33], [-0.04702, 0.46, 0.38], [-0.04448, -0.03, 0.38], [-0.04194, 0.09, 0.38], [-0.03939, -0.38, 0.38], [-0.03685, 0.43, 0.33], [-0.03431, 0.48, 0.31], [-0.03177, -0.06, 0.29], [-0.02923, 0.91, 0.41], [-0.02669, 0.29, 0.37], [-0.02415, 0.48, 0.36], [-0.0216, -0.04, 0.36], [-0.01906, 0.09, 0.4], [-0.01652, 0.28, 0.32], [-0.01398, 0.39, 0.37], [-0.01144, 0.18, 0.41], [-0.0089, 0.52, 0.32], [-0.00635, -1.17, 0.38], [-0.00381, -3.0, 0.36], [-0.00127, -4.29, 0.38], [0.00127, -4.62, 0.41], [0.00381, -3.31, 0.37], [0.00635, -1.78, 0.36], [0.0089, 0.18, 0.35], [0.01144, 0.25, 0.39], [0.01398, 0.04, 0.36], [0.01652, 0.7, 0.33], [0.01906, 0.92, 0.3], [0.0216, -0.0, 0.32], [0.02415, 0.04, 0.37], [0.02669, -0.51, 0.38], [0.02923, 0.58, 0.38], [0.03177, 0.74, 0.32], [0.03431, 0.49, 0.34], [0.03685, -0.46, 0.35], [0.03939, 0.02, 0.34], [0.04194, 0.09, 0.38], [0.04448, 0.35, 0.39], [0.04702, 0.64, 0.38], [0.04956, 0.23, 0.33], [0.0521, -0.03, 0.32], [0.05464, -0.17, 0.4], [0.05719, -0.33, 0.33], [0.05973, 0.34, 0.36]]
reproduce:
  command: "bash findings/code/tic-219329329-transit-candidate/proc_sector.sh 101 <dir with the sector-101 search results> && python3 findings/code/tic-219329329-transit-candidate/25_deep.py deep_in.csv deep && python3 findings/code/tic-219329329-transit-candidate/28_fit.py 103943494 deep 1.04395 0.95 5544 && python3 findings/code/tic-219329329-transit-candidate/30_candidate.py 103943494 195.409553 -35.702523 deep 101,37,64,102 cand && python3 findings/code/tic-103943494-eclipsing-companion/pipeline_s101/33_centroid_sky.py 103943494 195.409553 -35.702523 4.098449646962289 3044.3730964300507 0.07 37,64,101,102 cand/centroid_103943494.json && python3 findings/code/tic-103943494-eclipsing-companion/pipeline_s101/34_secondary.py 103943494 0.07 cand/secondary_103943494.json && python3 findings/code/tic-103943494-eclipsing-companion/pipeline_s101/35_timing.py 103943494 cand/timing_103943494.json && python3 findings/code/tic-103943494-eclipsing-companion/pipeline_s101/36_hr.py cand/hr.json"
  files:
    - path: findings/code/tic-103943494-eclipsing-companion/results_103943494.json
      label: "Every measured number for this star: detection, all-sector check, transit fit grid, per-transit depths, ephemeris, secondary and odd/even, sky centroids, colour-magnitude position, Gaia DR3/DR4 rows"
    - path: findings/code/tic-103943494-eclipsing-companion/novelty_103943494.json
      label: "Catalogue lookups for this star with the result of each positive control"
    - path: findings/code/tic-103943494-eclipsing-companion/epochs_103943494.csv
      label: "Depth at each predicted transit time"
    - path: findings/code/tic-103943494-eclipsing-companion/fold_103943494.csv
      label: "Folded light curve, 15-minute bins (the viewer data)"
    - path: findings/code/tic-103943494-eclipsing-companion/pipeline_s101/search_s101.json
      label: "Sector-101 search: counts at each stage, mirrored-flux control, blind TOI recovery, centroid control on known TOIs"
    - path: findings/code/tic-103943494-eclipsing-companion/pipeline_s101/vetted_s101.csv
      label: "All 46 pixel-vetted sector-101 hits with their verdicts"
    - path: findings/code/tic-103943494-eclipsing-companion/pipeline_s101/CRITERIA_transits.txt
      label: "Search rules and every change made in sector-101 post-processing"
    - path: findings/code/tic-103943494-eclipsing-companion/pipeline_s101/33_centroid_sky.py
      label: "Sky-frame centroid per sector with bootstrap errors; depth against aperture"
    - path: findings/code/tic-219329329-transit-candidate/proc_sector.sh
      label: "Search post-processing pipeline (shared with the earlier batch)"
  repo: null
  data_inputs: "TESS QLP light curves (HLSP, sectors 64, 101, 102) and TESScut FFI cutouts (sectors 37, 64, 101, 102) from MAST; TIC 8.2; Gaia DR3 and DR4 (ESA archive); ExoFOP-TESS TOI and CTOI tables; NASA Exoplanet Archive; all public"
credit:
  observed_by: "NASA TESS; ESA Gaia"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP) and TESS full-frame images served by MAST TESScut"
  found_by: "Tim Lantin (@timlantin), with AI assistance (Claude Code)"
data:
  survey: "NASA TESS"
  release: "QLP sectors 64, 101, 102 and TESScut cutouts as held at MAST on 2026-12-11; Gaia DR3 and DR4"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-11"
  sources:
    - "ExoFOP TOI table (8,183 rows) and CTOI table (5,139 rows), fresh downloads, by TIC and within 60 arcsec (controls: pi Men by position; first CTOI row by its own position); read only"
    - "NASA Exoplanet Archive ps and toi tables, by TIC and within 60 arcsec (control pi Men; negative control TIC 123)"
    - "MAST TESS TCE list for the TIC (control pi Men; negative control TIC 123)"
    - "AAVSO VSX live API, 10 and 63 arcsec (control FU Pup)"
    - "SIMBAD, CfA mirror (simbad.cfa.harvard.edu), 10 and 30 arcsec, all object types and linked papers (controls pi Men, FU Pup, an empty field); the Strasbourg server failed its control and was not counted"
    - "VizieR (Harvard mirror), 20 variability and eclipsing-binary tables at 10 arcsec, each self-tested (list in novelty_103943494.json); first-pass triage at 42 arcsec on VSX, ASAS-SN, ATLAS, ZTF, WISE, Prsa+ 2022 and Gaia DR3 EBs, 150 arcsec for catalogued variables at the same period, 63 arcsec for Kostov+ 2025 TESS EB candidates"
    - "VizieR planet-candidate tables at 10 arcsec, 7 self-tested; 5 further table names failed their self-test and were not counted"
    - "Villanova TESS eclipsing-binary catalogue page for the TIC (control TIC 185259483)"
    - "Gaia DR3 vari_planetary_transit; Gaia DR4 main-table flags of both DR4 sources and every DR4 vari_, nss_, two-body and exoplanet table for the bright one; DR4 vari_eclipsing_binary, nss_two_body_orbit, gaia_exoplanet_candidates, vari_planetary_transit and nss_multiplicity within 21 arcsec (each cone self-tested on a row of its table)"
    - "arXiv full-text search for the TIC and Gaia identifiers (control TIC 470710327)"
    - "Skydex repository findings and follow-ups, staged batches, and pull requests open and closed, by TIC and Gaia ID (control TIC 69912980)"
  result: "No entry for TIC 103943494 or any source within the search radius in the TOI, CTOI, Exoplanet Archive, TCE, VSX, SIMBAD, VizieR, Villanova or arXiv lookups; every counted lookup's positive control passed and none returned an error. The star appears on Skydex only as a row 'not staged: RUWE 10.6' in the sector-102 tables of tic-219329329-transit-candidate. Gaia DR4: the pair is listed in nss_multiplicity (one pair); no row in vari_eclipsing_binary, nss_two_body_orbit, gaia_exoplanet_candidates or vari_planetary_transit within 21 arcsec. The bright DR4 source is flagged VARIABLE (score 0.88, best class S); its classifier row gives prob_other 0.997 and prob_ecl 0.0035; vari_short_timescale lists a 12.0 per day frequency at 0.135 mag, which a scan-dependent blend of the two stars could produce. The vari_summary row could not be read (HTTP 408, not checked)."
reported_to: "not yet"
---
## Evidence

![Sky-frame centroids per sector, depth by sector and reduction, phase 0.5, odd and even transits](assets/tic-103943494-eclipsing-companion/tic-103943494-checks.png)

**Search and funnel.** Found in the sector-101 Transit Least Squares search of 158,247 dwarfs (TIC radius up to 1.5 Rsun, |b| > 20 deg) at P = 4.1018 d, SDE 18.5, S/N 15.0, 4 transits. It passed every pre-set pixel rule (one of 9 of 46 vetted hits; the other 8 are TOIs or a CTOI). The mirrored-flux control and the blind TOI recovery of the search are in `pipeline_s101/search_s101.json`: 131 real against 135 mirrored detections (96 against 70 after the post hoc rule E), 62 of 82 TOI periods recovered; the search statistic alone does not separate signal from noise. The same star was found in the sector-102 search of the earlier batch and dropped there for RUWE 10.6. Under the current screen, RUWE above 1.4 moves a star to the eclipsing-companion track rather than dropping it.

**All sectors.** QLP sectors 64, 101, 102 joined: 16 transits, every one at 3 sigma or more; chi-square of the individual depths 13.4 for 15 dof. Per-sector depths 3.99 +- 0.28, 3.60 +- 0.28, 3.64 +- 0.23 ppt. QLP sectors 10 and 37 use an older format the reader does not handle; the sector-37 TESScut pixels (2021) show the dip at 3.8 to 4.1 ppt.

**On target, sector by sector** (`33_centroid_sky.py`; offsets from the TIC position, east and north, bootstrap errors).

| Sector | Transits | Centroid east, north (arcsec) | Target pixel / null | Depth 1x1 / 3x3 / 5x5 px (ppt) |
|---|---|---|---|---|
| 37 | 6 | -0.6 +- 0.7, -3.3 +- 1.4 | 7.4 | 3.4 / 4.1 / 4.3 |
| 64 | 6 | 1.5 +- 1.3, 0.8 +- 0.8 | 5.4 | 3.6 / 4.1 / 3.7 |
| 101 | 7 | 0.6 +- 1.0, -4.9 +- 3.1 | 7.7 | 3.7 / 4.0 / 3.7 |
| 102 | 5 | -2.8 +- 0.9, 0.1 +- 1.3 | 3.8 | 3.0 / 3.5 / 3.3 |

Weighted mean (-0.8 +- 0.5, -0.4 +- 0.6), 0.5 arcsec from the Gaia DR3 position (-0.25, -0.36) of the blended pair; chi-square 20.7 for 8 dof about it, inside the 1.3 to 3.4 arcsec scatter of known TOIs measured the same way. The only Gaia source within 42 arcsec bright enough to make the dip (G = 17.24 at 10.8 arcsec, which would need a 14 per cent eclipse) is excluded (chi-square 316 for 8 dof). The depth does not change with aperture. TESS pixels cannot separate the two stars 0.41 arcsec apart.

**The pair.** Gaia DR4 lists two sources where DR3 had one (DR3 RUWE 10.6, ipd_frac_multi_peak 61):

| | DR4 source | G | Parallax (mas) | pmRA, pmDec (mas/yr) | RUWE |
|---|---|---|---|---|---|
| A | 6155060117993122304 | 12.51 | 2.270 +- 0.024 | -17.34, -19.72 | 2.29 |
| B | 6155060117993122176 | 14.75 | 2.354 +- 0.037 | -17.81, -19.47 | 3.67 |

Separation 0.41 arcsec, about 180 au in projection at 440 pc. The proper motions agree within 0.5 mas/yr and the parallaxes within 1.9 sigma, and DR4 links them in nss_multiplicity, so this is very likely a bound pair. A has M_G = 4.29, 1.09 mag above the median of Gaia DR3 stars within 50 pc at its BP - RP of 0.94 (A's BP and RP may include some light of B); A is therefore either slightly evolved or itself an unresolved multiple. Gaia DR4 lists Teff 5745 K and log g 4.17 for A, which fits a slightly evolved star (about 1.3 to 1.4 Rsun for about 1 Msun). Its RVS velocities show no excess scatter (renormalised goodness of fit -0.52 over 21 transits; not treated as double-lined), and A has no row in the DR4 RV-orbit, two-body or non-linear-spectroscopic tables (each table self-tested). None of this rules out a faint companion of A. Both overluminosity and RUWE send the star to the eclipsing-companion track.

**Which star eclipses?** Not known.
- On A (about 89 per cent of the G-band light): a 4.3 ppt eclipse of A. Gaia DR4 vari_rad_vel_statistics for A: 18 velocities over 1,502 d, mean 27.7 km/s, standard deviation 2.53 km/s, 0.94 times the rms of their errors. If all of the scatter were orbital, K <= 3.5 km/s, i.e. below about 27 Mjup for a 0.95 Msun star (rough; summary statistics, and B may contaminate A's spectra at 0.4 arcsec). A non-grazing fit gives 0.69 to 0.73 Rjup for the TIC radius of 1.04 Rsun, more if A is larger than the TIC radius, as its brightness suggests. If A is the slightly evolved star its log g suggests, the radius is about 30 per cent larger, about 0.9 Rjup for the non-grazing solution, and a longer central-transit duration makes the 1.7 h dip more grazing still. A planet or brown dwarf transiting A is allowed.
- On B (about 11 per cent of the light): about 3 to 4 per cent deep on B, a stellar eclipse of a K or M star by a smaller star. Nothing excludes this.

**Shape, secondary, odd/even.** The limb-darkened grid fit (same model as the batch) prefers a grazing geometry (b = 0.95, delta chi-square 2.7 to the best non-grazing b = 0.9) and excludes central transits (b < 0.8 worse by 12 or more). Secondary at phase 0.5: 0.18 +- 0.12 ppt (3-sigma limit 0.54 ppt); the deepest box elsewhere is at the 90th percentile of time-shifted copies (p = 0.11). Odd 3.87 +- 0.24, even 3.84 +- 0.20 ppt (0.1 sigma). These do not decide between A and B: an eclipse on B is diluted by a factor of about 9, which would hide a secondary of up to about 5 ppt on B.

**Ground photometry and spectra (archival, 2026-12-11).** No earlier eclipse at this period was found.
- ASAS-SN Sky Patrol V3 (star AV3_130138.27-354209.4, 0.03 arcsec from the TIC position; 6,643 g and V points, 2014 to 2026): box depth at the TESS ephemeris 2.7 +- 1.7 ppt (error from the same box at 500 random phases; p = 0.06). This agrees with the TESS depth but is not a detection on its own. A 3.85 ppt box injected at the ephemeris is recovered. Control: RR Lyr, folded the same way, shows its pulsation.
- SuperWASP DR1 (1SWASP J130138.32-354209.0, 0.8 arcsec; 13,190 points, 2006 to 2008, via the NASA Exoplanet Archive table and the CERIT-SC WASP archive): -0.5 +- 2.3 ppt at the TESS ephemeris, extrapolated by 1,410 cycles (timing error about 10 min). That is 1.9 sigma below the TESS depth; WASP's 14-arcsec pixels also include the neighbours. Too noisy to decide anything.
- KELT (NASA Exoplanet Archive time series): no light curve within 60 arcsec; the table's control position returned its row.
- Not reachable or not checked: ZTF and LAMOST (both northern; the star is at Dec -35.7); MASCARA (stars brighter than about V 8.4 only); ATLAS forced photometry (needs an account); RAVE, GALAH, APOGEE and other VizieR catalogue cones (the Harvard VizieR mirror returned empty replies and the Strasbourg server was down during this check, so these count as not checked, not as no match).
- Gaia DR4 epoch photometry: B has 3 usable G epochs, none within 17 h of a predicted mid-transit; the retrieval for A failed again (server time-outs), not checked.

## Numbers

- Period 4.098457 +- 0.000005 d; mid-transit BTJD 3044.3721 +- 0.0010, last observed BTJD 4138.6601 +- 0.0017 (epoch 267).
- Box depth 3.85 +- 0.15 ppt (combined light); duration 1.68 h.
- Star: TIC 103943494, Gaia DR3 6155060113697092864, RA 195.409468, Dec -35.702622 (ICRS, epoch 2016.0, the DR3 blend), Tmag 11.88, TIC Teff 5544 K, 1.04 Rsun (TIC 8.2, for the blend).

## Derived, with assumptions

On A, undiluted by B except for B's 11 per cent: 0.69 to 0.73 Rjup if not grazing, for the TIC radius; companion below about 27 Mjup from Gaia's velocities. On B: a stellar eclipse a few per cent deep. Neither is preferred by the data here.

## False positives not excluded

This page already claims only an eclipsing companion in the pair, not a planet. Open: which star eclipses; whether A is itself a close binary; a grazing geometry; a period of twice 4.098 d (two equal eclipses on B would look like this).

## Confidence

That the periodic dip exists: high (16 of 16 transits at 3 sigma or more, four sectors, two reductions). That it comes from the 0.41-arcsec pair and not from a neighbour: high (all four sectors; the only capable neighbour is excluded). Which star of the pair, and whether the eclipser is substellar: unknown. These are judgments.

## What would settle it

Spectra of A at the two quadratures (a 27 Mjup companion gives about 3.5 km/s; a planet much less), or adaptive-optics photometry of the two stars separately during a transit. Next transits: BTJD 4138.6601 + n x 4.098457.

## Code

Sector-101 post-processing steps 32 to 40, the search summary, the vetted-hit table and the CRITERIA file: `findings/code/tic-103943494-eclipsing-companion/pipeline_s101/`. The upstream pipeline is already published in `findings/code/tic-219329329-transit-candidate/`.

Archival follow-up of 2026-12-11 (ASAS-SN and SuperWASP folds, Gaia DR4 epochs of B): `findings/code/tic-103943494-eclipsing-companion/archival_d11b/`.

## Log

- 2026-12-11: staged. Not submitted anywhere; nothing sent to any party.
- 2026-12-11: archival follow-up added (ground photometry, Gaia DR4 RVS and parameters of A). Not submitted anywhere; nothing sent to any party.
