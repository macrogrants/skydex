# muse_gaiadr4bulgenss RULES -- frozen 2026-12-13T08:24Z (kurn clock), BEFORE any bulge NSS box count or Roman matching

Task: Gaia DR4 NSS ORBITAL tables in the Roman bulge program-1054 footprint x Roman bulge
catalogues. Every in-scope system dispositioned: in/outside Roman footprint union (on-disk
exposure footprints), Roman counterpart mag/colour/saturation-risk/crowding, SIMBAD/Skydex
fresh cones for finalists. Gated Roman anomalies flagged (flux/colour inconsistent with the
Gaia primary for its class/solution_type). Controls: shifted-box NSS counts, footprint
coverage fractions. User priority: UNKNOWN NOVEL objects; catalogue systems are not claimed
as new objects, DR4 classes are quoted as catalogue values only.

Machine/house: agent muse_gaiadr4bulgenss on kurn, project the project root. Folders ONLY
code/muse_gaiadr4bulgenss/, work/muse_gaiadr4bulgenss/, skydex/muse_gaiadr4bulgenss/.
No git/PRs/publishing/submissions. 1 computing worker; start a worker only while 1-min load
<27, start NOTHING at >=32, keep 1 core free; nice -n 19 ionice -c3; env
OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1 set in os.environ
BEFORE numpy/scipy import in every script and in the shell; <=~20 GB/process.
Credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao,
with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis
carried out by Muse Ember 1.1 (AI agent) on the public products". These names never go in any
external request (generic UA sky-gaiadr4bulgenss/1.0).

## Novelty gate (done on disk BEFORE this freeze)
- muse_gaia4nss (work/muse_gaia4nss/RULES.md+HANDOFF.md+code/): scope = deep fields ONLY
  1049/1062/1084 boxes. Grep for 1054/bulge in their RULES/HANDOFF/code: no coverage. Its
  cached TAP inventory (work/muse_gaia4nss/raw: schema_tables_gaiadr4_nss.csv,
  inventory_summary.json, controls logs; bh 126, nss_two_body_orbit 5901111, supp 37603,
  nss_multiple_orbits 16681, nss_masses 4323300, exoplanet 9595; controls PASS incl BH TOP1
  by-id/cone with 1=CONTAINS syntax; gaia_source ref_epoch 2017.5) is REUSED read-only.
  No schema re-query here.
- muse_gaiadr4bulgepm (work/muse_gaiadr4bulgepm/RULES.md+HANDOFF.md+code/): scope =
  gaiadr4.gaia_source RUWE/PM-outlier SCREEN in the 1054 cone (Q1 PMtot>100, Q2 RUWE>2.0,
  Q3 random sample) x Roman bulge2 tiles. Grep nss_two_body_orbit/bh_two_body_orbit/
  nss_multiple_orbits/rvs_two_body_orbit in their RULES/HANDOFF/code: 0 hits -- no
  orbital-table joins, screen only. NOT a duplicate of this orbital-table task.
- muse_gaiadr4nsslmc: LMC cone (80.282573,-69.482153) only, disjoint footprint. Its cached
  inventory for tables absent from the gaia4nss cache (rvs_two_body_orbit 638966 rows,
  21 cols, NO ra/dec; nss_multiple_orbits_supp 1153; nss_masses_supp 34362) is cited
  read-only (work/muse_gaiadr4nsslmc/raw/count_*.csv, schema_columns_*.csv); its Amendment A1
  finding that solution_id is a constant batch identifier in these tables (so nss_masses
  joins by source_id, not solution_id) is adopted from the start, disclosed here.
Conclusion: bulge-cone orbital systems are an unclaimed remainder. If later disk evidence
shows gaia4nss or gaiadr4bulgepm extending to bulge orbital tables, STOP and report duplicate.

## Step-zero seen BEFORE this freeze (Roman/footprint alone; NO NSS counts, NO matching)
00_stepzero.py (2026-12-13, load 15.5): footprint_grid.npz grid ra 1156 x dec 1201,
dra=0.004587 deg, ddec=0.004000 deg, cell area 1.835e-05 deg2. UNION over all 14
filter/epoch layers: 662081/1388356 cells = 0.4769 of grid, area 12.147 deg2,
union ra 264.3321..269.4831, dec -31.2760..-26.8960. Largest layers F062_E3/F184_E3/
F213_E3 654k cells. Roman tile sample (read-only sibling product
work/muse_gaiadr4bulgepm/tables/roman_tiles_sample.parquet, bulge2 tiles): 46957696 rows,
ra 264.3276..269.4865, dec -31.2776..-26.8917. ref_F213 finite frac 0.548, p01=14.94,
median 18.14 (bright end truncated ~15: saturated/tiles_sat sources are NOT in this primary
tile sample); ref_F184 finite 0.475; ref_F062 finite 0.272; ref_F146/F087 finite only in a
minority of tiles (0.086/0.094) -- descriptive only, never gated. nn_d median 0.676 arcsec,
frac nn_d<0.4 = 0.3076 (crowding is common; control rates will quantify false matches).
Colour locus by 1-mag F213 bin (results/colour_locus_by_magbin.csv): c062_213 and c184_213
quantiles (n>=1000 bins gated below); c146/c087 quantiles recorded descriptive.

## Frozen scope (tables/classes IN)
PRIMARY direct box (table ra/dec): gaiadr4.nss_two_body_orbit,
gaiadr4.nss_two_body_orbit_supp, gaiadr4.nss_multiple_orbits,
gaiadr4.nss_multiple_orbits_supp.
BH: gaiadr4.bh_two_body_orbit -- all 126 rows REUSED read-only from the gaia4nss cache
(work/muse_gaia4nss/raw/bh_all.csv), filtered locally to the box/footprint; no re-fetch.
SECONDARY orbital: gaiadr4.rvs_two_body_orbit (no ra/dec) joined server-side to
gaiadr4.gaia_source on the same box strips (gaia ra/dec/pm/ref_epoch/phot_g/bp_rp/parallax).
ANNOTATION joins (by source_id, not a denominator): gaiadr4.nss_masses, gaiadr4.nss_masses_supp
for main-box source_ids (m1/m2/fluxratio/HRD probas); gaiadr4.gaia_source by source_id batches
for main-box union ids (phot_g_mean_mag, bp_rp, parallax, ruwe, ref_epoch, pm fallback).
OUT (inventoried in caches, NOT cone-queried here; stated limitation): nss_acceleration_astro
(+supp), nss_resolved_pair(+supp), nss_non_linear_spectro, nss_vim_fl, nss_multiplicity,
lmc_smc_members, gaia_exoplanet_candidates standalone, rv_combined_orbital_solutions,
rv_constrained_single/multiple_systems, resolved_pair_orbit. Orbital class = table
membership + solution_type/subtype verbatim; overlaps kept, counted per table and union.

## Survey box, footprint, propagation, matching (frozen)
Main box: RA 264.20..269.70, Dec -31.70..-26.70 (footprint-grid bbox 264.3..269.6 /
-31.6..-26.8 padded ~0.1 deg; PM drift over 9.26 yr at 500 mas/yr is 0.0013 deg).
Shifted control box: same RA, Dec -26.70..-21.70 (Dec +5.0 deg, disjoint, equal area).
Box queries in 0.5-deg Dec strips (chunking only, gaia4nss-proven pattern), minimal columns.
Footprint: propagated position's nearest footprint_grid cell centre has union>0 in ANY
layer = IN footprint; else OUTSIDE_FOOTPRINT (counted denominator, no Roman claim).
Propagation: per-row table pmra/pmdec preferred, else gaia_source pm; ref_epoch per source
from gaia_source by-id (fallback 2017.5, counted) to Roman epoch 2026.76 (bulgepm frozen
epoch for the bulge2 tile masters): ra += pmra*dt/3.6e6/cos(dec); dec += pmdec*dt/3.6e6.
Rows lacking pm stay at catalogue position (catalogue tier, counted separately).
Roman reference: bulge2 tile sample read-only (ra,dec,ref_F213/F184/F062/F146/F087,nn_d,
crowd05,tile), KDTree on unit vectors. PRIMARY = nearest Roman row within 0.3 arcsec of the
propagated position (0.3 arcsec frozen as primary because tile density is ~0.3 sources per
arcsec^2; true counterparts with mas-level Gaia errors and ~0.06 arcsec tile matching land
well inside it -- planted control verifies). Nearest Roman distance to 60 arcsec recorded
for every row; 1.0 arcsec recorded as NEARMISS diagnostic, never primary. Both-ways-nearest
(Roman row's nearest Gaia-system position is this source) computed for PRIMARY candidates
and recorded; many-to-one flagged. No rejection on image_flags (tiles carry none here).
Units sanity: PRIMARY separations median must be <<0.3 arcsec; if not, stop and diagnose.

## Roman-anomaly gates (frozen; evaluated on PRIMARY matches unless stated)
offset0 = median(G - ref_F213) over main-box PRIMARY rows with both finite (formula frozen;
value computed in the match run). A-flux: |G - ref_F213 - offset0| > 2.5 mag (Gaia-primary
flux inconsistent with Roman counterpart for its class/solution_type as tabulated).
A-colour: PRIMARY, lo=floor(ref_F213) clamped [12,22], colour c062_213 or c184_213 finite
and locus bin n>=1000 and outside [q05-0.5, q95+0.5] from colour_locus_by_magbin.csv.
A-crowd: matched Roman nn_d < 0.4 arcsec (flag; demotes Tier-1 anomaly, below).
Saturation-risk (descriptive flag, never an anomaly by itself): implied F213 = G-offset0
< 15.0 mag (below the tile sample p01 bright truncation) for any in-footprint row; matched
rows with ref_F213 < 15.5 also flagged bright/saturation-risk. A-sharp: NOT CHECKED --
tile sample carries no sharpness/extent columns (stated).
A-companionflux (informational): masses fluxratio>0.5, or BH fluxratio>0.5, or
g_luminosity_ratio>0. BH verbatim flags confidence_level/refute_reason reported; a refuted
BH candidate is never called a BH.
No anomaly => no inconsistency claim.

## Verdicts (frozen, pre-SIMBAD; SIMBAD/Skydex applied after to finalists)
OUTSIDE_FOOTPRINT (propagated cell union=0).
BH_IN_FOOTPRINT: BH-table row in footprint (matched tier recorded alongside).
ANOMALY_CANDIDATE: in footprint, PRIMARY, both-ways, nn_d>=0.4, ref_F213>=15.5, and
(A-flux or A-colour). ANOMALY_CANDIDATE_CROWDED: same anomaly gates but nn_d<0.4 or not
both-ways (listed separately, never headline candidate).
MATCHED_UNREMARKABLE: PRIMARY, no anomaly gate fired.
NEARMISS_1AS: no PRIMARY, nearest Roman <=1.0 arcsec.
UNMATCHED_IN_FOOTPRINT: no PRIMARY, nearest >1.0 arcsec (or none <60 arcsec), cell covered.
Every main-box row gets exactly one verdict; overlaps across tables kept (rows) and union
(unique sources) both counted. Post-SIMBAD: KNOWN-SIMBAD overrides anomaly/matched verdicts
for fresh-checked finalists with a SIMBAD hit <2 arcsec; checked anomalies with no hit keep
ANOMALY_CANDIDATE; unchecked anomalies (cap/order below) become ANOMALY_UNCHECKED.
Skydex index hit <2 arcsec (local match.py --csv over ALL in-footprint unique sources,
index VERSION line recorded) flagged SKYDEX_HIT and demotes novelty wording; row stays.

## Finalists + fresh checks (frozen order and cap)
Fresh SIMBAD TAP cones (2 arcsec, canary-verified, generic UA, cached ADQL+CSV) for at most
60 unique sources ranked: (1) BH_IN_FOOTPRINT, (2) ANOMALY_CANDIDATE then
ANOMALY_CANDIDATE_CROWDED (more anomaly gates first, then brightest G), (3) UNMATCHED/
NEARMISS with A-companionflux, (4) brightest-G PRIMARY MATCHED_UNREMARKABLE. Remaining
in-footprint sources: SIMBAD not fresh-checked (stated per-table, not per-object silent).
NED: not queried in this task -- NOT CHECKED with that reason.
Skydex: local index check (above) is separate and covers all in-footprint sources.
Latent/persistence test: INAPPLICABLE as frozen -- tile masters pool many exposures/filters
(bulgepm premise); no claim rests on a single exposure or visit. Pixel stamps: not done;
this is a catalogue-level measurement and no claim rests on pixels.

## Controls (frozen)
Shifted-box (+5.0 deg Dec) TAP counts per table + their match counts at the same 0.3 arcsec.
Position-shift matches: main in-footprint propagated positions shifted +-60 arcsec RA
(cos(dec)-corrected) and +-60 arcsec Dec (4 shifts), re-matched at 0.3 arcsec: real vs each.
CONTROL30: +30 arcsec Dec offset match count. Planted synthetic: a fake DR4 row back-
propagated from a known Roman tile row with pm (10,-5) mas/yr, ref 2017.5, must recover
<0.3 arcsec through the same propagate+match code (labelled SYNTH, excluded from results).
Canaries BEFORE cone/box queries: BH TOP1 (from gaia4nss cache bh_all/top5b) by source_id
and 1=CONTAINS cone must return n>=1 (own queries, cached). Coverage fractions: union cell
fraction (step-zero 0.4769), per-table fraction of main-box propagated rows in footprint,
and tile-sample extent vs union bbox. TAP failures recorded UNAVAILABLE per strip/cell;
rows never fabricated; a failed strip is NOT CHECKED for that table/strip, stated.

## Queries (frozen discipline)
ESA Gaia TAP sync https://gea.esac.esa.int/tap-server/tap/sync, generic UA
sky-gaiadr4bulgenss/1.0, 1 concurrent request, timeout 180 s/attempt for box strips
(120 s for by-id/small), max 3 attempts, backoff 5/10/15 s on any failure incl 408/503.
Cache ADQL+CSV+log per query in work/muse_gaiadr4bulgenss/raw/. Minimal columns (drop
correlations blobs). SIMBAD TAP likewise (timeout 120 s, 2 tries, canary Abell 3128 cone).

## Figures (frozen set; every figure viewed before drafting)
Single 3-panel PNG: (left) sky map -- footprint union cells (decimated) + main-box systems
coloured by verdict; (centre) main-box vs shifted-box row counts per table; (right)
G vs ref_F213 for PRIMARY matches with offset0 line, anomaly-flagged points marked, plus
colour-locus reference band if legible. Empty/blank figure = failure: regenerate or drop
with reason stated.

## Drafting / staging (frozen)
Draft ONLY in skydex/muse_gaiadr4bulgenss/. Entry leads with per-system verdicts (unknowns
table), then counts/controls. claim:/reproduce: naming ALL staged files incl. query caches
(manifest in tables.txt) and figures.figure. Limits <=95 files, <4 MB total, <=500 KB/file,
<=150 KB/image; staging script fails on any breach and includes the leftover-path test as
if-grep-then-exit (never "! grep" under set -e), proven with a planted bad file in a scratch
dry run. Offline validator (skydex_repo/scripts/check_finding.py --offline) exit 0, logged.
short_description <=120 chars. No git/PR/publishing by this agent.

## Amendments
(none yet at freeze. Amendments are dated, state what was seen, and claim "no cone count /
no matching seen" only if true.)

## Amendment A1 -- 2026-12-13 (RVS query mechanics; direct-box counts seen, NO Roman matching yet)
Seen: direct box strips for nss_two_body_orbit (main 7549 / shifted 5800), _supp (104/48),
nss_multiple_orbits (7/16), _supp (0/2) all completed OK. The server-side rvs JOIN gaia_source
box strips returned HTTP 408 "Job timeout/aborted" on the first three main strips
(dec -31.70, -31.20, -30.70) x 3 attempts each (~180 s timeouts); 02_tap_box.py was killed
there rather than burning ~100 min on 20 doomed strips. No RVS row and no Roman match had
been seen when this amendment was written.
Amendment (mechanism only, scope/gates unchanged): rvs_two_body_orbit is fetched by
source_id IN (union of direct-box source_ids, plus BH-in-box ids for main), separately for
main and shifted boxes (02c_tap_rvs_byid.py, batches of 200, cached). Positions/G/BP-RP/
parallax/ref_epoch for those rows are filled in 03 from the gaia_source by-id map (02b now
also fetches shifted-box ids for gaia_source; masses remain main-box only). Limitation
stated everywhere: RVS systems whose source_id is in NO direct orbital table are NOT
CHECKED in this task; the rvs denominator is the by-source_id overlap count, not a box
census. Direct-box counts above are the frozen survey counts for the other tables.
