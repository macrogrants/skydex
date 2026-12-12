---
id: roman-commissioning-mover-rotation-limits
name: 'Rotation spin limits for published Roman distant movers: catalogue light-curve search within visits'
batch_count: 10
short_description: 'No rotation period in 10 searchable visits of 11 published Roman distant movers; semi-amplitude limits 0.2 to >0.4'
claim: 'No rotation period is detected in the published per-exposure catalogue photometry of 11 published Roman distant movers (13 visits, 168 exposures). Of the 13 visits, 10 are searchable (3 visits of MOV-1020-B/C/D have one exposure per filter and zero within-filter degrees of freedom). In every searchable visit the best Lomb-Scargle-style peak lies inside its own scrambled/block-shuffled/constant control distribution (0 of 10 visits pass the frozen detection rule). The deliverable is per-visit fractional semi-amplitude upper limits from injections: at P~span/2, A90 is 0.20-0.40 for the five best-sampled visits and >0.40 (not reached on the injected grid) for the short-span visits. No mover is re-claimed here; this is a follow-up measurement on PR 406/515/534/591 objects.'
claim_type: null-result
status: candidate
kind: trans-neptunian-object-rotation-limits
moving: true
discoverer: '@pmcao, Anna Cao, Alex Cao'
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS) and 1020 (ecliptic stares), public products via STScI MAST; per-exposure L4 catalogue fluxes from the published mover tables of PR 406, 515, 534 and 591'
reproduce:
  command: 'sh findings/code/roman-commissioning-mover-rotation-limits/run_all.sh'
  files:
    - path: findings/code/roman-commissioning-mover-rotation-limits/run_all.sh
      label: 'Pipeline driver: assemble (01), period search + controls + injections (02), latent check (03), plots (04), neighbours (05), entry build (06)'
    - path: findings/assets/roman-commissioning-mover-rotation-limits/tables_bundle.txt
      label: 'All result tables: tracklet assembly, per-visit search results, control maxima, injections, amplitude limits, latent and neighbour checks'
    - path: findings/assets/roman-commissioning-mover-rotation-limits/lightcurves.webp
      label: 'Per-filter normalised catalogue light curves for the 10 searchable visits'
  data_inputs: 'Published per-exposure tables (skydex/ct1 astrometry, movers8 detections, movers_r141 detections) and, for SH-R1020-007, satellite predicted positions matched to local L4 catalogues; frozen dated rules written before the period search (RULES.md in the tables bundle header / project work folder).'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/roman-commissioning-mover-rotation-limits/lightcurves.webp
  figure_caption: 'Fractional catalogue flux relative to each filter mean within each visit, for the 10 searchable visits. Titles give the best-peak period, semi-amplitude and dChi2 against the control maximum. MOV-1020-B/C/D are absent: one exposure per filter.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- CT1 (PR 406, roman-cosmos-distant-object-ct1)
- MOV-1049-A, MOV-1049-B, MOV-1020-A to MOV-1020-F (PR 515, roman-eight-distant-mover-candidates)
- MOV-1020-G (PR 534, roman-1020-two-visit-object-52au)
- SH-R1020-007 (PR 591 follow-up binary-candidate on roman-1020-kbo-candidates; blended binary total flux)
summary_rows:
- label: sample
  value: '11 objects, 13 visits, 168 exposures'
  dim: '10 visits searchable; median per-exposure fractional flux error 4-14% by visit'
- label: detections
  value: '0 rotation periods'
  dim: 'Real best peaks inside control distributions in all 10 searchable visits'
- label: not searchable
  value: 'MOV-1020-B/C/D'
  dim: '1 exposure per filter over 7.6 h: colour and variability degenerate, 0 dof'
- label: amplitude limits
  value: 'A90 0.20 to >0.40 (fractional semi-amplitude)'
  dim: 'Injection-based, per visit and period; see table in body'
- label: latent test
  value: 'PASS for all 11 objects'
  dim: '312 predecessor pairs, no AB<18 source within 6 px'
---

# No rotation period is detected within any visit of the published Roman distant movers; per-visit semi-amplitude limits are the result. This entry measures only the within-visit light curves of objects already published in PR 406 (CT1), PR 515 (eight movers), PR 534 (MOV-1020-G) and the PR 591 follow-up (SH-R1020-007). It does not claim any mover as new.

## Evidence

Frozen sample (rules dated and frozen before any period search): the 11 published tracklets above, 13 visits, 168 per-exposure L4 catalogue fluxes taken from the published tables (CT1 astrometry; movers8 detections; movers_r141 detections), plus SH-R1020-007 fluxes matched within 1.5 px of the satellite predicted positions (28/28 exposures matched). Units sanity: the known CT1 vs MOV-1049-A separation on 2026-12-08 is 0.1375 deg (no 57x error). Position residuals are <0.11 arcsec (~1 px) for all rows with published residuals. Per-exposure fractional flux precision is 4.3% (SH-R1020-007, brightest) to 13.7% (MOV-1049-B), median about 9%.

Method per visit: weighted least squares [cos, sin, per-filter offsets] on fractional flux, period grid 0.20 h to ~3x span (oversample 10), statistic dChi2 vs the constant-per-filter null. Periods are fit per visit only (no coherent fit across the 7.7 d / 26.1 d gaps). Controls per visit (600 each): within-filter flux/time scrambles, block-shuffles of 2, and constant synthetic draws, through identical code. Detection required beating every control maximum, P in [0.2 h, 2x span], semi-amplitude >=0.05 and >3 sigma, plus a pixel spot-check (none was triggered).

## Per-visit results (real vs controls, and injection limits)

- CT1-2026-11-12: n=4, span 0.33 h, best P=0.247 h, semi-amp 0.773+/-0.348, dChi2=5.5 vs control max 14.2 (p99 6.4), controls>=real 346/600. Limits: P=min(span,4h) (P~0.5 h): A90=>0.40
- CT1-2026-12-08: n=8, span 0.22 h, best P=0.301 h, semi-amp 0.083+/-0.137, dChi2=0.4 vs control max 10.6 (p99 8.0), controls>=real 591/600. Limits: not searchable
- MOV-1020-A-2026-11-29: n=12, span 7.65 h, best P=0.271 h, semi-amp 0.157+/-0.059, dChi2=8.0 vs control max 14.9 (p99 10.8), controls>=real 299/600. Limits: P=span/2 (P~4 h): A90=>0.40; P=min(span,4h) (P~4 h): A90=>0.40
- MOV-1020-B-2026-11-29: NOT SEARCHABLE (1 exposure/filter, 0 within-filter dof; span 7.61 h, n=6)
- MOV-1020-C-2026-11-29: NOT SEARCHABLE (1 exposure/filter, 0 within-filter dof; span 7.61 h, n=6)
- MOV-1020-D-2026-11-29: NOT SEARCHABLE (1 exposure/filter, 0 within-filter dof; span 7.61 h, n=6)
- MOV-1020-E-2026-09-15: n=24, span 2.12 h, best P=6.157 h, semi-amp 0.709+/-0.329, dChi2=5.5 vs control max 20.0 (p99 13.5), controls>=real 418/600. Limits: P=span/2 (P~1 h): A90=0.40; P=min(span,4h) (P~2 h): A90=>0.40
- MOV-1020-F-2026-09-15: n=24, span 2.41 h, best P=1.382 h, semi-amp 0.195+/-0.049, dChi2=16.1 vs control max 41.3 (p99 33.5), controls>=real 331/600. Limits: P=span/2 (P~1 h): A90=0.40; P=min(span,4h) (P~2 h): A90=>0.40
- MOV-1020-G-2026-10-24: n=21, span 2.29 h, best P=0.282 h, semi-amp 0.090+/-0.037, dChi2=5.8 vs control max 17.0 (p99 12.7), controls>=real 472/600. Limits: P=span/2 (P~1 h): A90=0.40; P=min(span,4h) (P~2 h): A90=>0.40
- MOV-1020-G-2026-11-01: n=15, span 2.39 h, best P=1.021 h, semi-amp 0.171+/-0.052, dChi2=11.0 vs control max 16.1 (p99 14.0), controls>=real 157/600. Limits: P=span/2 (P~1 h): A90=0.40; P=min(span,4h) (P~2 h): A90=>0.40
- MOV-1049-A-2026-12-08: n=6, span 0.40 h, best P=0.206 h, semi-amp 0.289+/-0.139, dChi2=4.3 vs control max 22.0 (p99 8.3), controls>=real 200/600. Limits: P=span/2 (P~0.5 h): A90=>0.40; P=min(span,4h) (P~0.5 h): A90=>0.40
- MOV-1049-B-2026-11-12: n=8, span 1.07 h, best P=0.321 h, semi-amp 0.196+/-0.107, dChi2=3.5 vs control max 19.3 (p99 11.1), controls>=real 141/600. Limits: P=span/2 (P~0.5 h): A90=>0.40; P=min(span,4h) (P~1 h): A90=>0.40
- SH-R1020-007-2026-10-24: n=28, span 2.72 h, best P=0.249 h, semi-amp 0.059+/-0.014, dChi2=18.8 vs control max 36.3 (p99 30.7), controls>=real 230/600. Limits: P=span/2 (P~1 h): A90=0.20; P=min(span,4h) (P~2 h): A90=0.40

Notes: MOV-1020-F (constant-model chi2 49.9/17 dof) and SH-R1020-007 (68.3/21) show excess scatter over quoted errors; their scramble controls inherit that scatter, which is why their control maxima are high. For CT1 on 2026-11-12 (2 exposures per filter) the within-filter scrambles are nearly degenerate and only the constant controls vary. MOV-1020-A is sampled as filter blocks hours apart with 2 exposures per filter, so long periods are absorbed by the per-filter means and injection recovery at P>=1 h is near zero even at A=0.40: its limit is >0.40 at all reference periods despite the 7.65 h span.

## Injections (all searchable visits pooled)

- P=0.5 h, A=0.05: 1/180
- P=0.5 h, A=0.10: 27/180
- P=0.5 h, A=0.20: 99/180
- P=0.5 h, A=0.40: 129/180
- P=1 h, A=0.05: 0/140
- P=1 h, A=0.10: 10/140
- P=1 h, A=0.20: 54/140
- P=1 h, A=0.40: 109/140
- P=2 h, A=0.05: 0/140
- P=2 h, A=0.10: 1/140
- P=2 h, A=0.20: 12/140
- P=2 h, A=0.40: 63/140
- P=4 h, A=0.05: 2/120
- P=4 h, A=0.10: 0/120
- P=4 h, A=0.20: 0/120
- P=4 h, A=0.40: 6/120
- P=8 h, A=0.05: 1/20
- P=8 h, A=0.10: 0/20
- P=8 h, A=0.20: 0/20
- P=8 h, A=0.40: 0/20

Recovery is good only for P <= ~1 h in the well-sampled visits; at P=4-8 h it collapses because a slow sinusoid is absorbed by the per-filter offsets or is degenerate with a trend over a 0.2-2.4 h span. A90 values above are the smallest injected semi-amplitude reaching >=90% recovery (20 phases per cell); ">0.40" means not reached on the grid.

## Checks

- Latent (persistence) test per AGENTS_COMMON, same detector/pixel in the preceding 1-2 exposures, local L4 catalogues:
- CT1: PASS (24 predecessor pairs ok, brightest within 6 px AB 24.06)
- MOV-1020-A: PASS (21 predecessor pairs ok, no source within 6 px)
- MOV-1020-B: PASS (10 predecessor pairs ok, no source within 6 px)
- MOV-1020-C: PASS (11 predecessor pairs ok, no source within 6 px)
- MOV-1020-D: PASS (4 predecessor pairs ok, brightest within 6 px AB 24.16)
- MOV-1020-E: PASS (45 predecessor pairs ok, brightest within 6 px AB 25.34)
- MOV-1020-F: PASS (47 predecessor pairs ok, brightest within 6 px AB 24.71)
- MOV-1020-G: PASS (72 predecessor pairs ok, no source within 6 px)
- MOV-1049-A: PASS (12 predecessor pairs ok, brightest within 6 px AB 24.44)
- MOV-1049-B: PASS (13 predecessor pairs ok, no source within 6 px)
- SH-R1020-007: PASS (53 predecessor pairs ok, brightest within 6 px AB 23.67)
- Neighbours along track: nearest other catalogue source is >=0.61 arcsec from the mover in every exposure (medians 2.4-7.0 arcsec by object); no consistent close neighbour can drive a (non-)signal. No pixel spot-check was triggered because no period passed the frozen rule.
- Skydex index checked before drafting (match.py): the movers match only their parent entries PR 406/515/534/591.

## Measured vs inferred

Measured: per-exposure catalogue fluxes scatter around per-filter means at the quoted precision (except MOV-1020-F and SH-R1020-007, which scatter more); no periodic peak in any searchable visit exceeds its controls. Inferred, with the caveat that most visits span <2.5 h: these objects show no large-amplitude (semi-amplitude >=20-40%, visit-dependent) short-period modulation within the observed windows. Typical TNO rotation periods of 4-20 h are mostly outside the sensitive window (P <= span/2 to span), so this is a limits statement about fast/large modulation, not a measurement that the objects are slow or spherical.

## Left out / not checked

- MOV-1020-B/C/D: not searchable from catalogue fluxes (one exposure per filter); a colour-term model from the other movers could in principle be assumed, but that would be an added assumption, so no limit is quoted.
- Pixel forced photometry: not done (no detection to spot-check; catalogue fluxes are the published measurement).
- Cross-visit phase coherence and periods >2x span: not searched (cycle-count ambiguity over 7.7/26.1 d gaps; trend degeneracy).
- SH-R1020-007 is a 0.19 arcsec binary candidate (PR 591); its catalogue flux is the blended total, so the limit applies to the blended light.
