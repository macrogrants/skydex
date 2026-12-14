# RULES — muse_gaiadr41007apclass (Gaia DR4 ap_class/DSC x Roman 1007 cone)

Frozen: 2026-12-14 (kurn), BEFORE any ap_class DSC tier count for program 1007
in this search. Seen before freeze: AGENTS_COMMON.md, PLAN_BACKGROUND.md,
progress.md tail, muse_m13apclass and muse_bulgeapclass RULES/HANDOFF/code,
muse_gaiadr41007xp RULES/HANDOFF and sibling sample SCHEMAS/counts only
(sample 24,755 rows, gaia union 71,778, real matched 21,453 unique — sibling
aggregates, no DSC tier count). Amendments appended dated; no frozen gate is
loosened after seeing survivors.

## Machine / access (frozen)
Kurn only, no Mac compute. Own folders ONLY: code/muse_gaiadr41007apclass/,
work/muse_gaiadr41007apclass/, skydex/muse_gaiadr41007apclass/. No git/PRs.
1 computing worker; start a compute step only while 1-min load <40, never
at >=48 (checked before each step in run_all.sh); nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR=1 in os.environ before numpy in every script.
TAP sequential, 1 request at a time, generic UA sky-gaiadr41007apclass/1.0,
no personal details in any request. ESA outage handling (frozen here, AIP
precedent of muse_gaiadr41007xp Amendment A4 / muse_gaiadr4eclipticxp):
ESA TAP sync first (HTML maintenance bodies rejected); on failure the same
gaiadr4 query goes to the Gaia@AIP partner async TAP
(https://gaia.aip.de/tap/async). Endpoint used per query is logged by
taplib. If both fail, the affected table is NOT CHECKED, never empty-trusted.

## Novelty / dedup gate (done first, on disk, 2026-12-14)
- muse_m13apclass: ap_class/DSC x M13 cone (1055) — different footprint.
- muse_bulgeapclass: ap_class DSC tiers x Roman bulge 1054 — different footprint.
- muse_gaiadr41007xp: Gaia DR4 XP/AP-XP classification x 1007; it uses
  gaiadr4.ap_class ONLY as a galaxy/quasar <=0.5 veto inside frozen XP
  classes and took NO DSC tier census; its closeout is AP-XP NOT CHECKED.
  This product (ap_class DSC tier census + HIGH-tier UNKNOWN table x 1007)
  is disjoint; sibling caches are reused read-only and disclosed.
- muse_gaiadr41043qso / 1061qso / gaiadr4qsolmc etc.: ap_class/DSC on other
  footprints (1043, 1061, LMC). All other muse_1007* agents are other
  observables (alert, brightflux, colvar, cosmic, crosstalk, ebls,
  hotpixels, nonlin, nss, orphan, persistence, pmroman, skyflat, varnative).
Verdict: ap_class DSC tiers x Roman 1007 cone NOT covered. Proceed.

## Question
For Gaia DR4 sources matched (proper-motion propagated) to the frozen
bright Roman 1007 sample in the 1007 cone/box (RA 293.55-295.30,
Dec 45.80-46.90; sibling footprint), what do gaiadr4.ap_class DSC combmod
probabilities (star/galaxy/quasar) say, per Roman nearest-neighbour density
stratum, against shifted-position controls? Headline = high-probability
quasar/galaxy DSC matches with a real Roman counterpart, outside prior
selections, pixel-verified, with fresh SIMBAD/NED/Skydex checks.
No QSO/galaxy/AGN identification beyond the DR4 DSC tier label plus these
frozen gates is claimed.

## Roman parent sample (frozen; read-only sibling caches, provenance)
- work/muse_gaiadr41007xp/roman_sample_1007.parquet (read-only): rows from
  muse_1007orphan F146 clusters with 15<=F146 mag<=20, nn_arcsec>=2,
  0.3<=sharp_med<=1.3 (24,755 rows; sibling frozen sample).
- Real match: work/muse_gaiadr41007xp/matched_real_1007.parquet
  (read-only; PM propagated ref_epoch 2017.5 -> 2026.87, nearest, hit iff
  sep<2 arcsec; gaia_sep and gaia_source_id stored per Roman row).
  Headline tiers use the stricter sep<1.0 arcsec subset (frozen here,
  bulgeapclass precedent); 1-2 arcsec is a reported sensitivity ring only.
- Density strata (frozen): nn_arcsec in [2,3), [3,5), [5,inf). All crowding
  controls reported per stratum, never only globally.

## Gaia DR4 (frozen; own ap_class fetch + canary)
- Own TAP canary BEFORE any join (00_canary.py, sequential, ESA then AIP
  per taplib): (a) gaiadr4.ap_class by-id for source_id 3836258810193119360
  returns exactly 1 row; (b) 1007 cone gaia_source (294.32,+46.39,r=0.1deg)
  TOP 20 returns 20. If both endpoints fail both canaries, stop:
  ap_class = NOT CHECKED (frozen waiter outcome, stated, no counts).
- ap_class fetch (01_fetch_apclass.py): own sequential fetch by source_id
  IN-lists (chunk 5000, split-on-failure to halves, cached per chunk under
  work/muse_gaiadr41007apclass/apclass_chunks/) for the union of the
  sibling matched id lists real + shift_ra60 + shift_dec_60
  (work/muse_gaiadr41007xp/matched_ids_1007_*.txt, read-only).
  Columns: source_id, classprob_dsc_combmod_star/galaxy/quasar.
  Coverage (fraction of matched ids with an ap_class row) is reported;
  absence is never read as a probability.
- Controls: Roman positions shifted +60 arcsec RA and -60 arcsec Dec,
  re-matched to the same read-only sibling gaia_union.csv with the same
  propagation/nearest method (copied from muse_gaiadr41007xp 03_match.py,
  credited in code), hit iff sep<2 arcsec; headline comparisons at sep<1.0.
  Shifted rows join the same own ap_class cache. Planted test (frozen):
  200 Gaia sources planted at their propagated positions through the same
  matching path must recover 200/200 at <2 arcsec (median sep reported);
  the same 200 planted +60 arcsec in Dec are reported as a guide only.

## DSC tiers (frozen; bulgeapclass definitions exactly)
Let ps, pg, pq = classprob_dsc_combmod_star/galaxy/quasar.
- HIGH-QSO: pq>=0.90 AND pg<=0.10
- HIGH-GALAXY: pg>=0.90 AND pq<=0.10
- MID-QSO: 0.50<=pq<0.90 (and pg<0.90)
- MID-GALAXY: 0.50<=pg<0.90 (and pq<0.90)
- HIGH-STAR (context): ps>=0.90
- AMBIG-DOUBLE: pq>=0.90 AND pg>=0.90 (always reported, never headline)
Sensitivity only: pq>=0.99 / pg>=0.99 counts. Tiers per unique matched
gaia_source_id (first Roman row per id; row-level also reported in tables).
PM/parallax/RUWE from gaia_source are recorded per row as diagnostics
only (no PM gate: 1007 is a field, not a cluster; no bulk model frozen).

## Headline eligibility (frozen catalogue gates, before pixel/cones)
Unique matched source is a catalogue headline candidate iff ALL:
  H1 tier HIGH-QSO or HIGH-GALAXY; H2 propagated sep<1.0 arcsec;
  H3 ap_class row present; H4 outside prior selections (dedupe below,
  no hit within 2 arcsec in any checked prior list that has ra/dec);
  H5 Roman nn_arcsec>=2 (by sample construction).
Prior-selection dedupe lists (read-only, 2 arcsec, ra/dec required; a list
absent or without ra/dec is NOT_CHECKED-STRUCTURE, never silently passed):
  (i) muse_gaiadr41007xp closeout_unique_noapxp if present;
  (ii) muse_gaiadr41007xp classified_unique_dedupe overlap_any_prior subset
       if present;
  (iii) muse_1007orphan disposition/orphan tables with ra/dec if present;
  (iv) muse_1007nss tables with ra/dec if present.
Per-list hit flags and notes recorded per row.

## Pixel vetting (frozen; capped finalists)
Cap: at most 30 = up to 15 HIGH-QSO + up to 15 HIGH-GALAXY, ranked within
tier by tier probability desc, then gaia_sep asc, then source_id asc
(frozen here, before any candidate is known).
Method (adapted from muse_gaiadr41007xp 08_pixel.py, credited in code):
use the catalogue row's best F146 detection (best_exp/best_det/best_x/
best_y from the sibling sample), fetch that L2 _cal.asdf from the public
1007 bucket (deleted after use), measure aperture growth f(0.4as)/f(0.2as),
centroid offset, growth of the brightest other catalogue star 200-2000 px
away in the same exposure/detector (muse_1007orphan det_1007.parquet),
bright neighbours within 1.2 arcsec (flux ratio from mags) and a wedge
test toward the brightest such neighbour.
Pixel PASS (frozen): centroid offset<=0.30 arcsec AND growth>=0.60*gstar
AND (HIGH-QSO only: growth<=1.30*gstar; HIGH-GALAXY: no upper bound,
growth reported as morphology diagnostic) AND no bright neighbour AND
wedge not triggered. PIXEL_NOT_CHECKED when the L2 fetch fails or the
detector catalogue is unavailable (recorded, never passed silently).
Latent test: candidates rest on the multi-exposure F146 cluster sample
(n_det>=3 over the night), not a single date/exposure, so the
single-visit latent test is inapplicable as gated (bulgeapclass /
1007xp precedent, stated in the entry).

## Fresh known-object checks (per pixel PASS finalist)
(a) SIMBAD TAP cone 30 arcsec, Harvard mirror, generic UA, sequential,
    3C 273 canary in the same run; hit <=10 arcsec disqualifies UNKNOWN
    (KNOWN-SIMBAD), 10-30 arcsec reported not disqualifying; canary/query
    failure = NOT CHECKED per row.
(b) NED TAP cone 30 arcsec, NGC 1316 canary in the same run; same 10 arcsec
    identity radius (KNOWN-NED).
(c) Skydex index code/skydex/match.py cone 2 arcsec; a hit disqualifies
    UNKNOWN (KNOWN-SKYDEX). Index state as found on disk, recorded.
TNS not applicable (classification scope), stated.

## Verdicts (frozen)
UNKNOWN-OBJECTS row iff HIGH + sep<1 + outside prior + pixel PASS +
fresh SIMBAD and NED done with no hit <=10 arcsec + Skydex done with no
hit <=2 arcsec. Wording: "DR4 ap_class high-probability quasar/galaxy DSC
match with a pixel-verified Roman counterpart, outside prior selections,
no fresh SIMBAD/NED/Skydex counterpart within the stated radii" — never
"new AGN"/"confirmed quasar/galaxy".
Otherwise MID-TIER / RING-1-2AS / PRIOR-SELECTION / PIXEL-FAIL /
PIXEL_NOT_CHECKED / KNOWN-SIMBAD / KNOWN-NED / KNOWN-SKYDEX /
NOT-PIXEL-VETTED-CAP / NOT-CHECKED-<reason>, with counts for every category.
If the headline table is empty, the entry is a search/limits entry.

## Deliverables (frozen)
- UNKNOWN-OBJECTS table (source_id, RA/Dec, tier + ps/pg/pq, sep, G, BP-RP,
  F146 mag, nn stratum, pixel measurements, SIMBAD/NED nearest + distance,
  Skydex outcome, dedupe flags) + tier tables per density stratum (real vs
  2 shifts) + per-detector counts.
- Figures (PNG <=150KB each, every one viewed by the agent):
  (1) tier counts real vs shifted mean per nn stratum;
  (2) sky map of HIGH-tier matched sources in the 1007 box;
  (3) pixel contact sheet of finalist L2 stamps, or an explicit
      "no finalist reached pixel stage" statement.
- Draft entry skydex/muse_gaiadr41007apclass/<id>/ with claim: and
  reproduce: naming ALL staged files; images.figure (viewer figure).
  House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
  out by Muse Ember 1.1 (AI agent) on the public products".
- Staging limits <=95 files, <4MB total, <=500KB/file, <=150KB/image;
  stage script fails on limits; leftover-path test written as
  `if grep -rn ...; then exit 1; fi` and PROVEN by a planted bad file in a
  scratch dry run (rc=1) vs clean rc=0; offline validator
  scripts/check_finding.py --offline exit 0 logged. No git/PRs by agent.
- HANDOFF.md kept current in work/muse_gaiadr41007apclass/.

## Not checked / limitations (to state in entry)
qso_candidates/galaxy_candidates DR4 tables not used (ap_class only).
Roman colours beyond F146 not used as a gate (sample is F146 clusters).
DSC combmod probabilities are Gaia catalogue classifications; in this
field they can misclassify stars/blends — shifted controls measure the
chance floor, they validate no single DSC class. Pixel cap 30 (rest
catalogue-level). Real matching and gaia_union reused read-only from
muse_gaiadr41007xp (sibling TP provenance stated); own ap_class fetch is
the new measurement. If ESA and AIP both fail the canary, this search is
a frozen waiter: ap_class NOT CHECKED and no tier count is reported.

## Amendments
## Amendment A1 2026-12-14 (fetch chunk size; mechanics only, before any tier count)
Seen in the first 01_fetch run before any tier count: canaries PASS via the
Gaia@AIP async TAP (ESA sync serving its maintenance HTML page), but AIP
submit returns HTTP 504 for a 5000-id IN-list query (4 tries, then split).
Fix: chunk size reduced to 500 ids. Timed probes on kurn before this
amendment: 5000-id submits HTTP 504 x4; 200-id subset succeeded after
retries (208s, 200 rows); 1000-id subset inconclusive within a 240s probe
timeout. No table, column, tier, radius or gate changed; the
join set (real+shifted matched ids) is identical. If even 200-id submits
fail at both endpoints, this search becomes a frozen waiter
(ap_class NOT CHECKED) per the frozen rule above.
## Amendment A2 2026-12-14 (top-up fetch; mechanics only, before any tier count)
Seen in the first 01_fetch run (chunk size 500): one chunk failed entirely
after split retries during an AIP HTTP 504 episode (empty chunk file saved,
01 exits 3 by design after writing apclass_matched.csv from the other
chunks), so a small set of union ids has no ap_class row. Fix: 01b_topup.py
recomputes missing = union ids with no row in apclass_matched.csv and
fetches those in 200-id chunks (split-on-failure to 50), merging back into
apclass_matched.csv before 02_join runs; missing/still-missing id lists are
kept in work/. Ids genuinely absent from ap_class (no row returned) stay
missing and are reported as coverage loss in the entry. No tier/gate change.
Same amendment, restart mechanics: after chunk 33 began the same split-retry
grind, the chain was restarted (own processes only) with the split recursion
removed from 01_fetch (tap() retries remain; completed chunk files are
skipped on restart; the empty failed-chunk file is repaired by the top-up).
Canary verdict from the first run (PASS, cached) is reused for the restart;
no tier count had been taken.
## Amendment A3 2026-12-14 (partial-coverage run; endpoint outage, before tier counts)
Seen after the restarted 01_fetch saved apclass_matched.csv (15,397 rows of
22,172 union ids; 13 chunks failed entirely) and a top-up was started:
probes then showed ESA sync still serving its maintenance HTML page and the
Gaia@AIP async endpoint returning HTTP 504 even for a single by-id query
(139s). The top-up was paused (missing ids saved in topup_missing_ids.txt;
apclass_matched.csv preserved) and steps 02-08 run on the fetched subset
with coverage stated in the entry (ap_class-present fraction of unique
matched sources from join_summary.json; ids without a row are coverage
loss, never a probability). No tier/gate/radius changed. Recorded next
step when either endpoint recovers: rerun 01b_topup.py, then 02-08
(caches make this cheap); that rerun supersedes the partial-coverage draft.
## Amendment A4 2026-12-14 (dedupe list correction; mechanics, before pixel stage)
Seen in the first 04_dedupe run on the partial cache (before any pixel or
cone verdict): HIGH sep<1 candidates = 11 (all HIGH-QSO), and list (i)
xp1007_closeout_noapxp hit 11/11 within 2 arcsec. Inspection: that file is
the sibling XP closeout diagnostic table holding ALL 21,453 real-matched
unique sources (those without an AP-XP row in the closeout), i.e. the
parent set itself, not a prior selection; as coded H4 could never pass.
Fix: list (i) excluded with the reason recorded in dedupe_notes.json;
lists (ii)-(iv) unchanged; radius and H4 unchanged. Steps 04-08 rerun.
The 11/11 hit count and parent-set size are disclosed here and in HANDOFF.
