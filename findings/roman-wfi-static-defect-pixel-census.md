---
id: roman-wfi-static-defect-pixel-census
name: "Roman commissioning L2: static defective-pixel census by WFI detector (empirical persistence vs DQ HOT/WARM maps)"
short_description: "Empirically static hot/warm pixel census in 108 Roman L2 detector-exposures, cross-checked against DQ maps"
claim: 'Empirical static-pixel census in 108 detector-exposures (1084 F158 294 s x3 dates and 1049 F158 60 s x3 dates, all 18 WFI detectors, 6 exposures per detector): 6,045 pixels are seed-positive in >=5 of 6 exposures at the same detector pixel (4,293 HOT-tier median sig>=20, 1,752 WARM-tier 10-20), i.e. 0.002% of detector pixels pooled. DQ static HOT/WARM recovery of empirical-static pixels is 94.3% (any of HOT/WARM/DNU static: 99.9%); 99.6% of static DQ HOT/WARM pixels are not empirical-static at the frozen sig>=10 sharp-seed definition. No sky/candidate claim is made.'
claim_type: measurement
status: candidate
kind: static-defect-pixel-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-wfi-static-defect-pixel-census/per_detector.webp
    label: "Empirical HOT/WARM static fractions per detector (pixels per 1e6) with DQ static HOT+WARM (black dots), and DQ-vs-empirical overlap per detector."
  - src: findings/assets/roman-wfi-static-defect-pixel-census/sig_dist.webp
    label: "Median significance distribution of empirical static pixels pooled over detectors; HOT/WARM tier boundary at sig=20."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1084
summary_rows:
- label: "Empirical static (>=5/6 exposures, sig>=10 sharp seed)"
  value: "6,045 pixels (4,293 HOT-tier, 1,752 WARM-tier)"
  dim: "pooled fraction 0.002% of detector pixels; per-detector table attached"
- label: "DQ recovery / false rate (static HOT/WARM)"
  value: "recovery 94.3%; false 99.6%"
  dim: "measured overlap of empirical-static with per-detector DQ bit maps static in >=5/6 exposures; not assumed"
- label: "RTN-like switching candidates"
  value: "7,316 pixels"
  dim: "seed in 2-4 of 6 exposures with loose-sig ratio >=3; candidate label only (6 sparse epochs cannot prove RTN)"
- label: "Inverted persistent control"
  value: "64,227 pixels"
  dim: "seed-positive on sign-flipped data in >=5/6: cold/low pixels, reported as control, not hot defects"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049 and 1084 (L2 calibrated detector images); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049 and 1084 (L2 _cal.asdf detector images, roman/data SCI, roman/err, roman/dq)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Empirical static pooled 6,045 pixels of 302M detector pixels; DQ HOT/WARM recovery 94.3%"
  plot:
    mode: scatter
    x_label: WFI detector number
    y_label: pixels per 1e6 detector pixels (log scale in figure)
    series: [{"label":"empirical static >=5/6","points":[[1, 64.087], [2, 10.891], [3, 10.831], [4, 52.179], [5, 18.131], [6, 16.096], [7, 38.416], [8, 13.224], [9, 7.779], [10, 47.152], [11, 14.481], [12, 2.872], [13, 22.32], [14, 11.968], [15, 10.292], [16, 12.267], [17, 3.291], [18, 5.445]]},{"label":"DQ static HOT+WARM","points":[[1, 12614.5], [2, 2524.7], [3, 3416.2], [4, 7593.4], [5, 6512.4], [6, 7301.9], [7, 8874.8], [8, 2733.2], [9, 1534.3], [10, 9980.0], [11, 4816.8], [12, 2093.6], [13, 5707.7], [14, 2832.0], [15, 2126.8], [16, 2556.3], [17, 2181.4], [18, 3998.0]]}]
reproduce:
  command: "See attached code bundle and run_all.sh. Census gates each det-exp launch on 1-min load below 27 (1 worker, nice/ionice, threads=1), reads L2 arrays by ASDF range requests, writes no frames to disk, and retains only seed lists and DQ static masks."
  files:
  - path: findings/code/roman-wfi-static-defect-pixel-census/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/roman-wfi-static-defect-pixel-census/RULES.md
    label: attached file RULES.md
  - path: findings/code/roman-wfi-static-defect-pixel-census/01_census.py
    label: attached file 01_census.py
  - path: findings/code/roman-wfi-static-defect-pixel-census/02_analyze.py
    label: attached file 02_analyze.py
  - path: findings/code/roman-wfi-static-defect-pixel-census/03_figs.py
    label: attached file 03_figs.py
  - path: findings/code/roman-wfi-static-defect-pixel-census/04_make_entry.py
    label: attached file 04_make_entry.py
  - path: findings/code/roman-wfi-static-defect-pixel-census/calio.py
    label: attached file calio.py
  - path: findings/code/roman-wfi-static-defect-pixel-census/tables.txt
    label: attached file tables.txt
---
## Evidence
Frozen rules (attached RULES.md, 2026-12-12, written before counting; Amendment A1 same date before counting) define a DQ-blind sharp-seed pixel (local maximum, sigN>=10 over 3x3 neighbour median, neighbour-max ratio <=0.35, 3x3 sum ratio <=1.90, the cosmicrate PR923 sharp-event family) and call a pixel empirical-static only if it is seed-positive in >=5 of 6 exposures at the same detector pixel across two programs/fields (1084 F158 294 s on 2026-10-14/10-29/12-01 and 1049 F158 60 s on 2026-10-24/11-12/12-08; all 18 detectors; 108 detector-exposures). Transient cosmic-ray-like events (cosmicrate boundary) seed in 1 exposure and cannot pass >=5/6 except at the analytic random expectation computed per detector in the attached tables. DQ bits (HOT 2048, WARM 4096, DO_NOT_USE 1) are read afterwards; static-DQ means the bit in >=5/6 exposures. Recovery/false rates are the measured overlaps (see claim). Time stability (early vs late trios), program split (1084 trio vs 1049 trio), E1-vs-E6 DQ Jaccard, second-filter subset (1084 F184 and 1049 F062 on 6 detectors), inverted control, random-persistence expectation, and planted single-pixel/PSF stamps are in the attached tables.txt. Per-detector counts/fractions are the headline product; pooled numbers are sums over detectors and hide the per-detector scatter shown in the figure.
## Limitations
Six epochs per detector: RTN-like pixels are switching candidates, not proven random-telegraph noise. The empirical definition requires a sharp isolated excess (sig>=10, neighbour/sum ratios); static DQ pixels failing it may be broad, sub-threshold, negative, or sky-suppressed in some exposures, so the DQ false rate is definition-relative, not a statement that DQ is wrong. Per-exposure significance sensitivity varies with exposure time/filter error scaling (294 s vs 60 s seed rates differ; see second_filter.csv: 94-98% recovery in the 1049 F062 subset vs 44-84% in the 1084 F184 subset), so cross-program persistence is conservative for the longer exposures. Second-filter subset covers 6 detectors. No full-release claim: 2 programs, F158 primary.
