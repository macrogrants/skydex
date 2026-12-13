# muse_bulgecolvar RULES -- frozen BEFORE any delta-colour selection

Date frozen: 2026-12-13 22:24 UTC (kurn clock).
Written after novelty check and audit only (code/muse_bulgecolvar/00_audit.py
-> work/muse_bulgecolvar/audit.txt + results/audit_*.csv: exposure
epoch x filter counts, on-disk catalogue completeness, per-filter-epoch
tile measurement counts, and split-half (ra-rb) repeat scatter by
reference-magnitude bin). No per-source colour, delta-colour, or survivor
statistic had been computed at freeze time. Later changes only by dated
amendment with reason; no amendment may loosen a gate after seeing passers.

## Novelty gate (checked first, 2026-12-13) -- PASS, boundaries flagged
- muse_deepcolvar (PR1356): cross-epoch delta-colour census in deep fields
  1049/1062/1084 only (f062-f158, f184-f158). This task is program 1054
  (bulge) and does not recount those fields.
- muse_kepcolvar: Kepler-tile remainder is the program-1043 overlap sub-tile
  only because 1087 is single-filter (F146), so no delta-colour is possible
  there. This task is the bulge program-1054 multi-filter-epoch remainder:
  SEP core = E1 (2026-09-15/16) + E2 (2026-09-29/30), filters F087/F146/F213
  over a small core (6-7 pointings, ~1.61 deg2 in bulge2 map_filter_epoch).
  OCT wide = E3 (2026-10-07/08) + E5 (2026-10-19/20), filters F062/F184/F213
  over the wide mosaic (E3 84 exposures/filter, ~10.47 deg2; E5 28/filter,
  ~7.48 deg2, one exposure per pointing).
- E4 (2026-10-12) filters F106/F129/F158 occur on E4 only (84 each): no
  cross-epoch colour exists for them. Stated limitation; not searched.
- Mixed-pair colours across SEP/OCT epochs (e.g. F146-F213 at E2 vs
  F184-F213 at E3) are not a single colour; not searched.
- Earlier bulge chromatic work (code/bulge/12_multiband.py,
  26_chromatic_control.py) measured F146-vs-F213 change ratios for one
  microlensing-candidate field and catalogued variables, not a bulge-wide
  frozen delta-colour census. muse_zpdrift (within-visit ensemble drift,
  max 0.0188 mag) and muse_photrepeat / muse_zpconsist set the systematics
  floors this search must exceed; none selects per-source bulge colour
  changes between nights.

## Audit facts that fix the design (counts/scatter only, pre-freeze)
- OCT E5: n>=2 tile measurements = 0 for every filter (E5 is a single
  exposure per pointing). A >=2-per-epoch rule would make the OCT
  denominator exactly zero by construction, so OCT usable = n>=1 (below).
  Pair completeness (n>=1 both filters, both epochs): F184-F213 11,004,857
  tile-rows; F062-F213 3,779,272; F062-F184 3,358,816. Primary OCT pair =
  F184-F213 (best completeness; F062 match quality is far worse in the
  bulge2 quality table, match_frac 0.33 vs 0.90). Secondary OCT pairs are
  diagnostics only.
- SEP pair completeness (n>=1): F146-F213 431,477; F087-F213 701,765.
  Primary SEP pair = F146-F213 (longest wavelength leverage; the pair of
  the earlier bulge chromatic work). F087 colours are diagnostics only.
- E1 quality: _0001 exposures are mostly unusable (bulge2 quality_units:
  F146 E1 _0001 median sig17 0.464, 539/540 units unusable; F213/F087
  _0001 likewise degraded), _0002 exposures are degraded but far better.
  Tile split-halves for E1 (even-rank = _0001 trailed exposures) show this
  directly: F213 E1 ra-rb median +0.48 mag at ref 15-17 with k_half 9.34;
  F087 E1 faint bins k_half up to 61. F146 E1 (light-curve matrices, which
  already exclude trailed exposures) halves agree (median |d| < 0.006,
  k <= 1.5). Design consequence (frozen): SEP E1 F213 epoch value = tile
  odd-half rb (the _0002 second exposures), with its s_ scaled by sqrt(2)
  for the half sample; SEP E1 F146 uses the combined tile value.

## Question (frozen)
Which Roman point-like sources in program 1054, in the SEP core (E1-E2)
or the OCT wide mosaic (E3-E5), have a primary-filter colour that changes
between the two epochs by far more than the measured repeatability and
systematics floors, survive pixel checks in both filters at both epochs,
and are not explained by a Gaia DR4 variable or a SIMBAD counterpart?
Headline is an UNKNOWN-OBJECTS table (measured quantities only, no
physical class claim).

## Samples (frozen, on-disk only, no bucket downloads for catalogue stage)
- Source: work/bulge2/tiles/*.npz (read-only reuse). Per tile-row:
  ref_<filt> (zero-point-corrected reference magnitude), r_<filt>_<ep>
  (residual vs that reference), s_<filt>_<ep> (tile empirical epoch error),
  n_<filt>_<ep>, ra_/rb_ split halves, nn_d. Epoch magnitude =
  ref + r (SEP E1 F213: ref + rb). Master list is bulge2's F213-based
  master (E3/E2/E5 good epochs; E1 never adds entries) -- stated limit.
- SEP: C = mag(F146)-mag(F213), epochs E1,E2. Usable epoch requires
  n>=1 in each primary filter, finite s_, and (E1 F213) finite rb.
- OCT: C = mag(F184)-mag(F213), epochs E3,E5. Usable epoch requires
  n>=1 in each primary filter and finite s_ (E5 maximum is 1 by
  construction, audit fact above).

## Error model (frozen; floors measured in audit before freeze)
Split-half repeat scatter (audit): for each (filter, epoch, ref-mag bin),
robust sigma of (ra-rb) divided by median 2*s_epoch = k_half. Frozen k =
max over GOOD epochs, floored at 1.0 (F213 E1 / F087 E1 excluded as
contaminated halves, replaced by the rb design above):
  F146: 15-17:1.50 17-18:1.40 18-19:1.31 19-20:1.31 20-21:1.15 21-22:1.14 22-24:1.27
  F213: 15-17:1.14 17-18:1.17 18-19:1.62 19-20:2.09 20-21:2.85 21-22:3.37 (22+: 3.37 carried)
  F184: 15-17:1.00 17-18:1.17 18-19:1.59 19-20:1.88 20-21:2.06 21-22:2.48 22-24:3.22
Bins with no good-epoch measurement take the nearest measured bin's k.
Per epoch-filter: sigma_ef = sqrt((k(refmag)*s_ef)^2 + 0.025^2), with
s_ef multiplied by sqrt(2) for the SEP E1 F213 rb half-sample. The 0.025 mag
floor exceeds the zpdrift within-visit drift bound (0.0188 mag) and
zpconsist colour offsets (<0.02 mag); not tuned on survivors.
C_e = magA,e - magB,e; sigma_C,e = sqrt(sigma_A^2+sigma_B^2);
D = |C_ep1 - C_ep0| (two epochs per sub-sample); S = D/sigma_D,
sigma_D = sqrt(sigma_C0^2+sigma_C1^2).

## Frozen catalogue screen (ALL required for a screen passer)
1. Both epochs usable (above);
2. ref mag in EACH primary filter within [15.0, 22.0];
3. nn_d >= 1.5 arcsec;
4. every epoch sigma_C <= 0.12 mag;
5. D >= 0.35 mag (about 18x the 0.0188-mag zpdrift floor);
6. S >= 6.
Record per passer: per-epoch colours/sigmas/mags/n, D, S, ref mags, nn_d,
tile/row identity, split halves. Nothing below the screen is promoted;
near-misses are sensitivity context only.

## Controls and injections (frozen; per subfield, reported regardless)
1. Mag-bin scramble: within each subfield and 0.5-mag bin of refA, permute
   per-source colour vectors among eligible sources (seed 20261213,
   5 realisations), recount screen passers with source sigmas.
1b. Wrong-star: within each bin, replace each source's filter-B epoch mags
   with a seeded random other source's, recompute D/S with original
   sigmas, 5 realisations.
2. Split-half diagnostic (vetting): tile ra_/rb_ halves give D_a, D_b per
   finalist (signed ep0->ep1); recorded, not a gate. (For SEP E1 F213 the
   a-half is the trailed half by construction -- stated, expected to
   disagree; the pixel gate at the rb representative decides.)
3. Catalogue injections: 1000 trials per subfield (seed 20261213): random
   eligible source, add Delta_inj to magA in the FIRST epoch only,
   Delta_inj in {0.30,0.50,0.80}; recovery = fraction passing the frozen
   screen, per subfield x Delta. Screen efficiency only, not pixel.
4. Planted staging proof: scratch staged tree with a planted local-path
   string and a planted oversize file must make the staging script exit
   non-zero.

## Pixel vetting (frozen; capped at 24 finalists by S descending)
Finalists = screen passers ranked by S descending, capped at 24 total.
Representative exposure per (epoch, filter) = highest-S/N clean detection
(sn>=10, psf_flags==0, edge 30-4058 px, not saturated image_flags bit2)
from on-disk compact catalogues (work/bulge/cat, work/bulge2/cat; F146
from work/bulge/lc matrices via their affines). Fetch that detector L2
*_cal.asdf by ranged reads only (calio copied from muse_deepcolvar;
nothing retained). Aperture photometry r=4 px, background = median border
of 25x25 px stamp (r=2 px also recorded). Pixel PASS iff ALL:
  a. aperture flux > 0 in all 4 (epoch x filter) representatives;
  b. sign of pixel delta-colour (hi-lo) matches catalogue;
  c. |delta C_pix| >= 0.50*|delta C_cat| AND >= 0.15 mag;
  d. centroid (positive-part first moment, r=4 box) offset between epochs
     < 0.33 arcsec in each filter;
  e. neighbour guard: no other catalogue detection within 1.5 arcsec in
     any representative exposure (per-exposure form);
  f. latent test: same detector in the 2 preceding program-1054 exposures
     (mjd order, any filter): brightest source within 6 px of the candidate
     pixel; est_latent = 1.2e-4*F_back1 + 0.19*1.2e-4*F_back2; FAIL iff
     est_latent >= 20% of that filter's aperture deviation between epochs.
     Cross-programme predecessors NOT checked (stated limitation).
Save 25x25 stamps (npz) and a montage PNG per finalist (2 epochs x
2 filters); VIEW every montage; anomalies override an automated PASS.

## Disposition (frozen)
For every pixel PASS (recorded for every finalist):
1. Skydex match.py cone 5 arcsec (existing index, no rebuild).
2. Gaia DR4 vari cones: fresh ESA TAP (gaiadr4.vari_summary JOIN
   gaiadr4.gaia_source), 5-arcsec cone, sequential, generic UA. Controls
   first: Sirius-field gaia_source cone (101.287,-16.716, 0.1 deg) and
   M13-field vari_summary cone (250.42,36.46, 0.1 deg) must return rows;
   failure = NOT CHECKED. Propagate pmra/pmdec ref_epoch -> program-1054
   median epoch MJD; propagated match <1 arcsec = DR4-variable disposition.
3. SIMBAD cones: Harvard SIMBAD TAP, 60-arcsec TOP 50, Sirius control must
   include alf CMa; failure = NOT CHECKED. Hit <2 arcsec = counterpart;
   wider hits are field neighbours (stated).
UNKNOWN = pixel PASS + no Skydex hit <5 arcsec + no DR4 vari propagated
match <1 arcsec + no SIMBAD counterpart <2 arcsec. UNKNOWN-OBJECTS table
lists exactly those, measured quantities only. No class claim.

## Draft, staging, credit (frozen)
Draft entry only for UNKNOWN objects (confirmed new finding), else a
limits/measurement entry; local staging only, no git/PR/publishing.
House credit EXACTLY:
  discoverer "@pmcao, Anna Cao, Alex Cao"
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
Staging: <=95 files, <4 MB total, <=500 KB per file, <=150 KB per image;
staging script fails if any limit exceeded; leftover-path test as
if-grep-then-exit-1 (never "! grep" under set -e); offline validator
(check_finding.py --offline on scratch repo) exit 0. claim:/reproduce:/
images complete. HANDOFF.md kept current in work/muse_bulgecolvar/.

## Resource rule (frozen; task-brief gates override AGENTS_COMMON)
1 computing worker; nice -n 19 ionice -c3; thread vars = 1 in shell AND
script tops before numpy; start a worker only while 1-min load < 40,
never start at >= 48; own folders only (code/muse_bulgecolvar/,
work/muse_bulgecolvar/, skydex/muse_bulgecolvar/); read-only reuse of
other agents' on-disk products; read-only public queries; no git.

## Amendments
(none at freeze time)

## Amendment A1 (2026-12-13 22:26 UTC, before any passer computed)
Pixel representative exposures for SEP E1 are restricted to _0002-suffix
exposures in both filters, matching the frozen rb (odd-half) epoch value;
trailed _0001 exposures are not eligible representatives. No gate changes.

## Amendment A2 (2026-12-13, technical fix only)
03_pixel.py rep search: candidate (exp,det) units prefiltered by bulge2
units-table footprint polygons instead of opening every catalogue file.
First launch was killed during the rep search before any representative
or verdict was produced (disk-bound file opens); no gate changes.

## Amendment A3 (2026-12-13, disposition retry only)
Gaia DR4 cones that returned HTTP 503 in 04_disposition.py are retried in
04b_gaia_retry.py with a two-step query (gaia_source cone, then
vari_summary by source_id), up to 4 attempts with back-off. Same 5-arcsec
cone, propagation and <1-arcsec match definition; rows that still fail
keep their FAILED status verbatim. Pre-retry disposition table is saved.
