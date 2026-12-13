import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
RES="work/muse_gaiadr4m13/results"; SK="skydex/muse_gaiadr4m13/roman-m13-gaia-dr4-membership-variables"
os.makedirs(SK,exist_ok=True)
F=pd.read_csv(f"{RES}/finalists.csv").head(30)
LC=pd.read_csv(f"{RES}/finalist_lc.csv"); lcmap={int(r.fin_rank):r for r in LC.itertuples()}
PX=pd.read_csv(f"{RES}/pixel_finalists.csv"); pxmap={int(r.fin_rank):r for r in PX.itertuples()} if len(PX) else {}
try: SX=pd.read_csv(f"{RES}/skydex_matches.csv")
except Exception: SX=pd.DataFrame(columns=["query","sep_arcsec","finding_id","label"])
def skyline(rank):
    s=SX[SX["query"].astype(int)==rank] if len(SX) else SX
    if len(s)==0: return "no Skydex match within 10as"
    s=s.sort_values("sep_arcsec"); r=s.iloc[0]; return f"Skydex nearest {r.finding_id} row {r.label} at {float(r.sep_arcsec):.2f}as (10as cone, index c6143cc7)"
def verdict(r):
    rank=int(r.fin_rank)
    if r.fin_class=="B_dr4only_outlier": return "known cluster star with spurious DR4 core astrometry; NOT novel"
    if rank==2: return "eclipsing new-variable candidate, unverified (blend-flagged, pixel fail, Roman LC frequency disagreement)"
    if rank==6: return "rotation candidate, PM member, pixel pass; Roman LC frequency disagreement; not claimed"
    if r.fin_class=="A_v3_period": return "foreground field PM outlier with DR4 rotation period; field star, not a novel object"
    if r.fin_class=="C_v3_short": return "core short-timescale DR4 detection; blend flag=%s; Roman LC frequency disagreement; not claimed"%bool(r.blend_flag)
    if r.fin_class=="D_v3_general": return "DR4 classifier galaxy/AGN matched to a Roman source; morphology unresolved; not claimed"
    return "DR4-only match, dispositioned; not claimed"
lines=[]
for _,r in F.iterrows():
    rank=int(r.fin_rank); lc=lcmap.get(rank); px=pxmap.get(rank)
    pxs="pixel: not in 12-target subset"
    if px is not None: pxs=f"pixel: status={px.status} pix_pass={px.pix_pass} growth={px.growth:.2f}"
    lcs="LC: n/a"
    if lc is not None and lc.lc_status=="ok": lcs=f"Roman LC ls_f1={lc.ls_f1:.3f}/d {lc.lc_freq_agree}"
    per=f"P={float(r.dr4_period_d):.5f}d ({r.dr4_period_table})" if pd.notna(r.dr4_period_d) else "no DR4 period"
    lines.append(f"- Rank {rank} [{r.fin_class}; verdict: {verdict(r)}]: RA {float(r.ra):.6f}, Dec {float(r.dec):.6f}; Roman F146 {float(r.mag):.2f}, r {float(r.r_arcmin):.2f}arcmin, nn {float(r.nn):.2f}as, both_dates {r.both_dates}; DR4 {r.dr4_source_id}, G {float(r.dr4_phot_g_mean_mag):.2f}, BP-RP {r.dr4_bp_rp}, PM {r.dr4_pm_verdict} chi2={float(r.dr4_chi2_pm):.1f}, parallax {float(r.dr4_parallax):.3f}mas; {per}, class {r.dr4_class} prob {r.dr4_class_prob}; DR4-only {r.dr4_only}, V3 {r.v3_newvar}; nearest known {r.known_name} at {float(r.known_sep):.1f}as, nearest SIMBAD-field {r.simbadfield_name} at {float(r.simbadfield_sep):.1f}as; fresh SIMBAD (2as): {r.simbad_fresh}; {skyline(rank)}; {pxs}; {lcs}.")
fin_block="\n".join(lines)
print("finalist lines",len(lines))
ID="roman-m13-gaia-dr4-membership-variables"
short="Gaia DR4 x Roman M13 (1055): PM membership from cone bulk motion; 30 dispositioned unknowns, none claimed"
claim=("Frozen 2026-12-13 before any DR4 matching: Gaia DR4 (ESA TAP gaiadr4, cone r0.75deg at M13 centre 250.4218,+36.4599, 73466 sources; vari_summary 24302) "
"was propagated to the Roman epoch 2026.85 and matched at 0.3arcsec to 255009 program-1055 date-1 startable sources (47641 matched; median separation 0.030arcsec). "
"Bulk cluster motion estimated from the cone itself (PM sources G at most 20.5 within 15arcmin, median, no prior rejection) is pmra -3.142, pmdec -2.564 mas/yr with pooled scatter s=0.408 mas/yr; "
"cone PM verdicts at that fixed model are member 46236, outlier 12009, grey 9549, no-PM 5672. DR4-only Roman matches (no DR3 counterpart under both frozen tests) number 7737. "
"DR4 variables matched to Roman number 19283, of which 55 Roman rows lie within 2arcsec of a prior Roman variable selection; the frozen new-variable gate V3 counts 16012, but 14706 of those have no DR4 period-table row (vari_summary/classifier presence only) and are not claimed as variables. "
"The 30 ranked finalists (fresh SIMBAD cones, Skydex cones, Roman light-curve frequency check, pixel subset ranks 1-12) are all dispositioned: ranks 7-16 are known cluster stars whose DR4 core astrometry is spurious (parallaxes 11-78 mas at r under 2arcmin), ranks 1,3,4,5 are parallax-supported foreground field stars, ranks 27-30 are DR4 classifier galaxies/AGN, and the remaining period-table candidates (rank 2 eclipsing, rank 6 rotation, ranks 17-26 core short-timescale) fail Roman light-curve frequency agreement and are not claimed. "
"No claim-ready new object is reported. Gaia DR4 completeness in the cluster core is limited and quantified by radius in the tables.")
assert len(short)<=120
Q=chr(39)
def q(s): return Q+str(s).replace(Q,"")+Q
head=f"""---
id: {ID}
name: {q("Gaia DR4 x Roman M13 (program 1055): proper-motion membership, DR4 variables and DR4-only sources")}
short_description: {q(short)}
claim: {q(claim)}
claim_type: null-result
status: candidate
kind: m13-gaia-dr4-membership-variables
moving: false
discoverer: {q("@pmcao, Anna Cao, Alex Cao")}
discovered_date: {q("2026-12-13")}
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/pm_plane.png
    label: {q("Gaia DR4 proper motions in the M13 cone (subsample of 9000 PM sources): blue member, red outlier, grey between, at the frozen bulk model estimated from the cone itself (cross).")}
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/annuli.png
  figure_caption: {q("Left: DR4 PM-outlier fraction by radius (27 percent in the core, minimum 2 percent at 5-8 arcmin, 49-57 percent in field annuli; offset cone 52 percent outliers at the same model). Right: DR4 matched sources per 100 Roman date-1 sources by annulus.")}
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055 (M13)
- Gaia DR4 gaiadr4.gaia_source cone at NGC 6205
summary_rows:
- label: {q("Parent samples")}
  value: {q("DR4 cone 73466 sources (r at most 0.75deg); Roman date-1 startable 255009; primary matches 47641 (18.7 percent)")}
  dim: {q("Median primary separation 0.030arcsec. Roman matched fraction by F146: 0.95 below 18, 0.88 at 19-20, 0.64 at 20-21, 0.021 at 21-22, near zero fainter (Gaia limit).")}
- label: {q("Bulk motion and membership")}
  value: {q("Bulk (cone median, r at most 15arcmin, G at most 20.5) pmra -3.142, pmdec -2.564 mas/yr, s=0.408 mas/yr")}
  dim: {q("Cone verdicts: member 46236, outlier 12009, grey 9549, no-PM 5672. Offset cone (+1deg Dec, same model): member 1388, outlier 7033, grey 4402 of 13518. Injection: member 99/100, outlier 98/100, no-PM 100/100 (catalogue level).")}
- label: {q("DR4-only Roman matches")}
  value: {q("7737 (no DR3 counterpart under both frozen tests)")}
  dim: {q("Mostly the DR4 depth gain at G 20.5-21.6 (DR3 matched 39125 versus DR4 47641 Roman sources). Shifted matched-no-DR3 diagnostics are about 4200 per shift (different gate, stated).")}
- label: {q("DR4 variables and recovery")}
  value: {q("vari_summary cone 24302; matched to Roman 19283; in prior Roman selections 55 Roman rows")}
  dim: {q("Prior-object recovery: 19 of 57 deduped prior objects have a DR4-vari Roman row within 2arcsec. Period tables in cone: rrlyrae 8 (7 matched, 3 in prior), cepheid 3 (2 matched), eclipsing 8 (4 matched, 2 in prior), long-period 18 (0 matched), short-timescale 2255 (2038 matched), rotation 98 (7 matched). Positive control: 500 of 693 known_all objects have a DR4 vari_summary source within 1arcsec.")}
- label: {q("Frozen V3 new-variable gate")}
  value: {q("16012 pass V3; 14706 have no period-table row; shifted analogues mean 1980")}
  dim: {q("V3 as frozen counts vari_summary/classifier presence, so the 16012 are dispositioned unknowns, not discoveries. Specific period-table V3: short-timescale 1300, rotation 5, eclipsing 1, others 0. Shifted controls (+/-10arcsec) give 1958-2018 analogues.")}
- label: {q("Finalists and pixels")}
  value: {q("30 ranked finalists dispositioned (fresh SIMBAD, Skydex, Roman LC); pixel subset ranks 1-12: 2 pass")}
  dim: {q("Pixel pass ranks 5 and 6 only. No finalist shows Roman LS frequency agreement with its DR4 period.")}
credit:
  observed_by: {q("Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055; Gaia DR4 via ESA TAP (gaiadr4). Parent startable catalogue and M13 known-object lists are read-only project products; SIMBAD was queried read-only with a must-return control.")}
  measured_by: {q("@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products")}
  found_by: {q("@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)")}
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055; Gaia DR4
  release: First public commissioning release (bucket listing of 2026-12-09); Gaia DR4 released 2026-12-02
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
  - path: findings/code/{ID}/tables.txt
    label: {q("Concatenated result tables (match summary, annuli, shifted controls, injections, prior recovery, 30 dispositioned finalists, Roman LC stats, pixel vetting, Skydex matches, TAP/SIMBAD logs, step-zero audit)")}
  - path: findings/code/{ID}/query_caches.txt
    label: {q("Cached ESA TAP and SIMBAD query texts and logs (cone tiles, controls, schema queries; by-id chunk manifest)")}
  - path: findings/code/{ID}/run_all.sh
    label: {q("Full chain in order (1 worker, load gate per dated rules)")}
  - path: findings/code/{ID}/00_audit.py
    label: {q("Step-zero aggregates on the on-disk M13 products (before freeze)")}
  - path: findings/code/{ID}/01_inventory.py
    label: {q("DR4 TAP_SCHEMA inventory and must-return controls")}
  - path: findings/code/{ID}/02_query.py
    label: {q("DR4 cone-tile queries (gaia_source, vari_summary, period/classifier by-id fetches, offset cone), cached")}
  - path: findings/code/{ID}/03_match.py
    label: {q("Propagation, 0.3arcsec matching, cone-estimated bulk motion and membership, DR3-absence tests, variable gates, shifted controls, annuli, injections")}
  - path: findings/code/{ID}/04_dispose.py
    label: {q("Prior-object recovery, ranked finalists, fresh SIMBAD cones with canary")}
  - path: findings/code/{ID}/05_pixel_lc.py
    label: {q("Roman light-curve LS frequency check for finalists and L2 pixel stamps for ranks 1-12")}
  - path: findings/code/{ID}/06_figs_tables.py
    label: {q("Figures (viewed) and tables/query-cache bundles")}
  - path: findings/code/{ID}/07_draft.py
    label: {q("This entry generator")}
  - path: findings/code/{ID}/RULES.md
    label: {q("Dated frozen rules with Amendments A1-A4")}
  - path: findings/code/{ID}/calcut.py
    label: {q("Level-2 ranged-read cutouts (copied read-only from the M13 project code)")}
  - path: findings/code/{ID}/common.py
    label: {q("Shared M13 project helpers (copied read-only)")}
  - path: findings/assets/{ID}/pm_plane.png
    label: {q("DR4 proper-motion plane with frozen cone bulk model")}
  - path: findings/assets/{ID}/annuli.png
    label: {q("Outlier fraction and DR4/Roman matched counts versus radius")}
  - path: findings/assets/{ID}/var_funnel.png
    label: {q("DR4 variable funnel with shifted-control analogue")}
---

"""
print("head chars",len(head))
body1="""## Evidence

Rules were frozen in a dated file on 2026-12-13 before any Gaia DR4 matching, after a step-zero audit of the on-disk program-1055 products (startable table 560789 rows over two dates; DR3 field 65545 rows; DR3 variable tables, known_all 693 objects, SIMBAD field list 3542 rows; prior Roman selections periodic_catalogue/candidates_final 53 rows each, new_variable_candidates 31, Skydex M13 variable objects 27) and after reading the parallel Gaia DR4 wave on disk (muse_gaia4new, muse_gaia4var, muse_gaia4pm and siblings cover programs 1049/1062/1084 only; muse_m13wd PR1033 is a Roman CMD-locus white-dwarf search with no DR4; the M13 periodic-variable work PR607/PR652/PR653 and the eclipse BLS census PR903 are Roman-native variability searches with no DR4). No duplicate covering program 1055 was found. Four dated amendments are recorded in the rules: A1 (Barnard control filter fix), A2 (astrometric_params column-name fix after HTTP 400 tile failures, before any matching), A3 (ranked-finalist construction; no threshold changed), A4 (SIMBAD canary position fix). TAP inventory controls passed on gaiadr4 itself: Barnard-field cone with |pmdec| over 5000 returns |PM| 10395 mas/yr, a 5arcsec round-trip returns the same source, and the M13-centre 0.05deg vari_rrlyrae cone returns 6 rows. One short-timescale by-id chunk (5 ids) failed with HTTP 503 three times and was recovered on a fourth attempt (recorded in the query log); no other tile is missing.

## Measured

- **Matching.** DR4 positions propagated from ref_epoch (median 2017.5) to the Roman date-1 epoch 2026.85 and matched to the 255009 date-1 startable sources at 0.3arcsec (primary tier, PM-propagated where PM exists, catalogue tier otherwise; 0.3-1.0arcsec diagnostic tier 22679, ambiguous second neighbours within 0.3arcsec among matched 1389): 47641 Roman sources matched (18.7 percent), median separation 0.030arcsec. By Roman F146 magnitude the matched fraction is 0.95 (below 18), 0.90 (18-19), 0.88 (19-20), 0.64 (20-21), 0.021 (21-22), 0.0005 (22-23) and 0.0000 (23-30): Gaia DR4 simply does not reach the faint Roman majority, and every source-level statement here is limited to roughly F146 at most 21.
- **Membership at the cone-estimated bulk motion.** Bulk sample (finite PM and PM errors, G at most 20.5, r at most 15arcmin, n=46820, no outlier rejection before the median): median pmra -3.142, pmdec -2.564 mas/yr; pooled MAD scatter 0.408 mas/yr (used as s, above the frozen 0.30 floor). At that fixed model the cone verdicts are member 46236, outlier 12009, grey 9549, no-PM 5672; the member-median parallax is 0.082 mas. By annulus the PM-outlier fraction is 0.27 at r0-2arcmin (12719 PM sources of 14954 DR4), 0.05 at 2-5, 0.016 at 5-8, 0.11 at 8-15, 0.48 at 15-30 and 0.57 at 30-45arcmin; the offset cone 1deg north (13518 sources, same model, no refit) is 52 percent outliers, 10 percent members. The core annulus outlier excess despite the cluster dominating the counts there is the crowding signal: Gaia DR4 astrometry in the inner 2arcmin is unreliable source-by-source (see ranks 7-16, parallaxes 11-78 mas for known cluster stars). Catalogue-level injection through the classifier: member 99/100, outlier 98/100, no-PM 100/100.
- **DR4-only matches.** 7737 Roman-matched DR4 sources have no DR3 counterpart under both frozen tests (no DR3 propagated match to the Roman source at 0.3arcsec, and no DR3 catalogue row within 0.3arcsec of the DR4 source propagated to 2016.0). This is mostly the expected DR4 depth gain at G 20.5-21.6 (DR3 matched 39125 Roman sources versus DR4 47641), not a new-object population: the ranked bright/parallax-supported subset is ranks 7-16 of the finalist table, all dispositioned below. Shifted-position diagnostics (matched to Roman, no DR3 Roman match; the catalogue-to-catalogue test is not re-run under shifts) give 4196-4262 per shift.
- **Variables: recovery.** vari_summary rows in the cone: 24302; matched to Roman at 0.3arcsec: 19283. Period-table rows are rare in this crowded cone (rrlyrae 8, cepheid 3, eclipsing 8, long-period 18, rotation 98) except short-timescale (2255). Matched counts by period table: rrlyrae 7 (3 within 2arcsec of a prior Roman selection), cepheid 2 (0), eclipsing 4 (2), short-timescale 2038 (13), rotation 7 (0), long-period 0 matched. Per prior object (57 deduped positions from the four prior selection files): 52 have a Roman row within 2arcsec and 19 of those have a DR4 vari_summary Roman row. Positive control: 500 of 693 known_all objects have a vari_summary source within 1arcsec (position-level, summary presence). The DR4 RR Lyrae table contains only 8 sources in the whole 0.75deg cone while M13 has of order a hundred known RR Lyrae variables in known_all; DR4 crowded-field variable processing, not the Roman catalogues, is the limiting factor here, stated plainly.
- **Variables: the frozen V3 gate counts 16012, and what they are.** V3 (DR4 variable matched to Roman, not within 2arcsec of any prior Roman selection or known_all or SIMBAD-field row, no DR3 variable row within 1arcsec, finite Roman F146) passes for 16012 Roman rows (11702 of them blend-flagged at nn under 1arcsec). By DR4 evidence: 14706 have no period-table row at all (vari_summary/classifier presence only; classifier_result flag-positive matched rows alone are 14632), 1300 are short-timescale, 5 rotation, 1 eclipsing. Shifted analogues (+/-10arcsec, identical gates) are 1958, 1962, 2018, 1982 (mean 1980): the shift destroys true 0.3arcsec matches in this dense field, so the shifted count is a chance-match floor, and the real-minus-shifted excess mostly reflects that DR4 labels a large fraction of ordinary crowded-field stars in vari_summary. The V3 rows are therefore reported as counts plus a ranked dispositioned finalist subset, never as 16012 variable candidates. This is the same failure mode recorded for the LMC DR4 correlation (shifted analogues at or above the real count there); here the classifier-only majority is the stated cause.
- **Unknown-objects headline table (30 ranked finalists, dispositioned).** Fresh SIMBAD cones (2arcsec, Harvard TAP; canary on an on-disk SIMBAD field row passed; an earlier Algol canary used wrong coordinates, returned zero rows, attempted no finalist cone, and was replaced under Amendment A4) and Skydex cones (match.py, 10arcsec, index commit c6143cc7 of 2026-12-13, 793 findings as found on disk, no index rebuild) were run for all 30. Verdicts: ranks 7-16 are known cluster stars with spurious DR4 core astrometry - NOT novel. Ranks 1,3,4,5 are foreground field stars (parallaxes 0.36-2.15 mas at S/N 8-131, PM outliers at 8-35arcmin, DR4 rotation periods 0.42-46.7d); nearest SIMBAD-field rows are 15-49arcsec away and fresh SIMBAD cones have no hit within 2arcsec, so they are unidentified field stars, not new objects. Ranks 27-30 are DR4 classifier GALAXY/AGN (probabilities 0.99995-0.99999, G 20.5-20.9) matched to Roman sources at r 12-35arcmin; no fresh SIMBAD hit within 2arcsec. Rank 2 (DR4 eclipsing-binary period 1.242d, classifier ECL prob 0.946, PM member, r 2.11arcmin) and rank 6 (rotation 1.171d, PM member, r 8.60arcmin, both_dates true, pixel pass) are the only period-table V3 rows with any membership support; both fail the Roman light-curve frequency check below. Ranks 17-26 are core short-timescale detections (DR4 periods 0.015-0.40d, r at most 1.8arcmin, most blend-flagged nn under 1arcsec, nearest known_all rows 3-17arcsec away).
"""
body2="""- **Independent Roman light-curve check (all 30 finalists).** For each finalist Roman row the startable date-1 Lomb-Scargle frequency (ls_f1) was compared with the DR4 period frequency: no finalist agrees (relative differences 0.72 to 17640; the smallest, rank 17 at 0.72, is still a different frequency with LS power 6.5). LS powers for finalists are 4.5-11.0, i.e. no strong Roman periodicity at the Roman row. A DR4 period with no Roman frequency counterpart is not a confirmed variable in this footprint.
- **Pixels (ranks 1-12, L2 F146 cutouts, m13wd-proven helpers).** Aperture growth/centroid vetting: pass ranks 5 and 6 only. Rank 1 (F146 14.1) is saturated (growth 12.5 against comparison median 1.6). Rank 2 fails because no comparison-star growth median was obtained on wfi14 (its own centroid offset is 0.30px, growth 2.54). Ranks 3,7,10 returned cutouts with no usable aperture flux (aper 0, recorded as such, a fetch/position failure not a source measurement). Ranks 4,8,9,11,12 (core, r under 2arcmin) fail the growth-ratio cut against same-exposure comparison stars (growths 1.6-4.8 with comparison medians 1.5-3.2 or unavailable), consistent with severe core blending. Catalogue-level latent-predecessor fractions are at most 1.5e-4 where measurable; the numeric predecessor-pixel test was not run, and no finalist claim rests on a single date (both_dates is recorded per finalist; ranks 1-6 except 6 are single-date in startable, which is why none is claimed).

## Inferred

No claim-ready unknown object emerges from Gaia DR4 x Roman program 1055 under the frozen gates. The measured content is: (1) a cone-estimated bulk motion (-3.142, -2.564 mas/yr, s=0.408) that cleanly separates a 46236-source member core in PM space from a field envelope whose outlier fraction rises from 0.016 at 5-8arcmin to 0.57 at 30-45arcmin, matching the 52 percent outlier rate of the offset cone; (2) a DR4 depth gain over DR3 (47641 versus 39125 Roman matches) concentrated at F146 20-21, with 7737 DR4-only matches that are a completeness effect, not a population; (3) DR4 variable tables that, in this crowded field, label 24302 cone sources in vari_summary but place only 8 sources in vari_rrlyrae and 8 in vari_eclipsing_binary, so variable recovery against the prior Roman selections is partial (19 of 57 prior objects at summary level, 3 of 7 matched RR Lyrae-table rows in prior selections) and the frozen V3 gate is dominated (14706 of 16012) by classifier-only rows that carry no period and no Roman confirmation. The strongest unresolved rows are rank 2 (member-PM eclipsing candidate at r 2.1arcmin, blend-flagged, pixel-incomplete, Roman LS frequency disagreement) and rank 6 (member-PM rotation candidate, pixel pass, LS disagreement); both are listed with full measurements and neither is claimed. In the core (r under 2arcmin) DR4 astrometry is measurably spurious for known cluster stars (ranks 7-16), and Gaia completeness there cannot be extrapolated: of 20596 Roman date-1 sources at r under 2arcmin, 12354 DR4 sources match within 0.3arcsec, but their PM/parallax solutions include the artefact population above.

## Confidence

High confidence in the bulk motion and membership separation (46820-source median, injection recovery 98-100 percent, offset-cone field rate reproduced) and in the DR4-only completeness reading (matched fractions by magnitude move exactly as a depth gain predicts). High confidence that ranks 7-16 are not novel (SIMBAD/known_all identifications plus physically impossible core parallaxes). Confidence that no V3 row is a confirmed new variable is high for the finalists checked (Roman LS disagreement for all 30, pixel results above) and is a statement about confirmation, not existence: the remaining 15982 V3 rows were not individually light-curve checked, and the entry does not claim they are all non-variables. Confidence in period-table recovery fractions is limited by the small DR4 table counts in the cone (8 RR Lyrae rows) and by 0.3arcsec matching in the core.

## Left out

- The 15982 non-finalist V3 rows and the non-finalist DR4-only/outlier rows (full preliminary union 22656 rows retained in the work directory, rebuilt by 03_match.py; counts by class in the tables). Only the frozen ranked 30 received fresh SIMBAD cones, Skydex cones, Roman LS checks and (12 of them) pixel stamps.
- DR4 tables excluded by the frozen rules and not queried beyond vari_summary flags: vari_agn (flag rows counted), vari_compact_companion, vari_flaring_star, vari_microlensing, vari_planetary_transit, vari_pms_oscillator, vari_rad_vel_statistics, vari_unsupervised (flag rows counted: 1382 matched), vari_yso (1 matched), and the classifier feature tables. NSS/exoplanet DR4 tables are sibling scope (muse_gaia4nss).
- Parallax zero-point and Lutz-Kelker corrections were not applied; parallaxes are used only as flags and for the (artefact-identifying) core values.
- The numeric L2 predecessor-pixel latent test was not run (catalogue-level latent fractions only, stated); VSX was not queried fresh (on-disk viz_vsx.csv is part of known_all/SIMBAD-field disposition); TNS is out of scope for this stellar/variable search and is recorded as not applicable, not checked.
- Roman sources fainter than F146 about 21 have essentially no DR4 counterparts (matched fraction 0.02 at 21-22, near zero beyond), so DR4-only and variable statements do not extend to the faint Roman majority. The inner 2arcmin photometry is crowding-limited in both catalogues.
- One short-timescale by-id chunk (5 source ids) needed a fourth attempt after three HTTP 503 responses; it was recovered and is in the tables. The Skydex index was used as found on disk (commit c6143cc7, 2026-12-13) without a rebuild.

## Open questions

- Is rank 2 (250.400324, +36.429208) a real eclipsing binary? A Roman light-curve fold at the DR4 period 1.242d with pixel-level deblending (nn 0.47arcsec) or a Gaia DR4 epoch photometry check would settle it; the startable LS top frequency (117.1/d) does not support it.
- Are the core short-timescale rows (ranks 17-26) uncatalogued SX Phe/DSCT pulsators or crowding artefacts of DR4 processing? Their nearest known_all rows are 3-17arcsec away (inside the crowded core, so identity is ambiguous at these separations) and none has a matching Roman LS frequency.
- Why does DR4 vari_rrlyrae contain only 8 cone sources for a cluster with of order a hundred known RR Lyrae? If a later DR4 subdivision or the classifier RR class is the intended crowded-field route, recovery should be recomputed on that basis under new frozen rules; not done here.
- Does the classifier-only vari_summary majority (14706 V3 rows) contain a recoverable sub-population when restricted to high classifier probability, non-core radii and Roman LS confirmation? That is a different selection and is not claimed here.

## Reproduce

The attached code bundle contains the dated frozen rules with Amendments A1-A4, the step-zero audit, the controlled TAP inventory, the cached cone-tile and by-id DR4 queries (texts and logs in query_caches.txt; full CSV caches are rebuilt by 02_query.py), the propagation/matching/membership pipeline with shifted controls and catalogue-level injections, the prior-recovery and fresh-SIMBAD disposition script, the Roman LS and L2 pixel checks, and the figure/table/entry generators. run_all.sh lists the commands in order. Parent catalogues (startable table, DR3 field and variable tables, known-object lists) are read-only project products built from the public Roman program-1055 release and Gaia DR3; every number in the entry is in the attached tables bundle.
"""
md=head+body1+fin_block+"\n"+body2
open(f"{SK}/{ID}.md","w").write(md)
import shutil
for f in ["pm_plane.png","annuli.png","var_funnel.png"]: shutil.copy(f"work/muse_gaiadr4m13/figs/{f}",f"{SK}/{f}")
shutil.copy(f"{RES}/tables.txt",f"{SK}/tables.txt"); shutil.copy(f"{RES}/query_caches.txt",f"{SK}/query_caches.txt")
print("DRAFT DONE",len(md),"short len",len(short))

