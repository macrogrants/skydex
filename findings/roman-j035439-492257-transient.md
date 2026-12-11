---
id: roman-j035439-492257-transient
name: Roman J035439.20-492257.4
short_description: New point of light beside a distant galaxy, seen by Roman in six filters on one night and absent 12 days before
claim: 'Candidate extragalactic transient: a stationary point source at AB 25.7 to 26.7 in six Roman WFI filters on 2026-10-11, on two detectors 3.3 hours apart, absent on 2026-09-29 (AB > 27.6) and in
  Euclid images from 2024-2025, 1.3 arcsec from a galaxy with photometric redshift about 1.1; one night only, class unknown.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j035439-492257-transient/f106_before.webp
    label: 2026-09-29 · F106, mean of 4 exposures (N up, E left)
  - src: findings/assets/roman-j035439-492257-transient/f106_after_wfi01.webp
    label: 2026-10-11 18:00 UT · F106, detector WFI01
  - src: findings/assets/roman-j035439-492257-transient/f106_after_wfi10.webp
    label: 2026-10-11 21:16 UT · F106, detector WFI10
  - src: findings/assets/roman-j035439-492257-transient/f129_before.webp
    label: 2026-09-29 · F129
  - src: findings/assets/roman-j035439-492257-transient/f129_after_wfi01.webp
    label: 2026-10-11 · F129, detector WFI01
  - src: findings/assets/roman-j035439-492257-transient/f087_after_wfi10.webp
    label: 2026-10-11 · F087, detector WFI10
  cutout_label: Roman WFI · one linear stretch per filter · the galaxy to the south-west is the likely host
  fov_arcsec: 6.7
  scale_label: 1" (9 Roman pixels)
coords:
  ra_deg: 58.66332
  dec_deg: -49.38262
  epoch_mjd: 61324.85
identifiers:
- Roman program 1062 transient candidate T03
- ICRS 58.66332 -49.38262
summary_rows:
- label: brightness
  value: AB 25.70 ± 0.04 (F106)
  dim: 26.72 (F062), 25.83 (F087), 25.76 (F129), 25.97 (F158), 26.12 (F184)
- label: before
  value: AB > 27.6 to 28.1 on 2026-09-29
  dim: '3 sigma, all six filters; Euclid 2024-2025: no source'
- label: detections
  value: 6 filters, 2 detectors, 3.3 h apart
  dim: signal-to-noise 8 to 25 per filter; one night
- label: motion
  value: < 0.006 arcsec/h
  dim: 2 sigma, between the two visits
- label: likely host
  value: galaxy 1.31 arcsec away
  dim: photometric redshift 1.0 to 1.2; no spectroscopic redshift
- label: class
  value: unknown
  dim: absolute magnitude about -17.9 if z = 1.1 (inferred)
viewer_data:
  export_pill: New source in six Roman filters on 2026-10-11 · absent 12 days earlier
  plot:
    mode: spectrum
    x_label: Filter pivot wavelength (micron)
    y_label: Forced aperture flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: 2026-09-29 visit a (WFI01)
      color: '#94a3b8'
      style: points
      points:
      - - 0.62
        - 21.3
        - 10.6
      - - 0.869
        - 18.7
        - 10.7
      - - 1.06
        - 12.1
        - 12.4
      - - 1.293
        - 13.9
        - 11.7
      - - 1.577
        - 0.9
        - 13.6
      - - 1.842
        - -2.5
        - 15.4
    - label: 2026-09-29 visit b (WFI01)
      color: '#64748b'
      style: points
      points:
      - - 0.62
        - 17.5
        - 9.0
      - - 0.869
        - -2.7
        - 12.9
      - - 1.06
        - 1.8
        - 12.4
      - - 1.293
        - 4.5
        - 12.4
      - - 1.577
        - 11.4
        - 12.3
      - - 1.842
        - 20.7
        - 15.5
    - label: 2026-10-11 visit a (WFI01)
      color: '#dc2626'
      style: points
      points:
      - - 0.62
        - 73.7
        - 12.5
      - - 0.869
        - 168.2
        - 11.8
      - - 1.06
        - 189.9
        - 10.6
      - - 1.293
        - 186.1
        - 12.4
      - - 1.577
        - 162.9
        - 11.6
      - - 1.842
        - 101.6
        - 15.0
    - label: 2026-10-11 visit b (WFI10)
      color: '#ea580c'
      style: points
      points:
      - - 0.62
        - 74.5
        - 9.8
      - - 0.869
        - 170.8
        - 10.8
      - - 1.06
        - 190.8
        - 11.2
      - - 1.293
        - 175.6
        - 12.0
      - - 1.577
        - 131.9
        - 12.6
      - - 1.842
        - 149.3
        - 12.9
reproduce:
  command: sh findings/code/roman-j035439-492257-transient/run_t03.sh
  files:
  - path: findings/code/roman-j035439-492257-transient/photometry.csv
    label: Forced photometry per visit and filter (the plotted points)
  - path: findings/code/roman-j035439-492257-transient/forced_summary.csv
    label: Forced photometry per date and filter with limits
  - path: findings/code/roman-j035439-492257-transient/forced_exposures.csv
    label: Forced photometry per exposure
  - path: findings/code/roman-j035439-492257-transient/measure_T03.txt
    label: Motion limit, neighbours and host measurements, nearby Gaia stars
  - path: findings/code/roman-j035439-492257-transient/shape_T03.csv
    label: Aperture ratios and point-source checks
  - path: findings/code/roman-j035439-492257-transient/counts_summary.csv
    label: Real versus scrambled-epoch and same-epoch control counts at each selection stage
  - path: findings/code/roman-j035439-492257-transient/am3_real.csv
    label: Forced-photometry confirmation of the 10 real candidates
  - path: findings/code/roman-j035439-492257-transient/am3_control.csv
    label: The same confirmation on 8 control candidates
  - path: findings/code/roman-j035439-492257-transient/CUTS_preregistered.txt
    label: Cuts written before the search, with dated amendments
  - path: findings/code/roman-j035439-492257-transient/xmatch_T03.json
    label: SIMBAD, NED, Gaia, CatWISE, Legacy Surveys and Solar System cross-matches
  - path: findings/code/roman-j035439-492257-transient/tns_mirror_cone.txt
    label: Transient Name Server check through the Fink mirror, with the control
  - path: findings/code/roman-j035439-492257-transient/t03_image_photometry.csv
    label: Euclid host photometry and limits at the position
  - path: findings/code/roman-j035439-492257-transient/t03_decam_forced_photometry.csv
    label: Limits from public DECam exposures after the event
  - path: findings/code/roman-j035439-492257-transient/nsc_dr2_near_position.csv
    label: NOIRLab Source Catalog DR2 entries within 10 arcsec
  - path: findings/code/roman-j035439-492257-transient/t03_lsst_alert_nights.csv
    label: Rubin alert coverage near the position
  - path: findings/code/roman-j035439-492257-transient/archive_summary_T03.csv
    label: Which public archives cover the position, with control results
  - path: findings/code/roman-j035439-492257-transient/run_t03.sh
    label: Command sequence
  - path: findings/code/roman-j035439-492257-transient/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-j035439-492257-transient/tlib.py
    label: Shared helpers
  - path: findings/code/roman-j035439-492257-transient/fields.py
    label: Field and epoch definitions
  - path: findings/code/roman-j035439-492257-transient/s3util.py
    label: Public bucket access
  - path: findings/code/roman-j035439-492257-transient/01_fetch_catalogs.py
    label: Download per-exposure catalogues
  - path: findings/code/roman-j035439-492257-transient/03_select.py
    label: Appear/disappear selection
  - path: findings/code/roman-j035439-492257-transient/04_gaia.py
    label: Gaia stars for vetoes
  - path: findings/code/roman-j035439-492257-transient/05_veto_summary.py
    label: Vetoes and real-versus-control counts
  - path: findings/code/roman-j035439-492257-transient/05b_make_cands.py
    label: Candidate lists
  - path: findings/code/roman-j035439-492257-transient/06_forced.py
    label: Forced photometry on calibrated images
  - path: findings/code/roman-j035439-492257-transient/08_forced_summary.py
    label: Forced-photometry confirmation
  - path: findings/code/roman-j035439-492257-transient/07_crossmatch.py
    label: Catalogue cross-matches
  - path: findings/code/roman-j035439-492257-transient/16_t03_measurements.py
    label: Motion, neighbours, host
  - path: findings/code/roman-j035439-492257-transient/14_shape_checks.py
    label: Point-source checks
  - path: findings/code/roman-j035439-492257-transient/27_skycell_coverage.py
    label: Coverage by other Roman programs
  - path: findings/code/roman-j035439-492257-transient/50_skydex_t03_assets.py
    label: Cutouts and plot for this page
  - path: findings/code/roman-j035439-492257-transient/tns_mirror.py
    label: Cone search of the Fink copy of the Transient Name Server catalogue
  - path: findings/code/roman-j035439-492257-transient/followup_t03.py
    label: Archive image photometry at the position
  repo: null
  data_inputs: 'Roman WFI program 1062 (CAR-915: Early Demonstration of HLTDS observation strategy and performance), L2 calibrated images and L4 per-exposure catalogues of 2026-09-29 and 2026-10-11, public
    bucket s3://stpubdata/roman/public/1062/ (anonymous HTTPS), as listed on 2026-12-11. Euclid Q1/DR1 images and catalogues (IRSA); DECam public exposures (NOIRLab).'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1062 ''CAR-915: Early Demonstration of HLTDS observation strategy and performance'' (PI Rebekah Hounsell);
    data processed and served by the Roman Science Operations Center at STScI (MAST). Pre-event images: Euclid (ESA), via IRSA.'
  measured_by: '@pmcao, with the analysis carried out by Claude (AI agents) on the public L2 and L4 products'
  found_by: '@pmcao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1062 (HLTDS demonstration field)
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-11'
  sources:
  - 'Transient Name Server, through the public copy held by the Fink broker (28,369 objects of 2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at 0.03 arcsec): nothing within
    60 arcsec; nearest AT 2026amqv at 374 arcsec. The Transient Name Server itself refuses scripted requests and was not queried directly'
  - 'SIMBAD (5 arcsec): none. NED: 7 WISE sources within 30 arcsec, nearest 10.5 arcsec, none at the position. Gaia DR3: none'
  - 'Legacy Surveys DR10 and DES DR2: only the host galaxy, 1.37 arcsec away. CatWISE: nearest source 4.3 arcsec'
  - 'Rubin alerts (ALeRCE, Fink): none within 5 arcsec; no alert coverage near the event date, alerts resume 2026-10-30'
  - 'ZTF: does not observe this declination (the ALeRCE query run by the Skydex checker returns nothing within 15 arcsec, as expected)'
  - 'NOIRLab Source Catalog DR2 (6 arcsec): three single-exposure entries from 2013-12-13 and 2014-01-23 at 1.0, 2.9 and 5.7 arcsec (r 22.9, g 22.5, z 22.6), each 0.24 to 0.31 arcsec wide; none of 1,175
    repeatedly detected sources within 4.8 arcmin is narrower than 0.5 arcsec, so they are read as detector artefacts or cosmic rays, not sources'
  - 'X-ray (HEASARC pointings, Chandra CSC, 4XMM, eROSITA-DE DR1, 2RXS): no source'
  - 'Solar System: JPL SB-ident (geocentric) nearest known object 1883 arcsec away; the source is stationary over 3.3 hours in any case'
  - 'Other Roman programs: a sky-cell search of all 53 programs finds no coverage of the position other than program 1062 on these two dates'
  - 'Skydex position index (commit af56481, 385 findings): no entry within 10 arcmin; roman-wfi-transients-hendrik searched the same program and does not list this source'
  - 'NOT CHECKED: proprietary DECam and VST images after the event; the Roman prism exposures; ASKAP radio images (login required)'
  result: No catalogued source, alert or reported transient at this position. Queries were validated on known objects; the Transient Name Server check is indirect.
reported_to: not yet
---

## Evidence
- **How it was found.** A two-filter appear/disappear comparison of the per-exposure catalogues of Roman program 1062 between 2026-09-29 and 2026-10-11, with cuts written down beforehand and later amendments dated. Ten real candidates (nine appearing, one disappearing) reached a forced-photometry confirmation on the calibrated images; this source is the only one that passed. The same confirmation applied to eight candidates from scrambled-epoch controls passed none.
- **Six filters, two detectors.** Forced 0.2 arcsec aperture photometry on 2026-10-11 detects the source in F062, F087, F106, F129, F158 and F184 at signal-to-noise 8 to 25 per filter. The field was visited twice that night, 3.3 hours apart, and the source fell on a different detector each time (WFI01, then WFI10); the two visits agree within 2 sigma in five filters and differ by 2.4 sigma in F184.
- **Absent 12 days earlier.** The same photometry on 2026-09-29 (two visits, WFI01) gives 3 sigma limits of AB 27.6 to 28.1 in every filter. F062 shows 19 ± 7 nJy on that date (2.8 sigma), which is not a detection.
- **Absent in older deep images.** Euclid images from 2024-07 to 2025-01 show the neighbouring galaxy and no source at this position: 5 sigma limits VIS > 28.2 (formal), Y > 25.9, J > 25.8. A 3.2 sigma H-band flux of AB 26.2 at the position is 3 percent of the galaxy's flux and is read as its wing.
- **It does not move.** The position shifts by (-0.002 ± 0.006, +0.002 ± 0.006) arcsec between the two visits of 2026-10-11, a 2 sigma limit of 0.006 arcsec per hour. That excludes a Solar System object.
- **Point-like.** The pipeline classes it as not extended in 17 of its 20 catalogue detections, and its catalogue position scatters by 0.01 to 0.02 arcsec.

## Measured
Forced aperture photometry, means over the exposures of each date (AB magnitudes; limits are 3 sigma):

| Filter | 2026-09-29 | 2026-10-11 | Signal-to-noise |
|---|---|---|---|
| F062 | > 28.1 | 26.72 ± 0.11 | 9.6 |
| F087 | > 27.9 | 25.83 ± 0.05 | 21.3 |
| F106 | > 27.9 | 25.70 ± 0.04 | 24.7 |
| F129 | > 27.9 | 25.76 ± 0.05 | 21.0 |
| F158 | > 27.8 | 25.97 ± 0.10 | 10.7 |
| F184 | > 27.6 | 26.12 ± 0.14 | 7.9 |

- The plot shows the flux in each filter for each of the four visits separately.
- A resolved galaxy lies 1.312 ± 0.004 arcsec away toward position angle 238 degrees: Kron AB 26.3 (F062), 24.5 (F087), 23.5 (F106), 23.1 (F129), 22.7 (F158), 22.5 (F184). In Euclid it has VIS 25.38, Y 23.34, J 22.79, H 22.32.
- Public DECam medium-band images from 2026-10-12 to 10-18 show nothing at the position to 5 sigma limits of 22.4 to 24.2, which is 1.5 to 3 mag too shallow to see it.

## Inferred
- **Host and redshift.** The galaxy 1.3 arcsec away is the likely host. It has no spectroscopic redshift. Photometric estimates: Euclid deep 1.08 (70 percent interval 0.98 to 1.21), Euclid wide 1.20 (1.05 to 1.34), Legacy Surveys 0.99 (0.76 to 2.17). Euclid grism candidates disagree between releases (1.25, 1.32, 1.82).
- **Luminosity.** If the redshift is about 1.1, the offset is about 11 kpc in projection and F106 samples rest-frame light near 0.5 micron at an absolute magnitude of about -17.9. That is in the range of supernovae, including a Type Ia about a magnitude from maximum, and does not separate the classes.
- **Colour.** The spectrum peaks in F106 to F129 and is a magnitude fainter in F062. One night cannot say whether it is rising or fading.

## Confidence
- A real, stationary new source on 2026-10-11: high. Six filters, two detectors, absent in Roman 12 days earlier and in Euclid one to two years earlier. Judgment call.
- Extragalactic transient associated with the neighbouring galaxy: likely, from the 1.3 arcsec offset. A foreground or background object by chance alignment is not excluded.
- Class: unknown. No light curve, no spectrum examined.
- Not previously reported: no match in the catalogues and alert lists below. The Transient Name Server was checked through a public mirror, not directly.

## Left out
- The search that found it is incomplete: it recovered 1 of 5 transients others have reported in a different Roman field and missed AT 2026ahmo in this one, because a pipeline image flag carried by about 13 percent of catalogue rows is rejected by its quality cuts.
- The forced-photometry confirmation was added on the day of the search, after the candidate list existed; it was applied identically to the control candidates. Two implementation changes were made because of this source: the minimum distance from the detector edge was relaxed from 40 to 20 pixels, since it lies at x = 4062 on WFI10 in the second visit, and apertures touching one bad pixel are kept, since one unstable pixel sits at the aperture edge there. Neither changes a cut value; the first visit on WFI01 is unaffected and gives the same fluxes.
- Ten of the 20 catalogue detections carry a non-zero pipeline image flag. The forced photometry does not use the catalogue flags; it rejects exposures by the data-quality array at the aperture.
- The DECam survey images of 2013 to 2020 at this position (8 g, 8 r, 4 i and 24 z exposures in the Legacy Surveys) were not inspected by eye; the catalogues built from them show only the host and the three narrow single-exposure entries described under Corrections.
- Six Roman prism exposures cover the position on the detection night. They have not been examined.
- Deeper ground-based images exist on about twenty nights after the event (DECam g/r/i/z, VST g/r/i) but are proprietary until 2027 to 2029.
- The RAPID pipeline reported three other transients from the same Roman visit to the Transient Name Server (the nearest, AT 2026amqv, is 374 arcsec away). This source is not among them.

## Open questions
- What do the prism exposures of 2026-10-11 show at this position and for the host?
- Is it in later Roman visits to this field, if any are released?
- The host's redshift.

## Reproduce
Scripts, tables and logs are under `findings/code/roman-j035439-492257-transient/`. `run_t03.sh` lists the commands in order; they read the public Roman bucket anonymously and query public archives. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, gwcs, roman_datamodels, astropy and pillow.

## Corrections
- 2026-12-11, same day as publication: the catalogue check wrongly listed ZTF alerts as searched; ZTF does not observe this declination. Added the NOIRLab Source Catalog DR2, which has three single-exposure entries from 2013-2014 within 6 arcsec of the position. They are a fifth as wide as real sources in the same catalogue (0.24 to 0.31 arcsec against a median of 1.5) and are read as artefacts; that three fall this close together is not explained (0.04 expected by chance), and a detector defect repeating at the same survey pointing is a guess. No measurement changed.
