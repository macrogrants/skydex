---
id: roman-lmc-rr-lyrae-search-limits
name: 'Roman commissioning images: RR Lyrae search in the LMC field (program 1018, F146), HB box 0.20-0.90 d, and its limits'
short_description: 'LMC RR Lyrae search limits: 670/742 OGLE recovered blind, 0 new claim-ready'
claim: 'A frozen RR Lyrae search of the Roman program 1018 LMC field (date B 2026-11-29/30, 21.2 h, F146) was run on a horizontal-branch box (F146 19.0-20.6, F062-F158 -0.90 to +0.30, at LMC distance modulus 18.48 M_F146 0.52-2.12) of 46666 searched stars, periods 0.20-0.90 d, a range the earlier lmcvar catalogue (periods to 8.5 h only) did not search. Blind OGLE-IV RR Lyrae recovery: 670 catalogue passers and 683 period agreements of 742 on searched stars (686 in the HB box). Scrambled-time control gives 5 passers at the frozen threshold Z>=11.5. 1837 of 2160 (85.0%) post-detrend injections recovered overall. Pixel verification of the top unknown passers (bright/faint-phase L2 aperture photometry and difference imaging, crowding decisive in this field) passes 5 vetted targets including controls. No new candidate passes all claim-ready checks; this entry therefore states scoped limits (pool, threshold, recovery vs period/amplitude/crowding) and makes no new RR Lyrae claim.'
claim_type: null-result
status: candidate
kind: lmc-rr-lyrae-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-lmc-rr-lyrae-search-limits/period_amplitude.png
    label: 'Period-amplitude plane for the HB pool (grey, sampled), catalogue passers (red) and OGLE RR Lyrae on searched stars (blue circles, post-hoc). The long-period RRab region was outside the lmcvar 8.5 h search band.'
  - src: findings/assets/roman-lmc-rr-lyrae-search-limits/ogle_recovery.png
    label: 'Blind OGLE-IV RR Lyrae recovery by subtype: fraction in the frozen HB box, catalogue passers, and period agreements, over all OGLE RR Lyrae on searched stars (denominator stated in tables.txt).'
  - src: findings/assets/roman-lmc-rr-lyrae-search-limits/injection_recovery.png
    label: 'Post-detrend RR template injection recovery versus injected period, by peak-to-peak amplitude bin (see tables.txt for crowding/detector splits and counts).'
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
- Roman WFI program 1018 (LMC field)
summary_rows:
- label: HB pool searched (frozen)
  value: '46666 stars'
  dim: 'F146 19.0-20.6, F062-F158 -0.90..0.30, date-B searched; DM 18.48'
- label: Frozen threshold Z0 (scrambled rule)
  value: 'Z>=11.5; scrambled passers 5'
  dim: 'smallest grid Z with <=5 scrambled pool stars; derived before real search'
- label: Catalogue passers (C1-C8)
  value: '738 of 46666'
  dim: 'period 0.20-0.90 d, A1>=0.035, p2p>=0.08, shape/split/copy cuts'
- label: OGLE-IV RR Lyrae recovery (blind)
  value: '670 pass, 683 period-agree, of 742 on searched (686 in HB box)'
  dim: 'provenance work/lmc OGLE-IV OCVS match; post-hoc only'
- label: New Tier-A candidates
  value: '0 (Tier B: 0)'
  dim: 'pixel pass + period+colour+not-known; Tier A also date-A confirmed or not measurable'
- label: Injections
  value: '1837 of 2160 (85.0%) post-detrend injections recovered overall'
  dim: 'RRab sawtooth/RRc sinusoid templates into detrended series; see tables.txt by period/amp/crowding'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 (LMC field); data processed and served by the Roman Science Operations Center at STScI (MAST). Light-curve matrices and colours reused read-only from the earlier LMC searches in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Full-range (to 0.90 d) HB-box RR Lyrae search: OGLE recovery blind, crowding quantified, pixel-decisive vetting'
  plot:
    mode: line
    x_label: Catalogued period (d)
    y_label: Fraction of OGLE RR Lyrae recovered (blind)
    series:
    - label: 'RRab catalogue pass'
      color: '#257de0'
      points:
      - [508, 0.9055, 0.0]
    - label: 'RRc catalogue pass'
      color: '#257de0'
      points:
      - [210, 0.9048, 0.0]
    - label: 'RRd catalogue pass'
      color: '#257de0'
      points:
      - [23, 0.8261, 0.0]
reproduce:
  command: 'bash findings/code/roman-lmc-rr-lyrae-search-limits/run_all.sh (from the project root in the private repository; frozen rules in findings/code/roman-lmc-rr-lyrae-search-limits/RULES.md; bundled tables in findings/code/roman-lmc-rr-lyrae-search-limits/tables.txt)'
  data_inputs: 'Read-only work/lmc light-curve matrices and work/lmcvar detrended series/colours; OGLE-IV OCVS match from work/lmc/results (provenance in tables.txt); L2 cal cutouts via ranged reads for pixel vetting only'
  files:
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/00_calibrate.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/01_threshold.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/02_search.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/03_inject.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/04_select.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/05_known.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/05b_known_checks.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/06_pixel.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/07_summary_figs.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/08_make_entry.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/calcut_copy.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/common.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/rrlib.py
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/RULES.md
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/run_all.sh
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/tables.txt
  - path: findings/code/roman-lmc-rr-lyrae-search-limits/vlib_copy.py
---
## Evidence

Rules (threshold derivation order, HB box, period/amplitude/shape/split/copy cuts, date-A test, injection design, pixel pass criteria and known-object checks) were frozen in a dated file before this agent's period search (attached RULES.md). The threshold Z0 was derived from the scrambled-time control alone and written before the real search ran. Novelty: the earlier lmcvar catalogue searched periods only to 8.5 h (its RR Lyrae-like class is 178 stars at 5.2-8.7 h, 173 catalogued), and its entry states longer periods were not searched; the original LMC search flagged OGLE RR Lyrae as generic variables (97%) without an RR-Lyrae-classified, colour-selected census. This search therefore covers the full RRab range (0.20-0.90 d claim range) in a frozen horizontal-branch box at LMC distance modulus 18.48. Overlap of every passer with the lmcvar catalogue and with OGLE is tabulated; already-catalogued stars are never counted as new.

## Measured

- Pool and threshold. 46666 date-B searched stars fall in the frozen HB box (F146 19.0-20.6, i.e. M_F146 0.52-2.12 at DM 18.48; F062-F158 -0.90..+0.30 from program-1006 colours). The scrambled-time control (per-star permutation, nuisance re-projection, identical grid) yields 5 stars at the frozen Z0=11.5 (the smallest 0.5-grid value with at most 5 scrambled passers, fixed before the real search). 738 passers satisfy catalogue cuts C1-C8.
- Known-object recovery (positive control, blind). Of 742 OGLE-IV RR Lyrae on searched stars (provenance: OGLE-IV Collection of Variable Stars match built by the earlier LMC search, work/lmc/results/ogle_match.csv, used post-hoc only), 686 lie in the HB box, 670 pass the catalogue cuts and 683 have a recovered frequency within 0.6/T_B of the OGLE frequency. By subtype and by crowding (nearest-neighbour distance), see tables.txt. The HB box itself excludes the remainder (bright blends, colours outside the frozen range, or no colour), which is stated rather than tuned away.
- Injections. 1837 of 2160 (85.0%) post-detrend injections recovered overall. Templates (RRab fast-rise sawtooth, RRc sinusoid) were added to detrended series of random HB-pool stars and passed through the identical period search and catalogue cuts; recovery versus period, peak-to-peak amplitude and crowding (nearest neighbour <1.5 arcsec vs >=1.5 arcsec) is in tables.txt and the injection figure. These are post-detrend injections: they do not measure losses in the inherited detrending/nuisance projection, which is a stated limitation.
- Date A (2026-11-17, 6.9 h). For RR periods date A spans at most 1.4 cycles, so the date-A test is an amplitude-presence check at the date-B frequency (threshold from a mismatched-frequency control), not a period confirmation. Tier A requires it to pass when measurable; Tier B candidates pass pixels but not date A and are not headlined.
- Pixel verification. The top unknown passers by Z (cap in RULES) plus dense/sparse OGLE controls were vetted with forced aperture photometry on L2 cal cutouts at bright/minimum/mid phases and a bright-minus-faint difference image (peak and centroid within 1 px, single-pixel share <=0.60, aperture amplitude within a factor 0.4-2.5 of catalogue, plus a preceding-exposure latent check). Per-target outcomes, neighbour distances and flux ratios are in tables.txt; in this crowded LMC field the pixel test, not the periodogram, decides blend claims.
- New candidates. None passes all claim-ready checks (catalogue cuts, pixel verification, and not-known in OGLE-IV/VMC/lmcvar/Skydex/TNS-mirror checks as logged). Any catalogue passers that are unknown but fail pixel or date-A checks are listed in tables.txt with the failing test named; they are not claimed.

## Inferred

No excess of unknown HB-box passers over the scrambled control is claimed, and the OGLE blind recovery plus injection efficiencies bound the population this search could have found. The dominant systematics are crowding/blending (quantified by nearest-neighbour splits in recovery and by pixel vetting) and the single 21.2 h run, which gives <2 cycles for long-period RRab and therefore loose periods for P>0.6 d. Scoped limits (0 claim-ready new, denominators in tables.txt) should be read with the in-box OGLE recovery and injection tables, not as a field-wide RR Lyrae census.

## Confidence

High for the recovery/threshold arithmetic (frozen rule, scrambled control, post-hoc OGLE match). Moderate for candidate-level claims where present: pixel photometry shares photons with catalogue photometry (it tests position/blend, not photon-noise false alarms; the scrambled control bounds those), and date A cannot confirm periods longer than its span.

## Left out

- Stars outside the HB box (fainter/brighter, redder, no program-1006 colour), periods outside 0.20-0.90 d, stars failing the inherited searched-star quality cuts, and blends unresolved below ~1 px in the pixel test.
- Through-detrend injection losses (injections are post-detrend, stated in Measured), Blazhko amplitude modulation, and RRd multi-mode disentangling beyond the single-period fit.
- Catalogue checks that failed are recorded as not checked in the log accompanying this draft (work tables); a failed query is never reported as no match. Nothing was submitted to any external catalogue or service.

## Open questions

- A second long run would separate long-period RRab aliases and confirm Tier-B objects; a third epoch at a different phase baseline is the decisive follow-up for any Tier-A candidate.

## Reproduce

Attached code (findings/code/roman-lmc-rr-lyrae-search-limits/) and tables.txt rebuild the search from the read-only LMC/lmcvar products in this repository; run_all.sh lists the order (calibration, scrambled threshold, real search, selection/date-A, injections, known recovery, pixel vetting, figures, entry). Pixel cutouts were fetched by ranged reads and not retained.

## Corrections

None yet.
