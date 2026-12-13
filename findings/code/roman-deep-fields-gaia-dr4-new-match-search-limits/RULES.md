# muse_gaia4new — frozen rules

Date frozen: 2026-12-13 05:13 UTC, BEFORE any Gaia DR4 matching (TAP
inventory below is performed after this freeze and before matching).
Worker cap for this agent (task brief, stricter than AGENTS_COMMON):
**1 computing worker**, launch only while 1-min load <35 re-checked per
launch, keep 1 core on kurn free, `nice -n 19 ionice -c3`, thread vars
OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1
set before numpy, <=~20 GB. Folders ONLY: `code/muse_gaia4new/`,
`work/muse_gaia4new/`, `skydex/muse_gaia4new/`. No git/PRs/submissions.

## Question
Roman deep-field point sources (1049 COSMOS, 1062 EDFS, 1084 PFAC) newly
matched in Gaia DR4 — sources with DR4 parallaxes/proper motions that had
no DR3 counterpart (or materially improved astrometry), i.e.
distance-supported nearby-star/WD candidates from the Roman–Gaia DR4
correlation.

## Prior work seen and disclosed (read before freeze, 2026-12-13)
- `work/muse_gaiaorphans/RULES.md` (frozen 2026-12-12 with amendments
  A1–A5), `HANDOFF.md`, `summary.txt`, `match_stats.csv`, and the staged
  entry `roman-gaia-orphan-bright-point-source-search-limits` (Skydex
  PR 825, merged 2026-12-12 per progress-muse.md / README.md): 20,374
  bright point-like sources (F158<=20), 15,088 DR3-propagated matches,
  266 extended-tier, 4,020 clean DR3 orphans triaged, 0 novel candidates.
  The task brief's "pr149" reference is read as this PR 825 gaiaorphans
  result set (no separate PR 149 gaiaorphan entry was located in
  README.md/progress files by grep at freeze; stated, not hidden).
- DR3 recipe reused read-only from `code/muse_gaiaorphans/` (01 samples,
  02 ESA TAP query, 03 matching) and cached DR3 rows in
  `work/muse_gaiaorphans/gaia/gaia_{1049,1062,1084}.csv` (incl. the
  1084 east strip 266.5–267.5 deg added by amendment A1 — the combined
  1084 cached file must be checked for that strip before use; if the
  combined file already includes it, no re-query of DR3 is needed).
- pm mover lists (read-only, flagged never re-claimed): Skydex PR 532
  (COSMOS fast WD J100000.94+023101.1, F158 ~23.4, below this sample),
  PR 533 (COSMOS faint PM batch), PR 564 (EDFS PM batch);
  `work/muse_gaiaorphans/orphans_final_*.csv` triage classes incl.
  9 known-pm-movers (2 in 1049, 7 in 1062) and 3 likely-high-PM in 1084
  that failed pixel verification.

## Samples (frozen; cached catalogues read-only)
Reuse the gaiaorphans DR3 bright point-like samples unchanged, read-only:
`work/muse_gaiaorphans/sample_{1049,1062,1084}.parquet`
(F158 AB<=20, S/N>=10; 1049/1062 pm point-like cuts ext<=0.5,
0.5<=sharp<=1.1; 1084 ext<=0.5, ell<=0.5, sharp in [0.3,1.3]).
Counts frozen from HANDOFF: 1049: 3,372; 1062: 2,902; 1084: 14,100.
Magnitude tiers (frozen):
- T1 bright: F158 <= 19.0
- T2: 19.0 < F158 <= 20.0
(20.0<F158<=20.5 stratum tallied by gaiaorphans for context only; not
in these sample files, so not searched here — limitation stated.)
All three fields are searched; COSMOS is not a stopping point.

## FIRST: DR4 TAP inventory (before any matching)
Service: ESA Gaia TAP sync endpoint
`https://gea.esac.esa.int/tap-server/tap/sync`, generic User-Agent
`sky-gaia4new/1.0`, sequential (1 concurrent), stated timeout 120 s per
request, max 3 attempts per query with 5 s back-off. Read-only.
1. Query `TAP_SCHEMA.tables` for table names matching `%gaia%` and
   `%dr4%` (case-insensitive handling per TAP_SCHEMA as returned);
   also `TAP_SCHEMA.schemas`. Cache raw CSVs.
2. For every candidate DR4 gaia_source-equivalent table (e.g.
   gaiadr4.gaia_source if listed): list its columns from
   TAP_SCHEMA.columns (esp. ra, dec, pmra/pmdec + errors, parallax +
   error, ref_epoch, phot_g_mean_mag, source_id).
3. Must-return control BEFORE trusting empties or the inventory:
   a cone on the Sirius field (RA 101.287, Dec -16.716, radius 0.1 deg,
   as in gaiaorphans 02) AND a 2-arcsec cone round-tripping a returned
   source, run against the DR4-equivalent table if it exists, else
   against gaiadr3.gaia_source as the TAP-path control. The control
   outcome (rows returned / endpoint / status) is recorded verbatim.
   If the TAP path itself returns no rows for the control, empties are
   NOT trusted and the DR4 branch stops.
4. If no DR4 gaia_source-equivalent table is listed in TAP_SCHEMA, or
   every DR4 table is unreachable (timeout/HTTP error after retries),
   record per table: NOT CHECKED (unreachable / not listed), stop the
   DR4 branch, and do NOT scrape the web. DR3-vs-DR4 comparison for the
   same sources is then NOT CHECKED for DR4.
5. If a DR4 table exists and the control passes on it, query it in the
   same three field boxes as gaiaorphans (1049: RA 149.0–151.5,
   Dec 1.2–3.2; 1062: RA 56.5–61.0, Dec -50.8–-48.0; 1084: RA 259.5–267.5,
   Dec 71.5–74.5 — 1084 uses the A1-repaired eastern extent, not the
   truncated 266.5), in 0.5-deg Dec strips, sequential, caching rows
   per strip under `work/muse_gaia4new/gaia/`. State rows per field box.

## Fallback if DR4 is unreachable (frozen here, per task brief)
If DR4 TAP is unreachable entirely (no table listed, or control fails
after retries): deliverable = the documented inventory attempt plus a
DR3-based fallback = re-running the frozen matching below with the
cached DR3 catalogues as *both* sides (DR4 side replaced by DR3), which
by construction yields zero "new" matches; this is reported explicitly
as "DR4 NOT CHECKED — new-match count is vacuous, not a DR4 null
result". A scoped limits/matching-statistics Skydex draft is prepared
(coordinator decides). No DR4 result is fabricated.

## Matching (frozen)
Replicates gaiaorphans 03 exactly, applied independently to DR4 and to
DR3 (cached rows read-only) at the SAME radii:
- Roman epoch per source: `mjd` column where present (1049/1062),
  else field-median year; 1084 fallback MJD 61340.0 (~2026.8) as before.
- Propagate each Gaia source with pmra/pmdec from its `ref_epoch`
  (per source if present and finite, else 2016.0 for DR3 / the table's
  stated median for DR4) to the field-median Roman epoch:
  ra += pmra*dt/(3.6e6*cos dec), dec += pmdec*dt/3.6e6, dt in years.
- Primary tier: propagated position within **1.0 arcsec** (sources with
  PM). Catalogue tier: no-PM (2-parameter) sources at catalogue
  position within **1.0 arcsec**. Extended tier (reported separately,
  never counted as a match): catalogue position 1.0–5.0 arcsec.
- A source is DR4-matched / DR3-matched under these tiers identically.
- Sensitivity tally at 2.0 arcsec propagated is recorded but does not
  define "new" (frozen).

### New-match definition (frozen)
A Roman source is a **DR4-new distance-supported candidate** iff ALL of:
(a) DR4 match in the primary/catalogue 1.0-arcsec tier above;
(b) parallax_over_error = parallax/parallax_error >= 3 (finite, parallax>0)
    OR proper-motion S/N >= 3, where PM S/N =
    sqrt((pmra/pmra_error)^2 + (pmdec/pmdec_error)^2) (finite errors >0);
(c) NO DR3 match within the same 1.0-arcsec primary/catalogue tiers
    (extended 1–5 arcsec DR3 neighbour does NOT disqualify, but is
    recorded per object as "DR3 extended neighbour");
(d) not position/motion-matched to pm lists (PR 532/533/564 or
    gaiaorphans known-pm/known lists) within 2.0 arcsec — such objects
    are flagged "known mover, not re-claimed" and excluded from (new).
Report counts per field x tier (T1/T2) for: DR4-matched, DR3-matched,
new per (b), new without (b), DR4-only any, and real vs shifted.

### Controls (frozen)
Shift every Roman position by +-60 arcsec in RA and Dec (4 shifts,
cos(dec) applied), re-run identical DR4 and DR3 matching; report
matched/new counts real vs each shift, per field. Chance new-match
rate = shifted new counts.

## Per-object follow-up for new candidates (frozen, applied in order)
1. DR4 astrometry: parallax, parallax_error, S/N; pmra/pmdec + errors,
   PM S/N, total PM; implied distance 1000/parallax pc (only if
   parallax S/N>=3; flagged inferred, Lutz–Kelker caveat stated);
   G, BP, RP, BP-RP if present in the DR4 table.
2. Roman colours/sizes from the sample row (mag per filter, sharp,
   ext, fwhm, ell, nexp/nep, edge_med where present).
3. Dedupe vs gaiaorphans triage (`orphans_final_*.csv`) and pm lists
   (read-only): record prior triage class per candidate; known movers
   flagged, never re-claimed.
4. Skydex index check via `code/skydex/match.py` only (index rebuilt
   by coordinator flow if stale; record index version/date used);
   record matches within 10 arcsec.
5. Pixel check (claimed subset): L3 coadd stamps via the copied/adapted
   gaiaorphans photlib approach (`code/muse_gaia4new/photlib.py`
   copied from gaiaorphans, CHAIN_DIR pointed at own folder); needed
   stamps only, rendered PNGs kept small in work/, raw range-read
   chain caches deleted after rendering except PNGs. Criterion
   (frozen): a compact stellar PSF centred within ~2 px of the cross
   in F158 (and a second filter where available) = point-like PASS;
   absent/offset/blended/mask-edge = FAIL (not claimed).
   **Latent note (frozen statement):** latent/persistence images apply
   to sources claimed from a single exposure/date; these candidates
   are multi-visit catalogue sources (sample requires N detections
   across visits in 1084 / nep recorded in 1049-1062 and are DR4-
   astrometry-supported), so the latent-predecessor test is stated
   inapplicable to the claimed *population* — but any candidate with
   nexp<=2 or nep==1 is pixel-checked and flagged single-visit, and
   the latent test outcome is recorded if such a candidate exists.
6. No WD/nearby classification beyond DR4 astrometry + colours
   evidence: objects are "distance-supported candidates" with measured
   parallax/PM and quoted colours; absolute magnitude (from parallax
   distance + G) may be quoted as arithmetic, class words ("white
   dwarf", "nearby M dwarf") only as hypotheses tied to that arithmetic.

## Skydex drafting (frozen)
Draft in `skydex/muse_gaia4new/` ONLY for objects passing (a)–(d) plus
pixel PASS; otherwise a scoped limits/matching-statistics entry
(coordinator decides). Credit wording (task brief): discoverer
`"@pmcao, Anna Cao, Alex Cao"`; found_by
`"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"`;
measured_by `"@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products"`. (This is the
wave wording used for the gaiaorphans PR 825 entry, superseding the
generic Claude wording in AGENTS_COMMON for this coordinator's PRs.)
Staging proven: grep-before-sed planted-bad-file test in a scratch
dry-run, offline validator, limits <=95 files / <4 MB total / <=500 KB
per file / <=150 KB per cutout / short_description <=120 chars.
Staging script must fail if either file-count or total-size limit is
exceeded.

## Amendments
### A1 — 2026-12-13 (after first DR4 box attempt, BEFORE any matching; query mechanics only)
Seen: the 0.5-deg Dec-strip sync queries against gaiadr4.gaia_source
return HTTP 408 "Job timeout/aborted" (3 attempts each; 1049 all four
strips failed, first 1062 strip failed) even though the Sirius control
cone on the same table returns 5 rows. This is a TAP sync-query size/
timeout limit, not source absence. Amendment: query the same field
boxes in smaller tiles (RA width <=0.625 deg, Dec height 0.25 deg),
sequential, same endpoint/UA/timeouts, caching each tile; merge and
dedupe by source_id. If sync tiles still time out server-side, fall
back to TAP async (UWS) jobs for the same tiles. No sample, tier,
radius, or new-match definition changes.

### A2 — 2026-12-13 (after A1 tile test, BEFORE any matching; query geometry only)
Seen: even a 0.625x0.25 deg BETWEEN tile times out server-side at 60 s
(sync HTTP 408; async UWS job ABORTED "Maximum execution time (60 s)
reached"), while spatial CIRCLE cone queries on the same table succeed
in seconds (test at COSMOS centre: r=0.1 deg 144 rows/7.1 s, r=0.25 deg
874 rows/8.6 s, r=0.5 deg 3,473 rows/3.1 s). Amendment: query DR4 with
overlapping CIRCLE cones of radius 0.5 deg on a 0.7-deg grid (RA spacing
0.7/cos(dec) deg) whose union covers each field's Roman sample footprint
expanded by 0.1 deg in RA/Dec (margin covers the +-60 arcsec shifted
controls and any plausible proper-motion displacement between the DR4
reference epoch and the Roman epoch <<< 0.1 deg). Dedupe merged rows by
source_id; report unique rows per field and the covered footprint
(min/max). No sample, tier, radius, or new-match changes.

(none other; any later change dated here with reason, before use)
