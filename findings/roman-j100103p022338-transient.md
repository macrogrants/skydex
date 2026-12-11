---
id: roman-j100103p022338-transient
name: Roman J100103.52+022338.9
short_description: New point of light 0.85 arcsec from a z = 0.73 galaxy in COSMOS, absent 26 days before; also in Rubin alerts
claim: 'Candidate supernova in the COSMOS field: a stationary point source 0.85 arcsec south of a galaxy with spectroscopic redshift 0.7285, at AB 24.11 (F062) and 24.50 (F158) in the flux gained by 2026-12-08,
  fainter than AB 26.5 in F062 on 2026-11-12 and than 26.3 on 2026-10-24. The Rubin alert stream holds the same source from 2026-12-06 (39 alerts in r and i over three days, labelled bogus by the broker
  classifier); it is not on the Transient Name Server as checked through a mirror. If at the redshift of the galaxy its absolute magnitude is about -19 (inferred). One Roman date on one detector, two filters,
  no spectrum.'
claim_type: independent detection of an unreported Rubin alert object
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j100103p022338-transient/f062_2026-10-24.webp
    label: 2026-10-24 · F062, mean of 4 exposures (N up, E left)
  - src: findings/assets/roman-j100103p022338-transient/f062_2026-11-12.webp
    label: 2026-11-12 · F062, mean of 4 exposures
  - src: findings/assets/roman-j100103p022338-transient/f062_2026-12-08.webp
    label: 2026-12-08 · F062, mean of 4 exposures
  - src: findings/assets/roman-j100103p022338-transient/f062_diff.webp
    label: F062 · 2026-12-08 minus the earlier dates
  - src: findings/assets/roman-j100103p022338-transient/f158_2026-10-24.webp
    label: 2026-10-24 · F158, mean of 4 exposures
  - src: findings/assets/roman-j100103p022338-transient/f158_2026-11-12.webp
    label: 2026-11-12 · F158, mean of 4 exposures
  - src: findings/assets/roman-j100103p022338-transient/f158_2026-12-08.webp
    label: 2026-12-08 · F158, mean of 4 exposures
  - src: findings/assets/roman-j100103p022338-transient/f158_diff.webp
    label: F158 · 2026-12-08 minus the earlier dates
  cutout_label: Roman WFI, detector WFI02 · one linear stretch per filter · flagged pixels (do-not-use, cosmic-ray, hot, warm) left out · the galaxy 0.85 arcsec to the north has z = 0.7285
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 150.264663
  dec_deg: 2.394148
  epoch_mjd: 61382.12
identifiers:
- Roman program 1049 transient candidate C1049_T08
- ICRS 150.264663 +2.394148
- Rubin diaObject 171303969238286480 (ALeRCE)
summary_rows:
- label: brightness
  value: AB 24.11 ± 0.05 (F062), 24.50 ± 0.10 (F158)
  dim: flux gained by 2026-12-08 02:53 to 03:06 UT; direct F062 24.07 ± 0.03; the F158 aperture also holds galaxy light
- label: before
  value: AB > 26.5 (F062) on 2026-11-12
  dim: 3 sigma; > 26.3 on 2026-10-24; 26.1 and 44.6 days earlier
- label: detections
  value: 2 filters, 1 detector, 8 exposures
  dim: four pixel positions; signal-to-noise 33 (F062) and 11 (F158, gained flux); one Roman date
- label: motion
  value: < 0.3 arcsec/h (Roman, 0.22 h)
  dim: < 0.005 arcsec/h from 38 Rubin alert positions over 3.04 days (2 sigma); ecliptic latitude -9 deg
- label: Rubin alerts
  value: from 2026-12-06 06:55 UT
  dim: 'r 24.0, i 23.5 on 2026-12-08; broker classifier label: bogus (0.44)'
- label: host
  value: galaxy 0.85 arcsec north, z = 0.7285 (zCOSMOS)
  dim: 6 kpc in projection; i = 21.8; photometric redshifts 0.60 to 0.72; association inferred (chance alignment about 0.2 percent)
- label: class
  value: supernova candidate, class not known
  dim: absolute magnitude about -19 at the host redshift; a Type Ia supernova before maximum fits (inferred)
viewer_data:
  export_pill: New source beside a z = 0.73 galaxy on 2026-12-08 · absent 26 days earlier · Rubin alerts from 2026-12-06
  plot:
    mode: spectrum
    x_label: Filter pivot wavelength (micron)
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: 2026-10-24 (WFI02)
      color: '#94a3b8'
      style: points
      points:
      - - 0.62
        - 12.6
        - 37.0
      - - 1.577
        - 247.6
        - 54.3
    - label: 2026-11-12 (WFI02)
      color: '#64748b'
      style: points
      points:
      - - 0.62
        - 36.7
        - 29.9
      - - 1.577
        - 102.1
        - 43.3
    - label: 2026-12-08 (WFI02)
      color: '#dc2626'
      style: points
      points:
      - - 0.62
        - 851.5
        - 26.0
      - - 1.577
        - 733.1
        - 40.7
    - label: 'Rubin difference flux: r, i 2026-12-08; g, z 2026-12-07 (ALeRCE)'
      color: '#2563eb'
      style: points
      points:
      - - 0.48
        - 208.0
        - 90.6
      - - 0.622
        - 875.9
        - 48.5
      - - 0.754
        - 1424.9
        - 43.3
      - - 0.869
        - 1083.3
        - 119.8
reproduce:
  command: sh findings/code/roman-j100103p022338-transient/run_cosmos_t.sh
  files:
  - path: findings/code/roman-j100103p022338-transient/photometry.csv
    label: Forced photometry per date, detector and filter (the plotted Roman points)
  - path: findings/code/roman-j100103p022338-transient/forced_summary.csv
    label: 'Forced photometry per date and filter: fluxes, limits, exposures used'
  - path: findings/code/roman-j100103p022338-transient/forced_gained.csv
    label: Flux gained between the dates in 0.2 and 0.4 arcsec apertures, aperture ratio
  - path: findings/code/roman-j100103p022338-transient/forced_exposures.csv
    label: Forced photometry per exposure with detector, pixel position, flags and centroid
  - path: findings/code/roman-j100103p022338-transient/measure.txt
    label: Time ranges, exposures set aside, per-filter results, motion fit, ecliptic and Galactic coordinates
  - path: findings/code/roman-j100103p022338-transient/stack_centroids.txt
    label: Aperture sums and centroids on the stacked and difference cutouts
  - path: findings/code/roman-j100103p022338-transient/neighbours.txt
    label: Roman catalogue rows at the position and within 3 arcsec, per date
  - path: findings/code/roman-j100103p022338-transient/catalogue_rows_1arcsec.txt
    label: Pipeline catalogue rows within 1 arcsec, per date and filter (both candidates of this field)
  - path: findings/code/roman-j100103p022338-transient/motion_expected.txt
    label: Expected rates of Solar System bodies at this place and date; colour of sunlight in the Roman bandpasses
  - path: findings/code/roman-j100103p022338-transient/motion_expected.csv
    label: The same rates as a table
  - path: findings/code/roman-j100103p022338-transient/rubin.txt
    label: 'Rubin alert object at the position (ALeRCE): dates, positions, drift, fluxes per date and band'
  - path: findings/code/roman-j100103p022338-transient/rubin_nightly.csv
    label: Rubin fluxes per UT date and band
  - path: findings/code/roman-j100103p022338-transient/rubin_alert_detections.csv
    label: The 39 Rubin alert detections with positions
  - path: findings/code/roman-j100103p022338-transient/rubin_alerce_object.json
    label: ALeRCE object record as returned
  - path: findings/code/roman-j100103p022338-transient/rubin_alerce_lightcurve.json
    label: ALeRCE light curve as returned (alerts and forced photometry)
  - path: findings/code/roman-j100103p022338-transient/interp.txt
    label: Absolute magnitudes and supernova-template check, Roman fluxes only
  - path: findings/code/roman-j100103p022338-transient/interp_rubin.txt
    label: The same with the Rubin fluxes of 2026-12-08 added
  - path: findings/code/roman-j100103p022338-transient/sn_grid_Ia_part00.csv
    label: Supernova-template grid, Roman only, Type Ia, part 1
  - path: findings/code/roman-j100103p022338-transient/sn_grid_II_part00.csv
    label: Supernova-template grid, Roman only, Type II, part 1
  - path: findings/code/roman-j100103p022338-transient/sn_grid_II_part01.csv
    label: Supernova-template grid, Roman only, Type II, part 2
  - path: findings/code/roman-j100103p022338-transient/sn_grid_IIn_part00.csv
    label: Supernova-template grid, Roman only, Type IIn, part 1
  - path: findings/code/roman-j100103p022338-transient/sn_grid_SE_part00.csv
    label: Supernova-template grid, Roman only, stripped-envelope types, part 1
  - path: findings/code/roman-j100103p022338-transient/sn_grid_SE_part01.csv
    label: Supernova-template grid, Roman only, stripped-envelope types, part 2
  - path: findings/code/roman-j100103p022338-transient/sn_grid_rubin_Ia_part00.csv
    label: Supernova-template grid, Roman and Rubin, Type Ia, part 1
  - path: findings/code/roman-j100103p022338-transient/sn_grid_rubin_II_part00.csv
    label: Supernova-template grid, Roman and Rubin, Type II, part 1
  - path: findings/code/roman-j100103p022338-transient/sn_grid_rubin_II_part01.csv
    label: Supernova-template grid, Roman and Rubin, Type II, part 2
  - path: findings/code/roman-j100103p022338-transient/sn_grid_rubin_IIn_part00.csv
    label: Supernova-template grid, Roman and Rubin, Type IIn, part 1
  - path: findings/code/roman-j100103p022338-transient/sn_grid_rubin_SE_part00.csv
    label: Supernova-template grid, Roman and Rubin, stripped-envelope types, part 1
  - path: findings/code/roman-j100103p022338-transient/sn_grid_rubin_SE_part01.csv
    label: Supernova-template grid, Roman and Rubin, stripped-envelope types, part 2
  - path: findings/code/roman-j100103p022338-transient/host.json
    label: COSMOS2020, COSMOS2015, DEIMOS, Chandra and VLA catalogue cones (IRSA), NED cone and dust value, both candidates
  - path: findings/code/roman-j100103p022338-transient/xmatch.json
    label: SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls, both candidates
  - path: findings/code/roman-j100103p022338-transient/archive_summary.csv
    label: Which public archives and alert brokers cover the position, with control results
  - path: findings/code/roman-j100103p022338-transient/spec_coverage_summary.csv
    label: Roman prism and grism exposures containing the position (none)
  - path: findings/code/roman-j100103p022338-transient/tns_mirror_cone.txt
    label: Transient Name Server check through the Fink mirror, with the control
  - path: findings/code/roman-j100103p022338-transient/skydex_match.txt
    label: Skydex index check
  - path: findings/code/roman-j100103p022338-transient/cutflow_T_cosmos1049.csv
    label: Real versus scrambled-epoch and same-night control counts at each cut, program 1049
  - path: findings/code/roman-j100103p022338-transient/amend_counts_cosmos1049.csv
    label: Counts after the dated amendments
  - path: findings/code/roman-j100103p022338-transient/cat_candidates_cosmos1049.csv
    label: Catalogue-level candidate list of the field
  - path: findings/code/roman-j100103p022338-transient/CUTS_v2_2026-12-11.txt
    label: Cuts frozen before unblinding, with dated amendments
  - path: findings/code/roman-j100103p022338-transient/CUTS_v2_2026-12-11.json
    label: The same cuts as read by the code
  - path: findings/code/roman-j100103p022338-transient/run_cosmos_t.sh
    label: Command sequence
  - path: findings/code/roman-j100103p022338-transient/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-j100103p022338-transient/body.md
    label: Text of this entry
  - path: findings/code/roman-j100103p022338-transient/t2lib.py
    label: Shared helpers
  - path: findings/code/roman-j100103p022338-transient/fields2.py
    label: Field definitions
  - path: findings/code/roman-j100103p022338-transient/calio.py
    label: Range reads of calibrated images
  - path: findings/code/roman-j100103p022338-transient/s3util.py
    label: Public bucket access
  - path: findings/code/roman-j100103p022338-transient/03_fetch_catalogs.py
    label: Download per-exposure catalogues
  - path: findings/code/roman-j100103p022338-transient/04b_gaia.py
    label: Gaia stars for vetoes
  - path: findings/code/roman-j100103p022338-transient/05_search.py
    label: Appear/disappear and flux-change selection with controls
  - path: findings/code/roman-j100103p022338-transient/07_post.py
    label: Frozen cuts and cut flow
  - path: findings/code/roman-j100103p022338-transient/07b_amend.py
    label: Dated amendments
  - path: findings/code/roman-j100103p022338-transient/10_list.py
    label: Candidate list
  - path: findings/code/roman-j100103p022338-transient/09_cand_rows.py
    label: Catalogue rows at a position
  - path: findings/code/roman-j100103p022338-transient/cls_cover.py
    label: Exposures covering a position
  - path: findings/code/roman-j100103p022338-transient/cls_lightcurve.py
    label: Forced photometry on calibrated images
  - path: findings/code/roman-j100103p022338-transient/cls_measure.py
    label: Aperture measurement and calibration
  - path: findings/code/roman-j100103p022338-transient/cos_measure.py
    label: Per-date results, gained flux, aperture ratio, motion
  - path: findings/code/roman-j100103p022338-transient/cos_assets.py
    label: Stacks, difference stacks and cutouts
  - path: findings/code/roman-j100103p022338-transient/cos_host.py
    label: Host-catalogue and extinction queries
  - path: findings/code/roman-j100103p022338-transient/cos_neighbours.py
    label: Roman catalogue neighbourhood
  - path: findings/code/roman-j100103p022338-transient/cos_motion.py
    label: Expected Solar System rates and solar colour
  - path: findings/code/roman-j100103p022338-transient/cos_rubin.py
    label: Rubin alert records from ALeRCE
  - path: findings/code/roman-j100103p022338-transient/cos_interp.py
    label: Supernova-template checks
  - path: findings/code/roman-j100103p022338-transient/cls_fit.py
    label: Template classes and luminosity ranges used by cos_interp.py
  - path: findings/code/roman-j100103p022338-transient/12_crossmatch.py
    label: Catalogue cross-matches
  - path: findings/code/roman-j100103p022338-transient/spec_coverage.py
    label: Dispersed-exposure coverage
  - path: findings/code/roman-j100103p022338-transient/tns_mirror.py
    label: Cone search of the Fink copy of the Transient Name Server catalogue
  - path: findings/code/roman-j100103p022338-transient/coverage.py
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
  - 'Rubin alert brokers (2026-12-11 23:08 to 23:16 UT): ALeRCE lists one Rubin object within 5 arcsec, diaObject 171303969238286480, 0.07 arcsec from the Roman position, 39 alert detections from 2026-12-06
    06:55:07 to 2026-12-09 07:49:13 UT in r and i, broker stamp-classifier label bogus (probability 0.44). The Fink broker returns no Rubin alert within 5 arcsec (its control passed). The source is therefore
    already public in the Rubin alert stream, two days before the Roman date'
  - 'Transient Name Server, through the public copy held by the Fink broker (2026-12-11 22:43 UT; 82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at
    0.03 arcsec): nothing within 60 arcsec; within 300 arcsec AT 2026ejm (127 arcsec, 2026-02-25) and AT 2026ajoc (299 arcsec, Rubin, 2026-11-11), neither this source. The copy holds 2,745 objects reported
    by Rubin in 2026 (71 with discovery dates from 2026-12-06 on); none carries this diaObject number. The Transient Name Server itself refuses scripted requests and was not queried'
  - 'SIMBAD and NED (2026-12-11 22:43 to 22:50 UT): the galaxy 0.8 to 0.9 arcsec north (COSMOS2015 722944; zCOSMOS 830919, spectroscopic redshift 0.7285); a second zCOSMOS entry 2.5 arcsec away (z = 0.796,
    listed as a galaxy pair) and a galaxy with photometric redshift 2.44 at 2.1 arcsec; nothing at the position. Gaia DR3 (5 arcsec): none. CatWISE, Legacy Surveys DR10 and Pan-STARRS: the same galaxy only'
  - 'COSMOS2020 (Classic and Farmer), COSMOS2015, DEIMOS 10k redshifts, Chandra COSMOS-Legacy and VLA 3 GHz catalogues at IRSA (6 arcsec cones, 2026-12-11 22:52 UT): the host galaxy at 0.8 arcsec; no X-ray
    and no radio source; no DEIMOS redshift'
  - 'ZTF alerts (ALeRCE, Fink), Chandra Source Catalog 2, eROSITA-DE DR1: none'
  - 'Solar System (2026-12-08 03:00 UT): JPL SB-ident from the spacecraft position, 24 known objects within 0.25 deg, nearest 254 arcsec away; MPChecker (geocentric, 30 arcmin, V < 26): 75 objects, nearest
    285 arcsec; MPC isolated tracklets within 0.6 deg and 3 days: none; SkyBoT: nearest 284 arcsec. The source is stationary over three days in the Rubin alerts in any case'
  - 'Skydex position index (commit f61701e, 438 findings, 2026-12-11 22:42 UT): no entry within 30 arcsec; the moving object roman-cosmos-distant-object-ct1 was about 170 arcsec away on that night'
  - 'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query); ANTARES (HTTP 500); Lasair and the Rubin Science Platform (accounts needed); XMM archive (down); VizieR TAP (connection timed out; the COSMOS
    catalogues were read at IRSA instead); NOIRLab catalogue service (database error); DESI redshifts; HSC-SSP (account needed); the confidence class of the zCOSMOS redshift; Gemini and CFHT exposures of
    2026-11 and all other pre-event and contemporaneous images listed by the archives (not inspected)'
  result: Not on the Transient Name Server as checked through the mirror, and no catalogued source at the position other than the neighbouring galaxy. The same source is in the public Rubin alert stream
    from 2026-12-06, labelled bogus by the ALeRCE classifier. Queries were validated on known objects.
reported_to: not yet
---

## Evidence
- **How it was found.** A catalogue-level appear/disappear comparison of the per-exposure catalogues of Roman program 1049 (COSMOS field; 2026-10-24, 2026-11-12, 2026-12-08; filters F062 and F158), with cuts frozen on 2026-12-11 before any field was unblinded and later amendments dated. This source is in the second tier of that list: it appears between 2026-11-12 and 2026-12-08 in F062 only. In F158 the pipeline catalogue has no separate row for it, because it is blended with the galaxy 0.85 arcsec away. It was then measured on the calibrated images, which is the evidence used here.
- **Two filters, four pixel positions, one detector.** Forced 0.2 arcsec aperture photometry on 2026-12-08 (02:53:30 to 03:06:26 UT, eight 60 s exposures, all on detector WFI02 at four pixel positions about 1,900 pixels apart) gives 852 ± 26 nJy in F062 (signal-to-noise 33) and 733 ± 41 nJy in F158. Each of the four F062 exposures detects it at signal-to-noise 14 to 19. No exposure has a do-not-use or cosmic-ray flag in the aperture.
- **Absent 26 and 45 days earlier.** The same photometry gives 13 ± 37 nJy (2026-10-24, 10:48 to 11:02 UT) and 37 ± 30 nJy (2026-11-12, 01:02 to 01:22 UT) in F062, 3 sigma limits of AB 26.29 and 26.52; four F062 exposures per date on the same detector. In F158 the aperture holds light of the neighbouring galaxy on every date (248 ± 54 and 102 ± 43 nJy before, 733 ± 41 nJy on 2026-12-08), so the new source is measured there as the flux gained: 574 ± 53 nJy, 10.8 sigma.
- **It rose by more than 2.4 magnitudes in F062 in 26.1 days.**
- **It does not move.** The Roman visit is short (0.22 hours). The F158 centroid is pulled 0.03 arcsec towards the galaxy, so the rate was fitted with a free offset between the filters: (+0.00 ± 0.11, +0.06 ± 0.12) arcsec per hour east and north, a 2 sigma limit of 0.30 arcsec per hour. Computed for circular orbits at this place and date (9 degrees from the ecliptic), that excludes 3 to 9.8 au and 13.3 to 100 au but not a body near its stationary point at 9.8 to 13.3 au (at most 2.4 percent of orbit orientations) or one beyond 100 au. The Rubin alert positions close the question: 38 detections over 3.04 days give a drift of (+0.0019 ± 0.0012, -0.0001 ± 0.0011) arcsec per hour, below 0.0052 arcsec per hour at 2 sigma. That excludes a Solar System object. In the difference of the stacked images the F062 and F158 centroids agree within 0.015 arcsec.
- **Point-like.** The flux gained between the dates is the same in a 0.4 arcsec aperture as in a 0.2 arcsec one after the stellar aperture corrections (ratio 1.01 ± 0.10 in F062, 0.99 ± 0.18 in F158). The F062 catalogue rows have a width of 0.27 arcsec and are not flagged as extended.
- **Rubin saw it independently.** The public ALeRCE broker lists Rubin alert object 171303969238286480 at 0.07 arcsec from the Roman position: 39 alert detections (9 in r, 30 in i) from 2026-12-06 06:55:07 to 2026-12-09 07:49:13 UT, the first at 997 ± 155 nJy in r. The Rubin r magnitude on 2026-12-08 (24.04) matches the Roman F062 magnitude four hours earlier (24.07). The broker's image classifier labels the object bogus (probability 0.44); the Roman detection at four pixel positions shows that it is real.
- **Where it is.** 0.85 arcsec south of the centre of a galaxy with a zCOSMOS spectroscopic redshift of 0.7285 (i = 21.8).

## Measured
Roman forced aperture photometry, means over the four exposures of each date and filter (nJy; AB limits are 3 sigma). "Gained" is the 2026-12-08 flux minus the mean of the two earlier dates in the same aperture:

| Filter | 2026-10-24 | 2026-11-12 | 2026-12-08 | Gained (nJy) | Gained (AB) |
|---|---|---|---|---|---|
| F062 | 13 ± 37 (> 26.29) | 37 ± 30 (> 26.52) | 852 ± 26 (24.07 ± 0.03) | 824 ± 35 | 24.11 ± 0.05 |
| F158 | 248 ± 54 | 102 ± 43 | 733 ± 41 | 574 ± 53 | 24.50 ± 0.10 |

- All 24 detector-exposures covering the position were measured; none was set aside. One exposure per filter on 2026-12-08 has a do-not-use pixel between 0.2 and 0.4 arcsec from the position and an "other bad pixel" flag inside the aperture; its fluxes (955 ± 51 nJy in F062, 597 ± 81 nJy in F158) are within the range of the others.
- The exposures scatter more than their errors: chi-square 11.1 for 3 degrees of freedom in F062 on 2026-12-08 (837, 891, 955 and 719 nJy, each ± 52) and 12.1 for 7 on the two earlier dates together, where the two pixel positions at low detector row give 100 to 180 nJy more than the two at high row. With the errors scaled by that scatter the gained F062 flux is 824 ± 59 nJy (14 sigma) and the limit before is AB 26.5.
- Colour of the gained flux: F062 - F158 = -0.39 ± 0.11 AB. Sunlight in the same bandpasses has -0.00 (CALSPEC solar reference spectrum).
- Rubin difference-image fluxes at the position, from the forced photometry served by ALeRCE (weighted means per UT date, formal errors; not re-measured by us). The broker's forced photometry starts on 2026-12-07; the 2026-12-06 value is the single alert of that night:

| UT date | g | r | i | z |
|---|---|---|---|---|
| 2026-12-06 | | 23.90 ± 0.17 | | |
| 2026-12-07 | 25.60 ± 0.32 | 24.26 ± 0.08 | 23.63 ± 0.03 | 23.81 ± 0.12 |
| 2026-12-08 | | 24.04 ± 0.06 | 23.52 ± 0.03 | |
| 2026-12-09 | | | 23.59 ± 0.10 | |

- One of the 86 i-band measurements of 2026-12-07 (224,570 nJy) was left out as an artefact. The u band gives no detection (3 sigma limits AB 25.1 to 25.3). The r and i fluxes of 2026-12-08 are 22 and 11 percent above those of 2026-12-07 (2.2 and 2.6 sigma).
- The broker serves no measurement at this position before 2026-12-06, so the Rubin record does not date the rise; the Roman limits of 2026-10-24 and 2026-11-12 do.
- Host. COSMOS2020 Classic 1032960, 0.82 arcsec away at position angle 4 degrees: r = 22.79, i = 21.77, J = 20.91, H = 20.58, Ks = 20.26; photometric redshift 0.60 (0.59 to 0.61, LePhare) or 0.72 (0.70 to 0.72, EAZY); stellar mass 10^10.4 solar masses. COSMOS2015 722944: photometric redshift 0.66 (0.65 to 0.67). NED: zCOSMOS 830919, spectroscopic redshift 0.7285; the zCOSMOS-bright DR3 table at IRSA lists the target 0.77 arcsec north of the source. The Roman catalogues list the galaxy as an extended source 0.85 arcsec to the north on all three dates (F158 Kron magnitude 20.7). No DEIMOS redshift, no Chandra source and no VLA 3 GHz source within 6 arcsec.
- Other neighbours: a faint source 2.1 to 2.2 arcsec to the south-west (COSMOS2020 1030075, i = 25.2, discordant photometric redshifts 0.07 and 2.3; F158 AB 24.3 in the Roman catalogues on all dates) and a second zCOSMOS entry 2.5 arcsec away (z = 0.796).
- At redshift 0.7285 one arcsecond is 7.3 kpc, so the projected offset from the galaxy centre is 6 kpc.
- Milky Way reddening at the position is E(B-V) = 0.016 (IRSA dust service); no correction is applied.
- No Roman prism or grism exposure contains the position (26,729 dispersed detector-exposures searched).

## Inferred
- **Associated with the galaxy.** In COSMOS2020 the density of galaxies with i < 21.8 around this field is 1.0 per thousand square arcseconds, so a random position lies within 0.85 arcsec of one 0.2 percent of the time. The source is taken to be in the galaxy at redshift 0.7285; this is not demonstrated. The photometric redshifts of the galaxy (0.60 to 0.72) differ from the spectroscopic value, and the confidence class of the zCOSMOS redshift was not retrieved.
- **Luminosity.** At redshift 0.7285 the gained fluxes correspond to absolute magnitude -18.6 at a rest wavelength of 0.36 micron (F062) and -18.2 at 0.91 micron (F158); the Rubin i flux of 2026-12-08, close to rest-frame B, gives about -19.1. That is the range of normal supernovae.
- **Template check, Roman only.** With the two Roman fluxes and the limits, supernova templates of every class tried (Type Ia, II, IIn, stripped-envelope) fit at the host redshift with a peak luminosity normal for the class. Two filters at one date cannot give a class.
- **Template check with the Rubin fluxes.** Adding the Rubin g, r, i and z fluxes, the acceptable fits at redshift 0.7285 are a Type Ia supernova 1 to 12 rest-frame days before maximum (peak absolute B magnitude -19.1 to -20.0) and one stripped-envelope template near maximum at -19.2, which is luminous for that class. Type II and IIn templates do not fit with a normal luminosity. A rising flux in the Rubin data would agree with the pre-maximum Type Ia fits. The template set is small, the Rubin fluxes are taken from two different dates, and superluminous supernovae and tidal disruption events were not tested.
- **Galactic alternatives.** A dwarf nova or a stellar flare would be blue in the optical; the Rubin fluxes are red there (g fainter than r by 1.3 magnitudes) and last at least three days. Together with the position beside a galaxy, neither is supported.
- **Not a brightening of the galaxy nucleus.** The source is 0.85 arcsec from the galaxy centre and point-like, and the galaxy has no X-ray or radio counterpart in the COSMOS catalogues.

## Confidence
- A real, stationary new point source on 2026-12-08: high. Two Roman filters and four pixel positions, though on a single detector, absent on two earlier dates, and independent Rubin detections on four nights. Judgment call.
- In the galaxy at redshift 0.7285: likely, from the 0.85 arcsec offset. Not demonstrated.
- Class: supernova candidate; a Type Ia supernova before maximum is the best fit of a coarse template check. Not confirmed; no spectrum.
- Novelty: limited. The Rubin alert stream has had this source since 2026-12-06. It is not on the Transient Name Server as checked through a mirror, and the broker labels it bogus. What the Roman data add is the non-detections of 2026-10-24 and 2026-11-12, the F158 flux, a position at 0.1 arcsec resolution that separates the source from the galaxy centre, and independent evidence that the alert object is real.

## Left out
- **The search is catalogue-level, and its cuts were amended after freezing.** The cuts were frozen on 2026-12-11; amendments AM1 to AM5 are dated in the cuts file. One of them, AM1b (a veto on single-pixel spikes by sharpness alone), was made after three hot-pixel pairs in this very field had been inspected, so the search of this field is not blind in that respect. This candidate passes with or without it (catalogue sharpness 0.86, veto at 1.15).
- **The tier it comes from is not clean.** One-filter appearing sources: 7 position-comparisons in the real data against 4 in the scrambled-epoch control and 3 in the same-night split control. The claim rests on the forced photometry and the Rubin alerts, not on the catalogue counts. The other tier-2 positions of the field are not covered here.
- **The search misses most transients in this field.** It missed three of the four LSST transients in this field that change in the Roman data (AT 2026ajoc, AT 2026akgk, AT 2026amau): they sit on or beside resolved hosts and have no catalogue row of their own. This source was caught only because it is far enough from its host to get its own F062 row. No detection efficiency is quoted.
- **One Roman detection date, two filters, one detector, no spectrum.** All exposures of this position fall on WFI02. A detector artefact is made unlikely by the four pixel positions and by the Rubin detections, not by a second detector.
- **Galaxy light in the F158 aperture.** The F158 flux before the event differs between the two earlier dates by 145 ± 69 nJy, which shows the size of the systematic error from the galaxy at the dither positions used. The gained F158 flux carries that uncertainty in addition to the error quoted.
- **Rubin photometry is quoted, not measured.** The fluxes are the broker's difference-image values; they assume the Rubin template holds no flux from the source. The alert images were not examined. The alert times are the broker's MJD values, which may be on the TAI scale, 37 seconds ahead of UTC. The Rubin positions lie 0.06 arcsec west of the Roman one on average, which was not investigated.
- **Pre-event and contemporaneous images not inspected.** The archives list Gemini GMOS-N exposures of 2026-11-19 and CFHT MegaPrime exposures of 2026-11-10 to 2026-12-11 containing the position, and HST, JWST NIRCam and Euclid images from earlier years; MAST also lists one JWST NIRSpec observation whose footprint contains it. None was examined; some may be proprietary.
- **Checks that failed or were not made.** AAVSO VSX refused the scripted query (HTTP 403). VizieR TAP timed out, so the COSMOS catalogues were read at IRSA. ANTARES, the XMM archive and the NOIRLab catalogue service were unavailable; Lasair, the Rubin Science Platform and HSC-SSP need accounts. DESI redshifts were not queried. The Euclid catalogue query returned nothing within 5 arcsec although the galaxy lies there, so it is not informative. The Transient Name Server was checked through the Fink mirror, not directly.
- The forced-photometry errors come from random apertures in each cutout; they were not tuned.

## Open questions
- Is there a spectrum or a redshift of the transient from any follow-up of the Rubin alert?
- Do later Roman and Rubin visits show a maximum and a decline, and with what colours?
- What do the Gemini and CFHT exposures of November 2026 show at this position?
- What is the confidence class of the zCOSMOS redshift of the galaxy?

## Reproduce
Scripts, tables and logs are under `findings/code/roman-j100103p022338-transient/`. `run_cosmos_t.sh` lists the commands in order; they read the public Roman bucket anonymously and query public archives and the ALeRCE broker. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, gwcs, astropy, sncosmo, matplotlib and pillow.
