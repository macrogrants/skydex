---
id: rubin-lsstcam-20-vetted-tns-transients
name: "Rubin LSSTCam: 20 Vetted WIS-TNS Transient Discoveries (Dec 2026)"
batch_count: 20
short_description: "20 vetted Rubin LSSTCam transients on WIS-TNS (1 PSN, 19 Other; COSMOS, ECDFS, ELAIS-S1, EDFS)"
claim: "We consolidate 20 independently vetted extragalactic transient candidates from public Rubin Observatory LSSTCam alert streams (ALeRCE and Fink) registered on WIS-TNS between 2026-12-18 and 2026-12-20 UTC (1 PSN, 19 Other; Report Nos. 337808-338318). The lead candidate, AT 2026aoeo (Rubin J003608.91-424433.4, ELAIS-S1), is a textbook off-nuclear PSF ~1.0 arcsec NE of a Legacy DR10 galaxy (g=22.33 to 22.29 AB, 29.2 sigma). All 20 candidates lack pre-discovery spectroscopy and remain unclassified."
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
  ra_deg: 9.037111
  dec_deg: -42.742605
identifiers:
  - "AT 2026aobz"
  - "AT 2026aoca"
  - "AT 2026aocb"
  - "AT 2026aocc"
  - "AT 2026aocd"
  - "AT 2026aoce"
  - "AT 2026aoel"
  - "AT 2026aoen"
  - "AT 2026aoeo"
  - "AT 2026aoep"
  - "AT 2026aonc"
  - "AT 2026aonh"
  - "AT 2026aonq"
  - "AT 2026aoni"
  - "AT 2026aonj"
  - "AT 2026aonn"
  - "AT 2026aono"
  - "AT 2026aonp"
  - "AT 2026aors"
  - "AT 2026aosb"
reported_to: "WIS-TNS (Report Nos. 337808-338318)"
reproduce:
  data: "findings/code/rubin-lsstcam-20-vetted-tns-transients/rubin_tns_20_catalog.csv"
  notes: "CSV lists exact WIS-TNS report/certificate URLs, J2000 coords, photometry, and vetting caveats for all 20 entries."
viewer_data:
  plot:
    title: "20 Vetted Rubin LSSTCam WIS-TNS Transients: Peak AB Mag vs Baseline Arc"
    x_label: "Observed Arc (days)"
    y_label: "Peak Brightness (AB mag, brighter up)"
    y_invert: true
    series:
      - label: "Other (n=19)"
        mode: markers
        color: "#0570b0"
        points:
          - [17.98, 23.013]
          - [18.99, 23.026]
          - [18.99, 22.862]
          - [19.01, 23.019]
          - [17.98, 22.72]
          - [19.0, 22.888]
          - [9.99, 23.145]
          - [13.02, 22.943]
          - [2.73, 22.34]
          - [0.08, 21.487]
          - [0.08, 21.133]
          - [0.08, 21.991]
          - [16.0, 23.004]
          - [3.04, 23.55]
          - [18.99, 23.12]
          - [35.97, 22.35]
          - [2.03, 22.98]
          - [4.08, 23.19]
          - [13.05, 22.704]
      - label: "PSN Lead: AT 2026aoeo (n=1)"
        mode: markers
        color: "#d95f02"
        points:
          - [1.96, 22.29]
---

## Summary

This consolidated entry replaces 13 individual single-object Rubin PRs (closed in line with Skydex batching guidance) and indexes **all 20 vetted Rubin Observatory LSSTCam transient candidates** registered on the IAU Transient Name Server (WIS-TNS) between **2026-12-18 and 2026-12-20 UTC** (Report Nos. `337808`–`338318`). Across four deep/commissioning fields — **COSMOS** (`6`), **ECDFS** (`5`), **EDFS/HLTDS** (`5`), **ELAIS-S1** (`4`) — the catalog spans **`21.13–23.55 AB`** at peak and **`0.08–35.97 d`** in observed arc.

## Vetting & Known-Object Checks

Each candidate passed multi-catalog screening against live logged-in WIS-TNS (`15"` cone, unclaimed prior to submission), **Gaia DR3/DR4** (`5"`), **Milliquas v8** (`5"`), **Pan-STARRS DR2 / ZTF** (`5"`), **SkyBoT** (`30"` at first and latest epochs), and **DESI Legacy DR10** host imaging. Where available, `Science/Template/Difference` cutouts were inspected for circular positive PSFs, dipole rejection, and `pixelFlags`; **eROSITA eRASS1** (`15"`) and **SatChecker** glint queries were added for the Dec 19–20 alerts (`AT 2026aonc` sits `5.94"` from `1eRASS J041435.9-573610`; `AT 2026aonq` sits `2.15"` from `1eRASS J041528.0-574324`).

## Catalog Table

| Designation | Report | Field | RA (deg) | Dec (deg) | Cat | Filters | N | Arc (d) | Peak AB |
| --- | ---: | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
| [AT 2026aobz](https://www.wis-tns.org/object/2026aobz) | [337808](https://www.wis-tns.org/object/2026aobz/discovery-cert) | ECDFS | 54.41612 | -27.19396 | Other | `i,r,z` | 15 | 17.98 | 23.013 |
| [AT 2026aoca](https://www.wis-tns.org/object/2026aoca) | [337809](https://www.wis-tns.org/object/2026aoca/discovery-cert) | ECDFS | 53.57384 | -26.92634 | Other | `i,r,z` | 14 | 18.99 | 23.026 |
| [AT 2026aocb](https://www.wis-tns.org/object/2026aocb) | [337810](https://www.wis-tns.org/object/2026aocb/discovery-cert) | ECDFS | 52.54144 | -26.73009 | Other | `i,r,z` | 21 | 18.99 | 22.862 |
| [AT 2026aocc](https://www.wis-tns.org/object/2026aocc) | [337811](https://www.wis-tns.org/object/2026aocc/discovery-cert) | ELAIS-S1 | 9.87092 | -44.39996 | Other | `g,i,r,z` | 16 | 19.01 | 23.019 |
| [AT 2026aocd](https://www.wis-tns.org/object/2026aocd) | [337812](https://www.wis-tns.org/object/2026aocd/discovery-cert) | ECDFS | 53.08759 | -27.59199 | Other | `i,r,z` | 12 | 17.98 | 22.720 |
| [AT 2026aoce](https://www.wis-tns.org/object/2026aoce) | [337813](https://www.wis-tns.org/object/2026aoce/discovery-cert) | ELAIS-S1 | 9.78446 | -42.45715 | Other | `g,i,r` | 15 | 19.00 | 22.888 |
| [AT 2026aoel](https://www.wis-tns.org/object/2026aoel) | [337884](https://www.wis-tns.org/object/2026aoel/discovery-cert) | ELAIS-S1 | 10.20814 | -44.48642 | Other | `g,i` | 6 | 9.99 | 23.145 |
| [AT 2026aoen](https://www.wis-tns.org/object/2026aoen) | [337886](https://www.wis-tns.org/object/2026aoen/discovery-cert) | COSMOS | 149.58752 | +3.80155 | Other | `i,r` | 6 | 13.02 | 22.943 |
| [AT 2026aoeo](https://www.wis-tns.org/object/2026aoeo) | [337887](https://www.wis-tns.org/object/2026aoeo/discovery-cert) | ELAIS-S1 | 9.03711 | -42.74261 | PSN | `g` | 3 | 1.96 | 22.290 |
| [AT 2026aoep](https://www.wis-tns.org/object/2026aoep) | [337888](https://www.wis-tns.org/object/2026aoep/discovery-cert) | EDFS/HLTDS | 56.72764 | -49.71982 | Other | `i,r,z` | 3 | 2.73 | 22.340 |
| [AT 2026aonc](https://www.wis-tns.org/object/2026aonc) | [338122](https://www.wis-tns.org/object/2026aonc/discovery-cert) | EDFS/HLTDS | 63.64720 | -57.60198 | Other | `i,z` | 3 | 0.08 | 21.487 |
| [AT 2026aonh](https://www.wis-tns.org/object/2026aonh) | [338127](https://www.wis-tns.org/object/2026aonh/discovery-cert) | EDFS/HLTDS | 63.02835 | -57.24899 | Other | `i,z` | 3 | 0.08 | 21.133 |
| [AT 2026aonq](https://www.wis-tns.org/object/2026aonq) | [338170](https://www.wis-tns.org/object/2026aonq/discovery-cert) | EDFS/HLTDS | 63.86581 | -57.72365 | Other | `i,z` | 3 | 0.08 | 21.991 |
| [AT 2026aoni](https://www.wis-tns.org/object/2026aoni) | [338133](https://www.wis-tns.org/object/2026aoni/discovery-cert) | EDFS/HLTDS | 64.14136 | -48.23181 | Other | `g,r,i` | 6 | 16.00 | 23.004 |
| [AT 2026aonj](https://www.wis-tns.org/object/2026aonj) | [338134](https://www.wis-tns.org/object/2026aonj/discovery-cert) | COSMOS | 149.34393 | +0.81191 | Other | `g,r` | 15 | 3.04 | 23.550 |
| [AT 2026aonn](https://www.wis-tns.org/object/2026aonn) | [338167](https://www.wis-tns.org/object/2026aonn/discovery-cert) | ECDFS | 52.42521 | -28.80121 | Other | `r,i,z` | 8 | 18.99 | 23.120 |
| [AT 2026aono](https://www.wis-tns.org/object/2026aono) | [338168](https://www.wis-tns.org/object/2026aono/discovery-cert) | COSMOS | 150.02712 | +3.09133 | Other | `i` | 13 | 35.97 | 22.350 |
| [AT 2026aonp](https://www.wis-tns.org/object/2026aonp) | [338169](https://www.wis-tns.org/object/2026aonp/discovery-cert) | COSMOS | 151.32599 | +2.08096 | Other | `r,i` | 11 | 2.03 | 22.980 |
| [AT 2026aors](https://www.wis-tns.org/object/2026aors) | [338309](https://www.wis-tns.org/object/2026aors/discovery-cert) | COSMOS | 149.21790 | +3.08485 | Other | `g,r,i,z` | 92 | 4.08 | 23.190 |
| [AT 2026aosb](https://www.wis-tns.org/object/2026aosb) | [338318](https://www.wis-tns.org/object/2026aosb/discovery-cert) | COSMOS | 151.02912 | +2.92776 | Other | `g,r,i,z` | 253 | 13.05 | 22.704 |

## Caveats & Limitations

- **No spectroscopy or redshifts:** All 20 candidates remain unclassified on WIS-TNS; nuclear/compact-host entries (`Other`) cannot separate AGN flares, TDEs, and nuclear supernovae without spectra.
- **Short-arc & single-band subsets:** `AT 2026aonc`, `AT 2026aonh`, and `AT 2026aonq` span `1.90 h` (`0.08 d`) from a single observing night (stationary within astrometric noise, `SatChecker` glint-free); `AT 2026aono` has single-band `i-LSST` coverage only.
- **Low-S/N faint-host entries:** `AT 2026aors` (`92` dets, rising `r`) and `AT 2026aosb` (`253` dets, fading `g/i`, `2/253 pixelFlags_bad`) sit on faint templates (`367–723 nJy` in `r`) with low-S/N sky fluctuations (`min_neg/max_pos = -0.409` / `-0.404`).
- **Pre-discovery baselines:** Alert-stream public histories (ALeRCE/Fink) carry no deep pre-discovery forced non-detection limits beyond the LSSTCam reference templates.
- **Duplicate check:** None of these 20 AT designations or sky positions overlap any existing live Skydex entry.

## Reproducibility

The full machine-readable catalog (including TNS report/certificate URLs and per-object vetting notes) is committed at `findings/code/rubin-lsstcam-20-vetted-tns-transients/rubin_tns_20_catalog.csv`.
