---
id: roman-j092338-265538-transient
name: Roman J092338.80+265538.6
short_description: Point of light on a faint galaxy that tripled in brightness in 8 days in Roman images; supernova candidate
claim: 'Rising source on a galaxy, a transient candidate: a stationary point source whose flux in a 0.2 arcsec aperture rose from 825 ± 15 to 2573 ± 15 nJy in F062 between 2026-10-24 and 2026-11-01 (gained
  flux AB 23.29 ± 0.01, detected in seven Roman WFI filters, on two detectors), 1.13 arcsec from the centre of SDSS J092338.83+265537.7 (photometric redshift 0.47 ± 0.08, no spectroscopic redshift); compact
  blue light was already present at the position on the first date; consistent with a supernova before maximum (absolute magnitude -18.4 at that redshift); one night after the rise, no spectrum.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j092338-265538-transient/f062_before.webp
    label: 2026-10-24 · F062, mean of 2 exposures (N up, E left)
  - src: findings/assets/roman-j092338-265538-transient/f062_after_a.webp
    label: 2026-11-01 · F062, detector WFI01, mean of 2 exposures
  - src: findings/assets/roman-j092338-265538-transient/f062_after_b.webp
    label: 2026-11-01 10:58 UT · F062, detector WFI10 (near its edge)
  - src: findings/assets/roman-j092338-265538-transient/f062_diff.webp
    label: F062 · 2026-11-01 minus 2026-10-24
  - src: findings/assets/roman-j092338-265538-transient/f158_before.webp
    label: 2026-10-24 · F158, mean of 2 exposures
  - src: findings/assets/roman-j092338-265538-transient/f158_diff.webp
    label: F158 · 2026-11-01 minus 2026-10-24
  cutout_label: Roman WFI · one linear stretch per filter · do-not-use, dead and hot pixels and the area off the detector left out (white) · the candidate is at the centre, the galaxy centre 1.1" to the
    south-south-east
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 140.911679
  dec_deg: 26.927392
  epoch_mjd: 61345.49
identifiers:
- Roman program 1020 transient candidate C1020_T14
- ICRS 140.911679 +26.927392
- on SDSS J092338.83+265537.7 (WISEA J092338.80+265537.4)
summary_rows:
- label: flux gained
  value: AB 23.29 ± 0.01 (F062)
  dim: 23.52 (F087), 23.81 (F106), 24.20 (F129), 24.64 (F158), 25.00 (F184), 25.50 (F213); 2026-11-01 minus 2026-10-24
- label: rise
  value: 825 to 2573 nJy in F062 in 7.7 days
  dim: factor 3.1 in a 0.2 arcsec aperture that includes galaxy light; present at both dates
- label: detections
  value: 7 filters, 2 detectors, 3 detector positions
  dim: gained flux at signal-to-noise 83 (F062) to 3.1 (F213); one night after the rise
- label: motion
  value: < 0.010 arcsec/h
  dim: 2 sigma, 21 exposures over 2.7 h; ecliptic latitude +11 deg, 84 deg from the Sun
- label: host
  value: SDSS J092338.83+265537.7, 1.13 arcsec from its centre
  dim: photometric redshift 0.466 ± 0.094 (SDSS), 0.467 ± 0.075 (Legacy Surveys); no spectroscopic redshift; 6.6 kpc at 0.467
- label: class
  value: supernova candidate
  dim: absolute magnitude -18.4 at redshift 0.467 (inferred); Type Ia before maximum fits best; type not determined
viewer_data:
  export_pill: Rising point source on a galaxy · seven Roman filters, two detectors · 2026-10-24 to 2026-11-01
  plot:
    mode: spectrum
    x_label: Filter pivot wavelength (micron)
    y_label: Forced aperture flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: 2026-10-24 (WFI01, x 1600 y 1500)
      color: '#94a3b8'
      style: points
      points:
      - - 0.62
        - 862.8
        - 22.0
      - - 0.869
        - 1016.1
        - 29.7
      - - 1.06
        - 896.7
        - 26.6
      - - 1.293
        - 968.1
        - 31.0
      - - 1.577
        - 941.8
        - 32.1
      - - 1.842
        - 962.1
        - 44.8
      - - 2.125
        - 935.4
        - 78.1
    - label: 2026-10-24 (WFI01, x 1600 y 3400)
      color: '#64748b'
      style: points
      points:
      - - 0.62
        - 791.9
        - 20.7
      - - 0.869
        - 967.1
        - 29.5
      - - 1.06
        - 836.0
        - 27.1
      - - 1.293
        - 903.1
        - 30.8
      - - 1.577
        - 898.9
        - 32.8
      - - 1.842
        - 904.9
        - 45.7
      - - 2.125
        - 822.3
        - 79.3
    - label: 2026-11-01 (WFI01, x 1500 y 1500)
      color: '#dc2626'
      style: points
      points:
      - - 0.62
        - 2623.0
        - 25.5
      - - 0.869
        - 2434.0
        - 24.3
      - - 1.06
        - 1963.3
        - 28.6
      - - 1.293
        - 1697.9
        - 27.4
      - - 1.577
        - 1382.0
        - 32.2
      - - 1.842
        - 1248.8
        - 50.0
      - - 2.125
        - 1171.7
        - 81.2
    - label: 2026-11-01 (WFI01, x 1500 y 3400)
      color: '#ea580c'
      style: points
      points:
      - - 0.62
        - 2476.3
        - 25.6
      - - 0.869
        - 2361.6
        - 24.3
      - - 1.06
        - 1904.1
        - 29.0
      - - 1.293
        - 1633.5
        - 27.6
      - - 1.577
        - 1442.5
        - 32.7
      - - 1.842
        - 1320.2
        - 49.9
      - - 2.125
        - 1068.8
        - 82.1
    - label: 2026-11-01 (WFI10, x 4100 y 1500)
      color: '#b45309'
      style: points
      points:
      - - 0.62
        - 2618.5
        - 25.5
      - - 0.869
        - 2417.1
        - 24.3
      - - 1.06
        - 1986.4
        - 28.7
      - - 1.293
        - 1757.3
        - 27.5
      - - 1.577
        - 1458.3
        - 32.7
      - - 1.842
        - 1320.4
        - 50.1
      - - 2.125
        - 1085.4
        - 81.8
reproduce:
  command: sh findings/code/roman-j092338-265538-transient/run_c1020_t14.sh
  files:
  - path: findings/code/roman-j092338-265538-transient/photometry.csv
    label: Forced photometry per date, detector position and filter (the plotted points)
  - path: findings/code/roman-j092338-265538-transient/forced_summary.csv
    label: 'Forced photometry per date and filter: limits, direct and gained flux, per-position fluxes, aperture ratio'
  - path: findings/code/roman-j092338-265538-transient/forced_exposures.csv
    label: Forced photometry per exposure with detector, pixel position, flags and centroid
  - path: findings/code/roman-j092338-265538-transient/measure.txt
    label: Time ranges, per-filter and per-position results, motion limit, ecliptic and Galactic coordinates
  - path: findings/code/roman-j092338-265538-transient/motion.json
    label: Motion fit
  - path: findings/code/roman-j092338-265538-transient/pixels.txt
    label: Pixels and flags around the position, exposure by exposure
  - path: findings/code/roman-j092338-265538-transient/pixels.csv
    label: Aperture sums on all, unflagged and flagged pixels
  - path: findings/code/roman-j092338-265538-transient/neighbours.txt
    label: Pipeline catalogue rows at and around the position
  - path: findings/code/roman-j092338-265538-transient/mirror.txt
    label: Galaxy light at three other points at the same distance from the galaxy centre
  - path: findings/code/roman-j092338-265538-transient/mirror.csv
    label: The same, per exposure
  - path: findings/code/roman-j092338-265538-transient/sso_rates.txt
    label: Rates a Solar System object would show at this position and time; solar colours
  - path: findings/code/roman-j092338-265538-transient/interp.txt
    label: Blackbody fit, absolute magnitudes at the photometric redshift, supernova-template check
  - path: findings/code/roman-j092338-265538-transient/sn_grid_Ia.csv
    label: Supernova-template grid behind interp.txt, Type Ia
  - path: findings/code/roman-j092338-265538-transient/sn_grid_II.csv
    label: The same, Type II
  - path: findings/code/roman-j092338-265538-transient/sn_grid_IIn.csv
    label: The same, Type IIn
  - path: findings/code/roman-j092338-265538-transient/sn_grid_SE.csv
    label: The same, stripped-envelope types
  - path: findings/code/roman-j092338-265538-transient/host.json
    label: NED, SIMBAD and dust-service queries (the VizieR TAP and Data Lab steps failed and are recorded as such)
  - path: findings/code/roman-j092338-265538-transient/host2.json
    label: SDSS DR16, Legacy Surveys photometric-redshift and DESI DR1 queries with controls
  - path: findings/code/roman-j092338-265538-transient/xmatch.json
    label: SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls
  - path: findings/code/roman-j092338-265538-transient/ztf_alerce.json
    label: ALeRCE cone searches for ZTF alert objects with a control, and the record of ZTF22acahksl
  - path: findings/code/roman-j092338-265538-transient/archive_summary.csv
    label: Which public archives cover the position, with control results
  - path: findings/code/roman-j092338-265538-transient/archive_coverage_irsa_images.csv
    label: 'Every archive row found: IRSA image search'
  - path: findings/code/roman-j092338-265538-transient/archive_coverage_ztf_a.csv
    label: 'Every archive row found: ZTF public exposures, first half'
  - path: findings/code/roman-j092338-265538-transient/archive_coverage_ztf_b.csv
    label: The same, second half
  - path: findings/code/roman-j092338-265538-transient/archive_coverage_other.csv
    label: 'Every archive row found: all other archives'
  - path: findings/code/roman-j092338-265538-transient/spec_coverage.csv
    label: Roman prism and grism exposures containing the position (none)
  - path: findings/code/roman-j092338-265538-transient/tns_mirror_cone.txt
    label: Transient Name Server check through the Fink mirror, with the control
  - path: findings/code/roman-j092338-265538-transient/skydex_match.txt
    label: Skydex index check
  - path: findings/code/roman-j092338-265538-transient/cutflow_T_c1020.csv
    label: Real versus scrambled-epoch and same-night control counts at each cut, program 1020
  - path: findings/code/roman-j092338-265538-transient/amend_counts_c1020.csv
    label: Counts after the dated amendments
  - path: findings/code/roman-j092338-265538-transient/cat_candidates_c1020.csv
    label: Catalogue-level candidate list of the field (22 positions)
  - path: findings/code/roman-j092338-265538-transient/CUTS_v2_2026-12-11.txt
    label: Cuts frozen before unblinding, with dated amendments
  - path: findings/code/roman-j092338-265538-transient/CUTS_v2_2026-12-11.json
    label: The same cuts as read by the code
  - path: findings/code/roman-j092338-265538-transient/run_c1020_t14.sh
    label: Command sequence
  - path: findings/code/roman-j092338-265538-transient/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-j092338-265538-transient/t2lib.py
    label: Shared helpers
  - path: findings/code/roman-j092338-265538-transient/fields2.py
    label: Field definitions
  - path: findings/code/roman-j092338-265538-transient/calio.py
    label: Range reads of calibrated images
  - path: findings/code/roman-j092338-265538-transient/s3util.py
    label: Public bucket access
  - path: findings/code/roman-j092338-265538-transient/03_fetch_catalogs.py
    label: Download per-exposure catalogues
  - path: findings/code/roman-j092338-265538-transient/04b_gaia.py
    label: Gaia stars for vetoes
  - path: findings/code/roman-j092338-265538-transient/05_search.py
    label: Appear/disappear and flux-change selection with controls
  - path: findings/code/roman-j092338-265538-transient/07_post.py
    label: Frozen cuts and cut flow
  - path: findings/code/roman-j092338-265538-transient/07b_amend.py
    label: Dated amendments
  - path: findings/code/roman-j092338-265538-transient/10_list.py
    label: Candidate list
  - path: findings/code/roman-j092338-265538-transient/cls_cover.py
    label: Exposures covering a position
  - path: findings/code/roman-j092338-265538-transient/cls_lightcurve.py
    label: Forced photometry on calibrated images
  - path: findings/code/roman-j092338-265538-transient/cls_measure.py
    label: Aperture measurement and calibration
  - path: findings/code/roman-j092338-265538-transient/c1020_measure.py
    label: Per-date, per-position results and motion
  - path: findings/code/roman-j092338-265538-transient/c1020_pixels.py
    label: Pixel and flag check
  - path: findings/code/roman-j092338-265538-transient/c1020_neighbours.py
    label: Neighbourhood
  - path: findings/code/roman-j092338-265538-transient/c1020_mirror.py
    label: Galaxy light at symmetric points
  - path: findings/code/roman-j092338-265538-transient/c1020_host.py
    label: Host and extinction queries
  - path: findings/code/roman-j092338-265538-transient/c1020_host2.py
    label: Redshift catalogues through endpoints that answered
  - path: findings/code/roman-j092338-265538-transient/c1020_sso.py
    label: Solar System rates and solar colours
  - path: findings/code/roman-j092338-265538-transient/c1020_ztf.py
    label: ZTF alert objects from ALeRCE
  - path: findings/code/roman-j092338-265538-transient/c1020_xm_trim.py
    label: Shortens the cross-match output for attachment
  - path: findings/code/roman-j092338-265538-transient/c1020_interp.py
    label: Blackbody and template checks
  - path: findings/code/roman-j092338-265538-transient/cls_fit.py
    label: Template classes and luminosity ranges used by c1020_interp.py
  - path: findings/code/roman-j092338-265538-transient/c1020_assets.py
    label: Cutouts for this page
  - path: findings/code/roman-j092338-265538-transient/12_crossmatch.py
    label: Catalogue cross-matches
  - path: findings/code/roman-j092338-265538-transient/spec_coverage.py
    label: Dispersed-exposure coverage
  - path: findings/code/roman-j092338-265538-transient/tns_mirror.py
    label: Cone search of the Fink copy of the Transient Name Server catalogue
  - path: findings/code/roman-j092338-265538-transient/coverage.py
    label: Archive coverage check
  repo: null
  data_inputs: 'Roman WFI program 1020 (CAR-168: Backgrounds), L2 calibrated images and L4 per-exposure catalogues of 2026-10-24 and 2026-11-01, public bucket s3://stpubdata/roman/public/1020/ (anonymous
    HTTPS), as listed on 2026-12-11. Catalogue and archive queries as logged in the files above.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1020 ''CAR-168: Backgrounds'' (PI Thomas Barclay, as listed by MAST); data processed and served by the Roman
    Science Operations Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1020
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-11'
  sources:
  - 'Transient Name Server, checked through the Fink mirror (82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec): nothing within 60 arcsec;
    nearest AT 2024aash at 933 arcsec. The Transient Name Server itself refuses scripted requests and was not queried'
  - 'SIMBAD (30 arcsec): none. NED (15 arcsec): the galaxy WISEA J092338.80+265537.4 at 1.04 arcsec (no redshift) and WISEA J092338.33+265545.3 at 9.3 arcsec; no transient or variable. Gaia DR3 (3 arcsec):
    none. CatWISE (5 arcsec): the galaxy, J092338.83+265537.6 (W1 16.76, W2 16.40)'
  - 'Legacy Surveys DR10 (5 arcsec): the galaxy at 1.14 arcsec (r 20.30) and a point source at 5.0 arcsec (r 23.1). SDSS DR16 (10 arcsec): the galaxy at 1.02 arcsec and a second galaxy at 9.1 arcsec. Pan-STARRS
    DR2 stack catalogue (5 arcsec): the galaxy at 1.12 arcsec. Euclid Q1/DR1 merged catalogue (5 arcsec): none'
  - 'Rubin alerts (ALeRCE, Fink): none within 5 arcsec. ZTF alerts: Fink none within 5 arcsec; ALeRCE lists ZTF22acahksl at 1.7 arcsec, a single r-band alert of 20.1 ± 0.2 mag on 2022-12-22 with real-bogus
    scores 0.38 and 0.004 and no other detection (see Left out); nothing in 2026'
  - 'X-ray: Chandra Source Catalog 2 and HEASARC: none'
  - 'Solar System: JPL SB-ident from Roman''s own position (Horizons -211) at 2026-11-01 11:40 UT: 18 known objects in a 0.5 deg box, nearest 114962 (2003 QM61) at 120 arcsec, moving 48 arcsec/h; by linear
    extrapolation it passed about 36 arcsec from the position at 09:26 UT, before the exposures began. Geocentric lists for 11:45 UT (parallax to Roman not applied): JPL SB-ident nearest (2014 SP244) at
    235 arcsec; SkyBoT (1 deg) nearest 2014 SP244 at 236 arcsec; MPChecker (30 arcmin, V < 26) nearest 2014 SP244 at 237 arcsec. MPC isolated tracklets within 0.6 deg and 3 days: 0. The source is stationary
    over 2.7 hours'
  - 'Other Roman programs: MAST lists Roman sky images at this position only from program 1020 (2026-10-24 and 2026-11-01)'
  - 'Skydex position index (commit f3d0033, 444 findings): no entry within 30 arcsec. Within 20 arcmin: roman-1020-kbo-candidates (nearest listed position 127 arcsec), roman-eight-distant-mover-candidates
    (261 arcsec), roman-wfi-transients-hendrik (nearest 455 arcsec; its candidate H-C at 140.686920 +27.093573 is 15.6 arcmin away) and roman-wfi-lens-candidates-hendrik (953 arcsec); none is this source'
  - 'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query, on two runs); ANTARES (HTTP 500); XMM archive (down); eROSITA-DE DR1 (connection failed); SMOKA (connection failed); NOIRLab catalogue service
    (down); Lasair, Rubin Science Platform and HSC-SSP (accounts needed); the ZTF images of 2022-12-22; pre-event Legacy Surveys, Pan-STARRS, SDSS, GALEX, ZTF and SPHEREx images (not inspected)'
  result: The galaxy is catalogued; no transient, variable or alert of 2026 is catalogued at this position. One ZTF alert of 2022, probably spurious, lies 1.7 arcsec away. Queries were validated on known
    objects; the Transient Name Server check is indirect.
reported_to: not yet
---

## Evidence
- **How it was found.** A catalogue-level appear/disappear comparison of the per-exposure catalogues of Roman program 1020 between 2026-10-24 and 2026-11-01, with cuts frozen on 2026-12-11 before any field was unblinded and later amendments dated. This position came out as an appearing source in one filter only (F062), the weakest tier that is listed; in the redder filters the catalogues do not separate it from the galaxy. At that tier the catalogue search has no excess over its control in this field (see Left out). The evidence is forced photometry on the calibrated images.
- **A large rise in seven filters.** Between the two dates the flux in a 0.2 arcsec aperture at the position rose from 825 ± 15 to 2573 ± 15 nJy in F062, a factor of 3.1. The gained flux is detected at signal-to-noise 83 (F062), 56 (F087), 43 (F106), 28 (F129), 17 (F158), 8.4 (F184) and 3.1 (F213).
- **Two detectors, three detector positions.** On 2026-11-01 each filter has three exposures of 307 s covering the position: two on detector WFI01 (pixel x 1498, y 1475 and x 1506, y 3369) and one on WFI10 (x 4069, y 1490, about 20 pixels from that detector's edge). In F062 they give 2623 ± 25, 2476 ± 26 and 2619 ± 25 nJy. The first WFI01 position and WFI10 agree in every filter (chi-square 7.3 for 7). The second WFI01 position is lower by 6 percent in F062 (4 sigma) and by about 3 to 5 percent in F087, F106 and F129; in the redder filters the three agree. That low position is also the first of the three exposures in each filter (10:46, then 10:52 and 10:58 UT in F062), so a detector-position effect cannot be told from a change within minutes. Either way the difference is a few percent, small next to a factor of 3.
- **No flagged pixel carries the signal.** None of the 35 apertures contains a do-not-use, dead or hot pixel, and pixels with any flag hold less than 1 percent of the aperture sums on 2026-11-01.
- **Something compact and blue was already there on 2026-10-24.** The aperture then held 825 to 990 nJy in every filter. Part of that is galaxy light. Measured the same way at three other points at the same distance from the galaxy's centre (opposite, and 90 degrees to either side), the galaxy gives 90, 336 and 470 nJy in F062 and 490 to 1660 nJy in F184. So at the candidate's position the F062 flux was 2 to 9 times that of the galaxy elsewhere at this radius, and much bluer. The images of 2026-10-24 show a compact knot there. It is either a star-forming knot of the galaxy, the same transient at an earlier stage, or both; the data do not separate these.
- **It does not move.** Centroids in 21 exposures over 2.7 hours on two detectors (10:18 to 13:01 UT) give a rate of (-0.004 ± 0.003, +0.001 ± 0.003) arcsec per hour east and north, a 2 sigma limit of 0.010 arcsec per hour.
- **The gained flux is point-like.** It is the same in a 0.4 arcsec aperture as in a 0.2 arcsec one after the stellar aperture corrections (ratio 0.989 ± 0.019 over six filters). The catalogue widths on 2026-11-01 (0.21 to 0.23 arcsec) match the median of compact sources in the same exposures (0.21).
- **Where it is.** 1.13 arcsec north-north-west of the catalogue centre of a clumpy galaxy (position angle 330 degrees from the centre), inside its visible extent (catalogue width 1.9 arcsec). The SDSS and Legacy Surveys positions of the galaxy give 1.02 and 1.14 arcsec.

## Measured
Forced 0.2 arcsec aperture photometry, means over the exposures of each date (fluxes in nJy; the aperture includes galaxy light at both dates). "Gained" is the 2026-11-01 flux minus the 2026-10-24 flux in the same aperture:

| Filter | 2026-10-24 | 2026-11-01 | Gained | S/N | Gained (AB) |
|---|---|---|---|---|---|
| F062 | 825 ± 15 | 2573 ± 15 | 1748 ± 21 | 83 | 23.29 ± 0.01 |
| F087 | 991 ± 21 | 2404 ± 14 | 1413 ± 25 | 56 | 23.52 ± 0.02 |
| F106 | 867 ± 19 | 1952 ± 17 | 1085 ± 25 | 43 | 23.81 ± 0.03 |
| F129 | 935 ± 22 | 1696 ± 16 | 761 ± 27 | 28 | 24.20 ± 0.04 |
| F158 | 921 ± 23 | 1427 ± 19 | 506 ± 30 | 17 | 24.64 ± 0.06 |
| F184 | 934 ± 32 | 1296 ± 29 | 362 ± 43 | 8.4 | 25.00 ± 0.13 |
| F213 | 880 ± 56 | 1109 ± 47 | 229 ± 73 | 3.1 | 25.50 ± 0.35 |

- Exposure start times: 2026-10-24 17:30:25 to 20:00:03 UT (14 exposures, two per filter, both on WFI01) and 2026-11-01 10:18:40 to 13:01:11 UT (21 exposures, three per filter); 7.70 days between the mid-times. Every exposure of the program that covers the position was measured.
- The quoted errors are statistical. The few-percent difference between detector positions adds a systematic uncertainty of order 50 nJy to the gained flux in F062 and less in the redder filters.
- The gained flux is blue: F062 minus F087 = -0.23 ± 0.02, F062 minus F129 = -0.90 ± 0.04 (AB). It follows a power law in frequency units of index -1.06 ± 0.03 against wavelength over the seven filters.
- At the point opposite the candidate across the galaxy centre, the same measurement changes between the dates by less than 15 nJy in six filters and by +93 nJy in F184 (about 2 sigma). The galaxy light is stable in this photometry.
- Pipeline catalogues: on 2026-11-01 a separate point source in the three F062 exposures (signal-to-noise 75 to 83, point-source magnitude 22.84 to 22.88, which includes the knot and galaxy light); no row within 0.3 arcsec on 2026-10-24.
- The galaxy in the Roman catalogues: AB 20.41 (F062), 19.89 (F087), 19.61 (F106), 19.47 (F129), 19.28 (F158), 19.15 (F184).
- The filters were taken in sequence over the night, each at three positions within about a quarter of an hour; changes within the 2.7 hours are not tested beyond that.
- The plot shows the direct aperture flux in each filter at each detector position of each date.
- Milky Way reddening at the position is E(B-V) = 0.022 (IRSA dust service, Schlafly and Finkbeiner scale), about 0.05 mag in F062; no correction is applied.

**The galaxy and its redshift** (catalogue values, kept apart from the class):
- SDSS J092338.83+265537.7 (r = 20.42 ± 0.06, g = 21.35, i = 20.02), listed in NED as WISEA J092338.80+265537.4 without a redshift; Legacy Surveys DR10 r = 20.30, round exponential profile of half-light radius 0.92 arcsec; CatWISE W1 = 16.76, W2 = 16.40 (Vega).
- Photometric redshift 0.466 ± 0.094 (SDSS DR16) and 0.467 ± 0.075 (Legacy Surveys DR8, Duncan 2022).
- No spectroscopic redshift was found: none in SDSS DR16, none in DESI DR1 within 10 arcsec (through the Legacy Surveys viewer), none in NED; SIMBAD has no entry.

## Inferred
- **Not a Solar System object.** At this position and time (11 degrees from the ecliptic, 84 degrees from the Sun) a body on a prograde orbit between 5 and 200 AU would move at 0.14 to 19 arcsec per hour, at least 14 times the limit. The gained flux is far bluer than sunlight (F062 minus F087 = +0.2 for a 5772 K blackbody) and sits on a knot of a galaxy.
- **Luminosity if it is in the galaxy.** At the photometric redshift of 0.467 the gained F062 flux corresponds to absolute magnitude -18.4 at a rest wavelength of 0.42 micron (-17.9 at redshift 0.37, -18.8 at 0.56), and the offset from the galaxy centre to 6.6 kpc (5.8 to 7.3). That is a supernova luminosity.
- **A Type Ia supernova before maximum fits best.** A Type Ia template at redshift 0.47, seen 9 days before maximum (4 to 13 days over redshift 0.37 to 0.56) with a peak luminosity inside the normal range, reproduces the seven gained fluxes and the rise (chi-square 1.4 for 7 fluxes). The core-collapse templates tried (Types II, IIn and stripped-envelope) fit worse at that redshift with luminosities normal for their class (chi-square 10 or more). Those templates are few and do not cover the hot first days after explosion well, so a young core-collapse supernova is not excluded. A blackbody at redshift 0.47 gives 19,500 K (17,000 to 23,500 K) with a poor fit (chi-square 10.3 for 5 degrees of freedom).
- **Not the nucleus.** The source is 1.13 arcsec from the galaxy's centre, so an active nucleus or a tidal disruption event at the centre is disfavoured. The galaxy is clumpy, and its centre is taken from the catalogue.
- **Galactic alternatives.** A foreground dwarf nova or flare star projected on the galaxy is not excluded by the photometry: up to about AB 24 of quiescent light could hide in the flux of 2026-10-24. It would need a chance alignment within about 1 arcsec of a galaxy knot, and a flare would have to stay at a similar level for 2.7 hours.
- **What cannot be separated** with one night after the rise: the supernova type, and whether the compact blue light of 2026-10-24 is a star-forming knot or the early light of the same event.

## Confidence
- A real point source that brightened between 2026-10-24 and 2026-11-01: very high. Signal-to-noise 83 in F062, seven filters, two detectors, three detector positions, no flagged pixels. Judgment call.
- Located in the galaxy: likely, from the position on a knot inside its visible extent and the luminosity it would have there. The redshift is photometric.
- Class: supernova candidate, type not determined. No spectrum, no second epoch after the rise.
- Not previously reported: no match in the catalogues and alert lists below. The Transient Name Server was checked through the Fink mirror, not directly.

## Left out
- **The catalogue search shows no excess in this field at the tier where this was found.** After the dated amendments the search lists 8 single-filter appearing positions in the real comparison of this field and 8 in the scrambled-epoch control (four comparisons); the same-night split control also gives 8. This position is one of the 8 real ones. It is kept only because the forced photometry on the pixels confirms it. Of the 22 positions the search listed in this field (all tiers, appearing, disappearing and changing), 6 were confirmed at pixel level.
- **Catalogue-level search, amended after freezing.** The search compares pipeline catalogues, not images. Its cuts were frozen on 2026-12-11 (20:43 UT) before any field was unblinded; amendments AM1 to AM5 were made afterwards from what the unblinded lists and cut-flow counts showed, and each is dated in the attached cut file. No detection efficiency was measured for this field.
- **The filters share their pointings.** In program 1020 every filter uses the same two pointings on each date, so agreement between filters does not rule out a detector artefact; only agreement between pointings does. A third position in this field (C1020_T20) that looked like a disappearing source in several filters gave 160 to 290 nJy at one pointing and 86 to 119 nJy at the other, with a WARM-flagged pixel in every aperture of the second, and is treated as a detector artefact. Here two detectors and three detector positions agree to a few percent.
- **The light of 2026-10-24 is not decomposed.** No model of the galaxy was subtracted. How much of the 825 nJy in F062 on that date is a star-forming knot and how much is the transient is not known, so the event may have started before 2026-10-24 and the gained flux is a lower limit to its brightness on 2026-11-01.
- **A ZTF alert four years earlier, probably spurious.** The ALeRCE broker lists ZTF22acahksl 1.7 arcsec from this position (2.6 arcsec from the galaxy centre): a single r-band alert on 2022-12-22 at 20.1 ± 0.2 mag, with real-bogus scores of 0.38 and 0.004, no second detection, and 13 non-detections in the 27 days before. The Fink broker lists nothing here. At the galaxy's photometric redshift 20.1 mag would be brighter than any normal supernova. We take it to be a subtraction artefact, but did not inspect the ZTF images.
- **One detection epoch after the rise.** The public data hold no Roman sky image of this position after 2026-11-01 13:07 UT. MAST lists Roman data here only from program 1020 (the files later that night are darks of program 1027).
- **No spectrum.** No Roman prism or grism exposure contains the position (26,729 dispersed detector-exposures searched). The galaxy has no spectroscopic redshift in SDSS, DESI DR1 or NED.
- **Pre-event and other images not inspected.** The Legacy Surveys (DECam, 2014 to 2020, catalogue depth g about 24.7), Pan-STARRS (2010), SDSS (2004), GALEX (2006), ZTF (2018 to 2026-10-09, about 21.5 mag), NEOWISE and SPHEREx (including 2026-10-30) cover the position. None was examined beyond catalogue queries. The MAST query returned no HST or JWST image, and the Euclid archive nothing. Roman's own combined images of each visit were not used.
- **Checks that failed or were not made.** AAVSO VSX refused the scripted query (HTTP 403, on two runs). ANTARES (HTTP 500), the XMM archive, eROSITA-DE DR1, SMOKA, the NOIRLab catalogue service, VizieR at CDS and the SDSS SkyServer were unavailable; SDSS and the Legacy Surveys redshift table were reached through a VizieR mirror instead, and DESI DR1 through the Legacy Surveys viewer. Lasair, the Rubin Science Platform and HSC-SSP need accounts.
- The supernova templates are the stock ones of the sncosmo package; the Type Ia fit sits at the bluest colour the grid allows.
- The solar colours used for comparison come from a 5772 K blackbody, not a solar spectrum.
- The forced-photometry errors come from random apertures in each cutout; they were not tuned.

## Open questions
- Is it still there, and has it kept rising, in any later image of this field?
- What is the spectroscopic redshift of the galaxy?
- Was the blue knot present in deeper images taken before October 2026?

## Reproduce
Scripts, tables and logs are under `findings/code/roman-j092338-265538-transient/`. `run_c1020_t14.sh` lists the commands in order; they read the public Roman bucket anonymously and query public archives. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, gwcs, astropy, sncosmo, matplotlib and pillow.
