# muse_gaiadr4lmcpm RULES — FROZEN 2026-12-13T06:16Z (kurn clock) BEFORE any DR4 PM outlier selection

Task: LMC proper-motion outlier/runaway census: gaiadr4.gaia_source cone on the
Roman program 1018 footprint, PMs propagated and compared to the LMC bulk motion
measured FROM THE SAME cone data, PM outliers inconsistent with LMC membership
selected under the frozen gates below, cross-matched to Roman 1018/1006
(mag/colour/tier incl. saturation), each finalist dispositioned vs SIMBAD/OGLE/VMC
on disk + fresh SIMBAD cones where feasible. Headline: UNKNOWN-OBJECTS table with
per-object verdicts (foreground-supported / runaway candidate / control-consistent);
none claimed as a new population without frozen gates passing.
Own folders ONLY: code/muse_gaiadr4lmcpm/, work/muse_gaiadr4lmcpm/,
skydex/muse_gaiadr4lmcpm/. No git/PRs/publishing/submissions.
1 worker, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in shell
and os.environ before numpy. Start a worker only while 1-min load <27; never >=32.

## Novelty / remainder check (done first, on disk, before counting outliers)
- muse_gaia4pm (wave 8b, RULES frozen 2026-12-13 05:35 UTC, work/muse_gaia4pm/):
  DR4 PM high-PM + Roman-vs-Gaia PM-anomaly search in DEEP FIELDS 1049 COSMOS /
  1062 EDFS / 1084 PFAC only (bright Roman samples, F158<=20). No 1018, no LMC,
  no LMC bulk-motion estimator, no LMC-member scatter model. NOT this scope.
- muse_gaiadr4varlmc (this coordinator, HANDOFF COMPLETE 2026-12-13): DR4
  vari_* tables x Roman LMC 1018/1006 boxes (RR/Cepheid recovery + ranked
  unexplained variables). Proper motions are used there only to propagate
  positions to 2026.91; there is NO bulk-motion measurement, NO PM-outlier
  gate, NO runaway/foreground disposition. NOT this scope.
- muse_runaway (wave 1, PR698): extreme-velocity tail of existing Roman PM
  results (Kepler halo) plus bow-shock checks; DR3-era, different fields/sample,
  no DR4 LMC cone. muse_astrompm (PR906): DR3 Roman-Gaia anomaly RATE census in
  1049+1062 only. muse_pm / code/pm: Roman-native PM mover lists in deep fields.
- Grep of code/muse_gaia4pm + work/muse_gaia4pm/HANDOFF.md for 1018/LMC/1006:
  no LMC scope. Grep of muse_gaiadr4varlmc for outlier/runaway/bulk: none
  (PM used for propagation only). No existing muse_gaiadr4lmcpm folders.
VERDICT: distinct remainder proceeds — DR4 proper-motion membership/outliers
in the LMC 1018 footprint against a bulk motion measured from the same cone.
If a later-found folder covers this, stop as duplicate (recorded here in advance).

## Step-zero seen BEFORE freeze (Roman aggregates only; no Gaia PM/outlier seen)
- matched_all (lmcrgb, read-only): 1,861,129 rows; common 815,526; common-valid
  (n1>=150,n2>=450) 745,251; parentS (valid+finite F106/F129/F158 sn>=10+
  sharp 0.35-1.10) 684,535; parentP (parentS+sat1<=0.2&sat2<=0.2+F158 18-23)
  639,434. Footprint valid: RA 79.519-80.986, Dec -69.970..-69.157; median centre
  (80.2826,-69.4822); convex-hull area 0.318 deg2 (decim10 hull saved own results);
  max radius from centre 0.498 deg. Same footprint/hull recipe as gaiadr4varlmc.
- Saturation (both-epoch unsat frac 0.000 at F158 13-17, 0.019 at 17-18, 0.962 at
  18-19, >=0.93 at 19-23): bright end saturates in 1018. Tiers mandatory below.
- ext_all (lmcvar, read-only): 54,811 rows, cats EROS2/GaiaDR3var/MACHO/OGLE3/
  OGLE4/SIMBAD/VMC/VSX with ra/dec/vtype. Units/columns verified in 00 log.
- TAP inventory/canary pattern and gaia_source columns are taken from the
  read-only muse_gaia4pm / muse_gaiadr4varlmc inventories already on disk
  (gaiadr4.gaia_source: ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,
  parallax,parallax_error,phot_g/bp/rp_mean_mag,bp_rp,ruwe,ra_error,dec_error).
  This task re-runs its OWN inventory + must-return controls before trusting
  any cone (below); prior inventories are not trusted as results.

## Gaia DR4 queries (frozen; ESA quota discipline, cached small sync queries)
Service: ESA Gaia TAP sync https://gea.esac.esa.int/tap-server/tap/sync,
generic User-Agent, sequential (1 concurrent), timeout 180 s, max 3 attempts
with 3*(attempt) s back-off, read-only. Every ADQL + CSV response cached in
own work/.../raw/ with dated query log; cached files reused, never re-queried.

FIRST inventory + canaries (script 01, before main cone):
1. TAP_SCHEMA.tables/schemas listing gaiadr4 tables; TAP_SCHEMA.columns for
   gaiadr4.gaia_source. Record presence of the 16 frozen columns above.
2. Must-return controls on gaiadr4.gaia_source itself: (a) 0.1-deg cone on
   Proxima Centauri (RA 217.427, Dec -62.680, |PM| ~3850 mas/yr) must return
   rows AND a row with PMtot>1000 mas/yr; (b) 0.1-deg cone at the LMC centre
   (80.2826,-69.4822) must return >=1000 rows. If either fails after retries,
   DR4 empties are NOT trusted: cone stage = NOT CHECKED, stop (stated).
3. Cone row count: SELECT COUNT(*) in centre (80.2826,-69.4822) r=0.65 deg.

MAIN cone (script 02): gaiadr4.gaia_source, centre (80.2826,-69.4822), r=0.65 deg
(covers 0.498-deg footprint hull with margin; hull decides membership).
Columns: source_id, ra, dec, ref_epoch, pmra, pmdec, pmra_error, pmdec_error,
parallax, parallax_error, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag,
bp_rp, ruwe, ra_error, dec_error.
Pagination (frozen, mechanical only): if the cone COUNT >= 480,000, query a
tile grid instead — tile centres on a grid spacing 0.30 deg in projected
(x=(ra-ra0)cos dec0) / y=(dec-dec0) covering [-0.62,0.62]x[-0.62,0.62] deg,
each tile CIRCLE radius 0.24 deg at the tile centre (converted back to ra/dec),
deduplicated by source_id in script 03. If any tile fails after retries it is
recorded FAILED in the log and gap is stated (not silently filled).
CONTROL cone (script 02, same columns/mechanics): centre (80.2826,-68.1822)
(+1.30 deg Dec, outside the hull), r=0.65 deg, cached as dr4_control_cone.
Its PM distribution is the shifted-cone control (below).

## Propagation and footprint (frozen)
Per-source ref_epoch (fallback = median finite ref_epoch of the cone, recorded)
propagated to epoch 2026.91 (1018 date-B): ra += pmra*dt/(3.6e6 cos dec),
dec += pmdec*dt/3.6e6, dt=2026.91-ref_epoch, for rows with finite ra/dec/pmra/pmdec.
Rows without PM keep catalogue position and are counted, excluded from PM stages.
Footprint: inside the projected convex hull of common-valid Roman rows (own
00_stepzero hull, decim10, matplotlib Path in projected coords about centre).
Hull includes detector gaps approximately — stated limitation.

## Bulk-motion estimator (FROZEN HERE, before outlier gates are applied)
Bulk sample B: in-hull (propagated) AND finite pmra/pmdec AND finite
pmra_error/pmdec_error > 0 AND pmra_error<=1.0 AND pmdec_error<=1.0 mas/yr
AND ruwe finite and <=1.4. (No magnitude cut beyond the error cut; counts at
every B cut reported.)
Estimator (deterministic, per axis independently):
  iterate 4 times: centre_axis = median(pm_axis over kept); scatter_axis =
  1.4826*MAD(pm_axis over kept); keep = |pm_axis - centre_axis| <= 5*scatter_axis
  (both axes must pass to stay kept). Iteration 0 kept = all of B.
Final bulk motion = (median pmra, median pmdec) over final kept.
Scatter model (frozen): S_axis = 1.4826*MAD over final kept (robust scatter
incl. typical measurement error); intrinsic scatter
  S_int_axis^2 = max(S_axis^2 - median(pm_error_axis^2 over final kept), 0.02^2)
  (mas/yr)^2, floored at 0.02 mas/yr.
Per-source total sigma: sigma_axis = sqrt(S_int_axis^2 + pm_error_axis^2).
Outlier score: D = sqrt(sum_axis ((pm_axis-bulk_axis)/sigma_axis)^2);
offset = hypot(pmra-bulk_ra, pmdec-bulk_dec) mas/yr;
PM S/N = sqrt((pmra/pmra_error)^2+(pmdec/pmdec_error)^2) (w.r.t. zero, for
information); offset S/N is D by construction.
Bulk fit quality reported: n(B) per cut, kept fraction, centre, S, S_int,
median errors, and the centre/scatter if recomputed per G-magnitude bin
(<18, 18-19, 19-20, >=20) as a diagnostic only (does not change the gate).

## Outlier gate (FROZEN; finalist pool) and context tallies
A scored in-hull source (finite PM + finite errors>0; unscored counted) is a
FINALIST iff ALL hold:
  D > 6 AND offset > 1.0 mas/yr AND PM S/N >= 5.
Context tallies (not finalists): D>5 & offset>0.5; D>6 & offset>0.5;
offset>2, >5, >10 mas/yr; each split by G bin. No threshold is moved after
seeing finalists; any amendment is dated with reason + what was seen.

## Roman cross-match and tiers (frozen)
Propagated Gaia position matched nearest-neighbour to Roman matched_all
(read-only lmcrgb) at <=0.3 arcsec (primary radius per gaiadr4varlmc step-zero
DR3 audit, median propagated sep 0.037 arcsec). Record: det, m_f158, mean1018
(F146), m_f106/m_f129/m_f062, c106_158/c129_158/c062_158, sat1/sat2, sn_f158,
sharp, ext, nn, n1/n2.
Tiers: TierP = counterpart in parentP (common-valid, finite sn>=10 F106/F129/F158,
sharp 0.35-1.10, sat1<=0.2 & sat2<=0.2, F158 18-23);
TierS = in parentS but not parentP (includes saturated bright end F158<~18);
None = no Roman row <0.3 arcsec or not in parentS. Bright-end saturation is
stated per object (sat1/sat2 + tier); TierS is never called unsaturated.
Per-detector split: finalist counts by det vs parentP counts by det (rate per
10k parentP), for TierP/S finalists with a det.
Latent/persistence: finalists rest on Gaia astrometry + multi-epoch Roman
catalogue medians (n1>=150, n2>=450 for TierP/S), not a single visit, so the
latent-predecessor test is stated inapplicable to TierP/S-matched finalists
(lmcceph/varlmc precedent). Unmatched finalists rest on Gaia only and are
labelled catalogue-level, not pixel-checked. No L2 pixel work is claimed.

## Per-finalist disposition (frozen, in order) and verdicts
For EVERY finalist (results CSV, all of them): source_id, ra/dec (catalogue +
propagated), pmra/pmdec+errors, bulk offsets, D, offset, PM S/N, G/BP/RP, bp_rp,
ruwe, parallax+error+parallax_over_error (tier: >=5, 3-5, <3, missing/<=0),
Roman status/tier/mags/colours/sat/det or nearest-valid distance,
ext_all disposition: nearest ext_all row (cat/vtype/name/sep) within 2.0 arcsec
of the PROPAGATED position and separately of the CATALOGUE position (mean-epoch
catalogue positions vs Gaia epoch: both reported; either <2 arcsec = known-match
at that radius, stated which).
Fresh SIMBAD TAP cones (2 arcsec, working DISTANCE/ORDER-BY pattern copied from
code/lmcvar/24_zz_known.py via gaiadr4varlmc 04, canary on a known ext_all
SIMBAD object must pass first): run for the top-60 finalists in the frozen
ranking below. SIMBAD failure = NOT_CHECKED for that object (cannot support a
runaway verdict). OGLE/VMC/VSX disposition beyond ext_all = not checked.
VERDICTS (frozen definitions, applied mechanically):
- foreground-supported: parallax_over_error >= 3 AND parallax > 0.10 mas
  (implied distance <10 kpc, vs LMC ~0.02 mas), regardless of Roman tier.
  (Distance 1000/parallax pc quoted only as tier context, flagged inferred.)
- runaway candidate: finalist AND NOT foreground-supported AND
  parallax_over_error < 3 (incl. missing/negative parallax tier = consistent
  with LMC within errors) AND ruwe finite <=1.4 AND Roman counterpart present
  (TierP or TierS) AND NO ext_all match <2.0 arcsec at EITHER catalogue or
  propagated position AND (fresh SIMBAD checked with no hit, OR object is
  outside the top-60 SIMBAD shortlist and labelled SIMBAD-not-freshly-checked
  in which case verdict wording is "runaway candidate (SIMBAD pending)").
  Tangential-velocity context at 50 kpc: v_rel = 4.74047*offset_arcsec/yr*50000
  pc km/s (offset in mas/yr -> /1000), quoted per object as inferred context.
- control-consistent: every other finalist (ruwe bad/missing, no Roman
  counterpart, ext_all known match, SIMBAD hit/not-checked on shortlist,
  parallax tier intermediate 0.05-0.10 mas at >=3 sigma, or D/offset marginal
  under the bulk scatter model). Listed with the failing reason per object.
Ranking (frozen): (1) runaway candidates by D desc; (2) foreground-supported
by D desc; (3) control-consistent by D desc. Within ties: source_id asc.
No object, and no population, is claimed new/discovered: verdicts are
per-object dispositions under frozen gates. A runaway candidate is a
candidate (unconfirmed) even if it passes every gate.

## Controls (frozen)
1. Shifted-cone PM distribution (script 02 control cone, +1.30 deg Dec):
   same bulk estimator applied to ITS in-hull-equivalent sample is NOT used;
   instead the control cone sources are scored against the LMC bulk+scatter
   above (D, offset) and the finalist-gate pass rate per 10k scored sources
   is compared real vs control. Also: control-cone bulk median reported.
2. Shifted Roman matching: propagated positions shifted +10 arcsec RA and
   +10 arcsec Dec separately, matched <=0.3 arcsec identically; matched
   fraction for finalists and for all scored in-hull sources, real vs shifted.
3. Bulk scatter model check: D distribution quantiles for the bulk-kept sample
   (should be ~chi with the fitted scatter; excess tail reported, not hidden).
4. Per-detector splits (above). No injection run: catalogue cross-correlation
   with positional/PM controls; Roman injection products exist in lmcvar
   (context only, stated).

## Skydex drafting (frozen)
Entry id: roman-lmc-gaia-dr4-proper-motion-outlier-census-measurement
(headline unknown-objects table). Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
claim:/reproduce: files naming ALL staged files incl. query caches (ADQL+logs
bundled in query_caches.txt; full CSV caches in work raw/, rebuilt by scripts).
Stage limits <=95 files, <4 MB total, <=150 KB/image, <=500 KB/file,
short_description <=120 chars; staging script fails on limits and on leftover
paths (if-grep pre-sed test), planted-bad-file proof in scratch dry run;
offline validator run and logged (coordinator runs live validator).
Figures (PNG, viewed): (1) PM plane — bulk sample (subsampled) + bulk centre +
finalists coloured by verdict; (2) D/offset distributions real vs control cone
with frozen gates marked; (3) footprint map with finalists by verdict.
HANDOFF.md kept current in own work folder.

## Not checked unless logs say otherwise
all_source_astrometry beyond gaia_source if absent (stated limitation);
Gaia epoch astrometry/photometry; Roman PMs (1018 epochs too close for the
baseline, stated); radial velocities / 3-D velocities (tangential context only);
OGLE/VMC/VSX beyond ext_all on-disk + fresh SIMBAD top-60; L2 pixel checks;
DR4 vari membership of finalists (could reuse gaiadr4varlmc caches read-only
as a flag if cheap, else not checked); Skydex index novelty beyond match.py
check recorded per finalist shortlist if script available.

## Amendments
### A2 — 2026-12-13T06:21Z (canary star fix only; NO LMC PM/outlier seen)
Seen: Proxima absent from gaiadr4.gaia_source at r=0.005deg (32 rows, max PMtot 14.6 mas/yr; Proxima not among them — bright-star exclusion, cf. muse_gaia4pm A1 where Proxima also fails on gaia_source). Fix: canary star = Barnard's star (269.454,+4.734, r=0.02deg, TOP 50), NaN-safe max, pass criterion unchanged (PMtot>1000 mas/yr row). No LMC data seen.
### A1 — 2026-12-13T06:19Z (canary design fix only; NO LMC PM/outlier seen)
Seen: 0.1-deg Proxima cone TOP 50 returned arbitrary neighbours (max finite
PMtot ~15 mas/yr) and one NaN-PM row poisoned the numpy max (NaN). TAP path
itself returned rows, so this is a control-design fault, not a TAP failure.
Fix (no gate/threshold change): Proxima control cone radius 0.005 deg and
NaN-safe PMtot max. Pass criterion unchanged (rows + PMtot>1000 mas/yr row).
Main cone still gated on canary PASS. LMC-centre canary and counts unchanged.
