---
id: vultur-variable-candidates
name: "3 Uncatalogued Periodic Variable Candidates (host correction 2026-12-14: TIC 301323082 is neighbour EB TIC 301323090; periods corrected 2026-12-14)"
batch_count: 3
short_description: "3 periodic variables; 2/2 testable Gaia-confirmed at predicted phase 2026-12-19, third untestable; 1 PSF-flagged"
claim: "3 periodic variable stars (adopted periods 1.535826-4.848143 d, fold depths 2,425-22,505 ppm; periods corrected 2026-12-14, shifts -449 to +732 ppm for the standing 3) detected in TESS light curves are absent from the VSX, ASAS-SN, SIMBAD, Gaia DR4 variability, IJspeert et al. EB-candidate, Chakraborty et al. EB, Kostov, Prsa et al. 2022 TESS eclipsing-binary and Villanova rolling TESS EB records checked through 2026-12-14 (Villanova re-scraped live 2026-12-14, 4,578 rows, all absent exact and positional), and their dip centroids sit on the target stars under stacked multi-sector difference imaging. They are variable-star candidates, most plausibly eclipsing binaries. TIC 118805166 is kept flagged (PSF localisation unresolved, bounded: no capable neighbour within 35 arcsec). HOST CORRECTION 2026-12-14: the fourth member of the previous claim, TIC 301323082, is withdrawn - sky-frame PSF difference imaging in all 8 sectors tested centres on the capable neighbour TIC 301323090 (7.9 arcsec away, an IJspeert EB candidate classified EA in the Zhou et al. cache), whose own QLP aperture eclipses 26-31% at the same ephemeris against ~4% diluted in the target aperture. Batch 4 -> 3. This corrects the 4-object claim merged 2026-12-14, which had corrected the 9-object claim merged 2026-12-12: 5 of the 9 are known eclipsing binaries in Prsa et al. 2022, now listed as labelled recoveries. ASAS-SN: absent for all 3. ZTF/ATLAS do not extend to these declinations."
claim_type: new discovery
status: candidate
kind: periodic variable star candidates
moving: false
discoverer: "Gilang Adam (@bO-05)"
discovered_date: "2026-12-11"
viewer: data-plot
images:
  cutout: null
  cutouts: []
  cutout_label: null
  fov_arcsec: 216
  survey: auto
  blink_surveys: []
  scale_label: "216 arcsec field"
  figure: findings/assets/vultur-variable-candidates/host_correction_301323082.png
  figure_caption: "Host correction 2026-12-14. Left: eclipse difference-image PSF centre by sector for the signal formerly listed under TIC 301323082 (star, origin); every sector clusters on neighbour TIC 301323090 (red X, 7.9 arcsec away), S111 partial shown as square. Right: QLP SAP fold depth at the same ephemeris, 26-31% in the neighbour aperture vs ~4% diluted in the target aperture."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
  - "TIC 467844642"
  - "TIC 118805166"
  - "TIC 1815870369"
summary_rows:
  - label: source sample
    value: "Project VULTUR scan of 1,879,371 bright TESS stars (Tmag <= 13.0); 47,045 periodic signals in the merged candidate table"
  - label: this batch
    value: "3 stacked-centroid-vetted periodic variables with no catalogue identity in any layer checked incl. Prsa et al. 2022 + Villanova rolling (2026-12-13); TIC 301323082 withdrawn 2026-12-14 as neighbour EB TIC 301323090; 5 of the previous 9 are Prsa known EBs and 2 further on-target objects are Chakraborty known EBs, all listed as recoveries; full ledgers attached"
  - label: withdrawn
    value: "11 of the original 17 are neighbour eclipses (stacked offsets 0.57-1.32 px at 4.0-46.9 sigma) and 2 are unresolved probable blends; original flagship TIC 304945355 is a blend"
  - label: periods / depths
    value: "adopted 1.535826-4.848143 d (corrected 2026-12-14, shifts -449 to +732 ppm for the standing 3); fold depths 2,425-22,505 ppm"
  - label: status
    value: "candidates - EB nature not spectroscopically confirmed; TIC 118805166 PSF-flagged; ASAS-SN absent all 3"
viewer_data:
  plot:
    mode: phase
    x_label: "Phase (P = 5.968967 d)"
    y_label: "Relative flux (ppm)"
    series:
      - label: "TIC 358108063 (Prsa known-EB recovery, formerly flagship) - QLP SAP flux, sectors 1/2/13/39/67/93, 120 phase bins (median)"
        points: [[0.0042, -76882.7, 1068.0], [0.0125, -18500.0, 1690.8], [0.0208, 1001.1, 113.2], [0.0292, 1021.2, 117.8], [0.0375, 1093.7, 111.8], [0.0458, 873.9, 143.8], [0.0542, 1111.5, 120.1], [0.0625, 915.3, 131.7], [0.0708, 771.6, 143.9], [0.0792, 803.2, 131.2], [0.0875, 806.8, 165.6], [0.0958, 525.1, 143.6], [0.1042, 568.1, 157.1], [0.1125, 461.5, 154.6], [0.1208, 658.7, 134.3], [0.1292, 549.9, 125.3], [0.1375, 626.5, 150.5], [0.1458, 529.9, 141.4], [0.1542, 749.8, 132.6], [0.1625, 527.0, 153.1], [0.1708, 707.4, 133.5], [0.1792, 609.9, 165.3], [0.1875, 522.9, 141.5], [0.1958, 604.4, 154.1], [0.2042, 428.6, 165.6], [0.2125, 118.1, 139.7], [0.2208, 397.5, 135.6], [0.2292, 503.3, 133.9], [0.2375, 431.6, 148.4], [0.2458, 330.4, 136.3], [0.2542, 444.7, 127.6], [0.2625, 272.4, 122.9], [0.2708, 212.3, 140.1], [0.2792, 121.7, 134.6], [0.2875, 242.2, 130.4], [0.2958, 35.9, 148.7], [0.3042, 150.3, 141.0], [0.3125, 124.9, 147.3], [0.3208, -8.5, 144.2], [0.3292, -561.4, 134.8], [0.3375, -536.9, 148.4], [0.3458, -393.8, 158.9], [0.3542, -427.4, 140.6], [0.3625, -487.9, 157.7], [0.3708, -679.5, 156.3], [0.3792, -445.6, 123.8], [0.3875, -762.6, 146.3], [0.3958, -463.6, 153.5], [0.4042, -779.2, 149.7], [0.4125, -783.7, 129.9], [0.4208, -718.2, 144.9], [0.4292, -732.1, 142.8], [0.4375, -894.1, 148.7], [0.4458, -1112.7, 139.4], [0.4542, -1081.6, 157.2], [0.4625, -1272.5, 139.9], [0.4708, -1122.9, 116.8], [0.4792, -1308.4, 125.3], [0.4875, -16949.2, 1790.8], [0.4958, -94549.5, 2211.4], [0.5042, -112519.6, 993.8], [0.5125, -38473.2, 2422.2], [0.5208, -1506.9, 142.5], [0.5292, -975.2, 145.1], [0.5375, -1047.2, 131.6], [0.5458, -995.5, 128.5], [0.5542, -1251.5, 137.9], [0.5625, -1192.3, 138.4], [0.5708, -1253.3, 162.1], [0.5792, -1383.4, 145.7], [0.5875, -1246.7, 139.8], [0.5958, -1180.4, 144.6], [0.6042, -959.3, 160.2], [0.6125, -958.4, 131.7], [0.6208, -892.6, 152.7], [0.6292, -653.4, 128.3], [0.6375, -1022.2, 143.1], [0.6458, -671.4, 125.8], [0.6542, -657.7, 127.2], [0.6625, -571.3, 133.9], [0.6708, -557.8, 129.5], [0.6792, -512.5, 118.6], [0.6875, -727.5, 110.9], [0.6958, -316.6, 126.9], [0.7042, -535.9, 125.2], [0.7125, -417.3, 103.1], [0.7208, -312.6, 121.5], [0.7292, -310.1, 122.9], [0.7375, -333.2, 123.8], [0.7458, -257.7, 121.7], [0.7542, -344.8, 112.4], [0.7625, -298.8, 130.3], [0.7708, -154.9, 132.6], [0.7792, -14.2, 132.6], [0.7875, -27.4, 134.2], [0.7958, 3.9, 135.0], [0.8042, 153.9, 154.6], [0.8125, 97.1, 142.1], [0.8208, 289.1, 128.8], [0.8292, 282.6, 136.0], [0.8375, 340.0, 141.0], [0.8458, 372.1, 153.3], [0.8542, 823.2, 139.8], [0.8625, 624.0, 128.1], [0.8708, 720.0, 136.5], [0.8792, 677.0, 118.7], [0.8875, 970.9, 122.9], [0.8958, 796.4, 138.1], [0.9042, 873.4, 129.6], [0.9125, 793.1, 150.6], [0.9208, 641.7, 124.9], [0.9292, 1108.4, 120.3], [0.9375, 882.6, 116.0], [0.9458, 966.8, 106.7], [0.9542, 1036.8, 106.5], [0.9625, 893.1, 101.1], [0.9708, 1066.3, 118.1], [0.9792, 1066.1, 117.1], [0.9875, -18528.7, 1679.1], [0.9958, -76140.8, 1118.7]]
reproduce:
  command: null
  files:
    - path: findings/code/vultur-variable-candidates/stacked_table_17.csv
      label: "Stacked multi-sector centroid recheck of the original 17: verdicts, offsets, errors, neighbour candidates"
    - path: findings/code/vultur-variable-candidates/shortlist_new_7.csv
      label: "7 members recovered from the centroid-inconclusive pool: stacked verdicts, multi-sector fold depths"
    - path: findings/code/vultur-variable-candidates/prsa_sweep_variable9.csv
      label: "Prsa et al. 2022 + Villanova rolling positional sweep of the 9 + 2 controls: separations, periods, exact-TIC flags (2026-12-13)"
    - path: findings/code/vultur-variable-candidates/period_correction_ledger.csv
      label: "2026-12-14 period correction: listed vs adopted periods/epochs, alias, PSF, catalogue and stellar caveats for the 4"
    - path: findings/code/vultur-variable-candidates/period_refinement_ledger.csv
      label: "Two-method period refinement (methods A/B, errors, sectors, depth/secondary/odd-even, alias verdicts incl. controls)"
    - path: findings/code/vultur-variable-candidates/catalogue_refresh_ledger.csv
      label: "2026-12-14 catalogue refresh incl. live Villanova rolling scrape; not-done layers stated, never absence"
    - path: findings/code/vultur-variable-candidates/psf118_ledger.csv
      label: "TIC 118805166 PSF flagged-unresolved tests: split halves, phase null, Gaia neighbour bound, controls"
    - path: findings/code/vultur-variable-candidates/reproduce_period_correction.py
      label: "Recount script: verifies 4/4 material period shifts from the attached ledger"
    - path: findings/code/vultur-variable-candidates/host_all_sectors_psf.csv
      label: "Host correction 2026-12-14: sky-frame PSF centre, distances and forced-centre SSE per sector (8 sectors incl. S111 partial) for TIC 301323082 signal"
    - path: findings/code/vultur-variable-candidates/host_qlp_depths.csv
      label: "QLP SAP fold depths at the adopted ephemeris for TIC 301323082 vs neighbour TIC 301323090 apertures (S111 not-done, HTTP 404)"
    - path: findings/code/vultur-variable-candidates/host_psf_ledger.csv
      label: "S111 partial + S101 control PSF tests: primary, phase nulls, parity and time splits, bootstrap"
    - path: findings/code/vultur-variable-candidates/host_coverage.csv
      label: "TESScut coverage for S111 partial and S101 control cutouts"
    - path: findings/code/vultur-variable-candidates/reproduce_host_correction.py
      label: "Recount script: asserts neighbour-host verdict in 8/8 sectors from the attached ledgers (exit 0)"
    - path: findings/code/vultur-variable-candidates/run_s111_psf.py
      label: "S111 PSF host-resolve run script (frozen gates in Corrections entry)"
    - path: findings/code/vultur-variable-candidates/validate_host.py
      label: "All-sector PSF validation + neighbour/target QLP depth script"
    - path: findings/code/vultur-variable-candidates/ledger_480.csv
      label: "Full 480-object uncatalogued pool: measurements plus every catalogue-layer, centroid and fold flag (<= 500 KB)"
  repo: "https://github.com/bO-05/project-vultur-remeasurement"
  data_inputs: "NASA TESS QLP/SPOC light curves and TESSCut pixels via MAST; bright-star sample from TIC v8.2 (Tmag <= 13.0)"
credit:
  observed_by: "NASA TESS (public archive)"
  measured_by: "Gilang Adam"
  found_by: "Gilang Adam (Project VULTUR)"
data:
  survey: "NASA TESS"
  release: "QLP + SPOC FFI light curves"
  usage_rules: "Public archive data (MAST); no proprietary restrictions"
known_check:
  date: "2026-12-14"
  sources:
    - "AAVSO VSX full bulk catalogue via VizieR B/vsx/vsx (10,305,140 rows, incl. Gaia DR3 variables)"
    - "NASA Exoplanet Archive TOI + confirmed planets (fresh TAP pull, 2026-12-11)"
    - "Kostov et al. 2025 vetted EB table and ~900k unvetted eclipse-like list"
    - "SIMBAD via the Harvard mirror TAP (otype + neighbours)"
    - "IJspeert et al. 2024 EB-candidate catalog, J/A+A/691/A242/obaf-eb1 (bulk, exact-TIC)"
    - "Gaia DR4 variability classification, NSS orbits, RUWE (bulk TAP, 480/480 matched)"
    - "Chakraborty et al. 2020 EB catalogue, J/MNRAS/499/4011/tablea1 (live VizieR cones)"
    - "ASAS-SN variable catalogue, VizieR II/366 (live cones, 21 arcsec)"
    - "Prsa et al. 2022 TESS eclipsing binaries, VizieR J/ApJS/258/16 (full catalogue, 4,584 rows, positional 21 arcsec + exact TIC, 2026-12-13)"
    - "Villanova rolling TESS EB catalogue, tessebs.villanova.edu (live list re-scraped 2026-12-14, 4,578 rows; all 4 absent exact + positional, detail pages state not in the catalog; all 4 controls hit with period match)"
  result: "HOST CORRECTION 2026-12-14: TIC 301323082 withdrawn, host is neighbour TIC 301323090 (IJspeert EB candidate, Zhou EA cache row); batch 4 -> 3 (see Corrections). PERIODS CORRECTED 2026-12-14 (see Corrections); Villanova live re-scrape 2026-12-14 confirms all 4 absent. Chakraborty/Gaia vari live refresh not-done 2026-12-14 (service egress), resting on 2026-12-13. CORRECTED 2026-12-13: 5 of the previous 9 ARE in Prsa et al. 2022 (see Corrections); none of the surviving 4 has a Prsa or Villanova rolling entry within 21 arcsec or by exact TIC (controls TIC 260504147/260659986 both recovered). Earlier result for the 9: none of the 9 has a VSX entry, an ASAS-SN entry (0/9 within 21 arcsec, measured 2026-12-11), a non-plain SIMBAD identity, a Gaia DR4 variability class, an IJspeert EB-candidate listing, a Chakraborty EB listing, or a Kostov vetted/unvetted listing. The Chakraborty layer removed 2 on-target objects from an earlier 11-object draft (TIC 260504147, P = 8.418 d, and TIC 260659986, P = 3.5699 d, both class eb), now listed as labelled recoveries. Matching controls: known ASAS-SN/VSX, VSX ROT and Chakraborty eb rows recovered exactly for control targets; the identical pipeline recovers exactly the known 28 VSX matches and 3/3 TOIs among VULTUR's 79 planet survivors."
reported_to: "not yet"
---

## Evidence
Project VULTUR scanned 1,879,371 bright TESS stars (Tmag <= 13.0, TIC v8.2) for transit-like dips (751,095 raw flags; planet-candidate batch at skydex.org/vultur-tess-candidates). The merged candidate table holds 47,045 periodic signals. A high-confidence cut (SNR >= 30, at least 5 transits, depth >= 1,000 ppm) left 1,049; removing the 79 planet survivors and every object with a catalogue identity - VSX bulk match (424 removed), TOI (17), Kostov vetted (2), SIMBAD non-plain otype (87), EB/SB/V neighbours and duplicates - left a 480-object pool with no known identity. Two further layers were then applied to all 480: the IJspeert et al. 2024 EB-candidate catalog flagged 88, and Gaia DR4 variability classification flagged 44 (119 either). The clean pool - not in Kostov's unvetted list, not IJspeert-listed, no Gaia variability class - is 200 objects.

The original batch of 17 came from single-sector difference-image centroid vetting of the top 150 clean-pool objects by SNR (17 CLEAN, 22 OFFSET, 105 INCONCLUSIVE, 6 ERROR). That vetting was wrong for most of the 17. Stacked multi-sector difference imaging (up to 6 TESSCut sectors per target, per-sector QLP-SAP phase alignment, sky-grid stacking, bootstrap errors; CLEAN = diff peak >= 3 sigma, offset < 0.5 px and < 3 sigma; ON-TARGET-CONSISTENT = offset < 0.5 px at >= 3 sigma formal; OFFSET = offset >= 0.5 px at >= 3 sigma) rechecked all 17: 4 CLEAN, 11 OFFSET, 2 INCONCLUSIVE. The same stacked method applied to the 105 previously inconclusive objects resolved them as 84 OFFSET, 14 INCONCLUSIVE, 4 CLEAN and 3 ON-TARGET-CONSISTENT; those 7 on-target objects, all confirming in multi-sector QLP SAP folds with every used sector above 3 sigma, join the 4 survivors to make 11 on-target objects. A full catalogue recheck of the 11 (VSX, ASAS-SN, SIMBAD, IJspeert, Chakraborty, Kostov, Gaia DR4) then removed 2 as known eclipsing binaries in Chakraborty et al. 2020, leaving a 9-object batch; a further Prsa et al. 2022 layer applied 2026-12-13 then removed 5 of those 9 as known EBs, leaving a 4-object batch, reduced to the standing 3 by the 2026-12-14 host correction below; all 7 known EBs are listed below as labelled recoveries. The full 480-object ledger and both stacked tables are attached; nothing was dropped silently.

Root cause of the original error, stated plainly: the single-sector centroid used a 5x5-pixel window. Neighbour eclipse peaks 25-80 arcsec away fell outside that window, and the out-of-eclipse centroid was pulled the same way, so 13 of 17 single-sector CLEAN verdicts were window-truncation artifacts. Single-sector 5x5 centroids are not a sufficient localisation standard; stacked multi-sector centroiding is.

## Measured
Periods are VULTUR measurements on QLP/SPOC light curves; fold depth is the phase-folded dip depth (sector-median or combined SAP fold as attached); stacked verdict and offset are from the stacked multi-sector difference imaging described above.

| TIC | Period (d) | Fold depth (ppm) | SNR | Tmag | Stacked verdict | Offset (px) | Err (arcsec) | Note |
|---|---|---|---|---|---|---|---|---|
| TIC 2054492348 | 3.38712 | 16,687 | 75.1 | 10.73 | CLEAN | 0.09 | 1.9 | Prsa known EB, recovery (not counted) |
| TIC 1815870369 | 1.535825782 +/- 0.0000031 (epoch BTJD 2037.583133) | 22,469 | 51.6 | 10.64 | CLEAN | 0.15 | 3.3 | stands |
| TIC 31743416 | 0.62300 | 9,450 | 37.6 | 10.83 | CLEAN | 0.04 | 3.7 | Prsa known EB, recovery (not counted) |
| TIC 301323082 | 1.526896091 +/- 0.0000066 (epoch BTJD 1569.994593; alias unresolved, 2P = 3.053792 d not excluded) | 42,142 | 79.1 | 10.24 | ON-TARGET-CONSISTENT (magnitude only; direction gate fails, see Corrections) | 0.24 | 0.4 | WITHDRAWN 2026-12-14: host is neighbour TIC 301323090, not counted |
| TIC 358108063 | 5.968967 (listed 2.98448, half-period alias) | 75,923 / 54,348 alternate | 71.7 | 10.88 | CLEAN | 0.00 | 0.4 | Prsa known EB, recovery (not counted) |
| TIC 467844642 | 4.848143401 +/- 0.0000155 (epoch BTJD 1572.986913) | 22,505 | 60.2 | 10.64 | ON-TARGET-CONSISTENT | 0.45 | 1.9 | new (inconclusive pool) |
| TIC 231840927 | 0.81787 | 2,209 | 51.2 | 10.0 | CLEAN | 0.30 | 7.4 | Prsa known EB, recovery (not counted) |
| TIC 260003467 | 2.604437 (listed 1.30222, half-period alias) | 5,972 / 2,514 alternate | 38.2 | 10.69 | CLEAN | 0.38 | 6.6 | Prsa known EB, recovery (not counted) |
| TIC 118805166 | 4.800676385 +/- 0.0000294 (epoch BTJD 1656.142324) | 2,425 | 36.5 | 10.15 | CLEAN (centroid); PSF localisation unresolved, flagged | 0.13 | 9.7 | new; secondary 0.37 of primary |

Two periods are doubled from the pipeline listing, confirmed by odd/even eclipse depths in the aligned multi-sector stack: TIC 358108063 true period 5.968967 d (odd 75,923 +/- 2,308 ppm vs even 54,348 +/- 1,631 ppm, ratio 1.40, 7.6 sigma; no eclipse at phase 0.5 of the listed period) and TIC 260003467 true period 2.604437 d (odd 5,972 +/- 131 ppm vs even 2,514 +/- 97 ppm, ratio 2.38, 21.2 sigma). TIC 231840927 true period is 1.6357575 d (Prsa), double the listed 0.81787 d - a third half-period alias in the batch. TIC 118805166 has a secondary at 0.37 of primary depth; its centroid is clean (0.25 px, 6/6 sectors) but PSF-fit localisation is unresolved (0.99 px, SNR 2.9, scattered per-sector positions; no capable neighbour, brightest G 17.5 at 16 arcsec), so it is kept flagged in the standing batch of 3.

Known-EB recoveries (on-target under the same stacked centroiding, but catalogued; not counted in the 3): Prsa et al. 2022 - TIC 358108063 (P = 5.9716437 d, Morph 0.249, sectors 2,13), TIC 231840927 (P = 1.6357575 d, Morph 0.261), TIC 260003467 (P = 2.6044827 d, Morph 0.246), TIC 31743416 (P = 0.6228886 d, Morph 0.496), TIC 2054492348 as duplicate TIC 280685089 (P = 3.385219 d, Morph 0.377, 0.72 arcsec). Chakraborty et al. 2020 - TIC 260504147, a survivor of the original 17, is a Chakraborty et al. 2020 EB at P = 8.418 d (class eb, delta 17.577%; Gaia DR4 vari_classifier prob_ecl = 0.927), and TIC 260659986, recovered from the inconclusive pool, is a Chakraborty EB at P = 3.5699 d (class eb, delta 16.691%). Both were in an earlier 11-object draft of this correction and are removed from the uncatalogued claim.

Withdrawn and unresolved members of the original 17 (candidate neighbour sources are the brightest aligned TIC neighbours within 85 arcsec; candidates, not proven sources, since several difference peaks sit at the 42-arcsec grid edge):

| TIC | Period (d) | Stacked verdict | Offset (px) | Offset sigma | Candidate neighbour source |
|---|---|---|---|---|---|
| TIC 304945355 | 2.96547 | OFFSET | 1.28 | 46.9 | TIC 305621430 (55 arcsec, Tmag 12.4) |
| TIC 384818632 | 3.08893 | OFFSET | 1.19 | 10.6 | TIC 384818625 (31 arcsec, Tmag 15.7) |
| TIC 318256100 | 1.00209 | OFFSET | 0.78 | 14.5 | TIC 318256154 (35 arcsec, Tmag 11.8) |
| TIC 378722908 | 1.83698 | OFFSET | 0.67 | 16.3 | TIC 378722864 (25 arcsec, Tmag 12.1) |
| TIC 392118872 | 3.97427 | OFFSET | 1.32 | 5.8 | TIC 392118905 (61 arcsec, Tmag 13.1) |
| TIC 174290965 | 1.63271 | OFFSET | 1.15 | 4.0 | TIC 174290971 (81 arcsec, Tmag 12.1) |
| TIC 403405488 | 1.14869 | OFFSET | 1.22 | 5.3 | TIC 403405497 (53 arcsec, Tmag 12.9) |
| TIC 418659523 | 4.44515 | OFFSET | 1.28 | 16.4 | TIC 418659525 (52 arcsec, Tmag 14.0) |
| TIC 460300694 | 0.84800 | OFFSET | 0.63 | 9.8 | TIC 460300732 (19 arcsec, Tmag 11.1) |
| TIC 467024232 | 2.60406 | OFFSET | 0.57 | 5.3 | TIC 467024032 (81 arcsec, Tmag 13.7; ambiguous) |
| TIC 394444220 | 5.50732 | OFFSET | 1.28 | 13.3 | TIC 394444197 (58 arcsec, Tmag 11.8) |
| TIC 447733375 | 1.31579 | INCONCLUSIVE | 0.93 | 2.5 | TIC 447733367 (69 arcsec, Tmag 11.8) - probable blend |
| TIC 370374411 | 2.54043 | INCONCLUSIVE | 0.77 | 2.9 | TIC 370374440 (65 arcsec, Tmag 12.4) - probable blend |

## Inferred
Depths of 2,425-22,505 ppm with recurring dips and on-target stacked centroids make eclipsing binaries the most plausible class for most of the 3; ellipsoidal or pulsating variables are not excluded for the shallowest members. No companion mass, radius, or spectral type is inferred: there is no spectroscopy, and several periods may be half the orbital period where primary and secondary eclipses look alike.

Multi-sector strengthening of the original 17 (SAP-flux folds across 156 sector light curves) confirmed repeating eclipses in 3-35 sectors per object, but its five-object second tier and "12 hold" split are superseded by the stacked recheck: all five second-tier objects are OFFSET or INCONCLUSIVE, and so are 8 of the 12 that held. Fold repeatability does not localise a signal; only the stacked centroid does. For the surviving members, no secondary or half-period statement from that pass is retained.

## Confidence
Judgment call, not a computed probability. The catalogue-absence claim is control-verified (known matches recovered exactly, headline counts recomputed independently) but bounded: absence is claimed only for the records listed (ASAS-SN now measured 0/9), and a VSX-only control on known bright EBs showed catalogue absence is weak evidence on its own. Localisation now rests on stacked multi-sector centroiding with bootstrap errors, the standard the original batch should have met. One standing member (TIC 467844642) is ON-TARGET-CONSISTENT rather than CLEAN (offset < 0.5 px but formally >= 3 sigma because bootstrap errors are small); it is included with that status explicit in the table. The withdrawn TIC 301323082 also carried that label on magnitude alone, which is the failure the 2026-12-14 direction gate now closes.

## Left out
The other pool objects are excluded from this batch but retained with flags in the attached ledger: 119 flagged by IJspeert/Gaia layers, 178 on Kostov's unvetted list, 22 single-sector OFFSET blends, and of the 105 formerly inconclusive, 84 stacked OFFSET and 14 stacked INCONCLUSIVE. Signals below the SNR/depth cut were not mined; the parent scan's periodic table is far larger than the 1,049-object high-confidence subset.

## Open questions
Ground-based photometry would confirm periods and eclipse shapes cheaply at these magnitudes (Tmag 10.15-10.64 for the 3); a single spectrum per target would settle the EB classification. Newer southern releases of ZTF/ATLAS, if published, are the remaining catalogue layers.

## Reproduce
Public evidence repo: https://github.com/bO-05/project-vultur-remeasurement. Attached: ledger_480.csv (complete 480-object pool with every flag applied through 2026-12-11), stacked_table_17.csv (stacked recheck of the original 17), shortlist_new_7.csv (the 7 recovered members with multi-sector fold depths), prsa_sweep_variable9.csv (Prsa/Villanova sweep of the 9 + 2 controls, 2026-12-13). Parent sample: TIC v8.2, Tmag <= 13.0, 1,879,371 stars; light curves are public at MAST.

## Corrections

- 2026-12-11: ASAS-SN/ZTF/ATLAS layer added. ASAS-SN variable catalogue: 0/17 within 21 arcsec, 0 exact-TIC; pool 2/480 neighbour matches only. ZTF and ATLAS variable catalogues have no entries at these declinations (southernmost -20.78 and -35.00 deg vs batch -83.49 to -55.16 deg), so the earlier "unchecked" caveat is replaced by a coverage statement. No object changed status.

- 2026-12-11: multi-sector strengthening added (SAP folds, centroid errors, refined periods,
  secondary/odd-even analysis, five-object second tier). Claim centroid wording softened to
  match measured errors; stale depth range corrected. No object removed.

- 2026-12-11 (major correction): stacked multi-sector difference imaging rechecked all 17
  members. Only 4 stand as centroid-clean (TIC 260504147 offset 0.01 px, TIC 31743416 0.04 px,
  TIC 2054492348 0.09 px, TIC 1815870369 0.15 px). Eleven are neighbour eclipses (offsets
  0.57-1.32 px at 4.0-46.9 sigma), including the original flagship TIC 304945355 (1.28 px,
  46.9 sigma; candidate source TIC 305621430, 55 arcsec, Tmag 12.4), whose fold plot and
  cutout headed the original entry and are replaced above by TIC 358108063. Two (TIC 447733375, TIC 370374411)
  are unresolved probable blends. Root cause: the original single-sector centroid window was
  5x5 pixels and excluded neighbour peaks 25-80 arcsec away; 13 of 17 CLEAN verdicts were
  window-truncation artifacts. The same stacked method resolved the 105 previously
  centroid-inconclusive clean-pool objects (84 OFFSET, 14 INCONCLUSIVE, 4 CLEAN,
  3 ON-TARGET-CONSISTENT); the 7 on-target objects join the batch, giving the corrected
  11 on-target objects. A full catalogue recheck of the 11 then removed TIC 260504147 and
  TIC 260659986 as Chakraborty et al. 2020 known EBs (listed above as labelled recoveries),
  and confirmed ASAS-SN absence for all remaining 9 (0/9 measured), giving the corrected
  9-object claim above. Half-period aliases for TIC 358108063 (true P = 5.968967 d) and
  TIC 260003467 (true P = 2.604437 d) confirmed by odd/even depths. Stacked tables attached.

- 2026-12-13 (major correction): Prsa et al. 2022 TESS eclipsing-binary catalogue
  (J/ApJS/258/16, full 4,584-row catalogue, positional 21 arcsec + exact TIC) and the
  Villanova rolling TESS EB list (live scrape 2026-12-13, 4,584 rows / 4,578 unique TIC;
  TIC set differs from Prsa by one entry each way, sectors updated) were applied to the
  batch - a layer missing from every earlier stack. Five of the 9 are Prsa known EBs:
  TIC 358108063 (flagship of the 9-object claim), TIC 231840927 (true P = 1.6357575 d,
  double the listed period), TIC 260003467, TIC 31743416, and TIC 2054492348 under
  duplicate TIC 280685089 at 0.72 arcsec (positional matching required; exact-TIC-only
  matching misses it). Both Chakraborty controls recovered exactly. Corrected
  uncatalogued batch: 4 (TIC 301323082, TIC 467844642, TIC 118805166 flagged,
  TIC 1815870369), absent from Prsa/Villanova within 21 arcsec and by exact TIC.
  Root cause: catalogue layer applied late, same pattern as the Chakraborty 11-to-9
  correction. Prsa + Villanova rolling are now permanent stack layers for every TESS
  variable/EB claim, positional not exact-TIC-only. Sweep ledger attached
  (prsa_sweep_variable9.csv). Headline, identifiers, summary and known_check updated;
  flagship cutout removed, fold plot relabelled as recovery.

- 2026-12-14 (period correction, count unchanged at 4): two-method refinement on QLP SAP
  (methods agree <= 0.94 sigma, gates frozen before testing) shows all four published periods
  were materially wrong: TIC 301323082 1.525541 -> 1.526896091 d (+888 ppm; fold at the listed
  period is destroyed, -213 ppm vs 42,142 ppm adopted), TIC 467844642 4.850322 -> 4.848143401 d
  (-449 ppm), TIC 118805166 4.797163 -> 4.800676385 d (+732 ppm), TIC 1815870369 1.536124 ->
  1.535825782 d (-194 ppm). Epochs in the Measured table. Half-period alias ruled out for
  467844642, 118805166 and 1815870369; unresolved for 301323082 (odd eclipses deeper in all
  7 sectors, no secondary; 2P = 3.053792 d with near-equal eclipses not excluded), so its
  period must be read with the alias open. The known-alias control failed the frozen gate
  (secondary clause tripped by out-of-eclipse modulation), stated in the attached ledger;
  thresholds were not moved. TIC 118805166 stays PSF-flagged: offset 0.989 +/- 0.593 px at
  SNR 2.90 is noise-level (split halves point 164 deg apart; phase null reproduces the fitted
  amplitude), centroid clean 0.247 px, and no catalogued source within 35 arcsec can produce
  the depth; an unresolved companion < ~5 arcsec is not excluded. TIC 1815870369 PSF-clean
  0.133 px at SNR 19.5 on 10 sectors (strengthened). Giant-radius caveat: TIC 301323082
  (R = 40.5 Rsun vs orbital a_max 8.85 Rsun) and TIC 118805166 (R = 28.0 vs 19.0) catalogue
  radii are physically impossible for the eclipsing host, so the signal comes from an
  unresolved companion or, for 301323082, possibly the capable Gaia neighbour 7.9 arcsec away
  (flux ratio 0.30 vs depth 0.042; PSF offset 0.31 px on-target-consistent) - host identity
  for 301323082 is the weakest point in the batch and is not closed. Villanova rolling
  catalogue re-scraped live 2026-12-14 (4,578 rows): all 4 absent exact and positional,
  controls hit. Chakraborty and Gaia vari/veb/NSS live refresh was not-done on 2026-12-14
  (service egress failures, stated in the attached catalogue ledger, never claimed as
  absence); those layers rest on 2026-12-13. Folds at adopted periods attached as figure.

- 2026-12-14 (host correction, batch 4 -> 3): TIC 301323082 is withdrawn. The
  eclipsing host is the capable neighbour TIC 301323090, 7.9 arcsec away
  (G-band flux ratio ~0.30 vs depth 0.042), already an IJspeert et al. OBAF EB
  candidate (score 2.0) and classified EA in the Zhou et al. cache row held
  locally. Gates were frozen before the sector-111 PSF run. Sector 111 is
  partial (6.81 d span, 5 eclipses; sector runs 2026-11-26 to 2026-12-22), so
  S111 alone is pilot under the frozen completeness gate; the host verdict
  rests on all seven prior full sectors plus S111 partial agreeing. Sky-frame
  PSF difference-image centres: median (-1.20, -7.15) arcsec relative to the
  target, median 1.74 arcsec from TIC 301323090 against 7.70 arcsec from
  TIC 301323082; every sector (10, 11, 37, 64, 99, 100, 101, 111 partial;
  cameras 2, 3, 4) centres 5.9-9.3 arcsec from the target and 0.5-2.6 arcsec
  from the neighbour, with forced-neighbour SSE 2.8-8.2x better than
  forced-target. S111 partial: centre (-3.09, -7.49) arcsec, amp SNR 35.2,
  parity and time splits agree, phase nulls at +0.25/-0.25/+0.5 cycles are
  265/196/301 ppm against 4,598 ppm primary. Out-of-eclipse light centroids
  sit within ~2 arcsec of the target in every sector, so grid orientation and
  WCS sign are not flipped. Independent check: QLP SAP fold at the adopted
  ephemeris (P = 1.526896091 d) gives 38,937-46,315 ppm in the TIC 301323082
  aperture and 257,829-311,467 ppm (26-31%) in the TIC 301323090 aperture in
  all 7 prior sectors; a ~28% eclipse on the neighbour dilutes to ~4% in the
  combined light, matching the flux ratios. The 2P alias question and the
  impossible giant radius (R = 40.5 Rsun vs a_max 8.85 Rsun) belonged to this
  misattribution: the eclipsing host was never the giant. Centre residuals of
  0.5-2.6 arcsec from TIC 301323090 are PSF/grid systematics at 10.5 arcsec
  sampling; an unresolved companion of the neighbour inside ~2 arcsec cannot
  be separated by TESS pixels and is not claimed either way. Root cause: the
  PSF gate passed offsets under 0.5 px as on-target-consistent on magnitude
  alone (this object stacked at 0.31 px) while the offset direction pointed
  at a capable neighbour 0.38 px away; magnitude-only gating inside one pixel
  cannot separate a target from a neighbour inside the gate radius. Pipeline
  fix: PSF verdicts must test centre direction against every capable Gaia
  neighbour within 1 px with forced-centre comparison before any on-target
  label, with TIC 301323082/301323090 as a canary pair. Owed: full S111 rerun
  after sector end 2026-12-22 plus ingest and QLP S111 when published
  (HTTP 404 on 2026-12-14, not-done stated) as a confirmation row; it is not
  a blocker for this correction. Ledgers, scripts and recount attached
  (host_all_sectors_psf.csv, host_qlp_depths.csv, host_psf_ledger.csv,
  host_coverage.csv, reproduce_host_correction.py exit 0). Standing batch:
  TIC 467844642, TIC 118805166 (PSF-flagged), TIC 1815870369.

- 2026-12-19 (Gaia epoch retest, batch stays 3): predicted-phase test in Gaia DR4 G epoch photometry at the published TESS ephemeris, gates frozen before the replacement canary was chosen or downloaded. Replacement canary TIC 327785134 confirmed (n=101, n_in=15 vs 15.9 expected, depth 50.86 mmag, p=5.0e-5 shuffle floor, controls clean). TIC 467844642 confirmed (n=98, n_in=11, 20.00 mmag, p=5.0e-5) and TIC 1815870369 confirmed (n=134, n_in=6, 16.17 mmag, p=1.5e-4), controls clean both. TIC 118805166 has zero Gaia epochs in the primary window, not testable in Gaia; ASAS-SN Sky Patrol V3 predicted-phase test not recovered (-1.30 mmag, p=0.830, n_in=199, canary TIC 260659986 confirmed) but injection power at the published 2.634 mmag depth is only 0.056, below the frozen 0.90 demote bar, so no demotion: ASAS-SN is blind to this signal at this scatter (detection limit about 5.3 mmag at 50% recovery, 8.7 mmag at 90%). Headline: 2/2 testable Gaia-confirmed at predicted phase, 2/3 of the standing batch. Provenance disclosure: this was a pre-registered retest of a diagnostic, not a blind test; the Gaia fold alignment had been seen before the statistic, thresholds, controls and canary were frozen, though the TESS ephemeris is independent of the Gaia data. P-values quantify fixed-phase consistency under a frozen rule, not fresh held-out discovery evidence. Confirmed means only eclipse present in the position-mapped Gaia source epoch photometry at the published ephemeris; unresolved photometry does not settle host identity (TIC 1815870369 1.9 arcsec SB* loophole unchanged). Candidates only, never discoveries. Ledgers attached: gaia_epoch_retest_ledger.csv, asassn_third_ledger.csv.
