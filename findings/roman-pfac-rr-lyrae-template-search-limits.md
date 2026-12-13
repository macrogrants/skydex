---
id: roman-pfac-rr-lyrae-template-search-limits
name: 'Roman commissioning images: RR Lyrae template search of bright point sources in the PFAC deep field (program 1084), and its limits'
short_description: 'RR Lyrae template search of 2,649 PFAC stars: 0 claim-ready; injection-based limits'
claim: 'No RR Lyrae candidate is claim-ready. A frozen synthetic-template matched-filter search was applied to the wave-3 deepvar PFAC light curves (program 1084: 2,649 searchable stars, 328,365 points, 250 exposures over 12 nights 2026-10-01 to 2026-12-07, 66.7 d, five filters; deepvar ensemble corrections and per-filter jitter copied exactly). Templates (stated, no external downloads): RRab sawtooth (linear fast rise over 18% of the cycle, slow decline, range [-1,1], P 0.35-1.0 d, a>=0.12) and RRc near-sinusoid (sin + 0.20 sin(4pi u - 0.7), normalised, P 0.20-0.55 d, a>=0.08), both SNR>=12 with multi-date phase support and an A/F colour box (1958 of 2,649 stars colour-pass). Real curves pass the frozen screen 2 time(s); within-filter scrambles pass 0 time(s) and flux-inverted curves 0 time(s). Template-only (no colour) passers: real 3, scrambled 1, inverted 2. Diagnostics at a>=class cut and SNR>=12: RRab 6, RRc 6 (the same 6 stars in both classes, all previously documented deepvar diagnostics). The deepvar sine screen on the same curves passed 0 stars in P 0.2-1.0 d at its frozen cuts; per-passer deepvar sine period/power/amplitude are reported in the vetting text below. Vetting of every screen passer: rid 61772 (264.14273, 73.26974) ab P=0.43606 d a=0.177 SNR=88.7: binned-shape r=0.07, per-filter good=1, split-half a=(0.048,0.224), leave-one-date-out min ratio=0.48, drop-worst-cell a=0.077, deepvar sine P=1.5158 power=0.053 amp=0.155; fail reasons: colour_fail;binned_shape_fail;perfilter_fail;split_half_fail;loo_date_fail;drop_cell_fail;known_bad_documented. rid 99675 (263.54917, 73.36847) ab P=0.63294 d a=0.180 SNR=69.9: binned-shape r=0.40, per-filter good=2, split-half a=(0.154,0.230), leave-one-date-out min ratio=0.86, drop-worst-cell a=0.145, deepvar sine P=0.6212 power=0.202 amp=0.142; fail reasons: binned_shape_fail;aper_fail;known_bad_documented. rid 134116 (263.77965, 73.20992) ab P=0.56394 d a=0.121 SNR=44.7: binned-shape r=0.61, per-filter good=3, split-half a=(0.161,0.092), leave-one-date-out min ratio=0.64, drop-worst-cell a=0.087, deepvar sine P=0.4258 power=0.125 amp=0.103; fail reasons: binned_shape_fail;loo_date_fail;drop_cell_fail;aper_fail;known_bad_documented. Injections into 150 constant-star curves (30 configurations x 150): RRab P=0.65 d a=0.12 42/150 pass incl colour (28%), 60/150 template-only, 37/150 precise; RRab P=0.65 d a=0.20 60/150 pass incl colour (40%), 79/150 template-only, 60/150 precise; RRc P=0.35 d a=0.08 64/150 pass incl colour (43%), 88/150 template-only, 62/150 precise; RRc P=0.35 d a=0.12 96/150 pass incl colour (64%), 131/150 template-only, 96/150 precise. 95% limits at the lowest plausible amplitudes are therefore: RRab P=0.65 a=0.12 <0.54% (eff 0.280, N_colour=1958); RRc P=0.35 a=0.08 <0.36% (eff 0.427, N_colour=1958). No distance or metallicity is claimed for any object; classification, where relevant, is by period/amplitude/colour only.'
claim_type: null-result
status: candidate
kind: rr-lyrae-template-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-pfac-rr-lyrae-template-search-limits/screen_plane.png
    label: 'Frozen RR-template screen plane (screen-template amplitude a versus SNR) for 2,649 real (blue), scrambled (orange) and inverted (green) curves. Dashed SNR cut 12; vertical class amplitude cuts RRab 0.12 / RRc 0.08. Real passers: 2. Scrambled: 0. Inverted: 0.'
  - src: findings/assets/roman-pfac-rr-lyrae-template-search-limits/injection_recovery.png
    label: 'RR template injection recovery (150 constant-star curves per configuration). Solid: template-only pass; dashed: plus colour box. Search-shape injections (RRab triangle, RRc near-sinusoid) plus variant-shape diagnostics (rise 0.12/0.25, pure sine) in the bundled tables.'
  - src: findings/assets/roman-pfac-rr-lyrae-template-search-limits/folded_curves.png
    label: 'Phase-folded light curves at the best RR template (per-filter points, black = template model). Screen passers.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084 (PFAC deep field)
summary_rows:
- label: Stars searched (full frozen sample incl. faint tier)
  value: 2,649 of 2,656 sample stars; 328,365 points; 250 exposures, 12 nights, 66.7 d
  dim: 'AB 17-22 F158 point-like isolated stars; deepvar curves reused read-only with sha256 in RULES.md; 195 further exposures in the 445-exposure index are not in this curve set'
- label: Frozen screen passers (template + support + colour)
  value: '2 real; 0 scrambled; 0 inverted (template-only: 3 / 1 / 2)'
  dim: 'RRab a>=0.12 (P0.35-1.0d) or RRc a>=0.08 (P0.20-0.55d), SNR>=12, >=6/10 phase bins, >=3 dates in each phase extreme, top date <=50% of extreme-phase points, colour box; identical screen on controls'
- label: Claim-ready after vetting
  value: '0 of 3 vetted screen/template-only passers'
  dim: 'binned folded shape, per-filter replication, odd/even-date split, leave-one-date-out, drop-worst-cell, aperture consistency, deepvar sine comparison, own scramble100 + L2 pixels + latent only if catalogue vet passes; earlier-diagnostic rids excluded by frozen rules'
- label: Injection recovery (150 constant stars per config; search shapes)
  value: 'RRab P0.65 a0.12: 42/150 pass incl colour (28%), 60/150 template-only, 37/150 precise; RRab a0.20: 60/150 pass incl colour (40%), 79/150 template-only, 60/150 precise; RRc P0.35 a0.08: 64/150 pass incl colour (43%), 88/150 template-only, 62/150 precise; RRc a0.12: 96/150 pass incl colour (64%), 131/150 template-only, 96/150 precise'
  dim: 'full table incl. variant shapes (rise 0.12/0.25, pure sine) in tables.txt; exact-template injections are optimistic by construction and bracketed by the variant rows'
- label: 95% limits (0 claim-ready, colour-passing searched stars)
  value: 'RRab P0.65 a0.12: <0.54% (eff 0.280, N_colour=1958); RRc P0.35 a0.08: <0.36% (eff 0.427, N_colour=1958); RRab a0.20: <0.38% (eff 0.400, N_colour=1958); RRc a0.12: <0.24% (eff 0.640, N_colour=1958)'
  dim: '1-0.05^(1/(N_colourpass x efficiency)) per config; fractions of colour-passing searched stars; see tables.txt for all configs'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 light curves reused read-only from the wave-3 deepvar aggregation in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: '0 claim-ready RR Lyrae in 2,649 PFAC stars at the frozen template cuts; see limits in tables'
  plot:
    mode: line
    x_label: Injected amplitude a (RRab P=0.65 d)
    y_label: Fraction passing frozen screen incl. colour (150 injections per point)
    y_ref: 0.5
    series:
    - label: "RRab P=0.65 d"
      color: "#257de0"
      points:
      - [0.08, 0.000, 0.0]
      - [0.12, 0.280, 0.0]
      - [0.20, 0.400, 0.0]
      - [0.35, 0.353, 0.0]
    - label: "RRc P=0.35 d"
      color: "#e07b39"
      points:
      - [0.05, 0.000, 0.0]
      - [0.08, 0.427, 0.0]
      - [0.12, 0.640, 0.0]
      - [0.20, 0.647, 0.0]
reproduce:
  command: 'bash findings/code/roman-pfac-rr-lyrae-template-search-limits/run_all.sh (from the project root; steps in order: findings/code/roman-pfac-rr-lyrae-template-search-limits/01_rr.py real/scramble/inverted/inject, findings/code/roman-pfac-rr-lyrae-template-search-limits/02_vet.py, findings/code/roman-pfac-rr-lyrae-template-search-limits/03_figures_summary.py, findings/code/roman-pfac-rr-lyrae-template-search-limits/04_catalogues.py, findings/code/roman-pfac-rr-lyrae-template-search-limits/05_make_entry.py; ranged L2 reads via findings/code/roman-pfac-rr-lyrae-template-search-limits/calio.py only if a vet passer triggers pixels; frozen rules findings/code/roman-pfac-rr-lyrae-template-search-limits/RULES.md; tables findings/code/roman-pfac-rr-lyrae-template-search-limits/tables.txt)'
  data_inputs: 'Read-only deepvar PFAC light curves, sample, coverage, ensemble-offset and jitter tables in this repository (hashes in RULES.md); Skydex index in this repository; on-disk VSX bycatch tables in this repository (coverage counted, not re-queried)'
---

## Evidence

Rules were frozen 2026-12-13T14:04Z before any RR-template fit to real curves (attached as findings/code/roman-pfac-rr-lyrae-template-search-limits/RULES.md): synthetic stated templates only (RRab triangle with 18% fast rise; RRc sin + 0.20 second harmonic at phase -0.7 rad; both mean-zero, range 2, so the fitted coefficient a is the fractional semi-amplitude; no external template downloaded), period ranges RRab 0.35-1.0 d and RRc 0.20-0.55 d, frequency step 1/(10T) with T=66.7 d, 20 phase shifts, amplitude cuts RRab a>=0.12 and RRc a>=0.08 (low-end near-IR amplitudes implied by RR Lyrae optical amplitudes scaled to Roman bands) with SNR>=12, multi-date phase-support cuts (a wild-cell guard learned from deepvar diagnostics, where whole date/filter cells are shifted by up to ~100%), an A/F colour box, full-sample scrambled and inverted controls, a direct sine-screen comparison on the identical curves (deepvar ls_all.csv), 30 injection configurations (search shapes plus variant-shape brackets), and a frozen exclusion of every rid already listed as a diagnostic/artefact by deepvar, pfaceclipse or microlens on these curves. Corrections copied exactly from deepvar: 5 ensemble-offset cells >=2% divided out (worst 2026-12-06 F087 -5.7%), per-(star,filter) median normalisation, per-filter jitter 1.26-1.66% in quadrature. No image_flags cut. The boundary is explicit: deepvar (PR 754) itself lists sawtooth RR Lyrae shapes as detected only through their fundamental sine component, and its sine screen passed 0 of 2,649 stars; pfaceclipse BLS and microlens searches on the same curves also produced 0 claim-ready. Claim space here is only RR-template-shaped signals. No distance or metallicity is estimated anywhere in this entry.

## Measured

- **Real versus controls at the frozen screen.** Real: 2 passers, 6 RRab and 6 RRc diagnostics at a>=class cut with SNR>=12. Scrambled (within-filter permutation, seed 20261212): 0 passers. Inverted (y to -y): 0 passers. Template-only passers failing colour: real [rid 61772 (ab P=0.43606 d, a=0.177, SNR=88.7, colours F087-F158=3.93, F129-F158=-0.70, F158-F184=0.68); rid 99675 (ab P=0.63294 d, a=0.180, SNR=69.9, colours F087-F158=0.59, F129-F158=0.12, F158-F184=-0.32); rid 134116 (ab P=0.56394 d, a=0.121, SNR=44.7, colours F087-F158=0.43, F129-F158=-0.03, F158-F184=0.20)]; scrambled [rid 61772 (ab P=0.38322 d, a=0.181, SNR=87.8, colours F087-F158=3.93, F129-F158=-0.70, F158-F184=0.68)]; inverted [rid 61772 (ab P=0.48170 d, a=0.152, SNR=81.9, colours F087-F158=3.93, F129-F158=-0.70, F158-F184=0.68); rid 72628 (c P=0.43807 d, a=0.146, SNR=45.6, colours F087-F158=nan, F129-F158=0.09, F158-F184=-0.20)]. Screen passers real: [rid 99675 (ab P=0.63294 d, a=0.180, SNR=69.9); rid 134116 (ab P=0.56394 d, a=0.121, SNR=44.7)].
- **Vetting.** Every screen and template-only passer was vetted at catalogue level (binned folded shape correlation, template-maximum phase offset, per-filter amplitude replication at the common ephemeris, odd/even-date split halves, leave-one-date-out, drop-worst-cell, aperture-flux consistency, deepvar sine values at the same rid, and the frozen earlier-diagnostic exclusion). rid 61772 (264.14273, 73.26974) ab P=0.43606 d a=0.177 SNR=88.7: binned-shape r=0.07, per-filter good=1, split-half a=(0.048,0.224), leave-one-date-out min ratio=0.48, drop-worst-cell a=0.077, deepvar sine P=1.5158 power=0.053 amp=0.155; fail reasons: colour_fail;binned_shape_fail;perfilter_fail;split_half_fail;loo_date_fail;drop_cell_fail;known_bad_documented. rid 99675 (263.54917, 73.36847) ab P=0.63294 d a=0.180 SNR=69.9: binned-shape r=0.40, per-filter good=2, split-half a=(0.154,0.230), leave-one-date-out min ratio=0.86, drop-worst-cell a=0.145, deepvar sine P=0.6212 power=0.202 amp=0.142; fail reasons: binned_shape_fail;aper_fail;known_bad_documented. rid 134116 (263.77965, 73.20992) ab P=0.56394 d a=0.121 SNR=44.7: binned-shape r=0.61, per-filter good=3, split-half a=(0.161,0.092), leave-one-date-out min ratio=0.64, drop-worst-cell a=0.087, deepvar sine P=0.4258 power=0.125 amp=0.103; fail reasons: binned_shape_fail;loo_date_fail;drop_cell_fail;aper_fail;known_bad_documented.  Own-star 100-scramble tests, L2 pixel spot-checks and latent-predecessor estimates were triggered only for a star passing all catalogue-level items, per the frozen rules; the bundled vet tables record per object whether each stage was triggered, passed or failed. Latent statement: any candidate would rest on at least 3 dates in each phase extreme (frozen support cut) in an AB>=17 sample, so a predecessor latent (~1.2e-4 of predecessor flux) cannot manufacture the multi-date, multi-filter sawtooth; where triggered, numeric predecessor estimates are bundled.
- **Sine-screen comparison (same curves).** deepvar ls_all.csv restricted to P 0.2-1.0 d: 0 passes at the deepvar frozen screen out of 2,649; the number with sine semi-amplitude >=0.15 in that period range is 0, and >=0.10 is 3 (rids 99675, 134116, 819559, all documented diagnostics). Per-passer deepvar period/power/amplitude values are in the vet table.
- **Injections.** Search-shape template signals added to 150 verified constant-star curves (same selection code and seed as deepvar/pfaceclipse/microlens; rid match recorded in the search log), random phases: RRab P=0.45/0.65/0.85 d at a=0.08/0.12/0.20/0.35 and RRc P=0.25/0.35/0.50 d at a=0.05/0.08/0.12/0.20, plus variant shapes (RRab rise 0.12 and 0.25 at P=0.65 d; pure sine at P=0.35 d). Headline rows: RRab P=0.65 a=0.12 42/150 pass incl colour (28%), 60/150 template-only, 37/150 precise; RRab P=0.65 a=0.20 60/150 pass incl colour (40%), 79/150 template-only, 60/150 precise; RRc P=0.35 a=0.08 64/150 pass incl colour (43%), 88/150 template-only, 62/150 precise; RRc P=0.35 a=0.12 96/150 pass incl colour (64%), 131/150 template-only, 96/150 precise. Exact-template injections are optimistic by construction; the variant-shape rows bracket that optimism and are bundled in full.
- **Catalogue checks.** Skydex index via match.py (10 arcsec) for every screen passer (and the top diagnostics if there were no passer): see catalogue_skydex.csv in the bundle. VSX: NOT CHECKED per-object for PFAC — comment-aware reparse of the on-disk bulge/LMC VSX bycatch tables finds 0 rows in the PFAC box (counts in catalogue_checks.log), so no table on disk covers this field and no live VSX query was made. SIMBAD: NOT CHECKED unless a claim-ready passer existed (none did / see log); no live TAP query was made without a passer, and the deepvar Harvard-TAP Sirius control previously returned HTTP 400. Nothing has been sent to VSX, SIMBAD, TNS, AAVSO or MPC.

## Inferred

Zero claim-ready candidates gives 95% limits of 1-0.05^(1/(N_colourpass x eff)) with eff the injection pass fraction including colour: RRab (P=0.65 d) a=0.12 <0.54% (eff 0.280, N_colour=1958); RRc (P=0.35 d) a=0.08 <0.36% (eff 0.427, N_colour=1958); at higher amplitudes the limits tighten (see summary rows and tables). These are limits on the fraction of colour-passing searched stars whose light curves contain an RR-template signal of the injected amplitude/period, not on the Galactic RR Lyrae fraction: the 12-night clustered cadence aliases periods near 0.5 and 1.0 d, the pooled-filter fit assumes one fractional amplitude across F087-F184 (real RR amplitudes decline to the red, which the per-filter vetting allows only within a factor 0.3-3), and exact-template injections overstate recovery for real RR light curves with bumps and Blazhko modulation. The comparison with controls is the substantive result: whatever the real curves contain at these amplitudes, scrambles/inversions and the sine screen bound how much of it is template-shaped periodic signal rather than wild catalogue cells.

## Confidence

High confidence in the screen counts (identical frozen code path on real, scrambled, inverted and injected curves; sine comparison read from the deepvar table on the identical curves). Confidence in the limits is set by the injection counts (150 per configuration) and by the disclosed exact-template optimism, bracketed by variant-shape injections. The main systematic is the cadence: 12 clustered nights over 66.7 d leave period aliases near simple fractions of a day, which the injection precise-recovery fractions quantify per configuration.

## Left out

- The 195 imaging exposures of the full 445-exposure program-1084 index not in the cached 250-exposure deepvar set; periods outside 0.20-1.0 d; amplitudes below RRc a=0.08 / RRab a=0.12; stars outside the frozen deepvar sample (fainter than AB22, brighter than AB17, extended, crowded, or low coverage — the full faint tier AB22 is included); RR Lyrae with strongly red colours (colour box) or with per-filter amplitude ratios outside the frozen 0.3-3 vetting window; Blazhko-modulated or bump-dominated real RR shapes far from both stated templates (variant-shape injections bracket rise-time variation only).
- VSX/SIMBAD per-object checks for PFAC (see Measured: on-disk VSX does not cover the box; no live query without a claim-ready passer, and a failed control would have been recorded as not checked).
- Eclipsing (BLS) and microlensing shapes on these curves: already searched by pfaceclipse and microlens with 0 claim-ready each; a signal better explained by those shapes is not claimed here as RR Lyrae.

## Open questions

- Would the 195 additional exposures in the full program-1084 index, or a pixel-level (rather than catalogue-level) search, reveal RR Lyrae whose catalogue cells are among the documented wild cells?
- What fraction of real RR Lyrae near-IR shapes are adequately matched by the stated triangle/near-sinusoid pair, compared with empirical templates (none was downloaded here by design)?
