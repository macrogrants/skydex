---
id: roman-j151411p713102-transient
name: Roman J151411.30+713102.9 (AT 2026anzr)
short_description: Extragalactic F146 transient on 2026-12-04 in Roman prog 1028, absent in Euclid DR1
  Wide; AT 2026anzr
claim: 'Candidate extragalactic transient registered on WIS-TNS as AT 2026anzr (Report No. 337720): detected
  across 3 dithered Roman WFI F146 exposures on 2026-12-04 (WFI18, 352.0, 334.0, 319.1 nJy; 25.03-25.14
  AB; FWHM 0.240-0.259 arcsec; L2 WCS centroid residual 0.0065-0.0081 arcsec across an 8.5-px dither),
  with 0/3 predecessor persistence hits in Gaia DR3 (and 1 first-after-gap). Fainter in Oct 20-21 F129
  (58.3 +/- 4.0 nJy, WFI16) and absent in Euclid DR1 Wide (local 5th-percentile clean H depth 148.4 nJy
  / 25.97 AB across 3,140 sources in 180 arcsec), ruling out steady red SEDs (predicted H = 510-1138 nJy).
  Caveats: cross-filter comparison only, single Dec 4 F146 epoch, no spectrum.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao'
discovered_date: '2026-12-18'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j151411p713102-transient/f129_oct20.webp
    label: 2026-10-20 · F129 (WFI16, stack of 2 exposures; 58.3 nJy median in 8 exps)
  - src: findings/assets/roman-j151411p713102-transient/f146_dec04_1.webp
    label: '2026-12-04 14:54 UT · F146 (WFI18 #1, 352.0 nJy, AB 25.03)'
  - src: findings/assets/roman-j151411p713102-transient/f146_dec04_2.webp
    label: '2026-12-04 14:57 UT · F146 (WFI18 #2, 334.0 nJy, 8.5 px dither)'
  - src: findings/assets/roman-j151411p713102-transient/f146_dec04_3.webp
    label: '2026-12-04 15:00 UT · F146 (WFI18 #3, 319.1 nJy, FWHM 0.24")'
  cutout_label: Roman WFI L2 calibrated cutouts (program 1028); green circle marks J2000 228.547103 +71.517466
  fov_arcsec: 3.4
  scale_label: 1" (9.1 Roman pixels)
coords:
  ra_deg: 228.547103
  dec_deg: 71.517466
  epoch_mjd: 61378.6214
identifiers:
- AT 2026anzr
- TNS Report 337720
- Roman J151411.30+713102.9
- ICRS 228.547103 +71.517466
summary_rows:
- label: WIS-TNS
  value: AT 2026anzr (Report No. 337720)
  dim: Received 2026-12-18 10:40:13 UT; AB 25.0337 ± 0.0551 in F146
- label: F146 (Dec 4)
  value: 352.0 / 334.0 / 319.1 nJy (WFI18)
  dim: 3 dithered exposures (8.5 px shift); FWHM 0.240–0.259"; sep 0.007" from WCS
- label: F129 (Oct 20)
  value: 58.3 ± 4.0 nJy (26.99 AB, WFI16)
  dim: Median of 8 clean non-jump exposures; no prior F146 baseline
- label: Euclid DR1
  value: Absent (> 2.9"; H 5th-pct 148.4 nJy)
  dim: 3,140 clean sources in 180"; steady red SEDs predict H = 510–1138 nJy
- label: Persistence
  value: 0/3 predecessor hits (clear=3, +1 gap)
  dim: 6/6 positive controls hit on P1084_T73; no Gaia star within 15"
viewer_data:
  export_pill: AT 2026anzr · Roman F146 25.03 AB (Dec 4) vs Oct 20 F129 (26.99 AB) · Euclid H non-detection
  plot:
    mode: spectrum
    x_label: Pivot wavelength (micron)
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-left
    series:
    - label: Roman WFI F129 (2026-10-20, median n=8)
      color: '#64748b'
      style: points
      points:
      - - 1.293
        - 58.3
        - 4.0
    - label: Euclid DR1 H local 5th-pct limit
      color: '#94a3b8'
      style: points
      points:
      - - 1.771
        - 148.4
        - 29.7
    - label: Roman WFI F146 (2026-12-04, exp 1-3 mean)
      color: '#dc2626'
      style: points
      points:
      - - 1.464
        - 334.0
        - 10.2
reproduce:
  command: null
  files:
  - path: findings/code/roman-j151411p713102-transient/photometry.csv
    label: F129 baseline and 3 WFI18 F146 exposure measurements
  - path: findings/code/roman-j151411p713102-transient/audit_summary.json
    label: Predecessor persistence, WFI18 L2 PSF/centroid measurements, and archive checks
  data_inputs: Roman WFI program 1028 L2 calibrated exposures (MAST/STScI), IRSA Euclid DR1 Wide, ESA
    Gaia DR3 TAP, ALeRCE/IRSA ZTF, MAST PS1 DR2.
credit:
  observed_by: Nancy Grace Roman Space Telescope WFI, program 1028 (MAST/STScI).
  measured_by: '@pmcao (UIUC).'
  found_by: '@pmcao.'
data:
  survey: Roman Space Telescope WFI commissioning program 1028
  release: Public STScI/MAST L2 archive
  usage_rules: Public data; WISE/TNS certificate AT 2026anzr (Report No. 337720).
known_check:
  date: '2026-12-18'
  sources:
  - 'WIS-TNS: Registered by our team on 2026-12-18 10:40:13 UTC as AT 2026anzr (Report No. 337720); no
    prior report within 15 arcsec.'
  - 'Euclid DR1 Wide (IRSA): 0 counterparts within 2.898 arcsec; 3,140 clean sources within 180 arcsec
    give empirical H 5th-percentile depth 148.4 nJy (25.97 AB).'
  - 'Gaia DR3 (15 arcsec): 0 sources. ALeRCE/ZTF (10 arcsec): 0 objects. IRSA ZTF lightcurve (5 arcsec):
    0 rows. PS1 DR2: nearest single-epoch (nDet=1) catalog entry is 0.918 arcsec away (r=21.23).'
  result: Unclaimed prior to AT 2026anzr; hostless/faint extragalactic transient with caveat of single
    F146 epoch.
---

## Discovery & Follow-Up Verification

- **WIS-TNS Registration:** `AT 2026anzr` (Report No. `337720`, https://www.wis-tns.org/object/2026anzr), discovered at `RA = 228.547103`, `Dec = +71.517466` (`Roman J151411.30+713102.9`).
- **L2 WFI18 Verification:** Direct L2 `cal.asdf` measurements across the 3 consecutive Dec 4 `F146` exposures (`14:54:53` to `15:00:09 UT`) yield `dq_center = 0`, peak `S/N = 14.6–16.5`, point-source `FWHM = 0.240–0.259 arcsec`, and WCS sky centroids matching `J151411.30+713102.9` to `0.0065–0.0081 arcsec` across the `8.5 px` dither.
- **Persistence & SED Exclusion:** `0/3` Gaia DR3 predecessor persistence hits (`1` first-after-gap); steady red SEDs (300–1500 K blackbodies, power laws $\nu^{-2}$ to $\nu^{-8}$, $z \sim 2.5$–$3.3$ Balmer breaks) predict Euclid `H = 510–1138 nJy`, ruled out by the `148.4 nJy` local Euclid DR1 5th-percentile floor.
- **Caveats:** Cross-filter brightening (`F129` to wide `F146`), single Dec 4 `F146` epoch (5.3 min span), no spectrum.
