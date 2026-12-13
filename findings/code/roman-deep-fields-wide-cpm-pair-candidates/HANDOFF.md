# HANDOFF muse_deepwidebin (started 2026-12-13 21:46 UTC; COMPLETE)
Rules frozen BEFORE pairing: RULES.md 2026-12-13 21:46 UTC. Amendments:
A1 ranking/headline subset (after counts, before SIMBAD/Skydex/pixel),
A2 SIMBAD DR4-position supplementary cones. Gates honoured: 1 worker,
launch only load<26 stricter bound (brief <40/never>=48; loads 15-41 seen,
held at 40-41), nice -n 19 ionice -c3, threads=1 before numpy.
Scope/dedup: deep fields 1049/1062/1084 only. widepairs = Roman-PM vetted
lists (86 stars) + DR3, 9 pairs, overlap with this search = 0 (its COSMOS
components absent from DR4 pool, nearest 16-29 arcsec; positive control
recorded not recovered in pool). kepwide4 = Kepler tile 1087, no overlap.
gaia4new cached DR4 cones reused read-only (no new DR4 queries for pool).
Pool (DR4 PM>=5mas/yr & S/N>=5, G<=21.5, RUWE<1.4, Roman match <=1.5arcsec
sn158>=10): 1049:2,069 1062:2,073 1084:7,890.
Frozen gates 10-200arcsec, dmu<=max(3sig,2) & <=6: real 826/650/4,076;
Tier A 78/82/660 vs shifted(x20) 62.5+-8.7 / 59.2+-8.5 / 614.0+-22.4;
per-density-stratum counts in summary_counts.csv/tables.txt (excess in
mid/high strata, none in lowest). REF pairs 49/79/652 excluded.
Planted test: 102/102 recovered at planted seps before real counting.
Headline UNKNOWN table: 30 ranked Tier A (min plx S/N>=5, unique comps,
top10/field). SIMBAD: no pair-type entry at any midpoint; nearest star
per component recorded (HD 163183 for 1084_1c1 via DR4-pos cone).
Skydex: no pair entry; component table coincidences listed.
Pixel (top-10 pairs, 20 stamps VIEWED): 17 centred PASS (mostly saturated,
peakfrac void), 1084_1c1 offset FAIL, 1084_2c2 NO_PANEL (n158=1) -> both
pairs demoted in table; 1062_2c2 n158=1 saturated 2-filter, latent excluded
by brightness argument, predecessor test NOT run (flagged in entry).
Draft: skydex/muse_deepwidebin/roman-deep-fields-wide-cpm-pair-candidates/
claim_type new discovery, batch_count 30, exact Ember credit.
Staging: 21 files, ~420KB (restage after final montage), scratch dry-run
PASS, planted-bad-path test exit 1 then clean restage, offline validator
exit 0. Figs viewed: counts, sep-dmu, pixel montage (regenerated x3).
Not checked: RVs, DR4 NSS tables, pixel stamps beyond top-10 pairs,
predecessor latent test for 1062_2c2. No bound-orbit claim made.
Faults: stratum mask bug in first 02 run (fixed+rerun before use);
pixel f-string quote loss in heredoc (patched); SIMBAD name parsing
first pass picked neighbour galaxies (07b nearest-star fix + 07c bundle).
