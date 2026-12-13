# HANDOFF: muse_gaia4new (wave 8) — COMPLETE 2026-12-13

Cap honoured: 1 computing worker, load<35 re-checked before each launch
(loads seen 13.9–17.9), nice -n 19 ionice -c3, thread vars=1 before numpy.
Folders only: code/muse_gaia4new/, work/muse_gaia4new/,
skydex/muse_gaia4new/. No git/PRs/submissions.

Coordinator steering noted (2026-12-13, user instruction): focus on novel
objects from the Gaia DR4 x Roman correlation; do not spend remaining
effort on limits/census completeness; pixel-check candidates first; keep
limits material compact only if no candidate survives; do not loosen
frozen cuts. Followed: ranking by parallax/PM S/N, extra pixel stamps for
the top-ranked candidates, and the draft is a compact candidate-population
entry because no distance-supported nearby/WD object survives.

## Result (scoped entry drafted, coordinator decides publication)
- TAP inventory FIRST (01): ESA TAP_SCHEMA 368 tables; gaiadr4.gaia_source
  listed (123 columns incl. pmra/pmdec+errors, parallax+error, ref_epoch
  =2017.5 for all queried rows). Must-return controls PASS on the DR4
  table itself: Sirius-field 0.1deg cone = 5 rows, 2arcsec round-trip = 1.
- Query path: BETWEEN boxes hit the server 60 s cap (sync HTTP 408;
  async UWS ABORTED at 60 s — documented in dr4_query_log.txt, RULES A1).
  Successful path = overlapping 0.5deg CIRCLE cones on sample footprints
  (RULES A2): unique DR4 rows 1049: 37,607; 1062: 23,392; 1084: 66,307.
- Matching (03; 1" propagated primary/catalogue tiers, PM propagated from
  ref_epoch: DR4 2017.5, DR3 2016.0; identical radii both releases):
  DR4 matched 2,618/2,450/11,483 vs DR3 2,488/2,391/11,209 (of
  3,372/2,902/14,100). Frozen new definition (DR4 matched + plx or PM
  S/N>=3 + no DR3 match + not in pm lists): **101** (1049: 50 = T1 16 +
  T2 34; 1062: 6 = 0+6; 1084: 45 = 5+40). DR4-new but S/N<3: 81/54/239.
  Shifted +-60" controls: new counts 0–1 (1049), 0 (1062), 0–2 (1084)
  per shift — real excess is genuine.
- Character of the 101: median DR4 G 21.0 (range 19.24–21.62), all pass
  PM S/N>=3 (totals 3–40 mas/yr, max rid104848 39.9), only ONE passes
  parallax S/N>=3: 1084 rid5576 (plx 3.156+-0.318, S/N 9.9). Prior DR3
  triage: unexplained 65, transient-like-single-visit 19,
  artefact-spike-single-exposure 11, DR3-extended-tier 6. None in pm
  lists (excluded by definition). Skydex cones (match.py, index
  c6143cc7 2026-12-13, 793 findings, 10"): 5 matches/2 findings; only
  rid5839 coincides (0.01") with a published grism-candidate table row.
- Pixel subset (18 stamps, 05_pixels): 15 PASS centred stellar PSF
  (incl. brightest per field and top-PM/plx multi-visit objects);
  3 FAIL blended companions next to saturated stars: 1049 rid485053,
  rid127468; 1084 rid5576. The sole parallax case is a 1" DR4 pair
  (G19.52 plx 0.86+-0.16 / G21.62 plx 3.16+-0.32, similar PMs; Roman
  rids 5558+5576) — discrepant component parallaxes, blended stamp:
  NOT claimed as a nearby object. No WD-like candidate (BP-RP<1 objects
  have red Roman colours and insignificant parallaxes).
- Latent: populations are multi-visit catalogue sources (latent test
  inapplicable per RULES); single-visit minority flagged (nep==1: 30,
  nexp<=2: 24 of 101); 1084 candidates vs pop_sky latent catalogue:
  0 within 1" (min 1.97"). Predecessor-exposure test NOT run per object.
- Materially improved (both-matched, S/N crosses 3 in DR4): 1,451
  (325/158/968) — recorded in summary/materially_improved.csv, not
  claimed as new objects (steering: novel objects only).

## Draft
skydex/muse_gaia4new/roman-deep-fields-gaia-dr4-new-match-search-limits/
entry + 3 PNGs + tables.txt; stage script
skydex/muse_gaia4new/stage_muse_gaia4new.sh (grep-before-sed).
Credit: Muse Ember 1.1 wave wording (frozen in RULES).
Staging proven: scratch dry-run staged 20 files, 307,146 bytes,
short_description 110 chars; planted-bad-path proof (temporary line in
07_draft.py) exited 1 at the pre-sed grep, plant removed and restaged;
offline validator (scripts/check_finding.py --offline) exit 0 on the
scratch tree (dedup there is vs the scratch tree only; the live-index
cone dedup is the match.py result above). Limits: 20<=95 files,
307 KB <4 MB, largest file tables.txt 34 KB <=500 KB, images <=73 KB
<=150 KB.

## Failures / not checked
- DR4 BETWEEN-box sync/async queries: server 60 s cap (408/ABORTED) —
  worked around with cone queries (A2); all DR4 tables inventoried via
  TAP_SCHEMA columns, but only gaiadr4.gaia_source queried in fields.
- DR4 vs DR3 source_id cross-identification not used (position matching
  only; IDs are release-specific in the cached comparisons).
- Pixel stamps for 83 of 101 candidates (subset of 18); SIMBAD not
  queried; per-object latent predecessor test not run (see above);
  parallax zero-point/Lutz-Kelker not applied.
- Scripts: code/muse_gaia4new/01,02,02b,02c,02d,02e,03,04,05,06,07 +
  photlib.py (copied from gaiaorphans, own CHAIN_DIR) + run_all.sh.
  Outputs in work/muse_gaia4new/ (~35 MB incl. cached DR4 cone rows,
  match parquets, pixel PNGs; TAP_SCHEMA column CSVs cached in gaia/).
