# HANDOFF — muse_1026flare

Updated: 2026-12-13 (in progress).

- Agent: muse_1026flare (Muse Ember 1.1), 1 worker, gates: start only while
  1-min load <40, never >=48 (gated_run.py, rechecked per launch).
- Folders: code/muse_1026flare/, work/muse_1026flare/, skydex/muse_1026flare/.
  No git/PRs.
- Brief files: AGENTS_COMMON.md and progress.md read. progress-muse.md and
  PLAN_BACKGROUND.md do NOT exist on this host (glob-checked 2026-12-13, as
  in sibling muse_* agents); recorded in RULES.md.
- RULES.md frozen 2026-12-13 before any 1026 sharpness statistic for this
  task; amendment A1 (planted-control-only fix, no real pixel measured yet).

## Scope
Single-exposure spike census vs cosmic rays in program 1026 (ONE 101.19905 s
F146 exposure, r0102601001001001001_0001). No variability/flare claim
possible or made. Latent test N/A (single exposure, stated). Headline
UNKNOWN table only for pixel-PSF passers surviving Gaia/SIMBAD identity;
if pixel vetting cannot separate (planted gate), scoped limits.

## Progress
- 00_audit.py: L2 72 keys, L4 396 keys, all F146, ONE exposure id.
- 01_catalogue.py: 160,633 slim rows; 156,835 S/N>=5; 104,322 S/N>=10.
  Spike-side (sharpness outside [0.3,1.3]) at S/N>=10: low 5,910 (741
  point-like), high 1,597 (120 point-like). Eligible capped tiers
  (18<=mag<=24, edge>=20px): SPIKE 1,444, CONTROL 17,694; capped brightest
  60+60 (spike cap mag 18.01-19.68, sides low 49/high 11).
- 02_planted.py: first run FAILED gate (PSF pass 0.12) -> amendment A1
  (Moffat PSF, unclipped moment, dropped F3/F5 cut, bright flux range).
  Rerun: PSF PASS_PSF 200/200, CR PASS_PSF 0/200 -> SEPARATION GATE PASS.
- 03_pixels.py: DONE. SPIKE 44 PASS_PSF / 16 FAIL_OTHER / 0 FAIL_CR / 0 AMBIG;
  CONTROL 49 PASS_PSF / 11 FAIL_OTHER. FAIL_OTHER is dominated by DQ-saturated
  bright stars (starburst stamps) per verdict order.
- 03b_montage.py + 03c_visual.py (amendment A2): of 44 auto SPIKE passers,
  22 visual PASS (centred compact core), 22 visual FAIL (4 saturated-offset,
  9 blends, 9 extended/galaxies). Montages viewed by the agent.
- 04_cones.py: first run DISCARDED (Gaia CIRCLE query used literal ra,dec
  column names instead of interpolated coordinates; separations ~89 deg;
  also DR4/SIMBAD canaries failed on intermittent network). Query fixed.
- 04_cones.py rerun: SIMBAD all 22 checked (Harvard mirror canary pass);
  Gaia POST run left 5 passers unchecked (ESA connection resets) and parsed
  source_id as float64. 04b_gaia_retry.py redid ALL Gaia DR3/DR4 cones via
  GET TAP with string ids (canaries pass): 21 KNOWN (Gaia identity <2as),
  1 UNKNOWN: rid 54991 (no Gaia DR3/DR4 <5as, no SIMBAD <30as). No
  NOT_CHECKED dispositions remain. Two grader-script bugs during retry
  (5arcsec canary, str-dtype assignment) fixed and rerun; discarded
  partial outputs overwritten by the final run.
- 05_fig_entry.py: DONE. Figure viewed (locus, growth curves, stamp
  montage; layout fixed once). Entry claim_type candidate (1 UNKNOWN row).
- Skydex index: match.py --program 1026 -> Empty (index a43b032, 2026-12-12).
- Staging: `staged 20 files, 278547 bytes; short description 103 characters`
  (entry + fig_main.webp 118,872 B + code/tables; limits enforced in script:
  <=95 files, <4 MB, <=500 KB/file, <=150 KB/image, short<=120).
- Planted-bad-file test: a fabricated absolute-local-path line appended to
  the draft entry source made the stage script exit 1 at the pre-sed
  if-grep leftover test; entry restored, restage passed (counts above).
- Offline validator: `scripts/check_finding.py --offline` exit 0.
  Internal dedup CLEAR (0 matches / 951 findings), viewer schema CLEAR
  (2 series, 36 points), code & calculations CLEAR (19 files, 255 KB),
  external catalogues SKIPPED (offline). First run failed only on an
  unquoted colon in short_description (YAML); quoted and revalidated.
- Figure viewed by the agent (fig_main.png): locus, growth curves and
  stamp montage legible and as captioned (one layout respacing).

## Result summary
- Capped sample: SPIKE 60 -> auto 44 PASS_PSF / 16 FAIL_OTHER (DQ-saturated
  dominated) / 0 FAIL_CR; visual PASS 22. CONTROL 49/60 PASS_PSF.
- Dispositions of 22 visual passers: 21 KNOWN Gaia stars, 1 UNKNOWN
  (rid 54991, no Gaia DR3/DR4 <5as, no SIMBAD <30as; PSF-shaped point in
  the single snapshot only — no flare/variability claim).
- Planted gate PASS (PSF 200/200, CR 0/200 under A1); headline eligible.
- Draft id: roman-1026-single-exposure-spike-census-limits (claim_type
  candidate). Coordinator: review, run live validator, publish if accepted.
  No git/PR by this agent.
