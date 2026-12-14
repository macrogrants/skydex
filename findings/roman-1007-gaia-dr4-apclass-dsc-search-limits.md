---
id: roman-1007-gaia-dr4-apclass-dsc-search-limits
name: 'Gaia DR4 ap_class DSC probabilities for Roman 1007 sources: tier census and limits'
short_description: 'DR4 ap_class DSC tiers for Roman 1007 vs shifted controls; no unknown-object rows'
claim: 'A dated frozen rule (2026-12-14, before any ap_class tier count for program 1007) defined DSC tiers on gaiadr4.ap_class combmod probabilities (HIGH-QSO pq>=0.90 and pg<=0.10; HIGH-GALAXY pg>=0.90 and pq<=0.10; MID tiers 0.50-0.90 reported, never headline) and applied them to the frozen bright Roman 1007 sample (15<=F146<=20, nn>=2 arcsec, sharpness 0.3-1.3; 24755 rows, read-only sibling cache) matched to Gaia DR4 by proper-motion propagation to epoch 2026.87 (real match reused read-only from muse_gaiadr41007xp; headline uses its stored sep<1 arcsec subset). Own sequential ap_class fetch (ESA TAP with Gaia@AIP partner async fallback, canary-gated) joined the real plus shifted-control matched ids. Unique HIGH tiers at sep<1: HIGH-QSO 11 and HIGH-GALAXY 0 real, against shifted-control means 0.0 and 0.0 (+60 arcsec RA / -60 arcsec Dec, same matching, reported per density stratum in the tables). Verdicts over the 11 HIGH sep<1 catalogue candidates: KNOWN-SIMBAD 3, NOT-CHECKED-NED 7, PIXEL-FAIL 1. No source passes all frozen gates to the UNKNOWN-OBJECTS verdict, so no candidate is claimed; the tier census with shifted-control sensitivities is the result. DSC probabilities are Gaia catalogue classifications, not confirmed quasars or galaxies, and shifted controls measure the chance-match floor. ap_class rows were present for 14897 of 21453 unique matched sources in this run; the remaining union ids (saved in topup_missing_ids.txt in the work folder, not staged) had no fetched ap_class row because both TAP endpoints were unavailable for part of the fetch (ESA maintenance page and Gaia@AIP HTTP 504 episode), and are coverage loss, never read as a probability. A top-up fetch of those ids followed by a rerun of the join onward is the recorded next step when an endpoint recovers. '
claim_type: measurement
status: candidate
kind: gaia-dr4-apclass-dsc-1007
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1007-gaia-dr4-apclass-dsc-search-limits/tiers_stratum.png
  figure_caption: 'Left HIGH-QSO counts. Right HIGH-GALAXY counts. Real (dark) vs shifted-control mean (light), per Roman nearest-neighbour density stratum, sep<1 arcsec, unique Gaia sources.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1007
- Gaia DR4 gaiadr4.ap_class via ESA TAP with Gaia@AIP async fallback queried 2026-12-14
summary_rows:
- label: 'DSC tiers real vs shifted (sep<1 arcsec)'
  value: 'HIGH-QSO 11 vs 0.0; HIGH-GALAXY 0 vs 0.0'
  dim: 'Unique matched Gaia sources; shifted controls +60 arcsec RA and -60 arcsec Dec, per density stratum in tables'
- label: 'UNKNOWN-OBJECTS verdict'
  value: '0 UNKNOWN-OBJECTS rows (limits result)'
  dim: 'HIGH tier plus sep<1 plus outside prior selections plus pixel PASS plus fresh SIMBAD NED Skydex gates; no AGN claim beyond DR4 class and gates'
- label: 'Provenance'
  value: 'Real DR4 match reused read-only; ap_class fetched own by matched ids'
  dim: 'Sibling XP search used ap_class only as a <=0.5 veto and took no DSC tier counts; this entry is the DSC product'
reproduce:
  command: sh findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/run_all.sh
  files:
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/tables.txt
    label: Tier tables per density stratum real vs shifted, canary and planted logs, dedupe notes, pixel verdicts, cone disposition, verdicts
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/run_all.sh
    label: Sequential chain canary fetch join controls dedupe pixel cones figs entry
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/RULES.md
    label: Frozen dated rules 2026-12-14 before any DSC tier count
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/taplib.py
    label: Sequential ESA TAP client with Gaia@AIP async fallback generic UA
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/aplib.py
    label: Stratum and frozen tier definitions
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/00_canary.py
    label: TAP must-return canaries before any join
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/01_fetch_apclass.py
    label: Own ap_class fetch by matched source_id IN lists cached
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/01b_topup.py
    label: Top-up fetch for union ids left without an ap_class row by failed chunks
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/02_join.py
    label: Real DSC join on reused read-only DR4 match
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/03_controls.py
    label: Shifted-position controls and planted test re-match with same propagation
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/04_dedupe.py
    label: Prior-selection dedupe at 2 arcsec
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/05_pixel.py
    label: L2 F146 pixel vetting of ranked capped finalists
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/06_cones.py
    label: Fresh SIMBAD NED and Skydex cones for pixel pass finalists
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/07_figs_verdicts.py
    label: Figures verdicts and tables bundle
  - path: findings/code/roman-1007-gaia-dr4-apclass-dsc-search-limits/08_entry.py
    label: This entry generator
  data_inputs: Roman 1007 sample and real DR4 match read only via muse_gaiadr41007xp caches; Gaia DR4 ap_class via ESA TAP with Gaia@AIP async fallback queried 2026-12-14; Roman L2 F146 public bucket
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope program 1007 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 ap_class DSC probabilities for Roman 1007 sources

## Claim
A dated frozen rule (2026-12-14, before any ap_class tier count for program 1007) defined DSC tiers on gaiadr4.ap_class combmod probabilities (HIGH-QSO pq>=0.90 and pg<=0.10; HIGH-GALAXY pg>=0.90 and pq<=0.10; MID tiers 0.50-0.90 reported, never headline) and applied them to the frozen bright Roman 1007 sample (15<=F146<=20, nn>=2 arcsec, sharpness 0.3-1.3; 24755 rows, read-only sibling cache) matched to Gaia DR4 by proper-motion propagation to epoch 2026.87 (real match reused read-only from muse_gaiadr41007xp; headline uses its stored sep<1 arcsec subset). Own sequential ap_class fetch (ESA TAP with Gaia@AIP partner async fallback, canary-gated) joined the real plus shifted-control matched ids. Unique HIGH tiers at sep<1: HIGH-QSO 11 and HIGH-GALAXY 0 real, against shifted-control means 0.0 and 0.0 (+60 arcsec RA / -60 arcsec Dec, same matching, reported per density stratum in the tables). Verdicts over the 11 HIGH sep<1 catalogue candidates: KNOWN-SIMBAD 3, NOT-CHECKED-NED 7, PIXEL-FAIL 1. No source passes all frozen gates to the UNKNOWN-OBJECTS verdict, so no candidate is claimed; the tier census with shifted-control sensitivities is the result. DSC probabilities are Gaia catalogue classifications, not confirmed quasars or galaxies, and shifted controls measure the chance-match floor. ap_class rows were present for 14897 of 21453 unique matched sources in this run; the remaining union ids (saved in topup_missing_ids.txt in the work folder, not staged) had no fetched ap_class row because both TAP endpoints were unavailable for part of the fetch (ESA maintenance page and Gaia@AIP HTTP 504 episode), and are coverage loss, never read as a probability. A top-up fetch of those ids followed by a rerun of the join onward is the recorded next step when an endpoint recovers. 

## Method
Frozen rules in RULES.md (dated 2026-12-14, before any DSC tier count).
Roman parent: 24755 rows with 15<=F146<=20, nn>=2 arcsec and sharpness
0.3-1.3 from the read-only muse_gaiadr41007xp sample (itself from
muse_1007orphan F146 clusters). Real Gaia DR4 match reused read-only
(proper motion propagated ref_epoch 2017.5 to Roman epoch 2026.87,
headline subset sep<1 arcsec). ap_class combmod probabilities were
fetched own by matched source_id IN-lists for the real plus both shifted
control unions, sequential cached TAP with the ESA sync endpoint first
and the Gaia@AIP partner async TAP as the documented fallback while ESA
served its maintenance page; canary-gated before the fetch (ap_class
by-id row plus 1007 cone rows). Counts are reported per Roman
nearest-neighbour density stratum (nn 2-3, 3-5, 5+ arcsec), real against
two shifted controls (+60 arcsec RA, -60 arcsec Dec) re-matched and
re-joined identically, plus a planted 200-source recovery test through
the same matching path (log in tables.txt). Prior-selection dedupe at
2 arcsec against the on-disk 1007 prior lists recorded in tables.txt
(absent lists are NOT_CHECKED-STRUCTURE, never passed silently).
Pixel vetting (cap 15 per HIGH tier, ranked as frozen) on L2 F146 stamps
from the catalogue best detection: growth, centroid offset, bright-star
growth reference, neighbour and wedge tests. Fresh SIMBAD (Harvard
mirror, 3C 273 canary) and NED (NGC 1316 canary) TAP cones at 30 arcsec
query with a 10 arcsec identity radius, and Skydex match.py cones at
2 arcsec, for pixel-pass finalists. No AGN claim beyond the DR4 DSC
class plus the frozen gates is made anywhere in this entry.

## UNKNOWN-OBJECTS table
None. Every HIGH-tier sep<1 candidate is accounted for in the verdict counts: {"NOT-CHECKED-NED": 7, "KNOWN-SIMBAD": 3, "PIXEL-FAIL": 1} (see tables.txt verdicts_all_high). No candidate is claimed.

## What was not checked
qso_candidates and galaxy_candidates DR4 tables were not used (ap_class
product only, as in muse_bulgeapclass). Roman multi-filter colours are
not used as a gate (the frozen sample is F146-only clusters). Pixel cap
30 as frozen; remaining eligible sources are catalogue-level verdicts.
The single-visit latent-image test is inapplicable as gated because the
sample rests on multi-exposure F146 clusters, not a single detection
(stated per the frozen rule). DSC combmod classes can misclassify stars
and blends; the shifted controls measure the chance floor and validate
no single class.
