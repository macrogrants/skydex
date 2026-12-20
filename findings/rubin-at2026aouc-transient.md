---
id: rubin-at2026aouc-transient
name: Rubin LSSTCam AT 2026aouc
short_description: WIS-TNS AT 2026aouc (Other, g,i,r,z, 279 dets, 13.05 d, peak 22.671 AB) in COSMOS Rubin/LSST
  alerts
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aouc (Report No. 338405, submitted
  as other transient (Other)) from public Vera C. Rubin Observatory / LSSTCam difference-imaging alerts via
  Fink (LSST-AP-DO-171303966714363938, COSMOS field). Clean positive detections (S/N >= 5, no negative/dipole/pixel/glint/SSObject
  flags): 279 epochs across g,i,r,z-LSST over 13.05 d (first 2026-12-06 06:36:48 UTC at r=23.566 AB; peak i=22.671
  AB, flux ratio 3.51x). Dark/hostless at the exact position in Legacy Survey DR10 (orange galaxy ~7 arcsec
  E, faint smudge ~5 arcsec S). Steady/slightly peaking 4-band plateau with r-band brightening at Day 13; no
  forced-photometry detections before MJD 61365. Cross-checks yielded 0 Gaia DR3, VSX, GCVS, Milliquas, X3HSP,
  X4LAC, SIMBAD, or SkyBoT matches prior to submission. Caveat: unclassified pending spectroscopy; flat 13.05
  d plateau without pre-rise non-detection.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao'
discovered_date: '2026-12-20'
viewer: data-plot
images:
  crosshair: true
  fov_arcsec: 15.0
  scale_label: 3" (30 DR10 pixels)
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 150.886977 +2.438436
  cutouts:
  - src: findings/assets/rubin-at2026aouc-transient/dr10_cutout.jpg
    label: Legacy Survey DR10 (15" FOV) · AT 2026aouc
coords:
  ra_deg: 150.886977
  dec_deg: 2.438436
  epoch_mjd: 61380.2756
identifiers:
- AT 2026aouc
- TNS Report 338405
- LSST-AP-DO-171303966714363938
- ICRS 150.886977 +2.438436
summary_rows:
- label: WIS-TNS
  value: AT 2026aouc (Report No. 338405)
  dim: 'Category: Other · Filed 2026-12-20 UTC · First r=23.566 AB'
- label: Rubin/LSST
  value: 279 clean dets · g,i,r,z · 13.05 d
  dim: Peak i=22.671 AB (3102.1 nJy) · ratio 3.51x
- label: First epoch
  value: 2026-12-06 06:36:48 UTC
  dim: MJD 61380.2756 · internal LSST-AP-DO-171303966714363938
- label: Archival vet
  value: 0 Gaia DR3 / VSX / GCVS / MQ / X3HSP / X4LAC / SkyBoT
  dim: Unclaimed on live WIS-TNS API (15") prior to submission; no spectrum
viewer_data:
  export_pill: AT 2026aouc (Other) · 279 LSST g,i,r,z dets · 13.05 d · peak 22.67 AB
  plot:
    mode: timeseries
    x_label: Days since MJD 61380.28
    y_label: Difference flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: LSST g-band (n=1, 1 nightly)
      color: '#16a34a'
      style: points
      points:
      - - 9.0076
        - 883.44
        - 140.19
    - label: LSST i-band (n=163, 5 nightly)
      color: '#db2777'
      style: points
      points:
      - - 0.0489
        - 1831.37
        - 236.54
      - - 2.0276
        - 1941.48
        - 38.81
      - - 3.0496
        - 1940.14
        - 129.05
      - - 8.9786
        - 2308.22
        - 51.85
      - - 12.9806
        - 2110.74
        - 31.32
    - label: LSST r-band (n=88, 6 nightly)
      color: '#ea580c'
      style: points
      points:
      - - 0.0047
        - 1414.54
        - 50.14
      - - 2.0152
        - 1458.78
        - 39.34
      - - 8.0498
        - 1320.52
        - 147.89
      - - 9.014
        - 1562.95
        - 40.98
      - - 11.0257
        - 1300.8
        - 54.52
      - - 13.0208
        - 1442.27
        - 37.08
    - label: LSST z-band (n=27, 3 nightly)
      color: '#2563eb'
      style: points
      points:
      - - 1.995
        - 2711.2
        - 186.59
      - - 9.0035
        - 2881.83
        - 561.49
      - - 13.002
        - 2467.92
        - 95.79
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aouc-transient/photometry.csv
    label: Clean S/N >= 5 Fink LSST difference-flux light curve (279 rows)
  data_inputs: Public Vera C. Rubin Observatory / LSSTCam alert stream via Fink; Legacy Survey DR10 cutout;
    WIS-TNS object record.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via Fink).
  measured_by: '@pmcao (UIUC), Ayan Mitra (NCSA/UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (Fink alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aouc (Report No. 338405).
known_check:
  date: '2026-12-20'
  sources:
  - 'WIS-TNS: Registered on 2026-12-20 UTC as AT 2026aouc (Report No. 338405); 0 matches within 15 arcsec on
    live API search prior to submission.'
  - 'Multi-catalog vet: 0 matches in Fink-LSST xmatches (Gaia DR3, VSX, GCVS, Milliquas, X3HSP, X4LAC, SIMBAD,
    TNS), live Gaia DR3 TAP (5 arcsec), and SkyBoT (30 arcsec).'
  - 'Rubin forced photometry (/fp via Fink): 0 significant (S/N >= 5) detections prior to MJD 61365.'
  result: Unclaimed prior to AT 2026aouc; submitted as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aouc` (Report No. `338405`, https://www.wis-tns.org/object/2026aouc), filed `2026-12-20` UTC as `Other` at J2000 `RA = 150.886977`, `Dec = +2.438436` (`LSST-AP-DO-171303966714363938`, COSMOS field).
- **Rubin/LSST Light Curve:** `279` clean positive detections (`S/N >= 5`, zero negative/dipole/pixel/glint/solar-system flags) across `g,i,r,z` spanning `13.05 d` from `2026-12-06 06:36:48` UTC (`r = 23.566 AB`) with peak `i = 22.671 AB` (`3102.1 nJy`, flux ratio `3.51x`). Interactive plot shows nightly median fluxes; full table in `findings/code/rubin-at2026aouc-transient/photometry.csv`.
- **Host & Archival Vetting:** Visual cutout inspection in Legacy Survey DR10 (`15"` FOV, `findings/assets/rubin-at2026aouc-transient/dr10_cutout.jpg`) and live Rubin LSST difference cutout. Fink SuperNNova max score 0.847; dark/hostless at the exact position in Legacy Survey DR10 (orange galaxy ~7" E, faint smudge ~5" S); 0 prior Rubin forced-photometry detections before MJD 61365. Zero counterparts in Fink-LSST xmatches (Gaia DR3, VSX, GCVS, Milliquas, X3HSP, X4LAC, SIMBAD, TNS), live Gaia DR3 (`5"`), or SkyBoT (`30"`) prior to submission.
- **Caveats:** No prior forced-photometry detection before MJD 61365; no spectroscopic classification or redshift yet.
