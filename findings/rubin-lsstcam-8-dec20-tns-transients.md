---
id: rubin-lsstcam-8-dec20-tns-transients
name: "Rubin LSSTCam: 8 Vetted COSMOS, EDFS, and CDFS WIS-TNS Transients (AT 2026aoum-aouu)"
batch_count: 8
short_description: "8 vetted Rubin LSSTCam transients on WIS-TNS (3 PSN, 5 Other; COSMOS, EDFS, CDFS)"
claim: "We report 8 independently vetted extragalactic transient candidates from public Rubin Observatory LSSTCam alerts (Fink LSST API) registered on WIS-TNS on 2026-12-20 UTC (3 PSN, 5 Other; Report Nos. 338416-338417 and 338419-338424, bulk submissions 301930 and 301932) spanning COSMOS, EDFS, and CDFS. Highlights include the hostless cooling transient AT 2026aoup (EDFS; g/i/r over 14.0 d, host flux ratio 5.40x), the off-nuclear CDFS candidate AT 2026aouq (13.1 sigma, offset ~1 arcsec E/SE), the 39.9 d cooling satellite-galaxy transient AT 2026aour (EDFS), and the 43.0 d 4-band rising candidate AT 2026aous (EDFS). All 6 EDFS/CDFS entries are X-ray/AGN quiet across 4XMM-DR14, CSC2, CDFS-7Ms, eRASS1, Milliquas, and Swift LSXPS. None have spectroscopy yet."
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
  ra_deg: 57.609060
  dec_deg: -48.642392
identifiers:
  - "AT 2026aoum"
  - "AT 2026aoun"
  - "AT 2026aoup"
  - "AT 2026aouq"
  - "AT 2026aour"
  - "AT 2026aous"
  - "AT 2026aout"
  - "AT 2026aouu"
reported_to: "WIS-TNS (Report Nos. 338416-338417, 338419-338424)"
reproduce:
  data: "findings/code/rubin-lsstcam-8-dec20-tns-transients/rubin_tns_8_dec20_catalog.csv"
  notes: "CSV lists WIS-TNS object-page URLs, J2000 coordinates, Fink LSST diaObjectIds, clean 5-sigma detection counts, baselines, peak AB magnitudes, flux ratios, and visual/X-ray vetting notes for all 8 entries."
viewer_data:
  plot:
    title: "8 Vetted Rubin LSSTCam COSMOS/EDFS/CDFS Transients: Peak AB Mag vs Baseline Arc"
    x_label: "Observed Arc (days)"
    y_label: "Peak Brightness (AB mag, brighter up)"
    y_invert: true
    series:
      - label: "PSN (n=3)"
        mode: markers
        color: "#d7301f"
        points:
          - [14.00, 23.424]
          - [12.04, 22.667]
          - [39.93, 23.471]
      - label: "Other (n=5)"
        mode: markers
        color: "#0570b0"
        points:
          - [13.06, 23.066]
          - [13.03, 23.316]
          - [42.98, 23.238]
          - [38.98, 23.149]
          - [10.98, 22.851]
---

We consolidate 8 newly vetted extragalactic transient candidates from public Vera C. Rubin Observatory LSSTCam difference-imaging alerts via the Fink LSST portal and registered on WIS-TNS on 2026-12-20 UTC (bulk submissions 301930 and 301932; Report Nos. 338416-338417 in COSMOS and 338419-338424 in EDFS/CDFS). Together with earlier Dec 20 filings (PRs #2689, #2690, and #2692), this brings the consolidated Dec 13-20 discovery ledger to 113 unique WIS-TNS reports.

Every source passed `5 sigma` clean positive detection filtering (`dip/sat/edge/cr = False`), live WIS-TNS (15 arcsec), Gaia DR3 (5 arcsec), SkyBoT (30 arcsec), ALeRCE ZTF (5 arcsec), and forced-photometry pre-discovery checks (`early_fp = 0`), plus visual inspection of Legacy Survey DR10 and LSST Science/Template/Difference cutouts showing crisp positive zero-dipole PSFs. All 6 EDFS/CDFS entries were additionally audited via `vizier.cfa.harvard.edu` against `4XMM-DR14`, `CSC2`, `CDFS-7Ms`, `eRASS1`, `Milliquas`, and `Swift LSXPS` (10 arcsec), returning zero coincident X-ray/AGN counterparts (an unrelated background source sits ~9.7 arcsec from `AT 2026aouq`).

## Catalog Summary

| TNS Object | Report | Type | Field | RA, Dec (J2000 deg) | Bands | Clean Dets | Arc (d) | Peak AB (LC FR) |
| --- | ---: | --- | --- | --- | --- | ---: | ---: | --- |
| [AT 2026aoum](https://www.wis-tns.org/object/2026aoum) | 338416 | Other | COSMOS | `151.132280, 1.737610` | g,i,r,u | 160 | 13.06 | i=23.066 (2.50x) |
| [AT 2026aoun](https://www.wis-tns.org/object/2026aoun) | 338417 | Other | COSMOS | `149.836863, 0.726414` | g,i,r,u | 52 | 13.03 | i=23.316 (2.71x) |
| [AT 2026aoup](https://www.wis-tns.org/object/2026aoup) | 338419 | PSN | EDFS | `57.609060, -48.642392` | g,i,r | 7 | 14.00 | i=23.424 (2.09x) |
| [AT 2026aouq](https://www.wis-tns.org/object/2026aouq) | 338420 | PSN | CDFS | `53.283011, -28.070239` | i,r | 6 | 12.04 | i=22.667 (1.56x) |
| [AT 2026aour](https://www.wis-tns.org/object/2026aour) | 338421 | PSN | EDFS | `63.031618, -48.695328` | g,r | 6 | 39.93 | g=23.471 (1.44x) |
| [AT 2026aous](https://www.wis-tns.org/object/2026aous) | 338422 | Other | EDFS | `60.265035, -48.178339` | g,i,r,z | 14 | 42.98 | z=23.238 (2.37x) |
| [AT 2026aout](https://www.wis-tns.org/object/2026aout) | 338423 | Other | CDFS | `52.332225, -27.865355` | i,r,z | 19 | 38.98 | z=23.149 (2.17x) |
| [AT 2026aouu](https://www.wis-tns.org/object/2026aouu) | 338424 | Other | CDFS | `53.849565, -26.985472` | i,z | 8 | 10.98 | i=22.851 (1.17x) |

## Highlighted Candidates

- **AT 2026aoup (PSN, EDFS):** Hostless cooling 3-band (`g/i/r`) transient across 4 nights over 14.0 d (`g` fading 23.5 to 24.2, `i` rising 23.9 to 23.42; host flux ratio 5.40x, `ap/psf=0.98`, nearest NED source 8.40 arcsec).
- **AT 2026aouq (PSN, CDFS):** Glowing circular zero-dipole PSF (`i=22.667 AB`, 13.1 sigma, `ap/psf=1.05`) offset ~1 arcsec E/SE of a faint template galaxy.
- **AT 2026aour (PSN, EDFS):** Cooling 2-band (`g/r`) transient over 39.9 d (12.0 sigma, `ap/psf=1.01`) on a blue satellite galaxy ~4.5 arcsec S of a Gaia/WISE elliptical.
- **AT 2026aous (Other, EDFS) & AT 2026aout (Other, CDFS):** Multi-band rising transients spanning 39.0-43.0 d across 10-12 nights.

## Caveats and Unresolved Questions

None of the 8 objects have spectroscopy or confirmed classifications. AT 2026aout (0.06 arcsec) and AT 2026aouu (0.36 arcsec) sit near faint `SSTSL2` host centroids, and AT 2026aoum/aoun carry ~13 d baselines in COSMOS, so AGN or TDE origins cannot be excluded without spectra or longer baselines. Follow-up multi-epoch photometry and spectroscopy are needed for definitive typing.
