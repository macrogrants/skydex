---
id: kepler-transit-shape-null-limits
name: "Kepler transit shapes: 21 departures from a sphere in 197 deep transit hosts, all with a natural default (null with limits)"
batch_count: null
short_description: "Null with limits: 21 Kepler hosts depart from a sphere, all explained; the vetting is unvalidated; limits weak"
claim: "A search of 197 high-SNR Kepler transit hosts (TCE SNR 504 to 5,542, depth ≤ 3%; 128 of the 200 selected are in the Kepler Eclipsing Binary Catalog and 141 are archive false positives) for transit profiles that a limb-darkened sphere cannot produce (triangular, box-shaped, ingress/egress-excess or -asymmetric residuals, the observable of Arnold 2005 occulters) finds 21 stars above the frozen z = 5.0, none separable from a natural cause (a null with limits). All 21 have a natural default: 19 carry the archive's stellar-eclipse flag (one of them, KOI-13, is a planet disposition and a Teff 9,100 K gravity-darkened star), one (KOI-6046.01) has a 6,276 ppm secondary eclipse, and one (KOI-3.01) is a planet disposition with a poor sphere fit that was not examined further. An earlier version of this finding listed two stars as unexplained (KIC 8574270, KIC 11820830); that was wrong: both are catalogued eclipsing binaries, and the secondary-eclipse test had looked only at phase 0.5. The vetting is not validated on planted signals and explains away strong planted triangles (3 of 6 at planted SNR 1,500, 6 of 6 at 3,000), so no limit is built on it. From z ≥ 5 recovery alone and a 95% efficiency floor, at most 33% of the 136 analysed targets with TCE SNR 504 to 1,500 host a triangle or box of shape fraction 1 (50% for a triangle of fraction 0.5; no limit below that), a weak limit that does not cover the 61 analysed targets above SNR 1,500. Two frozen controls missed their bars (injection 65% against 90% at the original design SNR 150; positive control 1 of 3 against 0.6) and were repaired afterwards, and the positive-control detection of KOI-13 did not reproduce in an independent implementation."
claim_type: "null result with limits"
kind: transit-shape-technosignature-null-result
moving: false
discoverer: "Sam Shapley (@samshapley)"
discovered_date: "2026-12-14"
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  figure: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
  - "KIC 8574270 (KOI-7063.01)"
  - "KIC 11820830 (KOI-1728.01)"
  - "KIC 9941662 (Kepler-13, KOI-13)"
  - "KIC 12557548 (Kepler-1520)"
  - "KIC 8462852 (Boyajian's star)"
  - "KIC 3735634 (KOI-3615.01)"
summary_rows:
  - label: sample
    value: "197 of 200 hosts analysed"
    dim: "top 200 KOIs by TCE SNR (504–5,542), depth ≤ 3%, duration ≥ 2 h, period 1–400 d, Kp ≤ 15.5; 128 of 200 in the Kepler Eclipsing Binary Catalog; current archive dispositions 141 false positive / 53 planet / 6 candidate (the selection-time copy said 134/53/13); 3 not analysed"
  - label: departures from a sphere (z ≥ 5.0)
    value: "21 of 197"
    dim: "null: 0/300 planted spheres above 5.0 (the author's own control; an independent blinded holdout gave 0/8, which bounds the rate only below about 31%); median z 1.57 against a null median 1.25; z differs 0–26% between implementations for 4 of 6 refit stars, about 4 times for KOI-13 and about 60 times for KIC 8462852"
  - label: vetting
    value: "21 explained, 0 unexplained"
    dim: "19 carry the archive stellar-eclipse flag; KOI-6046.01 has a 6,276 ppm secondary; KOI-3.01 is a planet disposition. The original vetting (2 left open) was wrong; the vetting explains away planted triangles at high SNR and is not used for limits"
  - label: injection control
    value: "FROZEN BAR FAILED at SNR 150 (65% < 90%)"
    dim: "design SNR raised to 500 after seeing the miss: 40/40 recovered at f = 1, 0/40 at f = 0"
  - label: positive control
    value: "FROZEN BAR FAILED, 1/3 (0.33 < 0.6)"
    dim: "after a code repair our code reads 2/3, but the KOI-13 detection (z 9.4) did not reproduce in an independent implementation (z 2.4); Kepler-1520 b missed; KIC 8462852 D792 detected (z value not calibrated)"
  - label: power (planted SNR 500)
    value: "triangle f = 1: 100%; f = 0.5: 60%; f = 0.25: 0%"
    dim: "box f = 1: 80%, f = 0.5: 27%; 15 draws per cell; planted SNR is raw-MAD based and does not map one-to-one onto TCE SNR"
  - label: limits (95%, z ≥ 5 only, 136 targets with TCE SNR ≤ 1,500)
    value: "f ≥ 1 triangle or box: ≤ 33%; triangle f ≥ 0.5: ≤ 50%"
    dim: "16 stars at z ≥ 5 allowed for; 95% Wilson efficiency floor; box f ≥ 0.5 and everything at f < 0.5: no limit; the 61 analysed targets above SNR 1,500 are not covered"
viewer_data:
  plot:
    mode: scatter
    x_label: "shape fraction f (0 sphere, 1 pure triangle or box of the same depth and duration)"
    x_log: false
    y_label: "recovered fraction at z ≥ 5.0 (%), planted SNR 500"
    series: [{"label": "triangle occulter", "points": [[0.25, 0], [0.5, 60], [1.0, 100]]}, {"label": "box occulter", "points": [[0.25, 20], [0.5, 27], [1.0, 80]]}]
reproduce:
  command: sh findings/code/kepler-transit-shape-null-limits/run.sh
  files:
    - path: findings/code/kepler-transit-shape-null-limits/README.md
      label: Layout, data sources, which stages used the private runner
    - path: findings/code/kepler-transit-shape-null-limits/PREREG.md
      label: Pre-registration and thresholds (frozen before any target light curve was fetched), with amendments
    - path: findings/code/kepler-transit-shape-null-limits/AMENDMENTS.md
      label: All changes after the freeze (depth cap; design SNR after the injection miss; code repair after the positive-control miss)
    - path: findings/code/kepler-transit-shape-null-limits/lane.toml
      label: Lane settings (control sizes, power axes, limits)
    - path: findings/code/kepler-transit-shape-null-limits/lane/transit.py
      label: Light-curve streaming, batman sphere fit, per-event baselines, timing shifts, templates and scores
    - path: findings/code/kepler-transit-shape-null-limits/lane/pipeline.py
      label: Per-star pseudo-transit null, statistic, planted-event controls, shard processing
    - path: findings/code/kepler-transit-shape-null-limits/lane/posctl.py
      label: Positive-control stars
    - path: findings/code/kepler-transit-shape-null-limits/scripts/select_targets.py
      label: Sample selection from the KOI, TCE and stellar tables
    - path: findings/code/kepler-transit-shape-null-limits/scripts/vet_candidates.py
      label: Original checklist vetting of the 21 stars (superseded by the revised vetting; kept as a record)
    - path: findings/code/kepler-transit-shape-null-limits/scripts/revise_vetting.py
      label: Revised vetting after the review - all-phase secondary scan, V-shape, splits, DV centroid offsets, Kepler EB Catalog and archive flags
    - path: findings/code/kepler-transit-shape-null-limits/scripts/injection_vetting_survival.py
      label: Do planted triangles survive the vetting rules (planted SNR 500, 1,500, 3,000)
    - path: findings/code/kepler-transit-shape-null-limits/scripts/summarise_survival.py
      label: Summary of the survival test
    - path: findings/code/kepler-transit-shape-null-limits/scripts/koi13_robustness.py
      label: KOI-13 positive-control z against baseline window and pseudo-null seed
    - path: findings/code/kepler-transit-shape-null-limits/scripts/koi13_ttv_check.py
      label: KOI-13 score with and without per-event timing shifts
    - path: findings/code/kepler-transit-shape-null-limits/scripts/limit_map_v2.py
      label: Limits with a 95% Wilson efficiency floor, z ≥ 5 only, restricted to the planted SNR range
    - path: findings/code/kepler-transit-shape-null-limits/scripts/controls_driver.py
      label: Stand-alone null and injection controls with the lane's seed rules
    - path: findings/code/kepler-transit-shape-null-limits/data/targets.csv
      label: The 200 targets with ephemerides (the disposition column is the selection-time copy and is stale)
    - path: findings/code/kepler-transit-shape-null-limits/inputs/README.md
      label: What each input file is and how it was fetched
    - path: findings/code/kepler-transit-shape-null-limits/inputs/cache_kepids.txt
      label: Kepler IDs of the 273 stars whose Q5–Q8 light curves provide the noise for the controls
    - path: findings/code/kepler-transit-shape-null-limits/inputs/koi_cumulative.csv
      label: Archive dispositions, false-positive flags and DV centroid offsets of the 200 target KOIs
    - path: findings/code/kepler-transit-shape-null-limits/inputs/keb_targets.json
      label: Kepler Eclipsing Binary Catalog rows (period, morphology) for the target KIC ids
    - path: findings/code/kepler-transit-shape-null-limits/results/all_stars.json
      label: "Result: the statistic and fit of every analysed star"
    - path: findings/code/kepler-transit-shape-null-limits/results/null.json
      label: "Result: null control (300 draws)"
    - path: findings/code/kepler-transit-shape-null-limits/results/injection.json
      label: "Result: injection recovery at design SNR 500"
    - path: findings/code/kepler-transit-shape-null-limits/results/injection_frozen_bar.json
      label: "Result: injection recovery at the FROZEN design SNR 150 (failed)"
    - path: findings/code/kepler-transit-shape-null-limits/results/positive_frozen_bar.json
      label: "Result: positive control on the FROZEN code (failed)"
    - path: findings/code/kepler-transit-shape-null-limits/results/positive.json
      label: "Result: positive control after the code repair"
    - path: findings/code/kepler-transit-shape-null-limits/results/koi13_robustness.json
      label: "Result: KOI-13 z over baseline windows and seeds"
    - path: findings/code/kepler-transit-shape-null-limits/results/koi13_ttv_check.json
      label: "Result: KOI-13 with and without timing shifts"
    - path: findings/code/kepler-transit-shape-null-limits/results/power_map.json
      label: "Result: power map over f, SNR and kind"
    - path: findings/code/kepler-transit-shape-null-limits/results/injection_vetting_survival.json
      label: "Result: vetting survival of planted triangles"
    - path: findings/code/kepler-transit-shape-null-limits/results/injection_vetting_survival_summary.json
      label: "Result: survival summary"
    - path: findings/code/kepler-transit-shape-null-limits/results/shape_limit_map_v2.md
      label: "Result: limits (95% floor, z ≥ 5 only, SNR ≤ 1,500)"
    - path: findings/code/kepler-transit-shape-null-limits/results/shape_limit_map_v2.json
      label: "Result: limits, machine-readable"
    - path: findings/code/kepler-transit-shape-null-limits/results/revised_vetting.json
      label: "Result: revised vetting evidence and verdict for the 21 stars"
    - path: findings/code/kepler-transit-shape-null-limits/results/dispositions_current.json
      label: "Result: current archive dispositions against the selection-time copy"
    - path: findings/code/kepler-transit-shape-null-limits/results/vetting.json
      label: "Result: original vetting (superseded)"
  data_inputs: "Kepler long-cadence PDCSAP light curves (kplr<KIC>-<stamp>_llc.fits, quality flag 0, Q1–Q17) streamed from the MAST open-data bucket https://stpubdata.s3.amazonaws.com/kepler/public/lightcurves/<KIC//100000:04d>/<KIC:09d>/ (stamps in lane/transit.py); NASA Exoplanet Archive TAP: cumulative KOI table (kepid, kepoi_name, koi_disposition, koi_period, koi_time0bk, koi_duration, koi_depth, koi_fpflag_nt/ss/co/ec, koi_dicco_msky and koi_dikco_msky with errors), TCE table q1_q17_dr25_tce (tce_period, tce_model_snr) and the Kepler stellar table keplerstellar (teff, kepmag); Kepler Eclipsing Binary Catalog (Kirk et al. 2016) via VizieR J/AJ/151/68 (KIC, Per, Morph); SIMBAD, VizieR I/355/gaiadr3 and the NASA Exoplanet Archive for the known-object check"
credit:
  observed_by: "NASA Kepler mission"
  measured_by: "Kepler Science Operations Center (PDCSAP light curves, KOI and TCE tables, DR25 Robovetter products); Kepler Eclipsing Binary Catalog team (Kirk et al. 2016)"
  found_by: "Sam Shapley (@samshapley), with Claude agents"
data:
  survey: "Kepler"
  release: "Kepler Data Release 25 light curves and the cumulative KOI table as served in December 2026"
  usage_rules: "NASA Kepler data, publicly released; acknowledge the Kepler mission and the NASA Exoplanet Archive"
known_check:
  date: "2026-12-14"
  sources:
    - "SIMBAD, Gaia DR3 (VizieR I/355/gaiadr3) and the NASA Exoplanet Archive, queried at 5 arcsec for each of the 21 stars, each proven on a known planet host (HD 189733) before use"
    - "Kepler Eclipsing Binary Catalog (Kirk et al. 2016, AJ 151, 68; VizieR J/AJ/151/68) and the DR25 Robovetter flags (Thompson et al. 2018, ApJS 235, 38) in the NASA Exoplanet Archive KOI table"
    - "Wheeler & Kipping 2019 (MNRAS 485, 5498; arXiv:1903.09213), The Weird Detector, a search of 161,786 Kepler sources for periodic signals of arbitrary shape"
    - "Wright et al. 2016 (ApJ 816, 17; arXiv:1510.04606), signatures and information content of transiting large structures; Arnold 2005 (ApJ 624, L53), the observable of non-circular occulters"
    - "Szabó et al. 2011 (ApJ 736, L4) and Barnes et al. 2011 (ApJ 726, 71) for KOI-13 gravity darkening; Rappaport et al. 2012 (ApJ 752, 1) for Kepler-1520 b; Boyajian et al. 2016 (MNRAS 457, 3988)"
  result: "All 21 are known KOIs (19 with a false-positive disposition, 2 with a planet disposition, none a candidate in the current archive table). 10 of the 21 match a Kepler Eclipsing Binary Catalog entry at the KOI period (or half or twice it), and 19 carry the archive's stellar-eclipse flag. This search is narrower than Wheeler & Kipping 2019 (template residuals about a sphere fit, 197 stars, no shape-agnostic detection) and does not claim to be new; Wright et al. 2016 list the signatures this search tests for."
reported_to: "not yet"
---

## Evidence

calibration_source: code/results/null.json

This is a null with limits, not a detection. Every star with a profile that a sphere does not fit is treated as an eclipsing binary, a blend, a spotted or gravity-darkened star or a multiple system until a test says otherwise. Revised after an independent review (see Corrections): the original version of this finding listed two stars as unexplained and described limits that the data did not support.

- **Model and statistic.** A limb-darkened sphere (batman, quadratic law, free radius ratio, a/R*, impact parameter, Kipping q1/q2 and a timing offset) is fitted to the folded light curve with a per-event quadratic baseline over ±2 transit durations and per-event timing shifts when they improve χ² by more than 9. The residuals, binned in 48 bins over |dt| < 1.2 T14, are projected onto four templates built on the fit (triangle, box, ingress/egress excess, ingress/egress asymmetry). z is the largest |score| divided by its scale on the same star, measured from 20 pseudo-transits of the fitted sphere planted at random phases into that star's own flux (real red noise). With only 20 pseudo-transits the scale is itself uncertain (about 20% at 1σ for a Gaussian null; larger for the heavy-tailed ones), so a z of 5 is not a sharp edge.
- **Null.** 300 spheres with random limb darkening planted in real Q5–Q8 noise of 273 cached stars (random star, period 4–25 d, duration 2.5–6 h, depth for SNR 500) and analysed like the real stars: 0 of 300 above z = 5.0 (limit 2%; the null maximum is 4.84, median 1.25). The null at the original design SNR (150) also gave 0/300 (maximum 4.93).
- **Injection: the frozen bar FAILED.** The pre-registered design SNR was 150 and the bar was 90% recovery of a pure triangle (shape fraction f = 1): the result was 65% (`results/injection_frozen_bar.json`). Amendment 2 raised the design SNR to 500 because, after the sample was cut to depth ≤ 3%, the real sample has TCE SNR 504 to 5,542, so 150 describes no target; at 500 the recovery is 100% (40 of 40) at f = 1 and 0 of 40 at f = 0. This is a **repair made after seeing the miss, not a planned change**; the null was rerun at the raised SNR with every other threshold unchanged.
- **Positive control: the frozen bar FAILED, and the repaired control does not reach the bar either.** Three odd-shape Kepler stars were pre-registered before any statistic was computed (KOI-13, gravity-darkened and asymmetric; Kepler-1520 b, a disintegrating planet; KIC 8462852, the single dip D792, analysed without an ephemeris repeat) with a bar of at least 0.6 detected at z ≥ 5.0. The frozen run detected 1 of 3 (0.33): KOI-13 z = 9.4; Kepler-1520 b z = 4.3, below threshold, a miss that stands; KIC 8462852 produced no statistic because of a defect in the single-event mode (the pseudo-transit null placed events at phases of a 2,000 d period outside the data, and the starting a/R* lay outside the fit bounds). The defect was repaired after the failure (amendment 3, a code repair, no threshold changed), and the repaired control reads 2 of 3 (0.67) in our code. Two caveats come from the independent review and our follow-up (`results/koi13_robustness.json`, `results/koi13_ttv_check.json`):
  - **KOI-13 (z = 9.4) did not reproduce in an independent implementation** (own sphere model and detrending, same templates as described: z = 2.4, event-jackknife 1.8). In our code the detection is stable against its settings: z = 7.3 to 15.3 over baseline half-windows of 2, 3 and 4 durations and three pseudo-null seeds, and 9.4 with or without per-event timing shifts. The score that makes it (the ingress/egress asymmetry template, score −9.0 against a null scale of 0.96) comes from a transit that is asymmetric in the data (gravity darkening on a misaligned rapid rotator is expected). We could not establish why the independent code scores it lower, so the detection is **not implementation-independent and is not relied on**; the claim that the pipeline detects real odd shapes rests on KIC 8462852 alone.
  - **KIC 8462852 D792 is detected (z far above 5 in both implementations), but the z values differ (about 1,000 here, 16.4 independently).** The sphere fit sits on its a/R* bound (χ²red 71) and the null scale from 20 pseudo-events of a fitted sphere is tiny (0.07 for the asymmetry template), so the value is not a calibrated significance. The same applies to any star whose sphere fit is poor.
- **Other amendments after the freeze.** Amendment 1 (made before any target light curve was fetched): a depth cap of 3% on the sample, because the top 200 by TCE SNR were 196 false positives (stellar eclipsing binaries, depths up to 45%). The null and injection were rerun on repaired code with identical statistics (the stage results are marked stale by any code change).
- **Changes made after the run, from the review.** (1) The original vetting looked for a secondary eclipse at phase 0.5 only and called the DV centroid check untestable; the revised vetting scans all phases (flattened by a running median with the primary events masked, boxcar of one primary duration), reads the DV centroid offsets from the archive KOI table, applies the V-shape and half-split vetoes of the pre-registration and adds the Kepler Eclipsing Binary Catalog and the archive stellar-eclipse flag. (2) The all-phase scan counts as a detection only above 10σ; that threshold was set **after** seeing that the scan reaches 8.6σ on planted triangles with no secondary (red noise), and the pre-registered 3σ was too low for a scan that maximises over phase. (3) The limits were recomputed (below).
- **Scope of the control noise.** The controls plant shapes in the Q5–Q8 noise of 273 stars (the nearest cached set), not in the target stars' light curves. The planted SNR is computed from the MAD of the raw flux and the cadence count, and does not map one-to-one onto the TCE model SNR: the independent review measured whitened SNRs of the planted events from 0.9 to 62 times the nominal value (median 1.8). The real per-star null scale also grows by about 4 from SNR below 1,000 to above 2,500 (median triangle scale 0.85 to 3.6 in `results/all_stars.json`), so power measured at planted SNR 500 and 1,500 does not carry to the targets above 1,500.

## Measured

**Sample.** 197 of the 200 targets were analysed (3 produced no fit or no data: KIC 6606653, 4281068, 7967100). The 200 are the top by TCE SNR with depth ≤ 3%, so they are bright, deep and dominated by eclipsing binaries: 128 of the 200 match a Kepler Eclipsing Binary Catalog entry at the KOI period (or half or twice it; 130 are in the catalogue at any period). The dispositions in the file `data/targets.csv` are a copy taken at selection time and are stale: the current archive gives 141 false positive, 53 planet disposition and 6 candidate for the 200 (138/53/6 for the 197 analysed); 13 stars differ (`results/dispositions_current.json`). An independent rebuild of the sample from the archive tables with the stated cuts agreed on 199 of 200 targets; one star differs (KIC 8655458 here; KIC 9970396 there) for a reason not established, which does not touch any result below.

**Search result.** The median z is 1.57 (90th percentile 5.04) against a null median of 1.25 (90th percentile 2.5). 21 stars have z ≥ 5.0:

| KIC | KOI | archive disposition | z | template | Teff (K) | natural default (evidence) |
|---|---|---|---|---|---|---|
| 3735634 | K03615.01 | false positive | 41.2 | triangle | 5699 | archive stellar-eclipse flag; centroid offset 80σ; V-shaped fit |
| 5897826 | K00126.01 | false positive | 38.7 | triangle | 5855 | Kepler EB Catalog; archive stellar-eclipse flag |
| 5003117 | K00405.01 | false positive | 17.8 | ie asym | 5600 | Kepler EB Catalog; archive stellar-eclipse flag; secondary 512 ppm at phase 0.44 |
| 11820830 | K01728.01 | false positive | 14.1 | ie excess | 7238 | Kepler EB Catalog; archive stellar-eclipse flag; Teff > 7,000 K |
| 9418994 | K07172.01 | false positive | 14.0 | triangle | 5260 | Kepler EB Catalog; archive stellar-eclipse flag; secondary 1664 ppm at phase 0.59; centroid offset 8σ; V-shaped fit |
| 12105785 | K07512.01 | false positive | 12.3 | triangle | 5524 | Kepler EB Catalog; archive stellar-eclipse flag; secondary 623 ppm at phase 0.45; centroid offset 9σ |
| 4769799 | K05086.01 | false positive | 11.8 | ie asym | 5001 | Kepler EB Catalog; archive stellar-eclipse flag; secondary 228 ppm at phase 0.04; centroid offset 5σ; V-shaped fit |
| 10275880 | K03734.01 | false positive | 11.4 | ie asym | 6327 | archive stellar-eclipse flag; secondary 1537 ppm at phase 0.50; V-shaped fit |
| 7700590 | K03750.01 | false positive | 10.8 | ie asym | 5884 | archive stellar-eclipse flag; secondary 3236 ppm at phase 0.50; V-shaped fit |
| 10268809 | K07302.01 | false positive | 10.1 | ie asym | 6065 | Kepler EB Catalog; archive stellar-eclipse flag; secondary 11545 ppm at phase 0.66 |
| 9941662 | K00013.01 | planet disposition | 9.4 | ie asym | 9107 | archive stellar-eclipse flag; secondary 88 ppm at phase 0.50; centroid offset 5σ; Teff > 7,000 K; planet disposition |
| 3335816 | K06323.01 | false positive | 9.1 | ie asym | 6338 | Kepler EB Catalog; archive stellar-eclipse flag; secondary 57 ppm at phase 0.91; V-shaped fit |
| 3335813 | K03632.01 | false positive | 8.6 | ie asym | 6141 | archive stellar-eclipse flag; V-shaped fit |
| 8574270 | K07063.01 | false positive | 8.6 | triangle | 5232 | Kepler EB Catalog; archive stellar-eclipse flag; secondary 5532 ppm at phase 0.65; V-shaped fit |
| 8121067 | K06050.01 | false positive | 8.5 | ie excess | 5714 | archive stellar-eclipse flag; secondary 1504 ppm at phase 0.50; centroid offset 59σ; V-shaped fit |
| 10748390 | K00003.01 | planet disposition | 7.7 | box | 4778 | secondary 27 ppm at phase 0.89; centroid offset 4σ; planet disposition |
| 5963222 | K01035.01 | false positive | 6.3 | box | 6631 | archive stellar-eclipse flag; secondary 730 ppm at phase 0.51; centroid offset 39σ |
| 5021737 | K00026.01 | false positive | 5.7 | triangle | 6501 | archive stellar-eclipse flag; secondary 3542 ppm at phase 0.54; centroid offset 66σ; V-shaped fit |
| 8218274 | K01064.01 | false positive | 5.2 | box | 6424 | Kepler EB Catalog; archive stellar-eclipse flag; secondary 4300 ppm at phase 0.51; V-shaped fit |
| 8095110 | K03619.01 | false positive | 5.1 | ie asym | 5546 | archive stellar-eclipse flag; secondary 77 ppm at phase 0.74; centroid offset 78σ; V-shaped fit |
| 7877820 | K06046.01 | false positive | 5.0 | triangle | 6558 | secondary 6276 ppm at phase 0.62; centroid offset 70σ; V-shaped fit |

**Revised vetting.** For each of the 21 (`results/revised_vetting.json`): secondary-eclipse scan over all phases (17 above 10σ; the others carry the archive flag), V-shaped sphere fit (b > 1 − rp; 13), time split (the template score keeps its sign and reaches 0.3 of the full score in the early and late halves and in odd and even events; 11 pass, so 10 fail the pre-registered split), DV centroid offsets from the archive KOI table (11 show more than 3σ of one of the two offset measures; 3 have no error estimate; KIC 8574270: 0.06 ± 0.07″ and 0.16 ± 0.07″; KIC 11820830: 0.11 ± 0.07″ and 0.09 ± 0.07″, consistent with no offset, blends within about 0.2″ not excluded), and the archive flags. All 21 have a natural default, 0 are left unexplained, and the checklist scores them 0 on Rio Scale 2.0 (the minimum an automated record reaches). The two stars that the original vetting left open:

- KIC 8574270 (KOI-7063.01, archive false positive with the stellar-eclipse flag; in the Kepler Eclipsing Binary Catalog, P = 15.12 d, morphology 0.06; SIMBAD EB*): a secondary eclipse of 5,500 ppm at phase 0.65 (scan 400σ; the DR25 pipeline lists it as a second TCE at the same period), a V-shaped, grazing sphere fit (b 1.03, rp/R* 0.36). The earlier "no secondary eclipse" came from testing phase 0.5 only.
- KIC 11820830 (KOI-1728.01, archive **false positive** with the stellar-eclipse flag, not a candidate as the original draft said; in the Kepler Eclipsing Binary Catalog, P = 12.73 d, morphology 0.08; SIMBAD EB*, F5IV; Teff 7,238 K): no secondary above the scan's 10σ (3.0σ at phase 0.93), so its explanation rests on the catalogue and the archive flag, not on a detected secondary.

Two entries are weaker than the rest: KOI-3.01 (KIC 10748390) is a planet disposition with no stellar-eclipse flag and no catalogued eclipsing binary, explained by the checklist through a 27 ppm "secondary" at 22σ and a 4σ centroid value, neither of which we rely on (the archive marks the centroids of KOI-3 and KOI-13 as saturated, so their offsets are not meaningful); its natural default is probably spot crossings (Sanchis-Ojeda & Winn 2011, ApJ 743, 61), which we did not model; and KOI-6046.01 (KIC 7877820) sits at z = 5.0, on the threshold, and an independent implementation scores it 3.7. The two without the archive's stellar-eclipse flag are these two (the other 19 have it).

**Reconciliation with the independent implementation** (own sphere model, own detrending, own pseudo-transits, same templates as described): for the stars refit, z agrees in sign and rough size but not exactly (KIC 11820830: 14.1 here, 11.3 there; KIC 3735634: 41.2 and 45.8; KIC 8574270: 8.6 and 8.6; KOI-6046.01: 5.0 and 3.7); the per-event scatter of KIC 11820830 differs (χ² reduced 1.4 here, 7.3 there), and the sphere χ² reduced of KIC 11820830 differs (1.5 and 3.0). For the six stars refit the differences are 0% (KIC 8574270), +11% (KIC 3735634), −20% (KIC 11820830), −26% (KOI-6046.01), a factor of 4 for KOI-13 (9.4 here, 2.4 there) and about 60 for KIC 8462852 D792 (about 1,000 here, 16.4 there). The independent code was also rerun with this code's baseline (quadratic over ±2 durations) and gave 8.4, 3.2 and 2.5 for KIC 11820830, KOI-6046.01 and KOI-13, which is further from the values here, not nearer, so the baseline is **not** the explanation; the cause of the differences is not established (the model, the 20-draw null scale and the template normalisation are untested candidates). z is not implementation-independent: it agrees to about 25% on ordinary stars and not at all on the two stars with strong asymmetry or a single event, and a star at z = 5.0 can flip across the threshold. The per-star false-alarm rate is likewise only the author's 0/300 (below 0.33% if that control is transferable); the independent blinded holdout of 8 planted spheres in fresh noise (0 above z = 5, maximum 2.1) bounds it only below about 31%, and the same holdout recovered 6 of 8 half-strength triangles (2 of 4 at planted SNR 500, 4 of 4 at 1,500), consistent with the power map.

**Vetting survival of planted triangles.** The rules that could explain a star away (per-event template scatter above χ² reduced 4, secondary at phase 0.5 above 3σ, odd-even depth above 3σ, all-phase scan above 10σ) were applied to pure triangles (f = 1) planted in cache noise (8 per planted SNR; `results/injection_vetting_survival.json`). Planted SNR 500: 8 of 8 reach z ≥ 5 and 8 of 8 survive with the all-phase scan threshold at 10σ (which was set after the fact; at 5σ only 5 of 8 survive, see `results/injection_vetting_survival_summary.json`); SNR 1,500: 6 of 8 reach z ≥ 5, 3 survive (the per-event scatter rule removes the other 3); SNR 3,000: 6 of 8 reach z ≥ 5, none survives (the scatter rule removes all 6). The rule fires because each long-cadence event samples the profile at a different sub-cadence phase, so strong shape residuals scatter between events, which is not spot behaviour. **The current vetting would explain away a real strict-periodic triangle occulter at high SNR**, so a star classed as explained here is not shown to be natural by that rule, and the limits below do not subtract stars on the strength of the vetting. The small sample (8 per SNR) makes the survival fractions rough.

**Limits** (`results/shape_limit_map_v2.md`, `scripts/limit_map_v2.py`), at 95% confidence, z ≥ 5 recovery only (stars are not subtracted by the vetting): the 21 stars above z = 5 cannot be excluded as hosts, of which 16 lie in the scope below, so the Poisson 95% upper bound is 24.3 hosts among the 136 analysed targets with TCE SNR 504 to 1,500; the efficiency floor is the lower bound of a 95% Wilson interval, taken as the worst of the power-map cells at planted SNR 500 and 1,500 over every f′ ≥ f. Triangle: f ≥ 1 floor 0.55, at most 33% of the 136 targets; f ≥ 0.5 floor 0.36, at most 50%; f ≥ 0.25 no limit (floor 0). Box: f ≥ 1 floor 0.55, at most 33%; f ≥ 0.5 floor 0.11, f ≥ 0.25 floor 0.07: no limit. The original version of this finding stated 4.6% and 6.7%; those used a 68% efficiency floor (a z = 1 Wilson bound, the default of the runner's limit helper, which also affects `results/limits.md`, now left out of the submission) and allowed for only 2 stars. The 61 analysed targets above TCE SNR 1,500 have no limit here (power was not measured there).

## Inferred

- Shape fraction f mixes a sphere and a pure occulter of the same depth and T14: (1 − f) × sphere + f × (triangle or box). It is a statement about what the pipeline can separate, not about the physical size of any object.
- Power (`results/power_map.json`, 15 planted events per cell): at planted SNR 500 a triangle is recovered 0%, 60%, 100% at f = 0.25, 0.5, 1 and a box 20%, 27%, 80%; at SNR 1,500 a triangle 20%, 93%, 80% and a box 60%, 87%, 87%; at SNR 150 triangle f = 1 67% and box f = 1 20%. The cells are small and not monotone in f because of the 15 draws per cell. In 29.4-minute data the ingress of a small sphere is shorter than one cadence, so a box is only weakly separable from a sphere except at high SNR and large f; this was stated in the pre-registration before any target light curve was fetched, from planted tests in the cache noise.
- A star with z ≥ 5 is a star that a sphere does not fit; it is not evidence of any particular shape. 19 of the 21 are false-positive KOIs, where non-spherical profiles are expected, and all 21 have a documented natural default; this says nothing about whether a rare real occulter would be among them, because the vetting cannot tell it apart at high SNR (above).
- Because the sample is bright, deep and mostly eclipsing binaries (128 of 200 catalogued), it is the wrong place to look for a rare shaped occulter around an otherwise quiet planet host; the null is for this sample only.

## Confidence

High that most departures in this sample are eclipsing, blended or multiple systems (computed: the null puts none of 300 spheres above the threshold, so at most about 0.7 of 200 stars are chance; 19 of the 21 carry the archive stellar-eclipse flag). Moderate to low for the limits: they rest on 15 draws per power-map cell, on planted SNR that does not map onto TCE SNR better than a factor of 2 to 4, on planting in the cache stars' noise rather than the targets', and they are weak (33% at best). Low confidence, a judgment, that the pipeline would detect a real odd shape: the frozen injection and positive controls failed and were repaired afterwards, and the one real-star detection that is not implementation-dependent is KIC 8462852. Nothing here supports a non-natural explanation of any star.

## Left out

- Kepler false positives and candidates are in the sample on purpose (selected by SNR, not by disposition); the limits hold for this bright, deep, mostly eclipsing-binary sample only, and only for the 136 analysed targets within the planted SNR range.
- 3 targets were not analysed. Single-event shapes (one dip, no repeat) are searched only in the positive control. Rings, exomoons, dust tails, ellipsoidal variation and spot-crossing models beyond per-event scatter are not modelled (untestable).
- Pre-registered vetoes **not run**: the running-median detrending variant (the ±4-duration cubic variant was run in the original vetting; the all-phase scan uses a running median only to flatten) and the rotation-period check (autocorrelation of the out-of-transit flux against the transit period). The V-shape and time-split vetoes were run in the revision but are recorded as evidence, not as inputs to the checklist's verdict.
- The planted triangle survival test has 8 draws per SNR, no null or f = 0.5 cells and no boxes.
- The original vetting (`results/vetting.json`) and the old limit tables are superseded and kept only as a record; the runner's `limits.md` is not included (it took the worst cell over every SNR and kind including SNR 150 and a 68% floor).
- The 273 cache stars used for control noise are listed in `inputs/cache_kepids.txt` (their Q5–Q8 PDCSAP light curves are the same MAST files, used as planted-event backgrounds).

## Open questions

- Why the independent implementation scores KOI-13's asymmetry at 2.4 and this code at 9.4 is not established; the timing shifts and the baseline are not the cause here. A shared test set (a planted asymmetric transit of known size) would settle which code recovers the injected asymmetry.
- A vetting that does not explain away strict-periodic triangles (per-event scatter measured on the folded model, not on events binned at different sub-cadence phases) would allow a limit that subtracts the explained stars.
- The control noise is not the target noise: planting in the target stars' own out-of-transit data for the whole control would remove that assumption and extend the power map to SNR above 1,500.
- Centroid time series (Kepler DV reports) for KIC 8574270 and KIC 11820830 would settle whether any blend remains; the archive offsets are consistent with none at the 0.2″ level.

## Reproduce

Code in `findings/code/kepler-transit-shape-null-limits/` (`README.md` there lists paths). Stages (null, injection, power map, positive control, limits) were run with a private lane runner that is not part of this submission; `scripts/controls_driver.py` repeats the null and injection controls with the same rules, and `lane/pipeline.py` holds the functions. The raw light curves are streamed from the MAST bucket one star at a time (`lane/transit.py` `fetch_star`); the sample comes from `scripts/select_targets.py` (inputs: the NASA Exoplanet Archive KOI, TCE and stellar tables, see `data_inputs`) and is also in `data/targets.csv`. The revision scripts (`scripts/revise_vetting.py`, `injection_vetting_survival.py`, `koi13_robustness.py`, `koi13_ttv_check.py`, `limit_map_v2.py`) read the shipped `inputs/` files and the light-curve cache; `revise_vetting.py` also writes to a private anomaly table (record only). About 45 s and about 25 MB of download per star; about 3 hours for the 200 targets.

## Corrections

2026-12-14, revision 3, after the re-review of revision 2 (hash 77371b7c6291, narrow wording fail): the implementation-difference statement is corrected (0–26% for four stars, about 4 times for KOI-13 and about 60 times for KIC 8462852; the baseline is not the explanation); the 8-of-8 survival at SNR 500 is tied to the post-hoc 10σ scan threshold (5 of 8 at 5σ); the false-alarm rate is stated with its independent 0/8 check beside it. Kepler-1520 b was not refit.

2026-12-14, revision 2, after the independent review of revision 1 (hash 0d833f2b6f66, verdict fail): the two stars left unexplained are catalogued eclipsing binaries and are now explained (the secondary-eclipse test had looked at phase 0.5 only; the centroid check was runnable and is now run); KOI-1728.01 is an archive false positive, not a candidate; the dispositions and counts are corrected; the limits were restated (95% efficiency floor, no subtraction by the vetting, restricted to the planted SNR range; the earlier 4.6% and 6.7% are withdrawn); the KOI-13 positive-control detection is no longer relied on; the survival of planted triangles through the vetting was measured and shown to be poor at high SNR; the pre-registered vetoes that were not run are named; the novelty sentence was removed and Wheeler & Kipping 2019 and Wright et al. 2016 are cited.

2026-12-14, revision 1: original draft. Changes after the freeze: depth cap (before any target), design SNR 150 to 500 (after the injection miss), code repair of the single-event mode (after the positive-control miss), all in AMENDMENTS.md.
