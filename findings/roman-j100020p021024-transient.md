---
id: roman-j100020p021024-transient
name: Roman J100020.19+021024.6 (AT 2026aobn)
short_description: Rise-and-fade 44.7-day Roman F062 transient in COSMOS (prog 1049), peak 24.18 AB; AT
  2026aobn
claim: 'Candidate transient in COSMOS (program 1049), registered on WIS-TNS as AT 2026aobn (Report No.
  337792): rose and faded over 44.7 days across 3 epochs (2026-10-24, 2026-11-12, 2026-12-08). Total F062
  flux rose from 507.8 +/- 39.1 nJy (Oct 24, n=4) to 954.3 +/- 49.0 nJy (Nov 12, n=2, +773.6 +/- 59.3
  nJy / 13.1 sigma above Dec 8, 24.18 AB) and faded to 180.7 +/- 33.4 nJy (Dec 8, n=3 across WFI01/10),
  with coherent F158 rise and fade (+260.1 +/- 80.8 nJy on Nov 12). Located 0.48 arcsec from SIMBAD galaxy
  COSMOS2015 573755 (z=0.069); 0/14 local L4 and 0/14 Gaia predecessor persistence hits. Caveats: bright
  Oct 24 and Nov 12 epochs fall on single detector WFI01; one of two Nov 12 exposures has a core DQ flag;
  Dec 8 F158 has scatter (chi2=29.8/2); no spectrum.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao'
discovered_date: '2026-12-18'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j100020p021024-transient/f062_dec08.webp
    label: 2026-12-08 · F062 post-fade reference (WFI01/10, 180.7 nJy)
  - src: findings/assets/roman-j100020p021024-transient/f062_nov12.webp
    label: 2026-11-12 · F062 peak (WFI01, 954.3 nJy, AB 24.18 excess)
  - src: findings/assets/roman-j100020p021024-transient/f062_diff.webp
    label: F062 · 2026-11-12 minus 2026-12-08 (+773.6 nJy, 13.1 sigma)
  - src: findings/assets/roman-j100020p021024-transient/f158_dec08.webp
    label: 2026-12-08 · F158 reference (189.0 nJy)
  - src: findings/assets/roman-j100020p021024-transient/f158_nov12.webp
    label: 2026-11-12 · F158 (449.1 nJy)
  - src: findings/assets/roman-j100020p021024-transient/f158_diff.webp
    label: F158 · 2026-11-12 minus 2026-12-08 (+260.1 nJy, 3.2 sigma)
  cutout_label: Roman WFI program 1049 (COSMOS) · 4.5" stamps · N up, E left
  fov_arcsec: 4.5
  scale_label: 1" (9.1 Roman pixels)
coords:
  ra_deg: 150.084129
  dec_deg: 2.173501
  epoch_mjd: 61356.0403
identifiers:
- AT 2026aobn
- TNS Report 337792
- Roman J100020.19+021024.6
- ICRS 150.084129 +2.173501
summary_rows:
- label: WIS-TNS
  value: AT 2026aobn (Report No. 337792)
  dim: Received 2026-12-18 15:34:36 UT; 3 published photometry rows
- label: Light Curve
  value: 'F062: 508 -> 954 -> 181 nJy'
  dim: 44.7-day rise and fade (Nov 12 excess +773.6 ± 59.3 nJy, 13.1 sigma)
- label: Persistence
  value: 0/14 L4 + 0/14 Gaia hits (+2 gaps)
  dim: Predecessor checks across Oct 24, Nov 12, Dec 8 clear
- label: Environment
  value: 0.48" from COSMOS2015 573755
  dim: 0 ALeRCE/ZTF hits; nearest Gaia DR3 7.68" (G=18.97)
- label: Caveats
  value: WFI01 only on Oct 24/Nov 12; Dec 8 F158 chi2=29.8
  dim: 1/2 Nov 12 exposures has core DQ flag (both exposures agree closely); no spectrum
viewer_data:
  export_pill: AT 2026aobn · Roman COSMOS F062 & F158 44.7-day rise-and-fade light curve
  plot:
    mode: timeseries
    x_label: MJD
    y_label: Total flux (nJy, 0.20" aperture)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: F062-Roman (0.62 um)
      color: '#2563eb'
      style: points
      points:
      - - 61337.45
        - 507.8
        - 39.1
      - - 61356.04
        - 954.3
        - 49.0
      - - 61382.12
        - 180.7
        - 33.4
    - label: F158-Roman (1.58 um)
      color: '#dc2626'
      style: points
      points:
      - - 61337.46
        - 372.8
        - 58.8
      - - 61356.08
        - 449.1
        - 62.1
      - - 61382.13
        - 189.0
        - 51.7
reproduce:
  command: null
  files:
  - path: findings/code/roman-j100020p021024-transient/lc_C1049_T11.csv
    label: F062 and F158 forced photometry across 2026-10-24, 2026-11-12, and 2026-12-08
  - path: findings/code/roman-j100020p021024-transient/audit_summary.json
    label: Predecessor persistence and archive audit summary
  data_inputs: Roman WFI program 1049 L2 images and L4 catalogs (MAST/STScI), ESA Gaia DR3, ALeRCE, IRSA
    ZTF lightcurve, MAST PS1 DR2, SIMBAD.
credit:
  observed_by: Nancy Grace Roman Space Telescope WFI, program 1049 (MAST/STScI).
  measured_by: '@pmcao.'
  found_by: '@pmcao.'
data:
  survey: Roman Space Telescope WFI commissioning program 1049 (COSMOS)
  release: Public STScI/MAST L2 archive
  usage_rules: Public data; WIS-TNS certificate AT 2026aobn (Report No. 337792).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered by our team on 2026-12-18 15:34:36 UTC as AT 2026aobn (Report No. 337792); no
    prior object within 15 arcsec.'
  - 'SIMBAD: galaxy COSMOS2015 573755 (z=0.069) at 0.48 arcsec; Gaia DR3 nearest at 7.677 arcsec (G=18.97).'
  - 'ALeRCE ZTF (10 arcsec): 0 objects. IRSA ZTF lightcurve (5 arcsec): 0 rows. PS1 DR2 (5 arcsec): nearest
    nDet=1 entry at 3.722 arcsec.'
  result: Unclaimed on TNS; persistence retired (0/14); caveats remain for single-detector bright epochs.
---

## Discovery & Follow-Up Verification

- **WIS-TNS Registration:** `AT 2026aobn` (Report No. `337792`, https://www.wis-tns.org/object/2026aobn), `RA = 150.084129`, `Dec = +2.173501`.
- **Rise & Fade Photometry:** `F062` rose from `507.8 ± 39.1 nJy` (`Oct 24`, `4/4 DQ=0`) to `954.3 ± 49.0 nJy` (`Nov 12`, `+773.6 ± 59.3 nJy` excess at `13.1 sigma` above Dec 8) and faded to `180.7 ± 33.4 nJy` (`Dec 8` across `WFI01` and `WFI10`), echoed at lower `S/N` in `F158` (`373 -> 449 -> 189 nJy`).
- **Predecessor & Archive Audit:** `0/14` local `1049` L4 and `0/14` Gaia DR3 predecessor persistence hits (`+2` first-after-gap); `0` ALeRCE/IRSA ZTF matches.
- **Caveats:** Both bright epochs (`Oct 24` and `Nov 12`) fell on a single detector (`WFI01`), `1/2` `Nov 12` exposures carries a core DQ flag (both agree with `chi2=0.0/1`), and `Dec 8` `F158` shows scatter (`chi2=29.8/2`).
