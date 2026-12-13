# muse_gaia4xp RULES — frozen 2026-12-13 05:38 UTC, BEFORE any Gaia field-box classification

Search: Gaia DR4 XP spectra/parameters (and BP/RP photometry) for bright Roman
point sources in programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC): stellar
classification (WD-like / subdwarf-like / giant-like / dwarf-like / unclassified)
of Roman point sources, cross-checked with Roman colours. Dedupe vs
muse_wdseq / muse_metalpoorstars / muse_bluecompact / pm lists (read-only):
overlaps flagged known/reported, never re-claimed.

## TAP inventory outcome (before freeze; sequential, UA sky-gaia4xp/1.0)
- ESA TAP reachable. DR4 tables present: gaiadr4.gaia_source (phot_g/bp/rp,
  bp_rp, parallax, pmra/pmdec, ref_epoch, teff/logg/mh, classprob_dsc_combmod_*),
  gaiadr4.ap_xp (teff_gspphot/logg_gspphot/mh_gspphot/feh_gspphot + uncertainties,
  absmag_g_gspphot, radius/mass/age_gspphot, FLAME fields; ESP-UCD/ELS fields),
  gaiadr4.ap_xp_supp, gaiadr4.xp_summary (BP/RP transit counts, chi2, shrinking),
  gaiadr4.ap_class (DSC combmod/specmod/allosmod class probabilities, OA/UCA labels).
- NO per-source XP mean-spectrum table in DR4 TAP_SCHEMA (no gaiadr4.xp_*_mean_spectrum;
  the DR3-named tables gaiadr3.xp_continuous/sampled_mean_spectrum are also absent
  from this TAP). DR4 oa/uca_neuron_xp_spectra are SOM neuron prototypes, not
  per-source spectra (no source_id column).
- Must-return control PASSED before trusting empties: bright star near the 1049
  field, DR4 source_id 3836258810193119360 (G=14.29, ra 150.0613 dec +2.1526),
  returns 1 ap_xp row (teff_gspphot 6130 K, logg 4.18), 1 xp_summary row
  (41 BP / 40 RP transits), 1 ap_class row (star prob 1.0).
- Full BP/RP coefficient spectra via datalink: to be probed once for the control
  source only; if not returned, recorded FULL_XP_SPECTRA_NOT_CHECKED (no scraping).
  Classification below uses only TAP-reachable XP summary/parameter fields.
- XP exists only above Gaia flux limits: empirically, ap_xp/xp_summary row
  presence will be reported per matched source as a function of G. No Roman
  source without a Gaia DR4 match, and no matched source without an ap_xp row
  with finite teff_gspphot+logg_gspphot, can be XP-classified (class=unclassified,
  reason stated). This magnitude-limited coverage is a stated limit, per field.

## Roman sample (frozen; from cached read-only bluecompact parents)
Built by code/muse_gaia4xp/02_roman_sample.py from
work/muse_bluecompact/sample_{1049,1062,1084}.parquet:
ext_f158<0.2, S/N(F158)>=20, 15<=m_f158<=22, nn_arcsec>=2.0.
Counts (parent-row): 1049 14,184 / 1062 6,063 / 1084 25,748.
Magnitudes AB from nJy fluxes (31.4-2.5log10 f). Roman epoch = t0_f158 per source.

## Gaia matching (frozen)
One sequential DR4 gaia_source box query per field (boxes: 1049 ra149.5-151.0
dec1.5-3.0; 1062 ra57.5-60.5 dec-50.5--48.2; 1084 ra260.5-268.0 dec71.7-74.4),
fields: source_id, ra, dec, ref_epoch, parallax, parallax_error, pmra, pmdec,
phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, teff, logg, mh.
Propagate each Gaia source from its ref_epoch to the Roman source t0_f158
(linear PM, cos(dec) RA term), nearest neighbour, match if propagated sep<2.0".
Controls: same matching with Roman positions shifted +60" in RA and -60" in dec
(two shifted controls per field); report real vs shifted match and class counts.

## XP join (frozen)
For matched unique source_ids, fetch gaiadr4.ap_xp (teff/logg/mh/feh_gspphot +
uncertainties, absmag_g_gspphot, radius_gspphot, distance_gspphot) and
gaiadr4.ap_class (classprob_dsc_combmod_star/galaxy/quasar) by source_id.
XP-classifiable iff ap_xp row exists with finite teff_gspphot and logg_gspphot.

## Classification (frozen; first matching clause wins, in this order)
Parallax tier: P3 if parallax/parallax_error>=3 (MG from parallax then usable);
else no-parallax. MG = G + 5*log10(parallax_mas/1000) + 5, only if P3.
T=teff_gspphot, g=logg_gspphot, bp=bp_rp.
1. WD-like: g>=7.0; OR (P3 AND MG>=7.0 AND bp<1.5 AND g>=6.0)
2. Giant-like: g<=3.5; OR (P3 AND MG<=-0.5 AND bp>=0.7)
3. Subdwarf-like: P3 AND 5.5<=MG<7.0 AND bp>=0.7; OR (not P3 AND 5.0<=g<6.5
   AND T<=7500 AND bp>=0.7)
4. Dwarf-like: P3 AND 2.5<=MG<5.5; OR (not P3 AND 3.5<g<=5.0)
5. Unclassified: everything else, including no ap_xp row / non-finite T or g /
   P3 with MG in no bin above after clauses 1-4.
(No metallicity or distance is claimed from mh/feh/distance_gspphot in any
class label; those fields are recorded only. "Like" classes are XP-proxy
classes, not proven spectral types.)

## Roman colour consistency (frozen, required for claimed unusual classes)
Field colour: 1049/1062 use c062_158=m_f062-m_f158; 1084 uses c087_158.
Blue if (1049/1062) colour<0.5 or (1084) colour<0.3; red if colour>1.0 (1084: >0.7);
intermediate otherwise.
Consistent iff: blue AND bp_rp<1.5; red AND bp_rp>0.6; intermediate always.
Discrepant objects are flagged DISCREPANT_ROMAN, retained in tables, never claimed.
Claimed subset = WD-like/subdwarf-like/giant-like AND Roman-consistent AND NOT
(ap_class galaxy>0.5 or quasar>0.5 when present) AND not deduped (below).
Dwarf-like is an ordinary census class, not a claimed subset.

## Pixel criteria for claimed unusual classes (frozen)
Every claimed WD-like and subdwarf-like object (giant-like only if it would
otherwise be headline-claimed) gets a Level-3 coadd stamp check (needed stamps
only, deleted after verdicts recorded): point-source growth within 0.60-1.30x
the same-coadd stellar growth in F158, centroid offset <=0.30", source present
at catalogue position in the checked filter(s), no spike/bright-neighbour
within 1.2". FAIL objects are removed from the claimed subset (flagged).
Latent test: claims rest on the multi-epoch catalogue parent, not a single
date; single-date pixel stamps are verification only.

## Dedupe (frozen, read-only tables)
Match claimed+census matched sources at <2" (propagated positions as catalogued
in those lists) against: muse_wdseq passers_*.parquet + passers_gaia_*;
muse_metalpoorstars final_claims.csv + gaia_passers*.csv + box_passers.csv;
muse_bluecompact candidates.csv + passed_candidates.csv + point_tier.csv;
pm lists work/pm/cosmos/pm_all.parquet and work/pm/edfs1062/pm_all.parquet
(CSV/parquet ra/dec). Any <2" overlap: flagged OVERLAP_<search>, never re-claimed.
Skydex: code/skydex/match.py cones (2") on the claimed subset and on XP-classified
unusual classes, via --csv.

## Draft rule (frozen)
Draft skydex/muse_gaia4xp/ only if a claimed subset survives all frozen cuts +
pixel checks with non-overlapping objects; otherwise a scoped limits entry
(coordinator decides). Staging: grep-before-sed leftover test proven with a
planted bad file in a scratch dry-run, file/size limits enforced (<=95 files,
<4MB total, <=500KB/file, <=150KB/image), offline validator exit 0 recorded.
Credit wording: Muse Ember 1.1 (see AGENTS_COMMON Muse-wave credit rule) —
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao,
with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao,
with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".

Amendments: dated entries appended below; none at freeze time.

## Amendment A1 (2026-12-13, retrieval only, before any 1049/1062 matching)
Full-column box queries for 1049/1062 timed out server-side (HTTP 408, multiple
attempts incl. RA-split with G<22.5); cone probes returned in 2.6-5.4 s and a
minimal-column box succeeded. Retrieval for 1049/1062 therefore uses 0.5 deg
CONTAINS/CIRCLE cone tiles (0.7 deg grid) with the identical column list,
deduplicated by source_id and clipped to the same frozen box footprint.
1084 box succeeded directly (32,769 rows). No cut, class or sample change.

## Amendment A2 (2026-12-13, bugfix, before dedupe/pixel; rules unchanged)
prog was stored as string in the matched tables, so (a) the 1084 Roman-colour
threshold branch (int comparison) never fired in classify, and (b) the dedupe
prog selection (int vs string) matched zero rows, giving spurious all-zero
overlaps. Both comparisons fixed to string form and classify/controls/dedupe
rerun under the identical frozen rules. The first classify run's counts are
superseded; the bug and fix are recorded here and in HANDOFF.

## Amendment A3 (2026-12-13, supplementary diagnostic column only; frozen classes unchanged)
Frozen-run diagnostics: logg_gspphot maximum in the matched XP sample is 5.43,
so the frozen WD clauses (logg>=7, or MG>=7 with logg>=6) can never fire, and
genuine HR-diagram WD-region sources (parallax-significant, MG>=7, blue) are
labelled giant-like/dwarf-like by the frozen rule because GSP-Phot normal-star
libraries fit them with logg~1-4.5. A supplementary boolean
hr_wd_candidate = (parallax>=3 sigma AND MG>=7 AND bp_rp<1.5) is therefore
recorded alongside (not replacing) the frozen xp_class, and the frozen WD
result is reported as zero with this failure mode stated per-object where the
supplementary flag disagrees. No object is claimed on the supplementary flag
alone in the frozen claimed subset; supplementary WD candidates are listed,
deduped, and pixel-checked only as diagnostics if they survive dedupe.

## Amendment A4 (2026-12-13, pixel scope + pm dedupe definition, after dedupe counts, before any pixel read)
(a) pm_all.parquet is a parent detection catalogue (130,026 rows COSMOS /
277,610 rows EDFS), not a candidate list: overlap with it is recorded as
overlap_pm_all_catalogue (informational) and excluded from overlap_any_prior.
Claim dedupe vs pm uses candidate lists (cosmos cand_top/verify_default/
wide_pairs; edfs1062 candidates/nisp_candidates/final_for_known/cand_known).
edfs1062/band_candidates.csv carries no ra/dec columns: NOT CHECKED there.
1084 has no pm candidate list in work/pm: pm dedupe NOT CHECKED for 1084.
(b) Pixel verification scope: the frozen claimed-unusual census is 785
non-overlapping unique sources (834 subdwarf-like rows pre-dedupe unique set;
80 giant-like), all already known Gaia-matched stars. Pixel-checking every
one would verify only that catalogue point sources are point-like. The pixel
set is therefore: (i) all strong supplementary HR WD-region diagnostics
(MG>=10, bp_rp<=1.0, P3) surviving dedupe, and (ii) the 15 highest-plxsn
non-overlapping subdwarf-like sources per field (45). Pixel PASS objects in
(i)/(ii) are the pixel-verified subset; all other census objects remain
unvetted catalogue rows and are not individually claimed. Giant-like census
objects are not pixel-claimed (per frozen rule).
