---
id: roman-j092348-265845-transient
name: Roman J092348.47+265845.5
short_description: New faint point of light beside a small galaxy, seen by Roman on one night, not detected 8 days before; class unknown
claim: 'Candidate transient: a stationary point source at AB 25.53 ± 0.07 (F062) and 25.80 ± 0.10 (F087), detected in Roman WFI images of 2026-11-01 at two detector positions (signal-to-noise 14 at each,
  four filters combined), not detected on 2026-10-24 (33 ± 14 nJy in F062, AB > 26.7), 0.87 arcsec from a compact galaxy of unknown redshift; two exposures per filter, one night, no spectrum, class not
  determined.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j092348-265845-transient/f062_before.webp
    label: 2026-10-24 · F062, mean of 2 exposures (N up, E left)
  - src: findings/assets/roman-j092348-265845-transient/f062_after_a.webp
    label: 2026-11-01 10:52 UT · F062, first pointing (pixel x 2023)
  - src: findings/assets/roman-j092348-265845-transient/f062_after_b.webp
    label: 2026-11-01 10:58 UT · F062, second pointing (pixel x 166)
  - src: findings/assets/roman-j092348-265845-transient/f062_diff.webp
    label: F062 · 2026-11-01 minus 2026-10-24
  - src: findings/assets/roman-j092348-265845-transient/f087_after_b.webp
    label: 2026-11-01 13:03 UT · F087, second pointing
  - src: findings/assets/roman-j092348-265845-transient/f087_diff.webp
    label: F087 · 2026-11-01 minus 2026-10-24
  cutout_label: Roman WFI · one linear stretch per filter · do-not-use, dead and hot pixels left out (white where no exposure has data) · the candidate is at the centre, the compact galaxy 0.87" to its
    east (left)
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 140.951956
  dec_deg: 26.979311
  epoch_mjd: 61345.49
identifiers:
- Roman program 1020 transient candidate C1020_T16
- ICRS 140.951956 +26.979311
summary_rows:
- label: brightness
  value: AB 25.53 ± 0.07 (F062)
  dim: 25.80 ± 0.10 (F087), 26.24 ± 0.17 (F129), 26.49 ± 0.21 (F106); 3.3 sigma or less in F158, F184, F213
- label: before
  value: AB > 26.7 (F062) on 2026-10-24
  dim: measured 33 ± 14 nJy; bound = measured flux + 3 sigma; 27.0 (F087), 26.7 (F106), 26.7 (F129)
- label: detections
  value: 2 detector positions, one night
  dim: signal-to-noise 14 at each (F062, F087, F106, F129 combined); two exposures per filter
- label: motion
  value: < 0.022 arcsec/h
  dim: 2 sigma, 5 exposures over 2.2 h; ecliptic latitude +11 deg, 84 deg from the Sun
- label: location
  value: 0.87 arcsec from a compact galaxy
  dim: redshift unknown; Galactic latitude +44 deg
- label: class
  value: not determined
  dim: blue; a supernova luminosity if at redshift 0.3 to 1 (inferred)
viewer_data:
  export_pill: New source at two detector positions on 2026-11-01 · not detected 7.7 days earlier
  plot:
    mode: spectrum
    x_label: Filter pivot wavelength (micron)
    y_label: Forced aperture flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: 2026-10-24 (WFI01, x 2100 y 3500)
      color: '#94a3b8'
      style: points
      points:
      - - 0.62
        - 62.7
        - 20.2
      - - 0.869
        - 4.2
        - 24.0
      - - 1.06
        - 28.9
        - 26.9
      - - 1.293
        - 21.2
        - 24.4
      - - 1.577
        - 19.3
        - 30.5
      - - 1.842
        - -1.2
        - 40.6
      - - 2.125
        - -192.9
        - 65.8
    - label: 2026-10-24 (WFI01, x 300 y 3500)
      color: '#64748b'
      style: points
      points:
      - - 0.62
        - 7.3
        - 19.1
      - - 0.869
        - 10.5
        - 23.5
      - - 1.06
        - 13.8
        - 27.0
      - - 1.293
        - 31.9
        - 24.4
      - - 1.577
        - 46.9
        - 30.9
      - - 1.842
        - 46.1
        - 41.2
      - - 2.125
        - 21.9
        - 68.3
    - label: 2026-11-01 (WFI01, x 200 y 3500)
      color: '#dc2626'
      style: points
      points:
      - - 0.62
        - 196.1
        - 20.3
      - - 0.869
        - 177.8
        - 21.6
      - - 1.06
        - 101.1
        - 25.6
      - - 1.293
        - 143.3
        - 25.1
      - - 1.577
        - 67.6
        - 27.2
      - - 1.842
        - 64.8
        - 37.1
      - - 2.125
        - 70.9
        - 72.6
    - label: 2026-11-01 (WFI01, x 2000 y 3500)
      color: '#ea580c'
      style: points
      points:
      - - 0.62
        - 249.3
        - 20.1
      - - 0.869
        - 169.6
        - 21.5
      - - 1.06
        - 82.6
        - 25.3
      - - 1.293
        - 89.3
        - 24.9
      - - 1.577
        - 59.9
        - 26.7
      - - 1.842
        - 93.9
        - 36.6
      - - 2.125
        - -58.5
        - 72.4
reproduce:
  command: sh findings/code/roman-j092348-265845-transient/run_c1020_t16.sh
  files:
  - path: findings/code/roman-j092348-265845-transient/photometry.csv
    label: Forced photometry per date, pointing and filter (the plotted points)
  - path: findings/code/roman-j092348-265845-transient/forced_summary.csv
    label: 'Forced photometry per date and filter: limits, direct and gained flux, per-pointing fluxes, aperture ratio'
  - path: findings/code/roman-j092348-265845-transient/forced_exposures.csv
    label: Forced photometry per exposure with detector, pixel position, flags and centroid
  - path: findings/code/roman-j092348-265845-transient/measure.txt
    label: Time ranges, per-filter and per-pointing results, motion limit, ecliptic and Galactic coordinates
  - path: findings/code/roman-j092348-265845-transient/motion.json
    label: Motion fit
  - path: findings/code/roman-j092348-265845-transient/pixels.txt
    label: Pixels and flags around the position, exposure by exposure
  - path: findings/code/roman-j092348-265845-transient/pixels.csv
    label: Aperture sums on all, unflagged and flagged pixels
  - path: findings/code/roman-j092348-265845-transient/neighbours.txt
    label: Pipeline catalogue rows at and around the position
  - path: findings/code/roman-j092348-265845-transient/sso_rates.txt
    label: Rates a Solar System object would show at this position and time; solar colours
  - path: findings/code/roman-j092348-265845-transient/interp.txt
    label: Blackbody fit, absolute magnitudes at assumed redshifts, supernova-template check
  - path: findings/code/roman-j092348-265845-transient/sn_grid_Ia.csv
    label: Supernova-template grid behind interp.txt, Type Ia
  - path: findings/code/roman-j092348-265845-transient/sn_grid_II_a.csv
    label: The same, Type II, first half
  - path: findings/code/roman-j092348-265845-transient/sn_grid_II_b.csv
    label: Type II, second half
  - path: findings/code/roman-j092348-265845-transient/sn_grid_IIn.csv
    label: The same, Type IIn
  - path: findings/code/roman-j092348-265845-transient/sn_grid_SE_a.csv
    label: The same, stripped-envelope types, first half
  - path: findings/code/roman-j092348-265845-transient/sn_grid_SE_b.csv
    label: Stripped-envelope types, second half
  - path: findings/code/roman-j092348-265845-transient/host.json
    label: NED, SIMBAD and dust-service queries (the VizieR TAP and Data Lab steps failed and are recorded as such)
  - path: findings/code/roman-j092348-265845-transient/host2.json
    label: SDSS DR16, Legacy Surveys photometric-redshift and DESI DR1 queries with controls
  - path: findings/code/roman-j092348-265845-transient/xmatch.json
    label: SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls
  - path: findings/code/roman-j092348-265845-transient/ztf_alerce.json
    label: ALeRCE cone searches for ZTF alert objects, with a control
  - path: findings/code/roman-j092348-265845-transient/archive_summary.csv
    label: Which public archives cover the position, with control results
  - path: findings/code/roman-j092348-265845-transient/archive_coverage_irsa_images.csv
    label: 'Every archive row found: IRSA image search'
  - path: findings/code/roman-j092348-265845-transient/archive_coverage_ztf_a.csv
    label: 'Every archive row found: ZTF public exposures, first half'
  - path: findings/code/roman-j092348-265845-transient/archive_coverage_ztf_b.csv
    label: The same, second half
  - path: findings/code/roman-j092348-265845-transient/archive_coverage_other.csv
    label: 'Every archive row found: all other archives'
  - path: findings/code/roman-j092348-265845-transient/spec_coverage.csv
    label: Roman prism and grism exposures containing the position (none)
  - path: findings/code/roman-j092348-265845-transient/tns_mirror_cone.txt
    label: Transient Name Server check through the Fink mirror, with the control
  - path: findings/code/roman-j092348-265845-transient/skydex_match.txt
    label: Skydex index check
  - path: findings/code/roman-j092348-265845-transient/cutflow_T_c1020.csv
    label: Real versus scrambled-epoch and same-night control counts at each cut, program 1020
  - path: findings/code/roman-j092348-265845-transient/amend_counts_c1020.csv
    label: Counts after the dated amendments
  - path: findings/code/roman-j092348-265845-transient/cat_candidates_c1020.csv
    label: Catalogue-level candidate list of the field (22 positions)
  - path: findings/code/roman-j092348-265845-transient/CUTS_v2_2026-12-11.txt
    label: Cuts frozen before unblinding, with dated amendments
  - path: findings/code/roman-j092348-265845-transient/CUTS_v2_2026-12-11.json
    label: The same cuts as read by the code
  - path: findings/code/roman-j092348-265845-transient/run_c1020_t16.sh
    label: Command sequence
  - path: findings/code/roman-j092348-265845-transient/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-j092348-265845-transient/t2lib.py
    label: Shared helpers
  - path: findings/code/roman-j092348-265845-transient/fields2.py
    label: Field definitions
  - path: findings/code/roman-j092348-265845-transient/calio.py
    label: Range reads of calibrated images
  - path: findings/code/roman-j092348-265845-transient/s3util.py
    label: Public bucket access
  - path: findings/code/roman-j092348-265845-transient/03_fetch_catalogs.py
    label: Download per-exposure catalogues
  - path: findings/code/roman-j092348-265845-transient/04b_gaia.py
    label: Gaia stars for vetoes
  - path: findings/code/roman-j092348-265845-transient/05_search.py
    label: Appear/disappear and flux-change selection with controls
  - path: findings/code/roman-j092348-265845-transient/07_post.py
    label: Frozen cuts and cut flow
  - path: findings/code/roman-j092348-265845-transient/07b_amend.py
    label: Dated amendments
  - path: findings/code/roman-j092348-265845-transient/10_list.py
    label: Candidate list
  - path: findings/code/roman-j092348-265845-transient/cls_cover.py
    label: Exposures covering a position
  - path: findings/code/roman-j092348-265845-transient/cls_lightcurve.py
    label: Forced photometry on calibrated images
  - path: findings/code/roman-j092348-265845-transient/cls_measure.py
    label: Aperture measurement and calibration
  - path: findings/code/roman-j092348-265845-transient/c1020_measure.py
    label: Per-date, per-pointing results and motion
  - path: findings/code/roman-j092348-265845-transient/c1020_pixels.py
    label: Pixel and flag check
  - path: findings/code/roman-j092348-265845-transient/c1020_neighbours.py
    label: Neighbourhood
  - path: findings/code/roman-j092348-265845-transient/c1020_host.py
    label: Host and extinction queries
  - path: findings/code/roman-j092348-265845-transient/c1020_host2.py
    label: Redshift catalogues through endpoints that answered
  - path: findings/code/roman-j092348-265845-transient/c1020_sso.py
    label: Solar System rates and solar colours
  - path: findings/code/roman-j092348-265845-transient/c1020_ztf.py
    label: ZTF alert objects from ALeRCE
  - path: findings/code/roman-j092348-265845-transient/c1020_xm_trim.py
    label: Shortens the cross-match output for attachment
  - path: findings/code/roman-j092348-265845-transient/c1020_interp.py
    label: Blackbody and template checks
  - path: findings/code/roman-j092348-265845-transient/cls_fit.py
    label: Template classes and luminosity ranges used by c1020_interp.py
  - path: findings/code/roman-j092348-265845-transient/c1020_assets.py
    label: Cutouts for this page
  - path: findings/code/roman-j092348-265845-transient/12_crossmatch.py
    label: Catalogue cross-matches
  - path: findings/code/roman-j092348-265845-transient/spec_coverage.py
    label: Dispersed-exposure coverage
  - path: findings/code/roman-j092348-265845-transient/tns_mirror.py
    label: Cone search of the Fink copy of the Transient Name Server catalogue
  - path: findings/code/roman-j092348-265845-transient/coverage.py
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
    nearest AT 2024aash at 1160 arcsec. The Transient Name Server itself refuses scripted requests and was not queried'
  - 'SIMBAD (30 arcsec): none. NED (15 arcsec): none at the position; nearest SDSS J092348.03+265854.7 at 10.9 arcsec. Gaia DR3 (3 arcsec): none. CatWISE (5 arcsec): none'
  - 'Legacy Surveys DR10 (5 arcsec): one source 0.99 arcsec away (r 25.1, the compact galaxy to the east). SDSS DR16 (10 arcsec): none. Legacy Surveys DR8 photometric redshifts (Duncan 2022; 10 arcsec):
    none. Pan-STARRS DR2 stack catalogue (5 arcsec): none. Euclid Q1/DR1 merged catalogue (5 arcsec): none'
  - 'Rubin alerts (ALeRCE, Fink): none within 5 arcsec. ZTF alerts (ALeRCE, Fink): none within 5 arcsec; nearest ALeRCE object ZTF26aaldzug at 11.7 arcsec, a single alert on 2026-03-14'
  - 'X-ray: Chandra Source Catalog 2 and HEASARC: none'
  - 'Solar System: JPL SB-ident from Roman''s own position (Horizons -211) at 2026-11-01 11:45 UT: 19 known objects in a 0.5 deg box, nearest 114962 (2003 QM61) at 242 arcsec, moving 48 arcsec/h. Geocentric
    lists for the same time (parallax to Roman not applied): JPL SB-ident nearest (2023 FW53) at 351 arcsec; SkyBoT (1 deg) nearest 2017 FJ123 at 412 arcsec; MPChecker (30 arcmin, V < 26) nearest 2017 FJ123
    at 413 arcsec. MPC isolated tracklets within 0.6 deg and 3 days: 0. The source is stationary over 2.2 hours'
  - 'Other Roman programs: MAST lists Roman sky images at this position only from program 1020 (2026-10-24 and 2026-11-01)'
  - 'Skydex position index (commit f3d0033, 444 findings): no entry within 30 arcsec. Within 20 arcmin: roman-1020-kbo-candidates (nearest listed position 152 arcsec), roman-eight-distant-mover-candidates
    (324 arcsec), roman-wfi-transients-hendrik (nearest 415 arcsec; its candidate H-C at 140.686920 +27.093573 is 15.7 arcmin away) and roman-wfi-lens-candidates-hendrik (1001 arcsec); none is this source'
  - 'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query, on two runs); ANTARES (HTTP 500); XMM archive (down); eROSITA-DE DR1 (connection failed); SMOKA (connection failed); NOIRLab catalogue service
    (down); Lasair, Rubin Science Platform and HSC-SSP (accounts needed); pre-event Legacy Surveys, Pan-STARRS, SDSS, GALEX, ZTF and SPHEREx images (not inspected)'
  result: No catalogued source, alert or reported transient at this position. Queries were validated on known objects; the Transient Name Server check is indirect.
reported_to: not yet
---

## Evidence
- **How it was found.** A catalogue-level appear/disappear comparison of the per-exposure catalogues of Roman program 1020 between 2026-10-24 and 2026-11-01, with cuts frozen on 2026-12-11 before any field was unblinded and later amendments dated. This position came out as an appearing source in one filter only (F062), the weakest tier that is listed. At that tier the catalogue search has no excess over its control in this field (see Left out), so the catalogue detection is not the evidence. The evidence is forced photometry on the calibrated images.
- **Seen at two detector positions on 2026-11-01.** Each filter has two 307 s exposures that night, taken at two pointings that place the position 1857 pixels apart on detector WFI01 (pixel x 2023, y 3500 and x 166, y 3516). Forced 0.2 arcsec aperture photometry gives, at the first and the second pointing, 249 ± 20 and 196 ± 20 nJy in F062, 170 ± 21 and 178 ± 22 in F087, 89 ± 25 and 143 ± 25 in F129, 83 ± 25 and 101 ± 26 in F106. Over these four filters the combined signal-to-noise is 14.2 at one pointing and 14.1 at the other, and the two agree (chi-square 8.1 for 7 filters). This matters because all seven filters reuse the same two pointings: a detector artefact repeats in every filter at one pointing and is absent at the other.
- **Not detected 7.7 days earlier.** The same photometry on 2026-10-24 (17:36 to 20:06 UT, 14 exposures, two per filter, at pixel positions 125 pixels from those of 2026-11-01) gives 33 ± 14 nJy in F062 values within 1.5 sigma of zero in F087, F106, F129, F158 and F184, and -1.9 sigma in F213. The pipeline catalogues have no source within 0.3 arcsec in any of the 14 exposures of that date, and five on 2026-11-01 (both F062 exposures, both F087 exposures, one F129 exposure).
- **It brightened by at least 1.2 magnitudes in F062.** From less than 75 nJy (the measured flux plus 3 sigma) to 223 ± 14 nJy, a factor of at least 3.
- **It does not move.** Centroids in the five exposures with signal-to-noise above 4 (F062, F087, F129; exposures starting 10:50 to 13:01 UT, 2.2 hours) give a rate of (+0.009 ± 0.006, +0.004 ± 0.006) arcsec per hour east and north, a 2 sigma limit of 0.022 arcsec per hour. The position is 11 degrees from the ecliptic and 84 degrees from the Sun, so this needs the comparison given under Inferred.
- **Point-like within the errors.** The flux gained between the dates in a 0.4 arcsec aperture is 1.25 ± 0.16 times that in a 0.2 arcsec one after the stellar aperture corrections (F062 and F087 together; 1.10 ± 0.20 in F062 alone). The catalogue widths are 0.20 to 0.27 arcsec; compact sources in the same exposures have a median of 0.20, and the hot pixels listed as sources nearby have 0.18.
- **Flags, stated plainly.** On 2026-11-01 no aperture contains a do-not-use, dead or hot pixel. At the second pointing a pixel flagged WARM lies inside the aperture in every filter; in F062 it holds 4 percent of the aperture sum and is not the brightest pixel. In F087 the pipeline set jump flags on source pixels in both exposures (5 pixels holding 19 percent of the aperture sum at one pointing; 3 pixels holding 47 percent, the brightest among them, at the other); the unflagged pixels alone still show the source in both. On 2026-10-24 one of the two pointings has a pixel flagged HOT inside the aperture in all seven filters; it is replaced by the local median in the measurement.
- **Where it is.** 0.87 arcsec west of a compact galaxy that is seen at both dates (catalogue width 0.34 to 0.37 arcsec; AB 25.1 in F062, 24.4 in F087, 24.0 in F158). No redshift is available for it.

## Measured
Forced 0.2 arcsec aperture photometry, means over the two exposures of each date. Fluxes in nJy; "bound" is the AB magnitude of the measured flux (if positive) plus 3 sigma; "gained" is the 2026-11-01 flux minus the 2026-10-24 flux in the same aperture:

| Filter | 2026-10-24 | Bound (AB) | 2026-11-01 | S/N | AB | Gained | Gained (AB) |
|---|---|---|---|---|---|---|---|
| F062 | 33 ± 14 | > 26.7 | 223 ± 14 | 15.6 | 25.53 ± 0.07 | 190 ± 20 | 25.71 ± 0.11 |
| F087 | 7 ± 17 | > 27.0 | 174 ± 15 | 11.4 | 25.80 ± 0.10 | 166 ± 23 | 25.85 ± 0.15 |
| F106 | 21 ± 19 | > 26.7 | 92 ± 18 | 5.1 | 26.49 ± 0.21 | 70 ± 26 | (2.7 sigma) |
| F129 | 27 ± 17 | > 26.7 | 116 ± 18 | 6.6 | 26.24 ± 0.17 | 90 ± 25 | 26.52 ± 0.30 |
| F158 | 33 ± 22 | > 26.4 | 64 ± 19 | 3.3 | (3.3 sigma) | 31 ± 29 | - |
| F184 | 22 ± 29 | > 26.3 | 80 ± 26 | 3.1 | (3.1 sigma) | 57 ± 39 | - |
| F213 | -89 ± 47 | > 26.0 | 6 ± 51 | 0.1 | - | 96 ± 70 | - |

- Exposure start times: 2026-10-24 17:36:19 to 20:05:57 UT and 2026-11-01 10:24:53 to 13:01:11 UT; 7.70 days between the mid-times. Every exposure of the program that covers the position was measured: 14 at each date, all on detector WFI01. No other detector and no third pointing covers it.
- The 2026-10-24 fluxes are positive in six of seven filters (mean +0.84 sigma). At the pointing without the hot pixel F062 alone gives 63 ± 20 nJy (3.1 sigma); at the other, 7 ± 19 nJy. The wings of the galaxy 0.87 arcsec away may contribute a few tens of nJy in the redder filters. A source of about AB 27 already present on that date is not excluded. The gained flux removes any constant contribution.
- Colour on 2026-11-01: F062 minus F087 = -0.27 ± 0.12, F062 minus F106 = -0.96 ± 0.22, F062 minus F129 = -0.71 ± 0.18 (AB, direct fluxes). The gained fluxes follow a power law in frequency units of index -1.0 ± 0.3 against wavelength (four filters), bluer than a flat spectrum.
- The filters were taken in sequence over the night (F213 10:27, F062 10:52, F106 11:17, F129 11:42, F158 12:07, F184 12:32, F087 12:57 UT), so colours assume no change within 2.5 hours. That is not tested.
- The plot shows the direct flux in each filter at each of the two pointings of each date.
- Milky Way reddening at the position is E(B-V) = 0.021 (IRSA dust service, Schlafly and Finkbeiner scale), about 0.05 mag in F062; no correction is applied.
- Neighbours in the Roman catalogues: the compact galaxy 0.87 arcsec east (position angle 92 degrees); a faint source 2.0 arcsec away (AB 26.1 in F129); point-like rows of AB 24.4 to 25.8 at 3.6 to 6 arcsec. Several of these are listed at one date only, in up to seven exposures, with widths of 0.18 arcsec: the signature of hot pixels at one pointing. They were not examined further.

## Inferred
- **Not a known or ordinary Solar System object.** At this position and time a body on a prograde orbit between 5 and 200 AU from the Sun would move at 0.14 to 19 arcsec per hour (computed for circular orbits inclined up to 60 degrees), at least 6 times the limit. Zero apparent motion is possible only if the body's own velocity cancels the Earth's reflex motion: a retrograde orbit near 20 AU, or an eccentric orbit inside about 43 AU, matched to within 1 to 2 percent in direction and speed. That is not excluded by 2.2 hours of data, but it is a narrow coincidence. The colours are bluer than sunlight (F062 minus F087 = +0.2 for a 5772 K blackbody) by 4 sigma. The nearest known object at that time, as seen from Roman, is 242 arcsec away (JPL).
- **Most simply a transient in or behind the neighbouring galaxy.** The galaxy's colours (0.7 mag redder from F062 to F087, flat beyond) would suit a 4000 angstrom break between those filters, that is a redshift of roughly 0.6 to 1; this is a guess from two colours, not a measurement. If the transient is at the galaxy's redshift, the gained F062 flux corresponds to absolute magnitude -15.0 at redshift 0.3, -16.1 at 0.5, -16.9 at 0.7 and -17.6 at 1.0, and 0.87 arcsec to 4 to 7 kpc. Those are supernova luminosities.
- **The type cannot be told.** A blackbody fitted to the seven gained fluxes gives 13,500 K at redshift zero, with an allowed range of 8,500 K to more than 50,000 K, and hotter at any redshift: the source is blue, as a young supernova would be. Supernova templates do not discriminate at this signal-to-noise: Type Ia before maximum at redshift 0.2 to 0.5 and core-collapse types from 0.02 to 0.65 all fit with luminosities normal for their class, and the core-collapse templates reach only two or three of the filters.
- **Galactic alternatives.** A flare on a faint red dwarf would be blue, as observed. The star would have to be fainter than AB 26.4 in F158 when quiet, and the flare would have to stay at a similar level from 10:52 to 13:03 UT, which is long for a flare. This is not excluded. A dwarf nova at AB 25.5 in outburst would be more than 100 kpc away for the outburst luminosities usually quoted (absolute magnitude about +4 to +5, a value recalled and not looked up), which makes it unlikely at Galactic latitude +44 degrees.
- **What cannot be separated** with one night of detections: supernova types, the redshift, and an extragalactic transient versus a long Galactic flare.

## Confidence
- A real source on the sky on 2026-11-01: high. Two detector positions 1857 pixels apart, signal-to-noise 14 at each, five catalogue detections. It rests on two exposures per filter. Judgment call.
- Not present, or much fainter, on 2026-10-24: likely. A factor of at least 3 in F062; a 2.4 sigma excess remains in F062 on that date.
- Stationary and not a Solar System object: likely, from the motion limit and the colours; a finely tuned orbit is not excluded.
- Class: not determined. No spectrum, no second epoch after the rise, no redshift.
- Not previously reported: no match in the catalogues and alert lists below. The Transient Name Server was checked through the Fink mirror, not directly.

## Left out
- **The catalogue search shows no excess in this field at the tier where this was found.** After the dated amendments the search lists 8 single-filter appearing positions in the real comparison of this field and 8 in the scrambled-epoch control (four comparisons); the same-night split control also gives 8. This position is one of the 8 real ones. It is kept only because the forced photometry on the pixels confirms it. Of the 22 positions the search listed in this field (all tiers, appearing, disappearing and changing), 6 were confirmed at pixel level.
- **Catalogue-level search, amended after freezing.** The search compares pipeline catalogues, not images. Its cuts were frozen on 2026-12-11 (20:43 UT) before any field was unblinded; amendments AM1 to AM5 were made afterwards from what the unblinded lists and cut-flow counts showed, and each is dated in the attached cut file. No detection efficiency was measured for this field.
- **The filters share their pointings.** In program 1020 every filter uses the same two pointings on each date, so agreement between filters does not rule out a detector artefact; only agreement between pointings does. A third position in this field (C1020_T20) that looked like a disappearing source in several filters gave 160 to 290 nJy at one pointing and 86 to 119 nJy at the other, with a WARM-flagged pixel in every aperture of the second, and is treated as a detector artefact. Here the two pointings agree, but there are only two exposures per filter and date, both on the same detector.
- **One detection epoch.** The public data hold no Roman sky image of this position after 2026-11-01 13:07 UT. MAST lists Roman data here only from program 1020 (the files later that night are darks of program 1027).
- **No spectrum.** No Roman prism or grism exposure contains the position (26,729 dispersed detector-exposures searched).
- **Pre-event and other images not inspected.** The Legacy Surveys (DECam, 2014 to 2020, catalogue depth g about 24.7), Pan-STARRS (2010), SDSS (2004), GALEX (2006), ZTF (2018 to 2026-10-09, about 21.5 mag), NEOWISE and SPHEREx (including 2026-10-30) cover the position. None was examined beyond catalogue queries, and none reaches AB 25.5. The MAST query returned no HST or JWST image, and the Euclid archive nothing. Roman's own combined images of each visit were not used.
- **The redshift of the neighbouring galaxy is not known.** No catalogue queried gives one; the range quoted under Inferred is a guess from two colours.
- **Checks that failed or were not made.** AAVSO VSX refused the scripted query (HTTP 403, on two runs). ANTARES (HTTP 500), the XMM archive, eROSITA-DE DR1, SMOKA, the NOIRLab catalogue service, VizieR at CDS and the SDSS SkyServer were unavailable; SDSS and the Legacy Surveys redshift table were reached through a VizieR mirror instead. Lasair, the Rubin Science Platform and HSC-SSP need accounts.
- The solar colours used for comparison come from a 5772 K blackbody, not a solar spectrum.
- The forced-photometry errors come from random apertures in each cutout; they were not tuned.

## Open questions
- Is it still there, and how has it changed, in any later image of this field?
- What is the redshift of the galaxy 0.87 arcsec to the east?
- Is there a quiescent counterpart in deeper pre-event images?

## Reproduce
Scripts, tables and logs are under `findings/code/roman-j092348-265845-transient/`. `run_c1020_t16.sh` lists the commands in order; they read the public Roman bucket anonymously and query public archives. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, gwcs, astropy, sncosmo, matplotlib and pillow.
