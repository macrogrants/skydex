---
id: roman-commissioning-dark-current-audit-limits
name: "Roman commissioning dark-current census audit for programs 1049, 1062, 1084, 1087, 1054 and 1055 (scoped-stop limits)"
short_description: "Zero dedicated darks in 1049/1062/1084/1087/1054/1055; dark-current measurement scoped-stop limits"
claim: "The first public Roman commissioning release listing (data/index/keys.tsv, the archived full bucket listing) contains no dedicated dark exposure in any of programs 1049, 1062, 1084, 1087, 1054 or 1055. Across 1,784,612 keys under roman/public for the six programs (all levels), zero keys contain the substring dark, zero distinct exposures carry a dark filename token, and the header-derived release visit index (2215 rows for these programs) contains no dark filter and no dark exposure type (only WFI_IMAGE and, for program 1084 prism, WFI_SPECTRAL). Fresh _wcs.asdf header controls (one imaging exposure per program, detector 1) all read exposure/type WFI_IMAGE with a filter optical element. The same audit pipeline does find dedicated darks where they exist in this release: programs 1025, 1039 and 1051 carry 1320, 617 and 60 distinct dark exposures respectively (a 1025 dark header reads optical_element DARK with exposure/type WFI_FLAT, so the filename token and optical element, not the exposure type alone, are the decisive indicators), and a planted classifier test recovers 40 of 40 non-conflicting synthetic records and flags 10 of 10 conflicting records. Because no dedicated dark exposure exists for these six programs in this listing, no per-detector dark level, dark dispersion versus exposure time, or hot-pixel dark scalar is measured here and none is fabricated: the smallest testable dark-current level for these programs from dedicated darks in this release is unbounded (no test exists until a dark exposure is released). This is a scoped-stop limits draft whose evidence is the audit tables. No astrophysical source and no detector dark-current value is claimed. Scope is the archived listing snapshot and the stage A metadata audit frozen in RULES.md on 2026-12-14 before any pixel statistic; darks released only at Level 1, in a later release, or outside the bucket listing were not checked."
claim_type: measurement
status: candidate
kind: dark-current-audit-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-dark-current-audit-limits/fig_audit.png
    label: "Audit: total keys per target program with zero dark-substring keys, and distinct dark exposures found in the dark programs 1025, 1039 and 1051 against zero in all six targets."
  - src: findings/assets/roman-commissioning-dark-current-audit-limits/fig_tokens.png
    label: "L2 filename-token census and visit-index exposure_type census per target program; dark token and dark type are zero throughout."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-dark-current-audit-limits/fig_audit.png
  figure_caption: "(A) Total keys in the archived release listing per target program (log scale), each annotated dark 0. (B) Distinct dark exposures detected by the identical substring audit in the positive-control dark programs 1025, 1039 and 1051 (asterisk) against zero in every target program. No panel shows a dark-current level; no dedicated dark exists for the targets in this listing."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI commissioning programs 1049 1062 1084 1087 1054 1055 dark-current audit limits
summary_rows:
- label: "Dedicated dark exposures (listing audit)"
  value: "0 in all six programs"
  dim: "0 dark-substring keys among 1,784,612 keys; 0 dark filename-token exposures"
- label: "Positive-control dark programs found"
  value: "1025: 1320, 1039: 617, 1051: 60 distinct dark exposures"
  dim: "identical substring audit on the same listing; pipeline sensitivity demonstrated"
- label: "Visit-index exposure types"
  value: "WFI_IMAGE only, plus WFI_SPECTRAL prism in 1084"
  dim: "2215 header-index rows for the six programs; no dark filter, no dark type"
- label: "Dark level measured"
  value: "none - NOT MEASURABLE"
  dim: "no dedicated dark exposure exists to measure; no value fabricated"
- label: "Dark dispersion vs exposure time"
  value: "none - NOT MEASURABLE"
  dim: "requires dark exposures at multiple exposure times per detector"
- label: "Hot-pixel dark scalars"
  value: "none - NOT MEASURABLE"
  dim: "requires dark pixels; imaging-frame hot pixels are not dark measurements and were not substituted"
- label: "Planted classifier test"
  value: "PASS (40/40 non-conflicting, 10/10 conflicts flagged)"
  dim: "synthetic token/header records plus fake listing lines through the identical classifier (frozen in RULES.md)"
- label: "Smallest testable dark level"
  value: "unbounded - no test"
  dim: "until a dedicated dark exposure for these programs is released"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062, 1084, 1087, 1054 and 1055; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084, 1087, 1054 and 1055
  release: First public commissioning release (archived bucket listing data/index/keys.tsv)
viewer_data:
  export_pill: "Distinct dedicated dark exposures per program in the release listing"
  plot:
    mode: points
    x_label: "Roman program number"
    y_label: "distinct dedicated dark exposures"
    series:
    - label: "target programs (all zero)"
      color: "#c0392b"
      points:
      - [1049, 0.0, 1.0]
      - [1062, 0.0, 1.0]
      - [1084, 0.0, 1.0]
      - [1087, 0.0, 1.0]
      - [1054, 0.0, 1.0]
      - [1055, 0.0, 1.0]
reproduce:
  command: "sh code/muse_darkcensus/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-dark-current-audit-limits/RULES.md
      label: "Frozen rules dated 2026-12-14 before any audit count for the target programs or any pixel statistic, with the audit-first decision branch and the planted classifier design"
    - path: findings/code/roman-commissioning-dark-current-audit-limits/run_all.sh
      label: "Commands in order (load gated, one worker)"
    - path: findings/code/roman-commissioning-dark-current-audit-limits/run_gated.sh
      label: "Load-gated single-worker launcher (waits at load1 at least 40, never starts at 48 or above)"
    - path: findings/code/roman-commissioning-dark-current-audit-limits/00_audit.py
      label: "Stage A audit: listing token census per program and level, per-exposure index cross-check, and fresh _wcs header controls (headers only, no pixel data)"
    - path: findings/code/roman-commissioning-dark-current-audit-limits/01_audit2.py
      label: "Substring-dark census, unparsed sky-tile pattern summary, visit-index census and the 1025 dark-header positive control"
    - path: findings/code/roman-commissioning-dark-current-audit-limits/02_planted.py
      label: "Planted classifier test on synthetic token/header records and fake listing lines"
    - path: findings/code/roman-commissioning-dark-current-audit-limits/03_figs.py
      label: "Figures (listing audit and token/type census)"
    - path: findings/code/roman-commissioning-dark-current-audit-limits/04_make_entry.py
      label: "This entry generator"
    - path: findings/code/roman-commissioning-dark-current-audit-limits/tables.txt
      label: "Concatenated tables (audit counts, header controls, visit census, planted results)"
    - path: findings/assets/roman-commissioning-dark-current-audit-limits/fig_audit.png
      label: "Listing audit bars (total keys annotated dark 0; dark-programme positive controls against zero targets)"
    - path: findings/assets/roman-commissioning-dark-current-audit-limits/fig_tokens.png
      label: "L2 token census and visit-index exposure_type census per target program (dark zero throughout)"
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Archived bucket listing data/index/keys.tsv; release visit index work/transients/followup/third/roman_visit_index.csv; per-exposure indexes data/index/exposures_<prog>.csv where present (absent for 1087); six fresh L2 _wcs.asdf headers plus one 1025 dark _wcs.asdf header from the public bucket (headers only)"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument calibration audit, no objects or positions claimed); novelty checked against on-disk code, work and skydex folders for dark, dark-current and muse_darkcensus on 2026-12-14 (no prior dark-current census; hits were romancal library code, the program 1026 Dark Attenuation title, and movers code skipping dark tokens)"
reported_to: "not yet"
---

## Evidence
RULES.md was frozen on kurn on 2026-12-14 before any audit count for the
target programs and before any pixel statistic. It defines a dedicated
dark exposure operationally by three independent indicators (filename
token dark, header optical element DARK, or a header exposure type
containing DARK), requires the indicators to be tabulated separately,
and fixes the decision branch: measure pixels only if a dark exposure
is confirmed at header level, otherwise publish a scoped-stop limits
draft with the audit as evidence and fabricate nothing. The audit then
ran in two metadata-only steps.

Step 00 parsed the archived bucket listing by program, level and
filename token, cross-checked the per-exposure indexes where present
(data/index/exposures_1049.csv, 1062, 1084, 1054 and 1055; no such
index exists for 1087), and fetched one _wcs.asdf header per program
as an imaging positive control. Step 01 added the exhaustive
substring census (any key in any naming scheme containing dark),
classified the filenames that the detector-token parser does not
parse (they are exclusively L3 sky-tile coadd/asn/preview/thumb and
L4 segm/cat names, which carry a filter token but no detector token),
tabulated the header-derived visit index, and fetched one known-dark
header (program 1025, detector 1) as a sensitivity control. No _cal
pixel data were downloaded at any stage, because the frozen branch
for zero confirmed darks forbids a pixel dark measurement.

## Measured
UNKNOWN-OBJECTS: none. No astrophysical source, detector dark level,
dispersion, or hot-pixel scalar is claimed. The measured quantities
are audit counts.

| program | total keys (all levels) | dark-substring keys | distinct dark exposures | L2 filter-token exp. | L2 prism exp. | L2 dark exp. | visit IMAGE rows | visit SPECTRAL rows |
|---|---|---|---|---|---|---|---|---|
| 1049 | 16,044 | 0 | 0 | 48 | 0 | 0 | 24 | 0 |
| 1062 | 60,588 | 0 | 0 | 96 | 0 | 0 | 96 | 0 |
| 1084 | 121,860 | 0 | 0 | 429 | 16 | 0 | 163 | 16 |
| 1087 | 677,869 | 0 | 0 | 988 | 0 | 0 | 988 | 0 |
| 1054 | 585,714 | 0 | 0 | 942 | 0 | 0 | 648 | 0 |
| 1055 | 322,537 | 0 | 0 | 1600 | 0 | 0 | 280 | 0 |

Fresh header controls (detector 1 _wcs.asdf, one per program):

| program | title | exposure/type | optical_element | eff. exp. time (s) | start (UTC) |
|---|---|---|---|---|---|
| 1049 | RAPID CAR-198 Implementation | WFI_IMAGE | F062 | 60.08694 | 2026-10-24T10:40:17.024 |
| 1062 | CAR-915: Early Demonstration of HLTDS observation strategy and performance | WFI_IMAGE | F062 | 306.75962 | 2026-09-29T02:31:31.838 |
| 1084 | CAR-917: PFAC Deep Field | WFI_IMAGE | F184 | 294.10974 | 2026-10-01T07:49:32.211 |
| 1087 | CAR-916.4: Kepler mega tile | WFI_IMAGE | F146 | 28.46223 | 2026-10-09T12:00:16.470 |
| 1054 | CAR-910 Early GBTDS observations | WFI_IMAGE | F146 | 66.41188 | 2026-09-15T22:08:36.885 |
| 1055 | CAR-912 Time series of a second crowded field | WFI_IMAGE | F213 | 66.41188 | 2026-10-02T03:01:36.770 |

Positive controls: the identical substring audit finds dedicated
darks in programs 1025 (1320 distinct exposures, 95040 dark keys),
1039 (617 exposures) and 1051 (60 exposures) in the same listing,
using the same _wfiNN_dark_ naming. The sampled 1025 dark header
(r0102501001001003001_0004, wfi01) reads optical_element DARK,
exposure/type WFI_FLAT, effective exposure time 420.60855 s, title
CAR-173 Count-rate dependent nonlinearity (Direct). Two frozen
lessons follow: the exposure type of a real dark need not contain
the word DARK, so type alone is not a sufficient indicator; and
the filename token plus optical element are decisive, and both are
absent from every key and every sampled header of the six target
programs.

Sensitivity statement: a dark-current measurement needs at least
one dedicated dark exposure per (program, detector). The count
here is zero for all six programs and all 18 detectors, so the
smallest dark level testable from dedicated darks for these
programs in this release is unbounded (no test). The audit limit
on the number of dark exposures is the counting unit itself: fewer
than one exposure in the listing, i.e. 0 observed. Imaging-frame
pixel medians were deliberately not substituted as dark levels:
science frames contain sky, zodiacal light, flat-field and latent
terms that a dark measurement must separate with actual darks, and
the frozen rules forbid the substitution.

## Controls
Positive controls are the dark programs 1025, 1039 and 1051 above
(real darks recovered by the identical code path) and the six
imaging header controls (real imaging exposures classified
non-dark). The planted test (02_planted.py, frozen design) feeds
50 synthetic records through the identical classifier: 20 imaging
(token and optical element a filter, type WFI_IMAGE), 20 dark
(token dark, optical element DARK, type WFI_FLAT matching the real
1025 header), and 10 deliberately conflicting records (header-only
dark and token-only dark). Result PASS: 40 of 40 non-conflicting
records classified correctly, 10 of 10 conflicts flagged as
conflicts rather than silently classified, and a fake listing
block with 6 dark keys in 3 planted exposures is counted back as
6 keys and 3 exposures. The staging leftover-path test is reported
in HANDOFF.md. The predecessor-exposure (latent-image) test is not
applicable: no source is claimed from any single date or visit,
and no pixel was measured. Scramble and displacement controls are
not applicable to a listing census and are stated as such rather
than recorded as passes.

## Confidence
Statements are limited to the archived listing snapshot
data/index/keys.tsv and the header-derived indexes on disk. The
listing is exhaustive for the release as archived, and the
substring census does not depend on filename parsing assumptions,
but a dark exposure released only at Level 1, released after the
listing snapshot, or held outside the public bucket would not be
seen; those cases are NOT CHECKED and are the stated limit. The
visit index records the first and last exposure header of each
visit, so by itself it is not an exhaustive per-exposure census;
the exhaustive evidence is the listing substring and token census,
with the visit index and fresh headers as independent corroboration.
Program 1087 has no per-exposure index file on disk; its census
rests on the listing (988 F146 exposures, zero dark) and its visit
rows (988 WFI_IMAGE), which agree.

## Left out
Dedicated darks of programs 1025, 1039 and 1051 are used here only
as positive controls; their dark levels are a different scope
(their own programs) and are not measured or pooled into this
entry. CRDS reference dark arrays used by the pipeline are not
public-bucket exposures of these programs and are not audited
here. Live validator on the real corpus is the coordinator check.
No objects and no candidates are claimed outside the audit tables.
