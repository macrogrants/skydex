# RULES — muse_bulgeapclass (Gaia DR4 ap_class/DSC probabilities x Roman bulge 1054)

Frozen: 2026-12-13 (kurn), BEFORE any ap_class tier count for program 1054
in this search. Only schema headers and sibling HANDOFF aggregates were
seen before this freeze; no DSC tier count, no high-probability list.
Amendments appended dated, with what had been seen; no frozen gate is
loosened after seeing survivors.

## Machine / access (frozen)
1 computing worker; launch only while 1-min load <40, never at >=48;
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in os.environ
before numpy in every script; <=~20 GB/process. TAP sequential, 1 request
at a time, generic UA sky-bulgeapclass/1.0, no personal details in any
request. No git/PRs/submissions/external reports. Own folders only:
code/muse_bulgeapclass/, work/muse_bulgeapclass/, skydex/muse_bulgeapclass/.

## Novelty / dedup gate (done first, on disk, 2026-12-13)
- muse_bulgegaia4xp (COMPLETE): Gaia DR4 XP spectra/GSP-Phot classes for
  the same 1054 bright Roman sample. It fetched gaiadr4.ap_class ONLY as
  a <=0.5 galaxy/quasar veto inside its frozen XP claimed subset; it took
  NO DSC tier counts and its product is XP classes, not DSC probabilities.
  DISTINCT here: DSC tier census + high-probability QSO/galaxy Roman
  matches as the headline product. Its caches are REUSED read-only below
  (provenance stated); its classifier is not reused as a gate except as a
  prior-selection dedupe flag.
- muse_gaiadr4qsolmc: ap_class/DSC + qso_candidates x LMC cone only
  (DQ90 headline 0 unknowns). Geographically disjoint from 1054; its
  qso_candidates/galaxy_candidates tables are NOT used here (product here
  is ap_class alone, so the two are not conflated).
- muse_gaiadr4bulgenew (DR4-only vs DR3 x 1054), gaiadr4bulgepm (PM/RUWE
  screen x 1054), gaiadr4bulgenss (NSS x 1054), gaiadr4exobulge (exoplanet
  hosts): no ap_class DSC tier product. Overlaps with their candidate
  lists are dedupe flags (below), never re-claimed.
- Skydex index check on finalists via code/skydex/match.py (recorded).
Verdict: bulge 1054 ap_class/DSC tier census NOT covered. Proceed.

## Question
For Gaia DR4 sources matched (proper-motion propagated) to the frozen
bright Roman 1054 sample, what do the gaiadr4.ap_class DSC combmod
probabilities (star/galaxy/quasar) say, per Roman subfield and per
crowding stratum, against shifted-position controls? Headline =
high-probability quasar/galaxy DSC matches with a real Roman counterpart,
outside prior selections, pixel-verified, with fresh SIMBAD checks.
No AGN identification is claimed beyond "DR4 ap_class high DSC
probability + the frozen gates below": a DSC probability in the crowded,
extincted bulge is a catalogue classification, not a confirmed AGN.

## Roman parent sample (frozen; read-only sibling cache, provenance)
- work/muse_bulgegaia4xp/roman_bright_1054.parquet (read-only): Roman
  rows ref_F213 in [15,19], nn_d>=2 arcsec, 743,979 rows, from the
  bulge2 tile masters via muse_gaiadr4bulgepm (columns ra,dec,tile,
  ref_F213/F184/F062/F146/F087, nn_d, crowd05). Tile master has no
  sharpness/extendedness/SNR columns (limitation stated, as in xp rules).
- Subfields (frozen): the 6 program-1054 pointings from
  code/bulge/common.py FIELD_RA=[266.61,267.55,267.79,268.03,268.27,268.50],
  FIELD_DEC=[-29.20,-30.13,-29.77,-29.42,-29.07,-28.72]; each Roman row
  assigned to the nearest centre (cos(dec)-scaled). Per-subfield tables:
  sample rows, matched rows, ap_class-present rows, tier counts/rates.
- Density strata (frozen): nn_d in [2,3), [3,5), [5,inf) arcsec. All
  crowding controls are reported per stratum, never only globally.

## Gaia DR4 (frozen; read-only sibling caches + own canary)
- gaia_source rows: work/muse_bulgegaia4xp/gaia_union.csv (read-only;
  union of the muse_gaiadr4bulgenew DR4 cone-tile survey, deduplicated
  by source_id there; matched_real_1054.parquet carries the real match).
- ap_class rows: work/muse_bulgegaia4xp/apclass_matched.csv (read-only;
  497,172 rows fetched by muse_bulgegaia4xp by source_id IN-lists for its
  real+shifted matched union; columns source_id,
  classprob_dsc_combmod_star/galaxy/quasar). Reuse is read-only and
  disclosed; coverage (which matched ids have an ap_class row) is
  reported, and absence is never read as a probability.
- Own TAP canary BEFORE any join (00_canary.py, sequential): (a) ap_class
  by-id query for source_id 3836258810193119360 returns exactly 1 row;
  (b) bulge cone (266.9,-29.3,r=0.1deg) gaia_source TOP 20 returns 20.
  If either fails, stop and record; no empty result trusted.
- Matching (real): REUSED read-only from
  work/muse_bulgegaia4xp/matched_real_1054.parquet (PM propagated
  ref_epoch 2017.5 -> Roman epoch 2026.76, nearest, hit iff sep<2 arcsec;
  gaia_sep and gaia_source_id stored per Roman row). Headline tiers use
  the stricter sep<1.0 arcsec subset (frozen here); 1-2 arcsec is a
  reported sensitivity ring, never headline. Matching is NOT redone for
  real; provenance + the xp median sep (0.012 arcsec) are stated.
- Controls: Roman positions shifted +60 arcsec RA and -60 arcsec Dec,
  re-matched to the same gaia_union with the same propagation/nearest
  method (method copied from muse_bulgegaia4xp 03_match.py, credited in
  code), hit iff sep<2 arcsec, headline-rate comparisons at sep<1.0 too.
  Shifted rows join the same read-only ap_class cache (sibling fetched
  the union of real+shifted ids). Real-vs-shifted counts are reported
  per density stratum AND per subfield.

## DSC tiers (frozen; applied to ap_class-present matched sources)
Let ps, pg, pq = classprob_dsc_combmod_star/galaxy/quasar.
- HIGH-QSO: pq>=0.90 AND pg<=0.10
- HIGH-GALAXY: pg>=0.90 AND pq<=0.10
- MID-QSO: 0.50<=pq<0.90 (and pg<0.90)
- MID-GALAXY: 0.50<=pg<0.90 (and pq<0.90)
- HIGH-STAR (context/denominator tier): ps>=0.90
- AMBIG-DOUBLE: pq>=0.90 AND pg>=0.90 (expected ~empty; always reported,
  never headline)
- Sensitivity only (never headline): pq>=0.99 / pg>=0.99 counts.
Tiers are computed per unique matched gaia_source_id (first Roman row per
id for characterization; row-level counts also reported). No tier
threshold is tuned on the counts.

## Headline eligibility (frozen catalogue gates, before pixel/SIMBAD)
A unique matched source is a HEADLINE CANDIDATE iff ALL hold:
  H1 tier HIGH-QSO or HIGH-GALAXY (above)
  H2 propagated sep <1.0 arcsec (real match)
  H3 ap_class row present (by construction of tiers)
  H4 outside prior selections (dedupe below: no hit within 2 arcsec in
     any checked prior list that has ra/dec)
  H5 Roman nn_d>=2 (by sample construction)
Prior-selection dedupe lists (read-only, ra/dec required; a list without
usable ra/dec is recorded NOT_CHECKED-STRUCTURE, never silently passed):
  (i) muse_bulgegaia4xp classified_unique.parquet claimed_unusual subset;
  (ii) muse_bulgegaia4xp classified_unique_dedupe.parquet overlap_any_prior;
  (iii) work/bulge2/known_variables.csv;
  (iv) muse_gaiadr4bulgepm tables/candidates_tier1_simbad.csv and
       tier1_for_skydex.csv (whichever exist with ra/dec);
  (v) muse_gaiadr4bulgenew final candidate tables if present with ra/dec.
Dedupe radius 2 arcsec (position), per list hit flags recorded per row.

## Pixel vetting (frozen; capped finalists)
Cap: at most 30 = up to 15 HIGH-QSO + up to 15 HIGH-GALAXY, ranked within
tier by tier probability descending, then gaia_sep ascending, then
source_id ascending. Ranking frozen here, before any candidate is known.
Method (adapted from muse_bulgegaia4xp 08_pixel.py, credited in code):
find an F213 catalogue exposure in work/bulge/cat/f213/*.npz with a row
within 0.3 arcsec of the Roman position (100<x,y<4000 px), fetch that
L2 _cal.asdf from the public bucket (deleted after use), measure aperture
growth f(0.4as)/f(0.2as), centroid offset within 0.3 as, growth of the
brightest other catalogue star 200-2000 px away (same exposure), bright
neighbours within 1.2 arcsec (>cand/6.3 flux) and a wedge test toward the
brightest such neighbour.
Pixel PASS (frozen): centroid offset<=0.30 arcsec AND growth>=0.60*gstar
AND (HIGH-QSO only: growth<=1.30*gstar; HIGH-GALAXY: no upper growth bound
— extended morphology is consistent with a galaxy DSC class, and the
growth ratio is reported as its morphology diagnostic) AND no bright
neighbour (nb==0) AND wedge test not triggered. FAIL otherwise when
measured; PIXEL_NOT_CHECKED when no catalogue exposure or the L2 fetch
fails (recorded per row, never passed silently).
Latent test: candidates rest on the multi-exposure tile master (many
exposures/dates), not a single date, so the single-visit latent test is
inapplicable as gated; the pixel stamp exposure is one of many and the
catalogue position is a tile-master median — stated in the entry. If any
finalist were single-exposure (it cannot be: tile master), it would be
flagged, not passed.

## Fresh known-object checks (per pixel finalist, after pixel PASS<=cap)
(a) SIMBAD TAP cone 30 arcsec, Harvard mirror
    (https://simbad.harvard.edu/simbad/sim-tap/sync), generic UA
    sky-bulgeapclass/1.0, sequential (1 at a time), cached under
    work/muse_bulgeapclass/cones/ with query log. CANARY in the same run
    before finalists: cone on a known SIMBAD quasar position
    (3C 273: ra=187.7749, dec=2.3052, r=30arcsec) must return >=1 row;
    if the canary or a cone fails, that check is NOT CHECKED (reason
    recorded), never treated as "no match". A SIMBAD hit within 10 arcsec
    disqualifies UNKNOWN (verdict KNOWN-SIMBAD); hits 10-30 arcsec are
    reported with distance, not disqualifying (crowded bulge).
(b) Skydex index code/skydex/match.py cone 2 arcsec per finalist
    (recorded verbatim). A hit disqualifies UNKNOWN (KNOWN-SKYDEX).
(c) Prior-selection dedupe (H4) already applied at catalogue stage.
NED is NOT checked (stated limitation; SIMBAD+Skydex+dedupe are the
fresh checks for this product, matching the topic's "SIMBAD fresh").

## Verdicts (frozen; no AGN claim beyond DR4 class+gates)
UNKNOWN-OBJECTS headline row iff: HIGH-QSO or HIGH-GALAXY + sep<1.0 +
outside prior selections (H1-H5) + pixel PASS + fresh SIMBAD done with
no hit <=10 arcsec + Skydex done with no hit <=2 arcsec. Wording for such
rows: "DR4 ap_class high-probability quasar/galaxy DSC match with a
pixel-verified Roman counterpart, outside prior selections, no fresh
SIMBAD/Skydex counterpart within the stated radii" — never "new AGN",
never "confirmed quasar/galaxy".
Otherwise: MID-TIER / RING-1-2AS / PRIOR-SELECTION / PIXEL-FAIL /
PIXEL-UNCLEAR / KNOWN-SIMBAD / KNOWN-SKYDEX / NOT-CHECKED-<reason> /
NOT-PIXEL-VETTED-CAP, with counts for every excluded category.
If the headline table is empty, the entry is a search/limits entry
reporting tier counts real-vs-shifted per stratum with sensitivities.

## Deliverables (frozen)
- Headline UNKNOWN-OBJECTS table (rid=index, source_id, RA/Dec, subfield,
  density stratum, tier + ps/pg/pq, sep, G, BP-RP, ref_F213, nn_d,
  pixel measurements, SIMBAD nearest + distance, Skydex outcome, dedupe
  flags) + full tier table per subfield x stratum (real vs 2 shifts).
- Figures (PNG <=150KB each, every one viewed by the agent):
  (1) tier counts real vs shifted (mean) per density stratum;
  (2) per-subfield HIGH tier counts/rates with sample denominators;
  (3) pixel contact sheet of finalist L2 stamps (labelled by source_id),
      or an explicit "no finalist reached pixel stage" statement.
- Draft entry skydex/muse_bulgeapclass/<id>/ with claim: and reproduce:
  naming ALL staged files; images.figure if viewer=figure. House credit
  EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
  out by Muse Ember 1.1 (AI agent) on the public products".
- Staging limits <=95 files, <4MB total, <=500KB/file, <=150KB/image;
  stage script fails on limits; leftover-path test written pre-sed as
  `if grep ...; then exit 1; fi` and PROVEN by a planted bad file in a
  scratch dry run (rc=1) vs clean rc=0; offline validator
  scripts/check_finding.py --offline exit 0 logged. No git/PRs by agent.
- HANDOFF.md kept current in work/muse_bulgeapclass/.

## Not checked / limitations (to state in entry)
DSC combmod probabilities are Gaia catalogue classifications trained
largely outside this crowded/extincted field; in the bulge they will
misclassify stars and blends — shifted controls measure the chance-match
floor, they do not validate any single DSC class. qso_candidates /
galaxy_candidates DR4 tables not used (ap_class product only). NED not
checked. Sharpness/extendedness per Roman source unavailable in the tile
master (nn_d proxy only). Pixel cap 30 (rest catalogue-level). Real
matching reused read-only from muse_bulgegaia4xp (its <2as match; headline
uses the <1as subset of its stored separations). ap_class coverage is
whatever the sibling fetch returned (reported per tier denominator).
Roman colours F062-F213 are extincted bulge colours, not used as a gate.

## Amendments
(none at freeze)
