---
id: rubin-lsstcam-7-cosmos-tns-transients
name: "Rubin LSSTCam: 7 Vetted COSMOS WIS-TNS Transients (AT 2026aoue-aouk)"
batch_count: 7
short_description: "7 vetted Rubin LSSTCam COSMOS transients on WIS-TNS (2 PSN, 5 Other; Report Nos. 338407-338413)"
claim: "We report 7 independently vetted extragalactic transient candidates from public Rubin Observatory LSSTCam alerts in the COSMOS field (Fink LSST API) registered on WIS-TNS on 2026-12-20 UTC (2 PSN, 5 Other; Report Nos. 338407-338413, bulk submissions 301926 and 301927). The two strongest off-nuclear supernova candidates are AT 2026aoui (346 clean g/i/r/u/z detections over 37.99 d, peak z=22.189 AB, 3.73x flux ratio, offset ~2.2-2.5 arcsec NW of WISEA J095424.27+023743.8) and AT 2026aoue (133 clean g/i/r/u/z detections over 13.05 d, peak i=22.954 AB, ~10x brighter than its faint host template). All 7 lack spectroscopy and remain unclassified."
claim_type: new discovery
status: candidate
kind: transient-candidate
uat:
  - Supernovae
  - Transient sources
  - Time domain astronomy
moving: false
discoverer: "Phuong M. Cao (@pmcao), Ayan Mitra"
discovered_date: "2026-12-20"
viewer: data-plot
coords:
  ra_deg: 148.601669
  dec_deg: 2.629183
identifiers:
  - "AT 2026aoue"
  - "AT 2026aouf"
  - "AT 2026aoug"
  - "AT 2026aouh"
  - "AT 2026aoui"
  - "AT 2026aouj"
  - "AT 2026aouk"
reported_to: "WIS-TNS (Report Nos. 338407-338413)"
reproduce:
  data: "findings/code/rubin-lsstcam-7-cosmos-tns-transients/rubin_tns_7_catalog.csv"
  notes: "CSV lists WIS-TNS object-page URLs, J2000 coordinates, Fink LSST diaObjectIds, detection counts, arcs, peak AB magnitudes, flux ratios, SuperNNova max scores, ap/psf ratios, forced-photometry pre-discovery checks, and vetting notes for all 7 entries."
viewer_data:
  plot:
    title: "7 Vetted Rubin LSSTCam COSMOS WIS-TNS Transients: Peak AB Mag vs Baseline Arc"
    x_label: "Observed Arc (days)"
    y_label: "Peak Brightness (AB mag, brighter up)"
    y_invert: true
    series:
      - label: "PSN (n=2)"
        mode: markers
        color: "#d7301f"
        points:
          - [13.05, 22.954]
          - [37.99, 22.189]
      - label: "Other (n=5)"
        mode: markers
        color: "#0570b0"
        points:
          - [36.00, 22.249]
          - [33.95, 22.675]
          - [13.05, 22.205]
          - [37.99, 22.355]
          - [13.07, 22.832]
---

We consolidate 7 newly filed extragalactic transient candidates mined from public Vera C. Rubin Observatory LSSTCam difference-imaging alerts in COSMOS via the Fink LSST portal and registered on the IAU Transient Name Server on 2026-12-20 UTC (bulk submissions 301926 and 301927; Report Nos. 338407-338413). The two earlier filings from the same Dec 20 COSMOS wave, AT 2026aouc (338405) and AT 2026aoud (338406), were already merged in PRs #2689 and #2690 and are omitted here to avoid duplication.

Every source passed automated and visual re-verification with zero pre-discovery forced-photometry detections before MJD 61365 (`early_fp = 0`), clean peak flags (`dip/sat/edge/cr = False`), SuperNNova scores `snn_max = 0.844-0.851`, and zero prior counterparts in WIS-TNS (15 arcsec), SkyBoT (30 arcsec), ALeRCE ZTF (5 arcsec), or Fink cross-matches (Gaia DR3, VSX, GCVS, Milliquas, X3HSP, X4LAC, SIMBAD). Live Gaia DR3 (5 arcsec) returned zero matches for 6 of 7 sources; the sole match near AT 2026aouk is a `G=20.37` neighbor 2.73 arcsec away from the DESI host core. An 8th candidate from the same re-verification batch (`diaObjectId 171303966710169651`) was rejected as a likely star (`Gaia G=18.94` at 0.46 arcsec, `ap/psf = 0.302`) and was not submitted to WIS-TNS.

## Catalog Summary

| TNS Object | Report | Type | RA, Dec (J2000 deg) | Bands | Clean Dets | Arc (d) | Peak AB (Flux Ratio) |
| --- | ---: | --- | --- | --- | ---: | ---: | --- |
| [AT 2026aoue](https://www.wis-tns.org/object/2026aoue) | 338407 | PSN | `150.554786, 3.278521` | g,i,r,u,z | 133 | 13.05 | i=22.954 (2.97x) |
| [AT 2026aouf](https://www.wis-tns.org/object/2026aouf) | 338408 | Other | `151.231438, 2.097062` | g,i,r,u,z | 328 | 36.00 | z=22.249 (3.53x) |
| [AT 2026aoug](https://www.wis-tns.org/object/2026aoug) | 338409 | Other | `149.818667, 3.626595` | g,i,r,z | 53 | 33.95 | z=22.675 (3.30x) |
| [AT 2026aouh](https://www.wis-tns.org/object/2026aouh) | 338410 | Other | `149.737988, 1.836029` | i,r,z | 257 | 13.05 | z=22.205 (2.85x) |
| [AT 2026aoui](https://www.wis-tns.org/object/2026aoui) | 338411 | PSN | `148.601669, 2.629183` | g,i,r,u,z | 346 | 37.99 | z=22.189 (3.73x) |
| [AT 2026aouj](https://www.wis-tns.org/object/2026aouj) | 338412 | Other | `151.153838, 2.181938` | g,i,r,u,z | 344 | 37.99 | z=22.355 (2.89x) |
| [AT 2026aouk](https://www.wis-tns.org/object/2026aouk) | 338413 | Other | `149.513218, 1.294262` | g,i,r,u | 144 | 13.07 | u=22.832 (2.15x) |

## Highlighted Candidates and Vetting

- **AT 2026aoui (PSN):** 346 clean `g/i/r/u/z` detections over 37.99 d (`pk z=22.189 AB`, `3.73x`, `snn=0.851`, `ap/psf=0.925`), cleanly offset ~2.2-2.5 arcsec NW of `WISEA J095424.27+023743.8` (`IrS` at 2.22 arcsec in NED).
- **AT 2026aoue (PSN):** 133 clean `g/i/r/u/z` detections over 13.05 d (`pk i=22.954 AB`, `2.97x`, `snn=0.850`, `ap/psf=1.102`), ~10x brighter than its faint host template (`tmpl=231.8` to `sci=2549.5 nJy`).
- **AT 2026aouf (Other):** 328 clean `g/i/r/u/z` detections over 36.00 d (`pk z=22.249 AB`, `3.53x`, `snn=0.846`, `ap/psf=0.835`), centered on `WISEA J100455.56+020549.4` (`21.5g`, 0.12 arcsec in NED).
- **AT 2026aoug (Other):** 53 clean `g/i/r/z` detections over 33.95 d (`pk z=22.675 AB`, `3.30x`, `snn=0.847`, `ap/psf=0.959`) showing cooling evolution (`i/z` rising while `r` drops), centered on `SDSS J095916.48+033735.6` (`22.0g`, 0.12 arcsec in NED).
- **AT 2026aouh (Other):** 257 clean `i/r/z` detections over 13.05 d (`pk z=22.205 AB`, `2.85x`, `snn=0.844`, `ap/psf=0.901`) on blue compact galaxy `SDSS J095857.11+015009.5` (`21.9g`, `z=0.220143` at 0.06 arcsec in NED).
- **AT 2026aouj (Other):** 344 clean `g/i/r/u/z` detections over 37.99 d (`pk z=22.355 AB`, `2.89x`, `snn=0.850`, `ap/psf=0.778`), centered on `WISEA J100436.92+021054.6` (`22.6g`, 0.12 arcsec in NED).
- **AT 2026aouk (Other):** 144 clean `g/i/r/u` detections over 13.07 d (`pk u=22.832 AB`, `2.15x`, `snn=0.850`, `ap/psf=0.939`) on `DESI J149.5132+01.2942` (`z=0.982107` at 0.00 arcsec in NED; separate `G=20.37` Gaia source at 2.73 arcsec).

## Caveats and Unresolved Questions

None of the 7 objects have spectroscopy or confirmed transient classifications. Five entries (AT 2026aouf, AT 2026aoug, AT 2026aouh, AT 2026aouj, and AT 2026aouk) lie at or near galaxy cores (`0.00-0.12` arcsec offsets in NED), so AGN flares or tidal disruption events cannot be separated from nuclear supernovae without spectra or longer baselines. Pre-discovery non-detections are bounded by the public Fink LSST alert history and Rubin difference templates (`early_fp = 0` before MJD 61365). Follow-up multi-epoch photometry and spectroscopy are required for classification.
