---
id: at-2026anfj-rubin-nuclear-transient
name: AT 2026anfj
short_description: "Blue flare at the centre of a faint distant galaxy, found in Rubin alerts; possible tidal disruption event"
claim: "AT 2026anfj (Rubin diaObject 171303964721020940) is a candidate nuclear transient: a blue point source (g - r = -0.18) 0.07 arcsec from the centre of a faint galaxy (r = 23.28), detected 148 times on 4 nights from 2026-12-06 in the Rubin public alert stream. Its class is not known: a tidal disruption event, a young core-collapse supernova and an AGN flare all remain possible, and it has no spectrum."
claim_type: new discovery
kind: nuclear transient candidate (possible tidal disruption event)
moving: false

discoverer: "@ncvedi"
discovered_date: "2026-12-10"

viewer: data-plot

images:
  cutout: null
  cutout_label: null
  fov_arcsec: 30
  survey: legacy
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null

coords:
  ra_deg: 151.381179
  dec_deg: 1.342218
  epoch_mjd: 61380.265      # first Rubin detection, 2026-12-06 06:21:36 UTC

identifiers:
  - "AT 2026anfj"
  - "Rubin diaObject 171303964721020940"
  - "ANTARES ANT2026xga75teacsyt"
  - "Legacy Surveys DR10 10995470877859736 (host galaxy)"

summary_rows:
  - label: first seen
    value: "2026-12-06 06:21 UTC, u = 22.71 +- 0.15"
    dim: "first of 148 Rubin alert detections on 4 nights (6-9 Dec), u g r i z"
  - label: brightness
    value: "g 23.0, r 23.2, i 23.3, steady; u 22.65 to 23.02"
    dim: "nightly means of difference-image flux, AB mag"
  - label: colour
    value: "g - r = -0.18, -0.13, -0.20"
    dim: "6, 7 and 8 Dec; u - g went from -0.39 to +0.01 over 3 days"
  - label: position
    value: "0.07 arcsec from the galaxy centre"
    dim: "Legacy Surveys DR10; single Rubin detections scatter by 0.11 arcsec"
  - label: host
    value: "faint compact galaxy, r = 23.28, g - r = 0.84"
    dim: "photometric redshift 0.59 (0.46-0.82, LS DR8); no catalogued AGN"
  - label: luminosity
    value: "M_g about -19 (-18.6 to -19.9)"
    dim: "inferred from the host photometric redshift; no spectrum"
  - label: before
    value: "no Rubin alert at the position before 6 Dec"
    dim: "nearest earlier alerts: 2.3 arcmin away on 13 Jun, 4.3 arcmin away on 11 Nov 2026"
  - label: class
    value: "not known"
    dim: "tidal disruption event, young core-collapse supernova or AGN flare"

viewer_data:
  export_pill: "AT 2026anfj · blue transient on a galaxy nucleus · Rubin alerts, 148 detections on 4 nights · reported to TNS 2026-12-13"
  plot:
    mode: timeseries
    x_label: "Days since first detection (2026-12-06 06:21 UTC)"
    y_label: "AB magnitude (Rubin difference image, nightly mean)"
    invert_y: true
    x_min: -0.3
    x_max: 3.4
    legend_pos: bottom-right
    series:
      - label: "u"
        color: '#7c3aed'
        style: line+points
        points: [[0.002, 22.655, 0.089], [1.057, 22.905, 0.086], [2.075, 22.981, 0.062], [3.057, 23.017, 0.055]]
      - label: "g"
        color: '#2563eb'
        style: line+points
        points: [[0.015, 23.049, 0.039], [1.027, 23.036, 0.036], [2.019, 23.010, 0.036], [3.066, 23.011, 0.039]]
      - label: "r"
        color: '#059669'
        style: line+points
        points: [[0.021, 23.228, 0.025], [1.026, 23.166, 0.037], [2.025, 23.207, 0.027]]
      - label: "i"
        color: '#d97706'
        style: line+points
        points: [[1.032, 23.325, 0.035], [2.035, 23.286, 0.028], [3.060, 23.321, 0.136]]
      - label: "z"
        color: '#dc2626'
        style: points
        points: [[2.006, 23.016, 0.208]]

reproduce:
  command: "python3 findings/code/at-2026anfj-rubin-nuclear-transient/reproduce.py --write-csv"
  files:
    - path: findings/code/at-2026anfj-rubin-nuclear-transient/reproduce.py
      label: Queries ALeRCE, ANTARES and NOIRLab Data Lab and recomputes every number in this entry
    - path: findings/code/at-2026anfj-rubin-nuclear-transient/reproduce_output.txt
      label: Output of reproduce.py, run 2026-12-13
    - path: findings/code/at-2026anfj-rubin-nuclear-transient/detections.csv
      label: The 148 Rubin alert detections (difference-image PSF flux, position, reliability)
    - path: findings/code/at-2026anfj-rubin-nuclear-transient/nightly.csv
      label: Nightly weighted means per band (the plotted points)
  repo: null
  data_inputs: "Public, anonymous APIs: ALeRCE LSST (lightcurve_api/detections, object_api/list_objects), ANTARES (v1 locus record, v2 loci cone search), NOIRLab Astro Data Lab TAP (ls_dr10.tractor, ls_dr8.tractor + ls_dr8.photo_z)."

credit:
  observed_by: "Vera C. Rubin Observatory, LSSTCam (public alert stream, COSMOS deep drilling field); host photometry from the DESI Legacy Imaging Surveys DR10"
  measured_by: "@ncvedi (with AI coding agent assistance), from alert data served by the ALeRCE, Fink and ANTARES brokers"
  found_by: "@ncvedi"

data:
  survey: "Rubin LSST alert stream + DESI Legacy Imaging Surveys"
  release: "Rubin public alerts 2026-12-06 to 2026-12-09 / Legacy Surveys DR10 (Tractor) / Legacy Surveys DR8 photometric redshifts"
  usage_rules: "Rubin alerts are world-public; Legacy Surveys catalogues are public. No images are republished here."

known_check:
  date: "2026-12-13"
  sources:
    - "Transient Name Server: position search, 10 arcsec, by browser (2026-12-11 07:07 UTC): no object; object page for AT 2026anfj read 2026-12-13: only this report, no classification or spectrum"
    - "Broker cross-matches to TNS public objects, Milliquas, Veron and VSX: ANTARES catalogue matches (2026-12-10, rechecked 2026-12-13: none) and Fink xm_tns_fullname (2026-12-10: none)"
    - "ALeRCE, Fink and ANTARES object records for the diaObject (2026-12-10 and 2026-12-13)"
    - "VizieR 2 arcsec cones (2026-12-10): Milliquas v8, SDSS DR16Q and DR16, COSMOS2020, Chandra COSMOS Legacy, eFEDS and eRASS1, AllWISE and CatWISE2020, GALEX, AAVSO VSX: no match"
    - "SIMBAD 5 arcsec cone (2026-12-10): no match"
    - "ATel full text of #17200 to #18190 (567 of 991 readable; 2026-12-10): no mention"
    - "arXiv API searches on Rubin tidal disruption events, COSMOS deep-field transients and LSST nuclear transients (2026-12-10): no mention"
    - "Web search for the diaObjectId, ANTARES locus name and coordinates (2026-12-10): no mention"
    - "Skydex: merged findings (main at d4d9b16) and all 22 open pull requests (2026-12-13): no entry at this position or with these identifiers"
  result: "No earlier report of this transient. The TNS name AT 2026anfj comes from this discovery report (2026-12-13). The host galaxy has no SIMBAD entry and no AGN listing. Not checked: TNS AstroNotes, Lasair (expired certificate on 2026-12-10), ADS full text, the remaining 424 ATels of that range, the Rubin community forum, and the ZTF archive."

reported_to: "Transient Name Server, 2026-12-13 08:26 UTC: AT 2026anfj (https://www.wis-tns.org/object/2026anfj)"
---

## Evidence

- 148 alert detections on four consecutive nights (2026-12-06 to 2026-12-09) in all of u, g, r, i and z, from different visits and detectors. Rubin's reliability score has a median of 0.95 (minimum 0.52); no detection is flagged as a dipole or as negative.
- The source does not move: single detections scatter by 0.11 arcsec (median) about the mean position, and the mean lies 0.07 arcsec from the Legacy Surveys DR10 centroid of the galaxy, with no other DR10 source within 2 arcsec.
- It is not a subtraction residue of the galaxy: the difference-image flux is 2.8 times the galaxy's own flux in g and about equal to it in r, and the galaxy is a compact source (Tractor type REX, half-light radius 0.20 arcsec) with clean deblending (fracflux_r 0.004).
- Science, template and difference cutouts were inspected by eye for four epochs: a point source at the centre of the galaxy in the science and difference images, with no dipole or edge artefact.
- The colour stays blue in the difference flux: g - r = -0.18, -0.13 and -0.20 on 6, 7 and 8 December.

## Measured

| Quantity | Value | Source |
| --- | --- | --- |
| Position (ICRS, mean of 148 detections) | RA 151.381179, Dec +1.342218 (10:05:31.483 +01:20:31.98) | Rubin alerts (ALeRCE) |
| First detection | 2026-12-06 06:21:36 UTC (MJD 61380.265), u = 22.71 +- 0.15 | Rubin alerts |
| Last detection so far | 2026-12-09 07:56:49 UTC; no newer alert by 2026-12-13 08:44 UTC | ALeRCE, ANTARES |
| u (nightly means, 6-9 Dec) | 22.65 +- 0.09, 22.90 +- 0.09, 22.98 +- 0.06, 23.02 +- 0.05 | Rubin difference images |
| g | 23.05 +- 0.04, 23.04 +- 0.04, 23.01 +- 0.04, 23.01 +- 0.04 | Rubin difference images |
| r (6-8 Dec) | 23.23 +- 0.02, 23.17 +- 0.04, 23.21 +- 0.03 | Rubin difference images |
| i (7-9 Dec) | 23.32 +- 0.03, 23.29 +- 0.03, 23.32 +- 0.14 | Rubin difference images |
| z (8 Dec, one detection) | 23.02 +- 0.21 | Rubin difference images |
| u - g | -0.39 +- 0.10, -0.13 +- 0.09, -0.03 +- 0.07, +0.01 +- 0.07 | nightly means |
| Offset from the galaxy centre | 0.069 arcsec (dRA -0.003, dDec +0.069) | Rubin vs Legacy Surveys DR10 |
| Host galaxy | REX, g 24.12, r 23.28, i 23.01, z 22.84; W1 S/N 3.7, W2 S/N 0.7 | Legacy Surveys DR10 Tractor |
| Host photometric redshift | median 0.59, 68% range 0.46-0.82 | Legacy Surveys DR8 photo-z |

## Inferred

- At the host's photometric redshift (flat Lambda-CDM, H0 = 70, Omega_m = 0.3, flat-spectrum K-correction, no dust) the transient peaks near M_g = -19.2 (range -18.6 to -19.9) and the host has M_r about -18.9 (-18.3 to -19.6), a low-mass galaxy. Both rest on a photometric redshift with a broad error and should be treated as rough.
- The host's WISE colour is not AGN-like (W1 - W2 = -0.27 Vega, against the 0.8 cut of Stern et al. 2012), but W2 is barely detected, so this is weak evidence.
- A blue colour that holds steady in g - r while the u band fades by 0.36 mag in three days fits a tidal disruption event, and also fits a young core-collapse supernova cooling after shock breakout.

## Confidence

The transient is real and nuclear to within the astrometry: four nights, five bands, a steady position and clean cutouts. What it is remains open. Judgment, not computed: roughly one chance in four that it is a tidal disruption event; the rest is mostly a young core-collapse supernova in the centre of a small galaxy or an AGN flare in a faint host. Only a spectrum settles it.

## Left out

- Found by searching all Rubin public alerts that the Fink broker tagged as new extragalactic candidates from 2026-02-24 to 2026-12-09 for brightenings centred on a galaxy nucleus.
- Onset date: AT 2026anfj appeared on the first night of the field's new season. Rubin alerts lie 2.3 to 3.2 arcmin from the position on 13-14 June 2026 and 4.3 to 4.6 arcmin away on 11 November 2026, with none at the position; alerts alone cannot show that those visits covered the exact position, so the start of the event is not constrained.
- The TNS discovery remarks (filed 2026-12-13) say the last earlier Rubin alerts within 15 arcmin were on 2026-04-15. That date came from a broker-tagged subset of alerts; the fuller ANTARES and ALeRCE lists above show later alerts nearby.
- ALeRCE's beta stamp classifier labels the first stamp "bogus" (0.81). Not used: the cutouts show a clean point source and the object is detected on four nights.
- The TNS remarks quote a photometric redshift of 0.55 (from the broker cross-match); the Data Lab LS DR8 table gives a median of 0.59 (68%: 0.46-0.82). The two agree within the error.
- Fink's light-curve endpoint returned 88 of the 148 detections (7 December missing); the ALeRCE detections are used throughout.
- The single z-band detection is plotted but not used in any colour.

## Open questions

- An optical spectrum (an 8-m class telescope, given 23 mag) to classify it and measure the host redshift.
- The light curve over the next one to two weeks: a tidal disruption event should stay blue and fade slowly; a supernova should redden and fade.
- Rubin's own forced photometry at the position on earlier visits (from data releases), which would date the onset.
- X-ray or UV follow-up, which would help separate a tidal disruption event from a supernova.

## Reproduce

`python3 findings/code/at-2026anfj-rubin-nuclear-transient/reproduce.py --write-csv` (needs numpy and pandas) queries the public APIs listed under `reproduce.data_inputs`, prints every number above and rewrites `detections.csv` and `nightly.csv`. Its output from 2026-12-13 is in `reproduce_output.txt`.

## Corrections

None yet.
