---
id: roman-1026-crosstalk-coefficient
name: "Roman program 1026 L2: saturated-star crosstalk ghost coefficients in F146 (single exposure)"
short_description: "Program 1026 single-exposure F146 crosstalk coefficients, intra- and inter-detector, with shifted controls"
claim: 'Crosstalk ghost coefficient measurement in Roman program 1026 single exposure r0102601001001001001_0001 F146 101.19905 s (18 detectors, frozen readout geometry; cross-sectional aggressor/victim measurement feasible, epoch controls NOT feasible and not claimed): intra-detector pooled coefficients per unit recorded saturated excess are ALT-A 9.40e-06 +/- 9.45e-06, ALT-B 4.59e-06 +/- 7.19e-06, SAME 4.13e-06 +/- 6.90e-06 and MIRR 9.88e-06 +/- 9.75e-06 (sigma_cons); inter-detector pooled coefficients are SAMEPOS 4.82e-06 +/- 7.15e-06, XMIRR 6.21e-06 +/- 7.24e-06, YMIRR 6.31e-06 +/- 6.57e-06 and XYMIRR 6.70e-06 +/- 7.58e-06; per-pair tables cover 992 intra output pairs per family and 306 ordered detector pairs per family, with 12 intra and 30 inter pair-families passing the frozen detection rule (4 sigma_cons, 4 sigma_formal, cluster-parity consistency). No pooled family passes the frozen detection rule; pooled values are limits at 2 sigma_cons unless the coefficient itself is quoted with its sigma_cons.'
claim_type: measurement
status: candidate
kind: crosstalk-coefficient-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutouts:
  - src: findings/assets/roman-1026-crosstalk-coefficient/pooled_coefficients.webp
    label: "Pooled intra-detector (ALT-A, ALT-B, SAME, MIRR) and inter-detector (SAMEPOS, XMIRR, YMIRR, XYMIRR) crosstalk coefficients per unit recorded saturated excess, with sigma_cons error bars and shifted-control coefficients as grey crosses. Mirrored families are the null comparisons."
  - src: findings/assets/roman-1026-crosstalk-coefficient/inter_pair_heatmap.webp
    label: "Inter-detector coefficient significance C/sigma_cons for every ordered detector pair (rows aggressor detector, columns victim detector) in each flip family, clipped at +/-4. The diagonal is not measured."
  - src: findings/assets/roman-1026-crosstalk-coefficient/planted_recovery.webp
    label: "Planted ghost recovery: recovered versus planted crosstalk coefficient for the ALT-A intra-detector and SAMEPOS inter-detector planted cells, measured through the identical code path as the real data. Linear axes; the smallest cells sit at the origin."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector readout coordinates; no sky field of view"
  figure: findings/assets/roman-1026-crosstalk-coefficient/pooled_coefficients.webp
  figure_caption: "Pooled crosstalk coefficients in program 1026 F146 single exposure (18 detectors) per unit recorded saturated excess: intra-detector output families and inter-detector flip families, with shifted controls. Per-pair tables are attached. Epoch controls are not feasible for a single exposure and are not claimed."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1026
summary_rows:
- label: "1026 F146 intra pooled ALT-A / ALT-B coefficients (per recorded saturated excess)"
  value: "9.40e-06 / 4.59e-06"
  dim: "sigma_cons 9.45e-06 / 7.19e-06; SAME 4.13e-06, MIRR 9.88e-06"
- label: "1026 F146 inter pooled SAMEPOS / XMIRR / YMIRR / XYMIRR coefficients"
  value: "4.82e-06 / 6.21e-06 / 6.31e-06 / 6.70e-06"
  dim: "sigma_cons 7.15e-06 / 7.24e-06 / 6.57e-06 / 7.58e-06"
- label: "Per-pair detections under the frozen rule"
  value: "12 intra output-pair families, 30 inter detector-pair families"
  dim: "of 3968 intra and 1224 inter pair-families; single exposure, parity-split rule; full tables attached"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1026 (F146 single exposure r0102601001001001001_0001; L2 calibrated detector images roman/data SCI, roman/err, roman/dq); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1026 (L2 _cal.asdf detector images)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "1026 F146 crosstalk pooled ALT-A 9.40e-06 +/- 9.45e-06 per recorded saturated excess"
reproduce:
  command: "See attached code bundle and run_all.sh. Inventory re-lists the public 1026 L2 bucket and confirms the single frozen exposure from its wcs header; planted validation, pass A (intra-detector) and pass B (inter-detector) fetch each _cal.asdf by HTTP range reads (remote ASDF and full-download fallbacks, fallback file deleted after parsing), gate on machine load (wait at >=40, never start at >=48), 1 worker, and rebuild the aggregate npz tables and csv products, which are not attached because the scripts rebuild them from the public products. Single exposure: epoch controls NOT feasible and not claimed; detection uses cluster-parity consistency."
  files:
  - path: findings/code/roman-1026-crosstalk-coefficient/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/roman-1026-crosstalk-coefficient/RULES.md
    label: attached file RULES.md
  - path: findings/code/roman-1026-crosstalk-coefficient/xtlib.py
    label: attached file xtlib.py
  - path: findings/code/roman-1026-crosstalk-coefficient/calio.py
    label: attached file calio.py
  - path: findings/code/roman-1026-crosstalk-coefficient/00_inventory.py
    label: attached file 00_inventory.py
  - path: findings/code/roman-1026-crosstalk-coefficient/07_planted.py
    label: attached file 07_planted.py
  - path: findings/code/roman-1026-crosstalk-coefficient/11_passA_intra.py
    label: attached file 11_passA_intra.py
  - path: findings/code/roman-1026-crosstalk-coefficient/12_passB_inter.py
    label: attached file 12_passB_inter.py
  - path: findings/code/roman-1026-crosstalk-coefficient/13_analyze.py
    label: attached file 13_analyze.py
  - path: findings/code/roman-1026-crosstalk-coefficient/15_figs.py
    label: attached file 15_figs.py
  - path: findings/code/roman-1026-crosstalk-coefficient/16_make_entry.py
    label: attached file 16_make_entry.py
  - path: findings/code/roman-1026-crosstalk-coefficient/tables.txt
    label: attached tables bundle (pooled, per-pair, planted, inventory and aggressor tables)
---

## What was measured

This entry measures electrical crosstalk ghost coefficients in Roman program 1026, single exposure r0102601001001001001_0001 (2026-10-23, F146, 101.19905 s), L2 detector images. It is a detector measurement, not a sky-source claim. It covers program 1026 only and is distinct from the sibling crosstalk coefficient measurements in other programs (1087 Kepler tile, 1020 and 1083 ecliptic, 1043, 1007, LMC, bulge), whose frozen readout geometry it reuses, and from the program 1062 transient vetting, which measured no coefficient. The frozen rules (RULES.md, dated 2026-12-14, written before any victim-position flux was counted) define the sample, geometry, gates, controls, estimator and detection rule. Coefficients are quoted per unit recorded saturated excess throughout: a saturated pixel value is clipped at saturation, so the true aggressor flux exceeds the recorded excess; a coefficient redefined per unit true flux would be smaller in magnitude (C_recorded = C_true x a_true/a_recorded). This limitation is part of every number below.

Scope: the single program 1026 exposure in the exposure index (r0102601001001001001_0001, MJD mid 61336.170, target RA 282.25, Dec +38.333), all 18 detectors, 18 detector-exposures. Cross-sectional aggressor/victim measurement within this exposure is feasible; epoch controls are NOT feasible because there is no second 1026 exposure or epoch, and no epoch-split consistency is claimed anywhere in this entry. Aggressor-side scale from the containing chunks: 115853 interior saturated aggressor pixels with positive recorded excess (of 193802 saturated pixels in total), median recorded saturated excess 2.31e+02 and median ERR 7.68e-02 in data units (median over detectors).

## Geometry, gates and estimator (frozen)

Geometry follows the readout description used for program 1087 and program 1062: the 4088x4088 science image is read through 32 outputs of 128 columns, raw column = science column + 4, output c = (x+4)//128, offset o = (x+4)%128, neighbouring outputs expected to read in opposite directions. Intra-detector victim columns in every other output were tested under four frozen families (ALT-A: offset preserved for even output separation and mirrored for odd; ALT-B: the flipped assignment; SAME: offset preserved in all outputs; MIRR: offset mirrored in all outputs), at the aggressor row. Inter-detector victims were tested on the other 17 detectors of the same exposure at the four flip positions (same, x-mirrored 4087-x, y-mirrored, both-mirrored), because detector mounting flips are unknown per pair. Aggressors are DQ SATURATED pixels (bit 2), finite, with recorded excess over their 128x128 block median positive and at least 20 px from the edge, selected with no victim information. Victims must be in bounds, finite, DQ == 0, and have no saturated pixel within Chebyshev distance 3 in the victim detector; victim flux is SCI minus its 128-block median and sigma is ERR, in the same data units. Row-shift controls (intra: aggressor row shifted by +37, -37, +101, -101 px through the same column mapping) and shifted-aggressor controls (inter: aggressor coords shifted by (+37,+101) and (-101,+37) before the family transform) use identical gates; mirrored families are reported beside each other as internal null comparisons. The estimator is weighted least squares through the origin, v = C a, with no outlier rejection. sigma_cons is the maximum of the formal sigma, the RMS of the matched shifted-control coefficients, and (intra) half the flipped-family coefficient. A coefficient is detected only if it exceeds 4 sigma_cons and 4 sigma_formal and is consistent in sign and size (|C| at least 2 sigma_cons) in both cluster-parity halves; otherwise it is a limit at 2 sigma_cons. Per-pair tables (992 intra output pairs per family; 306 ordered detector pairs per family) are attached in compact form in tables.txt and rebuilt in full by the attached scripts.

## Pooled results

Intra-detector pooled coefficients (sigma_cons as +/-): ALT-A 9.40e-06 +/- 9.45e-06 (formal 5.41e-08; shifted controls 1.039e-05;1.065e-05;8.637e-06;7.821e-06; parity par0 C=7.553e-06+/-7.872e-06(cons); par1 C=1.197e-05+/-1.171e-05(cons); usable pairs 3473902.0 of 3591443.0); ALT-B 4.59e-06 +/- 7.19e-06 (controls 7.662e-06;7.007e-06;8.039e-06;5.870e-06); SAME 4.13e-06 +/- 6.90e-06 (controls 6.934e-06;6.851e-06;7.450e-06;6.307e-06); MIRR 9.88e-06 +/- 9.75e-06 (controls 1.113e-05;1.082e-05;9.228e-06;7.383e-06). No pooled family passes the frozen detection rule; pooled values are limits at 2 sigma_cons unless the coefficient itself is quoted with its sigma_cons.

Inter-detector pooled coefficients over all 306 ordered detector pairs: SAMEPOS 4.82e-06 +/- 7.15e-06 (formal 7.21e-08; shifted controls 7.171e-06;7.120e-06; parity par0 C=4.012e-06+/-6.949e-06(cons); par1 C=5.901e-06+/-7.478e-06(cons); usable pairs 1918249.0 of 1969501.0); XMIRR 6.21e-06 +/- 7.24e-06 (controls 5.954e-06;8.336e-06); YMIRR 6.31e-06 +/- 6.57e-06 (controls 7.080e-06;6.006e-06); XYMIRR 6.70e-06 +/- 7.58e-06 (controls 9.264e-06;5.404e-06). Mirrored (flip) families are the inter-detector null comparisons: a genuine electronic ghost for a given detector pair appears in one flip family, and the other three plus the shifted controls bound it.

Per-pair detected counts under the frozen rule: 12 of 3968 intra output-pair families and 30 of 1224 inter detector-pair families. Detected intra pairs (first 12): out4->3 ALT-A C=7.62e-05; out12->13 ALT-A C=7.53e-05; out14->15 ALT-A C=5.30e-05; out28->1 ALT-A C=2.72e-05; out2->5 ALT-B C=4.53e-05; out18->2 ALT-B C=2.30e-05; out2->5 SAME C=4.53e-05; out4->3 MIRR C=7.62e-05; out12->13 MIRR C=7.53e-05; out14->15 MIRR C=5.30e-05; out18->2 MIRR C=2.30e-05; out28->1 MIRR C=2.72e-05. Detected inter pairs (first 12): Da2->Dv13 SAMEPOS C=-9.45e-06; Da4->Dv5 SAMEPOS C=3.41e-05; Da5->Dv12 SAMEPOS C=5.72e-05; Da5->Dv17 SAMEPOS C=8.17e-05; Da8->Dv4 SAMEPOS C=2.33e-05; Da8->Dv14 SAMEPOS C=1.96e-05; Da11->Dv12 SAMEPOS C=3.34e-05; Da14->Dv8 SAMEPOS C=2.07e-05; Da15->Dv4 SAMEPOS C=8.14e-05; Da15->Dv13 SAMEPOS C=2.27e-05; Da17->Dv8 SAMEPOS C=3.20e-05; Da18->Dv8 SAMEPOS C=2.13e-05. A per-pair detection at the frozen rule is a measurement for that pair, not a sky source; the full per-pair coefficient and sigma_cons tables are the primary product and are attached. The heatmap figure shows C/sigma_cons for every ordered detector pair and family. Per-pair detections by family: ALT-A 4, ALT-B 2, SAME 1, MIRR 5, SAMEPOS 12, XMIRR 5, YMIRR 7, XYMIRR 6. Per-pair coefficient distributions (descriptive, from the attached tables): intra ALT-A (median 3.99e-06, fraction negative 0.35, median sigma_cons 1.33e-05, range -5.08e-05 to 1.06e-03), ALT-B (median 3.89e-06, fraction negative 0.35, median sigma_cons 1.27e-05, range -4.61e-04 to 1.81e-04), SAME (median 3.30e-06, fraction negative 0.37, median sigma_cons 1.31e-05, range -4.61e-04 to 2.31e-04), MIRR (median 4.59e-06, fraction negative 0.33, median sigma_cons 1.31e-05, range -5.08e-05 to 1.06e-03); inter SAMEPOS (median 4.81e-06, fraction negative 0.31, median sigma_cons 9.79e-06, range -1.38e-04 to 1.29e-04), XMIRR (median 4.24e-06, fraction negative 0.28, median sigma_cons 9.91e-06, range -2.07e-05 to 8.14e-05), YMIRR (median 5.00e-06, fraction negative 0.28, median sigma_cons 9.02e-06, range -1.29e-05 to 8.49e-05), XYMIRR (median 4.35e-06, fraction negative 0.26, median sigma_cons 8.72e-06, range -2.13e-05 to 4.34e-04). sigma_cons is built from the shifted controls and the flipped (mirrored) family precisely so the systematics floor, not the formal error, sets the detection bar; sigma_formal alone is never quoted as the uncertainty. Family labels overlap for specific separations (for odd output separation ALT-A and MIRR specify the same victim column), so family detection counts are not independent. Because this is a single exposure, epoch-split consistency is NOT feasible and is not claimed; the frozen safeguard in its place is cluster-parity consistency (both connected-component parity halves same sign and at least 2 sigma_cons each), reported per pair in the tables. The pooled coefficients and their shifted controls are all displaced positive at the few-times-1e-6 level in this single exposure, and the per-pair detections are likewise mostly positive and spread across families rather than concentrated in one readout family; the intra detections reduce to five unique output pairs (the ALT-A/MIRR detections are the same odd-separation pairs under two family labels, and the ALT-B/SAME detection likewise), three of them adjacent outputs. An electronic origin for any individual per-pair value is therefore not separated from an aggressor-correlated background systematic beyond the frozen shifted and mirrored controls in this single exposure, and the per-pair table, not any pooled value, should be used for a single-pair number.

## Planted recovery

Planted ghosts were injected into real wfi01 (intra) and wfi02 (inter victim) frames of the single frozen exposure and measured through the identical measurement functions (240 quiet positions with distinct rows, planted aggressor excess 2000 x median ERR; see planted.csv in tables.txt for every family and control). Qualifying cells: Ctrue 0.00e+00 recovered 1.01e-04 +/- 6.00e-06 (n 7249.0/7440.0); Ctrue 1.00e-04 recovered 2.01e-04 +/- 6.00e-06 (n 7249.0/7440.0); Ctrue 3.00e-04 recovered 4.01e-04 +/- 6.00e-06 (n 7249.0/7440.0); Ctrue 1.00e-03 recovered 1.10e-03 +/- 6.00e-06 (n 7249.0/7440.0); Ctrue 3.00e-03 recovered 3.10e-03 +/- 6.00e-06 (n 7249.0/7440.0); Ctrue 0.00e+00 recovered 1.42e-05 +/- 3.56e-05 (n 240.0/240.0); Ctrue 1.00e-03 recovered 1.01e-03 +/- 3.56e-05 (n 240.0/240.0). Planted-substrate diagnostic: the ALT-A recovered-minus-planted offset is constant at 1.01e-04 across all five intra cells (slope 1.000), and the zero-planted intra cells in every family and every row-shift control lie between 1.70e-05 and 1.64e-03, so the wfi01 planted substrate itself carries a positive victim-flux offset of about 1.01e-04 in coefficient units at the planted amplitude (2000 x median ERR), shared by real, flipped-family and shifted-control positions alike. The frozen pass criterion is met for C at least 3e-4 intra (the 3e-4 cell marginally: offset 1.01e-04 against a tolerance of 1.05e-04) and for the 1e-3 inter cell, whose zero cell is consistent with zero; the intercept is reported here rather than subtracted, and no measured coefficient is corrected for it. The recovery figure plots recovered against planted coefficients. Planted recovery validates the estimator slope and geometry code paths; it is not folded into any measured coefficient.

## Limitations and what was not done

- Coefficients are per unit recorded saturated excess. Saturated core pixels are clipped at saturation, so the recorded excess understates the true aggressor flux; a coefficient redefined per unit true flux would be smaller in magnitude than the per-recorded-excess values quoted here (v = C_recorded x a_recorded = C_true x a_true, with a_true > a_recorded). The recorded-excess definition is stated with every number.
- Saturated aggressors cluster in star cores. Pixel pairs within one core share victim-region systematics; the cluster-parity split requirement, the shifted controls and the flipped/mirrored-family nulls (tables.txt) are the safeguards, and sigma_formal alone is never quoted as the uncertainty.
- Single exposure only: 1 exposure, 18 detector-exposures, one filter (F146) and one exposure time (101.19905 s). Epoch controls are NOT feasible (no second exposure) and are stated as such; no epoch, filter or time dependence is claimed. No pooling with any other program is made.
- Persistence (latent images in later exposures) is a different mechanism and is not measured here; this entry is within-exposure readout crosstalk only. The latent-image test for single-date sky sources does not apply because no sky source is claimed.
- Not checked: unsaturated bright aggressors, other filters or readout modes, any other 1026 exposure (none in the index), and any time dependence.

## Attachments

run_all.sh lists every step in order. xtlib.py is the frozen readout geometry, gates and measurement functions shared by the real-data passes and the planted test. calio.py is the HTTP range reader for the public cal files (copied from the transients2 range reader; full-download fallback in xtlib if a range read fails). 00_inventory.py re-lists the public bucket and confirms the single frozen exposure from its wcs header. 07_planted.py is the injection test. 11_passA_intra.py measures intra-detector families and records aggressor lists. 12_passB_inter.py measures inter-detector families with cluster-parity split. 13_analyze.py builds the pooled and per-pair coefficients, detection classification and tables. 15_figs.py makes the figures. 16_make_entry.py regenerates this entry and tables.txt (this file). tables.txt bundles the pooled summary, aggressor metadata, planted cells, inventory, and the compact per-pair intra and inter coefficient tables; the scripts rebuild the full csv tables.
