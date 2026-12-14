# HANDOFF - muse_gaiadr41026pm - COMPLETE (search executed via AIP mirror) 2026-12-14

Agent muse_gaiadr41026pm (Muse Ember 1.1), kurn ONLY (no Mac compute;
figs scp-viewed only). 1 worker, gates wait>=40 never>=48 rechecked per
step, nice -n 19 ionice -c3, threads=1 before numpy. Folders ONLY:
code/muse_gaiadr41026pm/, work/muse_gaiadr41026pm/,
skydex/muse_gaiadr41026pm/. No git/PRs.
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".

## History
1st run: DR4 NOT CHECKED (ESA TAP unavailable HTML page, 136 logged
responses, 4 retry rounds 09:39-10:26Z) -> fallback draft via
07_notchecked_entry.py (discarded on resume; fig_parent removed from
entry dir, entry/tables overwritten by 06).
Resume (coordinator-directed): ESA-first -> AIP partner async TAP
(https://gaia.aip.de/tap/async) per muse_gaiadr4eclipticxp A2/A4,
Amendments A3-A3d in RULES.md (endpoint switch once per run, identical
Barnard row required: source_id string-exact 4472832822427129472 +
pmra/pmdec/parallax within 0.01 of ESA cached row; canary TOP 5000;
columns query simplified; ref_epoch quote bugfix after discarded rc=1).
No gate/sample/tier changed. SSH signing outages (~14:45-15:01Z) and
SIMBAD Harvard 503 (first 05 run) were transient; 05 rerun passed.

## Result (frozen gates, executed)
- TAP endpoint used: AIP async (ESA unavailable page on every attempt).
  Canaries ALL PASS: Barnard 110 rows maxPM 10395.25 identical row PASS,
  Proxima maxPM 3859, field cone 1051 rows, 2as round-trip PASS.
- DR4 padded box rows 18,115 (6 cones 23,587-27,351 pre-filter, failed=[]),
  ref_epoch median 2017.5, has_pm 17,422. Roman epoch yr 2026.808 asserted.
- Bright parent 7,562: primary both-ways matches 6,602 (frame offset
  -0.0007/+0.00004 arcsec). Faint stratum primary 810/7,100 (context only).
- PMOUT100 (PMtot>100, SN>=5): real 3 vs shifted [0,0,0,0]. PMOUT50: 10 vs 0.
- Tier A primary 1,745. Runaway pre-pixel (vtan>=250, SN>=5, ruwe<=1.4):
  real 12 vs shifted [1,0,0,0]; >=400: 0. Margin 200-250: 32.
  PM scramble (200, seed 20261214): real>=250 12 vs scramble 88.75+-6.33
  (max 106); >=400 real 0 vs 25.55+-3.80. NO population excess over the
  scramble null (stated in entry claim); shifted positional controls are
  clean (real 12 vs 0-1), so candidates rest on per-object gates only.
- Pixel (same single F146 exposure): 12/12 prepixel PASS automated
  (centroid <=0.12px). Latent NOT CHECKED (single exposure, by design).
- SIMBAD (Harvard, canary pass on rerun): rid6700 HIT<2as =
  KNOWN-SIMBAD (ZTF J185049.05+382551.3, RS*, 0.3as), excluded.
  Other 45 union rows: no SIMBAD<30as. Skydex 10as: 0 matches (46 rows,
  index 8bcc2c09 2026-12-14). NED not checked (not in brief).
- RUNAWAY-CANDIDATE (R1-R7 all pass): 11 objects, vtan 254-382 km/s,
  PMtot 14-36 mas/yr, parallax 0.18-0.52 mas (Tier A SN 5.1-14.4),
  distances 1.9-5.6 kpc, F146 16.2-17.7, all S1<=18 stratum. Per-object
  rows in entry + tables.txt (verdicts.csv). Robust vtan-2sig>=250:
  subset flagged in tables (vtan_err in entry lines). No HVS (>=400) claim.
- PMOUT100 Tier-A context objects: 2 tabled (verdict PMOUT100-TIER-A),
  plus margin 32 tabled. No claim beyond tier for any of them.

## Draft + staging (success entry via 06)
Entry: skydex/muse_gaiadr41026pm/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/
(claim:, reproduce: naming run_all + 01-06 + RULES + HANDOFF + tables +
2 figs + 11 stamps, images.figure, short_description 78 chars).
Candidate stamps viewed (rid9150, rid3513 centred PSFs; figs viewed:
fig_counts real-vs-shifted, fig_pm_vtan candidates circled at top).
- Stage clean rc=0: 24 files, 785,215 bytes (limits enforced in script).
- Planted-bad-file: PLANTEDBAD line in source 01 -> stage rc=1 pre-sed
  if-grep; restored, restaged rc=0.
- Offline validator exit 0: dedup CLEAR 0/1000, viewer CLEAR, code
  CLEAR (23 files, 749KB), external SKIPPED.
Fallback 07 builder retained in code/ but NOT staged (stage cp list
01-06 only). Scratch checkout deleted after validation.
Per wave-12 rule: coordinator checks locally (11 candidates passing
all frozen gates = confirmed finding class) and decides PR.

## Not checked / limitations
NED not checked. all_source_astrometry-only sources not covered.
Roman PM impossible (single exposure): DR4 PMs are Gaia measurements;
Roman cross-check is position coincidence + same-exposure stamp only.
Parallax distances are 1000/plx (Lutz-Kelker caveat in entry tables).
Scramble null exceeds real tail: no population claim made.
SSH/SIMBAD transient outages noted above (both recovered on retry).

## Files
code/muse_gaiadr41026pm/: 01_inventory, 02_query, 03_match, 04_pixel,
05_cones, 06_make_entry, 07_notchecked_entry (fallback, unstaged),
run_all.sh, resume_chain via work/resume_chain.sh.
work/muse_gaiadr41026pm/: RULES.md, HANDOFF.md, counts/verdicts/
match/pixel/cone tables, gaia/ caches (cones+canaries+inventory),
resume_chain*.log, retry_tap.log (first-run outage evidence).
skydex/muse_gaiadr41026pm/: stage script + entry dir (md, tables.txt,
fig_counts.png, fig_pm_vtan.png, 11 stamp-*.png).
