# muse_eclipticwidebin RULES -- frozen 2026-12-14 BEFORE any pair matching by this agent

Agent muse_eclipticwidebin on kurn only (via /usr/bin/ssh kurn; NO Mac compute),
project root on kurn. Folders ONLY (writes): code/muse_eclipticwidebin/,
work/muse_eclipticwidebin/, skydex/muse_eclipticwidebin/. Read-only reuse of other
agents' files allowed; never edit them. No git/PRs/publishing/submissions.
Gates (brief, newest wins): 1 computing worker; wait while 1-min load >=40,
start NOTHING at load >=48; nice -n 19 ionice -c3; OMP_NUM_THREADS=
OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1 in os.environ BEFORE
numpy import in every script and in the shell; <=~20 GB per process.
Remote queries: Harvard SIMBAD TAP only (Gaia cones are cached, see below;
one own canary re-check query set is frozen in section Gaia), generic
User-Agent sky-eclipticwidebin/1.0, 1 concurrent request per host, timeout
180 s, max 3 attempts. No personal/identifying details in any request.
Skydex index queries are local (existing index, never rebuilt concurrently).
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".

## Novelty / dedup gate (done before freeze, on disk + brief list)
- muse_deepwidebin (DONE, PR1350): wide DR4 CPM pairs, deep fields 1049/1062/1084.
- muse_bulgewidebin (DONE local null): program 1054 bulge, own TAP cones,
  density quintiles D1-D5, displaced C1 + PM-scramble C2, U1=0. RULES/HANDOFF read.
- muse_1061widebin (DONE local null): 1061 field, cached cone, radial strata,
  C1 shifted + C2 scramble, U1 only if BOTH beaten, Tier A 45 vs controls, U1=0.
  RULES/HANDOFF read; its dual-control U1 lesson is adopted here by design.
- muse_1007widebin (DONE local null): program 1007 cones/pairs on disk.
- muse_1026widebin (local per brief; no kurn folder at freeze): program 1026.
- muse_lmcwidebin (DONE local null): program 1018 LMC, radial strata, dual control.
- muse_kepwide4 (per brief/progress): Kepler tile 1087 wide binaries DR4 PMs.
- muse_widepairs (DONE): Roman-PM vetted mover lists 1049/1062/1087, DR3 tiers.
- muse_gaiadr4ecliptic (DONE): DR4-only / vari / high-PM single sources x
  1020/1083 stationary sources; NO pair search, no PM-difference test between
  stars. Its cached DR4 cone tiles + Roman samples are reused read-only below.
- muse_eclipticpm (DONE): Roman-only PMs (Gaia-blind selection), single-source
  outliers in p04/303; no Gaia pair sample.
VERDICT: proceed with the ecliptic 1020/1083 wide-CPM pair remainder only.
No ecliptic wide-pair entry exists in the on-disk Skydex index at freeze.

## Question / headline deliverable
Wide common-proper-motion PAIRS in Roman ecliptic fields 1020/1083: pairs at
10-200 arcsec using Gaia DR4 PMs (cached cones) + Roman matches. Headline is a
ranked UNKNOWN-OBJECTS table (Tier A, min parallax SNR >= 5, unique components,
top 30) with stratum, both-control z-scores, parallax tier, Roman-match quality
and SIMBAD/Skydex disposition. NO pair is claimed bound/physical beyond the
frozen gates: wording is "common-PM pair candidate, unresolved" throughout.
Density varies strongly between ecliptic subfields (galactic-plane Orion and
one 1020 field vs high-latitude stares), so chance rates are measured PER
DENSITY STRATUM, and U1 requires beating BOTH controls (below).

## Prior exposure declared (before freeze)
Read: AGENTS_COMMON.md, PLAN_BACKGROUND.md, progress-muse.md tail, and
RULES/HANDOFF/entry of muse_bulgewidebin and muse_1061widebin, RULES/HANDOFF
of muse_gaiadr4ecliptic and muse_eclipticpm. Inspected only inventories,
column headers, row/file counts and summary counts of those works (cached
cone counts per subfield, matches_dr4 85,869 rows, Roman sample columns).
NO pair separation, NO PM difference between distinct stars, and NO candidate
identity in 1020/1083 has been computed or seen by this agent before this freeze.

## Footprint (frozen)
21 subfields exactly as in muse_gaiadr4ecliptic (read-only):
s1020_p00..p18 (19 ucd master fields), 1083_orion (irvar Orion master),
1083_303 (single-pointing stare). Subfield boxes/extents and per-field Roman
epochs are those in work/muse_gaiadr4ecliptic/footprint_audit.csv and
roman_sample_meta.csv (sha recorded in HANDOFF). A pool star's subfield is the
subfield whose cached cone file it came from (source_id deduped globally,
first subfield kept, cross-subfield duplicates counted). Pairs are formed
globally on propagated positions (only same/nearby-subfield pairs can pass
10-200 arcsec); density/control cells are per subfield as frozen below.

## Gaia DR4 cached cones (frozen; subdivide/timeout discipline + canaries)
Source (read-only): work/muse_gaiadr4ecliptic/gaia/dr4_<subfield>.csv,
aggregated from its 0.5-deg cone tiles (step 0.7 deg in Dec, 0.7/cos(dec) in
RA; general predicate, no PM/magnitude server cut; columns source_id, ra, dec,
ref_epoch, pmra/pmra_error, pmdec/pmdec_error, parallax/parallax_error,
phot_g/bp/rp, ruwe, ra_error, dec_error, astrometric_excess_noise,
visibility_periods_used). That agent's canaries C1-C4 passed (Sirius-field
cone, 2-arcsec round-trip, Algol-field vari join, M13 canary id) and its
02_cones discipline was: sequential 1-at-a-time TAP sync, timeout 180 s,
3 attempts with backoff, every attempt logged, failed tiles counted (none
FAILED in the final cache). This agent re-checks the cache before pooling:
per-subfield row counts must match that agent's summary_counts.txt, dedupe
counts are recorded, and any subfield whose aggregated file is missing/short
is reported NOT CHECKED for that subfield (no silent holes, no new TAP cone
survey substituted). One own must-return TAP canary is run before pooling:
a 0.02-deg cone at Proxima (ra 217.9586, dec -62.5607) in gaiadr4.gaia_source
must return a row with PMtot > 1000 mas/yr; failure after 3 attempts stops
the run with the DR4 branch recorded NOT CHECKED. No cone is re-queried if
the cache verifies (quota discipline, stated).

## Pool (frozen)
From the cached cones after the cache check, dedupe by source_id, then:
finite ra/dec/pmra/pmdec, pmra_error>0, pmdec_error>0, parallax_error>0,
phot_g finite; phot_g_mean_mag <= 21.5; visibility_periods_used >= 8;
pm_tot = hypot(pmra,pmdec) >= 5 mas/yr AND pm_snr >= 5 with
pm_snr = pm_tot/sigma_along, sigma_along =
sqrt((pmra*pmra_error)^2+(pmdec*pmdec_error)^2)/pm_tot; finite ref_epoch.
RUWE recorded, NO ruwe cut (stated diagnostic only).
Roman match (read-only sibling samples work/muse_gaiadr4ecliptic/roman/
sample_<subfield>.parquet; columns rid, ra, dec, mjd, ndet, snmax, best_filt,
best_flux, best_ab, ext_best, nn): propagate Gaia positions from ref_epoch
to the subfield Roman epoch (meta mjd_median -> decimal year) with DR4 PM;
nearest Roman row in the SAME subfield within 1.0 arcsec (tangent-plane
KDTree), one-to-one greedy by ascending match distance (losers counted).
Roman-pass per component requires ALL: match <=1.0 arcsec; snmax >= 10 (in
sample by construction, recorded); nn >= 0.5 arcsec where nn is finite
(1020 samples; NaN in Orion/303 samples passes with nn_missing flag, stated).
Recorded per pool star: subfield, Roman ra/dec/rid/ndet/snmax/best_ab/
best_filt/ext_best/nn, match_sep, Gaia G/BP-RP, parallax+-err, PM+-err,
ruwe, visibility_periods_used, source_id. No magnitude-difference cut.

## Density strata (frozen, before pairing)
Propagated positions per subfield. N300 = count of pool stars (same subfield)
within 300 arcsec of the star including self (KDTree ball query).
Quintile edges of N300 over the whole pool define strata D1..D5
(lowest..highest density); edges and per-stratum pool counts are computed
from the pool alone, recorded, and never moved after pair counting.
A pair's stratum = quintile of the N300 ball count at the pair midpoint
(same subfield, same catalogue) binned by the frozen edges.

## Pair gates (frozen; bulgewidebin gates adopted by design)
Unit test first: synthetic 100.0-arcsec dec and RA pairs must recover to
0.5 arcsec before counting. All unordered pairs i<j (both Roman-pass pool
stars) with great-circle separation 10 <= sep <= 200 arcsec inclusive;
dmu = |pm_i - pm_j|; sigma_vec = sqrt(sum of the four per-axis PM-error
variances); PASS iff dmu <= max(2.5*sigma_vec, 1.5 mas/yr) AND dmu <= 3.0
mas/yr. (Strict cap rationale, stated at freeze: several ecliptic subfields
sit on concentrated galactic PM distributions, where an uncapped sigma cut
passes chance pairs wholesale -- the bulgewidebin lesson, adopted openly.)
Recorded per pair: sep, dmu, sigma_vec, threshold, both PMs+errors, both
parallaxes+SNR, G/BP-RP/Roman AB per component, match_sep per component,
subfields, stratum, dG.

## Parallax tiers (frozen)
Tier A: both parallax SNR >= 3, both > 0, |plx1-plx2| <=
3*sqrt(e1^2+e2^2). Tier B: at least one SNR >= 3, no contradiction (not A,
not REFUTED). Tier C (PM-only): neither SNR >= 3. REFUTED: both SNR >= 3
and inconsistent > 3 sigma (excluded from candidates, counted/listed).
No distance claim is made from Tier B/C.

## Controls per stratum (frozen; dual control mandatory)
Identical gates/tiers/strata for controls; counts reported overall and per
D1..D5 at Tier A (headline) and by tier.
C1 displaced catalogue x20: each pool star displaced by a random vector of
length Uniform(300,600) arcsec at a random angle in its subfield tangent
plane (PM, parallax, errors, Roman-match record stay with the star;
per-star displacement, NOT a uniform shift). Seeds 1..20.
C2 PM scramble x20: (pmra,pmdec) vectors AND their errors permuted among
pool stars within the same (subfield x density-stratum) cell (positions,
parallaxes, magnitudes stay). Seeds 101..120.
z_C = (real - mean_C) / sqrt(var_C + mean_C), var = sample variance (ddof=1)
of the 20 control counts; if var+mean = 0, z = 0 with the degeneracy stated.
A stratum BEATS a control iff z >= 3 for Tier A counts in that stratum.

## U1/U2 labels (frozen)
U1 (provisional, before pixel): a Tier A pair with min(plx SNR) >= 5 whose
stratum beats BOTH C1 and C2 (z_C1 >= 3 AND z_C2 >= 3), with no SIMBAD
pair/companion entry at its midpoint and no prior Skydex pair entry at its
midpoint. Pixel (below) then confirms or demotes: U1 final requires pixel
PASS (top-10 headline pairs) -- demoted pairs are labelled U2 with reason.
Every other headline pair is U2 (chance-consistent / unresolved at the frozen
controls). U1/U2 is a control label, never a bound claim. If no stratum beats
both controls, U1 = 0 by construction and pixel stamps are NOT triggered
(stated in entry/HANDOFF, per brief).

## Headline UNKNOWN table (frozen ranking; truncation stated)
Ranked Tier A pairs with min(plx SNR) >= 5 by: min(plx SNR) descending, then
dmu/sigma_vec ascending, then sep ascending; greedy unique-component
selection (no pool star in two headline pairs); top 30 (or all if fewer).
Columns: rank, subfields, stratum, U1/U2, sep, dmu, sigma_vec, both PMs +
errors, both parallaxes + SNR, G/BP-RP/Roman AB per component, match_sep per
component, SIMBAD disposition, Skydex disposition. If zero Tier A pairs have
min SNR >= 5 the table is empty and stated; no gate is loosened. All other
pairs (Tier B/C, REFUTED, non-headline Tier A) are in bundled work tables.

## Planted test (frozen, before real counting)
102 synthetic pairs (204 stars) at planted separations 15/50/150 arcsec
(34 each), placed across at least 4 subfields including Orion and 303,
identical PMs within errors, identical parallaxes; the pair counter must
recover >= 99% through the frozen gates with separation within 0.5 arcsec
of planted. Failure stops the run. No field positive control exists (the
widepairs pairs are in other fields); absence stated.

## SIMBAD / Skydex (frozen; after controls, before pixel trigger decision)
SIMBAD Harvard TAP (simbad.harvard.edu/simbad/sim-tap/sync): must-return
control first -- a 10-arcsec cone at 2MASS J19224321+4454542
(290.6801, +44.9150) must return it (bulgewidebin A3 verified position);
failures = NOT CHECKED with reason, never empty-as-absent. For each headline
pair: components at Roman-epoch position radius 5 arcsec AND at Gaia
catalogue position radius 10 arcsec; midpoint radius max(5, sep/2) capped
60 arcsec. Record ids/types/separations. "No pair entry" = no SIMBAD object
describing the pair/companionship at the midpoint in either cone; component
known-star matches are recorded either way.
Skydex: existing index via code/skydex/match.py (never rebuild concurrently)
at midpoints and components, 10 arcsec; a prior pair entry at the midpoint
demotes the pair (flagged already_published_pair).

## Pixel stamps (frozen trigger)
Triggered ONLY if U1-provisional count >= 1 after controls+SIMBAD+Skydex.
Then the top-10 headline pairs (frozen ranking) get Roman L2/L3 stamp panels
at both components (method patterned on muse_deepwidebin/muse_1061widebin
photlib, generated in our work/, raw images deleted after rendering);
PASS = centred stellar profile at the component (visual + centre-pixel
fraction >= 0.5, recorded). FAIL/NO_PANEL demotes that pair U1 -> U2.
If U1-provisional = 0: pixel stamps are stated NOT TRIGGERED (per brief) and
no stamp is made. Latent-image test: this search rests on Gaia multi-year
astrometry + multi-epoch Roman catalogue matches, not a single Roman date,
so the predecessor-exposure latent test is stated NOT APPLICABLE with that
reason (bulgewidebin precedent); any headline component with Roman ndet == 1
is flagged in the table regardless.

## Deliverable / staging (frozen)
Draft entry in skydex/muse_eclipticwidebin/<id>/ (id frozen:
roman-ecliptic-1020-1083-wide-cpm-pairs; claim_type measurement if final
U1 >= 1 else null-result). claim: and reproduce: complete (reproduce files
list naming every staged file incl. cache provenance); images.figure for
every figure viewer; short_description <= 120 chars; house credit EXACTLY as
header. Staging script must FAIL if >95 files, >=4 MB total, any file
>500 KB, any image >150 KB, short_description >120 chars, credit mismatch,
or leftover local path/account strings (leftover test as if-grep-then-exit-1,
proven with a planted bad file in a scratch dry run; clean restage must pass).
Offline validator (skydex_repo/scripts/check_finding.py --offline on a staged
scratch copy) exit 0. Figures viewed by the agent before finalising (recorded
in HANDOFF). work/muse_eclipticwidebin/HANDOFF.md kept current.

## Amendments
(none at freeze; mechanics-only amendments may be dated here before headline
labelling, recording what had been seen; no threshold change after counts
without a dated amendment stating so.)

## Amendment A1, 2026-12-14 (mechanics only; first-run outcomes seen and stated)
Seen before this amendment: the first full-chain run completed, with
CANARY_OK=False in 00_canary (the ESA TAP endpoint returned an HTML
"Gaia ESA Archive - Temporarily unavailable" page, HTTP 200, on the single
attempt parsed before the loop broke), while the cached-cone count
re-verification passed 21/21 subfields exactly. The first run also had
gated.sh masking the child exit code (its final echo returned 0), so the
chain continued past 00_canary exit 1, and its tables.txt bundle exceeded
the 500 KB/file staging limit (Tier A full dump included at a 2000-row
threshold).
Fixes, all mechanics, no gate/stratum/threshold/ranking change:
1. 00_canary.py treats a non-200 or temporarily-unavailable response as a
   failed attempt and retries up to 3 attempts with backoff (frozen intent).
2. gated.sh now exits with the child rc (run_all set -e then stops on failure).
3. 08_bundle.py includes the full Tier A dump only at <=300 rows, else the
   first 200 rows plus a stated rebuild note (staging-limit mechanics).
The FULL chain is rerun from scratch after this amendment (deterministic
seeds unchanged), and all numbers reported in the entry/HANDOFF come from
the rerun. First-run counts were seen by the agent before this amendment
and are not used for any gate decision; the rerun is the record.

## Amendment A2, 2026-12-14 (mechanics/role clarification; outcomes seen stated)
Seen before this amendment: after Amendment A1, the rerun stopped correctly
at 00_canary (rc=1 propagated). All three canary attempts in each of two runs
returned the identical ESA "temporarily unavailable" HTML page (HTTP 200,
same byte length), while the cached-cone count re-verification passed 21/21
subfields exactly in both runs. No science gate, stratum, threshold or
ranking is changed by this amendment. Clarification of the canary role:
this search makes NO new Gaia TAP query (cached cones only, verified
against the sibling summary counts), so the load-bearing check is the cache
verification plus the sibling muse_gaiadr4ecliptic canaries C1-C4, which
passed on this same cache. 00_canary now records canary_status
(PASS/UNAVAILABLE) to canary_status.txt and gates its exit code on the
cache verification only; the canary outcome is stated in the entry and
tables.txt either way. The full chain is rerun from scratch again after
this amendment (deterministic seeds unchanged); reported numbers come
from that rerun. If the ESA endpoint recovers, canary_status will read PASS.

## Amendment A3, 2026-12-14 (staging mechanics only; after all science counts)
The first planted-bad-file test (token appended to the source tables.txt)
did NOT trip the stage script (rc=0): the leftover-path grep scanned only
the staged code dir and entry, not the assets dir. Fix: both pre-sed and
post-sed greps in stage_muse_eclipticwidebin.sh now also scan the staged
assets dir. No science gate, count, tier or entry text is changed by this
amendment; the planted test is rerun and must trip (rc=1) before the clean
stage and offline validator are accepted.
