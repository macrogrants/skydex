# HANDOFF muse_eclipticwidebin (started 2026-12-14; COMPLETE pending coordinator local check)

Agent muse_eclipticwidebin on kurn only (via /usr/bin/ssh kurn; NO Mac compute).
Own folders only: code/muse_eclipticwidebin/, work/muse_eclipticwidebin/,
skydex/muse_eclipticwidebin/. No git/PRs/publishing. Gates honoured: 1 worker,
wait while load>=40, never start >=48 (launches at load ~11-20), nice -n 19
ionice -c3, threads=1 before numpy in every script and shell. No
muse_eclipticwidebin process alive at finish (ps checked in final sweep).

## Dedup (before freeze, on disk + brief list)
deepwidebin PR1350 (1049/1062/1084), bulgewidebin (1054 local), 1061widebin
(1061 local), 1007widebin (1007 local), 1026widebin (1026 local), lmcwidebin
(1018), kepwide4 (1087), widepairs (Roman-PM lists), gaiadr4ecliptic (single
sources in 1020/1083; its cached cones/Roman samples reused read-only here),
eclipticpm (Roman-only PMs). Disjoint by footprint/measurement. See RULES.md.

## Rules / freeze
RULES.md frozen 2026-12-14 BEFORE any pair matching (sha256 at freeze
7da1ba139c3a5b07fc55f248e56f1faf283c8fb53f96e75394be00c4502b1cfd; footprint
audit sha aa87a0c5..., roman meta bd80c3b2..., sibling summary 0e0abfd9...).
Method adopted by design from siblings: bulgewidebin pair gates
(dmu <= max(2.5 sigma,1.5) and <=3.0 mas/yr) + N300 density quintiles;
1061widebin dual-control U1 lesson (BOTH C1 displaced and C2 PM-scramble
z>=3 in stratum for Tier A, plus SIMBAD/Skydex/pixel).
Amendments (all mechanics, dated in RULES.md, final sha256
cf3b5f0a102f161260b5b0e4eee1539839e6da85d3d864d418c8b331be498d5f):
- A1: canary ESA-unavailable retry handling, gated.sh rc propagation
  (first run had masked rc), bundle Tier A cap 300 rows. Full chain rerun.
- A2: canary recorded UNAVAILABLE (ESA endpoint returned its
  temporarily-unavailable HTML on all attempts in two runs); 00 gates on
  cache verification (21/21 exact) since no new Gaia query is depended on;
  sibling canaries C1-C4 passed on this cache. Full chain rerun again;
  all reported numbers are from the final rerun (deterministic, identical
  counts to earlier runs at every science step).
- A3 (staging only, after counts): stage leftover grep extended to the
  assets dir after the first planted test failed to trip (rc=0 hole);
  rerun planted test trips rc=1 (see Draft section).

## Search performed (counts, depth)
- Gaia DR4 cached cones (gaiadr4ecliptic tiles, read-only): 21 subfields
  (s1020_p00..p18, 1083_orion, 1083_303), 508 cache files, 0 FAILED markers.
  This agent re-verified per-subfield rows vs sibling summary: 21/21 exact
  (cache_check.csv; e.g. p06 19,942, Orion 66,593, 303 19,812).
- Own Proxima canary: UNAVAILABLE (ESA temporarily unavailable page x3).
- Pool gates: G<=21.5, vis>=8, PMtot>=5, PM SNR>=5, propagated to subfield
  Roman epoch, Roman match <=1.0 arcsec 1:1, snmax>=10, nn>=0.5 where finite.
  Pool 47,415 stars (per-subfield 806-4,784; Orion 4,713; 303 4,088);
  21,953 with parallax SNR>=3. Density edges N300 [3,58,94,121,167,339].
- Unit test PASS (100.000/100.000 arcsec). Planted BEFORE real counting:
  102/102 pairs at 15/50/150 arcsec recovered, separation within 0.5 arcsec
  102/102.
- Pairs passing frozen gates: 38,149 (Tier A 1,774, B 14,902, C 21,473;
  REFUTED 1,165 excluded/counted).

## Real vs controls (Tier A; z=(real-mean)/sqrt(var+mean))
D1 real 203 | C1 246.7+-20.0 z=-1.71 | C2 253.7+-16.7 z=-2.20
D2 real 242 | C1 212.7+-14.7 z=+1.42 | C2 374.1+-15.3 z=-5.35
D3 real 288 | C1 221.8+-16.4 z=+2.99 | C2 474.1+-26.8 z=-5.39
D4 real 357 | C1 235.3+-20.5 z=+4.75 | C2 681.0+-36.2 z=-7.26
D5 real 684 | C1 337.7+-21.1 z=+12.37 | C2 1246.5+-42.9 z=-10.12
TOTAL A 1774 vs C1 1254.0+-22.7 (z=+12.36) vs C2 3029.2+-55.2 (z=-16.10).
Reading: C1 and C2 are discordant in every stratum; C2 (PM scramble at fixed
positions/parallaxes) exceeds real everywhere for Tier A, so NO stratum beats
both controls -> U1=0 by the frozen rule (same discordant pattern as
bulgewidebin). Tier B/C/total tables in tables.txt show the same
control-discordance; Tier C has no parallax support and is diagnostic only.
- Headline UNKNOWN table: 30 ranked Tier A pairs (min plx SNR>=5, unique
  components), ALL U2. Rank1: s1020_p05, sep 94.5 arcsec, dmu 0.065,
  plx 3.754/3.755 (min SNR 557) -- individually striking, deliberately NOT
  promoted: the frozen population rule decides. Ranks 13 and 18 have Skydex
  midpoint hits (10 arcsec) in headline_flags.csv; all other midpoints clean.
- SIMBAD (Harvard TAP, control PASS: returns 2MASS J19224321+4454542):
  5 cones per headline pair (components Roman 5 arcsec + Gaia 10 arcsec,
  midpoint capped 60 arcsec); no midpoint pair/companion-type flag on any
  headline pair (simbad_headline.csv). Skydex: existing index, 10 arcsec
  cones at midpoints+components; only ranks 13/18 midpoint HITs.
- Pixel: NOT TRIGGERED (U1 provisional = 0 at the frozen dual-control gate),
  stated per pair in the entry table and in pixel_log.csv. No stamp made,
  per brief. Latent test not applicable (Gaia multi-year + multi-epoch
  Roman catalogue sources; ndet per component in tables.txt full columns).

## Figures (viewed by agent from kurn copies)
- counts_real_vs_controls.png: clear; C2 (green) exceeds real in D2-D5,
  C1 below real in D3-D5 -- discordance visible. Main figure.
- footprint_headline.png: pool+midpoints across all subfields; at global
  RA/Dec scale each ~1-deg subfield is a tight clump and pool points sit
  mostly under the red midpoint circles (stated; gaps are unobserved sky).
- sep_vs_dmu.png: Tier A cloud + 30 headline crosses, clear.
All three viewed (non-blank), sizes 33/40/89 KB.

## Draft / staging
skydex/muse_eclipticwidebin/roman-ecliptic-1020-1083-wide-cpm-pairs/
(entry + tables.txt 199,268 B in final rerun + 3 figs). claim_type
null-result, batch_count 30, U1=0. Credit EXACT house lines (stage greps).
claim:/reproduce:/images.figure complete incl. cache provenance.
Stage tests on kurn (scratch_stage): planted bad token in source
tables.txt first gave rc=0 (grep-scope hole, Amendment A3); after the fix
the planted stage fails rc=1 at the pre-sed leftover test
(stage_planted2.log), source tables restored sha-verified, clean restage
rc=0: 21 files, 467,360 bytes, short_description 117 chars (limits 95 /
4 MB / 120; images 33-89 KB <=150 KB; tables.txt 199,268 B <=500 KB).
Offline validator (skydex_repo/scripts/check_finding.py --offline on the
staged scratch entry) rc=0 (validator.log). This HANDOFF was then updated
with these outcomes and restaged clean (final stage_clean3.log).

## Not checked
RVs; Gaia DR4 NSS membership; pairs with G>21.5 / PM<5 / PM SNR<5 / vis<8;
pixel stamps (not triggered, per brief); latent predecessor test (N/A with
reason); SIMBAD/Skydex for non-headline pairs; own Proxima canary (ESA
endpoint UNAVAILABLE throughout this run -- recorded, cache+sibling
canaries carry the mechanics evidence). Faults disclosed: A1/A2 mechanics
above; first-run gated rc masking; bundle initially 1.28 MB (fixed, A1).
Next: coordinator local check per wave-12 rule (null-result: local only
unless coordinator decides otherwise); no PR opened by this agent.
