---
id: roman-pfac-rcb-fade-search-limits
name: 'Roman commissioning images: R Coronae Borealis-like irregular fade search of bright point sources in the PFAC deep field (program 1084), and its limits'
short_description: 'RCB-like fade search of 2,649 PFAC stars: 0 claim-ready; two-date fade limits by depth'
claim: 'A frozen irregular-fade screen was applied to the wave-3 deepvar PFAC light curves (program 1084: 2,649 searchable stars, 328,365 points, 250 exposures over 12 nights 2026-10-01 to 2026-12-07, 66.7 d, five filters; deepvar ensemble corrections and per-filter jitter copied exactly, and the 11 deepvar-diagnostic wild (date,filter) cells removed before screening). A deep-fade point is a corrected flux at most 50 per cent of the per-(star,filter) median (y <= -0.50) at >= 8 sigma with jitter-inclusive errors; a passer needs >= 3 such points on >= 2 distinct dates in >= 2 filters with no date above 70 per cent, so single-date drops (the wild-cell signature, 98 further stars with raw deep points failing the multi-date cuts) are diagnostics only. Real curves pass 3 times (rid 819559, 72424, 140568); within-filter time scrambles pass 6 times and flux-inverted curves 0 times, so scattered deep points produce more passers scrambled than real. None is claim-ready: rid 819559 is the documented pfaceclipse/microlens artefact-suspect hard-excluded by the frozen rules (and all 50 of its own scrambles pass); rid 72424 and rid 140568 are tier-W bright stars whose three deep points each are lone points in their (date,filter) cells, in the same three exposures (2026-10-03 F129, 2026-10-10 F106, 2026-10-14 F087), normal in the other filters taken those nights, and all 50 of each star own scrambles pass the frozen screen (p = 1.0) — their whole-PSF pixel dimming in those exposures is real in-image (drop fractions 0.50 and 0.44 versus 0.60 catalogue) and latent-predecessor estimates give 0 fail points, but a dust fade cannot be invisible in the simultaneous filters and present in one exposure of one filter, so they are a single-exposure dip artefact pattern, not RCB fades. Two-date injected fades (150 constant stars per configuration) pass the frozen screen in 42 to 50 per cent at depths 0.50 to 0.90; one-date injected fades pass 0 per cent by construction. Zero claim-ready candidates gives 95 per cent upper limits of <0.25 per cent (all tiers) and <0.79 per cent (tier W, 838 stars) on the fraction of searched stars showing a two-date fade of depth >= 0.50 in the 250-exposure set.'
claim_type: null-result
status: candidate
kind: rcb-fade-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-pfac-rcb-fade-search-limits/screen_plane.png
    label: 'Frozen fade screen plane (deepest drop versus number of deep dates after wild-cell removal) for 2,649 real (blue), scrambled (orange) and inverted (green) curves. Stars with any deep point are shown; the passer region (drop >= 0.50, >= 2 dates, plus >= 3 points in >= 2 filters) contains 3 real, 6 scrambled and 0 inverted stars. Scrambles preserve each star deep points but scatter them across dates, which manufactures multi-date passers — the ensemble false-alarm rate of the screen on this sample.'
  - src: findings/assets/roman-pfac-rcb-fade-search-limits/injection_recovery.png
    label: 'Fade injection recovery (150 constant-star curves per configuration). Two-date fades at depths 0.50/0.75/0.90 pass the frozen screen in 45/50/42 per cent (232 of the 244 misses fail the top-date <= 70 per cent rule because the two chosen nights have very unequal point counts); one-date fades pass 0 per cent by the frozen multi-date rule and are diagnostics only, however deep.'
  - src: findings/assets/roman-pfac-rcb-fade-search-limits/fade_lightcurves.png
    label: 'Normalised light curves (per-filter points, dashed line at the -50 per cent deep-fade threshold) for the 3 real screen passers. rid 72424 and rid 140568: exactly one deep point per night in one filter (2026-10-03 F129, 2026-10-10 F106, 2026-10-14 F087, the same three exposures for both stars) with all other points that night at median light. rid 819559: the documented artefact-suspect with deep points at one repeated detector position on three dates.'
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
- label: Stars searched (frozen sample)
  value: 2,649 of 2,656 deepvar sample stars; 328,365 points; 250 exposures, 12 nights, 66.7 d
  dim: 'AB 17-22 F158 point-like isolated stars; colour tiers by AB087-AB158: W warm 838, M mid-red 1,717, R red 89, B blue 0, unknown 5; magnitude tiers Bright 965, Mid 966, Faint 718'
- label: Frozen screen passers
  value: '3 real (rid 819559, 72424, 140568); 6 scrambled; 0 inverted (of 2,649 each); 101 real stars with >=1 raw deep point, 98 of them diagnostics only'
  dim: 'cuts: y<=-0.50 at >=8 sigma (jitter-inclusive), >=3 points, >=2 dates, >=2 filters, top date <=70%, after removing the 11 listed deepvar wild cells (45 points)'
- label: Claim-ready after vetting
  value: '0 of 3 (rid 819559 hard-deduped documented artefact/suspect; rid 72424 and 140568 fail scramble50 50/50 and are single-exposure dip patterns in 3 shared exposures)'
  dim: 'per-star 50 scrambles, cell-contradiction rule, leave-one-date-out, raw-flux rerun, L2 pixel whole-PSF dimming (pass for 72424/140568), latent predecessors (0 fail points), Skydex/VSX/SIMBAD checks below'
- label: Injection recovery (frozen screen)
  value: 'two-date fades: depth 0.50 45.3%, 0.75 50.0%, 0.90 42.0%; one-date fades 0% (150 constant stars per config)'
  dim: 'all points on the chosen fade date(s) dimmed by (1-depth); 232 of 244 two-date misses fail top-date <=70% (unequal points per chosen night), not depth'
- label: 95% limits (0 claim-ready, searched sample only)
  value: 'two-date depth>=0.50: <0.25% all tiers, <0.79% tier W; depth 0.75: <0.23% / <0.71%; depth 0.90: <0.27% / <0.85%'
  dim: '1-0.05^(1/(N x eff)) with eff the screen injection recovery; tier-W limits reuse the all-tier eff (stated); one-date fades give no finite limit'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 light curves reused read-only from the wave-3 deepvar aggregation in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No claim-ready RCB-like fade in 2,649 PFAC stars; 95% limit <0.25% (two-date, depth>=0.50)
  plot:
    mode: line
    x_label: Injected fade depth (fractional drop, two-date fades)
    y_label: Fraction passing frozen fade screen (150 injections per point)
    y_ref: 0.5
    series:
    - label: "two-date fade, frozen screen"
      color: "#257de0"
      points:
      - [0.50, 0.453, 0.0]
      - [0.75, 0.500, 0.0]
      - [0.90, 0.420, 0.0]
    - label: "one-date fade, frozen screen (diagnostic only by rule F1)"
      color: "#e07b39"
      points:
      - [0.75, 0.0, 0.0]
      - [0.90, 0.0, 0.0]
reproduce:
  command: 'bash findings/code/roman-pfac-rcb-fade-search-limits/run_all.sh (from the project root; steps in order: findings/code/roman-pfac-rcb-fade-search-limits/01_rcb.py real, findings/code/roman-pfac-rcb-fade-search-limits/01_rcb.py scramble, findings/code/roman-pfac-rcb-fade-search-limits/01_rcb.py inverted, findings/code/roman-pfac-rcb-fade-search-limits/01_rcb.py inject, findings/code/roman-pfac-rcb-fade-search-limits/02_vet.py, findings/code/roman-pfac-rcb-fade-search-limits/03_figures_summary.py, findings/code/roman-pfac-rcb-fade-search-limits/04_catalogues.py, findings/code/roman-pfac-rcb-fade-search-limits/05_make_entry.py; ranged L2 reads via findings/code/roman-pfac-rcb-fade-search-limits/calio.py; frozen rules findings/code/roman-pfac-rcb-fade-search-limits/RULES.md; tables findings/code/roman-pfac-rcb-fade-search-limits/tables.txt)'
  data_inputs: 'Read-only deepvar PFAC light curves, sample, coverage, ensemble-offset and jitter tables in this repository (hashes in RULES.md); full 445-exposure program-1084 index for latent predecessors; public Roman bucket L2/L4 via ranged reads for the two non-deduped passers only; Skydex index and on-disk VSX tables in this repository'
---

## Evidence

Rules were frozen 2026-12-12 before any fade screen on real curves (attached as findings/code/roman-pfac-rcb-fade-search-limits/RULES.md): exact deepvar curve set with sha256 (328,365 points, 2,656 stars, 2,649 searchable, re-verified in the run), fade definition (y <= -0.50 at >= 8 sigma with jitter-inclusive errors; passer = >= 3 deep points, >= 2 dates, >= 2 filters, top date <= 70 per cent, after removing the 11 listed (rid,date,filter) wild cells from deepvar vet diagnostics: rid 61772 2026-10-07/f158, 2026-10-14/f087, 2026-12-06/f087; rid 72628 2026-10-10/f158, 2026-10-14/f184, 2026-10-29/f184; rid 99675 2026-10-14/f184, 2026-10-29/f184, 2026-11-06/f184; rid 134116 2026-10-07/f158, 2026-10-10/f158; 45 points), colour tiers from AB087-AB158 (W warm -1.0..0.50, the only claim-ready tier; M 0.50..1.00; R > 1.00; B < -1.00; plus Bright/Mid/Faint AB158 tiers), generic cell-contradiction rule, claim-ready rules (own-scramble50, leave-one-date-out, raw-flux rerun, whole-PSF pixels, latent predecessors, catalogues), hard dedupe of rid 61772/78397/819559/202038, full-sample scrambled and inverted controls, and 750 fade injections. Corrections copied exactly from deepvar: 5 ensemble-offset cells >= 2 per cent divided out (worst 2026-12-06 F087 -5.7 per cent), per-(star,filter) median normalisation, per-filter jitter 1.26-1.66 per cent in quadrature. No image_flags cut. Claim space is only aperiodic deep fades: the deepvar sine search (0 passes) and pfaceclipse BLS search (0 claim-ready) already screened these curves for periodic shapes, and microlens screened for bumps. A post-vetting dated amendment (no cut changed) records that the two non-deduped passers six deep points all lie in the same three exposures as lone points in their cells — reported as a diagnostic pattern alongside the frozen scramble failure that already rejects them.

## Measured

- **Real versus controls at the frozen screen.** Real: 3 passers of 2,649 (rid 819559, 72424, 140568; 101 stars have >= 1 raw deep point, depth tiers 86 at drop 0.50-0.75, 9 at 0.75-0.90, 6 above 0.90; 98 are diagnostics only, most single-date/single-point). Scrambled (within-filter permutation, seed 20261212): 6 passers (rid 18560, 72424, 119148, 134116, 140568, 819559), 101 stars with raw deep points. Inverted (y to -y): 0 passers, 3 stars with raw deep points. The scrambled ensemble out-passing the real data means scattered deep points, not clustered fade epochs, drive the screen: the real passer count is inside the control rate.
- **rid 72424 (RA 263.48437, Dec 73.10504; AB158 17.12 Bright, AB087-AB158 = +0.06 tier W).** Three deep points, one per night in one filter each: 2026-10-03 F129 y = -0.52, 2026-10-10 F106 y = -0.55, 2026-10-14 F087 y = -0.64; each is the only deep point in a 12-point (date,filter) cell whose median is ~0.00, and the other filters taken those nights are at median light (per-filter table in the bundle). All 50 own scrambles pass the frozen screen (p = 1.0) — the frozen claim rule fails her on this alone. Pixels pass: whole-PSF aperture drop fraction 0.504 versus 0.595 catalogue (within the frozen 50 per cent window; apertures 235,302 and 273,765 nJy in dip exposures against 486,450 and 540,447 nJy baseline), per-exposure centroid offsets 0.01-0.02 arcsec (dip-vs-baseline offset vector difference 0.014 arcsec). Latent: 0 fail points, maximum estimated latent 1.7e-5 of the deviation (no bright predecessor within 6 px in most predecessor catalogues). Baseline stable (non-deep MAD 0.014), leave-one-date-out and raw-flux rerun pass, tier W. Skydex: one table-row match at 0.01 arcsec in a PFAC T-dwarf candidate list (position coincidence, not a variable identification).
- **rid 140568 (RA 263.32848, Dec 73.19248; AB158 17.17 Bright, AB087-AB158 = +0.39 tier W).** The same pattern in the same three exposures: 2026-10-03 F129 y = -0.56, 2026-10-10 F106 y = -0.54, 2026-10-14 F087 y = -0.63, each lone in its cell with the night other filters at median. All 50 own scrambles pass (p = 1.0): frozen claim fails. Pixels pass: drop fraction 0.440 versus 0.596 catalogue (within window; 209,877 and 242,852 nJy dip against 367,529 and 441,628 nJy baseline), centroid offset difference 0.010 arcsec. Latent: 0 fail points (no source within 6 px in the predecessor catalogues; recorded as NaN flux with status ok). Baseline, leave-one-date-out, raw-flux and tier-W all pass. No Skydex match within 10 arcsec.
- **Why these two are not RCB fades (measured, not assumed).** The dimming is real in the images of those three exposures, but it is confined to one exposure of one filter per night, at normal light in the other filters taken the same night, and the identical three exposures for both stars. An RCB dust fade lasts weeks to months and dims every filter; it cannot switch on for a single exposure and off for the filters minutes away, three nights running, in two unrelated stars in the same exposures. Combined with the frozen scramble50 failure (all 50 within-filter permutations of each star pass the screen), the frozen rules reject both, and the shared-exposure pattern names the artefact class: single-exposure dips. No new cut was introduced to do this — scramble50 alone decides it under the frozen rules; the pattern is recorded as the diagnosis.
- **rid 819559 (RA 265.28917, Dec 73.28851; AB158 21.28 Faint, tier W by 0.0002 in colour).** Twelve deep points on 2026-10-14, 2026-10-29 and 2026-11-06 (deepest y = -0.92), all 50 own scrambles pass, and the rid is hard-deduped by the frozen rules as the documented pfaceclipse/microlens artefact-suspect (pfaceclipse: pixel pass but own-scramble failure p = 0.118 and alternating suspect; its deep catalogue points sit at one repeated detector position). Pixel/latent downloads were not rerun for this deduped rid (frozen trigger); the predecessors verdicts stand and are cited, not claimed. Skydex matches the pfaceclipse limits entry text at 0.01 arcsec, as expected.
- **Injections.** Two-date fades (all points on two chosen dates dimmed, 150 verified constant stars per depth): frozen-screen recovery 45.3 per cent at depth 0.50, 50.0 per cent at 0.75, 42.0 per cent at 0.90 — 232 of the 244 misses fail the top-date rule (one chosen night contributes > 70 per cent of the deep points because the nights have unequal point counts, 1 to 31 per star-date), which is why recovery is depth-insensitive; only 5 miss on point count and 24 on filter count. One-date fades at depth 0.75/0.90: 0 of 150 pass, by the frozen F1 multi-date rule (they land in the diagnostic class, as the 98 real diagnostics mostly do). The 150-star subset reproduces the deepvar injections rid set exactly.
- **Catalogue checks (2026-12-12).** Skydex (10 arcsec): rid 72424 one T-dwarf table row at 0.01 arcsec, rid 140568 none, rid 819559 the pfaceclipse limits entry (above). VSX: NOT CHECKED per-object for PFAC — comment-aware reparse of the on-disk bulge/LMC VSX tables (368,570 rows) finds 0 rows in the PFAC box, a coverage failure recorded as not checked, not queried-empty. SIMBAD: NOT CHECKED — the Harvard TAP Sirius control returned HTTP 400 on 2026-12-12, so cones were not trusted (same outcome as the deepvar/pfaceclipse/microlens waves). Nothing has been sent to VSX, SIMBAD, TNS or MPC.

## Inferred

Zero claim-ready candidates in 2,649 searched stars gives 95 per cent limits of 1 - 0.05^(1/(N x eff)) with eff the frozen-screen injection recovery: <0.25 per cent (depth 0.50, eff 0.453), <0.23 per cent (0.75, eff 0.500) and <0.27 per cent (0.90, eff 0.420) for all tiers (N = 2,649), and <0.79, <0.71 and <0.85 per cent for tier W alone (N = 838, reusing the all-tier eff, stated). These are limits on the fraction of searched bright point sources showing a fade that touches >= 3 points in >= 2 filters on >= 2 dates in the 250-exposure set — most missed injections fail the top-date balance rule on the unequal 12-night cadence, so a single-visit fade census would need the diagnostic class (101 stars here, dominated by single-exposure dips and wild cells) vetted at pixel level exposure by exposure, which no frozen rule here claims. The cadence (12 clustered nights in 66.7 d) and the wild catalogue cells dominate every screen on these curves: all three predecessors (sine, BLS, microlens) and this fade screen find their passers driven by the same artefact families, and the scrambled control out-passes the real data here as it did for BLS. A sensitive RCB census in PFAC would need the 195 further exposures in the full 445-exposure index and a pixel-level (not catalogue-level) light-curve build; neither is in the frozen claim space of this search.

## Confidence

High confidence that no candidate passes the frozen claim-ready rules: the deduped passer is excluded by rule and fails scramble50, and both non-deduped passers fail scramble50 in all 50 trials (p = 1.0, the strongest possible failure) with their deep points confined to single exposures in shared exposures while simultaneous filters stay at median light — three independent lines (frozen scramble test, per-filter same-night evidence, shared-exposure pattern) agree, and pixels/latents/raw-flux/baseline all passing for them shows the rejection does not rest on any one test. Moderate confidence in the limits: efficiencies rest on 63-75 of 150 injections per depth (binomial uncertainty ~4 per cent absolute), and the tier-W limits reuse an all-tier efficiency. Low confidence in any single-date diagnostic individually: they are listed (101 stars in the bundle) but not vetted exposure by exposure, exactly because single-date drops are the wild-cell/single-exposure signature.

## Left out

- The 195 imaging exposures of the full 445-exposure program-1084 index not in the cached 250-exposure deepvar set; fades confined between the 12 observed nights, fades whose two sampled nights are too unequal in point count to pass the top-date rule (injected recovery for the claimable shape is 42-50 per cent for this reason), and stars outside the frozen deepvar sample (fainter than AB22, brighter than AB17, extended, crowded, or low coverage).
- Single-date and single-point deep drops (98 real diagnostics): listed with per-star evidence in the bundle but not pixel-vetted individually; several are certainly the single-exposure/wild-cell artefacts characterised here for the two passers, others could be real short events (occultation-class) — this search makes no claim on them either way.
- Periodic sine and BLS eclipsing signals and microlensing bumps: already searched on these curves by deepvar (0 passes), pfaceclipse (0 claim-ready) and microlens (0 claim-ready); a fade better explained as periodic/eclipsing is reported as such, not claimed RCB-like. Tier M/R/B objects (1,811 stars) were screened but cannot be claimed RCB-like under the frozen colour tier; none passed the screen, so no object was lost to the tier cut in practice.
- VSX and SIMBAD per-object checks for PFAC (see Measured: on-disk VSX does not cover the box; SIMBAD TAP control failed HTTP 400). Pixel vetting used ranged L2 reads of the needed exposures only (4 per non-deduped passer), nothing retained; latent predecessors were L4 catalogues deleted after measurement (12 predecessor rows bundled; rows with no source within 6 px recorded as NaN flux with status ok, and measured latent fractions are <= 1.7e-5 of the deviations where a predecessor flux exists). Note the latent test direction: a latent adds flux and cannot manufacture a fade, so a latent fail would have meant predecessor-contaminated fluxes; both passers pass it.

## Open questions

- What suppresses the flux of two unrelated stars by ~50 per cent in exactly the same three single exposures (2026-10-03 F129, 2026-10-10 F106, 2026-10-14 F087, all *_0001) while leaving the other filters that night and the ensemble offsets of those cells normal? A first-exposure-of-visit effect localised by detector position (both stars are near detector edges in some dip exposures) is testable across the full sample: do other stars show lone deep points in *_0001 exposures at a rate above the other exposures? The diagnostics table bundled here (101 stars) allows that test without rerunning the screen.
- Would a pixel-level light-curve build over the full 445-exposure index recover injected two-date fades above the present 42-50 per cent catalogue-level recovery, and would it separate the 98 single-date diagnostics into image artefacts versus real short dips?
- Are any of the 98 single-date diagnostics (in particular the 6 with drops above 0.90) real short-duration dimmings (occultation-class) rather than single-exposure artefacts? They were deliberately not claimed here; the per-object evidence bundled here is the input for that separate question.
