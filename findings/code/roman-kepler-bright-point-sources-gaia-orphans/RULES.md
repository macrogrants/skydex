# RULES — muse_keporphanx (Roman Kepler-tile bright sources with NO Gaia DR3 and NO Gaia DR4 counterpart)

Frozen: 2026-12-13 (kurn clock), BEFORE any Gaia DR3/DR4 matching of the
parent sample in this search. Step-zero aggregates only were seen before
this freeze (`00_stepzero.py`: parent counts per mag tier, n_dates and
nearest-neighbour counts, cache sizes; NO Gaia match, NO orphan list).
Amendments appended dated with reason and what had been seen; no frozen
gate is loosened after seeing survivors.

## Novelty / dedup gate (done first, on disk)
- Wave-12 `muse_keporphan` (same topic): folders `code/muse_keporphan*/`,
  `work/muse_keporphan*/`, `skydex/muse_keporphan*/` checked on kurn
  2026-12-13 — no `muse_keporphan` folders exist (empty at last sweep per
  brief, still empty); `muse_keporphanx` is this wave-16 agent. Proceed.
- Distinct from: `orphanx` + `muse_gaiaorphans` + `muse_romanredorphan`
  (deep fields 1049/1062/1084 + LMC, no 1087 Kepler tile);
  `muse_kepgaia4new` (Gaia-side DR4-new matches in 1087 — its cached
  bright Roman sample and DR4 cone union are REUSED read-only here as
  inputs, its match results are NOT reused; matching is redone with the
  radii frozen below); `muse_keppmroman` (Roman-only Oct->Nov proper-motion
  slopes in 1087; headline = movers. This search = stationary bright
  orphan census, no motion required. Any finalist within 2 arcsec of a
  keppmroman passer/full-table row is flagged in dedupe, not re-claimed
  as new by position); `work/pm` Kepler PS1->Roman PM batch (PR875,
  804 movers; dedupe by 2 arcsec position against its candidate list);
  kepnss4/kepxp4/kepvar4/kepalert4x (start FROM Gaia DR4 tables).
- Skydex index check on finalists via `code/skydex/match.py` (recorded).

## Question
Roman program-1087 (Kepler mega tile, F146 only, 988 exposures,
2026-10-09/10 + 2026-11-03, ~145 deg2) bright point sources with NO Gaia
DR3 counterpart AND NO Gaia DR4 counterpart, using PM-propagated Gaia
positions at frozen radii. At these magnitudes (F146 <= 20) Gaia is
essentially complete for ordinary stars, so a propagated orphan is
anomalous (very red/faint in G, high proper motion missed, artefact, or
genuinely uncatalogued). No physical class is claimed for any survivor.

## Parent sample (frozen; read-only caches, built by siblings)
- HEADLINE parent: `work/muse_kepgaia4new/sample_1087.parquet`
  (read-only): per-detection F146<=20.0, S/N>=10, is_extended==False,
  0.3<=sharpness<=1.3, no image_flags cut; clustered within 1.0 arcsec;
  >=3 detections. 30,750 sources (step-zero: <=17: 3,625; 17-18: 6,169;
  18-19: 9,805; 19-19.5: 6,288; 19.5-20: 4,863). Position = median
  ra_psf/dec_psf; mag = median F146; epoch_mjd = median detection MJD;
  best_exp/best_det/best_x/best_y retained for pixel stamps.
- Mag strata (frozen): S1 <=18.0; S2 18.0-19.0; S3 19.0-19.5; S4 19.5-20.0.
  Headline orphan tiers may come from S1-S4.
- FAINT CONTROL stratum (completeness falloff only, never headline):
  `work/muse_keppmroman/clusters.parquet` (read-only) with
  20.0<mag_med<=21.5 and n>=3 (15,733 step-zero), matched with identical
  radii; orphan rate there shows the expected completeness decline.
- Exclusions counted, not silently dropped: sharp_med outside
  [0.3,1.3] (parent already cut per-detection; median reported).

## Gaia catalogues (frozen, read-only caches; no new TAP cone query)
- DR4: `work/muse_kepgaia4new/gaia/gaia4_1087.csv` (9,427,974 rows incl.
  cone overlaps; deduped by source_id in-script, count reported).
  Columns source_id,ra,dec,pmra,pmdec,parallax,phot_g_mean_mag,...,ref_epoch.
- DR3: `work/pm/kepler1087/gaia_all.parquet` (11,045,339 rows; deduped by
  source_id). No ref_epoch column -> 2016.0 frozen (DR3 standard).
- Propagation (frozen): each Gaia source with finite pmra/pmdec is moved
  from its ref epoch to the Roman source epoch (per-source epoch_mjd ->
  decimal year, MJD/365.25+2000-... using 51544.0 = 2000-01-01.5
  convention stated in code): ra += (pmra*dt/3.6e6)/cos(dec),
  dec += pmdec*dt/3.6e6, pmra in mas/yr already star-times-cos(dec).
  Sources without finite PM stay at catalogue position (catalogue tier).
  2-parameter / no-PM handling identical for DR3 and DR4.

## Match radii and orphan definition (frozen)
- PRIMARY radius: 1.0 arcsec to the PM-propagated position. A parent is
  an ORPHAN (primary) iff NO DR3 source AND NO DR4 source within 1.0".
- Sensitivities reported (never redefine orphan): 0.5" and 2.0" tiers;
  nearest DR3 and DR4 propagated distances (search to 5") per parent;
  unpropagated (catalogue-position) nearest distance per parent.
- A parent with a catalogue-position match <=1.0" but propagated
  distance >1.0" is flagged PM-SUSPECT (possible high-PM Gaia star with
  discrepant PM), never headline UNKNOWN.
- Extended tier 1-2" neighbours are reported per orphan; an orphan with a
  propagated Gaia neighbour in 1-2" is flagged NEAR-GAIA and excluded
  from headline UNKNOWN (kept in the orphan table).

## Controls (frozen)
- C1 Shifted positions: parent RA/Dec shifted by +30" Dec, -30" Dec,
  +30"/cos(dec) RA, -30"/cos(dec) RA (4 shifts), identical radii and
  propagation; orphan rates per stratum S1-S4 + faint stratum. The
  shifted matched fraction estimates the chance-match probability at
  1.0"; real matched fraction must exceed it by construction of a
  complete catalogue — reported per stratum, no threshold tuned on it.
- C2 Positive control: parents with a propagated Gaia match <=0.3" are
  the matched control set (their per-stratum counts are the completeness
  denominator); no artificial injection is claimed — catalogue-level
  completeness is measured directly by the C1 chance rate.
  (Planted test in brief = staging planted-bad-file test below; a
  synthetic-source injection through Gaia catalogues is impossible and
  is recorded as such, not faked.)
- C3 Faint-stratum control: orphan rate at 20-21.5 (expected higher)
  vs S1-S4 — a flat rate would indict the matching, a rising rate
  matches known Gaia completeness falloff.

## Headline eligibility (frozen gates, applied before pixel vetting)
An orphan (primary definition) becomes a PIXEL FINALIST iff ALL hold:
  G1 tier S1-S4 (F146<=20.0) [by parent construction]
  G2 nearest propagated DR3 AND DR4 distance > 2.0" (no NEAR-GAIA flag)
  G3 catalogue-position nearest DR3/DR4 distance > 1.0" (no PM-SUSPECT)
  G4 nn_arcsec >= 2.0" (no close Roman neighbour / blend flag)
  G5 n_dates >= 2 (seen on >=2 distinct MJD dates; single-date orphans
     are tabled separately and require the latent test — see below)
  G6 sharp_med in [0.3,1.3]
Cap: at most 40 pixel finalists, ranked by mag_f146 ascending, tie-break
rid ascending. All other eligible orphans stay catalogue-level
(verdict NOT-PIXEL-VETTED-CAP, count stated). Ranking is frozen here,
before any orphan is known.

## Pixel vetting (frozen; capped finalists)
For each finalist: fetch the L2 `_cal.asdf` for best_exp/best_det from
the public bucket (deleted after use), cut a stamp centred on
best_x/best_y (61x61 px), plus a second-date stamp if a detection on a
different date exists in the parent cache (else recorded single-date).
Inspect every stamp myself (viewed images): PASS = on-centre point-like
source, no diffraction-spike/bleed/satellite-trail morphology through
the centre, no obvious latent footprint; FAIL = artefact/edge/neighbour
explains it; UNCLEAR otherwise. Only PASS can be UNKNOWN.
Latent/persistence: multi-date finalists (G5) do not rest on a single
date; the predecessor-exposure same-pixel check is run at catalogue
level for any finalist whose pixel stamps come from one visit sequence
(first exposure after slew) — outcome stated per finalist. Single-date
orphans failing G5 are never pixel-vetted for headline (verdict
SINGLE-DATE-NOT-TESTED) unless promoted by dated amendment.

## Known-object checks (fresh, per pixel finalist)
(a) SIMBAD TAP cone 30 arcsec (Harvard mirror; canary on a known SIMBAD
    object in the same script run first; failure = NOT CHECKED named);
(b) NED TAP cone 30 arcsec (canary likewise);
(c) Skydex index `match.py` cone 10 arcsec;
(d) position dedupe (2") vs pm Kepler candidate list and keppmroman
    passers table (read-only).
Query dates, radii, client `keporphanx/1.0`, <=1 concurrent per host,
all responses cached under work/muse_keporphanx/cones/ with query log.

## Verdicts (frozen; no class claim)
UNKNOWN-OBJECTS headline row iff: primary orphan + G1-G6 + pixel PASS +
checks (a)-(d) done with no hit within the stated radii (for (d), no
2" hit) . Otherwise: NEAR-GAIA / PM-SUSPECT / BLEND-SUSPECT(nn) /
SINGLE-DATE / PIXEL-FAIL / PIXEL-UNCLEAR / KNOWN-<catalogue> /
NOT-PIXEL-VETTED-CAP / NOT-CHECKED-<reason>. The words "candidate/new
object" appear only in the verdict sense; no stellar/extragalactic
class is asserted.

## Deliverables (frozen)
- Headline UNKNOWN-OBJECTS table (one row per pixel finalist-row:
  rid, RA/Dec, F146 tier/stratum, n_det, n_dates, sharp_med, nn,
  nearest DR3/DR4 propagated + catalogue distances, pixel verdict,
  SIMBAD/NED/Skydex/dedupe outcomes, final verdict) + full orphan table.
- Real vs C1 (4 shifts) orphan/matched counts per stratum incl. faint
  control stratum; sensitivity at 0.5"/2.0".
- Figures (PNG <=150KB each, every one viewed): (1) matched/orphan
  fraction vs F146 mag (real vs shifted mean) with stratum counts;
  (2) funnel counts (parent -> orphan -> gates G1-G6 -> pixel cap ->
  UNKNOWN); (3) pixel contact sheet of finalist stamps (labelled by rid).
- Draft entry `skydex/muse_keporphanx/<id>/` with `claim:` and
  `reproduce:` naming ALL staged files incl. caches; `images.figure`
  if a figure viewer block is used. House credit EXACTLY:
  discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
- Staging limits <=95 files, <4MB total, <=500KB/file, <=150KB/image;
  stage script fails on limits and uses pre-sed if-grep leftover-path
  test; planted-bad-file proof in a scratch dry run; offline validator
  exit 0 logged. No git/PR (coordinator local check; PR only for a
  confirmed new finding).
- HANDOFF.md kept current in work/muse_keporphanx/.

## Not checked / limitations (to state in entry)
Gaia completeness is colour-dependent (very red sources can be bright in
F146 yet faint/absent in G) — orphanhood alone is not a class; no
colour information exists in F146-only 1087 (no second Roman filter);
PS1/GPS1+/CatWISE orphan status not re-derived (SIMBAD/NED cones only);
single-date orphans not pixel-vetted; pixel cap 40 brightest (rest
catalogue-level); row-level match uses sibling caches (provenance +
dedupe counts stated).

## Amendments
(none at freeze)

## Amendment A1 — 2026-12-13T22:15Z (before any Gaia matching run; nothing seen)
Propagation epoch grouping: Gaia sources are propagated per Roman-epoch
group (parents split at MJD 61330.0; each group uses its median epoch
decimal year) instead of a distinct tree per parent. Maximum epoch
deviation within a group is <0.03 yr, i.e. <30 mas even at 1 arcsec/yr,
negligible against the frozen 1.0 arcsec radius. All other frozen rules
unchanged.

## Amendment A2 — 2026-12-13 (before any cone query; orphan counts not yet used for cones)
Cone adjudication radii: SIMBAD/NED queries use a 30 arcsec radius and
record every hit with its separation. An identity hit (disqualifying
for UNKNOWN) is <2 arcsec; hits at 2-30 arcsec are recorded as
neighbours, not identities (Kepler-tile stellar density makes a 30"
identity radius meaningless). Skydex identity radius stays 10 arcsec
as frozen (index cones are sparse). No cone had been queried at the
time of this amendment.

## Amendment A3 — 2026-12-13 (before verdict run; after documented NED service failure)
NED TAP from kurn failed repeatedly on 2026-12-13: 03_cones canary att1-2 HTTP 502 proxy errors, 03d_ned_retry canary att1-2 HTTP 502 (retry process then stopped by the agent), plus direct endpoint tests to both ned.ipac.caltech.edu/tap/sync and /tap timing out at 45 s. All attempts are in cones_log.txt / the session log. SIMBAD (Harvard mirror) canary passed and all 40 SIMBAD cones completed.
Verdict consequence (frozen UNKNOWN definition unchanged): a finalist passing pixel, SIMBAD, Skydex, dedupe and latent checks but with NED unavailable is labelled UNKNOWN-NED-NOT-CHECKED (never plain UNKNOWN), listed in the headline table with its NED column = NOT CHECKED (service unreachable, attempts logged). No NED hit is inferred from the failure.
