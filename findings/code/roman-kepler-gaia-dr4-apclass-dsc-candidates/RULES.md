# muse_gaiadr4kepapclass RULES — FROZEN 2026-12-14T14:39Z (before any ap_class tier count by this agent)
# Amendments must be dated, with what had been seen; no frozen threshold moves after seeing the count it changes.

Task: Gaia DR4 ap_class DSC classification search in the Kepler tile (Roman program
1087 only) x Roman. Frozen gates before ranking (probability tiers per sibling
muse_m13apclass PR1371 and muse_bulgeapclass PR1374 methods): own by-id TAP fetch
of gaiadr4.ap_class (primary), gaiadr4.qso_candidates and gaiadr4.galaxy_candidates
(cross-check tiers only) for the Gaia DR4 sources matched to the frozen bright
Roman 1087 sample; PM-XGAL/FG/ASTRO gates; Roman 1087 characterisation; shifted
controls and planted test; SIMBAD/Skydex/NED honesty labels (a row is UNKNOWN
only if every checked service is clean); L2 pixel vetting of headline novel rows.
No class claim beyond DR4 DSC tier labels + these frozen gates.
Folders ONLY: code/muse_gaiadr4kepapclass/, work/muse_gaiadr4kepapclass/,
skydex/muse_gaiadr4kepapclass/. Compute on kurn only (no Mac compute; a figure
PNG may be copied to the Mac solely for viewing). No git/PRs/publishing.
1 worker, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR=1 in shell and
os.environ before numpy. Gates (PLAN_BACKGROUND.md): wait while 1-min load
>=40 before compute steps, never start at >=48. Sequential TAP, 1 in flight,
generic User-Agent sky-gaiadr4kepapclass/1.0, read-only queries.
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".

## Dedup / novelty gate (done first, on disk on kurn, before this freeze)
Read: AGENTS_COMMON.md, progress.md tail, PLAN_BACKGROUND.md (kurn),
work/muse_m13apclass/RULES.md+HANDOFF.md+entry (PR1371),
work/muse_bulgeapclass/RULES.md+HANDOFF.md (PR1374),
work/muse_gaiadr4kepqso/RULES.md+HANDOFF.md (kurn), and HANDOFF heads of
muse_kepgaia4new, muse_kepleragn, muse_kepxp4, muse_keppmroman, muse_kepnss4.
Own folders code/work/skydex/muse_gaiadr4kepapclass do not exist yet (genuinely new agent).
- muse_gaiadr4kepqso (COMPLETE as a NOT CHECKED draft 2026-12-14, then rerun
  in progress at this freeze with Amendments A4/A5 AIP mirror): PRIMARY
  gaiadr4.qso_candidates cone-tile search x Kepler tile; its first run sent
  ZERO tile queries (ESA down) and claimed no DSC counts. DISTINCT here:
  ap_class-primary tier census on the Roman-matched bright sample (bulge
  PR1374 product shape), qso/galaxy candidate tables as cross-check only.
  Overlap guard frozen below: ids in kepqso's headline/pool outputs on disk
  at THIS search's disposition time cannot enter this headline; rechecked then.
- muse_kepxp4 (COMPLETE): Gaia DR4 XP classifications x same bright 1087 sample;
  it fetched ap_class BY ID (apclass_matched.csv, read-only cache) only as a
  supporting veto/column for its XP classes — no ap_class DSC tier census, no
  HIGH-QSO/HIGH-GALAXY headline product. Its cache is used here ONLY as the
  identical-row cross-check for the AIP mirror gate (below), never as the
  primary fetch. Its claimed_unusual ids are a dedupe list (below).
- muse_kepleragn (COMPLETE): vari_agn-primary x Kepler; qso_candidates by-id
  supporting for the vari_agn union only. Its unknowns_pre_simbad.csv ids are
  dedupe-excluded here. muse_kepgaia4new: DR4-new match existence only, no DSC
  tiers; its sample/match tables are the read-only Roman parent below.
  muse_kepnss4/keppmroman/kepvar4: NSS/Roman-only-PM/variability scopes, distinct.
Verdict: proceed — first ap_class-primary DSC tier census x Kepler tile 1087.

## Roman parent sample (frozen; read-only sibling caches, provenance stated)
- work/muse_kepgaia4new/sample_1087.parquet (30750 rows: F146<=20, S/N>=10,
  >=3 detections, cols ra/dec/mag_f146/epoch_mjd/n_det/n_dates/sharp_med/
  nn_arcsec/best_exp/best_det/best_x/best_y/rid) and
  work/muse_kepgaia4new/match_1087.parquet (same rows + DR4 match columns
  dr4_id, dr4_d_prop propagated sep, dr4_pmra/pmdec/errors, dr4_parallax/
  errors, dr4_ruwe, dr4_gmag, dr4_bp_rp; PM propagated ref_epoch 2017.5 ->
  per-source Roman epoch, nearest, by muse_kepgaia4new). Reuse read-only and
  disclosed (bulge precedent); matching is NOT redone for the real sample.
  Stated limit: bright subset only (F146<=20); no statement extends to the
  fainter Roman tile population (11.2M-row pm master not used here).
- Density strata (frozen): nn_arcsec in [0,2), [2,5), [5,inf). Tier counts
  reported per stratum and overall. Headline requires nn_arcsec>=2 (bulge H5).
- Unit sanity (in 02): known-pair separation for pfac_004661/pfac_001139 from
  work/muse_linesynth/joint_catalog.csv must be ~788 arcsec (kepleragn recipe).

## Gaia DR4 fetch (frozen; own by-id fetch, ESA outage mirror precedent)
Endpoint order (eclipticxp taplib precedent, adapted): ESA TAP sync
(https://gea.esac.esa.int/tap-server/tap/sync) first; on a non-CSV/failed
response switch ONCE per run to the AIP partner async mirror
(https://gaia.aip.de/tap/async, PHASE=RUN submit, poll, results/result CSV),
logging the switch. One endpoint per run thereafter. CSV acceptance = HTTP 200
+ body not starting with "<" (kepqso Amendment A5 fix; no substring test).
Sequential, <=3 tries/query with backoff, MAXREC=10000 (by-id chunks are
<=1000 ids; any result hitting MAXREC is flagged INCOMPLETE).
Spaced waiter (frozen): the schema canary in 01 is tried up to 5 times spaced
60s apart; if ESA and AIP both fail all canaries, 01 writes a NOT_CHECKED
flag + empty-header caches and exits, and 02-06 take the NOT CHECKED empty
path (counts reported as NOT CHECKED, headline n=0 by construction, never
fabricated empty reads of a working service).
Own TAP_SCHEMA inventory FIRST (01): table list must contain
gaiadr4.gaia_source, gaiadr4.ap_class, gaiadr4.qso_candidates,
gaiadr4.galaxy_candidates; column listings for ap_class, qso_candidates,
galaxy_candidates (frozen columns below must be present).
Canaries (must-return, path controls only): (K1) 3C 273 field 0.1deg CIRCLE,
gaia_source JOIN qso_candidates, >=1 row classprob_dsc_combmod_quasar>=0.5;
(K2) ap_class by-id for source_id of a K1 row (and the fixed id below if
present in K1) returns >=1 row; (K3) Barnard field gaia_source cone with
ABS(pmdec)>5000 returns a row with |PM|>1000 mas/yr.
Identical-row mirror gate (frozen, only if the endpoint switched to AIP):
the ap_class by-id row for a fixed sample source_id present in the read-only
muse_kepxp4 apclass_matched.csv cache must match that cache value-for-value
(floats to 1e-6 rel/abs); AND the K1 3C273 qso_candidates row(s) must match
the read-only muse_gaiadr4kepqso/raw/canary_3c273_qso.csv cache on shared
classprob columns to 1e-6 if that cache exists. Failure = NOT CHECKED path.
By-id fetch (01, chunked IN lists, <=1000 ids/query, cached CSVs + ADQL):
unique Gaia ids with a real match dr4_d_prop<1.0 arcsec (union count logged),
for EACH of: (a) gaiadr4.ap_class: source_id, classprob_dsc_combmod_star/
galaxy/quasar, classlabel_dsc_joint (+ any further combmod prob columns the
schema listing shows, cached but unused unless frozen here);
(b) gaiadr4.qso_candidates: classprob_dsc_combmod_quasar/galaxy,
classlabel_dsc_joint, redshift_qsoc, redshift_qsoc_prob (subset present in
schema; absences logged); (c) gaiadr4.galaxy_candidates:
classprob_dsc_combmod_galaxy/quasar, classlabel_dsc_joint, redshift_ugc
(subset present; absences logged).

## Frozen DSC tiers (per unique matched Gaia source_id)
Let ps,pg,pq = ap_class classprob_dsc_combmod_star/galaxy/quasar (bulge PR1374
definitions, M13 PR1371 dominance cross-reported):
- HIGH-QSO: pq>=0.90 AND pq>pg AND pq>ps AND pg<=0.10
- HIGH-GALAXY: pg>=0.90 AND pg>pq AND pg>ps AND pq<=0.10
- MID-QSO: 0.50<=pq<0.90 AND pq>pg AND pq>ps; MID-GALAXY analogously for pg
- HIGH-STAR (context): ps>=0.90 AND ps>pq AND ps>pg
- AMBIG-DOUBLE: pq>=0.90 AND pg>=0.90 (always reported, never headline)
- AP-MISSING: no ap_class row. Sensitivity (never headline): pq>=0.99/pg>=0.99.
Cross-check tiers (never a headline gate by themselves):
DQ90/DQ50 from qso_candidates (probQ>=0.9/0.5 AND probQ>probG; DQ90Z sublabel
if finite redshift_qsoc AND redshift_qsoc_prob>=0.5); GAL90/GAL50 from
galaxy_candidates analogously.
Counts reported for every tier, overall and per nn stratum, and for the
<=0.3 arcsec subset separately.

## PM / parallax gates (frozen; zero-motion reference, kepqso pattern)
D_ZERO = hypot(pmra/max(pmra_error,0.05), pmdec/max(pmdec_error,0.05))
(floor 0.05 mas/yr; pmra* convention as in sibling caches).
- PM-XGAL: finite PM+errors AND D_ZERO<3. PM-MOVING: finite AND D_ZERO>=3.
  PM-MISSING: PM or errors non-finite/<=0.
- FG (foreground-supported): parallax/parallax_error>=3 AND parallax>0.10 mas.
- ASTRO-BAD: finite ruwe>1.4. Missing ruwe flagged, not failed.

## Headline catalogue gate (frozen; ALL required, before pixel/SIMBAD/NED)
H1 HIGH-QSO or HIGH-GALAXY (ap_class). H2 real match dr4_d_prop<=1.0 arcsec
(by construction; <=0.3 subset reported). H3 PM-XGAL. H4 not FG. H5 not
ASTRO-BAD. H6 Roman nn_arcsec>=2. H7 outside prior selections (dedupe below).
Ranking frozen: tier probability desc, sep asc, source_id asc (per family).

## Prior-selection dedupe (frozen H7; 2 arcsec position or exact id)
(i) muse_kepleragn unknowns_pre_simbad.csv source_ids (exact id);
(ii) muse_kepxp4 classified_unique claimed_unusual gaia_source_ids (exact id);
(iii) muse_kepgaia4new new_candidates.csv (exact id if a gaia id column
exists, else 2 arcsec position; structure logged, NOT_CHECKED-STRUCTURE if
neither usable); (iv) muse_gaiadr4kepqso headline/pool id files present on
disk at 05 runtime (searched by name unknowns_final/headline/pool; ids
logged; absence recorded, not silently passed);
(v) Skydex index match.py 5 arcsec (in 05, index as found, no rebuild).
Hit in any checked list excludes from headline (labelled per list).

## Controls + planted test (frozen, mandatory)
Shifted: propagated Gaia positions of the matched union shifted +60 and -60
arcsec in RA (/cosdec) and Dec separately (4 shifts), re-matched to the Roman
sample positions (flat-sky arcsec coords, cKDTree), identical tiers/gates;
every headline-family count reported real vs shifted (mean/range), per stratum.
Planted: 20 synthetic points at random Roman sample positions offset
0.15 arcsec through the matching path must recover 20/20 at <=1.0 arcsec;
the same 20 shifted +60 arcsec recovery reported (guide <=5/20).

## Pixel vetting (frozen; capped finalists, kepxp4 09_pixel method adapted)
Pre-disposition pool = H1-H7 rows, ranked as frozen; cap 15 per family
(<=30 total) for pixel vetting; overflow labelled NOT-PIXEL-VETTED-CAP.
Method: best_exp/best_det/best_x/best_y from the sample; fetch that L2
_f146_cal.asdf from the public bucket (deleted after use; ranged-read helper
copied/adapted from kepxp4 calio, credited in code); aperture growth
f(0.4as)/f(0.2as), centroid offset, same-exposure unsaturated reference star
growth, bright-neighbour (<=1.2as, flux>cand/6.3) and spike-wedge tests.
Pixel PASS: present in best catalogue AND centroid_off<=0.30 arcsec AND
growth>=0.60*gstar AND (HIGH-QSO: growth<=1.30*gstar; HIGH-GALAXY: no upper
bound, growth reported) AND no bright neighbour AND wedge not triggered.
PIXEL_NOT_CHECKED when the catalogue/L2 fetch fails (never passed silently).
Latent: headline rows rest on the >=3-detection multi-exposure sample
(n_det/n_dates recorded per row), not a single visit; the numeric
predecessor-pixel latent test is NOT RUN and stated as such.
Contact sheet of pixel-pass stamps viewed before drafting claims.

## Fresh disposition (frozen; honesty labels, kepqso pattern)
After pixel PASS (cap above): SIMBAD Harvard TAP cones (10 arcsec query,
<=2 arcsec identity) AND NED TAP cones (10 arcsec query, <=2 arcsec identity),
sequential, cached; Skydex 5 arcsec already in H7(v).
Canaries first: SIMBAD Sirius field (101.287,-16.716) must return rows incl.
alf CMa; NED ULAS field (170.0062,+6.6901, 0.2deg, z>6.3) must return >=1 row.
Failed canary/query = NOT CHECKED + reason + date.
Labels: KNOWN-SIMBAD / KNOWN-NED (hit <=2as), FIELD-NEIGHBOUR (hits >2as
only, reported), UNCATALOGUED-CANDIDATE only if BOTH services checked clean
(both canaries pass AND both queries succeed AND no hit <=10as in either);
SIMBAD-CLEAN-NED-NOT-CHECKED / NED-CLEAN-SIMBAD-NOT-CHECKED otherwise — such
rows NEVER enter UNKNOWN-OBJECTS and are never called uncatalogued.
Cap: SIMBAD/NED cones only for pixel-PASS rows (<=30); rest NOT CHECKED.

## UNKNOWN-OBJECTS headline (frozen definition)
Row iff H1-H7 AND pixel PASS AND disposition UNCATALOGUED-CANDIDATE.
Wording: "DR4 ap_class high-probability quasar/galaxy DSC match with a
pixel-verified Roman counterpart, outside prior selections, no fresh
SIMBAD/NED/Skydex counterpart within the stated radii" — never "new AGN",
never "confirmed quasar/galaxy". Every other HIGH row listed in the funnel
with failing gate(s). If the headline table is empty, the entry is a
search/limits entry reporting tier counts real-vs-shifted per stratum.

## Figures (frozen; PNG <=150KB each, viewed by the agent before drafting)
(1) sky map: tile HIGH-QSO/HIGH-GALAXY matched points + headline rows;
(2) PM plane: pmra/pmdec coloured by PM tier, HIGH rows marked, zero point;
(3) tier counts real vs shifted-mean per nn stratum.

## Draft / staging (frozen)
Entry: skydex/muse_gaiadr4kepapclass/roman-kepler-gaia-dr4-apclass-dsc-candidates/
with claim:/reproduce: naming ALL staged files incl. code, tables bundle,
query-cache manifest and figures; images.figure set (viewer figure).
Stage limits <=95 files, <4MB total, <=500KB/file, <=150KB/image; stage
script fails if exceeded; leftover-path test written as
if grep -rn ...; then exit 1; fi proven by a planted bad file in a scratch
dry run (rc=1) vs clean rc=0; offline validator exit 0 required.
HANDOFF.md kept current in work/muse_gaiadr4kepapclass/.

## Amendments
## Amendment A1 2026-12-14 (01 canary mechanics; before any tier count, no gate moved)
Seen in first 01 run (14:45Z, endpoint AIP after ESA failure): schema inventory PASS,
K1 3C273 PASS (n=2), identical-row mirror gate PASS (ap_class probe match=True;
K1-vs-kepqso-cache probs_match=True), but K2 failed and K3 returned 0. Diagnosis:
(i) K1 source_id was parsed as float, so the by-id query used source_id=3 (the
leading digit of a scientific-notation float) and correctly returned 0 rows;
fix: read canary source_id as str. (ii) K3 cone centre dec was mistyped (3.594
instead of Barnard 4.6933); fix centre only. No tier, radius, gate or cap changed;
no ap_class tier count had been computed (by-id fetch never started). The NOT
CHECKED artefacts of the first run are discarded on rerun.
## Amendment A3 2026-12-14 (by-id split-on-failure; retrieval mechanics only)
Seen in rerun 01 (15:21Z, AIP mirror): 1000-id by-id queries increasingly
failed at the AIP partner (HTTP 504 / premature response end; 12 FETCH FAIL
by apclass_chunk017, with a second agent also fetching from the same mirror).
Change (mechanics only, no tier/radius/gate/cap/label change; still before any
tier count): on a failed by-id range, split the id range in half recursively
(to 250 ids, depth 3), caching every successful (sub)range as
{name}_r{a}_{b}.csv; a combined range is cached only when all subranges
succeeded, so a rerun retries only failed subranges. Successful first-pass
1000-id chunk caches are reused unchanged. Own chain was stopped by its own
PIDs and relaunched; no other agent's processes touched.
## Amendment A4 2026-12-14 (02 shifted-control NaN mechanics; resume run)
Seen in the successful-fetch rerun (ESA recovered ~20:27Z; canaries PASS;
by-id fetch complete, 0 FETCH FAIL in that run): 02 crashed in shifted
controls because catalogue-propagated Gaia positions contained non-finite
values (gaia_cat_dec/pm gaps) passed to cKDTree. Fix (mechanics only): rows
with non-finite propagated positions fall back to the matched Roman position
(the existing fallback), logged. No tier, gate, radius or cap changed; no
shifted-control count had been recorded before the crash.
## Amendment A5 2026-12-14 (02 shifted-control indexing mechanics; resume run)
Seen after A4 fix: shifted-control code applied Roman-sample match indices to
the Gaia-unique table (out-of-bounds). Fix: shifted hits select Gaia rows
directly (hit mask over the Gaia query points), with the matched Roman row's
nn taken from the sample index. Mechanics only; no gate changed and no
shifted count had been recorded before the crash.
## Amendment A2 2026-12-14 (05 NED table mechanics; before any cone run in the rerun)
Seen: sibling precedents use NEDTAP.objdir (prefname/prefphytype/ra/dec/z) at the
NED TAP endpoint, not a ned_objects schema probe (which also returned HTTP 502
proxy errors in the first run's 05). Fix: NED canary and cones query
NEDTAP.objdir with the same frozen 10arcsec/2arcsec radii and honesty labels.
No gate or label changed.
