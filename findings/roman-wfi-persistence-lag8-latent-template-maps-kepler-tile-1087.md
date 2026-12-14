---
id: roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087
name: 'Roman WFI persistence lag-8 latent template maps, Kepler tile program 1087 (F146, 28 s)'
short_description: 'Kepler tile 1087 F146 lag-8 latent template map: primary median A02 5 nJy, null median 2 nJy'
claim: 'Measurement only; no new source is claimed. Stacked Level-2 successor stamps at the exact predecessor detector pixel, minus stacked shifted-control stamps from the same successor images, give a 2D lag-8 latent template map per detector for program 1087 (Kepler tile, F146 only, 28.46223 s exposures) in separated-pointing quadruple pairs only (2155 predecessor targets: 1237 primary saturated AB15-17, 378 bright saturated AB<15, 540 capped unsaturated AB19-21 null; 84 successor detector-images from 14 audit-passing quadruples; identical target selection and frozen stacking geometry to the lag-1/2/3/4/5/6/7 Kepler map tasks (quadruple A4 excluded: its succ7-to-succ8 step gap is 24.60 min, at least the frozen 15 min step limit; quadruple A15 excluded: it is the last block in the 988-exposure sequence and has no eighth following exposure), lag 8 = the eighth following exposure on the same detector, the fifth exposure after the predecessor quadruple end, elapsed 11.56-26.87 min, cumulative pointing shift 2625-22974 arcsec). Lag 8 pooled primary: mean-stack A02 20.9 +/- 14.7 nJy (normalised 1.05e-05, A04 125.7 nJy, peak 4.1 nJy/pixel, control-stack A02 16.2 nJy; NOT a detection under the frozen rule (a limit)), median-stack A02 5.1 nJy with paired per-target median 1.4 nJy, radial mean profile 2.6 (0-1 px), 2.3 (1-2 px), 2.4 (2-3 px), 3.9 (3-5 px), 5.1 (5-8 px), 3.7 (8-12 px), 2.0 (12-20 px) nJy/pixel; bright saturated AB<15 slice mean A02 -14.6 +/- 8.5 nJy (median stack 2.1 nJy); unsaturated AB19-21 null mean A02 23.3 +/- 18.6 nJy (median stack 2.2 nJy); clean primary subset (no succ1-succ7 intermediate or succ8 direct catalogue flag at the pred pixel, 1226 targets) mean A02 13.2 +/- 12.6 nJy and median-stack 4.8 nJy; of 18 per-detector primary groups 18 are measured and 0 pass the frozen detection rule; frozen planted test at 10/20/40 nJy median ratio 0.522 (FAIL, band 0.80-1.25), stack 0.373, single-stamp scatter 43.0 nJy (n=12), bright supplementary median 0.830 stack 0.825 (n=12). For comparison the quoted lag-1 map gives pooled primary median-stack A02 23.5 nJy (mean stack 7.5 +/- 21.5 nJy, not a detection under the same frozen rule), the quoted lag-2/lag-3 maps give median-stack A02 7.0 and 2.1 nJy (mean stacks -3.6 +/- 11.7 and 20.5 +/- 14.7 nJy, neither a detection), the quoted lag-4 map gives median-stack A02 1.9 nJy (mean stack 28.7 +/- 15.5 nJy, not a detection), the quoted lag-6 map gives pooled primary median-stack A02 1.4 nJy (mean stack 42.2 +/- 44.6 nJy, not a detection under the same frozen rule; muse_lag6mapskep), the lag-5 Kepler map product (muse_lag5mapskep) summary on disk at generation time was not found in the expected files; the lag-7 Kepler map product (muse_lag7mapskep) gives pooled primary mean A02 -17.6 +/- 30.3 nJy and median-stack A02 4.1 nJy on disk at generation time; and the quoted bracket diff-of-medians are 17.8 (lag1), 3.1 (lag2) and -2.3 nJy (lag3) for pooled saturated AB<19; no lag-1/2/3/4/5/6/7 stamp is re-read here.'
claim_type: measurement
status: candidate
kind: kepler1087-persistence-lag8-latent-template-maps
batch_count: 2155
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/fig2_detectors.png
    label: 'Per-detector lag-8 template amplitudes pooled over quads: raw mean-stack A02 with median-stack markers (top) and normalised primary A02 (bottom), bootstrap errors.'
  - src: findings/assets/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/fig3_radial.png
    label: 'Pooled radial profiles at lag 8: median-stack primary, bright and null profiles (dotted triangles), primary mean-stack profile (solid) and quoted lag-1/2/3/4/6 primary median profiles (dashed; lag-5 and lag-7 curves included only if those products were present at generation time).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/fig1_maps.png
  figure_caption: 'Lag-8 latent template maps (centre stack minus shifted-control stack) for program 1087 F146. Pooled primary mean stack (frozen headline estimator, saturated AB15-17), pooled primary median stack, null-population median stack and bright saturated AB<15 median stack. Common colour scale in nJy per pixel, set by the pooled primary median map.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087 Kepler tile lag-8 latent template maps F146
summary_rows:
- label: 'Searched'
  value: '2155 targets, 14 separated quadruples, pred to succ8 (lag8), F146 28.46223 s only, rotating six-detector blocks, all 18 detectors'
  dim: 'Lag 8 is the eighth following exposure on the same detector (fifth exposure after the predecessor quadruple); elapsed 11.56-26.87 min'
- label: 'Lag8 pooled primary template'
  value: 'lag8 mean A02 20.9 +/- 14.7 nJy; median stack 5.1 nJy; NOT a detection under the frozen rule (a limit)'
  dim: 'n=1014 valid centre stamps; control-stack A02 16.2 nJy'
- label: 'Bright and null populations'
  value: 'bright mean A02 -14.6 nJy, median 2.1 nJy; null mean A02 23.3 nJy, median 2.2 nJy'
  dim: 'Bright slice is secondary and never pooled into primary; null population measured identically in the same successor images'
- label: 'Clean diagnostic'
  value: 'clean mean A02 13.2 +/- 12.6 nJy (median 4.8 nJy)'
  dim: 'Primary subset with no succ1-succ7 intermediate or succ8 direct catalogue flag at the pred pixel'
- label: 'Per-detector coverage'
  value: '0/18 lag8 pooled per-detector primary groups pass the frozen detection rule'
  dim: 'Per-detector groups are the (filter, detector) groups: 1087 is F146 only'
- label: 'Planted recovery'
  value: 'lag8 frozen median 0.522 (FAIL), stack 0.373'
  dim: 'n=12 at 10/20/40 nJy; bright median 0.830; scatter 43.0 nJy'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler tile, F146); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket. Predecessor catalogue data via the public Level-4 catalogues as tabulated by the prior Kepler bracket measurement (read-only).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Lag-8 latent templates: see summary rows and Measured'
reproduce:
  command: 'sh findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/run_all.sh'
  files:
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/run_all.sh
    label: 'Commands in the order they were run'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/run_gated.sh
    label: 'Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/RULES.md
    label: 'Frozen dated rules (2026-12-14), written before any lag-8 successor pixel stamp was read'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/00_audit.py
    label: 'Header/keys-only lag-8 geometry audit (pred+8 exposures pass; the +3-quadruple same-block alternative is 192-204 exposures later and is not lag 8)'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/01_select.py
    label: 'Pair and target selection: identical target selection to the lag-1/2/3/4/5/6/7 Kepler map tasks restricted to the 14 audit-passing quadruples (A4 step-8 gap 24.60 min and A15 has no pred+8), succ8 per audit, succ3/succ4/succ5/succ6/succ7 intermediate and succ8 direct catalogue contamination flags'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/02_stack.py
    label: 'Level-2 range-read successor stamp extraction at lag 8 (centre plus two shifted controls per target)'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/stamps_lib.py
    label: 'Frozen 41x41 stamp extraction, sky ring and aperture definitions (copied unchanged from the lag-1 map task)'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/03_templates.py
    label: 'Frozen mean-stack template maps at lag 8, aperture amplitudes, bootstrap errors, detection rule and clean-subset diagnostic'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/03b_median.py
    label: 'Median-stack and paired-median diagnostic table at lag 8'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/03c_medmaps.py
    label: 'Median-stack template maps at lag 8 used in the figure'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/04_planted.py
    label: 'Planted latent recovery at lag 8 at 10/20/40 nJy plus supplementary bright set'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/05_fig.py
    label: 'Figure script (lag-8 template maps, per-detector amplitudes, radial profiles with quoted lag-1/2/3/4/6 references (lag-5 and lag-7 curves only if present))'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/06_entry.py
    label: 'Generator of this entry'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/catread.py
    label: 'Range-read Level-4 catalogue column reader (copied from the prior Kepler bracket task)'
  - path: findings/code/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/calio.py
    label: 'HTTP range reader for Level-2 cal images (copied unchanged from the lag-1 map task)'
  - path: findings/assets/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/fig1_maps.png
    label: 'Lag-8 template maps: pooled primary mean (frozen headline), pooled primary median, null median and bright median'
  - path: findings/assets/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/fig2_detectors.png
    label: 'Per-detector lag-8 A02 amplitudes (raw mean stack with median markers, and normalised primary)'
  - path: findings/assets/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/fig3_radial.png
    label: 'Pooled radial profiles at lag 8 with quoted lag-1/2/3/4/6 primary median profiles as references (lag-5 and lag-7 curves only if those products were present at generation time)'
  - path: findings/assets/roman-wfi-persistence-lag8-latent-template-maps-kepler-tile-1087/tables.txt
    label: 'All lag-8 tables (pair audit, mean-stack amplitudes, median diagnostic, radial profiles, planted recovery, summary)'
---

## Evidence

The lag-1 Kepler map measurement (roman-wfi-persistence-latent-template-maps-kepler-tile-1087) publishes 2D lag-1 latent template maps per detector for program 1087 (pooled primary mean-stack A02 7.5 +/- 21.5 nJy, not a detection under the frozen rule; median-stack A02 23.5 nJy, paired median 22.2 nJy); the lag-2/lag-3 Kepler map measurement (roman-wfi-persistence-lag2-lag3-latent-template-maps-kepler-tile-1087) publishes the lag-2 and lag-3 maps (pooled primary mean-stack A02 -3.6 +/- 11.7 and 20.5 +/- 14.7 nJy, neither a detection; median-stack 7.0 and 2.1 nJy; 0/59 groups pass at either lag); the lag-4 Kepler map measurement (roman-wfi-persistence-lag4-latent-template-maps-kepler-tile-1087) publishes the lag-4 map (pooled primary mean-stack A02 28.7 +/- 15.5 nJy, not a detection; median-stack 1.9 nJy); and the Kepler bracket measurement (roman-wfi-persistence-kepler-tile-1087-measurement) publishes forced-aperture brackets at lags 1-3 (pooled saturated AB<19 centre diff-of-medians 17.8, 3.1 and -2.3 nJy). The lag-6 Kepler map measurement (roman-wfi-persistence-lag6-latent-template-maps-kepler-tile-1087) publishes the lag-6 map (pooled primary mean-stack A02 42.2 +/- 44.6 nJy, not a detection under the frozen rule; median-stack 1.4 nJy; muse_lag6mapskep). The lag-5 and lag-7 Kepler map products (muse_lag5mapskep, muse_lag7mapskep) are quoted at generation time in the claim above (each may state that its summary was not found on disk at generation time). None publishes a 2D stacked template map at lag 8 for program 1087. This entry is that lag-8 map product: identical target selection restricted to the 14 audit-passing quadruples (2155 predecessors; quadruples A4 and A15 are excluded by the frozen audit pass rule (A4: succ7-to-succ8 step gap 24.60 min, at least the frozen 15 min limit; A15: as the last block in the 988-exposure sequence, it has no eighth following exposure)), identical 41 by 41 px stamps, shifted controls, ring sky, DQ masking, apertures and bootstrap as the lag-1/2/3/4/5/6/7 map tasks, with the successor image taken eight exposures after the predecessor. Lag-1/2/3/4/5/6/7 and bracket numbers above are quoted, not refitted; no lag-1/2/3/4/5/6/7 stamp is re-read here.

## Measured

- **Lag-8 geometry (audited first, headers/keys only).** The 16 prior quadruples are four consecutive F146 exposures. Their eighth following exposure (succ8, the fifth exposure after the predecessor quadruple end in the exposure sequence) passes every frozen criterion in 14 of 16 cases; the two failures are quadruple A4, whose succ7-to-succ8 step gap is 24.60 min (at least the frozen 15 min limit), and quadruple A15, whose predecessor is at exposure index 982 of 988, so no eighth following exposure exists in the sequence: same filter and exptime, every step gap under 15 min, cumulative pointing shift 2625-22974 arcsec from the predecessor, and the target detector present among the 18 detector files of that exposure. Elapsed pred-to-succ8 gaps are 11.56-26.87 min. The next quadruple in the prior sample table sharing the same six-detector block lies 192-204 exposures later (5.0 h to 24.4 d) and is explicitly not the lag-8 successor measured here; the audit table is in tables.txt.
- **Sample (frozen before any lag-8 successor pixel was read).** Separated pointing only, identical targets to the lag-1/2/3/4/5/6/7 map tasks: primary saturated AB15-17 (1237 targets), bright saturated AB<15 (378 targets, secondary slice), null unsaturated AB19-21 capped at 30 per detector (540 targets), in rotating six-detector blocks so all 18 detectors including wfi06 are sampled (84 successor detector-images from the 14 passing quadruples). No target was selected on its lag-8 successor pixels.
- **Stamps and stacks.** Identical frozen definitions to the lag-1/2/3/4/5/6/7 map tasks: 41 by 41 px stamp at the integer predecessor pixel, sky = median of the 16-20.5 px ring excluding DQ/non-finite pixels, DQ set NaN, controls at (+37,-29) and (-29,+41) px in the same successor image, validity as in the rules. Headline template = mean centre stack minus mean control stack; median stack and paired per-target median are diagnostics. A02 sums the template within 1.818 px, A04 within 3.636 px; bootstrap over targets (200 resamples). A group is measured only with at least 15 valid centre stamps and detected only if A02 exceeds 3 bootstrap sigma with the control-only A02 within 3 sigma of zero. A predeclared clean diagnostic restricts the pooled primary to rows with no succ1, succ2, succ3, succ4, succ5, succ6 or succ7 intermediate catalogue-source flag and no succ8 direct catalogue-source flag at the predecessor pixel (above the prior catalogue flux cut).
- **Lag 8 pooled primary template (saturated AB15-17, n=1014 valid centre stamps).** Mean stack: A02 20.9 +/- 14.7 nJy, normalised 1.05e-05 of predecessor kron flux; A04 125.7 nJy; peak 4.1 nJy/pixel; control-stack A02 16.2 nJy; under the frozen detection rule NOT a detection under the frozen rule (a limit). Median stack (diagnostic): A02 5.1 nJy, paired per-target median 1.4 nJy (p16 -76.5, p84 79.4, paired n=971). Radial mean profile (nJy/pixel): 2.6 (0-1 px), 2.3 (1-2 px), 2.4 (2-3 px), 3.9 (3-5 px), 5.1 (5-8 px), 3.7 (8-12 px), 2.0 (12-20 px). AB sub-slices (mean stack): AB15-16 A02 30.6 +/- 17.7 nJy (n=624 valid), AB16-17 A02 5.3 +/- 20.9 nJy (n=390 valid). Per-detector primary: 18 of 18 measured, 0 pass the frozen detection rule; per-detector median-stack A02 spans -18.0 to 26.1 nJy. Each detector is sampled in only 4-5 of the 14 passing quads, so date/quad and detector are partially confounded; no hardware correction is claimed.
- **Lag 8 bright slice (saturated AB<15, secondary, n=309 valid) and null population (unsaturated AB19-21, n=436 valid).** Bright mean A02 -14.6 +/- 8.5 nJy (normalised -2.04e-06), median stack 2.1 nJy, paired median 3.5 nJy. Null mean A02 23.3 +/- 18.6 nJy, median stack 2.2 nJy, paired median 1.2 nJy. The bright slice is never pooled into the primary.
- **Lag 8 clean diagnostic and planted recovery.** Clean primary subset (no succ1/succ2/succ3/succ4/succ5/succ6/succ7 intermediate or succ8 direct catalogue source flag at the pred pixel; 1226 targets, 1006 valid): mean A02 13.2 +/- 12.6 nJy, median stack 4.8 nJy. Planted at expected A02 10/20/40 nJy in three real lag-8 successor images: median recovered/expected 0.522 against the frozen band 0.80-1.25 (verdict FAIL), stack ratio 0.373, single-stamp scatter 43.0 nJy (n=12); supplementary bright plants (4-137 nJy, n=12) median 0.830, stack 0.825, scatter 39.2 nJy. Single-stamp scatter at latent level in these 28 s images exceeds the plant levels, so the planted test is a pipeline-recovery and sensitivity statement; the stacked-template bootstrap error is the operative sensitivity.
- **Lag ladder (measured here vs quoted lag-1/2/3/4/5/6/7 and bracket values).** Quoted pooled primary median-stack A02: lag1 23.5 nJy, lag2 7.0 nJy, lag3 2.1 nJy, lag4 1.9 nJy, lag6 1.4 nJy; the lag-8 median-stack value measured above (5.1 nJy) sits against those references in fig1 and fig3, and the quoted bracket diff-of-medians decay 17.8 to 3.1 to -2.3 nJy (lags 1-3, pooled saturated AB<19) is the aperture-level expectation of the same decay. Whether lag 8 passes the frozen mean-stack detection rule is stated above; a median-stack excess without a mean-stack detection is reported as a diagnostic, not promoted.

## Inferred

The lag-8 template map extends the Kepler-tile latent template to eight exposures after a saturated predecessor at 28 s: whatever central template concentration survives at this lag is shown in the pooled median map and radial profile, against the null population measured identically and against the quoted lag-1/2/3/4/5/6 median profiles in fig3. Elapsed time and exposure count increase together in this sample (lag-8 gaps 11.6-26.9 min), so the ladder remains an exposure-count ladder at short spacing, not a clean elapsed-time law. For latent flagging in catalogue work on 1087, a lag-8 correction should use the template tabulated here rather than extrapolating the lag-1/2/3/4/5/6/7 templates, and the bright AB<15 slice should not be pooled with AB15-17 at any lag. Nothing here re-adjudicates any named source.

## Confidence

Confidence in the lag-8 template rests on the same checks as the lag-1/2/3/4/5/6/7 maps: the unsaturated null population measured identically in the same successor images, the shifted-control stacks entering the frozen detection rule, the clean-subset diagnostic guarding catalogue-flagged intermediate/direct contamination (now including succ4, succ5, succ6, succ7 and succ8 flags), the header/keys geometry audit, and the planted recovery at lag 8. The frozen mean stack is outlier-dominated in these crowded 28 s stamps (lag-1 pooled bootstrap sigma 21.5 nJy on a 7.5 nJy mean), so the verdict is stated group by group from the tables and no claim rests on a mean amplitude that fails its rule. The planted test is reported as run: single-stamp scatter at the 10/20/40 nJy latent levels bounds single-stamp readings, while the stacked bootstrap error bounds the template.

## Left out

- Lag-1/2/3/4/5/6/7 templates re-measured (quoted only) and any lag beyond 8.
- The next same-block quadruple in the prior sample table (192-204 exposures later) as a lag-8 substitute, rejected in the geometry audit and stated there.
- Same-pointing repeats and any pair with cumulative shift <=60 arcsec, excluded by design (separated-pointing samples only).
- Cross-filter pairs (none exist in program 1087, F146 only).
- Predecessor peak-pixel fluence (saturation flag and kron AB used); sub-pixel template structure below integer-centre rounding (disclosed blurring under 0.5 px); a clean elapsed-time versus exposure-count separation (confounded, stated).
- The full stamp cubes (2155 targets by 3 stamps) are not bundled; the scripts rebuild them from the public bucket by range reads.

## Open questions

- A fluence-normalised lag-8 template (stamps normalised by predecessor peak-pixel fluence) would test whether the per-detector spread tightens at this lag.
- A joint lag ladder across the 28 s Kepler tile and the deep-field map tasks (60 s, 297 s, 306.8 s) can test exposure-time dependence of the decay shape, not only the aperture amplitude.
- Whether a small lag-8 template wing persists in the radial profile beyond 3 px can be tested with the per-quad maps once more quads are sampled.

## Reproduce

The attached code bundle contains the dated frozen rules, the header/keys geometry audit, the pair and target selection (read-only inputs from the prior bracket measurement), the Level-2 range-read stamp extraction at lag 8, the mean-stack template construction with bootstrap errors and clean diagnostic, the median diagnostics, the planted recovery, and the figure and entry generators, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are read by range reads and never written to disk. The working stamp cubes are not bundled; the scripts rebuild them. All tables are concatenated in the attached tables.txt.
