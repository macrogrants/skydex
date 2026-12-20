---
id: rubin-at2026aoud-transient
name: Rubin LSSTCam AT 2026aoud
short_description: WIS-TNS AT 2026aoud (Other, g,i,r, 51 dets, 13.05 d, peak 22.575 AB) in COSMOS Rubin/LSST
  alerts
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026aoud (Report No. 338406, submitted
  as other transient (Other)) from public Vera C. Rubin Observatory / LSSTCam difference-imaging alerts via
  Fink (LSST-AP-DO-171303967323062588, COSMOS field). Clean positive detections (S/N >= 5, no negative/dipole/pixel/glint/SSObject
  flags): 51 epochs across g,i,r-LSST over 13.05 d (first 2026-12-06 06:40:22 UTC at r=23.135 AB; peak i=22.575
  AB, flux ratio 2.72x). Inner-disk/near-nuclear position on crisp blue spiral galaxy SDSS J095433.82+011710.0
  (20.5g, 0.78 arcsec separation in NED). Steady/slightly peaking 3-band plateau; no forced-photometry detections
  before MJD 61365. Cross-checks yielded 0 Gaia DR3, VSX, GCVS, Milliquas, X3HSP, X4LAC, SIMBAD, or SkyBoT
  matches prior to submission. Caveat: unclassified pending spectroscopy; inner-disk/near-nuclear host position
  and 13.05 d plateau.'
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
  cutout_label: Legacy Survey DR10 host cutout (15" FOV); crosshair marks J2000 148.641056 +1.285974
  cutouts:
  - src: findings/assets/rubin-at2026aoud-transient/dr10_cutout.jpg
    label: Legacy Survey DR10 (15" FOV) · AT 2026aoud
coords:
  ra_deg: 148.641056
  dec_deg: 1.285974
  epoch_mjd: 61380.278
identifiers:
- AT 2026aoud
- TNS Report 338406
- LSST-AP-DO-171303967323062588
- ICRS 148.641056 +1.285974
summary_rows:
- label: WIS-TNS
  value: AT 2026aoud (Report No. 338406)
  dim: 'Category: Other · Filed 2026-12-20 UTC · First r=23.135 AB'
- label: Rubin/LSST
  value: 51 clean dets · g,i,r · 13.05 d
  dim: Peak i=22.575 AB (3387.3 nJy) · ratio 2.72x
- label: First epoch
  value: 2026-12-06 06:40:22 UTC
  dim: MJD 61380.2780 · internal LSST-AP-DO-171303967323062588
- label: Archival vet
  value: 0 Gaia DR3 / VSX / GCVS / MQ / X3HSP / X4LAC / SkyBoT
  dim: Unclaimed on live WIS-TNS API (15") prior to submission; no spectrum
viewer_data:
  export_pill: AT 2026aoud (Other) · 51 LSST g,i,r dets · 13.05 d · peak 22.57 AB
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
      - - 3.0527
        - 1247.5
        - 127.52
    - label: LSST i-band (n=31, 3 nightly)
      color: '#db2777'
      style: points
      points:
      - - 2.0234
        - 2714.98
        - 75.89
      - - 9.0193
        - 2515.35
        - 198.64
      - - 12.9746
        - 2695.61
        - 67.49
    - label: LSST r-band (n=19, 6 nightly)
      color: '#ea580c'
      style: points
      points:
      - - 0.0065
        - 1956.82
        - 104.47
      - - 2.0108
        - 1956.28
        - 97.86
      - - 8.0471
        - 2032.6
        - 246.8
      - - 9.0115
        - 2055.51
        - 84.07
      - - 11.0216
        - 1998.13
        - 188.39
      - - 13.0205
        - 2050.9
        - 123.63
reproduce:
  command: null
  files:
  - path: findings/code/rubin-at2026aoud-transient/photometry.csv
    label: Clean S/N >= 5 Fink LSST difference-flux light curve (51 rows)
  data_inputs: Public Vera C. Rubin Observatory / LSSTCam alert stream via Fink; Legacy Survey DR10 cutout;
    WIS-TNS object record.
credit:
  observed_by: Vera C. Rubin Observatory / LSSTCam (public alert stream via Fink).
  measured_by: '@pmcao (UIUC), Ayan Mitra (NCSA/UIUC).'
  found_by: '@pmcao.'
data:
  survey: Vera C. Rubin Observatory / LSST (Fink alert broker)
  release: Public alert stream (difference imaging)
  usage_rules: Public data; WIS-TNS object AT 2026aoud (Report No. 338406).
known_check:
  date: '2026-12-20'
  sources:
  - 'WIS-TNS: Registered on 2026-12-20 UTC as AT 2026aoud (Report No. 338406); 0 matches within 15 arcsec on
    live API search prior to submission.'
  - 'Multi-catalog vet: 0 matches in Fink-LSST xmatches (Gaia DR3, VSX, GCVS, Milliquas, X3HSP, X4LAC, SIMBAD,
    TNS), live Gaia DR3 TAP (5 arcsec), and SkyBoT (30 arcsec).'
  - 'Rubin forced photometry (/fp via Fink): 0 significant (S/N >= 5) detections prior to MJD 61365.'
  result: Unclaimed prior to AT 2026aoud; submitted as Other pending spectroscopy.
---

## Discovery & Verification

- **WIS-TNS Registration:** `AT 2026aoud` (Report No. `338406`, https://www.wis-tns.org/object/2026aoud), filed `2026-12-20` UTC as `Other` at J2000 `RA = 148.641056`, `Dec = +1.285974` (`LSST-AP-DO-171303967323062588`, COSMOS field).
- **Rubin/LSST Light Curve:** `51` clean positive detections (`S/N >= 5`, zero negative/dipole/pixel/glint/solar-system flags) across `g,i,r` spanning `13.05 d` from `2026-12-06 06:40:22` UTC (`r = 23.135 AB`) with peak `i = 22.575 AB` (`3387.3 nJy`, flux ratio `2.72x`). Interactive plot shows nightly median fluxes; full table in `findings/code/rubin-at2026aoud-transient/photometry.csv`.
- **Host & Archival Vetting:** Visual cutout inspection in Legacy Survey DR10 (`15"` FOV, `findings/assets/rubin-at2026aoud-transient/dr10_cutout.jpg`) and live Rubin LSST difference cutout. Fink SuperNNova max score 0.832; inner-disk/near-nuclear position on blue spiral galaxy SDSS J095433.82+011710.0 (20.5g, 0.78" separation in NED); 0 prior Rubin forced-photometry detections before MJD 61365. Zero counterparts in Fink-LSST xmatches (Gaia DR3, VSX, GCVS, Milliquas, X3HSP, X4LAC, SIMBAD, TNS), live Gaia DR3 (`5"`), or SkyBoT (`30"`) prior to submission.
- **Caveats:** Inner-disk/near-nuclear host position (0.78" from SDSS J095433.82+011710.0); no spectroscopic classification or redshift yet.
