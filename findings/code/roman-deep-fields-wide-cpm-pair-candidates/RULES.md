# muse_deepwidebin RULES — frozen 2026-12-13 21:46 UTC, BEFORE any pair matching by this agent

Topic: Wide binary pairs in deep fields (Roman programs 1049 COSMOS,
1062 EDFS, 1084 PFAC): common-proper-motion pairs using Gaia DR4 PMs
(cached cone queries) + Roman positions/colours. No bound-orbit claim
beyond the frozen gates below.

## Dedup vs prior agents (read before freeze, on disk)
- muse_widepairs (DONE 2026-12-12, limits PR staged): wide 10-200 arcsec
  CPM pairs from ROMAN pm vetted mover lists only (COSMOS final 76,
  EDFS candidate 10, Kepler 772), Gaia DR3 check. 9 pairs pass, 0
  gaia_confirmed. THIS search differs in measurement and pool: ALL
  Gaia DR4 sources in the cached deep-field cones with significant PM,
  matched to Roman merged catalogues — not the pm vetted lists, not
  Roman PMs. Overlap with the widepairs 9 pairs will be flagged per pair
  (components matched by position); such pairs are recorded
  already_paired_widepairs and are not headline new candidates.
- muse_kepwide4 (wave 12): wide binaries in the KEPLER tile with DR4 PMs.
  Different field (1087 Kepler, not 1049/1062/1084). No overlap.
- muse_gaia4new (DONE 2026-12-13): DR4-vs-DR3 new individual matches in
  the gaiaorphans bright sample (F158<=20) in these same fields; no pair
  search. Its cached DR4 cone tables
  (work/muse_gaia4new/gaia/gaia4_{1049,1062,1084}.csv; 37,607 / 23,392 /
  66,307 unique rows; 0.5deg CIRCLE cones on the sample footprint
  expanded 0.1deg, RULES A2 there) are reused READ-ONLY here — the
  caches mandated by the brief. No new DR4 TAP queries for pool building.
- muse_gaiaorphans / pm lists: individual movers already published
  (PR 532/533/564, PR 825). Component being a known mover does not
  remove a pair; it is flagged. The claim here, if any, is the pairing.

Prior exposure declared: I inspected only file inventories, column
headers, row counts, AGENTS_COMMON.md, progress-muse.md (widepairs /
kepwide4 / gaia4new sections), muse_widepairs RULES+HANDOFF, and
muse_gaia4new RULES+HANDOFF. No pair separations, no PM differences
between distinct stars, and no candidate identities were looked at
before this freeze. One inherited note: gaia4new found a 1-arcsec DR4
pair in 1084 (rid5558+5576, discrepant parallaxes) — below the 10 arcsec
floor here, excluded by construction.

Machine gates (brief, stricter than AGENTS_COMMON defaults where they
conflict): 1 computing worker only; start a worker only while 1-min
load <40 (never start at >=48; also never start a new worker at >=26
per AGENTS_COMMON wave gate — the stricter bound binds); nice -n 19
ionice -c3; OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
NUMEXPR_NUM_THREADS=1 in shell AND in every script before numpy import.
Folders only: code/muse_deepwidebin/, work/muse_deepwidebin/,
skydex/muse_deepwidebin/. No git/PRs/submissions. Outside queries
read-only, generic UA muse-deepwidebin/1.0, <=2 concurrent per host.

## 1. Pool (frozen)
Per field separately (1049, 1062, 1084), from the cached DR4 cones above:
- finite ra, dec, pmra, pmdec, pmra_error>0, pmdec_error>0, parallax_error>0;
- phot_g_mean_mag <= 21.5 (finite);
- ruwe < 1.4 or ruwe missing (missing kept, flagged);
- pm_tot = sqrt(pmra^2+pmdec^2) >= 5 mas/yr AND pm_snr >= 5, where
  pm_snr = pm_tot / sqrt((pmra*pmra_error)^2+(pmdec*pmdec_error)^2) * pm_tot
  i.e. pm_tot^2 / sqrt((pmra*e_ra)^2+(pmdec*e_dec)^2) / pm_tot — implemented
  as pm_tot / sigma_along with sigma_along =
  sqrt((pmra*e_ra)^2+(pmdec*e_dec)^2)/pm_tot. (Zero-PM distant sources
  are excluded by the pm_tot and pm_snr cuts: near-zero PM pairs would
  be trivial chance alignments, not binaries.)
Roman match (positions+colours), read-only cached merged catalogues
work/muse_clusters/cat/merged_{prog}.parquet (columns ra, dec, m158,
C1, C2, sn158, n158, ...):
- DR4 position propagated from ref_epoch 2017.5 to Roman epoch 2026.75
  with DR4 PM (ra += pmra/cos(dec) * 9.25yr, dec += pmdec * 9.25yr);
- nearest Roman row within 1.5 arcsec (unit-vector KDTree), with
  sn158 >= 10; one-to-one enforced greedily by ascending match distance
  (a Roman row matched to two DR4 sources keeps the nearer; the other
  DR4 source is dropped from the pool and counted).
- Recorded per pool star: Roman m158, C1, C2 (colours, definitions as in
  clusters catalogue), sn158, n158, match distance; Gaia G, BP-RP,
  parallax+-err, pm+-err, ruwe, source_id.
Pool is restricted to the overlap of the cached DR4 cones and the Roman
merged footprint — stated as a coverage limit, not extrapolated.

## 2. Pair gates (frozen)
Within each field, all unordered pairs i<j of pool stars with:
- great-circle separation (unit vectors): 10 <= sep <= 200 arcsec inclusive.
  (Unit-checked on a planted known-separation pair before counting — see §4.)
- PM consistency: dmu = |pm_i - pm_j| (mas/yr, both axes);
  sigma_vec = sqrt(sum of the 4 per-axis PM error variances);
  PASS iff dmu <= max(3*sigma_vec, 2.0) AND dmu <= 6.0 mas/yr.
  Rationale: orbital PM differences at 10-200 arcsec are <<1 mas/yr at
  any plausible distance; tolerance is measurement-driven. No magnitude
  or colour cut for passing; delta_G and Roman delta_m158 recorded,
  delta > 5 flagged note-only.

## 3. Tiers (frozen; computed after §2, no tier is a bound-orbit claim)
- Tier A (parallax-supported): both parallaxes SNR>=3, both >0, and
  |plx1-plx2| <= 3*sqrt(err1^2+err2^2).
- Tier B (single-parallax-supported): at least one parallax SNR>=3, no
  contradiction (other SNR<3, or both SNR>=3 and consistent — that is A).
- Tier C (PM-only): no parallax SNR>=3 for either component.
- REFUTED (excluded from candidates, counted): both SNR>=3 and
  inconsistent at >3 sigma.
Headline UNKNOWN-OBJECTS table = Tier A+B pairs passing §2, not already
paired in muse_widepairs (position overlap check), not in Skydex index
as a pair (match.py cones at midpoint), with SIMBAD disposition per
component/midpoint recorded (§5). Tier C counted and listed in tables
as PM-only, not headline. Wording: "wide common-proper-motion pair
candidates consistent with the frozen gates" — never "bound binary"
unless Tier A AND still only "consistent with", no orbit claim.

## 4. Controls, planted test, positive control (frozen)
- Chance alignment: per field, 20 shifted-catalogue trials: each pool
  star displaced by a random vector of length 300-600 arcsec in a random
  direction (PM, parallax, errors stay attached to the star; uniform
  whole-catalogue shifts are invariant and test nothing — widepairs A1
  lesson). Identical §2+§3 counting. Report real vs shifted mean+-sd
  per field AND per density stratum. Density strata (frozen): field x
  tertile of local pool density (pool neighbours within 300 arcsec of
  the pair midpoint); a pair belongs to the stratum of its midpoint.
  Seeds fixed 1..20, stated in script.
- Planted test (before counting real pairs): inject 200 synthetic pool
  stars forming 100 pairs at planted separations 15/50/150 arcsec
  (known unit-vector separations, at dec spanning the fields incl.
  high dec 1084) into a copy of the pool; the pair counter must recover
  >=99% of planted pairs at the planted separation within 0.5 arcsec
  and pass them through §2 (planted PMs identical within errors).
  Failure stops the run (unit bug guard).
- Positive control: the counter must recover the widepairs COSMOS
  primary pair(s) components IF both appear in the DR4 pool (positions
  matched within 2 arcsec) — recovery or non-recovery at each frozen
  gate recorded either way; no gate is loosened because of it.

## 5. Checks for headline pairs (frozen)
- SIMBAD cones (Harvard TAP simbad.harvard.edu/simbad/sim-tap/sync,
  must-return control on a known star first; CDS unreliable per
  progress.md): components + midpoint, radius = max(5, sep/2) arcsec
  capped 60 arcsec for midpoint, 5 arcsec for components. Record
  object types; "unknown pair" = no SIMBAD entry describing the pair /
  companion system at the midpoint, components may individually be
  known stars. Failures recorded not checked with reason.
- Skydex: match.py cones (existing index, do not rebuild concurrently)
  at midpoint and components; prior pair entry -> removed from headline,
  flagged already_published_pair.
- Pixel/catalogue disposition: both components are Roman merged-catalogue
  sources with sn158>=10 and n158 exposures (recorded); for the top-10
  headline pairs by parallax SNR, Roman L3 cutout stamps are pulled
  (s3util, deleted/reduced after rendering) and checked for a centred
  stellar profile at each component; FAIL stamps demote the pair to
  Tier C table with reason. Latent-image test: components are
  multi-epoch merged-catalogue sources, not single-date claims —
  stated; if any headline component has n158==1 it is flagged and the
  predecessor-exposure latent check is run for it or it is demoted.

## 6. Deliverable (frozen)
- If >=1 Tier A/B unknown pair survives §5: draft UNKNOWN-OBJECTS entry
  in skydex/muse_deepwidebin/ with the headline table (separations, PMs,
  parallaxes, Roman mags/colours, tier, SIMBAD/Skydex disposition),
  figures viewed, staging script <=95 files <4MB total <=500KB/file
  <=150KB/cutout, leftover-path test as if-grep-then-exit-1 proven with
  a planted bad file in a scratch dry run, offline validator exit 0.
- If none survive: scoped limits entry (local only per wave-12 rule)
  with real vs shifted counts per stratum and sensitivity limits.
- Credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
  by Muse Ember 1.1 (AI agent) on the public products".
  claim:/reproduce: blocks complete incl. cache provenance.
- work/muse_deepwidebin/HANDOFF.md kept current.

## Amendments
(none yet)

## Amendment A1, 2026-12-13 21:48 UTC (ranking/headline subset; frozen gates unchanged)
After the frozen counts (02_pairs.py) but before any SIMBAD, Skydex or
pixel check of individual pairs: Tier A+B counts are 479+2,989 pairs,
far too many for per-pair external checks, and the shifted controls
show most Tier A pairs are expected by chance (Tier A real vs shifted:
1049 78 vs 62.5+-8.7; 1062 82 vs 59.2+-8.5; 1084 660 vs 614.0+-22.4).
Headline UNKNOWN-OBJECTS table is therefore the top-ranked subset,
ranked BEFORE external checks by: min(plx_snr1,plx_snr2) descending,
then dmu/sigma_vec ascending, then sep ascending; restricted to
min(plx SNR)>=5 (a stricter evidence subset of Tier A, NOT a new pass
gate — all frozen-gate counts are still reported); greedy
unique-component selection (no pool star in two headline pairs);
top 10 per field (30 pairs). All other Tier A/B/C pairs are listed in
the bundled full table (tables.txt) labelled by tier, not headline.
Truncation stated in the entry. This amendment changes no pass/fail cut.

## Amendment A2, 2026-12-13 (SIMBAD disposition refinement; gates unchanged)
SIMBAD positions are not at the Roman epoch (2026.75); high-PM
components (up to 86 mas/yr in the headline set) shift by up to ~2.3
arcsec between J2000 and the Roman epoch. A supplementary SIMBAD cone
of 10 arcsec at the Gaia DR4 catalogue position (epoch 2017.5, pool
ra/dec) is therefore run for every headline component and recorded
alongside the frozen 5-arcsec Roman-epoch cone; the pair is only
called unknown-as-a-pair if neither cone returns a SIMBAD entry
describing the pair/companion system. Component-level known-star
matches are recorded either way.
