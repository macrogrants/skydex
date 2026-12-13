# HANDOFF muse_gaiadr4exobulge — updated 2026-12-13

Cap honoured: 1 computing worker, load<27 gate checked before launches (loads
seen 12-20), never >=32, nice -n 19 ionice -c3, thread vars=1 before numpy.
Folders only: code/muse_gaiadr4exobulge, work/muse_gaiadr4exobulge,
skydex/muse_gaiadr4exobulge. No git/PRs/publishing/submissions.

## Novelty gate (done, on disk)
muse_gaia4nss RULES/HANDOFF read: gaiadr4 exoplanet list x 1049/1062/1084
only, no 1054. Proceeding with the 1054 remainder is not a duplicate.

## Result (per-host verdicts first)
- Inventory (00, 2026-12-13T06:27Z, before freeze): gaiadr4.gaia_exoplanet_
  candidates 9,595 global (own COUNT PASS); gaiadr4.vari_planetary_transit
  1,007 global (PASS; period/depth/duration fields, units/epoch unstated in
  TAP_SCHEMA); gaiadr4.rvs_transit_description COUNT UNAVAILABLE HTTP408 x3
  (TOP5 OK) - excluded per frozen rules (CCD arrays only, no ephemeris).
- RULES.md frozen 2026-12-13 BEFORE any bulge cone/box count or matching.
- Controls PASS: vari/exo TOP1 joins n=1; bulge 0.1-deg cone n=20. Vari global
  join fetched 1,007/1,007. Own TAP exo bulge-box cross-check n=3 reproduces
  the gaia4nss cached-global-join in-box source_ids exactly.
- Footprint: exo 9,586 joined global -> 3 in box -> 1 in footprint union;
  vari 1,007 -> 0 in box -> 0 in footprint (nearest vari row 2.89 deg from
  box centre).
- Per-host: Gaia-ASOI-00486 (4057563292254490752, G=11.22, BP-RP 0.95,
  plx 6.03 mas, origin ExoProba;PDark) PRIMARY match sep 0.0096 arcsec,
  tile 14_30, nn_d 0.215 arcsec; Roman tile refs all NaN (saturated).
  LC verdict INSUFFICIENT-LC (no F146 night-2 entry within 0.5 arcsec;
  diagnostic none within 10 arcsec). T1/T2/T3, scrambles, inverted,
  injections therefore not run (no sufficient series; bulgetransit prior
  sensitivity quoted in entry/tables).
- Other in-box exo rows ASOI-04086 / ASOI-03886: in box, outside footprint
  union (coverage gaps). Shifted controls: exo real 1 vs shifts 1/1/1/1;
  vari 0 vs 0/0/0/0.
- Disposition (05): Skydex cone (index c6143cc7, control AT2026amvp PASS)
  0 matches in 10 arcsec. NEA TAP box (controls HAT-P-7 b / TOI-700 PASS):
  pscomppars 109, toi 2 in box; nearest to host 2768 / 5165 arcsec, none
  within 2 arcsec. SIMBAD (Algol control PASS, Harvard endpoint after
  mechanics amendment - first DISTANCE-form attempt timed out both
  endpoints, retained in raw/disposition_log.txt): TYC 6840-135-1 [*]
  sep 0.7 arcsec; [SBM2001] 35 [X] sep 9.8 arcsec. Not in gaiadr4bulgepm
  candidate tables present at disposition time.

## Draft
skydex/muse_gaiadr4exobulge/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/
(entry .md + tables.txt; figures fig_footprint.png 63,550 B and
fig_host_zoom.png 148,451 B in skydex/muse_gaiadr4exobulge/); stage script
skydex/muse_gaiadr4exobulge/stage_muse_gaiadr4exobulge.sh. Both figures
viewed directly. Staging/validator results appended below after the run.

## Failures / not checked
- Pixel dip test not run (frozen: pixel only for DIP-CONSISTENT finalist; none).
  Latent test inapplicable (no pixel claim).
- Injections not run (no sufficient LC series) - stated, prior quoted.
- Epoch folding at vari_planetary_transit transit_reference_time not done
  (epoch/units unstated in TAP_SCHEMA); no in-footprint vari hosts anyway.
- rvs_transit_description COUNT unavailable (HTTP408); table excluded by rules.
- SIMBAD CDS endpoint returned 404; Harvard endpoint used (control PASS).
- Scripts 00-07 + bls_lib.py (copied read-only from muse_bulgetransit) +
  run_all.sh in code/muse_gaiadr4exobulge/. Roman tile sample parquet
  (47M rows, 1.3 GB) retained in own work/tables (not staged; rebuilt by 01).

## Staging / validator (2026-12-13, scratch checkout in own work folder, deleted after)
- First clean stage FAILED the pre-sed leftover-path test on this agent own
  scripts (hardcoded absolute project paths in ROOT= lines) - fixed to
  relative ROOT (dirname-based) in all 8 own scripts + path wording in
  RULES.md; entry regenerated (batch_count omitted: validator requires
  integer >=2 or omission, and 0 objects are claimed).
- Planted-bad-file proof: bad line appended to source tables.txt -> stage
  FAILED exit 1 at the pre-sed if-grep test; plant restored; clean restage
  exit 0: 16 files, 332,947 bytes (limits 95 files / 4 MB / 500 KB per file /
  150 KB per image; short_description 119 chars).
- Offline validator (skydex_repo/scripts/check_finding.py --offline, scratch
  findings copy): exit 0, all CLEAR (dedup 0/769 existing, viewer figure,
  code-and-calculations 15 files 309 KB; external catalogues SKIPPED offline).
  Log: work/muse_gaiadr4exobulge/validator_offline.log.
- Figures fig_footprint.png (63,550 B) and fig_host_zoom.png (148,451 B)
  viewed directly by the agent before staging.
- Scratch checkout removed after validation. No git/PR/publishing by this agent.
