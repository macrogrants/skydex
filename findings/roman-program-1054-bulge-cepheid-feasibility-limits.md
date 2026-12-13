---
id: roman-program-1054-bulge-cepheid-feasibility-limits
name: "Roman program 1054 bulge Cepheid feasibility: two-night cadence audit, limited P=1-5 d screen and injection limits"
short_description: 'Roman 1054 bulge Cepheid feasibility: 2-night cadence, P=1-5 d screen 0 K-passers, 0 candidate(s); limits in entry'
claim: 'A step-zero cadence audit (rules frozen 2026-12-13 before any search) shows Roman program 1054 F146 has only two clusters (5 kept night-1 points over 0.055 d and 35 night-2 points over 0.21 d, 14.0 d apart), so Cepheid periods of 5-50 d are unrecoverable as periods from these data and a period search is defensible only at P=1-5 d under stringent alias, pixel and not-known cuts. That limited screen finds no new Cepheid candidate. The deliverable is a documented feasibility limit: Cepheid-template injections at the real cadence give variability-detectable and exact/alias period-recovery fractions versus period (headline figure and tables), scrambled/inverted controls bound the false rate, and known Cepheids in the on-disk VSX/VIVACE/OGLE-OCVS tables are dispositioned as a positive control.'
claim_type: null-result
status: candidate
kind: bulge-cepheid-feasibility-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-program-1054-bulge-cepheid-feasibility-limits/recovery_vs_period.webp
  figure_caption: "Cepheid-template injections at the real two-night cadence: variability-detectable fraction and exact period recovery versus injected period, by F146 amplitude. The P=5 d dotted line marks the frozen screen limit; periods above it were not searched for periods."
coords:
  ra_deg: null
  dec_deg: null
identifiers:
- Roman program 1054 (Galactic bulge), F146 nights 2026-09-15/16 and 2026-09-29/30
- On-disk catalogues: VSX (B/vsx/vsx), VIVACE (J/MNRAS/509/2566/vivace), OGLE-OCVS bulge classes, all obtained 2026-12-11
summary_rows:
- label: "triggered joined stars screened (trend + P=1-5 d harmonic)"
  value: '10273'
  dim: "F146 mag 15.5-19.0, night-2 varindex trigger, 5+35 points in two clusters 14.0 d apart; bright Cepheids below 15.5 are outside this sample"
- label: "harmonic K1-K6 passers real / scrambled / inverted"
  value: '0 / 0 / 0'
  dim: 'screen S_min=2870.6 from scrambled p99; harmonic stars 601 / 103 / 601'
- label: "trend-detectable |z_slope2|>=5 (z_dm is identically 0 in the per-night median-subtracted joined series) real / scrambled"
  value: '2774 / 1531'
  dim: "variability stratum only, never a Cepheid claim"
- label: "injection exact recovery at amp 0.30 mag: P=1 / 5 / 10 d"
  value: '0.00 / 0.00 / 0.02'
  dim: 'n per cell in tables (P=1 n=42, P=5 n=42, P=10 n=42); detectable fractions in figure/tables'
- label: "known Cepheids in triggered universe / trend-detectable / K-pass"
  value: '0 / 0 / 0'
  dim: 'blind positive control from on-disk tables; alias-family period ok=0, exact=0'
- label: "new Cepheid candidates"
  value: '0'
  dim: "frozen K1-K8: period screen + alias margin + aperture/LOO + not-known + pixel"
- label: cuts frozen
  value: '2026-12-13 01:39 UTC'
  dim: "STEP-ZERO cadence audit and scope frozen before any period search, trend screen or injection in this task"
reproduce:
  command: sh findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/run_all.sh
  files:
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/00_audit.py
    label: '00_audit.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/01_screen.py
    label: '01_screen.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/02_threshold.py
    label: '02_threshold.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/03_harmonic.py
    label: '03_harmonic.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/04_inject.py
    label: '04_inject.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/05_known.py
    label: '05_known.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/06_pixel.py
    label: '06_pixel.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/07_figs_entry.py
    label: '07_figs_entry.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/cep_lib.py
    label: 'cep_lib.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/calcut.py
    label: 'calcut.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/common.py
    label: 'common.py'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/run_all.sh
    label: 'run_all.sh'
  - path: findings/code/roman-program-1054-bulge-cepheid-feasibility-limits/tables.txt
    label: 'tables.txt'
  data_inputs: Roman program 1054 F146 joined light-curve products and varindex product of the earlier bulge searches (read only), and on-disk VSX, VIVACE and OGLE-OCVS tables obtained 2026-12-11; Level-2 cutouts only if a K1-K7 passer existed; no new external catalogue queries were made
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'
reported_to: not yet
---

# Roman program 1054 bulge Cepheid feasibility and limited search

## Step-zero cadence audit (the reason for the scope)

Roman program 1054 F146 was taken on two nights only: 2026-09-15/16 (60 exposures; per star 5 kept points after dropping trailed first-of-visit exposures, spanning 0.055 d) and 2026-09-29/30 (210 exposures; 35 points per star spanning about 0.21 d), with cluster medians 14.0 d apart. A joined light curve therefore has at most 40 points in two clusters. Night 2 covers 0.21/P cycles of a Cepheid of period P: 0.21 cycles at P=1 d, 0.042 at P=5 d, 0.004 at P=50 d, and a 50 d Cepheid completes only 0.28 cycles over the whole baseline. Frequencies are resolved only at 1/14 per day = 0.071/day, so alias sidelobes dominate. The dated rules (2026-12-13, in the tables bundle) froze this audit before any period search, trend screen or injection in this task, and scoped the work accordingly: injection recovery versus period is the headline; a period screen is attempted only at P=1-5 d under stringent cuts; periods above 5 d are feasibility limits, not a search. This is distinct from the bulge RR Lyrae period search (sub-day periods), the BLS eclipse search (night-2 eclipses, sine-like signals rejected), and the bulge variable recovery census (catalogued variables, Cepheids only as strata, no Roman Cepheid period fitted).

## What was searched

The period-blind triggered joined universe of the earlier bulge work (F146 mag 15.5-19.0, night-2 varindex trigger, matched across both nights; 10273 stars) was re-screened with (i) model-free trend statistics (cross-night median offset z_dm (identically zero in the per-night median-subtracted joined series, so the detectable counts are slope-only in effect) and within-night-2 slope z_slope2; detectable shown in the second figure, findings/assets/roman-program-1054-bulge-cepheid-feasibility-limits/cadence_and_trend.webp) and (ii) a two-harmonic period screen at P=1-5 d with per-night offsets, alias-margin, phase-coverage, aperture-confirmation and leave-one-out cuts frozen in the rules. Bright classical Cepheids brighter than F146 15.5 fall outside the inherited sample window and were not searched; that blind spot is part of the limit. Colour was not used as a discriminator (bulge reddening and random phases of other-filter epochs), as frozen.

## Controls, injections and known Cepheids

One scrambled-time realization per star (within-night permutation, seed 20261212) and an inverted (-y) control were run through the identical trend, screen and harmonic stages: harmonic K1-K6 passers are 0 real / 0 scrambled / 0 inverted, and trend-detectable counts are 2774 real / 1531 scrambled. Cepheid sawtooth templates (F146 peak-to-peak 0.15/0.30/0.60 mag) at periods 1, 1.5, 2, 3, 5, 10, 20 and 50 d were multiplied into quiet joined stars at the real cadence (counts per cell in the tables). At 0.30 mag the exact period recovery is 0.00 at P=1 d (n=42), 0.00 at P=5 d (n=42) and 0.02 at P=10 d (n=42), with variability-detectable fractions 0.90, 0.40 and 0.21 respectively; at 0.60 mag and P=50 d the detectable fraction is 0.07 and exact recovery 0.05 (n=42). Full cells, including alias-family recovery and the trigger-proxy fraction, are in the tables bundle. Known Cepheids from the on-disk VSX/VIVACE/OGLE-OCVS tables that match the Roman sample (0 in the triggered universe) were carried through the same machinery blind (catalogue periods withheld from the screen): 0 are trend-detectable, 0 reach the harmonic stage, 0 pass K1-K6, with alias-family period success 0 and exact success 0; step-zero catalogue counts (in-footprint and matched denominators) are in the tables.

## Candidates

- None. Zero new Cepheid candidates pass the frozen K1-K8 cuts together (period screen, alias margin, aperture/LOO, not-known, pixel).

Every K1-K6 passer was dispositioned against the on-disk VSX, VIVACE and OGLE-OCVS tables at 1 arcsec with the census offsets (tables). Pixel verification (Level-2 cutouts, whole-PSF amplitude, difference-image centroid/single-pixel share, preceding-exposure latent check) applies only to K1-K7 passers and is recorded in the tables; if there are none it is vacuous and no single-date claim exists. The Skydex index check (with the AT 2026amvp control) is recorded in the tables, or as not checked with the reason where the local index was unavailable. Nothing was reported anywhere.

## Scoped limits (read with the candidate list)

- Periods above 5 d were not searched for periods: the cadence audit and the injection grid show a two-cluster 14.0 d baseline cannot recover them (exact recovery in the figure/tables). A 5-50 d Cepheid can still be present as a trend/cross-night variable; such stars are a variability stratum, not Cepheid candidates.
- Within P=1-5 d, recovery is alias-limited: stars failing the alias-margin or phase-coverage cuts are counted as alias-ambiguous in the tables, not claimed. Injection recovery versus period and amplitude (tables) is the sensitivity statement; the pixel stage is excluded from injection recovery, as frozen.
- F146 magnitudes below 15.5 (bright classical Cepheids at low extinction) and above 19.0, stars unmatched across the two nights, and stars failing the night-2 varindex trigger are outside this search. The trigger-proxy injection fraction quantifies the trigger loss for Cepheid templates.
- Catalogue disposition uses only the on-disk tables obtained 2026-12-11. Gaia and SIMBAD were not queried; absence from VSX/VIVACE/OGLE-OCVS on disk is not proof of novelty.

## Not checked

No new external queries were made. Direct VSX/VIVACE/OGLE queries beyond the on-disk tables, Gaia and SIMBAD checks, and any Skydex entries added after the local index was last built are recorded as not checked where they arise (see tables). Night-1 first-of-visit exposures were excluded entirely (trailed).
