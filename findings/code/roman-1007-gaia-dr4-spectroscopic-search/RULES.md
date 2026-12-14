# muse_gaiadr41007spec RULES — frozen 2026-12-14 14:26 UTC, BEFORE any DR4 spec count/match for program 1007

Search: Gaia DR4 spectroscopic-classification catalogue (galaxy_candidates,
qso_candidates, gum_galaxy, gum_qso; supporting ap_class, grav_lens_redshift)
inside the frozen program-1007 cone/box, cross-checked against existing Roman
1007 products. Method: muse_gaia4spec (RULES frozen 2026-12-13, PFAC/COSMOS/EDFS
List-C exercise) copied/adapted to the single 1007 cone; class order, match
radii, PM-propagation rule, shifted controls and novelty logic copied unless
an adaptation is stated here, dated, before unblinding.

## Dedup on disk first (done 2026-12-14 before this freeze)
- Own folders code/work/skydex muse_gaiadr41007spec ABSENT on kurn (ls checked).
- muse_gaia4spec: spec cross-match for PFAC 1084 / COSMOS 1049 / EDFS 1062 ONLY.
- muse_gaiadr41007xp: AP-XP/GSP-Phot stellar classification for 1007 (different
  observable: teff/logg/DSC of gaia_source stars; its headline work is NOT
  re-claimed here; its Roman sample/box conventions are reused read-only).
- muse_bulgegaia4xp / muse_gaia4xp / muse_gaiadr4lmcxp / muse_gaiadr4eclipticxp:
  XP classification, other footprints. muse_kepgaia4new: cached DR4 cone survey
  (1007nss box) reused only as disclosed fallback provenance if needed.
- All other muse_1007* agents are other observables (orphan/nss/pm/varnative/
  ebls/flare/colvar/brightflux/cosmic/hotpixels/psfspatial/widebin/...); a grep
  for galaxy_candidates|qso_candidates over code/muse_1007* + skydex/muse_1007*
  found no 1007 spec-catalogue search (hits were only a scratch Skydex mirror
  inside work/muse_1007ebls). Skydex index will be re-checked per candidate
  (frozen criterion N3) and --program 1007 recorded in the audit.
Verdict: DR4 spec catalogue x Roman 1007 NOT substantively covered. Proceed.
Seen before freeze (disclosed): AGENTS_COMMON.md; progress-muse.md tail;
PLAN_BACKGROUND.md; muse_gaia4spec RULES/HANDOFF/code/03/04/05; gaiadr4eclipticxp
HANDOFF/RULES A1-A3 + taplib (AIP mirror precedent); gaiadr41007xp RULES/HANDOFF/
08_pixel/09_known + run_all gate; schemas/counts of Roman parent products
(orphan sample 52,499 rows RA 293.70-295.05 Dec 46.13-46.75 mag 15.5-21.5;
1007nss roman_all 3,733,400 rows cols incl is_extended/sharpness/filt/exp/det;
1007nss footprint.csv). NO DR4 spec count, match or novelty count seen.

## Machine / access (frozen)
Kurn only, no Mac compute. Own folders ONLY code/muse_gaiadr41007spec/,
work/muse_gaiadr41007spec/, skydex/muse_gaiadr41007spec/. 1 computing worker;
gate in run_all.sh: start only while 1-min load <40, wait/not-start >=40,
never start >=48 (rechecked per step); nice -n 19 ionice -c3; thread vars=1 in
os.environ before numpy in every script; <=~20 GB/process. TAP sequential
(1 in flight), generic UA sky-gaiadr41007spec/1.0, >=0.6 s spacing, backoff.
No git/PRs/submissions/external reports. Read-only reuse of siblings only.

## ESA outage handling (frozen, eclipticxp precedent)
taplib tries ESA sync first; only if the ESA response is non-CSV/unavailable
it switches ONCE to the AIP partner async TAP (https://gaia.aip.de/tap/async,
Amendment-A2 precedent in gaiadr4eclipticxp: identical must-return control
values) for the rest of that run; switch logged. If BOTH endpoints fail the
canaries (01), the search stops: verdict NOT CHECKED (never a null, never
NO-DR4-ENTRY), and the waiter draft path produces a frozen NOT-CHECKED local
draft with rerun instructions (1026pm/kepqso precedent). Cached-cone fallback
for gaia_source positions (1007xp A2) does NOT substitute for spec tables:
galaxy/qso/gum rows must come through a passing canary on a live endpoint.

## Footprint (frozen)
Fetch box (1007xp/1007nss expanded box): RA 293.55-295.30, Dec 45.80-46.90.
Tile centres RA 293.75/294.35/294.95 x Dec 46.0/46.6, radius 0.4 deg (superset
of box; dedup by source_id; clip to box). Gum tables queried by direct box.
ap_class/grav_lens_redshift fetched by source_id IN-lists only for DR4 spec
entries with a Roman counterpart (supporting; chunk 1000, split-on-fail).

## DR4 tables + canaries (frozen)
Inventory first via TAP_SCHEMA (01): gaia_source, galaxy_candidates,
qso_candidates, grav_lens_redshift, gum_galaxy, gum_qso, ap_class, vari_agn.
Must-return controls before any footprint query: C1 gaia_source cone 0.1deg
on 3C 273 (187.277,+2.052) >=1 row; C2 qso_candidates join same cone >=1;
C3 galaxy_candidates join cone 1.0deg on M31 (10.684,+41.269) >=1; C4 2as
round-trip returning the C1 source_id. A table is MATCH-READY only if listed,
its control/cone returns rows, and its footprint fetch completes; else
NOT CHECKED per table. Known-object positive control in-field expectation
stated without seeing it: none frozen (1007 has no gaia4spec-style known spec
target; C1-C4 are the path validation).

## Match radii + propagation (frozen, gaia4spec copied)
Spec entries joined to gaia_source (ra/dec/pm/ref_epoch/G). Extragalactic PM~0
assumed except: where |pmra| or |pmdec|>10 mas/yr, propagate by
(2026.87-ref_epoch) yr x pm (gum rows: dt=10.8 yr as in gaia4spec propagate())
before separations; propagated flag recorded. Primary radius 1.0 arcsec,
ring 1.0-2.0 arcsec reported separately. Nearest entry wins. Separations with
cos(dec) scaling; sanity pair check inherited (004661-001139 ~788as) logged.

## Roman samples (frozen; read-only parents)
R-orphan: work/muse_1007orphan/sample_1007.parquet as-is (52,499 cluster rows;
mag=F146 median, sharp_med, nn_arcsec, best_exp/best_det/best_x/best_y,
n_det/n_visits). No new cut beyond finite ra/dec/mag at match time.
R-all: work/muse_1007nss/roman_all.parquet per-detector-exposure rows
(ra_psf/dec_psf/psf_flux/psf_flux_err/sharpness/is_extended/filt/exp/det).
For each spec entry record: nearest R-orphan row (sep, mag, sharp_med, n_det,
n_visits, nn) and nearest R-all row (sep, filt, mag=31.4-2.5log10(psf_flux),
is_extended) plus count of R-all rows within 1.0as and is_extended fraction
among them. R-all rows are detections, not clusters; stated everywhere.

## Controls (frozen)
Shift spec-entry positions by +60arcsec Dec and +60arcsec RA/cosdec; repeat
Roman matching at same radii. Report real vs both shifted counts at: spec
entries with R-orphan <=1as, with R-all <=1as, QSO-novelty pre-Skydex stage,
and per-class catalogue counts. No post-hoc radius/control change.

## Class assignment (frozen, gaia4spec order copied)
QSO if in qso_candidates with classprob_dsc_combmod_quasar >= galaxy prob
(or gum_qso only); GALAXY if in galaxy_candidates with galaxy prob >= quasar
prob (or gum_galaxy only); BOTH/AMBIG if both tables present with probs tied
within 0.1 (z then qso first if finite else ugc). STELLAR-supporting if
ap_class star>0.9 and gal+qso<0.1 and no spec entry. z columns:
redshift_ugc / redshift_qsoc (+lower/upper quoted). grav_lens_redshift is
supporting only and never by itself a CONFIRM (gaia4spec A2 precedent).

## Novelty criterion (frozen; gaia4spec List-C adapted to R-orphan/R-all)
A spec entry is claimable as a potential new DR4-classified Roman cross-id
ONLY if ALL hold:
 N1 QSO: qso_candidates probQ>=0.5, finite redshift_qsoc, and
    redshift_qsoc_prob>=0.5 where that column is finite in the fetched row;
    gum_qso-only subtype allowed with finite redshift (flagged, prob n/a).
 N2 Roman: nearest R-orphan <=1.0as with finite mag in [15.0,21.5] AND
    nearest R-all <=1.0as (any filt).
 N3 Skydex: no index match within 5as (match.py current index).
 N4 ap_class (where a row <=1as exists): not stellar-dominated.
GALAXY entries are catalogue cross-ids reported with counts/z, NOT novelty
claims under this frozen rule. If >5 meet N1-N4, pixel-check only the 5
brightest by R-orphan mag; truncation stated. No new redshift is measured;
DR4 z are catalogue facts with table/column provenance.

## Pixel check (frozen; capped 5, gaiadr41007xp 08 adapted)
For each pixel-target: R-orphan best_exp/best_det/best_x/best_y; fetch that
one L2 _cal.asdf from the public bucket (deleted after); PASS requires at the
catalogue pixel: centroid offset <=0.30as AND aperture growth (r0.4/r0.2)
within 0.60-1.30x same-exposure growth of a nearby brighter star (200-2000px,
from work/muse_1007orphan/det_1007.parquet same exp/det) AND no brighter
neighbour within 1.2as with spike-wedge asymmetry >3x. Fetch failure =
PIXEL_NOT_CHECKED, not pass. Claim basis is the multi-exposure R-orphan
cluster (n_det>=3 over visits), not the single stamp; the latent predecessor
test is therefore recorded as inapplicable-by-construction for the cluster
(a stamp is never the discovery) — stated, not silently assumed. If a target
has n_visits==1 in R-orphan it is flagged single-visit and latent NOT CHECKED.

## SIMBAD / Skydex / NED honesty (frozen)
Skydex: match.py on novelty candidates (N3) + --program 1007 audit; index
build/run failure = NOT CHECKED with reason. SIMBAD/NED: canary-first
(SIMBAD Harvard TAP Sirius-field cone must return Sirius; NED TAP Antennae
field must return rows) on pixel-pass objects; if no pixel-pass exists, on
novelty candidates as catalogue cross-ids (labelled as such). 10as cones
(sim 10as? frozen here: 30as query radius in parent 09_known, nearest <2as
flagged KNOWN, 2-30as listed — copied). Failures = NOT CHECKED per row with
canary outcome; empty cone never = absence without passing canary. Dates logged.

## Draft rule (frozen)
Draft skydex/muse_gaiadr41007spec/roman-1007-gaia-dr4-spectroscopic-search/
(or ...-not-checked/ on the waiter path): ONLY DR4 catalogue classifications/
redshifts as cross-ids + Roman counterpart facts; no new-object claim unless
N1-N4 + pixel PASS all hold. Entry carries claim:, reproduce: naming EVERY
staged file, images.figure. Staging limits enforced in stage script: <=95
files, <4MB total, <=500KB/file, <=150KB/image; short_description <=120 chars.
Leftover-path test as `if grep ...; then exit 1; fi` proven by planted bad
file in scratch dry-run (must trip rc!=0; clean rc=0); offline validator
exit 0 recorded. Figures viewed by agent (scp/read) and stated.
House credit EXACT:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
Amendments: dated entries appended below; none at freeze time.

## Amendment A1 (2026-12-14, mechanics only, after first 03_match crash; no cut/radius/verdict change)
Seen: ESA TAP down (HTML maintenance page, logged); AIP partner async TAP fallback worked (inventory controls C1 gaia_source PASS n=5, C2 qso PASS n=2, C3 galaxy PASS n=10; C4 2as round-trip FAIL n=0 on AIP — disclosed, not hidden; tables still match-ready via listed+cone+footprint criteria, C4 failure stated in entry/logs). Fetch completed via AIP (6 gal tiles n=31-53, 6 qso tiles n=55-72, gum_galaxy n=4240, gum_qso n=60). First 03_match crashed building the R-all KDTree: roman_all contains non-finite ra_psf/dec_psf rows. Fix: drop non-finite-coordinate R-all rows before tree construction (count printed); such rows cannot match any spec entry. No sample, radius, class, novelty or pixel gate changed.

## Amendment A2 (2026-12-14, mechanics only, before any novelty count is used)
First 04_novelty run logged "Skydex parse failed FileNotFoundError -> NOT CHECKED, no novelty pass" yet still marked all 24 pre candidates novelty_pass=True: a logic bug. Root cause inspected in code/skydex/match.py: it writes --out only when matches exist, so a genuine zero-match screen produces no file. Fix: zero-match pass is granted only with rc=0 AND a "0 match(es)" stdout line (logged); missing file without that evidence, or any parse failure, grants NO pass (novelty_pass stays False, stated NOT CHECKED). Rerun of 04-07 follows, so pixel targets are selected only from genuinely N1-N4-passing objects. No novelty criterion, radius or threshold changed. Also in 07: figure dpi lowered so the PNG is under the 150 KB image limit, and the entry claim class-count formatting cleaned (no numbers changed).
