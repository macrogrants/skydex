---
id: roman-j095945p022342-transient
name: Roman J095945.84+022342.1
short_description: New point of light in the COSMOS field on 2026-12-08, absent 26 days before; also in Rubin alerts; supernova candidate
claim: 'Candidate extragalactic transient in the COSMOS field: a stationary point source at AB 23.76 (F062) and 24.44 (F158) on 2026-12-08, on two Roman detectors, fainter than AB 26.5 in F062 on 2026-11-12.
  The Rubin alert stream holds the same source from 2026-12-06 (63 alerts in r and i over three days, labelled bogus by the broker classifier); it is not on the Transient Name Server as checked through
  a mirror. No catalogued galaxy within 1 arcsec. Class not known; a Type Ia supernova near maximum at redshift 0.85 to 1.0 fits (inferred). One Roman date, two filters, no spectrum.'
claim_type: independent detection of an unreported Rubin alert object
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j095945p022342-transient/f062_2026-11-12.webp
    label: 2026-11-12 · F062, mean of 4 exposures (N up, E left)
  - src: findings/assets/roman-j095945p022342-transient/f062_2026-12-08.webp
    label: 2026-12-08 · F062, mean of 3 exposures on 2 detectors
  - src: findings/assets/roman-j095945p022342-transient/f062_diff.webp
    label: F062 · 2026-12-08 minus the earlier dates
  - src: findings/assets/roman-j095945p022342-transient/f158_2026-11-12.webp
    label: 2026-11-12 · F158, mean of 3 exposures
  - src: findings/assets/roman-j095945p022342-transient/f158_2026-12-08.webp
    label: 2026-12-08 · F158, mean of 3 exposures on 2 detectors
  - src: findings/assets/roman-j095945p022342-transient/f158_diff.webp
    label: F158 · 2026-12-08 minus the earlier dates
  cutout_label: Roman WFI · one linear stretch per filter · flagged pixels (do-not-use, cosmic-ray, hot, warm) left out · the edge-on galaxy at upper left is 3.7 arcsec away (z = 0.758)
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 149.940998
  dec_deg: 2.395029
  epoch_mjd: 61382.12
identifiers:
- Roman program 1049 transient candidate C1049_T07
- ICRS 149.940998 +2.395029
- Rubin diaObject 171303966952914962 (ALeRCE)
summary_rows:
- label: brightness
  value: AB 23.76 ± 0.03 (F062), 24.44 ± 0.09 (F158)
  dim: '2026-12-08 02:46 to 03:14 UT; flux gained since 2026-11-12: 23.83 ± 0.05 and 24.69 ± 0.15'
- label: before
  value: AB > 26.5 (F062) on 2026-11-12
  dim: 3 sigma; > 26.0 in F158; 26.0 days earlier; 2.2 and 2.6 sigma of flux at the position
- label: detections
  value: 2 filters, 2 detectors, 6 exposures
  dim: signal-to-noise 32 (F062) and 12 (F158); one Roman date
- label: motion
  value: < 0.07 arcsec/h (Roman, 0.46 h)
  dim: < 0.002 arcsec/h from 63 Rubin alert positions over 3.05 days (2 sigma); ecliptic latitude -9 deg
- label: Rubin alerts
  value: from 2026-12-06 06:39 UT
  dim: 'r 23.7, i 23.1, z 23.3, steady over three days; broker classifier label: bogus (0.64)'
- label: host
  value: none catalogued within 1 arcsec (COSMOS2020)
  dim: faint objects 2.3 to 2.6 arcsec away, photometric redshift 0.8 to 1.0; edge-on galaxy 3.7 arcsec away at z = 0.758
- label: class
  value: supernova candidate, class not known
  dim: Type Ia near maximum at redshift 0.85 to 1.0 fits the Roman and Rubin fluxes (inferred)
viewer_data:
  export_pill: New source in two Roman filters on 2026-12-08 · absent 26 days earlier · Rubin alerts from 2026-12-06
  plot:
    mode: spectrum
    x_label: Filter pivot wavelength (micron)
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: 2026-11-12 (WFI04)
      color: '#64748b'
      style: points
      points:
      - - 0.62
        - 46.0
        - 44.8
      - - 1.577
        - 83.1
        - 80.7
    - label: 2026-11-12 (WFI07)
      color: '#64748b'
      style: points
      points:
      - - 0.62
        - 105.8
        - 62.8
      - - 1.577
        - 109.6
        - 81.4
    - label: 2026-11-12 (WFI08)
      color: '#64748b'
      style: points
      points:
      - - 0.62
        - 84.0
        - 62.8
      - - 1.577
        - 182.8
        - 83.2
    - label: 2026-12-08 (WFI04)
      color: '#dc2626'
      style: points
      points:
      - - 0.62
        - 1091.7
        - 43.2
      - - 1.577
        - 613.6
        - 59.9
    - label: 2026-12-08 (WFI08)
      color: '#dc2626'
      style: points
      points:
      - - 0.62
        - 1219.7
        - 61.3
      - - 1.577
        - 596.1
        - 86.0
    - label: Rubin g, r, i, z difference flux, 2026-12-08 06-08 UT (ALeRCE)
      color: '#2563eb'
      style: points
      points:
      - - 0.48
        - 133.7
        - 195.7
      - - 0.622
        - 1151.7
        - 38.0
      - - 0.754
        - 2081.3
        - 37.0
      - - 0.869
        - 1687.0
        - 76.9
reproduce:
  command: sh findings/code/roman-j095945p022342-transient/run_cosmos_t.sh
  files:
  - path: findings/code/roman-j095945p022342-transient/photometry.csv
    label: Forced photometry per date, detector and filter (the plotted Roman points)
  - path: findings/code/roman-j095945p022342-transient/forced_summary.csv
    label: 'Forced photometry per date and filter: fluxes, limits, exposures used'
  - path: findings/code/roman-j095945p022342-transient/forced_gained.csv
    label: Flux gained between the dates in 0.2 and 0.4 arcsec apertures, aperture ratio
  - path: findings/code/roman-j095945p022342-transient/forced_exposures.csv
    label: Forced photometry per exposure with detector, pixel position, flags and centroid
  - path: findings/code/roman-j095945p022342-transient/measure.txt
    label: Time ranges, exposures set aside, per-filter results, motion fit, ecliptic and Galactic coordinates
  - path: findings/code/roman-j095945p022342-transient/stack_centroids.txt
    label: Aperture sums and centroids on the stacked and difference cutouts
  - path: findings/code/roman-j095945p022342-transient/neighbours.txt
    label: Roman catalogue rows at the position and within 3 arcsec, per date
  - path: findings/code/roman-j095945p022342-transient/catalogue_rows_1arcsec.txt
    label: Pipeline catalogue rows within 1 arcsec, per date and filter (both candidates of this field)
  - path: findings/code/roman-j095945p022342-transient/motion_expected.txt
    label: Expected rates of Solar System bodies at this place and date; colour of sunlight in the Roman bandpasses
  - path: findings/code/roman-j095945p022342-transient/motion_expected.csv
    label: The same rates as a table
  - path: findings/code/roman-j095945p022342-transient/rubin.txt
    label: 'Rubin alert object at the position (ALeRCE): dates, positions, drift, fluxes per date and band'
  - path: findings/code/roman-j095945p022342-transient/rubin_nightly.csv
    label: Rubin fluxes per UT date and band
  - path: findings/code/roman-j095945p022342-transient/rubin_alert_detections.csv
    label: The 63 Rubin alert detections with positions
  - path: findings/code/roman-j095945p022342-transient/rubin_alerce_object.json
    label: ALeRCE object record as returned
  - path: findings/code/roman-j095945p022342-transient/rubin_alerce_lightcurve.json
    label: ALeRCE light curve as returned (alerts and forced photometry)
  - path: findings/code/roman-j095945p022342-transient/interp.txt
    label: Absolute magnitudes and supernova-template check, Roman fluxes only
  - path: findings/code/roman-j095945p022342-transient/interp_rubin.txt
    label: The same with the Rubin fluxes of 2026-12-08 added
  - path: findings/code/roman-j095945p022342-transient/sn_grid_Ia_part00.csv
    label: Supernova-template grid, Roman only, Type Ia, part 1
  - path: findings/code/roman-j095945p022342-transient/sn_grid_II_part00.csv
    label: Supernova-template grid, Roman only, Type II, part 1
  - path: findings/code/roman-j095945p022342-transient/sn_grid_II_part01.csv
    label: Supernova-template grid, Roman only, Type II, part 2
  - path: findings/code/roman-j095945p022342-transient/sn_grid_IIn_part00.csv
    label: Supernova-template grid, Roman only, Type IIn, part 1
  - path: findings/code/roman-j095945p022342-transient/sn_grid_SE_part00.csv
    label: Supernova-template grid, Roman only, stripped-envelope types, part 1
  - path: findings/code/roman-j095945p022342-transient/sn_grid_SE_part01.csv
    label: Supernova-template grid, Roman only, stripped-envelope types, part 2
  - path: findings/code/roman-j095945p022342-transient/sn_grid_rubin_Ia_part00.csv
    label: Supernova-template grid, Roman and Rubin, Type Ia, part 1
  - path: findings/code/roman-j095945p022342-transient/sn_grid_rubin_II_part00.csv
    label: Supernova-template grid, Roman and Rubin, Type II, part 1
  - path: findings/code/roman-j095945p022342-transient/sn_grid_rubin_II_part01.csv
    label: Supernova-template grid, Roman and Rubin, Type II, part 2
  - path: findings/code/roman-j095945p022342-transient/sn_grid_rubin_IIn_part00.csv
    label: Supernova-template grid, Roman and Rubin, Type IIn, part 1
  - path: findings/code/roman-j095945p022342-transient/sn_grid_rubin_SE_part00.csv
    label: Supernova-template grid, Roman and Rubin, stripped-envelope types, part 1
  - path: findings/code/roman-j095945p022342-transient/sn_grid_rubin_SE_part01.csv
    label: Supernova-template grid, Roman and Rubin, stripped-envelope types, part 2
  - path: findings/code/roman-j095945p022342-transient/host.json
    label: COSMOS2020, COSMOS2015, DEIMOS, Chandra and VLA catalogue cones (IRSA), NED cone and dust value, both candidates
  - path: findings/code/roman-j095945p022342-transient/xmatch.json
    label: SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls, both candidates
  - path: findings/code/roman-j095945p022342-transient/archive_summary.csv
    label: Which public archives and alert brokers cover the position, with control results
  - path: findings/code/roman-j095945p022342-transient/spec_coverage_summary.csv
    label: Roman prism and grism exposures containing the position (none)
  - path: findings/code/roman-j095945p022342-transient/tns_mirror_cone.txt
    label: Transient Name Server check through the Fink mirror, with the control
  - path: findings/code/roman-j095945p022342-transient/skydex_match.txt
    label: Skydex index check
  - path: findings/code/roman-j095945p022342-transient/cutflow_T_cosmos1049.csv
    label: Real versus scrambled-epoch and same-night control counts at each cut, program 1049
  - path: findings/code/roman-j095945p022342-transient/amend_counts_cosmos1049.csv
    label: Counts after the dated amendments
  - path: findings/code/roman-j095945p022342-transient/cat_candidates_cosmos1049.csv
    label: Catalogue-level candidate list of the field
  - path: findings/code/roman-j095945p022342-transient/CUTS_v2_2026-12-11.txt
    label: Cuts frozen before unblinding, with dated amendments
  - path: findings/code/roman-j095945p022342-transient/CUTS_v2_2026-12-11.json
    label: The same cuts as read by the code
  - path: findings/code/roman-j095945p022342-transient/run_cosmos_t.sh
    label: Command sequence
  - path: findings/code/roman-j095945p022342-transient/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-j095945p022342-transient/body.md
    label: Text of this entry
  - path: findings/code/roman-j095945p022342-transient/t2lib.py
    label: Shared helpers
  - path: findings/code/roman-j095945p022342-transient/fields2.py
    label: Field definitions
  - path: findings/code/roman-j095945p022342-transient/calio.py
    label: Range reads of calibrated images
  - path: findings/code/roman-j095945p022342-transient/s3util.py
    label: Public bucket access
  - path: findings/code/roman-j095945p022342-transient/03_fetch_catalogs.py
    label: Download per-exposure catalogues
  - path: findings/code/roman-j095945p022342-transient/04b_gaia.py
    label: Gaia stars for vetoes
  - path: findings/code/roman-j095945p022342-transient/05_search.py
    label: Appear/disappear and flux-change selection with controls
  - path: findings/code/roman-j095945p022342-transient/07_post.py
    label: Frozen cuts and cut flow
  - path: findings/code/roman-j095945p022342-transient/07b_amend.py
    label: Dated amendments
  - path: findings/code/roman-j095945p022342-transient/10_list.py
    label: Candidate list
  - path: findings/code/roman-j095945p022342-transient/09_cand_rows.py
    label: Catalogue rows at a position
  - path: findings/code/roman-j095945p022342-transient/cls_cover.py
    label: Exposures covering a position
  - path: findings/code/roman-j095945p022342-transient/cls_lightcurve.py
    label: Forced photometry on calibrated images
  - path: findings/code/roman-j095945p022342-transient/cls_measure.py
    label: Aperture measurement and calibration
  - path: findings/code/roman-j095945p022342-transient/cos_measure.py
    label: Per-date results, gained flux, aperture ratio, motion
  - path: findings/code/roman-j095945p022342-transient/cos_assets.py
    label: Stacks, difference stacks and cutouts
  - path: findings/code/roman-j095945p022342-transient/cos_host.py
    label: Host-catalogue and extinction queries
  - path: findings/code/roman-j095945p022342-transient/cos_neighbours.py
    label: Roman catalogue neighbourhood
  - path: findings/code/roman-j095945p022342-transient/cos_motion.py
    label: Expected Solar System rates and solar colour
  - path: findings/code/roman-j095945p022342-transient/cos_rubin.py
    label: Rubin alert records from ALeRCE
  - path: findings/code/roman-j095945p022342-transient/cos_interp.py
    label: Supernova-template checks
  - path: findings/code/roman-j095945p022342-transient/cls_fit.py
    label: Template classes and luminosity ranges used by cos_interp.py
  - path: findings/code/roman-j095945p022342-transient/12_crossmatch.py
    label: Catalogue cross-matches
  - path: findings/code/roman-j095945p022342-transient/spec_coverage.py
    label: Dispersed-exposure coverage
  - path: findings/code/roman-j095945p022342-transient/tns_mirror.py
    label: Cone search of the Fink copy of the Transient Name Server catalogue
  - path: findings/code/roman-j095945p022342-transient/coverage.py
    label: Archive and broker coverage check
  repo: null
  data_inputs: Roman WFI program 1049 (RAPID CAR-198 Implementation), L2 calibrated images and L4 per-exposure catalogues of 2026-10-24, 2026-11-12 and 2026-12-08, public bucket s3://stpubdata/roman/public/1049/
    (anonymous HTTPS), as listed on 2026-12-11. Rubin alert records from the public ALeRCE broker. Catalogue and archive queries as logged in the files above.
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049 ''RAPID CAR-198 Implementation'' (PI Jacob Jencson); data processed and served by the Roman Science Operations
    Center at STScI (MAST). Rubin alert records: Vera C. Rubin Observatory alert stream as served by the ALeRCE broker.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1049 (COSMOS field)
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images. Rubin alert photometry is quoted from the public ALeRCE broker.
known_check:
  date: '2026-12-11'
  sources:
  - 'Rubin alert brokers (2026-12-11 23:03 to 23:16 UT): ALeRCE lists one Rubin object within 5 arcsec, diaObject 171303966952914962, 0.03 arcsec from the Roman position, 63 alert detections from 2026-12-06
    06:38:55 to 2026-12-09 07:49:13 UT in r and i, broker stamp-classifier label bogus (probability 0.64). The Fink broker returns no Rubin alert within 5 arcsec (its control passed). The source is therefore
    already public in the Rubin alert stream, two days before the Roman date'
  - 'Transient Name Server, through the public copy held by the Fink broker (2026-12-11 22:43 UT; 82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at
    0.03 arcsec): nothing within 300 arcsec; nearest AT 2026akgk at 424 arcsec. The copy holds 2,745 objects reported by Rubin in 2026 (71 with discovery dates from 2026-12-06 on); none carries this diaObject
    number. The Transient Name Server itself refuses scripted requests and was not queried'
  - 'SIMBAD (2026-12-11 22:43 to 22:50 UT): only COSMOS galaxies, nearest 2.3 arcsec away. NED: nearest entry COSMOS 2016060 (galaxy, photometric redshift 1.02) at 1.1 arcsec; nothing at the position. Gaia
    DR3 (5 arcsec): none. CatWISE and Legacy Surveys DR10: only the galaxies 3.6 to 3.9 arcsec away'
  - 'COSMOS2020 (Classic and Farmer), COSMOS2015, DEIMOS 10k redshifts, Chandra COSMOS-Legacy and VLA 3 GHz catalogues at IRSA (6 arcsec cones, 2026-12-11 22:52 UT): nearest catalogued objects at 2.3 arcsec;
    no X-ray source; one radio source 3.75 arcsec away (the edge-on galaxy)'
  - 'ZTF alerts (ALeRCE, Fink): one single-detection alert 3.0 arcsec away on 2023-10-15 (magnitude 19.6), not at the position. Chandra Source Catalog 2 and eROSITA-DE DR1: none'
  - 'Solar System (2026-12-08 03:00 UT): JPL SB-ident from the spacecraft position, 20 known objects within 0.25 deg, nearest 154 arcsec away; MPChecker (geocentric, 30 arcmin, V < 26): 81 objects, nearest
    441 arcsec; MPC isolated tracklets within 0.6 deg and 3 days: none; SkyBoT: nearest 442 arcsec. The source is stationary over three days in the Rubin alerts in any case'
  - 'Skydex position index (commit f61701e, 438 findings, 2026-12-11 22:42 UT): no entry within 30 arcsec'
  - 'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query); ANTARES (HTTP 500); Lasair and the Rubin Science Platform (accounts needed); XMM archive (down); VizieR TAP (connection timed out; the COSMOS
    catalogues were read at IRSA instead); NOIRLab catalogue service (database error); DESI redshifts; HSC-SSP (account needed); HST ACS images of 2026-11-20 to 11-22 and all other pre-event and contemporaneous
    images listed by the archives (not inspected)'
  result: Not on the Transient Name Server as checked through the mirror, and no catalogued source at the position. The same source is in the public Rubin alert stream from 2026-12-06, labelled bogus by
    the ALeRCE classifier. Queries were validated on known objects.
reported_to: not yet
---

## Evidence
- **How it was found.** A catalogue-level appear/disappear comparison of the per-exposure catalogues of Roman program 1049 (COSMOS field; 2026-10-24, 2026-11-12, 2026-12-08; filters F062 and F158), with cuts frozen on 2026-12-11 before any field was unblinded and later amendments dated. This source is in the second tier of that list: it appears between 2026-11-12 and 2026-12-08 in F062; in F158 the earlier date has one catalogue row at the position, which the images show to be a cosmic-ray hit. It was then measured on the calibrated images, which is the evidence used here.
- **Two filters, two detectors.** Forced 0.2 arcsec aperture photometry on 2026-12-08 (02:46:13 to 03:13:44 UT, six 60 s exposures) detects the source at signal-to-noise 32 in F062 and 12 in F158. It fell on detectors WFI04 (two pixel positions 1,900 pixels apart) and WFI08; the two detectors agree within 1.7 sigma in F062 and 0.2 sigma in F158. No exposure used has a flagged pixel in the aperture. The pipeline catalogue also lists it in a fourth exposure per filter, 4 pixels from the edge of detector WFI07 (signal-to-noise 20 and 10), which was not measured here.
- **Absent 26 days earlier.** The same photometry on 2026-11-12 (00:54 to 01:59 UT, detectors WFI04, WFI07 and WFI08) gives 71 ± 32 nJy in F062 (four exposures) and 124 ± 47 nJy in F158 (three exposures): 3 sigma limits of AB 26.46 and 26.02. The pipeline catalogues have no source within 3 arcsec in two or more exposures on either earlier date.
- **It rose by more than 2.7 magnitudes in F062 in 26.0 days.**
- **It does not move.** Roman centroids in the six exposures over 0.46 hours give a rate of (-0.002 ± 0.032, -0.002 ± 0.038) arcsec per hour east and north, a 2 sigma limit of 0.073 arcsec per hour (both filters fitted with one position; with a free offset between the filters the limit is 0.46). The field is 9 degrees from the ecliptic, so this alone is not decisive: computed for circular orbits at this place and date, every orbit between 3 and about 530 au moves faster than the limit, except in a window at 10.4 to 11.1 au where under 0.5 percent of orbit orientations are slow enough. The Rubin alert positions close the question: 63 detections over 3.05 days stay within 0.04 arcsec of the Roman position in the mean (offset -0.005 ± 0.010 east, -0.033 ± 0.010 north, formal errors, two different astrometric solutions), with a drift below 0.0021 arcsec per hour (2 sigma). That excludes a Solar System object.
- **Point-like.** The flux gained between the dates is the same in a 0.4 arcsec aperture as in a 0.2 arcsec one after the stellar aperture corrections (ratio 1.02 ± 0.10 in F062, 0.87 ± 0.29 in F158). The catalogue widths (0.27 and 0.24 arcsec) are at or below those of other compact sources in the same exposures.
- **Rubin saw it independently.** The public ALeRCE broker lists Rubin alert object 171303966952914962 at 0.03 arcsec from the Roman position: 63 alert detections (22 in r, 41 in i) from 2026-12-06 06:38:55 to 2026-12-09 07:49:13 UT, the first at 1,310 ± 204 nJy in r. The Rubin r magnitude on 2026-12-08 (23.75) matches the Roman F062 magnitude four hours earlier (23.76). The broker's image classifier labels the object bogus (probability 0.64); the Roman detection on two detectors shows that it is real.
- **Where it is.** No galaxy is catalogued at the position. The nearest COSMOS2020 objects are 2.3 to 2.6 arcsec away and faint; a bright edge-on galaxy at redshift 0.758 lies 3.7 arcsec to the north-east.

## Measured
Roman forced aperture photometry, means over the exposures of each date (AB magnitudes; limits are 3 sigma). "Gained" is the 2026-12-08 flux minus the 2026-11-12 flux in the same aperture:

| Filter | 2026-11-12 | 2026-12-08 | Flux (nJy) | Gained (nJy) | Gained (AB) |
|---|---|---|---|---|---|
| F062 | > 26.46 (71 ± 32 nJy) | 23.76 ± 0.03 | 1134 ± 35 | 1063 ± 47 | 23.83 ± 0.05 |
| F158 | > 26.02 (124 ± 47 nJy) | 24.44 ± 0.09 | 608 ± 49 | 484 ± 68 | 24.69 ± 0.15 |

- Exposures set aside, three of sixteen. The two exposures of 2026-10-24 (10:42 and 11:06 UT, detector WFI07, one per filter) have a do-not-use pixel inside the aperture; they give 108 ± 74 nJy (F062) and -72 ± 115 nJy (F158) and are not used. One F158 exposure of 2026-11-12 (01:59:02 UT, WFI04) gives 791 ± 80 nJy: a block of 3 by 3 pixels at the position carries the cosmic-ray (jump) flag and the three other exposures of that date do not show the flux, so it is a cosmic-ray hit. With it the F158 mean would be 297 ± 41 nJy with chi-square 52.5 for 3 degrees of freedom.
- The flux on 2026-11-12 is positive at 2.2 sigma in F062 and 2.6 sigma in F158. That is not a detection. It may be the start of the rise or a faint underlying object.
- Per detector on 2026-12-08: F062 1092 ± 43 nJy (WFI04, two exposures) and 1220 ± 61 nJy (WFI08); F158 614 ± 60 and 596 ± 86 nJy.
- Colour of the gained flux: F062 - F158 = -0.86 ± 0.16 AB. Sunlight in the same bandpasses has -0.00 (CALSPEC solar reference spectrum).
- Rubin difference-image fluxes at the position, from the forced photometry served by ALeRCE (weighted means per UT date; not re-measured by us):

| UT date | g | r | i | z |
|---|---|---|---|---|
| 2026-12-06 | 24.72 ± 0.22 | 23.74 ± 0.04 | 23.16 ± 0.08 | |
| 2026-12-07 | 25.13 ± 0.24 | 23.65 ± 0.05 | 23.06 ± 0.02 | 23.23 ± 0.07 |
| 2026-12-08 | 2 sigma | 23.75 ± 0.04 | 23.10 ± 0.02 | 23.33 ± 0.05 |
| 2026-12-09 | | | 23.15 ± 0.07 | |

- Errors in this table are formal. The u band gives no detection (3 sigma limits AB 25.0 to 25.4 on 2026-12-07 to 12-09). The i flux is steady within 10 percent over the four dates (1970 ± 144, 2170 ± 33, 2081 ± 37, 1994 ± 124 nJy). The g values scatter more than their errors on 2026-12-08.
- The broker serves no measurement at this position before 2026-12-06 (its forced photometry starts with the first alert), so the Rubin record does not date the rise; the Roman limit of 2026-11-12 does.
- Host catalogues (IRSA, 6 arcsec cones). COSMOS2020 Classic: 1030588 at 2.33 arcsec (i = 26.1, photometric redshift 0.78, 68 percent interval 0.54 to 3.86) and 1032564 at 2.64 arcsec (i = 25.6, H = 23.2, photometric redshift 0.92, 0.84 to 0.98). COSMOS2020 Farmer: 364057 at 2.34 arcsec (photometric redshift 0.93, 0.84 to 1.01). COSMOS2015: 723063 at 2.59 arcsec (0.93, 0.80 to 1.01). NED lists a galaxy COSMOS 2016060 at 1.09 arcsec with a photometric redshift of 1.02; no object of the four IRSA catalogues corresponds to it. The edge-on galaxy 3.7 arcsec to the north-east is COSMOS2020 1038321 (i = 20.9; NED spectroscopic redshift 0.7583 under the name WISEA J095945.96+022344.6; a VLA 3 GHz source). No DEIMOS redshift and no Chandra source within 6 arcsec.
- Milky Way reddening at the position is E(B-V) = 0.016 (IRSA dust service); no correction is applied.
- No Roman prism or grism exposure contains the position (26,729 dispersed detector-exposures searched).

## Inferred
- **Extragalactic transient.** A stationary point source that rises by more than 2.7 magnitudes in 26 days, stays steady for three days, and has no counterpart to AB 26 beforehand is most simply a supernova or another extragalactic transient. No redshift is measured.
- **Luminosity.** At redshift 1.0 the gained F062 flux corresponds to absolute magnitude -19.5 at a rest wavelength of 0.31 micron; at 0.758, the redshift of the edge-on galaxy, to -18.9 at 0.35 micron (27 kpc from that galaxy in projection).
- **Template check, Roman only.** With the two Roman fluxes and the two limits, supernova templates fit as Type Ia at redshift 0.4 to 1.0, Type IIn at 0.3 to 0.6 and stripped-envelope types at 0.15 to 0.3, each with a peak luminosity normal for its class; Type II templates do not. Two filters at one date cannot give a class.
- **Template check with the Rubin fluxes.** Adding the Rubin g, r, i and z fluxes of 2026-12-08, only Type Ia templates remain acceptable with a normal luminosity: redshift 0.85 or 1.0 on the grid, within about four rest-frame days of maximum, peak absolute B magnitude -19.8 to -20.1. Redshift 0.73 to 0.76 is marginally rejected (chi-square 13 to 16 against a threshold of 12.6 for 6 degrees of freedom). This agrees with the steady Rubin fluxes and with the photometric redshifts of the faint neighbours, but the grid is coarse (0.73, 0.76, 0.85, 1.0, 1.15), one Type Ia template family was used, and superluminous supernovae and tidal disruption events were not tested.
- **Galactic alternatives.** A dwarf nova or a stellar flare would be blue in the optical; the Rubin fluxes are red there (g fainter than r by 1.0 to 1.5 magnitudes) and steady over three days, which a flare is not. Neither is supported.
- **The earlier faint flux.** For a Type Ia supernova at redshift 0.9, 2026-11-12 is about 14 rest-frame days before 2026-12-08, when a few percent of the peak flux is expected. The 71 ± 32 nJy measured in F062 is compatible with that and with no flux.

## Confidence
- A real, stationary new point source on 2026-12-08: high. Two Roman filters, two detectors, three pixel positions, absent 26 days earlier, and independent Rubin detections on four nights. Judgment call.
- Extragalactic: likely, from the colours and the absence of motion and of a counterpart. Not demonstrated.
- Class: supernova candidate, with Type Ia near maximum at redshift 0.85 to 1.0 preferred by a coarse template check. Not confirmed; no spectrum.
- Novelty: limited. The Rubin alert stream has had this source since 2026-12-06. It is not on the Transient Name Server as checked through a mirror, and the broker labels it bogus. What the Roman data add is the non-detection of 2026-11-12, the F158 flux, a position at 0.1 arcsec resolution with no host at it, and independent evidence that the alert object is real.

## Left out
- **The search is catalogue-level, and its cuts were amended after freezing.** The cuts were frozen on 2026-12-11; amendments AM1 to AM5 are dated in the cuts file. One of them, AM1b (a veto on single-pixel spikes by sharpness alone), was made after three hot-pixel pairs in this very field had been inspected, so the search of this field is not blind in that respect. This candidate passes with or without it (catalogue sharpness 0.92 and 0.78, veto at 1.15).
- **The tier it comes from is not clean.** One-filter appearing sources: 7 position-comparisons in the real data against 4 in the scrambled-epoch control and 3 in the same-night split control. The claim rests on the forced photometry and the Rubin alerts, not on the catalogue counts. The other tier-2 positions of the field are not covered here.
- **The search misses most transients in this field.** It missed three of the four LSST transients in this field that change in the Roman data (AT 2026ajoc, AT 2026akgk, AT 2026amau): they sit on or beside resolved hosts and have no catalogue row of their own. No detection efficiency is quoted.
- **One Roman detection date, two filters, no spectrum.** The earlier dates give limits only, and 2026-10-24 gives nothing usable at this position.
- **Rubin photometry is quoted, not measured.** The fluxes are the broker's difference-image values; they assume the Rubin template holds no flux from the source. The alert images were not examined. The alert times are the broker's MJD values, which may be on the TAI scale, 37 seconds ahead of UTC.
- **A hot pixel was removed from the cutouts.** One hot pixel of WFI04 (pixel 3707, 2172; flagged hot and warm) would show as a false second source 2.3 arcsec east on 2026-12-08 in one of the three exposures; hot, warm, cosmic-ray and do-not-use pixels are masked in the stacks. The masked 2026-10-24 exposures are not shown.
- **Pre-event and contemporaneous images not inspected.** MAST lists HST ACS exposures of 2026-11-20 to 11-22 containing the position, between the last Roman non-detection and the Rubin alerts, and JWST NIRCam, HST and Euclid images from earlier years; CFHT MegaPrime exposures of 2026-11-10 to 2026-12-11 are listed by the Canadian archive. None was examined; some may be proprietary.
- **Checks that failed or were not made.** AAVSO VSX refused the scripted query (HTTP 403). VizieR TAP timed out, so the COSMOS catalogues were read at IRSA. ANTARES, the XMM archive and the NOIRLab catalogue service were unavailable; Lasair, the Rubin Science Platform and HSC-SSP need accounts. DESI redshifts were not queried. The Euclid catalogue query returned nothing within 5 arcsec at a neighbouring position where a 21.8 magnitude galaxy lies, so its empty result here is not informative. The Transient Name Server was checked through the Fink mirror, not directly.
- The forced-photometry errors come from random apertures in each cutout; they were not tuned. The four F062 exposures of 2026-11-12 scatter slightly more than their errors (chi-square 5.4 for 3 degrees of freedom).

## Open questions
- Is there a spectrum or a redshift from any follow-up of the Rubin alert?
- What do the HST exposures of 2026-11-20 to 11-22 show at this position?
- Is there a faint host in the JWST or HST images at the position?
- How does the light curve decline in later Roman and Rubin visits?

## Reproduce
Scripts, tables and logs are under `findings/code/roman-j095945p022342-transient/`. `run_cosmos_t.sh` lists the commands in order; they read the public Roman bucket anonymously and query public archives and the ALeRCE broker. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, gwcs, astropy, sncosmo, matplotlib and pillow.
