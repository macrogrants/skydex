# muse_supersoft — RULES (frozen 2026-12-13, BEFORE subsetting / survivor statistics)

Search: supersoft/blackbody-like subset reanalysis of the wave-3 X-ray matches
(`muse_xray`, PR 761): Roman counterparts of soft X-ray sources lacking a hard
counterpart, in COSMOS program 1049 and EDFS program 1062.
Folders ONLY: `code/muse_supersoft/`, `work/muse_supersoft/`,
`skydex/muse_supersoft/`. No git/PRs/submissions. Wave-3 tables in
`work/muse_xray/` are reused READ-ONLY. 1 computing worker, load<35 launch
gate, `nice -n 19 ionice -c3`, thread vars =1 set before numpy import.

## 0. Disclosure — wave-3 results already seen by this agent (2026-12-13)

Read before writing these rules: `work/muse_xray/HANDOFF.md`, `RULES.md`,
`summary.txt`, `match_dedup_summary.json`, and the headers of the wave-3
CSV tables. Wave-3 facts inherited, NOT re-derived here as new results:

- 113 SIMBAD X sources in the 1049 footprint (XMMC 64, [CMC2016] 25, XMMU 8,
  COSMOS2015 7, CXOC 6, 1RXS 2, 2XMM 1) and 2 in 1062 (both 1RXS); 115 total.
- At <=3 arcsec (deduplicated Roman sources): 72 real vs shifted mean 54.3
  in 1049; 2 vs 1.8 in 1062. The excess is only at <=1 arcsec in 1049:
  31 real vs shifted mean 8.5 (excess ~22.5); by name at <=1 arcsec:
  XMMC 14, [CMC2016] 8, CXOC 4 (other prefixes not itemised there).
- VizieR TAP was unreachable in wave 3 (repeated timeouts); Chandra/XMM/eROSITA
  survey flux tables NOT CHECKED. SIMBAD/NED classification cones (3 arcsec)
  were answered for 74/74 <=3 arcsec matches.
- No per-object survivor statistics for any supersoft/provenance subset below
  had been computed by this agent when these rules were frozen. The
  definitions below are written from provenance fields visible in the wave-3
  table headers/counts only.

## 1. What the wave-3 tables do and do not contain (honest hardness statement)

Wave-3 SIMBAD X tables (`xray_in_footprint_{1049,1062}.csv`) contain only
`main_id, ra, dec, otype` (all otype='X'). There are NO X-ray fluxes, NO band
fluxes (soft/medium/hard), NO hardness ratios, NO temperatures, and NO
per-source positional errors in the tables to be reused.

Therefore: **no supersoft, blackbody-temperature, or hardness selection is
measurable from the data in hand, and none will be claimed.** The subset
below is a *catalogue-provenance / catalogue-presence proxy only*: a source
whose SIMBAD name carries an XMM/ROSAT provenance label and which has no
SIMBAD row carrying a Chandra-provenance label within 3 arcsec in the same
wave-3 footprint list. Presence/absence across SIMBAD name prefixes can be
caused by survey coverage, flux limits, SIMBAD cross-identification
completeness, and positional errors (notably ROSAT 1RXS, ~10-30 arcsec), as
well as by spectral shape. Absence of a Chandra-labelled row is NOT evidence
of a soft spectrum, and no hardness ratio will be invented. If fresh
SIMBAD/NED cones return flux-like fields they will be recorded verbatim,
but the frozen subset definition does not use them.

Subcatalogue/provenance is parsed ONLY from the literal `main_id` prefix
(first token / bracketed prefix exactly as it appears in the wave-3 tables):
- XMM/ROSAT-labelled prefixes: `XMMC`, `XMMU`, `2XMM`, `1RXS`.
- Chandra-labelled prefixes: `[CMC2016]`, `CXOC`, `COSMOS2015`.
These labels describe the SIMBAD name, not a verified survey detection
probability. Any row whose prefix is none of the above is reported as
"other prefix" and enters neither subset nor comparison group (counted
explicitly; none were seen in the wave-3 counts disclosed above).

## 2. Frozen subset definitions (written before computing any of these counts)

Coordinates and separations: great-circle with cos(dec) scaling, as in wave 3.
All definitions applied separately per field using only that field's wave-3
footprint list; counts pooled only where stated.

- **S_softprov (primary provenance-proxy subset):** rows with an
  XMM/ROSAT-labelled prefix AND no Chandra-labelled row within **3.0 arcsec**
  (sensitivity counts at 5.0 arcsec reported alongside, but the primary
  verdict uses 3.0 arcsec; the 5 arcsec numbers must not be substituted
  post hoc to rescue a claim).
- **S_ROSAT (sub-subset):** rows with prefix `1RXS` (ROSAT-labelled; the only
  purely soft-band provenance label). Reported separately because its
  positional errors are ~10-30 arcsec (wave-3 RULES section 3), so a
  <=1 arcsec Roman match is not expected for a true ROSAT counterpart and
  the 3 arcsec co-listing test is weak for these rows.
- **C_hardprov (comparison group):** Chandra-labelled rows, PLUS
  XMM/ROSAT-labelled rows that DO have a Chandra-labelled row within
  3.0 arcsec. This group is labelled "hard-provenance comparison" in the
  sense of catalogue presence only; it is not a hard-spectrum sample.
- Every footprint row falls in exactly one of S_softprov / C_hardprov /
  other-prefix. The partition is exhaustive and the counts must sum to the
  wave-3 totals (113 + 2).

## 3. Roman counterpart criteria (reuse of the wave-3 <1 arcsec excess tier)

Reused read-only from `work/muse_xray/match_dedup_real_{1049,1062}.csv` and
`match_dedup_all_{1049,1062}.csv` (shift 0 = real; shifts 1-4 = +-40 arcsec
shifted controls with the same Roman cuts: det_significance>=5, psf_flux>0,
psf S/N>=3, deduplicated per filter on a 1-arcsec grid).

- **Primary counterpart tier: separation <=1.0 arcsec** to the nearest
  deduplicated Roman source (the tier where wave 3 found the only excess).
- Secondary tier: <=3.0 arcsec (reported, labelled mostly-chance per wave 3).
- Real vs shifted counts at <=1 and <=3 arcsec are reported per subset per
  field, reusing the wave-3 shifted rows (valid because the shifts,
  footprints and Roman cuts are identical; subset membership of a shifted
  row is defined by its unshifted source's frozen subset label, and a
  shifted row is counted only if it was in-footprint in wave 3 — the wave-3
  `in_footprint` flag). Excess = real - mean(shifted). A subset "excess"
  requires real > every individual shifted count; no Poisson headline will
  be computed from n<=5 cells without also stating the raw counts.

## 4. Classification criteria (Roman colours/sizes + SIMBAD/NED types)

For each S_softprov member with a <=3 arcsec Roman match, classification uses
ONLY: (a) wave-3 `classification_match3.csv` SIMBAD/NED 3-arcsec cones at the
Roman position (74/74 answered in wave 3; reused, stated), and (b) the wave-3
`filtinfo_json` per-filter Roman data (mag from psf_flux, is_extended,
semimajor, variability flag) in `match_dedup_real_*.csv`.

Frozen classes:
- `known-AGN-like`: nearest SIMBAD type at the Roman position (<=1 arcsec)
  in {AGN, AG?, QSO, Sy1, Sy2, BLL} or a wave-3 NED cone entry of AGN class.
- `host-galaxy`: nearest SIMBAD type in {G, rG, EmG, ...galaxy} (<=1 arcsec),
  or Roman row `is_extended=true` in every available filter.
- `stellar`: nearest SIMBAD type is a star class {*, PM*, WD*} (<=1 arcsec)
  and Roman row point-like.
- `X-only`: nearest SIMBAD type <=1 arcsec is `X` itself (the X-ray source;
  no separate optical class within 1 arcsec).
- `unclassified-counterpart`: none of the above (including no SIMBAD entry
  within 1 arcsec of the Roman position).
Colours reported where wave-3 data allow (1049: F062-F158; 1062: available
filter pairs from filtinfo). Colour is descriptive only; it is NOT a
supersoft/blackbody diagnostic and no temperature will be inferred from it.

Fresh external checks (Section 5) may ADD a SIMBAD type for an object;
classes above are then updated only as a dated amendment stating both values.

## 5. Fresh queries, controls, and failure rules (frozen)

External queries ONLY: SIMBAD Harvard TAP and NED TAP, read-only, generic
User-Agent, <=2 concurrent per host (this agent issues them sequentially),
no personal details. VizieR: ONE retry only (TAP_SCHEMA must-return control,
60 s timeout, stated in advance); on timeout/failure record NOT CHECKED —
no scraping, no substitute mirror hunt beyond that single retry.

- SIMBAD must-return control before trusting any cone: `main_id='M 31'`
  must return a row. If the control fails, all fresh SIMBAD results are
  recorded NOT CHECKED and classification falls back to wave-3 reuse.
- Fresh SIMBAD cones for every S_softprov member (controls in the sense of
  re-verifying identity/otype): radius 3 arcsec for XMMC/XMMU/2XMM rows,
  30 arcsec for 1RXS rows (ROSAT positional uncertainty). Record main_id,
  otype, separation of the nearest X row and of the self-match.
- NED cones: only for S_softprov members with a <=1 arcsec Roman counterpart
  whose wave-3 classification is `unclassified-counterpart` or `X-only`
  (i.e. where classification is actually needed), 5 arcsec at the Roman
  position. Any NED timeout is recorded FAILED, not empty.
- Skydex novelty: `code/skydex/match.py` via CSV of subset positions
  (10 arcsec, as in wave 3) before any novelty wording.

## 6. When a novel-subset claim would and would not be made (frozen)

Claim only classification statistics unless ALL of the following pass for a
specific object: (i) it is in S_softprov; (ii) Roman counterpart <=1 arcsec
AND the S_softprov <=1 arcsec real count exceeds all four shifted counts in
its field; (iii) its frozen class is `unclassified-counterpart` or
`stellar` (not known-AGN-like / host-galaxy / X-only-with-galaxy-host);
(iv) a pixel check (L3/L2 cutout at the X-ray position, needed stamps only)
shows a source at the position rather than a catalogue artefact.
Pixel checks are performed ONLY if (i)-(iii) pass for at least one object;
otherwise no new counterpart population is claimed and no pixel work is
spent. The latent-image test is inapplicable to multi-visit catalogue
positions (no single-date claim), as in wave 3, and will be stated as such;
if a claim ever rested on a single date it would be run.

## 7. Draft entry (frozen intent)

Draft `skydex/muse_supersoft/` as a subset/limits entry referencing PR 761
(parent wave-3 entry `roman-cosmos-edfs-xray-counterpart-search-limits`):
claim only classification statistics and the provenance-proxy limits; state
fluxes absent / VizieR not checked / ROSAT positional caveat prominently.
Credit wording per AGENTS_COMMON.md with the Muse-wave amendment
(progress-muse.md): the coordinator's Muse Ember 1.1-only rule applies to
*this coordinator's* PRs; the entry credit block uses the applicable
three-name form with Muse Ember wording as instructed in the task brief —
final wording recorded verbatim in the draft and listed in the report.
Staging: proven `if grep ...; then exit 1; fi` leftover-path test (grep
BEFORE any sed, never `! grep`), planted bad file in a scratch dry run,
offline validator, <=95 staged files and <4 MB with the script failing if
either limit is exceeded, short_description <=120 chars.

Amendments: dated lines appended below with reason and what had been seen.

## Amendment A1 — 2026-12-13 (after subset counts and fresh SIMBAD cones; no definition change)
Stats already seen at amendment time: S_softprov = 77 (1049: 75, every
XMM/ROSAT-labelled row; 1062: 2, both 1RXS), C_hardprov = 38 (all in 1049),
other-prefix = 0. No XMM/ROSAT-labelled row has a Chandra-labelled row
within 5 arcsec (nearest such row >=65 arcsec in 1049), and fresh SIMBAD
cones (77/77 answered, M31 control OK) contain a Chandra-labelled X row for
0/77 members. Interpretation downgrade, recorded before drafting: in SIMBAD
`basic` main_id space the provenance prefixes are disjoint sets, so
"lacking a hard counterpart" cannot be established from catalogue presence;
S_softprov is exactly the XMM/ROSAT-labelled group and C_hardprov the
Chandra-labelled group, and <=1 arcsec rate differences between them are
confounded by the different positional accuracies (XMM ~1-3 arcsec vs
Chandra sub-arcsec, wave-3 RULES s3). The frozen definitions are unchanged;
only the wording of conclusions is downgraded. Also recorded: in
`subset_membership.csv` the `nearest_chandra_sep_arcsec` column is 0.0
(self) for Chandra-labelled rows by construction and is meaningful only for
XMM/ROSAT-labelled rows. Fresh-cone anomaly: the two 1049 1RXS self rows were
absent from the TOP-20 cone returns (20 nearer galaxy rows returned first);
name queries confirm both exist in SIMBAD basic at exactly the wave-3
coordinates. Frozen novelty test outcome (s6): criterion (iii) FAILS — at
<=1 arcsec the 17 S_softprov counterparts classify as X-only 13, host-galaxy
3, known-AGN-like 1, unclassified/stellar 0 — so no pixel checks were run and no novel subset is
claimed. (Exact class counts are taken from `subset_matches.csv` in the
draft generator, not from this amendment text; the <=1 arcsec counter from
01_subset.py was X-only 13, host-galaxy 3, known-AGN-like 1, total 17.)
