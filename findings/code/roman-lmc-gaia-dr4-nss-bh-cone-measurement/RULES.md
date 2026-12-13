# muse_gaiadr4nsslmc FROZEN RULES - frozen 2026-12-13 (kurn clock, before any LMC cone count on NSS tables or Roman matching)
Task: Gaia DR4 NSS/BH/RV orbital systems in the LMC cone x Roman 1018 footprint + 1006 colours.
Headline: dispositioned UNKNOWN-OBJECTS table (every in-scope DR4 system in cone with Roman counterpart status,
orbital class, OGLE/SIMBAD disposition, frozen-gate verdicts; gated Roman-anomaly flags).
Own folders ONLY code/work/skydex muse_gaiadr4nsslmc/. 1 worker, nice -n 19 ionice -c3, threads=1 before numpy.
Start worker only load<27; never >=32. No git/PR/publishing.

## Novelty (checked first, see NOVELTY_GATE.md)
muse_gaia4nss verified on disk: deep fields 1049/1062/1084 only (footprint_audit.json), no LMC, no RULES/HANDOFF at check.
muse_gaiadr4nss stopped as its duplicate and left LMC as unauthorised remainder; this brief authorises LMC-only.
gaiadr4varlmc (DR4 vari x same field) disjoint tables. Proceed LMC CONE ONLY; never touch 1049/1062/1084.

## Step-zero seen BEFORE this freeze (aggregates only, no cone counts, no matching)
- Roman matched_all (lmcrgb read-only): common 815526, valid(n1>=150,n2>=450) 745251,
  parentS (valid+finite F106/129/158 sn>=10+sharp 0.35-1.10) 684535, parentP (parentS+sat1<=0.2&sat2<=0.2+F158 18-23) 639434 (00_stepzero recount).
  Hull centre (80.282573,-69.482153), decimated-x10 hull area 0.3178 deg2, 41 verts, max valid radius 0.498 deg.
  Saturation: both-unsat fraction 0.000 at F158<17, 0.019 at 17-18, 0.962 at 18-19, >=0.93 at 19-23 (valid rows).
  Colour locus by 1-mag F158 bin in results/colour_locus_by_magbin.csv (TierP/S medians+q05/q95 for c062/c106/c129, epoch offset mean1018-F158).
- Cached inventory REUSED read-only from muse_gaia4nss (work/muse_gaia4nss/raw): schema_tables_gaiadr4_nss.csv,
  inventory_summary.json (bh 126, nss_two_body_orbit 5901111, supp 37603, nss_masses 4323300, multiple 16681, exoplanet 9595),
  controls_log.txt (rerun 2026-12-13T05:26Z with 1=CONTAINS: BH by-id/cone n=1, NSS roundtrips pass; first-run HTTP400 recorded there).
- Own inventory 01 (global counts/columns only): rvs_two_body_orbit 638966 (21 cols, NO ra/dec),
  rv_combined_orbital_solutions 163, rv_constrained_single 546, rv_constrained_multiple 165 (no ra/dec; pm/parallax only),
  resolved_pair_orbit 480 (ra/dec present), nss_multiple_orbits_supp 1153 (ra/dec),
  nss_masses_supp 34362 (no position), nss_resolved_pair 22829105 (ra_primary present),
  nss_acceleration_astro 3365947, acceleration_supp 6888, non_linear_spectro 79653 (no ra/dec),
  vim_fl 3775 (ra/dec), lmc_smc_members 24019393, multiplicity 229083823.
  Canaries pass: BH TOP1 by-id n=1 and 1=CONTAINS cone n=1 (ctrl_bh_*_lmc). gaia_source ref_epoch 2017.5 (gaia4nss cache).

## Frozen scope (tables/classes IN)
PRIMARY direct-cone (table ra/dec): gaiadr4.nss_two_body_orbit, .nss_two_body_orbit_supp,
  .nss_multiple_orbits, .nss_multiple_orbits_supp, .bh_two_body_orbit (all-rows fetch, local filter).
SECONDARY orbital: .resolved_pair_orbit (all-rows 480, local cone filter);
  .rvs_two_body_orbit joined server-side to gaiadr4.gaia_source cone (no ra/dec in table);
  .rv_combined_orbital_solutions + .rv_constrained_single/multiple_systems (all-rows, joined locally
  to gaia_source cone positions fetched by source_id batches).
MASSES join (by solution_id to PRIMARY cone rows; disposition supplement, not a denominator):
  gaiadr4.nss_masses, .nss_masses_supp.
OUT (inventoried, NOT in cone; stated limitation): nss_resolved_pair(+supp), nss_acceleration_astro(+supp),
  nss_non_linear_spectro, nss_vim_fl, nss_multiplicity, lmc_smc_members, gaia_exoplanet_candidates
  (exoplanet proba still reported via nss_masses join where present).
Orbital class = table membership + solution_type/subtype verbatim; overlaps kept, counted per table and union.

## Cone, propagation, matching (frozen)
Cone centre (80.282573,-69.482153), radius 0.65 deg (covers 0.498-deg hull with margin; hull decides footprint).
Shifted control cone: centre dec+1.0 deg, same radius, same queries/filters (false-match denominator).
Propagation per row from ref_epoch (gaia_source join; fallback 2017.5) to 2026.91 using pmra/pmdec:
table pm preferred, else gaia_source pm. ra += pmra*dt/3.6e6/cos(dec); dec += pmdec*dt/3.6e6 (deg).
Rows lacking position/pm+ref_epoch counted and excluded from primary matching.
Roman reference: lmcrgb matched_all rows read-only. Nearest neighbour (KDTree unit vectors) radius 0.3 arcsec PRIMARY;
1.0 arcsec diagnostic match and nearest-valid distance (to 60 arcsec) recorded. Many-to-one flagged.
Tiers: P = parentP matched row; S = parentS but not P (incl. saturated/F158<18); A = any matched_all row<0.3 only; N = none<0.3.
Footprint: inside projected decimated hull (00_stepzero verts) using propagated position.

## Roman-anomaly gates (frozen; TierP unless stated)
A-colour: TierP row c062_158 or c106_158 outside its 1-mag F158 bin [q05-0.5, q95+0.5] from colour_locus_by_magbin.csv.
A-epoch: |(mean1018-m_f158) - bin_epoch_off_med| > 0.75 mag (finite values; TierP primary, TierS descriptive only).
A-sharp: matched row sharp outside [0.35,1.10] (blend/shape flag; such rows are never TierP/S by construction).
A-companionflux (informational, not a Roman inconsistency): nss_masses fluxratio>0.5 or bh fluxratio>0.5, or g_luminosity_ratio>0.
BH flags verbatim: confidence_level, refute_reason reported; refuted BH candidates never called BH.
Saturated TierS colours are NEVER used for A-colour. No anomaly => no inconsistency claim.

## Disposition and unknown-object verdicts (frozen)
OGLE/SIMBAD-on-disk: ext_all (work/lmcvar/ext, read-only) nearest <1 arcsec = KNOWN-EXT (cat/vtype recorded);
  <2 arcsec recorded diagnostic. Fresh SIMBAD TAP cone (2 arcsec, canary-verified) run for anomaly-flagged and BH
  shortlist only (capped 60, ranked anomaly-count then BH then brightest G); rest = SIMBAD not fresh-checked (ext_all only).
  NED: not queried unless shortlist needs it - record NOT_CHECKED with reason if skipped. OGLE = ext_all OGLE3/4/EROS2/MACHO rows.
Verdicts: KNOWN (ext<1as or fresh SIMBAD hit); MATCHED_UNREMARKABLE (matched P/S, no A-colour/A-epoch);
  ANOMALY_CANDIDATE (in hull, matched P with A-colour/A-epoch, ext>=1as, fresh SIMBAD none if checked);
  UNMATCHED_IN_HULL (in hull, no row<0.3as; nearest-valid distance recorded; candidate only if BH or A-companionflux);
  OUTSIDE_HULL (cone only, denominator). Top UNKNOWN table = ANOMALY_CANDIDATE + BH-in-hull + UNMATCHED BH/companionflux.
  Word "candidate" mandatory; no new-object claim without all gates. Latent test N/A (catalogue-level, multi-epoch Roman medians; stated).

## Controls (frozen)
Shifted-cone (+1 deg dec) match counts per table/tier; planted synthetic DR4 row at a known TierP Roman position
propagated back to ref_epoch must recover <0.3as in pipeline (labelled SYNTH, excluded from results);
BH TOP1 by-id/cone canary (01). TAP failures recorded UNAVAILABLE, rows never fabricated.

## Queries (frozen discipline)
ESA TAP sync, generic UA, timeout 120s, 3 tries with backoff, cache ADQL+CSV+log in work/.../raw/.
Minimal columns (drop correlations blobs). Cone queries TOP with MAXREC 500000; if hit cap, paginate by ra slices and state it.

## Amendment A1 (2026-12-13, before Roman matching; after cone fetch only)
Cone fetch showed solution_id is a single constant (4329405996008423489) across all 60
nss_two_body_orbit cone rows (and rvs rows share 5950666653732683825), so solution_id cannot
key the masses join. nss_masses/nss_masses_supp both carry source_id; masses are therefore
joined by source_id for cone source_ids (02b_tap_masses.py, cached). Scope/gates unchanged.

## Amendment A2 (2026-12-13, after first match run; primary frozen outputs retained alongside)
Reasons recorded from the first run diagnostics (03_match.log): (i) dr4_table column bug in
process() (scalar assigned to empty frame -> NaN); fixed by initialising with row count, rerun.
(ii) ALL 0.3as matches are Tier A (sat1=sat2=1.0, bright G=9-17 foreground NSS stars saturated in
1018; none enters parentP/S). TierP-only anomaly gates therefore never fire. Added DESCRIPTIVE
saturation-tier flags A_colour_sat / A_epoch_sat for Tier A/S rows vs the TierS locus bins
(same 0.5-mag / 0.75-mag thresholds), labelled saturation-caveated, verdict ANOMALY_CANDIDATE_SAT.
(iii) Near-miss pool: in-hull tier-N rows with sep_any<=1.0as labelled UNMATCHED_IN_HULL_NEARMISS1AS
(frozen 0.3as primary unchanged; 1as was pre-frozen as diagnostic). No threshold of the primary
gates was changed; amended pools are reported separately from frozen verdicts.
