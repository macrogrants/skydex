# RULES - muse_1007orphan (Roman program 1007 bright point sources with NO Gaia DR3 and NO Gaia DR4 counterpart)

Frozen: 2026-12-13T23:32Z (kurn), BEFORE any Gaia DR3/DR4 matching of the
program-1007 parent sample in this search, and before any orphan list exists.
Seen before this freeze: AGENTS_COMMON.md, progress-muse.md (wave 19 line
naming this agent), PLAN_BACKGROUND.md, the published design and results of
muse_keporphanx (1087 Kepler tile orphans; method template, its tile is NOT
this footprint), muse_1007pmroman step-0 epoch audit (1007 alone: 68 F146
exposures, ONE night MJD 61358.51-61359.08, span 0.568 d; 1224 F146 detector
catalogues), muse_1007varnative stepzero (544 exposures, 8 filters x68,
17 pointings), and Gaia cache inventory aggregates only (row counts and
RA/Dec ranges of the sibling DR3/DR4 cone-union caches; NO match, NO orphan
count). Amendments appended dated with reason and what had been seen; no
frozen gate is loosened after seeing survivors.

## Machine / folders / credit (frozen)
Own folders ONLY: code/muse_1007orphan/, work/muse_1007orphan/,
skydex/muse_1007orphan/. No git/PRs/submissions (coordinator publishes).
1 computing worker; start a worker only while 1-min load <40, never >=48
(rechecked before every step in run_all.sh); nice -n 19 ionice -c3; thread
vars OMP/OPENBLAS/MKL/NUMEXPR =1 in os.environ before numpy in every script
and in the shell. Read-only reuse of sibling caches (no edits to other
agents files). Generic client name orphan1007/1.0 for any public query;
no personal or identifying details in any request.
House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".

## Novelty / dedup gate (done first, on disk, 2026-12-13)
- muse_keporphanx (own wave-16 sibling): program 1087 Kepler mega-tile
  bright Gaia orphans (35 UNKNOWN-NED-NOT-CHECKED rows). Task brief assigns
  THIS agent the program 1007 pointings only. Method adapted from
  keporphanx (credited in scripts); footprint disjoint in program terms.
  Any finalist within 2 arcsec of a keporphanx UNKNOWN row is flagged
  KNOWN-DEDUPE-KEPORPHANX, never re-claimed as new.
- muse_1007pmroman: Roman-only PM slopes using 1043/1087 epochs WITH 1007 as
  late epoch (different observable: motion; this search needs no Roman
  baseline, see Baseline audit). Its F146 detection cache is reused
  read-only as the parent-detection input; its passers (if any exist at
  verdict time) are deduped by 2 arcsec position.
- muse_1007varnative: within-night periodic variables in 1007 (different
  observable). muse_1007brightflux (wave 19 sibling): bright-flux /
  saturation accounting (different observable). diff1007: 1043 pixel
  differencing, 1007 NOT SEARCHED there. pm Kepler batch: 1087 tile,
  deduped by position against its candidate list.
- Skydex index check on finalists via code/skydex/match.py (recorded).

## Baseline audit (frozen reasoning, from step-0 aggregates above)
Program 1007 alone spans 0.568 d (MJD 61358.51-61359.08, 17-pointing
mosaic, 8 filters x68 exposures). A Roman-only proper-motion baseline
inside 1007 alone is unusable (peak displacement at 250 mas/yr is
0.4 mas). Therefore this search is CATALOGUE-POSITION matching: Roman
1007 catalogue positions (median ra_psf/dec_psf per clustered source) are
matched against Gaia DR3 and DR4 positions PM-propagated to the Roman
epoch. No Roman PM is measured and none is required. The single-night
multi-exposure repeat structure replaces the multi-date gate of the
1087-tile search (G5 below, plus the predecessor-exposure latent test),
because a single visit cannot be treated as multi-date evidence.

## Question
Roman program-1007 F146 bright point sources with NO Gaia DR3 counterpart
AND NO Gaia DR4 counterpart within the frozen propagated radius. At
F146<=20 Gaia is essentially complete for ordinary stars, so a propagated
orphan is anomalous (very red/faint in G, artefact, or genuinely
uncatalogued). No physical class is claimed for any survivor: the headline
is an UNKNOWN-OBJECTS table only.

## Parent sample (frozen)
- Detection input (read-only sibling cache, provenance logged):
  work/muse_1007pmroman/det_1007.parquet if its done-marker exists at build
  time (per-detection cuts there: S/N>=10, F146<=21.5 from
  psf_flux AB=31.4-2.5log10(flux), 0.3<=sharpness<=1.3, is_extended False,
  no image_flags cut). If absent, code/muse_1007orphan/01_fetch.py fetches
  the same 1224 public 1007 F146 L4 detector catalogues with identical
  cuts (adapted from muse_1007pmroman/01_fetch.py extract(), credited) and
  deletes each catalogue after extraction. Which path ran is logged.
- Clustering (frozen): tangent plane about (294.32, +46.39); 1.0 arcsec
  grid cells, cell centroids merged when <1.0 arcsec apart (union-find,
  deterministic), as in the kepgaia4new sample pattern. Per cluster:
  median ra/dec/mag, n_det, n_exp, n_visits (visit = exposure id before
  the final _NNNN), n_first (detections in _0001 exposures, the first
  exposure of a 4-exposure visit), sharp_med, epoch_mjd median, and the
  highest-S/N detection (best_exp/best_det/best_x/best_y) plus the
  highest-S/N _0001 detection (first_exp/first_det/first_x/first_y) for
  pixel stamps.
- HEADLINE parent: median F146 <=20.0 and n_det>=3.
  Mag strata (frozen): S1 <=18.0; S2 18.0-19.0; S3 19.0-19.5; S4 19.5-20.0.
- FAINT CONTROL stratum (completeness falloff only, never headline):
  20.0<mag<=21.5 and n_det>=3, identical matching.
- nn_arcsec = nearest other cluster centre (all clusters with n_det>=3).

## Gaia catalogues (frozen, read-only sibling cone-union caches)
- DR4: work/muse_kepgaia4new/gaia/gaia4_1087.csv (deduped by source_id in
  script; ref_epoch per row, frozen 2017.5 family).
- DR3: work/pm/kepler1087/gaia_all.parquet (deduped by source_id; no
  ref_epoch column -> 2016.0 frozen, DR3 standard).
- Propagation (frozen): one epoch group for all parents (median Roman
  epoch of the parent sample; the 0.568 d span changes a 1 arcsec/yr
  proper motion by <2 mas, negligible at the frozen radii).
  ra += (pmra*dt/3.6e6)/cos(dec); dec += pmdec*dt/3.6e6 with
  dt = roman_year - ref_epoch (roman_year from median epoch_mjd,
  MJD 51544.0 = 2000-01-01.5 convention, stated in code).
  Sources without finite PM stay at catalogue position.
- Coverage guard (frozen): DR4 cone centres work/pm/kepler1087/cones.csv
  (314 cones, radius 0.5 deg). A parent >0.49 deg from every cone centre
  is flagged COVERAGE-EDGE and can never be headline UNKNOWN (counted).
  DR3 cache comes from the same cone centres.

## Match radii and orphan definition (frozen)
- PRIMARY radius 1.0 arcsec to the PM-propagated position. ORPHAN iff NO
  DR3 AND NO DR4 source within 1.0 arcsec propagated.
- Sensitivities reported (never redefine orphan): 0.5 and 2.0 arcsec tiers;
  nearest propagated DR3/DR4 distances (search to 5 arcsec) and
  catalogue-position nearest distances per parent.
- Catalogue-position match <=1.0 arcsec but propagated >1.0 arcsec:
  PM-SUSPECT, never headline UNKNOWN.
- Propagated neighbour in 1-2 arcsec: NEAR-GAIA, excluded from headline.

## Controls (frozen)
- C1 Shifted positions: +-30 arcsec in Dec and +-30 arcsec/cos(dec) in RA
  (4 shifts), identical radii/propagation/coverage handling; orphan rates
  per stratum incl. faint control. Shifted matched fraction estimates the
  chance-match probability at 1.0 arcsec.
- C2 Positive/completeness control: parents with a propagated match
  <=0.3 arcsec per stratum (the matched denominator). No Gaia injection
  is claimed (impossible through published catalogues); completeness is
  measured directly against C1.
- C3 Planted-source pipeline test (in 01_match.py): 500 DR4 sources in the
  footprint box with finite PM are planted as synthetic Roman parents at
  (a) their propagated positions (must match <=0.05 arcsec) and (b) the
  same positions offset +3 arcsec in Dec (must orphan at 1 arcsec and be
  NEAR-GAIA at 2 arcsec). Recovery counts reported; a failure stops the
  search for repair before any count is used.
- C4 Faint-stratum control: orphan rate at 20-21.5 vs S1-S4.

## Headline eligibility gates (frozen, before pixel vetting)
PIXEL FINALIST iff ALL hold:
  G1 bright tier S1-S4 (F146<=20.0, by parent construction)
  G2 nearest propagated DR3 AND DR4 distance >2.0 arcsec (no NEAR-GAIA)
  G3 catalogue-position nearest DR3/DR4 distance >1.0 arcsec (no PM-SUSPECT)
  G4 nn_arcsec >=2.0 arcsec
  G5 single-night repeats: n_exp>=3 AND n_first>=1 (seen in the first
     exposure of at least one 4-exposure visit; excludes the classic
     visit-latent pattern absent-in-exposure-1/present-in-2-and-3)
  G6 sharp_med in [0.3,1.3]
  G7 coverage: not COVERAGE-EDGE (within 0.49 deg of a DR4 cone centre)
Cap: at most 40 pixel finalists, ranked mag ascending, tie-break rid
ascending (frozen ranking, before any orphan is known). All other
eligible orphans stay catalogue-level (NOT-PIXEL-VETTED-CAP, count stated).

## Pixel vetting (frozen; capped finalists)
For each finalist: L2 F146 cal stamps (public bucket, in memory only) at
the best detection AND at the highest-S/N _0001 detection: WCS-resampled
12 arcsec stamps centred on the catalogue position (method adapted from
muse_keporphanx/04_pixels.py, credited). Automated: centroid offset <2 px
and peak offset <12 px. Visual: I inspect every stamp myself; PASS =
centred point-like source in BOTH stamps, no spike/bleed/trail through
centre, no broad latent footprint; FAIL = artefact/neighbour explains it;
UNCLEAR otherwise. Only visual PASS on both stamps can be UNKNOWN; an
automated peak-guard fail caused by an unrelated bright neighbour does
not override a clean visual PASS with centroid <2 px (documented per row,
as in keporphanx).

## Latent / persistence test (frozen, catalogue level)
For every finalist detection: the preceding F146 exposure on the same
detector (68 F146 exposures ordered by mjd per detector) is searched for
a bright source (mag<=18.5) within 2.5 px of the same detector pixel.
Any hit = LATENT-SUSPECT (excluded from UNKNOWN). Outcome stated per row.
Limitation stated in entry: predecessor test is within the F146 sequence;
cross-filter predecessors are checked only if the sibling all-filter
1007 detection cache is complete at verdict time (recorded which ran).

## Known-object checks (fresh, per pixel finalist)
(a) SIMBAD TAP cone, 30 arcsec query, 2 arcsec identity radius, Harvard
    mirror, canary on a known SIMBAD object in the same run first;
(b) NED TAP cone, 30 arcsec query, 2 arcsec identity radius, canary first
    (failure = NOT CHECKED named per row, distinct verdict, never plain
    UNKNOWN - see keporphanx Amendment A3 precedent);
(c) Skydex index match.py cone 10 arcsec;
(d) 2 arcsec position dedupe vs: pm Kepler candidate list, keppmroman
    passers, keporphanx UNKNOWN rows, 1007pmroman passers if present.
Query dates, radii, UA orphan1007/1.0, sequential requests, responses
cached under work/muse_1007orphan/cones/ with a query log.

## Verdicts (frozen; no class claim)
UNKNOWN-OBJECTS headline row iff: primary orphan + G1-G7 + pixel PASS
(both stamps) + latent PASS + SIMBAD done with no hit <2 arcsec + NED
done with no hit <2 arcsec + Skydex no hit + dedupe no hit <2 arcsec.
Otherwise: NEAR-GAIA / PM-SUSPECT / BLEND-SUSPECT / SINGLE-VISIT-G5 /
PIXEL-FAIL / PIXEL-UNCLEAR / KNOWN-<catalogue> / LATENT-SUSPECT /
COVERAGE-EDGE / NOT-PIXEL-VETTED-CAP / NOT-CHECKED-<reason> /
UNKNOWN-NED-NOT-CHECKED (NED-unavailable rows meeting every other test).
No stellar/extragalactic class is asserted for any row.

## Deliverables (frozen)
- Headline UNKNOWN-OBJECTS table (rid, RA/Dec, mag/stratum, n_det, n_exp,
  n_first, sharp_med, nn, nearest DR3/DR4 propagated + catalogue
  distances, pixel/latent/SIMBAD/NED/Skydex/dedupe outcomes, verdict)
  plus the full orphan table in work/.
- Real vs C1 (4 shifts) orphan counts per stratum incl. faint control;
  0.5/2.0 arcsec sensitivities; C3 planted-test recovery counts.
- Figures (PNG <=150KB each, every one viewed by me): (1) orphan fraction
  per stratum real vs shifted mean; (2) frozen gate funnel; (3) pixel
  contact sheet of finalist best stamps labelled by rid.
- Draft entry skydex/muse_1007orphan/<id>/ with claim: and reproduce:
  naming every staged file; images.figure for the rates figure; exact
  house credit above; short_description <=120 chars.
- Staging limits <=95 files, <4MB total, <=500KB/file, <=150KB/image;
  stage script fails on any limit; leftover-path test as pre-sed
  if grep ...; then exit 1; fi, PROVEN by a planted bad file in a scratch
  dry run (rc!=0) vs clean rc=0; offline validator exit 0 logged.
  HANDOFF.md kept current. No git/PRs by this agent.

## Not checked / limitations (to state in entry)
Gaia completeness is colour-dependent (orphanhood is a catalogue statement,
not a class); F146-only parent here (no colour from this search);
PS1/GPS1+/CatWISE status not re-derived (SIMBAD/NED cones only);
single-night data: no Roman PM, no second-epoch confirmation within 1007;
latent predecessor test limited to the F146 sequence unless the sibling
all-filter cache is complete; pixel vetting covers only the frozen cap-40
brightest eligible orphans (rest catalogue-level, count stated); parent
detections and Gaia cone caches are sibling read-only inputs (provenance
and dedupe counts stated); NED status per canary outcome at run time.

## Amendments
(none at freeze, 2026-12-13T23:32Z)

## Amendment A1 - 2026-12-14 (before draft run; verdicts v1 superseded if changed)
All-filter predecessor latent test ACTIVATED: the sibling muse_1007varnative
all-filter 1007 detection cache (points_parts) is complete at verdict time,
so per the frozen latent section the cross-filter predecessor check runs
(05b_allfilter_latent.py: previous exposure overall on the same detector,
bright mag<=19 within 2.5px). 10_verdicts.py now requires BOTH latent tests
PASS for UNKNOWN. Sibling muse_1007pmroman deleted its det_1007.parquet cache
after its own completion (discovered 2026-12-14, after our 02_build and
05_latent had already run on it; provenance in build_log.json); our own
identical cache was refetched via the frozen 01_fetch.py fallback for the
05b stage. No gate value loosened.

## Amendment A2 - 2026-12-14 (mechanics fix, before draft; discovered by the 05b scan itself)
Self-match bug in the predecessor latent tests: within-visit exposures are
near-undithered, so a finalist brighter than the bright cut (18.5 in 05;
19 in 05b before this fix) matches ITSELF in the preceding exposure within
2.5px. Evidence: 05 hits occurred only for the two finalists with mag<=18.5
(rid6961 18.38: 7 hits; rid33138 18.43: 27 hits; all 38 others mag>18.79: 0),
and un-fixed 05b hit ~75pct of tasks in proportion to finalist brightness.
Fix: predecessor detections within 1.0 arcsec on the sky of the finalist are
excluded as self-matches in both 05_latent.py and 05b_allfilter_latent.py
(the frozen test intent - a DIFFERENT bright star at the same pixel in the
preceding exposure - is unchanged; no gate value loosened). Both tests rerun;
earlier latent outputs superseded. rid6961 remains excluded by its pixel
UNCLEAR verdict regardless of the latent outcome.
