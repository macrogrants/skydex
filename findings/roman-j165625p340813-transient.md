---
id: roman-j165625p340813-transient
name: Roman J165625.78+340813.1 (AT 2026aobm)
short_description: Bluer-when-brighter 8-band Roman transient brightening Oct 15-31 across 5 detectors;
  AT 2026aobm
claim: 'Candidate transient registered on WIS-TNS as AT 2026aobm (Report No. 337791): coincident (0.03
  arcsec) with a compact red source in Roman program 1093/1009 that brightened monotonically across 8
  filters from 2026-10-15 (WFI16) through 2026-10-28/29 (5 detectors: WFI13/14/16/17/18) to 2026-10-31
  (WFI14). Excess above Oct 15 rose in F087 (+663.5 to +858.7 nJy, 8.0 sigma, 24.07 AB), F106 (+607.9
  to +720.2 nJy, 6.9 sigma), F129 (+315.9 to +529.0 nJy, 5.6 sigma), F146 (+414.9 to +508.8 nJy, 8.3 sigma),
  and F158 (+238.4 to +387.1 nJy, 5.1 sigma), with 100/108 cutouts core-DQ=0 and 0/288 Gaia predecessor
  persistence hits. Caveat: coincident with compact red host core (F087 = 989.4 nJy on Oct 15), so nuclear
  AGN/TDE activity is not excluded; short 15.6-day baseline; no spectrum.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao'
discovered_date: '2026-12-18'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j165625p340813-transient/f087_ref.webp
    label: 2026-10-15 · F087 (prog 1093 reference, WFI16, 989.4 nJy)
  - src: findings/assets/roman-j165625p340813-transient/f087_chg.webp
    label: 2026-10-31 · F087 (prog 1009, WFI14, 1848.1 nJy)
  - src: findings/assets/roman-j165625p340813-transient/f087_diff.webp
    label: F087 · 2026-10-31 minus 2026-10-15 (+858.7 nJy, 8.0 sigma)
  - src: findings/assets/roman-j165625p340813-transient/f106_diff.webp
    label: F106 · 2026-10-31 minus 2026-10-15 (+720.2 nJy, 6.9 sigma)
  - src: findings/assets/roman-j165625p340813-transient/f146_diff.webp
    label: F146 · 2026-10-31 minus 2026-10-15 (+508.8 nJy, 8.3 sigma)
  cutout_label: Roman WFI programs 1093 and 1009 · 4.5" stamps · N up, E left · red ticks mark J165625.78+340813.1
  fov_arcsec: 4.5
  scale_label: 1" (9.1 Roman pixels)
coords:
  ra_deg: 254.107415
  dec_deg: 34.136984
  epoch_mjd: 61342.1135
identifiers:
- AT 2026aobm
- TNS Report 337791
- Roman J165625.78+340813.1
- ICRS 254.107415 +34.136984
summary_rows:
- label: WIS-TNS
  value: AT 2026aobm (Report No. 337791)
  dim: Received 2026-12-18 15:33:50 UT; 10 published photometry rows (5 filters x 2 epochs)
- label: Peak Excess
  value: F087 +858.7 ± 107.4 nJy (24.07 AB)
  dim: 8.0 sigma on Oct 31; F146 8.3 sigma (+508.8 nJy); bluer when brighter across 8 bands
- label: Detectors
  value: 5 detectors (WFI13, 14, 16, 17, 18)
  dim: 100/108 cutouts core-DQ=0; consistent across dithered exposures
- label: Persistence
  value: 0/288 Gaia predecessor hits
  dim: All 288 predecessor checks on Oct 28-31 clear (+96 outside global index)
- label: Host / Caveat
  value: 0.03" from compact red core (F087=989 nJy)
  dim: AGN/TDE variability not excluded; Legacy DEV galaxy 2.51" away; 0 ALeRCE hits
viewer_data:
  export_pill: AT 2026aobm · 8-band Roman SED brightening Oct 15 to Oct 31 (5 detectors)
  plot:
    mode: spectrum
    x_label: Pivot wavelength (micron)
    y_label: Total flux (nJy, 0.20" aperture)
    y_ref: 0
    legend_pos: top-left
    series:
    - label: 2026-10-15 (prog 1093, WFI16)
      color: '#64748b'
      style: points
      points:
      - - 0.62
        - 368.8
        - 162.3
      - - 0.869
        - 989.4
        - 67.4
      - - 1.06
        - 1408.3
        - 62.7
      - - 1.293
        - 1549.0
        - 62.4
      - - 1.464
        - 1592.3
        - 39.0
      - - 1.577
        - 1903.3
        - 46.8
      - - 1.842
        - 2291.7
        - 38.0
      - - 2.125
        - 2431.6
        - 55.5
    - label: 2026-10-28/29 (prog 1009, 5 dets)
      color: '#2563eb'
      style: points
      points:
      - - 0.62
        - 627.7
        - 171.5
      - - 0.869
        - 1652.9
        - 74.6
      - - 1.06
        - 2016.2
        - 67.3
      - - 1.293
        - 1864.8
        - 66.0
      - - 1.464
        - 2007.2
        - 45.6
      - - 1.577
        - 2141.7
        - 58.0
      - - 1.842
        - 2459.5
        - 37.3
      - - 2.125
        - 2500.8
        - 54.6
    - label: 2026-10-31 (prog 1009, WFI14)
      color: '#dc2626'
      style: points
      points:
      - - 0.62
        - 1077.1
        - 220.6
      - - 0.869
        - 1848.1
        - 83.6
      - - 1.06
        - 2128.5
        - 83.9
      - - 1.293
        - 2078.0
        - 71.3
      - - 1.464
        - 2101.0
        - 47.6
      - - 1.577
        - 2290.4
        - 59.3
      - - 1.842
        - 2388.4
        - 41.2
      - - 2.125
        - 2565.7
        - 51.9
reproduce:
  command: null
  files:
  - path: findings/code/roman-j165625p340813-transient/lc_S1009_F01.csv
    label: 8-band forced photometry across Oct 15, Oct 28-29, and Oct 31
  - path: findings/code/roman-j165625p340813-transient/audit_summary.json
    label: Predecessor persistence (0/288) and archive audit summary
  data_inputs: Roman WFI programs 1093 & 1009 L2 images (MAST/STScI), ESA Gaia DR3, ALeRCE, IRSA ZTF lightcurve,
    MAST PS1 DR2, SIMBAD/NED/Legacy DR10.
credit:
  observed_by: Nancy Grace Roman Space Telescope WFI, programs 1093 and 1009 (MAST/STScI).
  measured_by: '@pmcao.'
  found_by: '@pmcao.'
data:
  survey: Roman Space Telescope WFI programs 1093 and 1009
  release: Public STScI/MAST L2 archive
  usage_rules: Public data; WIS-TNS certificate AT 2026aobm (Report No. 337791).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered by our team on 2026-12-18 15:33:50 UTC as AT 2026aobm (Report No. 337791); no
    prior object within 15 arcsec.'
  - 'SIMBAD & Gaia DR3 (15 arcsec): 0 sources. Legacy DR10 DEV galaxy WISEA J165625.97+340814.2 sits 2.51
    arcsec away.'
  - 'ALeRCE ZTF (10 arcsec): 0 objects. IRSA ZTF LC (5 arcsec): 2 detections at min sep 1.761 arcsec (neighbor).
    PS1 DR2: nearest nDet=1 entry at 2.659 arcsec (z=20.82).'
  result: Unclaimed on TNS; persistence retired (0/288); nuclear nature open pending longer baseline or
    spectrum.
---

## Discovery & Follow-Up Verification

- **WIS-TNS Registration:** `AT 2026aobm` (Report No. `337791`, https://www.wis-tns.org/object/2026aobm), `RA = 254.107415`, `Dec = +34.136984`.
- **8-Band Rise:** Total flux in 0.20" apertures rose across all 8 Roman filters over 15.6 days (`100/108` cutouts `core-DQ=0`), with bluer-when-brighter excess (`+858.7 nJy` / `8.0 sigma` in `F087`, `+508.8 nJy` / `8.3 sigma` in `F146` by Oct 31).
- **Predecessor & Archive Audit:** `0/288` Gaia DR3 predecessor persistence hits (`96` outside global timeline); `0` Gaia sources in `15"`, `0` ALeRCE alerts in `10"`.
- **Caveats:** Centered `0.03"` on a compact red host core (`F087 = 989.4 nJy`), so nuclear AGN or TDE variability cannot be excluded over this 15.6-day baseline; no spectrum or host redshift.
