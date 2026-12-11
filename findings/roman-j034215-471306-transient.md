---
id: roman-j034215-471306-transient
name: Roman J034215.88-471306.2
short_description: New point of light in the disk of galaxy NGC 1433, seen by Roman on one night, absent 11 days before; nova candidate
claim: 'Candidate transient in NGC 1433: a stationary point source at AB 24.1 (F062, F087, F106) falling to 24.8 in F184, detected in seven Roman WFI filters on 2026-11-16/17, on two detectors, absent on
  2026-11-05 (AB > 26.7 in F062), 147 arcsec from the nucleus; consistent with a classical nova near maximum (absolute magnitude -5.4 to -6.9 for 8 to 15 Mpc), a background supernova not excluded; one night
  only, no spectrum.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j034215-471306-transient/f062_before.webp
    label: 2026-11-05 · F062, mean of 6 exposures (N up, E left)
  - src: findings/assets/roman-j034215-471306-transient/f062_after_wfi02.webp
    label: 2026-11-17 00:07 UT · F062, detector WFI02
  - src: findings/assets/roman-j034215-471306-transient/f062_after_wfi05.webp
    label: 2026-11-17 00:06 UT · F062, detector WFI05
  - src: findings/assets/roman-j034215-471306-transient/f106_before.webp
    label: 2026-11-05 · F106, mean of 18 exposures
  - src: findings/assets/roman-j034215-471306-transient/f106_after_wfi02.webp
    label: 2026-11-17 · F106, detector WFI02
  - src: findings/assets/roman-j034215-471306-transient/f087_after_wfi05.webp
    label: 2026-11-16 · F087, detector WFI05
  cutout_label: Roman WFI · one linear stretch per filter · flagged pixels left out · the clump to the north-west and the faint red points belong to the field of NGC 1433
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 55.566163
  dec_deg: -47.218395
  epoch_mjd: 61361.0
identifiers:
- Roman program 1089 transient candidate G1089_T01
- ICRS 55.566163 -47.218395
summary_rows:
- label: brightness
  value: AB 24.09 ± 0.05 (F062, flux gained)
  dim: 24.06 (F087), 24.15 (F106), 24.33 (F129), 24.68 (F158), 24.78 (F184), 24.73 (F213)
- label: before
  value: AB > 26.7 (F062) on 2026-11-05
  dim: 3 sigma; 26.3, 26.6, 25.9, 25.6, 25.3, 25.1 in the redder filters; two passes
- label: detections
  value: 7 filters, 2 detectors, 2.7 h
  dim: signal-to-noise 33 (F062) to 2.6 (F213); one night
- label: motion
  value: < 0.017 arcsec/h
  dim: 2 sigma, 27 exposures over 1.3 h; ecliptic latitude -64 deg
- label: location
  value: 147 arcsec from the nucleus of NGC 1433
  dim: inside the optical disk; z = 0.00359; 8 to 15 Mpc in SIMBAD
- label: class
  value: nova candidate
  dim: absolute magnitude -5.4 to -6.9 if in NGC 1433 (inferred); background supernova not excluded
viewer_data:
  export_pill: New source in seven Roman filters on 2026-11-16/17 · absent 11 days earlier
  plot:
    mode: spectrum
    x_label: Filter pivot wavelength (micron)
    y_label: Forced aperture flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: 2026-11-05 15-17 UT (WFI02)
      color: '#94a3b8'
      style: points
      points:
      - - 0.62
        - -65.7
        - 37.3
      - - 0.869
        - -24.6
        - 52.0
      - - 1.06
        - -71.4
        - 39.5
      - - 1.293
        - -94.7
        - 52.9
      - - 1.577
        - -55.5
        - 89.3
      - - 1.842
        - -62.2
        - 92.4
      - - 2.125
        - -190.7
        - 108.8
    - label: 2026-11-05 21-23 UT (WFI02)
      color: '#64748b'
      style: points
      points:
      - - 0.62
        - -4.2
        - 34.3
      - - 0.869
        - -122.4
        - 48.3
      - - 1.06
        - -78.7
        - 37.1
    - label: 2026-11-16/17 (WFI02)
      color: '#dc2626'
      style: points
      points:
      - - 0.62
        - 827.3
        - 32.2
      - - 0.869
        - 824.2
        - 42.3
      - - 1.06
        - 728.4
        - 36.9
      - - 1.293
        - 576.9
        - 57.9
      - - 1.577
        - 487.8
        - 93.1
      - - 1.842
        - 396.3
        - 98.5
      - - 2.125
        - 238.2
        - 129.8
    - label: 2026-11-16/17 (WFI05)
      color: '#ea580c'
      style: points
      points:
      - - 0.62
        - 786.2
        - 39.4
      - - 0.869
        - 730.2
        - 52.5
      - - 1.06
        - 714.7
        - 45.6
      - - 1.293
        - 573.3
        - 86.7
      - - 1.577
        - 396.8
        - 95.6
      - - 1.842
        - 355.7
        - 144.7
      - - 2.125
        - 351.9
        - 189.5
reproduce:
  command: sh findings/code/roman-j034215-471306-transient/run_n1433t1.sh
  files:
  - path: findings/code/roman-j034215-471306-transient/photometry.csv
    label: Forced photometry per pass or detector and filter (the plotted points)
  - path: findings/code/roman-j034215-471306-transient/forced_summary.csv
    label: 'Forced photometry per date and filter: limits, direct and gained flux, per-detector fluxes, aperture ratio'
  - path: findings/code/roman-j034215-471306-transient/forced_exposures.csv
    label: Forced photometry per exposure with detector, pixel position, flags and centroid
  - path: findings/code/roman-j034215-471306-transient/measure.txt
    label: Time ranges, per-filter and per-detector results, motion limit, ecliptic and Galactic coordinates
  - path: findings/code/roman-j034215-471306-transient/neighbours.txt
    label: Catalogue neighbourhood and point-source comparison
  - path: findings/code/roman-j034215-471306-transient/catalogue_rows_1arcsec.txt
    label: Pipeline catalogue rows within 1 arcsec, per date and filter
  - path: findings/code/roman-j034215-471306-transient/interp.txt
    label: Blackbody fit, absolute magnitudes, supernova-template check
  - path: findings/code/roman-j034215-471306-transient/sn_grid_Ia.csv
    label: Supernova-template grid behind interp.txt, Type Ia
  - path: findings/code/roman-j034215-471306-transient/sn_grid_II.csv
    label: The same, Type II
  - path: findings/code/roman-j034215-471306-transient/sn_grid_IIn.csv
    label: The same, Type IIn
  - path: findings/code/roman-j034215-471306-transient/sn_grid_SE.csv
    label: The same, stripped-envelope types
  - path: findings/code/roman-j034215-471306-transient/host.json
    label: NED, SIMBAD and dust-service queries for NGC 1433 and the position
  - path: findings/code/roman-j034215-471306-transient/xmatch.json
    label: SIMBAD, NED, Gaia, CatWISE, Legacy Surveys, VSX and Solar System cross-matches with controls
  - path: findings/code/roman-j034215-471306-transient/archive_summary.csv
    label: Which public archives cover the position, with control results
  - path: findings/code/roman-j034215-471306-transient/archive_coverage_irsa_images_a.csv
    label: 'Every archive row found: IRSA image search, first half'
  - path: findings/code/roman-j034215-471306-transient/archive_coverage_irsa_images_b.csv
    label: The same, second half
  - path: findings/code/roman-j034215-471306-transient/archive_coverage_other.csv
    label: 'Every archive row found: all other archives'
  - path: findings/code/roman-j034215-471306-transient/spec_coverage.csv
    label: Roman prism exposures containing the position
  - path: findings/code/roman-j034215-471306-transient/tns_mirror_cone.txt
    label: Transient Name Server check through the Fink mirror, with the control
  - path: findings/code/roman-j034215-471306-transient/skydex_match.txt
    label: Skydex index check
  - path: findings/code/roman-j034215-471306-transient/cutflow_T_gap1089.csv
    label: Real versus scrambled-epoch and same-night control counts at each cut, program 1089
  - path: findings/code/roman-j034215-471306-transient/amend_counts_gap1089.csv
    label: Counts after the dated amendments
  - path: findings/code/roman-j034215-471306-transient/cat_candidates_gap1089.csv
    label: Catalogue-level candidate list of the field
  - path: findings/code/roman-j034215-471306-transient/CUTS_v2_2026-12-11.txt
    label: Cuts frozen before unblinding, with dated amendments
  - path: findings/code/roman-j034215-471306-transient/CUTS_v2_2026-12-11.json
    label: The same cuts as read by the code
  - path: findings/code/roman-j034215-471306-transient/run_n1433t1.sh
    label: Command sequence
  - path: findings/code/roman-j034215-471306-transient/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-j034215-471306-transient/t2lib.py
    label: Shared helpers
  - path: findings/code/roman-j034215-471306-transient/fields2.py
    label: Field definitions
  - path: findings/code/roman-j034215-471306-transient/calio.py
    label: Range reads of calibrated images
  - path: findings/code/roman-j034215-471306-transient/s3util.py
    label: Public bucket access
  - path: findings/code/roman-j034215-471306-transient/03_fetch_catalogs.py
    label: Download per-exposure catalogues
  - path: findings/code/roman-j034215-471306-transient/04b_gaia.py
    label: Gaia stars for vetoes
  - path: findings/code/roman-j034215-471306-transient/05_search.py
    label: Appear/disappear and flux-change selection with controls
  - path: findings/code/roman-j034215-471306-transient/07_post.py
    label: Frozen cuts and cut flow
  - path: findings/code/roman-j034215-471306-transient/07b_amend.py
    label: Dated amendments
  - path: findings/code/roman-j034215-471306-transient/10_list.py
    label: Candidate list
  - path: findings/code/roman-j034215-471306-transient/09_cand_rows.py
    label: Catalogue rows at a position
  - path: findings/code/roman-j034215-471306-transient/cls_cover.py
    label: Exposures covering a position
  - path: findings/code/roman-j034215-471306-transient/cls_lightcurve.py
    label: Forced photometry on calibrated images
  - path: findings/code/roman-j034215-471306-transient/cls_measure.py
    label: Aperture measurement and calibration
  - path: findings/code/roman-j034215-471306-transient/n1433_host.py
    label: Host and extinction queries
  - path: findings/code/roman-j034215-471306-transient/n1433_measure.py
    label: Per-date, per-detector results and motion
  - path: findings/code/roman-j034215-471306-transient/n1433_neighbours.py
    label: Neighbourhood
  - path: findings/code/roman-j034215-471306-transient/n1433_interp.py
    label: Blackbody and template checks
  - path: findings/code/roman-j034215-471306-transient/cls_fit.py
    label: Template classes and luminosity ranges used by n1433_interp.py
  - path: findings/code/roman-j034215-471306-transient/n1433_assets.py
    label: Cutouts for this page
  - path: findings/code/roman-j034215-471306-transient/12_crossmatch.py
    label: Catalogue cross-matches
  - path: findings/code/roman-j034215-471306-transient/spec_coverage.py
    label: Dispersed-exposure coverage
  - path: findings/code/roman-j034215-471306-transient/tns_mirror.py
    label: Cone search of the Fink copy of the Transient Name Server catalogue
  - path: findings/code/roman-j034215-471306-transient/coverage.py
    label: Archive coverage check
  repo: null
  data_inputs: 'Roman WFI program 1089 (CAR-922: Gap Filling Opportunities 1), L2 calibrated images and L4 per-exposure catalogues of 2026-11-05 and 2026-11-16/17, public bucket s3://stpubdata/roman/public/1089/
    (anonymous HTTPS), as listed on 2026-12-11. Catalogue and archive queries as logged in the files above.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1089 ''CAR-922: Gap Filling Opportunities 1'' (PI Christina Hedges, as listed by MAST); data processed and
    served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1089 (field containing NGC 1433)
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-11'
  sources:
  - 'Transient Name Server, through the public copy held by the Fink broker (82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec): nothing
    within 60 arcsec; nearest SN 2026ahvu (Type Ia, ATLAS26ncp, 2026-11-02) at 210 arcsec in the same galaxy. The Transient Name Server itself refuses scripted requests and was not queried'
  - 'SIMBAD (30 arcsec): none. NED: 18 infrared sources within 30 arcsec, nearest WISEA J034215.62-471303.8 at 3.5 arcsec (the clump to the north-west), none at the position. Gaia DR3 (5 arcsec): none.
    CatWISE (5 arcsec): none'
  - 'Legacy Surveys DR10 (5 arcsec): one source 3.2 arcsec away (r 20.5, the same clump). Euclid Q1/DR1 merged catalogue (5 arcsec): none'
  - 'Rubin alerts (ALeRCE, Fink): none within 5 arcsec. ZTF and Pan-STARRS do not observe this declination'
  - 'X-ray: Chandra Source Catalog 2 (30 arcsec): none; eROSITA-DE DR1: nearest source 59 arcsec away'
  - 'Solar System: JPL SB-ident from Roman''s own position at 2026-11-16 23:30 UT, 0 known objects within 0.25 deg; MPChecker (geocentric, 30 arcmin, V < 26): 0; MPC isolated tracklets within 0.6 deg and
    3 days: 0; SkyBoT (1 deg): 0; the source is stationary over 1.3 hours in any case'
  - 'Other Roman programs: MAST lists Roman data at this position only from program 1089 (264 products, 2026-11-05 to 2026-11-17)'
  - 'Skydex position index (commit 0955318, 433 findings): no entry within 30 arcsec; roman-wfi-transients-hendrik examined program 1089 and lists five rejected detections in this field, the nearest 97
    arcsec away; none is this source'
  - 'NOT CHECKED: AAVSO VSX (HTTP 403 to the scripted query, twice); ANTARES (HTTP 500); XMM archive (down); NOIRLab catalogue service (down); Lasair and Rubin Science Platform (accounts needed); pre-event
    Euclid, Legacy Surveys, VISTA and JWST MIRI images (not inspected); proprietary DECam and Gemini images of 2026-11; the Roman prism exposures'
  result: No catalogued source, alert or reported transient at this position. Queries were validated on known objects; the Transient Name Server check is indirect.
reported_to: not yet
---

## Evidence
- **How it was found.** A catalogue-level appear/disappear comparison of the per-exposure catalogues of Roman program 1089 between 2026-11-05 and 2026-11-16/17, with cuts frozen on 2026-12-11 before any field was unblinded and later amendments dated. After all cuts this is the only appearing source in the field seen in two or more filters (scrambled-epoch control: none in 4 comparisons). It was then measured on the calibrated images, which is the evidence used here.
- **Seven filters, two detectors.** Forced 0.2 arcsec aperture photometry on the night of 2026-11-16/17 (22:09 to 00:52 UT, 2.7 hours) detects the source at signal-to-noise 33 (F062), 24 (F087), 25 (F106), 12 (F129), 7 (F158), 5 (F184) and 2.6 (F213). It fell on detectors WFI02 and WFI05 at nine different pixel positions; the two detectors agree within 1.4 sigma in every filter. No exposure has a flagged pixel in the aperture.
- **Absent 11 days earlier.** The same photometry on 2026-11-05 (two passes, 15:03 to 18:16 and 21:43 to 22:46 UT, 54 exposures measured) is consistent with zero in every filter, in each pass separately. The 3 sigma limits are AB 26.7 (F062), 26.3 (F087), 26.6 (F106), 25.9 (F129), 25.6 (F158), 25.3 (F184) and 25.1 (F213). The pipeline catalogues have no source within 1 arcsec in any of the 118 exposures of that date that cover the position, and 39 detections on 2026-11-16/17.
- **It rose by more than 2.6 magnitudes in F062 in 11.0 days.**
- **It does not move.** Centroids in 27 exposures over 1.3 hours give a rate of (-0.002 ± 0.007, -0.002 ± 0.007) arcsec per hour east and north, a 2 sigma limit of 0.017 arcsec per hour. The position is 64 degrees from the ecliptic. That excludes a Solar System object.
- **Point-like.** The flux gained between the dates is the same in a 0.4 arcsec aperture as in a 0.2 arcsec one after the stellar aperture corrections (ratio 1.04 ± 0.06). The catalogue widths (0.19 to 0.28 arcsec) match those of neighbouring compact sources in the same exposures.
- **Where it is.** 147 arcsec from the nucleus of NGC 1433 (position angle 85 degrees), inside the galaxy's optical disk (SIMBAD major axis 5.5 arcmin). The images show many faint red point sources around it, as expected for resolved stars of the galaxy, and a clumpy object 2.7 to 3.5 arcsec to the north-west that is a bright mid-infrared source in WISE.

## Measured
Forced aperture photometry, means over the exposures of each date (AB magnitudes; limits are 3 sigma). "Gained" is the 2026-11-16/17 flux minus the 2026-11-05 flux in the same aperture:

| Filter | 2026-11-05 | 2026-11-16/17 | Flux (nJy) | Gained (nJy) | Gained (AB) |
|---|---|---|---|---|---|
| F062 | > 26.7 | 24.13 ± 0.03 | 811 ± 25 | 843 ± 35 | 24.09 ± 0.05 |
| F087 | > 26.3 | 24.16 ± 0.05 | 787 ± 33 | 864 ± 48 | 24.06 ± 0.06 |
| F106 | > 26.6 | 24.25 ± 0.04 | 723 ± 29 | 798 ± 39 | 24.15 ± 0.05 |
| F129 | > 25.9 | 24.50 ± 0.09 | 576 ± 48 | 671 ± 72 | 24.33 ± 0.12 |
| F158 | > 25.6 | 24.78 ± 0.16 | 444 ± 67 | 488 ± 98 | 24.68 ± 0.22 |
| F184 | > 25.3 | 24.94 ± 0.23 | 383 ± 81 | 446 ± 123 | 24.78 ± 0.30 |
| F213 | > 25.1 | (2.6 sigma) | 275 ± 107 | 465 ± 153 | 24.73 ± 0.36 |

- All covering exposures were measured in F062 (6 and 5), F087 (6 and 5) and F106 (18 and 15); six per date in the other filters. Exposures are 60 s each.
- The 2026-11-05 fluxes are slightly negative in every filter (mean -1.6 sigma): the 1 to 2 arcsec background annulus contains galaxy light and neighbours, so the direct fluxes are biased low by 30 to 190 nJy. The gained flux removes that bias and is the better estimate; it agrees with the catalogue's point-source magnitudes (24.05 to 24.21 in F062 to F129).
- The spectrum is flat from F062 to F106 and falls to the red. A blackbody at the redshift of NGC 1433 fits the seven gained fluxes with 7000 K (6250 to 7750 K at delta chi-square 4; chi-square 0.8 for 5 degrees of freedom). Line emission is not modelled; H-alpha lies inside F062.
- The plot shows the direct flux in each filter for the two passes of 2026-11-05 and for each detector on 2026-11-16/17.
- Milky Way reddening at the position is E(B-V) = 0.008 (IRSA dust service), which changes F062 by about 0.02 mag; no correction is applied.
- Neighbours: the clumpy object to the north-west is listed by the Legacy Surveys (3.2 arcsec away, r = 20.5) and AllWISE (3.5 arcsec, W1 15.8, W3 12.5, W4 9.6 Vega). About half a dozen F158 catalogue sources of AB 23.4 to 24.2 lie within 3 arcsec.

## Inferred
- **Luminosity if it is in NGC 1433.** NED gives a redshift of 0.00359. SIMBAD lists distances of 8.0 Mpc (Tully-Fisher) and 13.9 to 15.4 Mpc (from redshift); NED's redshift-independent distance table could not be reached. At 8.0, 14.5 and 15.4 Mpc the gained F062 flux corresponds to absolute magnitude -5.4, -6.7 and -6.9, and the projected distance from the nucleus is 6 to 11 kpc. A larger distance near 19 Mpc that we recall from recent compilations, and did not verify, would give -7.3.
- **Nova candidate.** That luminosity, the 7000 K colour and a rise of more than 2.6 mag in 11 days are what a classical nova near maximum in NGC 1433 would show. Other stellar outbursts in the galaxy at this luminosity (for example a luminous blue variable) are not excluded.
- **A background supernova is not excluded.** Supernova templates behind the disk reproduce the same seven fluxes and the rise: Type Ia at redshift 0.2 to 0.8 seen 4 to 16 days before maximum, Type II at 0.02 to 0.95, Type IIn at 0.05 to 1.4 and stripped-envelope types at 0.05 to 0.8, each with a peak luminosity normal for its class. One night of detections cannot separate these from a nova.
- **Galactic alternatives.** A dwarf nova would have to be fainter than AB 26.7 in quiescence, which for typical quiescent luminosities puts it tens of kiloparsecs out in the halo at Galactic latitude -51 degrees. A stellar flare is disfavoured by the detection in F129 and F158 with no quiescent counterpart, but the 2.7 hours of data do not test variability within the night.
- **Not SN 2026ahvu.** The Type Ia supernova reported in this galaxy on 2026-11-02 (ATLAS26ncp) is 210 arcsec away, on the other side of the nucleus.

## Confidence
- A real, stationary new point source on 2026-11-16/17: high. Seven filters, two detectors, nine pixel positions, absent in two passes 11 days earlier. Judgment call.
- Located in NGC 1433 rather than behind it: likely, from the position inside the disk and the luminosity it would have there. Not demonstrated.
- Class: nova candidate, not confirmed. No spectrum, no second epoch after the rise, no decline rate.
- Not previously reported: no match in the catalogues and alert lists below. The Transient Name Server was checked through a public mirror, not directly.

## Left out
- **The cut that let it through was changed after this field's counts were seen.** Under the cuts as frozen, this field returned no appearing source: a density cut meant for artefact clusters removed 92 percent of the rows here, because the field is a nearby galaxy with 15 to 30 exposures per date. The cut was re-ordered (amendment AM5, 2026-12-11 21:20 UT) from the cut-flow counts alone, before any candidate of this field had been looked at, and applied to every field and control. This source appears only after that change.
- **The controls are not all clean.** The scrambled-epoch control gives no source passing the same catalogue cuts in 4 comparisons; the same-night split control gives 10 in 4 comparisons, which were not examined (they may be asteroids or artefacts). The claim rests on the forced photometry, not on the catalogue counts.
- **The search is blind to most of this galaxy.** The density cut still removes crowded regions, sources on bright galaxy light have no separate catalogue row, and the search is catalogue-level. SN 2026ahvu, in the same field, was not returned by it. No efficiency for novae in NGC 1433 was measured.
- **One epoch.** The public data hold no Roman imaging of this position after 2026-11-17; MAST lists Roman data here only from program 1089.
- **No spectrum.** Nine Roman prism exposures of 123 s cover the position on 2026-11-16 (21:54 to 22:36 UT, WFI02 and WFI05) and sixteen on 2026-11-05. They exist only as Level-1 files at MAST and were not reduced. At AB 24.1 the expected signal-to-noise is low.
- **Pre-event images not inspected.** Euclid imaged the position on 2024-07-27 (its merged catalogue has no source within 5 arcsec); the Legacy Surveys, VISTA, GALEX and JWST MIRI (PHANGS, 2023) also cover it. None was examined beyond catalogue queries. The MAST query returned no HST image and no JWST near-infrared image containing the position. The Roman images of 2026-11-05 are the deepest pre-event limit used.
- **Contemporaneous ground data exist but are not public.** DECam exposures of 2026-11-13 to 11-17 (proprietary until 2028) and Gemini-South imaging of 2026-11-09 to 12-04 were found in the archives and not examined.
- **Checks that failed or were not made.** AAVSO VSX refused the scripted query twice (HTTP 403). NED's distance table, ANTARES, the XMM archive and the NOIRLab catalogue service were unavailable. Lasair and the Rubin Science Platform need accounts. ZTF and Pan-STARRS do not reach this declination.
- The forced-photometry errors come from random apertures in each crowded cutout and are about twice the catalogue errors; they were not tuned.

## Open questions
- Is it still there, and how fast does it fade, in any later image of NGC 1433?
- What do the prism exposures of 2026-11-16 show at this position?
- Is there a quiescent counterpart in deep pre-event images?

## Reproduce
Scripts, tables and logs are under `findings/code/roman-j034215-471306-transient/`. `run_n1433t1.sh` lists the commands in order; they read the public Roman bucket anonymously and query public archives. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, gwcs, astropy, sncosmo, matplotlib and pillow.
