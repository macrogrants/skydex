# muse_gaiadr41061spec — Gaia DR4 spectroscopic search in the 1061 cone: RULES
# Written/frozen 2026-12-14 14:03 UTC (kurn clock), BEFORE any TAP query by this
# search, any spec-table count, or any Roman matching for this search.

## Topic and scope
Gaia DR4 spectroscopic-classification tables (galaxy_candidates,
qso_candidates, gum_galaxy, gum_qso, grav_lens_redshift supporting,
ap_class supporting) inside the Roman program 1061 cone, cross-checked
against the existing Roman 1061 master catalogue. Catalogue facts only:
no new redshift is measured by this search. DR4 classes/redshifts are
quoted with table/column provenance.

## Prior exposure / dedup on disk (done first, before freezing)
Read before freezing: AGENTS_COMMON.md; PLAN_BACKGROUND.md (kurn);
progress-muse.md tail (kurn, incl. Wave 31 launch of gaiadr41061xp and
Wave 33 bf/nonlin remainders); muse_gaia4spec RULES.md, HANDOFF.md and
entry (kurn).
- muse_gaia4spec scope VERIFIED: deep fields only — PFAC 1084 box
  RA 262-266 / Dec +72.5..+73.7, COSMOS 1049 box RA 149-153 / Dec +1.5..+3.0,
  EDFS 1062 box RA 57.5-60.5 / Dec -49.8..-48.2. Lists: A = 32 linesynth
  joint-catalogue objects (1084), B = 10 redcompact 1084 pixel passers,
  B2 = 8 known COSMOS 1049 galaxies (control), C = DR4 spec entries in
  those three boxes with PFAC Roman counterparts. Program 1061 is NOT in
  gaia4spec scope. Its method (frozen radii/verdict wording/canary
  controls) is reused here as the sibling method, adapted and dated below.
- No 1061 spec product exists: no code/muse_gaiadr41061spec,
  work/muse_gaiadr41061spec, skydex/muse_gaiadr41061spec and no other
  *1061* folder is a DR4 spec-table search on kurn (checked 2026-12-14):
  muse_gaiadr41061xp is AP-XP/GSP-Phot stellar classification of bright
  Roman point sources (different tables: ap_xp/ap_class teff/logg;
  different sample: ext==0 point sources 15<=m158<=22); the other
  muse_1061* folders are native Roman variability/orphan/NSS/flare/
  widebin/colvar/alert/brightflux/cosmic/hotpixels/psfspatial/
  persistence/pm/skycell-style searches, none galaxy_candidates/
  qso_candidates-based. Skydex index (work/skydex_index/findings.csv):
  1061 entries found are Abell 3128 dropouts, cluster/ICL/arc/jellyfish
  limits and individual WD/UCD/LSB objects — no DR4 spec cross-match entry.
Verdict: NOT a duplicate. Proceed. (Had a duplicate existed: stop-and-report.)

## Cone (frozen)
Centre (52.67917, -52.53056) = 1061 target from _wcs.asdf target_ra/dec
(as adopted by muse_gaiadr41061xp RULES, read-only). Radius 1.3 deg
(same cone as gaiadr41061xp; encloses the Roman master extent
52.09-53.33 / -53.11..-52.09). All spec rows clipped to angular
separation <=1.3 deg from centre (haversine). Retrieval tiles:
0.42-deg-radius cones on a 0.6-deg tangent-plane grid (dx,dy in
-1.2..1.2 step 0.6, tile centre within 1.3 deg of cone centre), union
deduplicated by source_id. gum tables also queried as one cone of
radius 1.3 deg first; if that fails, per-tile gum cones are the
pre-stated fallback (retrieval only).

## Access / TAP canaries FIRST (frozen)
1 worker; start a compute step only while kurn 1-min load <40, NEVER at
>=48 (rechecked in run_all.sh before every step); nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR=1 in os.environ before numpy in every script
and in the shell. Sequential read-only TAP only (1 request in flight
per host, >=0.6 s spacing), generic UA sky-gaiadr41061spec/1.0, no
personal details in any request. No git/PRs/submissions anywhere.
Own folders ONLY: code/muse_gaiadr41061spec/, work/muse_gaiadr41061spec/,
skydex/muse_gaiadr41061spec/.
Canary order (01_inventory_canary.py), before any tile/match step:
 (a) TAP_SCHEMA inventory for schema gaiadr4 (tables+columns of the
     candidate tables below);
 (b) must-return controls, all required for PASS:
     C1 gaia_source cone 0.1 deg on 3C 273 (187.277,+2.052) >=1 row;
     C2 qso_candidates JOIN gaia_source cone 0.1 deg on 3C 273 >=1 row;
     C3 galaxy_candidates JOIN gaia_source cone 1.0 deg on M31 >=1 row;
     C4 2-arcsec round-trip on first C1 row returns that source_id;
     C5 gaia_source TOP 20 cone 0.1 deg on 1061 centre returns 20 rows.
Endpoint rule (frozen, from the muse_gaiadr4eclipticxp A2 precedent,
read-only): ESA sync TAP first; only if the ESA response is non-CSV /
unavailable (HTTP !=200, empty, body starting with '<', or HTML
content-type) switch ONCE per run to the AIP partner async TAP
(https://gaia.aip.de/tap/async, PHASE=RUN poll to COMPLETED, results
CSV); switch logged in every log. A CSV is accepted only on HTTP 200
with a non-empty body not starting with '<' and non-HTML content-type
(no substring tests on column names). Identical canary queries gate
either endpoint. If canary fails, a spaced waiter retries the whole
canary up to 3 rounds (45 s, 90 s spacing between rounds); if it still
fails, canary_verdict.txt = NOT_CHECKED, every later step produces the
NOT-CHECKED path below (empty count tables labelled NOT CHECKED, draft
built with an explicit not-executed claim), and NO row is fabricated
and no empty answer is trusted. Tables absent from TAP_SCHEMA, or
whose control/first cone fails after retries, are NOT CHECKED per
table; tiles failing after retries are listed in failed_tiles.txt and
that tile area is NOT CHECKED (denominators use the retrieved union).

## DR4 tables (frozen)
Primary: gaiadr4.galaxy_candidates (redshift_ugc + lower/upper,
classprob_dsc_combmod_galaxy/quasar), gaiadr4.qso_candidates
(redshift_qsoc + lower/upper + redshift_qsoc_prob if present,
classprob_dsc_combmod_quasar/galaxy), joined to gaiadr4.gaia_source
for source_id/ra/dec/ref_epoch/pmra/pmdec/phot_g_mean_mag.
Supporting (never headline alone): gaiadr4.gum_galaxy / gum_qso
(direct ra/dec/redshift), gaiadr4.grav_lens_redshift (joined),
gaiadr4.ap_class (by source_id IN-lists, chunks of 1000, split-on-
failure to halves >=200; stellar veto below). vari_agn is out of scope.

## Class / redshift assignment (frozen, from gaia4spec)
No propagation for spec entries except: if the matched gaia_source row
has |pmra| or |pmdec| >10 mas/yr, propagate by (2026.82 - ref_epoch)*pm
before Roman separation, flag recorded (extragalactic PM~0/parallax~0
is the stated assumption otherwise).
- QSO: in qso_candidates with classprob_quasar >= classprob_galaxy.
- GALAXY: in galaxy_candidates with classprob_galaxy >= classprob_quasar.
- BOTH/AMBIG: in both primary tables with assigned-class probs within
  0.1 of each other; class = the higher-probability one, ambiguity stated.
- GUM-GALAXY / GUM-QSO: only in the matching gum table (supporting).
- GRAVLENS-ONLY: only in grav_lens_redshift (supporting, never headline).
- STELLAR-VETO: ap_class classprob_dsc_combmod_star >0.9 (where fetched).
Redshift: redshift_ugc for GALAXY, redshift_qsoc for QSO; for BOTH,
qsoc first if its prob column is finite, else ugc. z tolerance is not
used (no Roman tentative z exists for this cone catalogue exercise).

## Roman 1061 cross-check (frozen)
Source (read-only): work/muse_compactgal/master/1061_0.parquet,
columns ra,dec,f2_f158,e2_f158,ext_f158,fwhm_f158,f2_f062,e2_f062,
f2_f213,e2_f213. Roman sample: finite m158 (=31.4-2.5log10 f2_f158)
AND snr158=f2/e2 >=5 (no magnitude/extent cut — cluster galaxies are
extended and bright; ext_f158/fwhm_f158 recorded as diagnostics), then
greedy 1.0-arcsec dedupe keeping the highest snr158 row (duplicate
cell detections; grid-bucket implementation, mechanics only), then
nearest-neighbour match spec->Roman on the sphere. Roman counterpart
iff sep <=1.0 arcsec (2.0-arcsec ring reported separately). Colours
c062_158, c158_213 recorded where finite. Roman epoch 2026.82.
The master rests on multi-exposure stacked catalogues, not a single
date; no new single-date source is claimed, so the latent-image test
is inapplicable as frozen (stated in the entry). Pixel-level check:
NOT CHECKED as frozen (catalogue-level cross-check only; no pixel
claim is made for any object).

## Headline gates (frozen BEFORE any ranking; first match wins)
A spec-union object is HEADLINE-CANDIDATE iff ALL hold:
 H1 in galaxy_candidates or qso_candidates tile union (not gum-only,
    not gravlens-only);
 H2 assigned class in {GALAXY, QSO} (BOTH allowed, assigned class used),
    assigned-class DSC prob >=0.5, finite assigned redshift, and for
    QSO redshift_qsoc_prob >=0.5 if that column is retrieved finite;
 H3 cone sep <=1.3 deg (retrieval clip);
 H4 Roman counterpart within 1.0 arcsec in the frozen Roman sample;
 H5 NOT within 1.0 arcsec of any muse_gaia4spec A/B/B2 position
    (read-only verdicts_AB.csv; disjoint expected, still run);
 H6 NOT stellar-vetoed (ap_class star prob >0.9 excludes; ap_class
    fetch_failed recorded, not treated as pass/fail evidence beyond
    the H6 label UNKNOWN-APCLASS).
Ranking among H1-H6 passers (frozen now, applied after classification):
by Roman snr158 desc, then assigned DSC prob desc, then source_id asc.
Top 100 ranked receive Skydex/SIMBAD/NED checks; top 50 are listed in
the entry. No threshold changes after seeing outliers.
Known-object labels (frozen): HEADLINE-UNKNOWN requires H1-H6 AND
Skydex no-match within 5 arcsec (code/skydex/match.py --csv on the
current index) AND SIMBAD checked-no-match within 5 arcsec AND NED
checked-no-match within 5 arcsec. Any Skydex/SIMBAD/NED match within
5 arcsec = KNOWN (named). SIMBAD or NED failure (canary or query) =
NOT-CHECKED-KNOWN (never "unknown/new"); query dates and canary
results recorded per object. SIMBAD: Harvard TAP
(simbad.harvard.edu/simbad/sim-tap/sync), must-return canary first.
NED: TAP_SCHEMA discovery (table/column selection by name match) plus
must-return control cone (1061 centre 0.1 deg >=1 row) before any
per-object cone; failure = NOT CHECKED. Dedupe vs muse_gaiadr41061xp
classified tables if present at runtime (own xp classes are a
different observable; listed as dedupe flags only), else record
NOT_CHECKED with reason.

## Controls / planted test (frozen)
Shifted control: spec positions shifted +60 arcsec in Dec, matched to
the same frozen Roman sample at 1.0/2.0 arcsec with the same SNR/mag
gates; real vs shifted Roman-match counts reported for the full spec
union and for the H1-H3 subset. Planted test (offline, in
03_classify_match.py): synthetic spec rows through the frozen
classifier+gates must (a) planted QSO prob 0.99 z=1.2 + Roman
counterpart -> HEADLINE-CANDIDATE; (b) prob 0.4 -> fail H2; (c)
ap star prob 0.95 -> stellar-veto; (d) no Roman counterpart -> fail H4;
(e) gum-only -> fail H1. Result written to planted_test.txt; a failure
stops the chain before the draft (fix = dated amendment, mechanics only).

## Draft rule (frozen)
Entry id roman-1061-gaia-dr4-spec-search under
skydex/muse_gaiadr41061spec/. Claim capped at the gates: DR4 catalogue
classes/redshifts with Roman master counterparts; "candidate" only;
no new redshift, no Roman classification measurement, no novelty claim
beyond the frozen HEADLINE-UNKNOWN definition. If the canary ends
NOT_CHECKED, the claim states the search was NOT EXECUTED (not a null
result), lists every table as NOT CHECKED, and is a local-only limits
draft. Entry must carry claim:, reproduce: naming every staged file,
images.figure. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
Staging: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image
(enforced in 30_stage.py); leftover-path test written as
`if grep ...; then exit 1; fi` and proven with a planted bad file in a
scratch dry run (planted rc must be 1, clean rc 0); offline validator
(scripts/check_finding.py --offline in a scratch skydex_repo copy)
exit 0 recorded. HANDOFF.md kept current. Agents never git/PR.

Amendments: dated entries appended below; none at freeze time.

## Amendment A1 (2026-12-14 14:15 UTC, mechanics only, BEFORE any tile/spec data seen)
Seen: canary round 1-2 on AIP — C1 PASS, C2 PASS, C3 PASS, C5 PASS, C4 FAIL n=0.
Diagnosis from the cached raw C1 CSV: pandas float64 parsing rounded the
source_id (true 3700385393777797760 in the CSV text vs 3700385393777797632
after float parsing), so C4 queried a non-existent id. Fix: taplib.tapdf
parses source_id as str by default (all downstream code already treats
source_id as string). No cone, table, control, gate, ranking or radius
change. Chain restarted from 01; rounds 1-2 logs retained in raw/.

## Amendment A2 (2026-12-14 15:03 UTC, retrieval only, BEFORE any classification count seen)
Seen: tile unions (gal 1432, qso 643, gravlens 650, gumgalaxy 16136, gumqso
220; no failed tiles) and the planted test PASS. ap_class fetch over the
full ~18k union timed out repeatedly at AIP (submit HTTP 504 at 500-1000-id
IN lists, the eclipticxp A3 failure mode) with per-chunk splits of hours.
Change (retrieval only): ap_class is fetched only for galaxy_candidates +
qso_candidates source_ids (the only ids that can pass H1, hence the only
ids the H6 stellar veto can gate), in 250-id chunks split-on-failure to
>=100. Gum/gravlens-only ids are recorded ap-not-fetched (supporting rows,
never headline). H6 veto itself unchanged; a headline candidate whose
ap_class fetch ultimately fails is labelled via ap_fetched=False in the
tables (never silently treated as cleared evidence beyond the veto rule
as frozen). No cone/class/z/Roman/ranking change.

## Amendment A3 (2026-12-14 15:2x UTC, code correction to the frozen label rule)
Seen: first 04 run label_counts KNOWN=100/100. Diagnosis: label code used
substring `"MATCH" in status`, and "NOT_CHECKED" contains "MATCH", so every
NED-not-checked row was mislabelled KNOWN, contradicting the frozen rule
(failure = NOT-CHECKED-KNOWN). Fix: exact status equality `== "MATCH_5as"`.
This aligns code with the frozen rule; no gate/label definition changed.
Also seen: NED TAP probe variants return HTTP 502 Proxy Error (2026-12-14
diagnostic, work/diag_ned_probe.py) -> NED remains NOT CHECKED as frozen,
no retry loop beyond the frozen tries.
