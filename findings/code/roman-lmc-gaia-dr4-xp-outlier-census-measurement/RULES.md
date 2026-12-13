# muse_gaiadr4lmcxp RULES - FROZEN 2026-12-13T06:28Z BEFORE outlier selection / cone XP counts

Topic: Gaia DR4 XP spectral outliers in the Roman LMC 1018/1006 footprint x Roman.
Select XP outliers vs the XP stellar locus in the cone, cross-match Roman
(mag/colour/tier incl. saturation), disposition vs OGLE/VMC/SIMBAD on disk +
fresh SIMBAD cones for finalists. Headline: UNKNOWN-OBJECTS table with
per-object verdicts. No class claim beyond the XP+Roman gates frozen here:
channel names below are descriptive XP-gate labels, never proven spectral types
(no Be/carbon/galaxy claim from these gates alone).
Own folders ONLY: code/muse_gaiadr4lmcxp/, work/muse_gaiadr4lmcxp/,
skydex/muse_gaiadr4lmcxp/. No git/PRs/publishing/submissions.
1 worker, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads=1 in shell and
os.environ before numpy import in every script. Start a worker only while
1-min load <27; never start anything at load >=32. Check load before each run.

## Novelty / remainder check (done first, on disk, before any LMC XP count)
- muse_gaia4xp (RULES frozen 2026-12-13 05:38 UTC, code/muse_gaia4xp, HANDOFF in
  work/muse_gaia4xp): DR4 XP/BP-RP stellar classification (WD/subdwarf/giant/dwarf
  proxy classes) of bright Roman point sources in DEEP FIELDS 1049/1062/1084 only.
  No 1018, no 1006, no LMC cone, no LMC locus, no OGLE/VMC disposition.
  VERDICT: does NOT cover the LMC cone. This task proceeds as the LMC remainder.
- muse_gaiadr4varlmc (COMPLETE 2026-12-13): DR4 vari_* tables x Roman LMC
  1018/1006 (RR/Cepheid recovery + unexplained variables). Uses gaia_source
  bp_rp only for propagation/context; no ap_xp/xp_summary/ap_class XP tables,
  no XP locus, no spectral-outlier channel. NOT this scope.
- muse_gaiadr4lmcpm (in progress): DR4 PM outliers x LMC (bulk motion). No XP
  tables/channels. muse_lmcrgb/lmcvar/lmcceph (Roman CMD/variability products)
  are reused READ-ONLY as parents/disposition catalogues, never edited.
- Per-source XP coefficient/spectrum tables: gaia4xp TAP_SCHEMA inventory on
  disk (work/muse_gaia4xp/cols_gaiadr4_*.txt) shows NO per-source XP mean
  spectrum table in gaiadr4 TAP (no gaiadr4.xp_*_mean_spectrum; oa/uca neuron
  tables are SOM prototypes, no source_id). Outliers below are therefore
  defined from the per-source XP-derived fields that ARE present (next section),
  and this limitation is stated in every output. Script 01 re-runs its OWN
  TAP_SCHEMA inventory + canaries before trusting that statement.

## XP-derived fields available per source (definition basis, seen in inventory, not in LMC data)
- gaiadr4.ap_xp: teff_gspphot/logg_gspphot/mh_gspphot/feh_gspphot (+bounds),
  libname_gspphot, teff_espucd, youthindex_espucd, spectraltype_espels,
  ew_espels_halpha + ew_espels_halpha_probability (ESP-ELS Halpha emission
  probability from the XP/RP spectrum).
- gaiadr4.xp_summary: bp/rp_n_transits, bp/rp_chi_squared, bp/rp_standard_deviation,
  n_relevant_bases, relative_shrinking, contaminated/blended/deblended/reconstructed
  transit counts.
- gaiadr4.ap_class: DSC combmod/specmod/allosmod star/galaxy/quasar probabilities,
  classlabel_dsc_joint, classlabel_oa + neuron_oa_dist +
  neuron_oa_dist_percentile_rank (distance of the source XP spectrum from its OA
  SOM neuron prototype, percentile within that neuron), classlabel_uca +
  neuron_uca_dist.
- gaiadr4.gaia_source: ra/dec/ref_epoch/pmra/pmdec(/errors), parallax(/error),
  phot_g/bp/rp_mean_mag, bp_rp, ruwe.
No XP coefficient vector is claimed or reconstructed.

## Footprint + Roman parent (frozen; recipe from on-disk lmcrgb/lmcpm step-zero)
Centre (80.2826,-69.4822) = median of common-valid Roman matched_all rows
(work/muse_lmcrgb/matched_all.parquet, read-only; script 00 recomputes counts,
centre and decim10 convex hull in projected coords, saves hull in own results).
Valid = common AND n1>=150 AND n2>=450. Hull area/max-radius reported by 00.
Roman parents (frozen, identical recipe in 03): parentS = valid + finite
m_f106/m_f129/m_f158 + sn>=10 in F106/F129/F158 + 0.35<=sharp<=1.10;
parentP = parentS + sat1<=0.2 AND sat2<=0.2 + 18<=m_f158<=23.
Bright-end saturation in 1018 is stated per object via tier+sat1/sat2.

## Gaia DR4 queries (frozen; 01 inventory/canaries, then 02 cones; cached, sequential)
Service ESA Gaia TAP sync, generic UA sky-gaiadr4lmcxp/1.0, POST sync CSV,
timeout 180 s, MAXREC=500000, max 3 attempts with backoff sleeps 3,6,9 s.
Every ADQL saved (<name>.adql.txt) and every CSV cached in own raw/; cached
files reused, never re-queried. A response with exactly 500000 rows at MAXREC
is marked TRUNCATED/FAILED (not used silently).

01 FIRST (stop if any canary fails; empties then NOT trusted):
 C-A TAP_SCHEMA.tables gaiadr4 list contains gaia_source, ap_xp, xp_summary, ap_class.
 C-B TAP_SCHEMA.columns for the 4 tables contain every frozen column below.
 C-C Must-return by source_id: gaiadr4xp control sid 3836258810193119360 returns
     >=1 row in EACH of ap_xp, xp_summary, ap_class with finite teff_gspphot.
 C-D Barnard cone (r=0.02 deg at 269.454,4.734) returns a row PMtot>1000 mas/yr in
     gaiadr4.gaia_source (pattern copied from on-disk gaiadr4lmcpm 01).
 C-E LMC-centre join count: JOIN cone r=0.10 deg at centre returns >=500 rows
     (proves the JOIN+CONTAINS syntax on the LMC cone itself).

02 MAIN + CONTROL cones (frozen retrieval):
 JOIN gaiadr4.gaia_source gs JOIN gaiadr4.ap_xp ax ON gs.source_id=ax.source_id
 JOIN gaiadr4.xp_summary xs ON ... JOIN gaiadr4.ap_class ac ON ... (INNER joins =
 XP-present sample; stated magnitude-limited, XP exists only above Gaia limits)
 WHERE 1=CONTAINS(POINT(ICRS,gs.ra,gs.dec),CIRCLE(ICRS,tile_ra,tile_dec,0.24))
 Tiles: projected grid spacing 0.30 deg in x=(ra-ra_c)cos(dec_c), y=dec-dec_c over
 [-0.60,0.60]x[-0.60,0.60] (5x5), tile centre converted back to ra/dec.
 Main centre (80.2826,-69.4822). Control centre (80.2826,-68.1822) (+1.30 deg Dec).
 Columns (frozen): gs.source_id,gs.ra,gs.dec,gs.ref_epoch,gs.pmra,gs.pmdec,
 gs.pmra_error,gs.pmdec_error,gs.parallax,gs.parallax_error,gs.phot_g_mean_mag,
 gs.phot_bp_mean_mag,gs.phot_rp_mean_mag,gs.bp_rp,gs.ruwe,
 ax.teff_gspphot,ax.logg_gspphot,ax.mh_gspphot,ax.feh_gspphot,ax.libname_gspphot,
 ax.teff_espucd,ax.youthindex_espucd,ax.spectraltype_espels,ax.ew_espels_halpha,
 ax.ew_espels_halpha_probability,ax.flags_espels_halpha,
 xs.bp_n_transits,xs.rp_n_transits,xs.bp_chi_squared,xs.rp_chi_squared,
 xs.bp_standard_deviation,xs.rp_standard_deviation,xs.bp_n_relevant_bases,
 xs.rp_n_relevant_bases,xs.bp_relative_shrinking,xs.rp_relative_shrinking,
 xs.bp_n_contaminated_transits,xs.rp_n_contaminated_transits,
 xs.bp_n_blended_transits,xs.rp_n_blended_transits,
 ac.classprob_dsc_combmod_star,ac.classprob_dsc_combmod_galaxy,
 ac.classprob_dsc_combmod_quasar,ac.classprob_dsc_specmod_star,
 ac.classprob_dsc_specmod_galaxy,ac.classprob_dsc_specmod_quasar,
 ac.classlabel_dsc_joint,ac.classlabel_oa,ac.neuron_oa_dist,
 ac.neuron_oa_dist_percentile_rank,ac.classlabel_uca,ac.neuron_uca_dist.
 If a tile fails after retries it is logged FAILED; script 03 reports the
 tile coverage (tiles OK / tiles attempted, deduped rows) and any headline
 scope is limited to retrieved tiles (gap stated, never silently filled).
 AMENDMENT RULE (retrieval only): if the JOIN form fails the C-E canary after
 retries, 02 falls back (dated amendment appended BEFORE main tiles) to:
 gaia_source cone tiles (same grid/columns, G<=21.5) then ap_xp/xp_summary/
 ap_class fetched by source_id IN-lists of 200 (pattern from muse_gaia4xp 06).
 That swap changes retrieval only, never a cut below.

## Propagation, hull, locus sample (frozen)
Propagate per-source ref_epoch (fallback median finite ref_epoch, recorded) to
2026.91 with finite PMs (ra += pmra*dt/(3.6e6 cos dec)); no-PM rows keep
catalogue position, counted, excluded from Roman <=0.3as matching verdicts
(they can be locus/G-context only). In-hull = propagated position inside the
00 hull (matplotlib Path, projected coords).
Bulk locus sample Bxp: in-hull MAIN cone AND finite teff_gspphot,logg_gspphot,
bp_rp,phot_g_mean_mag AND bp_n_transits>=3 AND rp_n_transits>=3.
Counts at every Bxp cut reported. Locus scatter is measured FROM Bxp (formulae
below); control-cone channels reuse the MAIN-bulk medians/scatters/thresholds.

## Outlier channels (FROZEN numbers/formulae; finalist = QXP in-hull source in >=1 channel)
QXP (per-source quality, required for finalist): in Bxp AND finite
bp_chi_squared>0 AND rp_chi_squared>0 AND finite ew_espels_halpha_probability
OR finite neuron_oa_dist_percentile_rank (channel-specific fields checked per channel).
Blend quality flag (not a channel): blendfrac_bp = (bp_n_contaminated+bp_n_blended)/
max(bp_n_transits,1), same RP; poor if either >0.5 (used in verdicts).
 1 EMIT (emission-like XP): ew_espels_halpha_probability>=0.80.
 2 OA_OUT (far from OA SOM XP prototype): neuron_oa_dist_percentile_rank>=99.
 3 LOCUS_TEFF: bp_rp bins width 0.25 over [-1.0,4.5]; per bin with n_Bxp>=200,
    med and robust scatter s=1.4826*MAD of log10(teff_gspphot), s floored at 0.03;
    z=|log10(teff)-med|/s; channel iff z>5 and the source bin has n_Bxp>=200.
 4 FIT_POOR: log10(bp_chi_squared) AND log10(rp_chi_squared) each
    > bulk_median + 4*bulk_robust_scatter (bulk = Bxp; each scatter floored 0.10).
 5 VERYRED: bp_rp>=2.75 (very-red continuum tail; NOT a carbon claim).
 6 DSC_NONSTAR: classprob_dsc_combmod_galaxy>=0.80 OR
    classprob_dsc_combmod_quasar>=0.80.
Context tallies (not finalist-defining): per-channel counts main-hull and
control cone; n_channels distribution; counts if OA_OUT threshold were >=98
or FIT_POOR 5-sigma (diagnostic only, stated, never used for verdicts).

## Roman cross-match + tiers (frozen)
Nearest Roman matched_all row to the PROPAGATED position (unit-sphere KDTree),
match <=0.3 arcsec (primary, per on-disk DR3 audit median 0.037as propagated).
Record det,m_f158,mean1018,m_f106,m_f129,m_f062,c106_158,c129_158,c062_158,
sat1,sat2,sn_f158,sharp,ext,nn,n1,n2,parentS/parentP. TierP = matched row in
parentP; TierS = in parentS not parentP; None = unmatched or not parentS.
Latent/persistence: verdicts rest on Gaia XP + multi-epoch Roman catalogue
medians (n1>=150,n2>=450 for TierP/S), not a single visit; latent test stated
inapplicable to TierP/S matches (on-disk lmcpm/lmcvar precedent). Unmatched
finalists are catalogue-level only. No L2 pixel claim is made.

## Disposition + verdicts (frozen, applied mechanically to EVERY finalist)
ext_all (work/lmcvar/ext/ext_all.parquet, read-only; cats incl. OGLE3/OGLE4/
EROS2/MACHO/VMC/VSX/SIMBAD): nearest row within 2.0 arcsec of PROPAGATED and
separately of CATALOGUE position (both reported).
Fresh SIMBAD TAP cones (2 arcsec; endpoint/pattern copied from on-disk
muse_gaiadr4varlmc 04 = code/lmcvar/24_zz_known.py; canary on an on-disk
ext_all SIMBAD row must pass first, else all fresh SIMBAD = NOT_CHECKED):
run for the top-60 finalists ranked (n_channels desc, Roman TierP before TierS
before None, G asc, source_id asc).
VERDICTS:
 - unknown candidate: finalist AND NOT DSC_NONSTAR-only (i.e. has a channel in
   1-5) AND NOT (ap_class present with combmod galaxy>=0.5 or quasar>=0.5 as the
   only support) AND Roman TierP or TierS AND blendfrac<=0.5 both cameras (or
   missing blend counts stated) AND no ext_all <2as at either position AND
   (fresh SIMBAD checked, no hit). Tier stated per object.
 - unknown candidate (SIMBAD pending): same gates but outside top-60 fresh-
   SIMBAD shortlist (wording always carries the pending qualifier).
 - known-match: ext_all <2as at either position, or fresh SIMBAD hit (named).
 - control-consistent: every other finalist (DSC_NONSTAR-only or combmod
   nonstar>=0.5, blendfrac>0.5, TierNone/no Roman counterpart, SIMBAD
   NOT_CHECKED inside top-60, or SIMBAD hit). Failing reason per object.
Ranking in tables: unknown candidates first (n_channels desc, TierP first,
G asc), then SIMBAD-pending, known-match, control-consistent (same order).
No object is claimed discovered/new; unknown candidate = passes these gates.

## Controls (frozen)
 1 Shifted-cone outlier rates: control cone through the identical QXP+channel
    gates with MAIN-bulk locus/fit thresholds; channel counts + finalist rate
    per 10k QXP-comparable sources, main-hull vs control. Control sources are
    NOT hull-filtered (stated); denominators are QXP counts in each cone.
 2 Shifted Roman matching: propagated positions +10as RA and +10as Dec
    separately, <=0.3as identical matching; matched fraction for finalists and
    for all in-hull QXP sources, real vs shifted.
 3 Locus scatter check: per-bin med/scatter/n for LOCUS_TEFF bins + bulk
    FIT_POOR medians/scatters reported; z/chi quantiles of Bxp (tail excess
    reported, not hidden).
 4 Saturation tiers: finalist counts by TierP/TierS/None and by sat1/sat2 bins.
No injection: catalogue-level XP cross-correlation with the controls above
(stated limitation).

## Figures, tables, draft (frozen)
Figures (PNG, viewed before final report): (a) XP locus plane bp_rp vs
log10(teff) for Bxp with finalists marked per channel; (b) funnel/counts
main vs control per channel; (c) OA percentile / FIT_POOR diagnostic plane or
Roman colour-mag plane for finalists with tiers. Regenerate-from-tables only.
Headline UNKNOWN-OBJECTS table (results + entry): per finalist - source_id,
ra/dec catalogue+propagated, G/BP/RP/bp_rp, teff/logg, channels+n_channels,
ew_halpha_prob, OA percentile, chi2 bp/rp, combmod probs, Roman tier/mags/
colours/sat/det or nearest-valid distance, ext disposition, fresh SIMBAD,
verdict+reason. Bulk row dumps stay in work/; entry bundles the finalist table.
Entry id: roman-lmc-gaia-dr4-xp-outlier-census-measurement
Credit EXACTLY:
 discoverer "@pmcao, Anna Cao, Alex Cao"
 found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
 measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
claim:/reproduce: blocks name ALL staged files incl. query caches (ADQL+logs
bundled as text) and figures. Stage limits enforced by the stage script
(fail if exceeded): <=95 files, <4MB total, <=500KB/file, <=150KB/image.
Leftover-path test: if-grep form (never ! grep under set -e), proven by a
planted bad file in a scratch dry run (rc=1) then clean run rc=0.
Offline validator exit 0 recorded (coordinator runs live validator).
HANDOFF.md in work/muse_gaiadr4lmcxp/ kept current throughout.

Amendments: dated entries appended below this line; none at freeze time.

## Amendment A1 (2026-12-13T06:32Z, retrieval only, BEFORE any main XP tile; triggered by canary evidence)
01 CANARY-E (4-table JOIN, LMC centre r=0.10 deg COUNT) returned HTTP 408
"Job timeout/aborted" on attempts 1-2 (06:30:11Z, 06:31:16Z in raw/query_log.txt);
the JOIN+CONTAINS form is therefore untrusted/too heavy for this dense cone, as
pre-authorised in the frozen AMENDMENT RULE above. Fallback retrieval (no cut,
channel, sample or verdict change):
- gaia_source cone tiles (same 0.30-deg grid, radius 0.24 deg) with an added
  retrieval prefilter phot_g_mean_mag<=21.5 AND bp_rp finite (XP-present sources
  are magnitude-limited; stated). Main grid 5x5 over [-0.60,0.60]^2; control
  grid 3x3 over [-0.30,0.30]^2 (disc radius 0.54 deg about control centre;
  control denominators are QXP counts in the retrieved disc, stated).
- ap_xp / xp_summary / ap_class then fetched by source_id IN-lists (POST,
  chunks of 2000 ids, cached per chunk, 3 attempts backoff 3/6/9 s) for the
  deduplicated, propagated in-footprint (main hull / control disc) prefiltered
  ids. Chunk size is retrieval mechanics only.
- A subquery-form JOIN probe (r<=0.05 deg) may be run as inventory before the
  IN-list stage; if it returns quickly it may replace IN-list fetching
  (retrieval only, logged); if it 408s, IN-list fetching proceeds.
Sample, locus, channels, controls and verdicts below/above are unchanged.

## Amendment A2 (2026-12-13T08:24Z, bugfix only, no threshold/sample change)
(a) 04 verdict assignment used "simbad_verdict" in r on a namedtuple (value
membership, always False), labelling SIMBAD-passed top-60 objects as pending;
fixed to getattr and rerun (SIMBAD responses cache-reused). Counts changed
only in the pending/plain split (60 plain unknown candidates, all top-60
SIMBAD passes with 0 hits; 1,553 pending).
(b) 02b_repair.py completes the five FAILED main ap_xp subchunks and ten
control xp_summary subchunks from 02 by refetching the exact ids ( Amendment A1
retrieval completion, before outlier selection); merged XP-present counts
main 216,134 / control 147,236. 02b is part of run_all between 02 and 03.
