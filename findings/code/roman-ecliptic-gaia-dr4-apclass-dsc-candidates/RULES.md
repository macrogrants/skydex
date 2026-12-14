# muse_gaiadr4eclipticapclass RULES — FROZEN 2026-12-14 (kurn clock) BEFORE any ecliptic ap_class/DSC tier count by this agent
# Amendments appended dated, with what had been seen; no frozen gate loosened after seeing survivors.

Task: Gaia DR4 ap_class DSC combmod probabilities (star/galaxy/quasar) in own
cones covering ONLY Roman ecliptic programs 1020 (19 fields s1020_p00..p18)
and 1083 (Orion mosaic + 303-deg stare), x Roman ecliptic quality samples.
Method parents: muse_bulgeapclass (published; ap_class tiers HIGH/MID,
sep<1 headline, shifted controls, pixel cap 15/tier, fresh SIMBAD, Skydex)
adapted to ecliptic caches, and muse_m13apclass (cone census + shifted/
planted discipline). Headline = HIGH-tier ap_class matches with a
pixel-verified Roman counterpart, outside prior selections, fresh-checked.
No AGN/quasar/galaxy claim beyond "DR4 ap_class high DSC probability +
frozen gates": a DSC probability is a catalogue classification, not a
confirmed extragalactic object.

## Machine / access (frozen)
Kurn ONLY, no Mac compute (scripts authored as text in the synced tree,
copied to kurn, every execution on kurn; only viewing of copied figures
on the Mac). Own folders ONLY: code/muse_gaiadr4eclipticapclass/,
work/muse_gaiadr4eclipticapclass/, skydex/muse_gaiadr4eclipticapclass/.
1 computing worker; gate before every compute step: start only while
1-min load <40, wait while >=40, never start at >=48 (run_all.sh launcher
re-reads /proc/loadavg before each step, no busy loop).
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in os.environ
before numpy in every script; <=~20 GB/process. TAP sequential (1 in
flight), generic UA sky-gaiadr4eclipticapclass/1.0, no personal details
in any request. No git/PRs/submissions/external reports.
ESA outage rule (AIP precedent, muse_gaiadr4eclipticxp A2): try ESA sync
TAP once per run; if unavailable/fails, switch once to the AIP official
partner async TAP (gaia.aip.de/tap/async), disclose endpoint in entry.
Canary must PASS on the chosen endpoint before any count is trusted.
If both endpoints fail after bounded retries, the search is NOT CHECKED:
stop, build the frozen-waiter NOT-CHECKED draft, rerun unchanged when
TAP recovers. No waiter loop beyond bounded retries.

## Dedup on disk first (done 2026-12-14 before this freeze)
- Own folders code/work/skydex muse_gaiadr4eclipticapclass: ABSENT on kurn
  at audit (also wave-36 siblings gaiadr4kepapclass/41061apclass/
  41007apclass/41043apclass/4lmcapclass absent at audit).
- muse_bulgeapclass (COMPLETE/published PR per progress-muse): ap_class
  DSC tiers x bulge 1054 only. Distinct footprint/program.
- muse_m13apclass (COMPLETE/published): ap_class + qso/galaxy_candidates
  x M13 cone 1055 only. Distinct footprint.
- muse_gaiadr4eclipticxp (COMPLETE, held local): AP-XP/GSP-Phot STELLAR
  classification of bright F158 point sources; ap_class fetched ONLY as
  a DSC guard/veto for its matched union (51,220 rows) and NO ap_class
  tier census was taken. This product = the ap_class DSC tier census
  itself + HIGH-tier Roman matches. Its Roman bright sample, real match
  and ap_class cache are REUSED read-only below (provenance stated);
  its pixel-pass/claimed lists are dedupe exclusions, never re-claimed.
- muse_gaiadr4eclipticqso (concurrent wave 35): headline gate is
  qso_candidates DQ90 + AP-agree guards (qso_candidates table PRIMARY,
  esp. DQ90-NOZ rows; PM-XGAL/FG/ruwe gates). DISTINCT: this product
  uses ap_class combmod tiers ALONE (no qso_candidates requirement, no
  PM-XGAL gate, no redshift). Overlap guard frozen below (H4iii).
- muse_gaiadr4eclipticspec (concurrent wave 34): galaxy/qso_candidates
  redshifts (prob>=0.5 + finite redshift). DISTINCT table/product and
  gates. Overlap guard frozen below (H4iii).
- muse_gaiadr4ecliptic (COMPLETE): DR4-only/vari/high-PM observables;
  its Roman quality samples, footprint_audit.csv, roman_sample_meta.csv
  and dr4 cone tiles are the substrate reused (via eclipticxp caches).
  Its headline list is a dedupe exclusion.
- Skydex index: match.py per finalist (recorded); program 1020/1083
  listings at eclipticxp audit show movers/KBO/PM/var/XP remainders,
  no ap_class tier entry.
Verdict: ecliptic ap_class/DSC-tier census NOT covered. Proceed.

## Roman parent sample (frozen; read-only sibling cache, provenance)
- work/muse_gaiadr4eclipticxp/roman_bright_ecliptic.parquet (read-only):
  120,099 rows (1020: 69,812 in 19 fields; 1083: 50,287 = Orion 40,371 +
  303 9,916), from muse_gaiadr4ecliptic quality samples with cuts
  15<=mF158<=22, S/N_F158>=20, ext_F158<0.2, nn_d>=2 (their RULES).
  Columns used: rid, field, prog, ra, dec and the mF158/nn_d + Gaia
  match columns actually present (inventoried in 01 log verbatim).
- Subfields (frozen): the `field` column values (19 x s1020_pNN,
  1083_orion, 1083_303). Reporting groups: s1020 pooled, Orion, 303,
  plus per-subfield tables for all 21.
- Density strata (frozen): nn_d in [2,3), [3,5), [5,inf) arcsec
  (bulgeapclass). All controls reported per stratum AND per group.

## Gaia DR4 (frozen; read-only sibling caches + own canary/cone check)
- Real match REUSED read-only: work/muse_gaiadr4eclipticxp/
  matched_real_ecliptic.parquet (PM propagated per-field epoch to Roman
  epoch, nearest, hit iff sep<2 arcsec; median sep 0.0043as per xp
  HANDOFF). Headline tiers use the stricter sep<1.0 arcsec subset;
  1-2 arcsec is a reported sensitivity ring, never headline. Match
  provenance stated; sep/median recomputed in 01 from stored columns.
- ap_class rows REUSED read-only: work/muse_gaiadr4eclipticxp/
  apclass_matched.csv (51,220 rows fetched by eclipticxp by source_id
  IN-lists for its real+shifted matched union; columns source_id,
  classprob_dsc_combmod_star/galaxy/quasar). Coverage (which matched
  ids have an ap_class row) reported; absence never read as a prob.
- Own TAP canary BEFORE any tier count (00_canary.py, sequential, ESA
  first / AIP fallback per outage rule): (C1) ap_class by-id for
  source_id 3836258810193119360 returns exactly 1 row; (C2) own ecliptic
  cone 0.1deg at s1020_p00 centre (229.4546,-3.6486) gaia_source TOP 20
  returns 20; (C3) OWN cone verification: ap_class JOIN gaia_source in
  a 0.5deg-radius own cone at s1020_p06 centre (304.6185,-29.8856)
  returns >=10 rows and, for ids also in the xp ap_class cache,
  combmod probs agree to <1e-6 (max abs diff). If the canary FAILS on
  the chosen endpoint, stop: NOT CHECKED draft path (above).
- Own cones scope: every TAP cone queried by this agent lies in the
  1020/1083 footprints above (C2/C3); canary by-id C1 is a path control
  only, never a science row. No cone outside 1020/1083 is queried.
- Controls: Roman positions shifted +60 arcsec RA (/cosdec) and -60
  arcsec Dec, RE-MATCHED by this agent (02_controls.py) to the same
  per-field dr4 cone tiles (work/muse_gaiadr4ecliptic/gaia/dr4_<field>.
  csv via the xp filemap) with the same propagation/nearest method
  (method copied from muse_gaiadr4eclipticxp 03_match.py, credited in
  code), hit iff sep<2 arcsec, headline comparisons at sep<1.0 too.
  Shifted rows join the same read-only ap_class cache (xp fetched the
  union of real+shifted ids). Fallback if per-field tiles are unreadable
  for a field: use xp's stored shifted match ids for that field and
  log it (dated amendment before counts are trusted for that field).

## DSC tiers (frozen; bulgeapclass definitions, applied to ap_class-present matched sources)
Let ps, pg, pq = classprob_dsc_combmod_star/galaxy/quasar.
- HIGH-QSO: pq>=0.90 AND pg<=0.10
- HIGH-GALAXY: pg>=0.90 AND pq<=0.10
- MID-QSO: 0.50<=pq<0.90 (and pg<0.90)
- MID-GALAXY: 0.50<=pg<0.90 (and pq<0.90)
- HIGH-STAR (context/denominator): ps>=0.90
- AMBIG-DOUBLE: pq>=0.90 AND pg>=0.90 (always reported, never headline)
- Sensitivity only (never headline): pq>=0.99 / pg>=0.99 counts.
Tiers computed per unique matched gaia_source_id (first Roman row per id
for characterisation; row-level counts also reported). Real-vs-shifted
counts per density stratum AND per subfield/group. No threshold tuned.

## Headline eligibility (frozen catalogue gates, before pixel/SIMBAD)
HEADLINE CANDIDATE iff ALL hold:
  H1 tier HIGH-QSO or HIGH-GALAXY
  H2 propagated sep <1.0 arcsec (real match)
  H3 ap_class row present (by construction of tiers)
  H4 outside prior/concurrent selections (dedupe below; radius 2 arcsec
     by position where ra/dec exist, else exact source_id match):
     (i) muse_gaiadr4eclipticxp pixel-pass ids + classified claimed
         subset overlap_any_prior flags (classified_unique_dedupe.parquet);
     (ii) muse_gaiadr4ecliptic headline_shortlist.csv positions/ids;
     (iii) muse_gaiadr4eclipticqso / muse_gaiadr4eclipticspec headline/
         novelty output tables IF present on disk at runtime (searched
         at dedupe runtime, inventory + timestamp logged per list; a
         list absent at runtime is recorded NOT_PRESENT_AT_RUNTIME,
         coordinator rechecks against final sibling tables before PR);
     (iv) Skydex index handled at finalist stage (below).
  H5 Roman nn_d>=2 (by sample construction)
Planted test (frozen, before counts trusted): 20 synthetic Gaia rows at
propagated-back positions of 20 named Roman sample rows (known PM
10,-5 mas/yr, ref_epoch 2017.5) through the same matcher used for the
controls must recover 20/20 at <1.0 arcsec (logged in planted_test.csv);
the +60as shifted recovery of the same plants is reported too.

## Pixel vetting (frozen; capped finalists)
Cap: at most 30 = up to 15 HIGH-QSO + up to 15 HIGH-GALAXY, ranked within
tier by tier probability descending, then gaia_sep ascending, then
source_id ascending (bulgeapclass ranking, frozen before candidates known).
Method adapted from muse_gaiadr4eclipticxp 08_pixel.py/pixlib.py (credited
in code): best-S/N det row for the Roman rid, fetch that L2 _cal.asdf
cutout by range-read (deleted/not retained beyond stamp PNG in work),
measure growth f(0.4as)/f(0.2as), centroid offset, growth of the
brightest other catalogue star 200-2000 px away (same exposure/detector),
bright neighbours within 1.2 arcsec (>cand/6.3 flux) and wedge test
toward the brightest such neighbour, plus the xp latent screen
(predecessor exposures on same detector/pixel, 1.2e-4 / x0.19 law).
Pixel PASS (frozen): centroid offset<=0.30 arcsec AND growth>=0.60*gstar
AND (HIGH-QSO only: growth<=1.30*gstar; HIGH-GALAXY: no upper bound —
extended morphology consistent with a galaxy DSC class, growth reported
as diagnostic) AND no bright neighbour (nb==0) AND wedge not triggered
AND latent screen executed and NOT LATENT-SUSPECT (estimated latent
<0.20 of candidate flux). FAIL otherwise when measured;
PIXEL_NOT_CHECKED when no det row / L2 fetch fails / latent screen
cannot execute (recorded per row, never passed silently).

## Fresh known-object checks (per pixel finalist, after pixel PASS)
(a) SIMBAD TAP cone 30 arcsec, Harvard mirror
    (https://simbad.harvard.edu/simbad/sim-tap/sync), generic UA
    sky-gaiadr4eclipticapclass/1.0, sequential, cached under
    work/muse_gaiadr4eclipticapclass/cones/ with query log. CANARY in
    the same run first: 3C 273 cone (187.7749,+2.3052, r=30as) must
    return >=1 row; if canary/cone fails, SIMBAD = NOT CHECKED (reason
    recorded), never "no match". Hit <=10 arcsec disqualifies UNKNOWN
    (KNOWN-SIMBAD); hits 10-30as reported with distance.
(b) Skydex index code/skydex/match.py cone 2 arcsec per finalist
    (recorded verbatim, index as found, no rebuild). Hit disqualifies
    UNKNOWN (KNOWN-SKYDEX).
(c) Prior-selection dedupe (H4) already applied at catalogue stage.
NED is NOT checked (stated limitation).

## Verdicts (frozen; no AGN claim beyond DR4 class+gates)
UNKNOWN-OBJECTS iff: HIGH-QSO/HIGH-GALAXY + sep<1.0 + outside prior
selections (H1-H5) + pixel PASS + fresh SIMBAD done, no hit <=10as +
Skydex done, no hit <=2as. Wording: "DR4 ap_class high-probability
quasar/galaxy DSC match with a pixel-verified Roman counterpart,
outside prior selections, no fresh SIMBAD/Skydex counterpart within
the stated radii" — never "new AGN", never "confirmed quasar/galaxy".
Otherwise: MID-TIER / RING-1-2AS / PRIOR-SELECTION / PIXEL-FAIL /
PIXEL-UNCLEAR / KNOWN-SIMBAD / KNOWN-SKYDEX / NOT-CHECKED-<reason> /
NOT-PIXEL-VETTED-CAP, counts for every excluded category. Empty
headline => search/limits entry with tier counts real-vs-shifted.

## Deliverables (frozen)
- UNKNOWN-OBJECTS table (source_id, RA/Dec, field/group, stratum, tier +
  ps/pg/pq, sep, G, BP-RP, mF158, nn_d, pixel measurements, SIMBAD
  nearest+distance, Skydex outcome, dedupe flags, endpoint used) +
  full tier tables per subfield x stratum (real vs 2 shifts) in tables.txt.
- Figures (PNG <=150KB each, every one VIEWED by the agent):
  (1) tier counts real vs shifted (mean) per density stratum;
  (2) per-group/subfield HIGH counts/rates with denominators;
  (3) pixel contact sheet of finalist L2 stamps labelled by source_id,
      or explicit "no finalist reached pixel stage".
- Draft skydex/muse_gaiadr4eclipticapclass/roman-ecliptic-gaia-dr4-apclass-dsc-candidates/
  with claim:/reproduce: naming ALL staged files; images.figure if
  viewer=figure. House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
  out by Muse Ember 1.1 (AI agent) on the public products".
- Staging limits <=95 files, <4MB total, <=500KB/file, <=150KB/image;
  stage script fails on limits; leftover-path test written as
  `if grep ...; then exit 1; fi` and PROVEN by a planted bad file in a
  scratch dry run (rc=1) vs clean rc=0; offline validator
  scripts/check_finding.py --offline exit 0 logged. No git/PRs by agent.
- HANDOFF.md kept current in work/muse_gaiadr4eclipticapclass/.

## Not checked / limitations (to state in entry)
DSC combmod probabilities are Gaia catalogue classifications; in crowded/
nebular ecliptic fields (Orion) they misclassify stars/blends — shifted
controls measure the chance-match floor, they do not validate any single
DSC class. qso_candidates/galaxy_candidates/gum tables not used here
(ap_class product only; siblings own those). NED not checked. Real
matching and ap_class fetch reused read-only from eclipticxp (provenance;
own canary + own-cone verification C3 check the cache). Pixel cap 30
(rest catalogue-level). 303 inherits the sibling 12-of-120-exposure
subset sensitivity. Saturation guard mF158<15 excluded by parent sample.

## Amendments
A1 (2026-12-14, pixel control-star selection mechanics only; seen before this
amendment: first 04_pixel run measured 14/16 finalists; in 11 the candidate
growth/centroid were finite and latent-screen passed, but growth_star was NaN
because the loop broke on the first in-annulus star regardless of a finite
growth. Diagnosis on kurn for the first such row (694023627922007936,
s1020_p04): brightest in-annulus star flux 3.49e7 vs candidate 1.54e5 —
saturated, measured growth non-finite. Fix: continue down the same flux
order within the same 200-2000 px annulus (same top-80 cap) until a control
star with finite growth AND finite centroid offset is measured; record
ctrl_tried. PASS thresholds (0.60/1.30 x gstar, centroid<=0.30, nb, wedge,
latent) unchanged; no candidate growth, rank, or tier changed. 04/05/06/07
rerun from scratch (prior pixel_verdicts/stamps discarded); first-run
verdicts are not trusted or reported except as this amendment's evidence.
