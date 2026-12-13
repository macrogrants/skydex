# muse_gaia4spec — Gaia DR4 galaxy/quasar cross-match to Roman candidates: RULES
# Written/frozen 2026-12-13 05:28 UTC, BEFORE any A/B/C matching against DR4 was run.
# Amendments below this freeze, if any, will be dated with what had been seen.

## Prior exposure (disclosed)
Read before freezing: AGENTS_COMMON.md (full); progress.md §§2,3,7;
progress-muse.md (wave sections incl. GRISM PR726, PRISM PR763, REDCOMPACT PR745,
DEEPVAR, PHOTOZ/DESI limits, LINESYNTH PR816, and the wave-8/8b Gaia DR4 launch).
Parent results already seen (this is a cross-identification exercise, not blind):
- work/muse_linesynth/joint_catalog.csv (32 objects) + joint_summary.txt + HANDOFF.md:
  18 wave-1 grism passers with joint verdicts (CONFIRMED-CLEAN 4, CONFIRMED-DISCREPANT 3,
  CONTRADICTED 1, INDETERMINATE 2, CONTAMINATED-LINED 4, CONTAMINATED-NOLINE 4),
  5 excluded wave-1 passers, 7 prism-new, prism_021570 (known X-ray flagged),
  prism_052727 (artefact). Only pfac_032769 carries TENTATIVE-Halpha z~1.55;
  pfac_026233's tentative [OIII] id was withdrawn jointly; all other A objects are
  "undetermined (single line)" with H-alpha/[OIII] hypothetical z branches listed
  in the catalogue id_evidence field. SIMBAD/DESI already checked in parent waves
  (no match within 10 arcsec for the 18+8; DESI PFAC validation is z<~0.5 only,
  photo-z wave limits apply — no DESI redshift is re-claimed here).
- work/muse_redcompact pixel tables + HANDOFF.md + PR745 entry: 1084 pixel passers
  11 rows = 10 unique positions (the B list below); 1049 exploratory subset
  10 rows = 8 unique, all known COSMOS2015 galaxies z 0.26-0.74 (supplementary
  positive-control list B2 below); 1062 single passer pixel-FAILED (not in B).
  B tentatives are colours-only: obscured AGN / little-red-dot-like, OR compact
  dusty galaxy, OR late-type dwarf; no Roman redshift exists for B.
- Sister-agent schema caches (work/muse_gaia4new/gaia/tap_schema_tables.csv and
  tap_schema_columns_*.csv) were inspected ONLY to learn DR4 table/column names
  (galaxy_candidates, qso_candidates, grav_lens_redshift, gum_galaxy, gum_qso,
  ap_class, gaia_source). Every table used below is re-verified by this search's
  OWN TAP_SCHEMA inventory + must-return controls (sequential, generic UA
  "sky-gaia4spec/1.0", endpoint https://gea.esac.esa.int/tap-server/tap/sync).
  Unreachable/failing tables are recorded NOT CHECKED per table; no scraping.
- Skydex index will be queried via code/skydex/match.py on the current index
  for novelty checks on any C candidate (parents PR726/763/745/816 expected
  matches recorded, not novelty failures).

## Target lists (primary = A and B; C is secondary, only after A/B complete)
- A (primary, 32): every row of work/muse_linesynth/joint_catalog.csv, positions
  (ra, dec) as given there, cid as id. Includes excluded/flagged rows; their
  parent-wave status is reported alongside any DR4 verdict and cannot be promoted.
- B (primary, 10): the 10 unique pixel-passed redcompact 1084 positions from the
  PR745 table: 262.722032/+73.269039 (suspect saturated flag inherited),
  263.436398/+73.139771, 263.648652/+72.905626, 263.733944/+72.830769,
  263.763170/+73.238024, 264.471109/+72.836680, 264.576706/+73.436100,
  265.465982/+73.342036, 265.691478/+72.911537, 265.806330/+73.122971.
  Duplicate cell rows for 265.465982 collapse to one.
- B2 (supplementary positive control, 8): the 8 unique 1049 pixel passers
  (known COSMOS2015 galaxies, SIMBAD z 0.26-0.74 per PR745). Reported separately,
  never merged into B headline counts. Expectation (not a cut): DR4 galaxy
  entries with ugc redshifts near the SIMBAD values would validate the path.
- C (secondary catalogue cross-id exercise): DR4 spectroscopic-classification
  entries inside frozen footprint boxes (below) that are NOT within 1 arcsec of
  any A/B/B2 position. Roman-counterpart characterisation uses only already
  existing parent products read-only (PFAC: work/muse_photoz/sample_photoz.parquet
  extended sample if columns permit; other fields: NO-Roman-counterpart-check
  recorded if no ready sample exists — counted as NOT CHECKED for Roman
  characterisation, catalogue rows still reported).
  Footprint boxes (frozen): PFAC1084 RA 262.0-266.0, Dec +72.5 to +73.7;
  COSMOS1049 RA 149.0-153.0, Dec +1.5 to +3.0; EDFS1062 RA 57.5-60.5, Dec -49.8 to -48.2.

## DR4 tables (only verified-reachable ones will be used to match)
Inventory first via TAP_SCHEMA.tables/columns for schema gaiadr4. Candidate
spec/classification/redshift tables to verify: gaiadr4.gaia_source (positions/
photometry/PM — path table), gaiadr4.galaxy_candidates (classlabel_dsc*,
classprob_dsc_combmod_galaxy/quasar, redshift_ugc + lower/upper),
gaiadr4.qso_candidates (redshift_qsoc + lower/upper + prob, redshiftalt_qsoc,
classprob_dsc_combmod_quasar/galaxy), gaiadr4.grav_lens_redshift (ugc+qsoc z
for lens candidates; supporting only), gaiadr4.gum_galaxy / gaiadr4.gum_qso
(ra/dec + redshift direct; supporting), gaiadr4.ap_class (DSC class
probabilities star/galaxy/quasar by source_id; supporting stellar check),
gaiadr4.vari_agn (AGN variability metrics by source_id; supporting only, no
redshift). A table is MATCH-READY only if: (i) TAP_SCHEMA lists it, (ii) its
own cone/control query returns rows (must-return controls below), and
(iii) its footprint query completes. Otherwise NOT CHECKED for that table.
Must-return controls (run FIRST, before any footprint/A/B query):
 C1 gaia_source cone 0.1 deg on 3C 273 field (187.277,+2.052) returns >=1 row;
 C2 qso_candidates joined to gaia_source, cone 0.1 deg on 3C 273 returns >=1;
 C3 galaxy_candidates joined cone 1.0 deg on M31 (10.684,+41.269) returns >=1;
 C4 2-arcsec round-trip on first C1 row returns that source_id.
If C2/C3 fail after retries, qso/galaxy tables are NOT CHECKED and no verdict
rests on them. Known-object positive control in-field: pfac_003398 (list A,
Gaia DR3 AGN 1652344631113670656) is expected to have a DR4 spec entry; its
outcome is reported either way (absence after controls pass = NO-DR4-ENTRY,
not a path failure).

## Match radii and propagation (frozen)
Galaxies/quasars: intrinsic proper motion ~0 and parallax ~0 are STATED
assumptions; no propagation applied to spec-table entries (their positions come
from gaia_source join, epoch as published; 2016->2026 displacement at
extragalactic PM/parallax is negligible vs the radii below).
Where a matched gaia_source row has significant PM (|pmra| or |pmdec| > 10 mas/yr)
the Gaia position is propagated by (2026.8 - ref_epoch) x pm before separation
is computed, and the propagated flag is recorded. Primary radius 1.0 arcsec,
secondary ring 1.0-2.0 arcsec reported separately (weaker). Nearest DR4 entry
wins; separations computed with cos(dec) scaling and sanity-checked on the
known 004661-001139 pair (~788 arcsec, inherits linesynth check) and C4.
Controls: every A/B/B2 position shifted by +60 arcsec in Dec (and, second
control, +60 arcsec in RA/cosdec), matched at the same radii; real vs shifted
counts reported per list. C controls: same shifts applied to C catalogue
positions are not meaningful (density exercise); instead C reports raw
footprint counts per class and the shifted-A/B match rate as the false-match
baseline.

## Agreement / verdict criteria (frozen)
DR4 class assignment from spec-entry presence+probabilities, in this order:
QSO if in qso_candidates with classprob_dsc_combmod_quasar >= classprob_*_galaxy
(or gum_qso only); GALAXY if in galaxy_candidates with galaxy prob >= quasar prob
(or gum_galaxy only); BOTH/AMBIG if both tables present with comparable probs
(tie within 0.1) — redshift then taken from qso first if qsoc prob finite, else ugc,
and ambiguity stated. STELLAR if ap_class star prob >0.9 and galaxy+quasar probs
<0.1 and no spec-table entry. Redshifts: redshift_ugc (galaxies), redshift_qsoc
(quasars); lower/upper quoted where present. z tolerance for agreement:
|z_DR4 - z_Roman| <= max(0.10, 0.15*(1+z_Roman)).
- CONFIRM: DR4 GALAXY/QSO entry within 1.0 arcsec AND (no Roman tentative z, or
  z_DR4 agrees within tolerance with the Roman tentative z or with either stated
  hypothetical branch for A / stated alternative class for B). Subtypes:
  CONFIRM-QSO, CONFIRM-GALAXY, CONFIRM-GALAXY-NOZ (entry but redshift null).
  For B, a GALAXY entry confirms the dusty-galaxy alternative, a QSO entry the
  AGN alternative, a STELLAR entry the dwarf alternative — each labelled, none
  over-claimed as a Roman class measurement.
- CONTRADICT: DR4 entry within 1.0 arcsec but (a) z_DR4 disagrees with ALL Roman
  tentative/hypothetical branches by more than tolerance, or (b) DR4 class is
  incompatible with every Roman stated alternative (for A: stellar-dominated
  classification; for B: no class is incompatible a priori, so B-CONTRADICT can
  arise only via (a) if a Roman z existed — it does not, so B counts may show
  zero CONTRADICT by construction; stated here so the trichotomy is honest).
- NO-DR4-ENTRY: no entry in any MATCH-READY spec table within 1.0 arcsec
  (2-arcsec ring noted separately). If the only candidate tables are
  NOT CHECKED, verdict is NOT-CHECKED, never NO-DR4-ENTRY.
- NOT-CHECKED per table/object where TAP failed, redshift/class columns absent
  after inventory, or Roman counterpart sample unavailable (list C).
No new redshift is measured by this search. DR4 redshifts are catalogue facts
to be quoted with their table/column provenance only.

## Novelty criterion for list C (frozen; catalogue exercise unless met)
A C object is claimable as a potential new DR4-classified Roman cross-id ONLY if
ALL hold: (1) DR4 QSO entry (qso_candidates, classprob_dsc_combmod_quasar>=0.5)
with finite redshift_qsoc and redshift_qsoc_prob>=0.5 if column is match-ready;
(2) no Skydex index match within 5 arcsec (match.py, current index);
(3) Roman extended-source counterpart within 1.0 arcsec in an existing parent
sample (PFAC photoz sample) with F158-equivalent mag 19-25 recorded;
(4) not within 1 arcsec of any A/B/B2 object.
If >5 objects meet (1)-(4), pixel-check only the 5 brightest (smallest mag),
stamps needed-only, deleted after inspection, and state the truncation.
Objects failing any criterion are reported as catalogue cross-ids/counts only,
with no novelty claim. Pixel-check pass requires a centred compact/extended
Roman source at the DR4 position in the stamp (latent test applies if the
source rests on a single date/visit — parent samples are multi-visit stacked
catalogues, stated per object).

## Controls, reporting, draft (frozen)
Real vs shifted counts per list at 1.0 and 2.0 arcsec; per-object A/B verdict
table complete before any C exploration is reported. Draft (skydex/muse_gaia4spec/)
claims ONLY DR4 classifications/redshifts as catalogue facts with Roman cross-id;
publication form (entry vs follow-up notes referencing PR726/PR763/PR745/PR816)
is the coordinator's decision. Muse Ember 1.1 credit wording per progress-muse
credit instruction; staging script with `if grep ...; then exit 1; fi`
leftover-path test proven by planted bad file in scratch dry-run; offline
validator exit 0; <=95 files, <4 MB. Nothing submitted anywhere; no git.

## Machine rules
1 computing worker; start only while 1-min load <35 (re-checked per launch);
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 set before numpy;
<=~20 GB. Sequential TAP only (<=1 in flight to ESA TAP). Folders ONLY
code/muse_gaia4spec, work/muse_gaia4spec, skydex/muse_gaia4spec.
HANDOFF.md kept current in work/muse_gaia4spec/.

## Amendment A1 (dated 2026-12-13, after TAP inventory/controls PASS and first footprint attempts)
Seen before this amendment: controls C1-C4 PASS (3C273 in qso_candidates
z=0.157 prob_quasar 0.999; M31 cone galaxy rows); TAP_SCHEMA lists all candidate
tables except gaiadr4.astrophysical_parameters (absent, NOT CHECKED).
Full-box BETWEEN joins for galaxy_candidates/qso_candidates timed out at the
TAP sync limit (HTTP 408, 3 tries) in PFAC and COSMOS boxes; the run was killed
by this agent before COSMOS/EDFS completion. Direct-box gum_galaxy (PFAC n=4585),
gum_qso (n=54), grav_lens_redshift (n=188), ap_class (n=8193), vari_agn (n=84)
and COSMOS qso box (n=663) SUCCEEDED and are retained.
Change (query strategy only; no cut/radius/verdict change): A/B/B2 matching uses
per-object 70-arcsec cone queries in galaxy_candidates and qso_candidates
(70 arcsec covers the 1/2-arcsec match discs and both +60-arcsec shifted-control
discs in one cached query). List-C PFAC galaxy/qso footprint uses tiled
0.4-deg-radius cones spaced 0.6 deg (dedup by source_id). COSMOS/EDFS list-C
galaxy/qso rows come from gum direct-box queries plus any completed box/tile
queries; any table/box still failing after cones/tiles is recorded NOT CHECKED
for that box. Verdict criteria unchanged.

## Amendment A2 (dated 2026-12-13, after first 03_match run; no verdict criterion changed)
Seen: A=2 CONFIRM-QSO (pfac_003398 control z=3.054 sep0.013as; prism_022898 z=1.178 sep0.012as),
3 CONTRADICT-STELLAR (ap_class sep<=0.04as, star prob~1), prism_021570 has a grav_lens_redshift
entry at 0.04as (ugc0.374/qsoc1.667) but no galaxy/qso/gum entry. grav_lens_redshift was frozen
as supporting-only, so 021570's frozen verdict stays NO-DR4-ENTRY with the gravlens hit stated
explicitly in the entry/report (not silently counted as confirm). Also fixed: B01 cone filename
mapping (03 used B01_suspect_saturated vs 02b B01) and added apclass_sep to the bundle; rerun
of 03 follows. No radius/class/z criterion changed.
