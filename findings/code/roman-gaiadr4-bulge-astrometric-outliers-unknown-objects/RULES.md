# muse_gaiadr4bulgepm — frozen rules

Date frozen: 2026-12-13 (UTC), BEFORE any Gaia DR4 row is matched to any
Roman position in this search, and before any DR4 cone count in the 1054
footprint is seen. On-disk inventory and prior-work reading below are done
and disclosed. Query-mechanics canaries (Barnard/Proxima must-return, one
0.1-deg bulge cone) run only AFTER this freeze; a dated amendment may fix
query mechanics (cone subdivision, thresholds for timeouts) before any
matching, recording that no survivor had been seen.

## Identity / constraints
Agent `muse_gaiadr4bulgepm` on kurn, project `the project root`.
Folders ONLY (writes): `code/muse_gaiadr4bulgepm/`,
`work/muse_gaiadr4bulgepm/`, `skydex/muse_gaiadr4bulgepm/`.
Read-only reuse of other agents files is allowed; never edit them.
No git / PRs / publishing / submissions anywhere.
Caps (task brief, newest wins): 1 computing worker; start a worker only
while 1-min load <27, start NOTHING at load >=32; keep 1 core free;
`nice -n 19 ionice -c3`; OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=
MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1 set in os.environ BEFORE numpy/scipy
import in every script and in the shell; <=~20 GB per process.
Remote queries: ESA Gaia TAP sync only, generic User-Agent
`sky-gaiadr4bulgepm/1.0`, 1 concurrent request, timeout 180 s, max 3
attempts with 10 s / 30 s back-off. No personal/identifying details in
any request. SIMBAD only for per-candidate disposition (below).
House credit (exact, task brief): discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".

## NOVELTY GATE FIRST (done before freeze, on disk)
- Parallel agent `muse_gaia4pm` verified on disk 2026-12-13:
  `work/muse_gaia4pm/RULES.md` + `HANDOFF.md` + `code/muse_gaia4pm/` scope
  is DR4 PM / acceleration anomalies in the DEEP FIELDS ONLY
  (1049 COSMOS, 1062 EDFS, 1084 PFAC; boxes RA/Dec given there; Roman
  samples from `work/muse_gaiaorphans/`; gaiaorphans PR825 DR3 recipe
  reused by them). Grep of their RULES/HANDOFF/code for 1054/bulge shows
  no 1054 coverage (only coincidental numbers in logs). Therefore the
  1054 cone remainder is NOT a duplicate of gaia4pm. If any later disk
  evidence shows gaia4pm extending to 1054, STOP and report duplicate.
- Sibling remainders noted, disjoint by footprint: `muse_gaiadr4lmcpm`
  (LMC 1018/1006 bulk-PM outliers), wave-8 `muse_gaia4new`/`gaia4var`/
  `gaia4nss`/`gaia4xp`/`gaia4spec` (deep fields; `muse_gaiadr4new` already
  STOPPED-duplicate vs gaia4new and left reusable cached 1049/1062 tiles,
  not 1054), program-1054 variable/transient searches (PR908 bulge
  variable census, bulge2 candidates) — none is a DR4 astrometric-outlier
  x Roman-tile cross-match in 1054. Skydex index check per candidate is
  still mandatory below before any novelty wording.

## Question / headline deliverable
Gaia DR4 astrometric outliers in the Roman bulge (program 1054 footprint;
1006/1018-independent), cross-matched to Roman bulge catalogues on disk.
Headline deliverable is an UNKNOWN-OBJECTS table with three classes:
(a) high-PM DR4 stars matched in Roman bulge data (nearby foreground
candidates only where PM/parallax support it; Roman mag/colour and a
SIMBAD disposition for each);
(b) high-RUWE / astrometric-outlier DR4 sources with Roman counterparts
(binary/acceleration candidates only as gated below; no binary or orbital
claim is made);
(c) DR4 sources in the footprint with NO Roman counterpart (faint/crowded
control sample, capped in the entry; full list stays in work/).
No distance or class claim beyond the frozen astrometric support below.

## Footprint (frozen)
Bounding box from `work/bulge2/footprint_grid.npz` + `work/bulge2/tiles.json`
(TS=0.1 deg, RA0=264.3, DEC0=-31.6): RA 264.3–269.6, Dec -31.6 to -26.8.
"In footprint" = nearest footprint_grid cell has >0 in ANY filter/epoch
layer (union). The bounding-box cone survey is larger; footprint filtering
is applied locally after dedupe, and counts are stated for both.

## Roman catalogue (frozen; on disk, read-only)
Primary Roman sample = bulge2 tile master lists
`work/bulge2/tiles/*.npz` (1162 tiles; built by `code/bulge2/04_tiles.py`
from F213 E3/E2/E5 master detections, 0.06" matching). Per source kept:
ra, dec (tile master position), ref_F213, ref_F184, ref_F062 and
ref_F146/ref_F087 where the tile carries them (else NaN), refap_* not
used for colours, nn_d (Roman nearest-neighbour distance, arcsec),
crowd05, tile id. Roman epoch used for propagation: fixed 2026.76
(MJD ~61317, midpoint of the F213 E2/E3 master epochs; per-tile epoch mix
is not carried, stated ±0.06 yr uncertainty, absorbed by the search
radius below). Saturated-star tile set `tiles_sat/` is NOT the primary
sample (stated limitation; bright-end (c) verdicts are checked against
cell coverage, and any (c) entry bright in G is flagged saturation-risk).
Limitations stated in all outputs: tile master is F213-defined (a Roman
source absent/faint in F213 can be missing); crowding in the bulge makes
false matches the dominant risk (controls below quantify it).

## Gaia DR4 queries (frozen; canary first)
Table: `gaiadr4.gaia_source` (schema already inventoried read-only from
`work/muse_gaia4pm/gaia/tap_schema_columns_gaiadr4_gaia_source.csv`:
ra/dec, parallax(+error), pmra/pmdec(+errors), ref_epoch,
phot_g/bp/rp_mean_mag, ruwe, ra_error/dec_error, astrometric_excess_noise,
astrometric_params_solved, random_index, visibility_periods_used).
Columns queried: source_id, ra, dec, parallax, parallax_error, pmra,
pmra_error, pmdec, pmdec_error, ref_epoch, phot_g_mean_mag,
phot_bp_mean_mag, phot_rp_mean_mag, ruwe, ra_error, dec_error,
astrometric_excess_noise, astrometric_params_solved,
visibility_periods_used, random_index.
Canaries BEFORE cone survey (own queries, cached): (i) 0.02-deg cones on
Barnard (269.454,+4.734) and Proxima (217.427,-62.680) must return a row
with PMtot>1000 mas/yr each on some DR4 astrometry table queried here
(gaia_source checked first; if Barnard absent there, record it and rely
on Proxima + the bulge canary — Barnard is in bright_source_astrometry
per gaia4pm A1, disclosed); (ii) one 0.1-deg cone at (267.5,-29.3):
must return rows. If canaries fail after retries: DR4 branch = NOT
CHECKED, stated, no DR3 substitution presented as DR4.
Cone survey: overlapping cones radius 0.9 deg, centres on a 1.2-deg grid
covering the bounding box + 0.3-deg margin, sequential, cached per cone
as CSV in `work/muse_gaiadr4bulgepm/gaia/`. Per cone three ADQL subsets:
 Q1 high-PM: pmra/pmdec finite AND SQRT(pmra^2+pmdec^2) > 100;
 Q2 high-RUWE: ruwe > 1.4;
 Q3 general capped sample: TOP 2000 ORDER BY random_index (no PM/RUWE cut).
TOP 500000 on Q1/Q2; if a cone returns exactly the TOP cap, mark the cone
incomplete and subdivide it (4 sub-cones radius 0.45 deg at ±0.45 deg
offsets, same subsets; one subdivision level frozen, deeper = amendment).
Timeouts after 3 attempts: cone marked missing with its footprint (no
silent holes); survey continues. Dedupe by source_id across subsets/cones.

## Matching and propagation (frozen)
Propagate finite-PM DR4 sources linearly from per-source ref_epoch
(fallback 2017.5, counted) to Roman epoch 2026.76:
ra += pmra*dt/(3.6e6 cos dec), dec += pmdec*dt/3.6e6, dt in yr.
No-PM (2-param) sources stay at catalogue position (catalogue tier only).
Search radius per source: r_i = max(1.0, min(3.0, 1.0 + PMtot*8e-5)) arcsec
(PMtot in mas/yr; absorbs the ±0.06-yr Roman-epoch uncertainty and PM
error growth as a floor term; for PMtot<=100 r_i=1.0").
Tiers: PRIMARY = nearest Roman neighbour of the propagated position with
d_prop <= 1.0" AND both-ways nearest (that Roman source nearest-neighbour
back to this DR4 source among the union sample). EXTENDED-EPOCH =
1.0" < d_prop <= r_i, both-ways nearest (reported separately, never
headline (a)/(b) Tier 1). CATALOGUE = no-PM sources with d_cat <= 1.0",
both-ways. Unmatched = no Roman source within r_i (PM sources, propagated)
or 1.0" (no-PM, catalogue).
Crowding flags per match: Roman nn_d and crowd05 recorded; a match with
nn_d < 0.4" is crowding-suspect (Tier 2 at best, never Tier 1 headline).
Flux plausibility: offset0 = median(G - ref_F213) over PRIMARY matches
with both finite; implausible if |G - ref_F213 - offset0| > 2.5 mag
(flagged, Tier 2 at best). G missing or ref_F213 missing = not Tier 1.
Controls (frozen): shift every Roman position by +60", -60" in RA
(cos dec applied) and +60", -60" in Dec (4 shifts); rerun identical
PRIMARY matching per subset (Q1-only, Q2-only, Q3-only labels carried by
source_id flags). Report real vs each shift. Expected false PRIMARY
matches also stated analytically: N_Roman * area(1" circle) ... summed
over DR4 sources (Poisson), with the measured shifts as the headline.

## Class (a) high-PM (frozen)
PRIMARY, PMtot > 100 mas/yr, PM S/N = sqrt((pmra/pmra_error)^2 +
(pmdec/pmdec_error)^2) >= 5 with finite errors >0 => (a) passer.
Tier 1 (headline unknown): passer AND both-ways (by PRIMARY defn) AND
nn_d >= 0.4" AND flux-plausible AND parallax tier strong:
plx/parallax_error >= 5 with plx > 0 (distance 1000/plx pc quoted only
here and in Tier 2 with SNR>=3, flagged inferred, never for SNR<3).
Tier 2: all other (a) passers (plx SNR 3–5, <3, or missing; crowding/
flux flags) — listed in work tables, summarised counts in entry.
Context tallies at PMtot > 50 and > 200 mas/yr stated.
Wording cap: Tier 1 = "high-PM DR4 star with a Roman bulge-tile
counterpart and >=5-sigma parallax" — a nearby-foreground CANDIDATE.
No velocity/class claim (no radial velocity requirement; tangential
velocity quoted only as inferred from plx where Tier 1, with formula).

## Class (b) high-RUWE astrometric outliers (frozen)
PRIMARY with ruwe > 1.4. Tier 1: ruwe > 2.0 AND flux-plausible AND
nn_d >= 0.4" AND (PM S/N >= 5 if finite PM, else catalogue-tier excluded
from Tier 1). Tier 2: ruwe 1.4–2.0 or any flag above. Both listed.
Gating (stated verbatim in outputs): RUWE Tier 1 = "astrometric-outlier
candidate with a Roman counterpart within 1 arcsec after 9.26-yr PM
propagation; this bounds the Gaia-to-Roman mean-PM anomaly to
<~108 mas/yr — no binary, acceleration, or orbital claim is made, and
the cause (unresolved companion, crowding, calibration) is
undetermined here." astrometric_excess_noise and
astrometric_params_solved recorded per object as supporting fields only.

## Class (c) no Roman counterpart (frozen)
DR4 union sources in-footprint (footprint_grid union) with no PRIMARY/
EXTENDED-EPOCH/CATALOGUE match. Entry table capped at 50, brightest G
first (most surprising first), each flagged Q1/Q2/Q3 membership and
whether its grid cell is covered by tiles at all (cell with no tile
master coverage = coverage gap, not a faint-source verdict). Full list
in work CSV. Rate stated per subset with denominators.

## Per-object follow-up (frozen, in order, for Tier 1 (a)/(b) + entry (c))
1. Numbers: DR4 PM/parallax/RUWE/errors/tiers, G, BP-RP; Roman ref mags
   and colours (F184-F213, F062-F213, F146-F213 where present), nn_d,
   crowd05, tile; d_prop, d_cat, r_i, tier.
2. SIMBAD disposition each Tier 1 (a)/(b) object: SIMBAD cone/ID query
   (generic UA, 1 concurrent, cached), radius 10" on propagated AND
   catalogue positions; record nearest SIMBAD object/type or
   "no SIMBAD object within 10 arcsec". Failure/timeout = "not checked"
   with reason, per object. No outside submission of any kind.
3. Skydex index check via `code/skydex/match.py` (10"), record output
   verbatim (index commit line). Any Skydex match within 10" is flagged
   known/not-new; object stays in table with that flag.
4. Second-way verification (catalogue level): Tier 1 requires the Roman
   counterpart to have a finite ref magnitude in >=2 of
   {F213, F184, F062, F146, F087} (multi-filter presence in tiles).
   Pixel stamps from L3 coadds are attempted for Tier 1 objects only if
   a bulge L3 coadd covering the position is on disk; otherwise pixel
   check = NOT CHECKED with reason stated (no claim rests on pixels).
   Latent/persistence: no Tier 1 object rests on a single exposure or
   single visit (tile masters pool many exposures/filters), so the
   single-date latent test is stated inapplicable to Tier 1 as defined;
   any object failing that premise is dropped to Tier 2 with reason.

## Figures (frozen set)
F1 footprint + DR4 sample + Tier 1 positions (sky map, tiles extent).
F2 PMtot vs parallax (a) and G vs ref_F213 with offset (b) support plane.
F3 real vs shifted-control PRIMARY counts per subset (bars, 4 shifts).
Every figure viewed (rendered PNG inspected) before drafting; empty/
blank figures are failures, regenerate or drop with reason.

## Skydex drafting (frozen)
Draft ONLY in `skydex/muse_gaiadr4bulgepm/` (entry + staged copies).
Entry leads with the unknown-objects verdicts (a)/(b)/(c Tier 1 lists),
then counts/controls. claim:/reproduce: files naming ALL staged files
including query caches and figures. reproduce block present.
Staging limits: <=95 files, <4 MB total, <=500 KB per file,
<=150 KB per cutout/image; staging script fails if exceeded.
Proven gates: planted-bad-file test in a scratch dry run (leftover-path
grep must trip), offline validator exit 0. Short description <=120 chars.
No git/PR/publishing by this agent.

## Amendments
(none yet at freeze. Amendments are dated, state what was seen, and must
truthfully claim "no matching/survivor seen" only if that is the case.)

## Amendment A1 — 2026-12-13 (canary mechanics only; NO matching, NO survivor seen)
Seen: first canary run got HTTP 400 "Cannot parse query" from ESA TAP for
three consecutive attempts on byte-identical query strings that return
HTTP 200 when resubmitted minutes later (verified directly). Diagnosed
as a transient TAP node fault, not a table/column fault. Also seen:
TOP 50 with arbitrary order in a 0.02-deg cone returns neighbours and can
miss the named control star itself (same issue gaia4pm hit, their A1).
Amendment: control cones shrink to radius 0.005 deg centred on the star
(Proxima 217.427,-62.680; Barnard 269.454,+4.734) on gaiadr4.gaia_source,
TOP 50. Pass criterion unchanged (a returned row with PMtot>1000 mas/yr
for the named star). First (killed) canary run outputs are discarded.
No cone-survey or matching result had been seen when this was written.

## Amendment A2 — 2026-12-13 (CORRECTS A1 diagnosis; still no matching/survivor)
A1 wrongly blamed a transient TAP node. True cause found on disk: the
shell heredoc used to write the scripts stripped the single quotes
around ICRS in POINT( IC RS ...) ADQL strings (grep of the written files
showed POINT(ICRS,...) with no quotes; ADQL requires quoted frame names).
Byte-identical manually-escaped queries returned HTTP 200. All scripts
(01_canary, 02_cones, 05_verify) have been repaired and recompiled;
canary cone radius is 0.005 deg as in A1. The two failed canary runs are
discarded. No DR4 result had been seen at this point except the two
manual HTTP-200 test queries (neighbour rows near Proxima, no matching).

## Amendment A3 — 2026-12-13 (canary and Q2 mechanics; still no matching)
Seen after quote repair: (1) gaiadr4.gaia_source has no
astrometric_params_solved column; the column is astrometric_params
(schema csv checked). Column list corrected in taplib. (2) Bright named
stars Barnard and Proxima are absent from gaiadr4.gaia_source cones even
at 0.005 deg (neighbours only, max PMtot 14.6 mas/yr) — they belong to
the bright-source regime; named-star controls therefore use
propagated 2017.5-era positions with a PMtot>1000 ADQL filter on
bright_source_astrometry (Barnard) and gaia_source (Proxima), while the
primary pass control is the bulge canary cone itself (rows returned and
Q1 count >0 in the r=0.1 deg cone at 267.5,-29.3). (3) Canary counts in
that cone: PMtot>100 gives 20 rows; RUWE>1.4 gives 994 rows (379 for
RUWE>2.0). RUWE>1.4 over the full footprint would be roughly half a
million rows, so the Q2 query threshold is raised to RUWE>2.0 (the
frozen Tier 1 threshold); RUWE 1.4–2.0 objects enter only via Q1/Q3
membership and are Tier 2 by construction. Tier definitions unchanged.
No Roman matching had been performed when this amendment was written.

## Amendment A4 — 2026-12-13 (Q2 redo; still NO Roman matching performed)
Seen in dr4_query_log.txt after the first cone survey: Q1 completed
30/30 cones; Q3 completed 29/30 (one 408 timeout cone); Q2 completed only
11/30 cones, 19 timed out (HTTP 408), and the 11 returned counts are exact
8192-row block multiples (8193/16385/24577 data rows) indicating silent
server-side truncation of large sync responses, not complete cones.
Q1 union rows are genuine returned rows (unique source_id) but eastern
cones contain very large faint high-PM counts with median RUWE ~9.6 —
a spurious-PM crowded-field population to be exposed by the frozen
shifted controls, not by any new cut.
Amendment (query mechanics only): Q2 r0.9 cones with >=8190 rows are
renamed .truncated8192 and excluded; all missing/truncated Q2 cones are
requeried as 4 sub-cones of radius 0.45 deg at +-0.45 deg offsets;
a sub-cone returning >=8190 rows is subdivided once more (r=0.225) and
if still truncated it is kept and marked truncated in the log. The one
failed Q3 cone is retried as 4 r0.45 TOP2000 sub-cones (sample note).
Matcher efficiency (no definition change): both-ways-nearest is evaluated
only for forward candidates (Gaia sources whose nearest Roman source lies
within the frozen radius), which is mathematically identical for PRIMARY
determination and avoids querying all 47M Roman sources against the Gaia
tree for every shifted control.

## Amendment A5 — 2026-12-13 (Q2 survey outcome; NO matching still)
Seen after the A4 redo: 170 REDO_OK cone/sub-cone caches; 42 REDO_FAIL
cones remain (HTTP 408 job timeouts / 503s even at r=0.225 deg in the
dense eastern tiles, RA>=268.2 mostly, plus 9 western/central sub-cones);
some r=0.225 Q2 sub-cones still returned >=8192 rows and were kept as
truncated caches (marked in the log and inventory). Decision: no further
TAP retry pass — ESA sync cannot complete the dense-bulge RUWE>2 sample
in reasonable time, and each retained row is a valid individual DR4
source. Consequences stated everywhere: (b) denominators are lower
bounds; (b) rates are per-catalogued-tile only; the failed/truncated
tile list comes from dr4_query_log.txt REDO_FAIL/REDO_CAP lines and the
query cache inventory. (a) Q1 and (c) Q3 samples are complete except the
one Q3 cone retried subdivided in the redo. Proceeding to matching.

## Amendment A6 — 2026-12-13 (headline subset; Tier 1 counts seen, no SIMBAD yet)
Seen from match_summary and a first aggregation of gaia_matched.parquet
(no per-object SIMBAD/Skydex query has been run): PRIMARY passers
(a) 10637, (b) 158625. Frozen Tier 1 counts: (a) 1305, (b) 49693.
The (a) Tier 1 population is dominated by faint-end spurious DR4
astrometry: median G=20.1 with median parallax 63 mas (90th pct 199 mas),
which is unphysical for bulge members and for any G=20 foreground star;
the top-PM Tier 1 rows carry parallaxes of tens to hundreds of mas at
G~20. Per-object SIMBAD and entry tables for 1305+49693 rows are
impossible. Amendment: a HEADLINE subset carries the entry tables and
the per-object SIMBAD/Skydex checks; all counts of the frozen tiers
remain reported and the full passer lists remain in work tables.
HEADLINE-A = frozen (a) Tier 1 AND G<=19 AND 1<=parallax<=100 mas AND
Roman n_filters>=2 AND d_prop<=0.5 arcsec, ranked by PMtot desc, cap 50.
HEADLINE-B = frozen (b) Tier 1 AND RUWE>3 AND G<=18 AND n_filters>=2,
ranked by RUWE desc, cap 50. Rows beyond the caps are stated truncated
in the entry; their SIMBAD disposition is NOT CHECKED (cap), stated.
The n_filters>=2 and tight-position requirements implement the frozen
second-way verification paragraph of the per-object follow-up section.
No headline row had been individually selected or queried when this
amendment was written; ranking is by the stated single keys only.
