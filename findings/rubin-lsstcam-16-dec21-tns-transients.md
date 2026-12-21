---
id: rubin-lsstcam-16-dec21-tns-transients
name: "Rubin LSSTCam: 16 Vetted EDFS, CDFS, and XMM-LSS WIS-TNS Transients (AT 2026aovo-apav)"
batch_count: 16
short_description: "16 vetted non-COSMOS Rubin LSSTCam transients on WIS-TNS (9 PSN, 7 Other; EDFS, CDFS, XMM-LSS)"
claim: "We report 16 independently vetted non-COSMOS extragalactic transient candidates from public Vera C. Rubin Observatory LSSTCam alerts (Fink LSST API) registered on WIS-TNS on 2026-12-21 UTC (9 PSN, 7 Other; Report Nos. 338453-338455, 338660-338666, and 338689-338694; bulk submissions 301955, 302012, and 302017) spanning EDFS, CDFS, and XMM-LSS. Highlights include hostless supernovae candidates AT 2026apaq (XMM-LSS; host flux ratio 211.2x, 0 NED within 10 arcsec), AT 2026aozo (CDFS; 154.5x, prior non-detection 2026-11-30 >22.21 AB), and AT 2026aozp (EDFS; 4-band cooling SN over 44.0 d), plus cleanly off-nuclear transients AT 2026aozr, AT 2026apar, AT 2026apas (14.8 sigma), and AT 2026apat (10.7 sigma, parabolic r/i light curve). All 16 passed 5-sigma positive detection filtering, early forced-photometry checks, visual DR10/LSST cutout inspection, and 6-catalog VizieR X-ray/AGN screening. None have spectroscopy yet."
claim_type: new discovery
status: candidate
kind: transient-candidate
uat:
  - Supernovae
  - Transient sources
  - Time domain astronomy
moving: false
discoverer: "Phuong M. Cao (@pmcao), Ayan Mitra"
discovered_date: "2026-12-21"
viewer: data-plot
coords:
  ra_deg: 61.798341
  dec_deg: -47.647208
identifiers:
  - "AT 2026aovo"
  - "AT 2026aovp"
  - "AT 2026aovq"
  - "AT 2026aozo"
  - "AT 2026aozp"
  - "AT 2026aozq"
  - "AT 2026aozr"
  - "AT 2026aozs"
  - "AT 2026aozt"
  - "AT 2026aozu"
  - "AT 2026apaq"
  - "AT 2026apar"
  - "AT 2026apas"
  - "AT 2026apat"
  - "AT 2026apau"
  - "AT 2026apav"
reported_to: "WIS-TNS (Report Nos. 338453-338455, 338660-338666, 338689-338694)"
reproduce:
  data: "findings/code/rubin-lsstcam-16-dec21-tns-transients/rubin_tns_16_dec21_catalog.csv"
  notes: "CSV lists WIS-TNS object-page URLs, J2000 coordinates, Fink LSST diaObjectIds, clean 5-sigma detection counts, baselines, peak AB magnitudes, flux ratios, and visual/X-ray vetting notes for all 16 entries."
viewer_data:
  plot:
    title: "16 Vetted Non-COSMOS Rubin LSSTCam Transients: Peak AB Mag vs Baseline Arc"
    x_label: "Observed Arc (days)"
    y_label: "Peak Brightness (AB mag, brighter up)"
    y_invert: true
    series:
      - label: "PSN (n=9)"
        mode: markers
        color: "#d7301f"
        points:
          - [10.98, 22.745]
          - [44.01, 22.814]
          - [37.97, 22.222]
          - [21.96, 23.120]
          - [36.83, 22.779]
          - [38.94, 22.666]
          - [31.00, 22.733]
          - [37.88, 23.227]
          - [33.10, 23.127]
      - label: "Other (n=7)"
        mode: markers
        color: "#0570b0"
        points:
          - [40.87, 23.341]
          - [33.97, 23.056]
          - [14.03, 22.633]
          - [44.97, 23.052]
          - [40.85, 22.504]
          - [43.11, 23.077]
          - [46.02, 22.991]
---

We consolidate 16 newly vetted non-COSMOS extragalactic transient candidates from public Vera C. Rubin Observatory LSSTCam difference-imaging alerts (Fink LSST portal, full 30-day date-sliced `RA 0-180 deg` sweep excluding COSMOS) registered on WIS-TNS on 2026-12-21 UTC across three bulk reports (`301955`, `302012`, and `302017`; Report Nos. `338453-338455`, `338660-338666`, and `338689-338694`). Together with earlier Dec 13-20 filings, this brings our consolidated discovery ledger to 129 unique WIS-TNS reports (39 Roman WFI, 89 Rubin LSSTCam, 1 archival Gaia DR4 microlensing event).

Every source passed `5 sigma` clean positive detection filtering (`dip/sat/edge/cr = False`), live WIS-TNS (`15 arcsec`), Gaia DR3 (`5 arcsec` via VizieR CfA `I/355/gaiadr3`; plus ESA Gaia DR3/DR4 TAP check on `AT 2026aovo`), SkyBoT (`30 arcsec`), ALeRCE ZTF (`5 arcsec`), forced-photometry pre-discovery checks (`early_fp = 0` >15 d prior), and 6-catalog VizieR X-ray/AGN screening (`4XMM-DR14`, `CSC2`, `CDFS-7Ms`, `eRASS1`, `Milliquas`, and `Swift LSXPS` within `10 arcsec`, returning zero matches on all 16), plus visual inspection of Legacy Survey DR10 and LSST Science/Template/Difference cutouts confirming crisp positive zero-dipole PSFs.

## Catalog Summary

| TNS Object | Report | Type | Field | RA, Dec (J2000 deg) | Bands | Clean Dets | Arc (d) | Peak AB (LC FR) |
| --- | ---: | --- | --- | --- | --- | ---: | ---: | --- |
| [AT 2026aovo](https://www.wis-tns.org/object/2026aovo) | 338453 | Other | EDFS | `61.725454, -46.468454` | g,i,r | 13 | 40.87 | i=23.341 (2.45x) |
| [AT 2026aovp](https://www.wis-tns.org/object/2026aovp) | 338454 | Other | XMM-LSS | `36.642838, -4.362645` | i,z | 6 | 33.97 | i=23.056 (1.45x) |
| [AT 2026aovq](https://www.wis-tns.org/object/2026aovq) | 338455 | Other | XMM-LSS | `35.280431, -3.499885` | i,z | 5 | 14.03 | i=22.633 (1.44x) |
| [AT 2026aozo](https://www.wis-tns.org/object/2026aozo) | 338660 | PSN | CDFS | `52.945233, -26.839156` | i,r,z | 12 | 10.98 | z=22.745 (1.96x) |
| [AT 2026aozp](https://www.wis-tns.org/object/2026aozp) | 338661 | PSN | EDFS | `61.798314, -47.647244` | g,i,r,z | 18 | 44.01 | z=22.814 (4.42x) |
| [AT 2026aozq](https://www.wis-tns.org/object/2026aozq) | 338662 | PSN | XMM-LSS | `35.881614, -4.133623` | i,z | 16 | 37.97 | i=22.222 (2.56x) |
| [AT 2026aozr](https://www.wis-tns.org/object/2026aozr) | 338663 | PSN | EDFS | `61.820296, -49.005251` | g,i,r | 12 | 21.96 | g=23.120 (3.42x) |
| [AT 2026aozs](https://www.wis-tns.org/object/2026aozs) | 338664 | PSN | EDFS | `57.703094, -50.032347` | g,i,r,z | 15 | 36.83 | i=22.779 (4.25x) |
| [AT 2026aozt](https://www.wis-tns.org/object/2026aozt) | 338665 | Other | EDFS | `60.433436, -50.026837` | g,i,r,z | 15 | 44.97 | z=23.052 (2.89x) |
| [AT 2026aozu](https://www.wis-tns.org/object/2026aozu) | 338666 | Other | EDFS | `58.097152, -49.299985` | g,i,r,z | 25 | 40.85 | i=22.504 (6.89x) |
| [AT 2026apaq](https://www.wis-tns.org/object/2026apaq) | 338689 | PSN | XMM-LSS | `35.968856, -5.832151` | i,z | 16 | 38.94 | z=22.666 (1.41x) |
| [AT 2026apar](https://www.wis-tns.org/object/2026apar) | 338690 | PSN | EDFS | `57.096497, -49.736405` | g,i,r | 7 | 31.00 | i=22.733 (3.73x) |
| [AT 2026apas](https://www.wis-tns.org/object/2026apas) | 338691 | PSN | CDFS | `52.327367, -29.624900` | i,r,z | 11 | 37.88 | r=23.227 (1.51x) |
| [AT 2026apat](https://www.wis-tns.org/object/2026apat) | 338692 | PSN | EDFS | `61.311632, -49.763086` | i,r | 8 | 33.10 | i=23.127 (2.15x) |
| [AT 2026apau](https://www.wis-tns.org/object/2026apau) | 338693 | Other | CDFS | `54.138840, -29.372118` | i,r | 11 | 43.11 | r=23.077 (1.85x) |
| [AT 2026apav](https://www.wis-tns.org/object/2026apav) | 338694 | Other | EDFS | `60.537815, -50.421573` | g,i,r | 19 | 46.02 | i=22.991 (1.53x) |

## Highlighted Candidates

- **AT 2026apaq (PSN, XMM-LSS) & AT 2026aozo (PSN, CDFS):** Pitch-black hostless transients in both DR10 and LSST Template (`frH=211.2x`, `NED=0` for `apaq`; `frH=154.5x` with prior non-detection limit `2026-11-30 >22.21 AB` for `aozo`).
- **AT 2026aozp (PSN, EDFS):** Hostless 4-band (`g/i/r/z`) cooling supernova-like transient across 13 nights over 44.0 d (`g` dropping 23.6 to 24.4 while `i/z` plateau near 22.8-22.9 AB; `fr_lc=4.42x`).
- **AT 2026aozr (PSN, EDFS), AT 2026apar (PSN, EDFS), AT 2026apas (PSN, CDFS), & AT 2026apat (PSN, EDFS):** Cleanly off-nuclear transients (`~1-3 arcsec` from resolved hosts in DR10/LSST Template), including `14.8 sigma` (`apas`) and `10.7 sigma` parabolic `r/i` rise-peak-fade (`apat`).
- **AT 2026aozq (PSN, XMM-LSS):** Brightest of the PSN batch (`peak i=22.222 AB` at `10.3 sigma`, `frH=13.15x`) over 38.0 d near ultra-faint galaxy `VVDS 020393608` (`24.6 R`).
- **AT 2026aozu (Other, EDFS):** 25 clean 4-band detections across 15 nights over 40.9 d showing a classic parabolic cooling curve (`LC FR=6.89x`, `10.2 sigma`), filed conservatively as `Other` due to its `0.18 arcsec` offset from `WISEA J035223.32-491759.7`.

## Caveats and Unresolved Questions

None of the 16 objects have spectroscopic classifications yet. The 7 entries filed as `Other` (`AT 2026aovo-aovq`, `AT 2026aozt-aozu`, `AT 2026apau-apav`) sit within `0.18-0.60 arcsec` of compact host centroids (with lower host contrast `frH=1.30-1.65x` on `AT 2026aovo-aovq`, and an unrelated NED X-ray source `XXL-N 051_058` at `2.94 arcsec` from `AT 2026aovp`), so nuclear AGN or TDE origins cannot be excluded without spectra or continued multi-epoch monitoring.
