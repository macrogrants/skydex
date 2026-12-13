# muse_hvsdr4 RULES — frozen 2026-12-13 15:58 UTC (before any velocity-tail counting by this agent)

Agent: muse_hvsdr4, wave-11. Folders ONLY: `code/muse_hvsdr4/`,
`work/muse_hvsdr4/`, `skydex/muse_hvsdr4/`. No git/PRs/submissions.
1 computing worker; start a worker only while 1-min load <35 re-checked per
launch (task brief; stricter AGENTS_COMMON gate <27 also checked — the
stricter applies in practice), keep 1 core free, `nice -n 19 ionice -c3`,
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before numpy in every
script and in the shell; <=~20 GB. Read-only reuse of other agents' files;
never edit them. Credit (house): discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".

## 0. Prior exposure disclosed (before freeze, read-only)
Read: AGENTS_COMMON.md; progress.md §§2,3,7; work/muse_runaway/RULES.md +
HANDOFF.md + its PR698 entry (skydex_repo/findings/
roman-faint-pm-runaway-search-limits.md); work/muse_gaia4pm/RULES.md +
HANDOFF.md + draft entry
skydex/muse_gaia4pm/roman-gaia-dr4-high-pm-sources-and-anomaly-search/;
briefs of parallel gaiadr4lmcpm (program 1018 LMC bulk-PM) and
gaiadr4bulgepm (1054 bulge) — different fields, noted not duplicated.
Seen and discarded as design input only: gaia4pm candidates.csv summary
columns (22 high-PM >100 mas/yr objects with their parallaxes were listed in
that table). NO vtan was computed for any object, NO tail count was made,
NO object was ranked by velocity before this freeze. The single mental
arithmetic example noted while reading (one named object) is not used as a
cut input and will be recomputed mechanically like every other row.

## 1. Novelty gate (FIRST, done before freeze)
Skydex tools on disk: `code/skydex/match.py --program 1049/1062/1084`
(index commit 718a119b, 2026-12-13T13:57:12Z, 845 findings) and the two
entries read in full:
- PR698 `roman-faint-pm-runaway-search-limits` (muse_runaway, wave-1):
  DR3-era velocity tail of pm-search lists in COSMOS/EDFS/**Kepler 1087**,
  distances = pm photometric class distances, Gaia DR3 queried for 60 vetted
  >=200 km/s objects with ZERO parallax confirmations. It explicitly leaves
  open: "Can Gaia DR4 confirm distances for the brightest of the 55?" Its
  claim space (55 photometric candidates, 54 Kepler + 1 published COSMOS)
  contains NO 1084 objects and NO DR4 parallax-supported velocity.
- gaia4pm draft (task brief calls it PR1096; local draft id
  `roman-gaia-dr4-high-pm-sources-and-anomaly-search`, entry text read):
  a PM-anomaly/mover LISTING — 20,374 bright Roman sources, DR4 PM>100 mas/yr
  at S/N>=5 (22 real vs 0 shifted), 13 new-to-pm-lists, all pixel-verified,
  plus 1 long-baseline anomaly. It reports parallaxes per object but NEVER
  computes a transverse velocity, NEVER bins a velocity tail, NEVER applies
  distance tiers to a velocity claim.
Boundary (stated in RULES and in any draft): **gaia4pm is a PM-threshold
anomaly/mover census (mu-space); this search is a velocity-tail analysis
(vtan-space) restricted to distance-supported tiers.** An object appearing
in gaia4pm's list is flagged `in_gaia4pm` per object and is NOT re-claimed
as a new object; it can only enter here as a DR4-vector class update
(velocity tier) with the overlap flagged. PR698's 55 objects are flagged
`in_runaway698` and never re-claimed; the one PR698 object in these fields
(COSMOS J100000.94+023101.1, PR532) likewise.
Verdict: NOT substantively covered. Proceed. If a later check shows a
published velocity-tail table for 1049/1062/1084 with DR4 parallaxes, stop
with HANDOFF (stated in advance).

## 2. Parent sample (frozen; cached, read-only)
Reuse unchanged the gaiaorphans bright point-like samples (same parent as
gaia4pm, md5 df a68c53…/45e36258…/cc711ab2… recorded in PROVENANCE):
`work/muse_gaiaorphans/sample_{1049,1062,1084}.parquet`
(F158 AB<=20, S/N>=10; 1049/1062: ext<=0.5, 0.5<=sharp<=1.1; 1084: ext<=0.5,
ell<=0.5, sharp in [0.3,1.3]). Counts: 1049: 3,372; 1062: 2,902; 1084: 14,100.
All three fields executed. No magnitude, colour, or class cut beyond the
parent definition is added before matching.

## 3. Gaia DR4 data (frozen; canary-sequential, cached)
Table `gaiadr4.gaia_source` (ref_epoch 2017.5). Cached cone CSVs read-only:
`work/muse_gaia4pm/gaia/gaia4_{1049,1062,1084}.csv`
(md5 60ef6c64…, 3081f088…, fece6755…; in-box rows 20,881 / 36,492 / 51,378
per gaia4pm HANDOFF; provenance log copied to own work/gaia/).
Canary: gaia4pm's own inventory + Barnard must-return control PASS is on
disk (control_Barnard_gaiadr4_gaia_source.csv, PMtot>1000 row, plx 547 mas,
2-arcsec round-trip 1 row) and is re-verified LOCALLY in script 01 from the
cached file (rows, max PMtot) before any matching; no new TAP query is made
in this search (cached = stated). If the local re-check fails, DR4 = NOT
CHECKED and the search stops as a limits/HANDOFF note. Sources present only
in `gaiadr4.all_source_astrometry` (boxes never queried by gaia4pm) are a
stated limitation, inherited.

## 4. Matching and epoch propagation (mandatory, frozen)
Per-source ref_epoch (fallback 2017.5, counted) propagated linearly to the
field-median Roman epoch (1049/1062: median sample mjd; 1084: median
exposures_1084 mjd_mid), yr = 2016.0 + (mjd-57388.5)/365.25 (J2016.0 =
MJD 57388.5; the gaia4pm A3 trap is inherited as a stated check: roman_yr
must be 2026.7-2026.9, asserted in script).
PRIMARY match: propagated separation <=1.0 arcsec AND both-ways nearest
(that Roman source is also the nearest Roman source to the propagated Gaia
position). EXTENDED (1-5 arcsec) recorded but NEVER used for a velocity.
2-param (no PM) sources: catalogue tier only, excluded from all velocity
work. Frame offset = median residual of primary matches per field,
recorded; a match also stays primary if offset-corrected residual <=1.0
arcsec (both raw and corrected recorded; primary defined on raw, stated).

## 5. Distance tiers and velocity (frozen)
vtan [km/s] = 4.74047 * mu[arcsec/yr] * d[pc], d = 1000/parallax[mas],
mu = PMtot/1000 arcsec/yr from DR4 pmra/pmdec. Errors: sigma_mu from the
component errors projected on the PM direction; sigma_d/d =
parallax_error/parallax; sigma_v/v = sqrt((sigma_mu/mu)^2 +
(parallax_error/parallax)^2); covariance terms ignored (stated).
Tier A (supported): parallax > 0 AND parallax/parallax_error >= 5.
  vtan quoted WITH error. Headline candidates live ONLY here.
Tier B (weak): 3 <= S/N < 5. vtan quoted flagged `tierB_weak`, counted
  separately, NEVER a headline candidate.
Tier C (unsupported): S/N < 3, missing, or parallax <= 0. NO vtan claim:
  PM-only statement plus d_needed(250) = 250/(4.74047*mu_arcsec) pc and
  d_needed(400) ("distance needed" limits), exactly as muse_runaway §2.
Tier assignment is per object from its own DR4 row; no tier is borrowed.
Additional catalogue-quality flags recorded per object (not cuts, except
where §6 says so): ruwe, pm_snr, plx_snr, both_nearest, d_prop, G, BP-RP.

## 6. Thresholds (frozen before tail counting)
PM context (gaia4pm boundary, tallied not claimed): PMtot > 50 / >100 /
>200 mas/yr at PM S/N >= 5.
Velocity tail (Tier A only for headline counts):
- runaway-speed candidate: vtan >= 250 km/s AND PM S/N >= 5 AND
  ruwe finite and <= 1.4 (astrometry-quality gate; ruwe missing/>1.4 =
  listed in tier table, not headline) AND pixel PASS (§8) for any object
  put in a draft entry's candidate list.
- hypervelocity-leaning sub-tier: vtan >= 400 km/s (reported, same gates).
- robust sub-flag: vtan - 2*sigma_v >= 250 (reported per object; NOT a
  required gate, so no candidate is silently dropped by it).
- margin tally: 200 <= vtan < 250 counted and listed in work tables.
Traceback (Tier A candidates only, straight-line labelled approximate as in
muse_runaway §4): back-projection 10/30/100 Myr from DR4 vector + Tier A
distance; angular offset traced; GC-track within ~2 deg test stated; no
Galactic potential, no radial velocity (none exists). Traceback is context,
never a gate.

## 7. Controls (frozen, built before/with counting)
(a) Shifted cones: every Roman position shifted +-60 arcsec in RA and Dec
(4 shifts, cos-dec applied), identical matching + tier + tail pipeline;
report real vs each shift: primary counts, PM>100 counts, Tier A
>=250/>=400 counts, per field.
(b) PM scrambles: within each field, permute (pmra,pmdec,errors) pairs
among Tier A primary matched sources (seed 20261213, 200 realisations),
recompute vtan against the unpermuted parallaxes; report mean+-sd and
max of the >=250/>=400 scrambled counts. This destroys the mu-distance
correlation and measures the chance tail from independent mu and d draws.
(c) Parallax scrambles are not run (b) covers the same null; stated.
Controls are reported at every cut in §6, real vs control, per tier.

## 8. Pixel criteria (frozen; claimed subset only)
Pixel check is run ONLY for objects that would be headline candidates
(Tier A, vtan>=250, gates of §6 except pixels) — "needed only".
Where the identical (prog, rid) was already pixel-verified PASS by
gaia4pm (work/muse_gaia4pm/pixel/ + verdicts.csv, read-only), that verdict
is reused and cited as such (same L3 stamps, same source). Otherwise own
stamps are made with the photlib recipe copied into code/muse_hvsdr4
(L3 coadd read-rows, gaia4pm 05_pixel logic): PASS = compact stellar PSF
centred within ~2 px (~0.22 arcsec) of the Roman catalogue position in F158
and a second filter where a cell exists, no second peak >10% of main within
2 arcsec. Absent/offset/blended/edge = FAIL => object drops out of any
draft candidate list (stays in work tables with verdict).
Latent statement per object (AGENTS_COMMON 2026-12-12): candidates resting
on >=4 exposures / >=2 epochs or filters: test stated inapplicable.
Single-visit candidates: predecessor-exposure screen as in gaia4pm
(pop_sky latent-position distance re-derived locally if the object is not
already screened there) + Gaia propagated coincidence (<0.05 arcsec for
primary matches by construction); outcome recorded per object. No
bow-shock measurement is made (muse_runaway already measured its own
targets; a DR4-supported bow-shock test is left as an open question, stated).

## 9. Dedupe (frozen, per object flags in every output table)
- `in_runaway698`: within 2.0 arcsec of any row of
  work/muse_runaway/tables/candidates_ge250.csv (55) — flagged known.
- `in_gaia4pm`: (prog, rid) in work/muse_gaia4pm/candidates.csv (29 rows),
  subdivided highpm_new/highpm/known from that file's columns — flagged,
  never re-claimed as a new object.
- pm lists: pm_list_match / known flags recomputed by position (2.0 arcsec)
  against PR532/533/564 products as in gaia4pm 03 (read-only).
- Skydex: code/skydex/match.py 10 arcsec on every headline candidate and
  Tier B >=250 object; index version recorded; matches flagged known.
An object in any list is listed with its flag and the source entry; the
draft claims at most its velocity-tier classification as an update, worded
as such, never as a new discovery of the object.

## 10. Deliverables (frozen)
Outputs in work/muse_hvsdr4/tables/: per-field match tables with tiers and
vtan (Tier A/B) or d_needed (Tier C), tail counts real vs shifted vs
scrambled per tier per field, candidate table with errors + dedupe flags +
pixel verdicts, traceback table for Tier A >=250. Figure: vtan distribution
per tier/field (Tier A) with 250/400 lines.
Draft in skydex/muse_hvsdr4/ ONLY for headline candidates passing §6+pixels,
else a scoped limits entry (extreme objects first, else limits).
Staging: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image,
short_description <=120 chars; staging script fails on either limit;
leftover-path test as `if grep ...; then exit 1; fi`, proven with a planted
bad file in a scratch dry run; offline validator run logged.
HANDOFF.md in work/muse_hvsdr4/ kept current.

## Amendments
### A1 — 2026-12-13 ~16:20 UTC (pixel metric operationalisation ONLY; tail counts seen, NO pixel verdict yet)
Seen: tail counts and headline_prepixel list (62 objects) exist; no pixel
stamp has been made or judged. The frozen "centred within ~2 px" is
operationalised as: F158-panel argmax peak within 3.0 px of the catalogue
cross = PASS (saturated cores wander by ~1-3 px in the gaia4pm stamps,
peak_off up to 3.6 px on PASSed objects there); peak_off and second_ratio
are reported per object either way, and the stamp PNGs are kept for
coordinator inspection. No other cut changes.
### A0 — 2026-12-13 ~16:05 UTC (error-propagation bug fix; first error column discarded)
Seen after script 01 first run: sigma_v used sigma_mu[mas/yr]/mu[arcsec/yr]
(unit mismatch inflating the mu term ~1000x in the ratio). Counts,
matching and tiers unaffected; error column recomputed as
sigma_mu/pm_tot[mas/yr] in quadrature with parallax_error/parallax, rerun
from scratch before any candidate list was built. No cut changes.
