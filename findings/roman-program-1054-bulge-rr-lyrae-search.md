---
id: roman-program-1054-bulge-rr-lyrae-search
name: 'Roman program 1054 bulge RR Lyrae period search: two-night search, controls and limits'
short_description: 'Roman 1054 bulge RR Lyrae two-night period search: 139 C1-C6 passers, 0 new candidate(s); scoped limits in entry'
claim: 'A two-night (2026-09-15/16 and 2026-09-29/30) RR Lyrae period search of Roman program 1054 F146 light curves with frozen period, amplitude, magnitude and colour windows (rules frozen 2026-12-12, before the search) finds no new RR Lyrae candidate passing period, pixel and not-known together. Catalogue-passers are dispositioned against the on-disk VSX, VIVACE and OGLE-OCVS tables; the scrambled-time control and RR-template injections at the real cadence bound the false-alarm rate and period recovery. The result is a scoped limit: the two-cluster cadence (at most 40 points, 14.1 d baseline) leaves most long-period RRab signals alias-ambiguous, as quantified by the injection recovery versus period in the attached tables.'
claim_type: null-result
status: candidate
kind: bulge-rr-lyrae-period-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-program-1054-bulge-rr-lyrae-search/recovery_vs_period.webp
  figure_caption: 'Recovery of injected RRab/RRc templates at the real two-night cadence (frozen C1-C6 cuts plus alias-family period success) vs injected period, by F146 amplitude.'
coords:
  ra_deg: null
  dec_deg: null
identifiers:
- Roman program 1054 (Galactic bulge time-domain survey), F146 nights 2026-09-15/16 and 2026-09-29/30
- On-disk catalogues: VSX (B/vsx/vsx), VIVACE (J/MNRAS/509/2566/vivace), OGLE-OCVS bulge classes, all obtained 2026-12-11
summary_rows:
- label: 'triggered joined stars searched'
  value: '10273'
  dim: 'from 3939712 night-2 pooled stars in 6 fields; 5 kept night-1 points (first-of-visit dropped) + 35 night-2 points, 14.1 d baseline'
- label: 'stage-H passers C1-C6 (real / scrambled)'
  value: '139 / 0'
  dim: 'screen S_min=1689.0 from scrambled p99; harmonic stars 951 real / 103 scrambled'
- label: 'known VSX RR in universe / pass C1-C6'
  value: '454 / 31'
  dim: 'blind positive control; period recovery in tables'
- label: 'new candidates'
  value: '0'
  dim: 'period + pixel + not-known + colour all pass (see Candidates)'
- label: cuts frozen
  value: '2026-12-12 22:33 UTC'
  dim: 'before any period search; Amendments A1-A3 in tables (within-visit sigma; screen threshold; cadence-feasible phase coverage and F087 colour partner)'
reproduce:
  command: sh findings/code/roman-program-1054-bulge-rr-lyrae-search/run_all.sh
  files:
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/tables.txt
    label: 'Concatenated result tables: build counts, threshold, known-RR recovery, injection cells, disposition, pixel and colour checks, Skydex check, frozen rules'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/run_all.sh
    label: 'Gated chain (1 worker, load<27): build, scrambled screen, threshold, real screen, harmonic stages, injections, known recovery, pixel/colour, this entry'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/run_amended.sh
    label: 'Gated Amendment-A3 rerun chain (harmonic scrambled+real, injections, known recovery, pixel/colour, entry); the results in this entry are from this rerun'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/01_build.py
    label: 'Joined two-night light curves, detrending copied from muse_eclipse, period-blind varindex trigger'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/02_screen.py
    label: 'Single-sinusoid screen (real and scrambled)'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/03_threshold.py
    label: 'Screen threshold from scrambled distribution (Amendment A2 formula)'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/04_harmonic.py
    label: 'Two-harmonic refit, alias margin, aperture and leave-one-out cuts'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/05_known.py
    label: 'Blind known-RR recovery and VSX/VIVACE/OGLE-OCVS disposition on disk'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/06_inject.py
    label: 'RR template injections at the real cadence into quiet stars'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/07_pixel.py
    label: 'Level-2 pixel verification, median colours from on-disk compact catalogues, Skydex index check'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/08_figs_entry.py
    label: 'Figures and this entry generator'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/rr_lib.py
    label: 'Shared detrending, periodogram and harmonic-metrics library'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/calcut.py
    label: 'Level-2 cutout range-request reader (copied from muse_eclipse)'
  - path: findings/code/roman-program-1054-bulge-rr-lyrae-search/common.py
    label: 'Range-request helpers (copied from muse_eclipse)'
  data_inputs: Roman program 1054 F146 light-curve products and compact per-exposure catalogues of the earlier bulge searches (read only), the public bucket for Level-2 spot-check cutouts, varindex night-2 product, and on-disk VSX, VIVACE and OGLE-OCVS tables obtained 2026-12-11; no new external catalogue queries were made
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'
reported_to: not yet
---

# Roman program 1054 bulge RR Lyrae period search

## What was searched

Roman program 1054 F146 light curves on the two nights 2026-09-15/16 (60 exposures; 5 kept per star here after dropping trailed first-of-visit exposures) and 2026-09-29/30 (210 exposures; 35 per star), joined per star across nights by position within each of the six fields (14.1 d baseline, at most 40 points). This is a search for RR Lyrae pulsation periods in the Roman data themselves. It is distinct from the published bulge variable recovery census (cross-match of catalogued variables against frozen Roman variability flags, no Roman period fitted), from the coarse 0.4-12 h single-sine within-night index in the bulge varindex product (night 2 only, used here only as a period-blind trigger), from the BLS eclipse search on the same night-2 curves (which explicitly rejects sine-like signals), and from the single-dip occulter search. The dated rules were frozen on 2026-12-12 before any period search. Amendments A1-A2 were made from a field-0 timing test and aggregate scrambled statistics only; Amendment A3 (cadence-feasible phase-coverage cut and the F087 colour partner, after aggregate diagnostics showed the frozen forms were not feasible on this cadence/footprint) was applied uniformly to real, scrambled, injection and known samples before the reported candidate list was produced, and supersedes the first-pass results. All amendments are in the tables bundle.

Detrending is copied from the bulge eclipse/occulters pipeline (per-star median, per-exposure common mode, within-visit noise sigma per Amendment A1). The search universe is period-blind: stars in the F146 magnitude window 15.5-19.0 (bulge distance modulus 14.5-14.7, RR Lyrae M_F146 about -0.6..0.0, A_F146 about 0.8-4.0, widened; the matched known RR population has median F146 16.75) whose night-2 varindex flag passes the 99th-percentile visit-chi2 or 99.9th-percentile sinusoid threshold and which match across both nights: 10273 stars from 3939712 pooled night-2 stars. No catalogue period, class or position entered the trigger or search.

Two stages: a single-sinusoid screen over frequencies 0.952-5.556/day (periods 0.18-1.05 d; RRab 0.38-1.05 d, RRc 0.18-0.45 d) with a free offset per night, thresholded by a formula fixed on the scrambled control before the real screen (S_min=1689.0); then a two-harmonic refit with amplitude, aperture-confirmation, phase-coverage, leave-one-out and alias-margin cuts (frozen C1-C6 in the rules). An alias margin below 12 demotes a star to alias-ambiguous, never a candidate: with two clusters 14.1 d apart, frequency sidelobes every 0.071/day are expected, and night 2 alone spans 0.21 d, less than one RRab cycle. Colour is used only as a wide sanity window for passers (median colours from the near-simultaneous F087 compact catalogues and the later-epoch F213 catalogues; bulge reddening makes colour a weak RR discriminator here, stated in the rules (the F062 footprint does not cover most of these fields; Amendment A3)).

## Controls and positive controls

Scrambled-time control (one permutation per star within each night, seed 20261212) through the identical screen and harmonic stages: 103 scrambled harmonic stars, 0 passing C1-C6, against 951 real harmonic stars and 139 real C1-C6 passers. The stage-H plane figure shows both.

Blind known-RR recovery: VSX RRAB/RRC/RRD rows matched to the night-2 varindex sample by the earlier census (454 fall in the joined triggered universe) were carried through the identical search with their catalogue periods withheld; 31 pass C1-C6, and period recovery (alias-family and exact-1-percent) by class is in the tables. This rate, not the raw passer count, is the sensitivity statement for known RR Lyrae at these magnitudes.

Injections: RRab/RRc templates at six periods (0.25-0.90 d) and three F146 amplitudes (0.20/0.35/0.50 mag) multiplied into quiet joined stars at the real cadence (two templates x 18 cells, counts in tables; pixel stage excluded). Recovery versus period (figure) falls with period as the cadence audit predicts; cells are reported individually in the tables bundle, including the trigger-proxy pass fraction (labelled a proxy).

## Candidates

- None. Zero new RR Lyrae candidates pass period+pixel+not-known together.

Every C1-C6 passer was dispositioned against the on-disk VSX, VIVACE and OGLE-OCVS tables (1 arcsec, offsets from the earlier census; provenance and query dates in the tables). Not-known prefilter passers were pixel-verified on Level-2 cutouts (whole-PSF max/min amplitude, difference-image centroid and single-pixel share, preceding-exposure latent check) and colour-checked; the Skydex index was queried with the AT 2026amvp control (recorded in the tables). Any element that could not be checked is recorded as not checked in the tables and downgrades the affected claim accordingly; nothing was reported anywhere.

## Scoped limits (read with the candidate list)

- Periods outside 0.18-1.05 d, F146 peak-to-peak amplitudes below 0.12 mag (RRc) or 0.22 mag (RRab), and stars outside F146 15.5-19.0 or unmatched across the two nights are outside this search. Night-1 coverage matches only about 40 percent of pooled night-2 stars in a field, so the joined universe is a subset of the night-2 sample.
- Within the searched window, recovery is cadence-limited: the injection grid and the blind known-RR recovery (tables) quantify it versus period, amplitude and magnitude. Alias-ambiguous stars (alias margin < 12 or insufficient per-night phase coverage) are counted in the tables, not claimed.
- Colour bounds are wide by construction (reddening and random-phase colour epochs); a colour pass is a sanity check, not RR confirmation. Pixel verification is catalogue-photometry versus Level-2 pixels for passers only (cap 40 by delta-chi2 in the rules); passers beyond the cap, if any, are listed in the tables as not pixel-vetted.
- Catalogue disposition uses only the on-disk tables obtained 2026-12-11 (VSX, VIVACE, OGLE-OCVS via the earlier census products). Gaia and SIMBAD were not queried; objects absent from those three tables are "not in the on-disk tables", not proven new.

## Not checked

No new external queries were made. Direct VSX/VIVACE/OGLE queries beyond the on-disk tables, Gaia and SIMBAD checks, and any Skydex entries added after the local index was last built are recorded as not checked where they arise. Night-1 first-of-visit exposures were excluded entirely (trailed). No light curve was corrected for Blazhko modulation; strong Blazhko RR Lyrae may fail the harmonic or phase-coverage cuts and are part of the stated incompleteness.
