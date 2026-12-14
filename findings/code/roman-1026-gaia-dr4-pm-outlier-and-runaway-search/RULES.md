# muse_gaiadr41026pm RULES - frozen 2026-12-14 BEFORE any 1026 PM-outlier ranking

Agent: muse_gaiadr41026pm (Muse Ember 1.1). ALL compute on kurn only
(project root on kurn); no Mac compute. Folders ONLY: code/muse_gaiadr41026pm/,
work/muse_gaiadr41026pm/, skydex/muse_gaiadr41026pm/. No git/PRs/submissions.
1 worker. Gate before every compute step: wait while 1-min load >=40,
never start at >=48; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR=1 in
shell and in os.environ before numpy in every script.
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".

## Dedup on disk FIRST (done before this freeze, 2026-12-14)
- Wave-29 entry in progress-muse.md: "gaiadr41026pm" launched, folders
  verified absent pre-launch. Confirmed here: code/work/skydex
  muse_gaiadr41026pm did not exist before this agent created them.
- Skydex index (commit 33772f73685d, 2026-12-14T09:03Z):
  code/skydex/match.py --program 1026 -> EMPTY (0 findings).
- Sibling method read on kurn: muse_gaia4pm (code/work/skydex) - Gaia DR4
  high-PM (>100 mas/yr) + LONG anomaly in programs 1049/1062/1084 ONLY
  (20,374 bright sources, 22 high-PM, 13 new-to-pm-lists + 1 LONG).
  Its RULES/HANDOFF/entry were read for METHOD (TAP canaries, cones after
  box timeouts, PM-propagation to Roman epoch, +-60as shifted controls,
  epoch bug A3 yr=2016+(mjd-57388.5)/365.25). No 1026 work in it.
- muse_hvsdr4 (wave-11): DR4 velocity tail (vtan>=250 headline, >=400
  sub-tier, Tier A plx S/N>=5, ruwe<=1.4) in 1049/1062/1084 ONLY, reusing
  gaia4pm matches. Threshold scheme adopted here by design; NO 1026
  velocity was read from it.
- muse_runaway (DR3-era, PR698): vtan>=250 / >=400 scheme, Kepler/COSMOS/
  EDFS pm lists; no 1026, no DR4 parallax-supported 1026 object.
- muse_1026orphan: program 1026 SINGLE-exposure orphan census (bright
  F146<=20 sources with NO DR3/DR4 counterpart). Distinct observable:
  orphans have no Gaia PM at all; THIS search is the complement -
  1026 Roman sources WITH DR4 PMs, PM-outlier/runaway tiers. Its parent
  parquet and step-zero counts were seen (disclosed below).
- muse_1026varnative / muse_1026{brightflux,cosmic,flare,hotpixels,
  psfspatial}: Roman-native single-exposure audits, not DR4 PM.
- gaiadr4lmcpm / gaiadr4bulgepm / eclipticpm / deeppmroman etc.: other
  fields/programs, not 1026. gaiadr41026var (wave-29 sibling): folder
  absent at dedup time; variability is a different observable.
Verdict: NO duplicate 1026 DR4 proper-motion outlier/runaway search on
disk. Proceed. (If a later Skydex-index rebuild shows a 1026 DR4-PM
finding, stop-and-report.)

## Prior exposure disclosed (before freeze)
Seen read-only: AGENTS_COMMON.md, PLAN_BACKGROUND.md, progress-muse.md
tail (wave-29 launch line), muse_gaia4pm RULES.md+HANDOFF+entry head,
muse_hvsdr4 RULES head, muse_runaway RULES head, muse_1026orphan
RULES.md+HANDOFF+stepzero.json+parent.parquet columns/counts
(bright 7,562; faint 7,100), orphan Gaia box row counts (DR3 17,299;
DR4 16,385 in a limited-column box query - NOT reused here).
NOT seen / NOT computed before this freeze: any 1026 DR4 pmra/pmdec/
parallax/vtan value, any 1026 PM-outlier count or ranking, any
candidate identity for this search.

## Question
In the Roman program-1026 footprint (single F146 exposure
r0102601001001001001_0001, 2026-10-23, MJD 61336.17006; footprint box
RA 281.700-282.804, Dec 38.061-38.654), which bright point-like Roman
sources carry Gaia DR4 proper motions that are outliers in PM space
and, where DR4 parallax supports a distance (Tier A), in transverse-
velocity (runaway) space? Frozen gates below are applied BEFORE any
ranking; ranking (for pixel caps/tables only) uses vtan descending
(Tier A) and PMtot descending (PMOUT), tie-break source_id.

## Roman parent (frozen; sibling cache read-only)
work/muse_1026orphan/parent.parquet (from muse_1026varnative L4 cache,
provenance stated): bright headline parent = parent=="bright"
(F146<=20, S/N>=10, point-like, 0.3<=sharpness<=1.3; n=7,562),
strata S1<=18 / S2 18-19 / S3 19-19.5 / S4 19.5-20 as in that file.
Faint stratum (20<mag<=21.5, n=7,100) tallied separately, NEVER headline.
One row per source (single exposure). No image_flags cut.
LIMIT (stated in every product): ONE exposure, ONE filter (F146),
101.2 s. No Roman PM can be measured (1 epoch), no colour, no
variability, no second-detector view. Pixel stamps are from THIS
exposure only. Latent/persistence predecessor test: NOT RUN and NOT
applicable within this single-exposure program scope (predecessor
exposures are outside program 1026); stated as NOT CHECKED for every
row, never as a pass. Roman cross-check = catalogue position
coincidence with the PM-propagated DR4 position (<1") + same-exposure
stamp morphology only. It is NOT an independent motion confirmation.

## Gaia DR4 data (frozen; fresh cached TAP, canaries + backoff)
Service: ESA TAP sync https://gea.esac.esa.int/tap-server/tap/sync,
generic User-Agent "muse-gaiadr41026pm/1.0", 1 concurrent request,
timeout 180 s, up to 4 attempts with backoff sleeps 5/15/30 s.
Table: gaiadr4.gaia_source ONLY (all_source_astrometry is a stated
limitation if gaia_source lacks a source). Script 01 inventories
TAP_SCHEMA tables+columns containing the astrometry columns and caches
them. Columns requested (intersection with inventoried availability,
logged): source_id,ra,dec,ra_error,dec_error,pmra,pmra_error,pmdec,
pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,
phot_rp_mean_mag,ruwe,ref_epoch (+ astrometric_params_solved if present).
CANARIES (must pass BEFORE any 1026 box/cone trusted; failure after
retries = DR4 NOT CHECKED, stop as limits):
 C-A Barnard cone RA269.454 Dec+4.734 r=0.02deg TOP50: rows>0 AND a row
   with PMtot>1000 mas/yr.
 C-B Proxima cone RA217.427 Dec-62.680 r=0.02deg TOP50: rows>0 AND a row
   with PMtot>1000 mas/yr.
 C-C Field-centre cone RA282.25 Dec38.333 r=0.1deg TOP5: rows>0.
 C-D 2-arcsec round-trip: cone r=2as at the first C-C row position must
   return that source_id.
QUERY (frozen): overlapping CONTAINS/CIRCLE cones (r=0.5deg, centres on
a 0.6deg grid covering the padded footprint box RA 281.678-282.826,
Dec 38.044-38.671), sequential, cached per cone with ADQL logged,
deduped by source_id, filtered to the padded box. Failed cones listed
(as missing tiles) - never silent. ref_epoch: per-source column if
finite else median of returned rows (counted, stated).

## Matching (frozen; gaia4pm recipe adapted to 1 epoch)
Propagate each DR4 source with finite pmra/pmdec from its ref_epoch to
the Roman epoch: roman_yr = 2016.0+(61336.17006-57388.5)/365.25
(assert 2026.7-2026.9 in script; gaia4pm A3 trap). ra += pmra*dt/(3.6e6
*cosdec), dec += pmdec*dt/3.6e6.
PRIMARY: propagated separation <=1.0as AND both-ways nearest (Roman is
nearest Roman source to the propagated Gaia position and vice versa).
EXTENDED 1-5as recorded, NEVER used for PM/velocity tiers.
2-param/no-PM sources: catalogue tier only, excluded from all PM tiers.
Frame offset = median (Roman - Gaia-propagated) residual of primary
matches, recorded; primary stays defined on raw separation (stated).
Controls (frozen, identical pipeline): shift every Roman position by
+-60as (4 shifts: +RA,-RA,+Dec,-Dec, cosdec applied), rerun matching +
all tier counts per stratum. Report real vs each shift at every gate.

## PM / velocity tiers and headline gates (FROZEN before ranking)
PMtot=sqrt(pmra^2+pmdec^2); PM_SNR=sqrt((pmra/pmra_error)^2+
(pmdec/pmdec_error)^2) (finite errors>0 required).
- PMOUT (PM-space outlier, context tier, tallied always):
  primary both-ways AND PMtot>100 mas/yr AND PM_SNR>=5.
  >50 and >200 mas/yr tallied for context. PMOUT objects are "Roman
  sources with DR4 high PM" - Gaia knows these PMs; NO discovery-of-
  motion claim, and PMOUT alone (any distance tier) is NOT a runaway.
- Distance tiers (per object, own DR4 row only):
  A: parallax>0 AND parallax/parallax_error>=5 (supported; vtan quoted)
  B: 3<=S/N<5 (weak; vtan quoted flagged, counted separately)
  C: S/N<3 / missing / parallax<=0 (NO vtan claim; d_needed computed)
- vtan=4.74047*mu_arcsec_yr*d_pc, d=1000/parallax_mas (tiers A/B only),
  sigma_v/v=sqrt((sigma_mu/mu)^2+(plx_err/plx)^2), sigma_mu projected
  on PM direction; covariance ignored (stated).
- RUNAWAY headline candidate iff ALL hold:
  R1 primary both-ways match; R2 Tier A; R3 vtan>=250 km/s;
  R4 PM_SNR>=5; R5 ruwe finite AND <=1.4; R6 pixel PASS (sec. below);
  R7 SIMBAD cone done (identity<2as = KNOWN, not headline) AND
  Skydex no hit <10as. Sub-tier HVS-leaning vtan>=400 reported.
  Robust flag vtan-2sigma_v>=250 reported per object, NOT a gate.
- MARGIN: Tier A, 200<=vtan<250, all other R-gates except pixel-cap
  decision - listed in work tables, never headline.
- Tier B/C objects with PMtot>100 or (Tier B) vtan>=250: listed as
  PMOUT/distance-needed context only, NEVER runaway candidates.
- No claim beyond these gates: in particular no runaway claim for
  Tier B/C, no HVS claim beyond "vtan>=400 under Tier A", no Galactic-
  origin/traceback claim (straight-line traceback, if shown, labelled
  approximate context only, never a gate).

## Controls beyond shifts (frozen)
- PM scramble: permute (pmra,pmdec,errors) pairs among Tier A primary
  matched sources (seed 20261214, 200 realisations), recompute
  vtan>=250/>=400 counts vs unpermuted parallaxes; mean+-sd and max.
- Pipeline unit check (planted synthetic): a synthetic row
  (mu=1 arcsec/yr, d=100 pc) must give vtan=474.047 km/s through the
  same function; asserted in script 03. (Staging planted-bad-file test
  is separate, sec. Deliverables.)
- Positive control: Barnard/Proxima canaries above (PM columns verified).

## Pixel vetting (frozen; capped)
Run ONLY for: RUNAWAY-gate objects before R6 (in practice all Tier A
vtan>=250 passing R1-R5), capped at 40 ranked by vtan desc, tie source_id.
Method = muse_1026orphan 05_pixels adapted (copied into own folder):
L2 _cal.asdf of r0102601001001001001_0001 for the detectors needed,
fetched in memory/deleted after, stamp ~111px centred on catalogue
(x_psf,y_psf), automated PASS iff centroid offset <2px AND brightest-
pixel offset <12px. PASS proves a centred point-like source in this
one exposure ONLY. Latent: NOT CHECKED (single exposure) - stated.
PMOUT objects failing R2/R3/R5 are not pixel-capped headline material;
a representative stamp set is NOT claimed as vetting for them.

## Known-object checks (frozen; per headline/margin/PMOUT-table row)
(a) Skydex: code/skydex/match.py 10as (record index commit/date) +
    --program 1026 result recorded at dedup.
(b) SIMBAD TAP (Harvard mirror https://simbad.harvard.edu/simbad/sim-tap/sync,
    canary cone RA52.725 Dec-52.39 r600as must return rows, as in
    muse_1026orphan 06) cone 30as, identity radius 2as. Failure =
    NOT CHECKED named, never a pass; a NOT CHECKED SIMBAD blocks plain
    headline wording (verdict carries NOT-CHECKED-SIMBAD).
NED is NOT in the brief for this search (SIMBAD/Skydex named); NED not
checked is stated, not silently implied.
<=1 concurrent per host, generic UA, query dates logged, ADQL cached.

## Verdicts (frozen)
RUNAWAY-CANDIDATE iff R1-R7 all pass. Otherwise per object:
PMOUT-TIER-<A/B/C> / MARGIN-200-250 / KNOWN-SIMBAD / KNOWN-SKYDEX /
PIXEL-FAIL / RUWE-FAIL / TIER-B-WEAK / TIER-C-UNSUPPORTED /
NOT-CHECKED-<reason> / SHIFT-CONTROL (controls only).
Population statement compares real vs shifted + scramble counts at
every gate; if real Tier-A >=250 count does not exceed controls, state
"no population excess" plainly even if individual gate-passers exist.

## Deliverables (frozen)
Entry draft in skydex/muse_gaiadr41026pm/<id>/ with claim:, reproduce:
naming EVERY staged file, images.figure set (viewer: figure), house
credit exactly as above, short_description<=120 chars. Figures PNG
<=150KB each, viewed by agent (or "not viewed, coordinator to view" if
image read fails - stated, not assumed). Staging: <=95 files, <4MB
total, <=500KB/file, <=150KB/image; stage script FAILS if limits
exceeded; leftover-path test written as if-grep-then-exit-1 and proven
with a planted bad file in a scratch dry run (plant removed, restaged
clean); offline validator scripts/check_finding.py --offline exit 0 in
a scratch skydex checkout. Scripts in code/muse_gaiadr41026pm/ with
gated run_all.sh; outputs in work/muse_gaiadr41026pm/; HANDOFF.md current.
If zero objects pass R1-R7, draft is still built (scoped limits search,
coordinator decides publication per wave-12 rule); no gate loosening.

## Amendments
(none at freeze. Any later change: dated, states what had been seen,
may only remove candidates unless it is a mechanics fix with the
discarded run stated, following gaia4pm A2-A5 precedent.)
- A0 (2026-12-14, mechanics only; no canary/box/matching yet, no survivor seen):
  first 01 run failed on TAP_SCHEMA SELECT * csv parsing (commas in descriptions)
  and a quoting bug in the columns query; discarded, rewritten with explicit
  columns. No gate changed.
- A1 (2026-12-14, mechanics only; no canary passed yet, no 1026 PM survivor seen):
  ESA TAP returned HTTP 200 with a 1,567,329-byte HTML page titled
  "Gaia ESA Archive - Temporarily unavailable" for every query (verified
  head-bytes; same for sibling UA). Scripts now treat a leading "<" response
  as a failed attempt (no CSV parse), log TAP_UNAVAILABLE, and retry with the
  frozen backoff; a bounded background retry (rounds separated by 180 s) is
  used while the outage persists. No gate, table, radius or tier changed.
  If canaries never pass, result is DR4 NOT CHECKED (limits), stated plainly.
- A2 (2026-12-14, mechanics/stopping decision; NO canary ever passed, no
  survivor seen): bounded retry ran 4 full rounds 09:39-10:26Z (round rc=2
  each: 01 inventory all queries + 02 Barnard/Proxima/field canaries all
  returned the 1,567,329-byte unavailable HTML page), plus direct sync and
  async checks. Outage duration >=53 min from first sighting (~09:33Z).
  Agent stopped its own retry at round 4 (script allowed 8) and finalised
  as DR4 NOT CHECKED via 07_notchecked_entry.py. This is a stopping
  decision, not a gate change: rerun 01-03 unchanged when TAP recovers.
- A3 (2026-12-14, retrieval endpoint only; resume after NOT CHECKED draft;
  no 1026 DR4 row had been retrieved, no gate/sample/tier changed):
  Coordinator directed rerun via the AIP partner async TAP mirror, as in
  muse_gaiadr4eclipticxp Amendments A2/A4 (ESA sync first; only if the ESA
  response is non-CSV/unavailable, switch once to AIP async TAP for the
  rest of the run, switch logged, one endpoint per run; identical canary
  queries gate either way). AIP endpoint: https://gaia.aip.de/tap/async
  (official Gaia partner mirror, Leibniz-Institut fuer Astrophysik
  Potsdam). ADDITIONAL identical-row requirement for this search: the
  Barnard canary max-PM row returned via the chosen endpoint must be
  source_id 4472832822427129472 with pmra/pmdec/parallax identical to the
  ESA gaia_source control row cached by muse_gaia4pm (pmra -801.657335,
  pmdec 10364.291640, parallax 546.942835, PMtot 10395.25 mas/yr; tolerance
  0.01 in each value), recorded in canaries.json. Queries, cone grid,
  columns, radii and all gates R1-R7 unchanged. AIP MAXREC=50000 per cone
  (retrieval only); per-cone row counts logged and must be < MAXREC.
  If neither ESA nor AIP returns the identical canary row, DR4 remains
  NOT CHECKED and the fallback draft stands.
- A3 mechanics note (2026-12-14, endpoint resume; no canary passed yet on
  AIP, no survivor seen): AIP TAP_SCHEMA.columns rejected the ESA-style
  SELECT (schema_name,table_name,column_name,datatype) with HTTP 400;
  simplified to SELECT TOP 1000 column_name ... WHERE table_name=...
  (inventory only). Also corrected desired column astrometric_params_solved
  -> astrometric_params per the ESA gaia4pm cached TAP_SCHEMA header for
  gaiadr4.gaia_source. Column inventory is retrieval mechanics only; the
  identical Barnard-row canary still gates all matching.
- A3b (2026-12-14, canary retrieval mechanics only; first AIP canary round
  failed, no 1026 cone/matching yet, no survivor seen): AIP returned an
  arbitrary TOP-50 Barnard cone without Barnard itself (maxPM 14.5 mas/yr,
  Barnard row absent; ESA ordering had included it), and field-cone submits
  intermittently failed (HTTP 400/504). Canary cone TOP raised 50/5 -> 5000
  (same centres/radii; pass criteria unchanged: maxPM>1000 AND identical
  Barnard row, field rows>0, 2as round-trip contains the id) and tap()
  tries raised 4 -> 6 with backoff 5/15/30/60/120 s. No science query,
  radius, column or gate changed.
- A3c (2026-12-14, canary ID-comparison mechanics only; AIP canary round
  otherwise PASSED all four canaries, no cone/matching yet): pmra/pmdec/
  parallax of the AIP Barnard max-PM row match the ESA cached row to
  <0.001, but int(source_id) via float64 parsed 4472832822427129472 as
  ...344 (2^53 rounding). Identical-row source_id check now compares the
  raw CSV text string exactly (present verbatim in canary_barnard.csv)
  plus the same 0.01 numeric tolerances. No pass criterion weakened:
  string-exact ID + numeric identity required.
- A3d (2026-12-14, mechanics bug fix; canaries PASS, 6/6 cones fetched
  23,587-27,351 rows each, no matching yet): 02 crashed at the TOTAL log
  line (unquoted ref_epoch NameError) after cone fetch, before writing
  gaia4_1026_padded.csv; that incomplete 02 run is discarded. Quote fixed
  to `"ref_epoch" in inbox.columns`. Cone CSVs cached and reused on rerun.
