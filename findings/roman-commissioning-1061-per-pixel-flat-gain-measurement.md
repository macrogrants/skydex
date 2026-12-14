---
id: roman-commissioning-1061-per-pixel-flat-gain-measurement
name: "Roman commissioning: per-pixel flat-field gain residuals in program 1061 - measurement and limits"
short_description: "Per-pixel flat-gain residuals in program 1061 masked-sky stacks: pointing-split measurement and limits"
claim: "Per-pixel flat-field gain residuals are MEASURED for Roman commissioning program 1061 (first public release, single imaging night 2026-10-26/27 UTC, filters F062/F106/F146/F158/F213, 9 pointing steps of 205 arcsec per filter, roll span 0.182 deg), under rules frozen 2026-12-14T16:17Z before any per-pixel gain statistic. The frozen sample reuses the complete muse_1061skyflat set read-only (45 exposures, second exposure per pointing group, 810 detector-exposures, all 18 detectors); each detector-exposure is source-masked (catalogue bboxes +2 px, bright variant mag<19 bboxes +8 px), twice 5-sigma clipped, and normalised by its stored block plane (pilot: refit identical, mask difference-array identical to stamping). Per (filter,detector) group the 9 pointings are stacked in the detector frame at native 4088x4088 (early P01-P05 vs late P06-P09); the gated observable is the 8-px high-pass pixel-to-pixel component (muse_lmcflatpix H8 form), so the 128-px arcminute-scale term already measured by muse_1061skyflat (0 of 56 reproducible, quoted not re-measured) and the per-amplifier steps of muse_1061gain (0 of 82, quoted) are removed by construction. SINGLE-NIGHT LIMIT, stated plainly: program 1061 imaging exists on one night only, so epoch-split reproducibility is impossible for this program in this release; reproducibility here means across-pointing within one night at fixed roll (pointing-split P01-P05 vs P06-P09), and a night-long detector-frame drift cannot be separated from a static flat residual. RESULT: 90 of 90 measurable groups pass all four frozen gates (covariance >10x shift/sigma floor AND A_repro >=2x max shift amplitude AND >=1e-3; >=12 of 16 tiles cov>0; r_split > 5/sqrt(N); bright-variant consistency): F062 wfi01, F062 wfi02, F062 wfi03, F062 wfi04, F062 wfi05, F062 wfi06, F062 wfi07, F062 wfi08, F062 wfi09, F062 wfi10, F062 wfi11, F062 wfi12, F062 wfi13, F062 wfi14, F062 wfi15, F062 wfi16, F062 wfi17, F062 wfi18, F106 wfi01, F106 wfi02, F106 wfi03, F106 wfi04, F106 wfi05, F106 wfi06, F106 wfi07, F106 wfi08, F106 wfi09, F106 wfi10, F106 wfi11, F106 wfi12, F106 wfi13, F106 wfi14, F106 wfi15, F106 wfi16, F106 wfi17, F106 wfi18, F146 wfi01, F146 wfi02, F146 wfi03, F146 wfi04, F146 wfi05, F146 wfi06, F146 wfi07, F146 wfi08, F146 wfi09, F146 wfi10, F146 wfi11, F146 wfi12, F146 wfi13, F146 wfi14, F146 wfi15, F146 wfi16, F146 wfi17, F146 wfi18, F158 wfi01, F158 wfi02, F158 wfi03, F158 wfi04, F158 wfi05, F158 wfi06, F158 wfi07, F158 wfi08, F158 wfi09, F158 wfi10, F158 wfi11, F158 wfi12, F158 wfi13, F158 wfi14, F158 wfi15, F158 wfi16, F158 wfi17, F158 wfi18, F213 wfi01, F213 wfi02, F213 wfi03, F213 wfi04, F213 wfi05, F213 wfi06, F213 wfi07, F213 wfi08, F213 wfi09, F213 wfi10, F213 wfi11, F213 wfi12, F213 wfi13, F213 wfi14, F213 wfi15, F213 wfi16, F213 wfi17, F213 wfi18. Gate singles among measurable: gate1 90, gate2 90, gate3 90, gate4 90. Median reproducible amplitude A_repro 9.904e-03 fractional against median floor 1.015e-03 and median shift amplitude 1.538e-04; median A_pix 4.466e-02; median pointing-split r 0.0291 vs permutation p95 0.0028. Median r_xdet -0.000, r_xfilt 0.044, r_rot -0.000 (descriptive). These per-group floors are the stated sensitivity: the smallest reproducible per-pixel RMS this sample can pass is max(1e-3, 2x per-group shift amplitude). Planted recovery (0.01 RMS white per-pixel pattern into F146 wfi07, identical path): PASS, corr 0.990, ratio 1.007 (H8 corr 0.990, ratio 1.007); the null plant is identically zero by construction and the operative nulls are the 3 circular shifts and 20 pixel permutations per group. Median-stack pixel verification of passers: 20 of 20 pass the frozen corr>=0.5 rule (F062 wfi01, F062 wfi02, F062 wfi03, F062 wfi04, F062 wfi05, F062 wfi06, F062 wfi07, F062 wfi08, F062 wfi09, F062 wfi10, F062 wfi11, F062 wfi12, F062 wfi13, F062 wfi14, F062 wfi15, F062 wfi16, F062 wfi17, F062 wfi18, F106 wfi01, F106 wfi02). The estimator measures sky x pixel sensitivity plus additive dark/defect terms with the plane removed; multiplicative gain and additive structure are not separated. No astrophysical source or object is claimed (UNKNOWN table empty) and no cause is attributed beyond the named controls."
claim_type: measurement
status: candidate
kind: per-pixel-flat-gain-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-1061-per-pixel-flat-gain-measurement/fig_census.png
    label: "A: reproducible per-pixel amplitude A_repro vs per-group noise floor by filter; B: pointing-split r vs independence scale"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-1061-per-pixel-flat-gain-measurement/fig_census.png
  figure_caption: "(A) H8 per-pixel reproducible amplitude A_repro (sqrt of pointing-split covariance) against the per-group shift/sigma floor, coloured by filter, log-log; dashed lines are the frozen gate components. (B) Pointing-split correlation r_split (P01-P05 vs P06-P09, single night; no epoch test exists for 1061) against the 5/sqrt(N) independence scale (x). Per-group values in tables.txt."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- "Roman WFI 1061 F062 wfi01 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi02 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi03 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi04 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi05 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi06 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi07 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi08 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi09 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi10 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi11 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi12 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi13 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi14 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi15 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi16 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi17 per-pixel flat gain"
- "Roman WFI 1061 F062 wfi18 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi01 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi02 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi03 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi04 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi05 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi06 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi07 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi08 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi09 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi10 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi11 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi12 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi13 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi14 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi15 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi16 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi17 per-pixel flat gain"
- "Roman WFI 1061 F106 wfi18 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi01 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi02 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi03 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi04 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi05 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi06 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi07 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi08 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi09 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi10 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi11 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi12 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi13 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi14 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi15 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi16 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi17 per-pixel flat gain"
- "Roman WFI 1061 F146 wfi18 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi01 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi02 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi03 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi04 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi05 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi06 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi07 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi08 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi09 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi10 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi11 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi12 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi13 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi14 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi15 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi16 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi17 per-pixel flat gain"
- "Roman WFI 1061 F158 wfi18 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi01 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi02 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi03 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi04 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi05 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi06 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi07 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi08 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi09 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi10 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi11 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi12 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi13 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi14 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi15 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi16 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi17 per-pixel flat gain"
- "Roman WFI 1061 F213 wfi18 per-pixel flat gain"
- "Roman WFI 1061 five-filter per-pixel flat-gain census (90 groups, single night)"
summary_rows:
  - label: "Sample measured"
    value: "90 (filter,detector) groups; 90 measurable, 0 unmeasurable"
    dim: "810 detector-exposures reused read-only from muse_1061skyflat (45 exposures = 5 filters x 9 pointings, second exposure per pointing group, single night 2026-10-26/27 UTC, all 18 detectors, all OK); planes from frames_new.csv (pilot refit identical)"
  - label: "Groups passing ALL frozen gates"
    value: "90 of 90 measurable"
    dim: "frozen gates: covariance >10x shift/sigma floor AND A_repro >=2x max shift amplitude AND >=1e-3; >=12/16 tiles cov>0; r>5/sqrt(N); bright consistency. Gate singles 90/90/90/90. Passers: F062 wfi01, F062 wfi02, F062 wfi03, F062 wfi04, F062 wfi05, F062 wfi06, F062 wfi07, F062 wfi08, F062 wfi09, F062 wfi10, F062 wfi11, F062 wfi12, F062 wfi13, F062 wfi14, F062 wfi15, F062 wfi16, F062 wfi17, F062 wfi18, F106 wfi01, F106 wfi02, F106 wfi03, F106 wfi04, F106 wfi05, F106 wfi06, F106 wfi07, F106 wfi08, F106 wfi09, F106 wfi10, F106 wfi11, F106 wfi12, F106 wfi13, F106 wfi14, F106 wfi15, F106 wfi16, F106 wfi17, F106 wfi18, F146 wfi01, F146 wfi02, F146 wfi03, F146 wfi04, F146 wfi05, F146 wfi06, F146 wfi07, F146 wfi08, F146 wfi09, F146 wfi10, F146 wfi11, F146 wfi12, F146 wfi13, F146 wfi14, F146 wfi15, F146 wfi16, F146 wfi17, F146 wfi18, F158 wfi01, F158 wfi02, F158 wfi03, F158 wfi04, F158 wfi05, F158 wfi06, F158 wfi07, F158 wfi08, F158 wfi09, F158 wfi10, F158 wfi11, F158 wfi12, F158 wfi13, F158 wfi14, F158 wfi15, F158 wfi16, F158 wfi17, F158 wfi18, F213 wfi01, F213 wfi02, F213 wfi03, F213 wfi04, F213 wfi05, F213 wfi06, F213 wfi07, F213 wfi08, F213 wfi09, F213 wfi10, F213 wfi11, F213 wfi12, F213 wfi13, F213 wfi14, F213 wfi15, F213 wfi16, F213 wfi17, F213 wfi18"
  - label: "Single-night limit (epoch test impossible)"
    value: "pointing-split only (P01-P05 vs P06-P09)"
    dim: "program 1061 imaging is one night (roll span 0.182 deg); no cross-epoch or cross-night reproducibility test exists for this program in this release; a night-long detector-frame drift is inseparable from a static flat here"
  - label: "Median reproducible amplitude"
    value: "9.904e-03"
    dim: "fractional, 8-px high-pass split-half covariance amplitude; median floor 1.015e-03, median max shift amplitude 1.538e-04; median A_pix 4.466e-02 (full-map H8 RMS)"
  - label: "Median pointing-split correlation"
    value: "0.0291"
    dim: "vs 20-permutation p95 median 0.0028; descriptive r_xdet -0.000, r_xfilt 0.044, r_rot -0.000"
  - label: "Planted recovery"
    value: "PASS"
    dim: "0.01 RMS white per-pixel pattern into F146 wfi07 through the identical path: corr 0.990, ratio 1.007 (H8 corr 0.990, ratio 1.007); null plant identically zero by construction"
  - label: "Median-stack verification"
    value: "20 of 20 passers verified"
    dim: "frozen corr>=0.5 (median map vs frozen mean map); verified: F062 wfi01, F062 wfi02, F062 wfi03, F062 wfi04, F062 wfi05, F062 wfi06, F062 wfi07, F062 wfi08, F062 wfi09, F062 wfi10, F062 wfi11, F062 wfi12, F062 wfi13, F062 wfi14, F062 wfi15, F062 wfi16, F062 wfi17, F062 wfi18, F106 wfi01, F106 wfi02; groups failing are excluded from the verified count"
  - label: "Observable definition"
    value: "8-px high-pass per-pixel residual (<128-px by construction)"
    dim: "the 128-px arcminute term (muse_1061skyflat, 0/56, quoted) and per-amplifier steps (muse_1061gain, 0/82, quoted) are removed/not the observable; estimator mixes multiplicative sensitivity with additive dark/defect terms (plane removed), stated"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061 (five filters, single night)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "A_repro per measurable group (fractional x1e-3), 8-px high-pass pointing-split covariance amplitude in program 1061"
  plot:
    mode: points
    x_label: "measurable group index (sorted by filter then detector)"
    y_label: "A_repro (fractional x1e-3)"
    series:
    - label: "A_repro (x1e-3)"
      color: "#2471a3"
      points:
        - [1, 15.03]
        - [2, 12.0069]
        - [3, 14.0603]
        - [4, 13.0041]
        - [5, 13.5018]
        - [6, 12.4956]
        - [7, 12.1732]
        - [8, 11.5255]
        - [9, 12.0306]
        - [10, 13.9236]
        - [11, 12.98]
        - [12, 12.3025]
        - [13, 13.4781]
        - [14, 12.0457]
        - [15, 12.0015]
        - [16, 11.4812]
        - [17, 10.7646]
        - [18, 11.7931]
        - [19, 13.0047]
        - [20, 10.3661]
        - [21, 12.2495]
        - [22, 10.9477]
        - [23, 11.7516]
        - [24, 11.1825]
        - [25, 10.4909]
        - [26, 9.8597]
        - [27, 10.1528]
        - [28, 12.4346]
        - [29, 11.4083]
        - [30, 10.5051]
        - [31, 11.6945]
        - [32, 10.1451]
        - [33, 10.5961]
        - [34, 10.0346]
        - [35, 9.3158]
        - [36, 10.0693]
        - [37, 5.9153]
        - [38, 5.1671]
        - [39, 5.9897]
        - [40, 5.8815]
        - [41, 5.9941]
        - [42, 5.7117]
        - [43, 5.3177]
        - [44, 5.4723]
        - [45, 5.5213]
        - [46, 6.8377]
        - [47, 5.6416]
        - [48, 5.2988]
        - [49, 5.5017]
        - [50, 5.581]
        - [51, 5.5446]
        - [52, 5.2115]
        - [53, 5.3116]
        - [54, 5.6762]
        - [55, 12.1712]
        - [56, 9.7637]
        - [57, 11.4343]
        - [58, 10.437]
        - [59, 11.1592]
        - [60, 10.7062]
        - [61, 10.0608]
        - [62, 9.5628]
        - [63, 9.8469]
        - [64, 11.8203]
        - [65, 10.7455]
        - [66, 9.9478]
        - [67, 11.1861]
        - [68, 9.7097]
        - [69, 10.1152]
        - [70, 9.5916]
        - [71, 8.874]
        - [72, 9.3864]
        - [73, 5.5966]
        - [74, 4.6705]
        - [75, 5.4814]
        - [76, 5.0569]
        - [77, 5.1849]
        - [78, 4.8555]
        - [79, 4.463]
        - [80, 5.0047]
        - [81, 4.8384]
        - [82, 6.3932]
        - [83, 5.2524]
        - [84, 5.1864]
        - [85, 5.9953]
        - [86, 4.9832]
        - [87, 4.893]
        - [88, 4.6141]
        - [89, 4.8152]
        - [90, 4.9327]
reproduce:
  command: "sh code/muse_1061flatpix/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/RULES.md
      label: "Frozen rules (dated 2026-12-14T16:17Z, before any per-pixel gain statistic; mechanics pilot only before freeze); wave-39 sibling estimators adopted at freeze; single-night pointing-split stated, epoch test impossible stated"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/run_all.sh
      label: "Commands in order (gated)"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/run_gated.sh
      label: "Load-gated single-worker launcher (start only below load 40, never at 48 or above, nice 19 ionice 3, thread vars =1)"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/flatlib.py
      label: "Frozen per-frame library (planes from muse_1061skyflat frames_new read-only, bbox masks, clip, H8 high-pass, covariance statistics)"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/l3io.py
      label: "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_kepflatpix)"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/00_pilot.py
      label: "Mechanics pilot before freeze (mask equivalence, plane refit identity, timing/levels; no gain statistic)"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/01_manifest.py
      label: "Frozen-sample manifest from muse_1061skyflat tables (asserts 45 exposures / 810 detector-exposures / 90 groups, halves)"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/02_measure.py
      label: "Per-group detector-frame stacks, H8 statistics, 3 shift nulls, 20-permutation null, bands, bright variant, frozen gates"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/03_analyze.py
      label: "Cross-detector/cross-filter correlations, shift false-positive calibration, headline summary"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/04_planted.py
      label: "Planted 0.01-RMS per-pixel gain recovery through the identical path"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/05_pixelcheck.py
      label: "Median-stack verification of passers (frozen corr>=0.5)"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/06_figs.py
      label: "Figures (census, amplitude, exemplar maps; viewed by the agent via copies)"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/07_make_entry.py
      label: "This entry generator"
    - path: findings/code/roman-commissioning-1061-per-pixel-flat-gain-measurement/tables.txt
      label: "Concatenated tables (headline, per-group gates/sensitivities for all 90 groups, planted, pixelcheck, manifest)"
    - path: findings/assets/roman-commissioning-1061-per-pixel-flat-gain-measurement/fig_census.png
      label: "A: A_repro vs per-group noise floor (log-log, frozen gate components); B: pointing-split r vs 5/sqrt(N)"
    - path: findings/assets/roman-commissioning-1061-per-pixel-flat-gain-measurement/fig_amp.png
      label: "A_pix (full-map H8 RMS) vs A_repro (split-half covariance amplitude) per measurable group"
    - path: findings/assets/roman-commissioning-1061-per-pixel-flat-gain-measurement/fig_maps.png
      label: "Exemplar centre 1024-px H8 crops (early/late/full) for the planted target group F146 wfi07"
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf range reads and L4 _cat.parquet per detector-exposure (810, in memory only); muse_1061skyflat sample/frames tables and 128-px grids reused read-only as the frozen sample and plane source (pilot refit identical); those tables are rebuilt by the muse_1061skyflat staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the wave-39 flatpix siblings (LMC/Kepler/bulge, disjoint fields), muse_1061skyflat and muse_1061gain in this field, and the project tree 2026-12-14"
reported_to: "not yet"
---

## Evidence

The observable frozen in RULES.md (2026-12-14T16:17Z, before any
per-pixel gain statistic; mechanics pilot only) is the native-resolution
per-pixel flat residual in the detector frame for program 1061: each of
the 810 detector-exposures in the frozen muse_1061skyflat sample (45
exposures, 5 filters, 9 pointings, single night 2026-10-26/27 UTC) is
source-masked (catalogue bboxes +2 px; bright variant mag<19 bboxes
+8 px, same plane), twice 5-sigma clipped, and normalised by its stored
block plane. Per (filter,detector) the 9 pointings are stacked at
4088x4088; early (P01-P05) and late (P06-P09) half-means are compared on
their 8-px high-pass (H8) maps, which removes every scale at or above
8 px by construction — in particular the 128-px arcminute-scale pattern
of muse_1061skyflat (0 of 56 reproducible; quoted, not re-measured) and
any segment-scale structure (muse_1061gain, 0 of 82; quoted). The
gated amplitude is the split-half covariance A_repro; operative floors
are 3 circular shifts of the late half and the independence sigma, plus
20 pixel permutations of the correlation null. A bright-mask variant
(same plane, stricter mask, same per-half count rules — deliberately
not the all-9-pointings intersection that collapsed the skyflat/gain
dilation gates) must retain at least half the amplitude with
full-map correlation at least 0.5.

SINGLE-NIGHT LIMIT (stated plainly, repeated in the claim): 1061 imaging
exists on one night only (roll span 0.182 deg). Epoch-split
reproducibility is impossible for this program in this release.
Reproducibility here is across-pointing within the night at fixed roll,
separated by 205-arcsec steps (~1878 px); a night-long detector-frame
drift common to all pointings cannot be separated from a static flat
residual in this sample.

Result at the frozen gates: 90 of 90 measurable groups pass
(F062 wfi01, F062 wfi02, F062 wfi03, F062 wfi04, F062 wfi05, F062 wfi06, F062 wfi07, F062 wfi08, F062 wfi09, F062 wfi10, F062 wfi11, F062 wfi12, F062 wfi13, F062 wfi14, F062 wfi15, F062 wfi16, F062 wfi17, F062 wfi18, F106 wfi01, F106 wfi02, F106 wfi03, F106 wfi04, F106 wfi05, F106 wfi06, F106 wfi07, F106 wfi08, F106 wfi09, F106 wfi10, F106 wfi11, F106 wfi12, F106 wfi13, F106 wfi14, F106 wfi15, F106 wfi16, F106 wfi17, F106 wfi18, F146 wfi01, F146 wfi02, F146 wfi03, F146 wfi04, F146 wfi05, F146 wfi06, F146 wfi07, F146 wfi08, F146 wfi09, F146 wfi10, F146 wfi11, F146 wfi12, F146 wfi13, F146 wfi14, F146 wfi15, F146 wfi16, F146 wfi17, F146 wfi18, F158 wfi01, F158 wfi02, F158 wfi03, F158 wfi04, F158 wfi05, F158 wfi06, F158 wfi07, F158 wfi08, F158 wfi09, F158 wfi10, F158 wfi11, F158 wfi12, F158 wfi13, F158 wfi14, F158 wfi15, F158 wfi16, F158 wfi17, F158 wfi18, F213 wfi01, F213 wfi02, F213 wfi03, F213 wfi04, F213 wfi05, F213 wfi06, F213 wfi07, F213 wfi08, F213 wfi09, F213 wfi10, F213 wfi11, F213 wfi12, F213 wfi13, F213 wfi14, F213 wfi15, F213 wfi16, F213 wfi17, F213 wfi18). Gate singles among measurable groups: covariance/
amplitude gate 90, band-breadth gate
90, correlation gate 90,
bright-variant gate 90. Median A_repro
9.904e-03 fractional against median floor 1.015e-03
and median maximum shift amplitude 1.538e-04; median full-map
H8 RMS A_pix 4.466e-02; median pointing-split r
0.0291 against median permutation p95 0.0028.
Per-group amplitudes, floors, correlations (r_xdet median
-0.000, r_xfilt median 0.044, r_rot median
-0.000) and gate outcomes for all 90 groups are in
tables.txt. The per-group floor (sqrt of max(shift-median covariance,
sigma_cov)) is the sensitivity statement: no reproducible per-pixel
pattern above max(1e-3, twice the per-group shift amplitude) passes in
groups failing gate 1, and smaller shared variance is reported as a
limit at that floor, not as a pattern.

Planted recovery (frozen, identical path): a white per-pixel pattern of
RMS exactly 0.01 multiplied into every frame of F146 wfi07
before masking/clipping/normalisation is recovered in the differential
full-mean map at corr 0.990 with RMS ratio 1.007
(H8: corr 0.990, ratio 1.007) — PASS
against the frozen corr>=0.9, ratio in [0.5,2] rule; the P=0 null plant
is identically zero by construction, so the operative nulls are the
shift and permutation controls above. Median-stack verification (frozen
corr>=0.5 against the mean full map, same path, per-pixel median over
usable frames) passes for 20 of 20 gate passers
(F062 wfi01, F062 wfi02, F062 wfi03, F062 wfi04, F062 wfi05, F062 wfi06, F062 wfi07, F062 wfi08, F062 wfi09, F062 wfi10, F062 wfi11, F062 wfi12, F062 wfi13, F062 wfi14, F062 wfi15, F062 wfi16, F062 wfi17, F062 wfi18, F106 wfi01, F106 wfi02); any failing passer is excluded from the verified
count in the tables.

The estimator measures masked-sky pixel values x pixel sensitivity plus
additive dark/defect terms with each frame plane removed; it does not
separate multiplicative gain from additive structure, and extreme
defective pixels are clipped out of the RMS by the 5-sigma clip (the
static-defect census observable of muse_1061hotpixels, not this one).
No cause (reference flat error, amplifier, crosstalk, drift) is
attributed beyond the named controls, and no astrophysical source is
claimed.

## UNKNOWN-OBJECTS verdicts

None. This is a non-positional instrument-product measurement; no
object, position or candidate source is claimed, and no cone search
applies.

## Not checked

- Cross-epoch / cross-night reproducibility: IMPOSSIBLE for program
  1061 in this release (single imaging night); pointing-split only.
- Direct preceding-exposure latent pairing: NOT RUN (multi-pointing
  aggregate; bounded by mask, clip, bright variant and the
  across-pointing split). Satellite trails not explicitly masked
  (stated limitation; single-frame pixels dilute rather than create
  split covariance).
- Absolute QE flat: NOT MEASURED (L2 _cal products are already
  pipeline flat-corrected; the separable reference flat is not in the
  public files used here). Multiplicative-vs-additive separation: NOT
  DONE (see above).
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE: NOT RUN — not applicable (no
  objects/positions claimed).
- Live (online) Skydex validator and any pull request: coordinator /
  gate agent only (this draft ran the offline validator in a scratch
  copy, exit 0; see HANDOFF).
