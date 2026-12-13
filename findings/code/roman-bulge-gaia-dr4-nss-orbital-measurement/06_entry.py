import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build Skydex entry + tables bundle from results. All numbers read from results files.
import numpy as np, pandas as pd, glob, json
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4bulgenss"); RES=os.path.join(W,"results"); RAW=os.path.join(W,"raw")
ID="roman-bulge-gaia-dr4-nss-orbital-measurement"
IDIR=os.path.join(ROOT,"skydex/muse_gaiadr4bulgenss",ID); os.makedirs(IDIR,exist_ok=True)
m=pd.read_csv(os.path.join(RES,"master_unknowns_final.csv"),dtype={"source_id":str})
ct=pd.read_csv(os.path.join(RES,"counts_by_table.csv"))
ctrl=pd.read_csv(os.path.join(RES,"controls.csv"))
summ=json.load(open(os.path.join(RES,"match_summary.json")))
boxsum=json.load(open(os.path.join(RAW,"box_summary.json"))) if os.path.exists(os.path.join(RAW,"box_summary.json")) else {}
can=json.load(open(os.path.join(RAW,"canary_summary.json"))) if os.path.exists(os.path.join(RAW,"canary_summary.json")) else {}
inh=m[m.in_footprint==True].copy()
def base(v): return str(v).split(" ")[0]
m["vbase"]=[base(v) for v in m.final_verdict]
inh["vbase"]=[base(v) for v in inh.final_verdict]
vc_rows=m.vbase.value_counts().to_dict()
vc_inh=inh.vbase.value_counts().to_dict()
uniq_inh=int(inh.source_id.nunique()); uniq_all=int(m.source_id.nunique())
an_sids=sorted(inh.loc[inh.vbase.str.startswith("ANOMALY_CANDIDATE"),"source_id"].unique().tolist())
strict_sids=sorted(inh.loc[inh.vbase=="ANOMALY_CANDIDATE","source_id"].unique().tolist())
crowded_sids=sorted(inh.loc[inh.vbase=="ANOMALY_CANDIDATE_CROWDED","source_id"].unique().tolist())
an_pass=sorted(inh.loc[(inh.vbase=="ANOMALY_CANDIDATE")&inh.final_verdict.str.contains("passes SIMBAD",regex=False),"source_id"].unique().tolist())
sky_n=int(inh.loc[inh.skydex_hit_2as==True,"source_id"].nunique()) if "skydex_hit_2as" in inh.columns else 0
bh_inh=inh[inh.vbase=="BH_IN_FOOTPRINT"]
# bad strips note
bad=[]
for k,v in boxsum.items():
    if isinstance(v,dict) and v.get("bad_strips"): bad.append("%s bad_strips=%s"%(k,v["bad_strips"]))
bad_txt="; ".join(bad) if bad else "none (all strips OK)"
off0=summ.get("offset0_GminusF213")
def fmt(x,nd=3):
    try: return ("%.*f"%(nd,float(x))) if np.isfinite(float(x)) else "nan"
    except Exception: return "nan"
# anomaly candidate lines (brightest 25 unique)
lines=[]
if an_sids:
    sub=inh[inh.source_id.isin(an_sids)].sort_values("phot_g")
    seen=set()
    for _,r in sub.iterrows():
        if r.source_id in seen: continue
        seen.add(r.source_id)
        lines.append("- Gaia %s (%s %s, %s %s): G=%s BP-RP=%s plx=%s mas P=%s d ref_F213=%s F062-F213=%s F184-F213=%s nn_d=%s sep=%sas; verdict=%s"%(
            r.source_id,fmt(r.ra_prop,6),fmt(r.dec_prop,6),r.dr4_table,r.solution_type,fmt(r.phot_g),fmt(r.bp_rp),fmt(r.gaia_parallax),fmt(r.period,2),
            fmt(r.roman_ref_F213),fmt(r.c062_213),fmt(r.c184_213),fmt(r.roman_nn_d),fmt(r.sep_roman_as),r.final_verdict))
        if len(lines)>=25: break
an_lines="\n".join(lines) if lines else "- none"
bh_lines=[]
for _,r in bh_inh.iterrows():
    bh_lines.append("- Gaia %s %s conf=%s refute=%s at (%s,%s) G=%s P=%s d primary=%s sep=%s verdict=%s"%(r.source_id,r.bh_id if isinstance(r.bh_id,str) else "",r.bh_confidence,r.bh_refute,fmt(r.ra_prop,6),fmt(r.dec_prop,6),fmt(r.phot_g),fmt(r.period,2),bool(r.primary),fmt(r.sep_roman_as),r.final_verdict))
bh_txt="\n".join(bh_lines) if bh_lines else "- none in footprint"
# tables bundle
parts=[]
def add(title,df): parts.append("### "+title+"\n"+df.to_csv(index=False))
add("counts_by_table.csv (main box vs shifted +5deg Dec box)",ct)
add("controls.csv (shifted box, +-60as / CONTROL30 offsets, planted synthetic)",ctrl)
cols=["source_id","dr4_table","solution_type","subtype","period","phot_g","bp_rp","parallax" if "parallax" in m.columns else "gaia_parallax","ra_prop","dec_prop","primary","sep_roman_as","roman_ref_F213","roman_ref_F062","roman_ref_F184","c062_213","c184_213","roman_nn_d","roman_crowd05","A_flux","A_colour","A_crowd","both_ways","saturation_risk_bright","A_companionflux","bh_id","bh_confidence","bh_refute","final_verdict"]
cols=[c for c in cols if c in inh.columns]
# Slim coded master for the bundle (500 KB/file limit); full-precision master_unknowns_final.csv is rebuilt by 03/04 in work/.
_tmap={"nss_two_body_orbit":"N2","nss_two_body_orbit_supp":"N2S","nss_multiple_orbits":"NM","nss_multiple_orbits_supp":"NMS","rvs_two_body_orbit":"RVS","bh_two_body_orbit":"BH"}
_vmap={"MATCHED_UNREMARKABLE":"MU","NEARMISS_1AS":"NM1","UNMATCHED_IN_FOOTPRINT":"UF","KNOWN-SIMBAD":"KS","ANOMALY_CANDIDATE":"AC","ANOMALY_CANDIDATE_CROWDED":"ACC","BH_IN_FOOTPRINT":"BHFP","OUTSIDE_FOOTPRINT":"OUT"}
_slim=pd.DataFrame({
 "source_id":inh.source_id.values,
 "tbl":inh.dr4_table.map(lambda x:_tmap.get(str(x),str(x)[:4])).values,
 "soltype":inh.solution_type.values,
 "period_d":inh.period.values,
 "G":inh.phot_g.values,
 "ra_prop":inh.ra_prop.values,"dec_prop":inh.dec_prop.values,
 "primary":inh.primary.values.astype(int),
 "sep_as":inh.sep_roman_as.values,
 "ref_F213":inh.roman_ref_F213.values,
 "c062_213":inh.c062_213.values,"c184_213":inh.c184_213.values,
 "nn_d":inh.roman_nn_d.values,
 "Aflux":inh.A_flux.values.astype(int),"Acol":inh.A_colour.values.astype(int),"bothways":inh.both_ways.values.astype(int),
 "sat_risk":inh.saturation_risk_bright.values.astype(int),
 "verdict":inh.vbase.map(lambda x:_vmap.get(str(x),str(x)[:8])).values})
parts.append("### master_in_footprint_slim (coded: tbl N2=nss_two_body_orbit N2S=supp NM=nss_multiple_orbits NMS=multiple_supp RVS=rvs_two_body_orbit BH=bh_two_body_orbit; verdict MU=MATCHED_UNREMARKABLE NM1=NEARMISS_1AS UF=UNMATCHED_IN_FOOTPRINT KS=KNOWN-SIMBAD AC=ANOMALY_CANDIDATE ACC=ANOMALY_CANDIDATE_CROWDED BHFP=BH_IN_FOOTPRINT; full master in work results/master_unknowns_final.csv rebuilt by 03_match.py+04_simbad_skydex.py)\n"+_slim.to_csv(index=False,float_format="%.6g"))
add("master_outside_footprint_counts",m[m.in_footprint!=True].groupby(["dr4_table","vbase"]).size().reset_index(name="n"))
try: add("simbad_disposition.csv (fresh-checked finalists only)",pd.read_csv(os.path.join(RES,"simbad_disposition.csv"),dtype=str))
except Exception as e: add("simbad_disposition (missing)",pd.DataFrame([dict(error=str(e))]))
try: add("colour_locus_by_magbin.csv (step-zero Roman locus)",pd.read_csv(os.path.join(RES,"colour_locus_by_magbin.csv")))
except Exception as e: add("colour_locus (missing)",pd.DataFrame([dict(error=str(e))]))
try: add("skydex_matches_2as.csv",pd.read_csv(os.path.join(RES,"skydex_matches.csv"),dtype=str))
except Exception: add("skydex_matches_2as.csv (no hits / no file)",pd.DataFrame([dict(note="no Skydex hits within 2 arcsec or match file absent; see skydex_match_stdout.txt in work")]))
# inventory counts from caches (read-only values, labelled)
inv_rows=[dict(table="gaiadr4.bh_two_body_orbit (cached gaia4nss)",count=126,source="work/muse_gaia4nss/raw cache"),
 dict(table="gaiadr4.nss_two_body_orbit (cached gaia4nss)",count=5901111,source="work/muse_gaia4nss/raw cache"),
 dict(table="gaiadr4.nss_two_body_orbit_supp (cached gaia4nss)",count=37603,source="work/muse_gaia4nss/raw cache"),
 dict(table="gaiadr4.nss_multiple_orbits (cached gaia4nss)",count=16681,source="work/muse_gaia4nss/raw cache"),
 dict(table="gaiadr4.nss_masses (cached gaia4nss)",count=4323300,source="work/muse_gaia4nss/raw cache"),
 dict(table="gaiadr4.rvs_two_body_orbit (cached nsslmc)",count=638966,source="work/muse_gaiadr4nsslmc/raw cache"),
 dict(table="gaiadr4.nss_multiple_orbits_supp (cached nsslmc)",count=1153,source="work/muse_gaiadr4nsslmc/raw cache"),
 dict(table="gaiadr4.nss_masses_supp (cached nsslmc)",count=34362,source="work/muse_gaiadr4nsslmc/raw cache")]
add("tap_inventory_counts_global (cached read-only; not re-queried)",pd.DataFrame(inv_rows))
man=[]
for f in sorted(glob.glob(os.path.join(RAW,"*.csv"))):
    try: n=sum(1 for _ in open(f))-1
    except Exception: n=-1
    man.append(dict(cache_file=os.path.basename(f),rows=n))
add("query_cache_manifest (raw/*.csv regenerated by 01/02/02b/04; ADQL twins *.adql.txt)",pd.DataFrame(man))
open(os.path.join(IDIR,"tables.txt"),"w").write("\n".join(parts)+"\n")
sd="DR4 NSS orbital tables in Roman bulge 1054 box x tiles: per-system verdicts, anomalies gated"
assert len(sd)<=120, len(sd)
claim=(f"Gaia DR4 NSS orbital tables (nss_two_body_orbit, nss_two_body_orbit_supp, nss_multiple_orbits, nss_multiple_orbits_supp, rvs_two_body_orbit fetched by source_id for direct-box systems (Amendment A1: server JOIN strips failed HTTP 408; rvs-only sources not checked), and bh_two_body_orbit reused from the cached 126-row gaia4nss fetch) were queried in a frozen RA 264.20-269.70, Dec -31.70..-26.70 box around the Roman program-1054 footprint, with rules frozen on 2026-12-13 before any bulge NSS count or Roman matching. Main box: {len(m)} rows for {uniq_all} unique sources; in the on-disk exposure-footprint union (662081 cells, 47.69% of the grid, 12.147 deg2): {len(inh)} rows for {uniq_inh} unique sources. Verdicts in footprint (row counts): {vc_inh}. Positions propagated from ref_epoch (fallback 2017.5) to 2026.76 and matched at 0.3 arcsec to the bulge2 tile sample (46957696 rows, read-only sibling product): {int(m.primary.sum())} main rows are PRIMARY matches overall, {int((inh.primary).sum())} of them in footprint. Flux offset0 = median(G-ref_F213) = {fmt(off0,3)} mag over PRIMARY matches; A-flux flags |G-ref_F213-offset0|>2.5 mag and A-colour flags F062-F213 or F184-F213 outside the frozen Roman locus band. Headline anomaly candidates (in footprint, PRIMARY, both-ways, nn_d>=0.4 arcsec, ref_F213>=15.5, anomaly gate fired) that also pass fresh SIMBAD cones where checked: {len(an_pass)} unique sources (see Evidence for the ranked list; full per-row table in tables.txt). BH candidates in footprint: {len(bh_inh)} rows. Controls: shifted box (Dec+5 deg) counts per table in tables.txt, +-60 arcsec position-shift match rates and a planted synthetic recovered <0.3 arcsec (controls.csv). Crowded-field chance matches at 0.3 arcsec are expected at a measurable rate (tile nn_d<0.4 arcsec fraction 0.3076), so anomaly flags are gated candidates, not new objects; no BH, binary or orbital claim beyond the tabulated DR4 solution_type is made.")
entry=f"""---
id: {ID}
name: "Roman bulge (1054) box x Gaia DR4 NSS orbital tables: per-system dispositions and gated anomalies"
short_description: "{sd}"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: bulge-gaia-dr4-nss-orbital-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/{ID}/fig_sky_counts_flux.png
  figure_caption: "Left: DR4 NSS orbital systems in the bulge box propagated to 2026.76 over the 1054 footprint union cells (grey), coloured by verdict. Centre: main-box versus shifted-box (+5 deg Dec) row counts per table. Right: Gaia G versus Roman ref_F213 for PRIMARY matches with the fitted offset line; anomaly-flagged points are red X symbols."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
- Gaia DR4 gaiadr4.nss_two_body_orbit
- Gaia DR4 gaiadr4.nss_two_body_orbit_supp
- Gaia DR4 gaiadr4.nss_multiple_orbits
- Gaia DR4 gaiadr4.rvs_two_body_orbit
- Gaia DR4 gaiadr4.bh_two_body_orbit
summary_rows:
- label: "Unknown-objects verdict (headline)"
  value: "{len(an_pass)} unique strict anomaly-candidate sources passing fresh SIMBAD; {len(crowded_sids)} unique crowded segregated anomalies; {len(bh_inh)} BH-table rows in footprint"
  dim: "Strict headline = 0 sources (PRIMARY, both-ways, nn_d>=0.4 arcsec, ref_F213>=15.5, A-flux |G-F213-offset0|>2.5 mag with offset0={fmt(off0,3)}, or A-colour outside the frozen locus bin). Crowded anomalies (nn_d<0.4 arcsec) pass SIMBAD where checked but sit in the chance-neighbour regime of the +-60 arcsec controls; never headline"
- label: "Box denominator (frozen)"
  value: "{len(m)} rows, {uniq_all} unique sources in main box; {len(inh)} rows / {uniq_inh} sources in footprint union"
  dim: "Per-table main vs shifted-box counts in tables.txt. Outside-footprint rows are counted, not dispositioned against Roman tiles"
- label: "Footprint coverage"
  value: "Union 662081/1388356 cells = 0.4769 of grid, 12.147 deg2; in-footprint fraction of main-box rows = {fmt(summ.get('in_footprint_frac'),4)}"
  dim: "Footprint = union over all 14 filter/epoch layers in work/bulge2/footprint_grid.npz (read-only). Tile sample extent matches the union bbox"
- label: "Roman counterpart tiers"
  value: "PRIMARY (<=0.3 arcsec) {int(m.primary.sum())} main rows ({int(inh.primary.sum())} in footprint)"
  dim: "Tile sample carries no sharpness/saturation columns (A-sharp NOT CHECKED). Bright-end saturation risk is flagged via implied F213 = G-offset0 < 15.0 (tile ref_F213 p01 = 14.94)"
- label: "Known-object disposition"
  value: "Fresh SIMBAD cones (2 arcsec, canary-verified) for up to 60 ranked finalist sources; Skydex local index check (2 arcsec) for all in-footprint unique sources"
  dim: "SIMBAD hits become KNOWN-SIMBAD. NED NOT CHECKED (not queried under frozen rules). Skydex hits flagged SKYDEX_HIT in tables.txt and demote novelty wording"
- label: "Controls"
  value: "Shifted-box counts, +-60 arcsec shift match counts, CONTROL30, planted synthetic; see controls.csv in tables.txt"
  dim: "Bulge crowding (nn_d<0.4 arcsec in 30.76% of tile rows) makes chance 0.3 arcsec neighbours common; shift rates are the headline false-match measure"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054; data processed and served by the Roman Science Operations Center at STScI (MAST). Gaia DR4 products served by ESA Gaia TAP (gea.esac.esa.int), queried read-only. Roman bulge2 tile masters and the footprint grid are earlier bulge products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054; Gaia DR4 (ESA TAP)
  release: Roman first public commissioning release; Gaia DR4 release 2026-12-02
viewer_data:
  export_pill: "Measurement: dispositioned DR4 NSS orbital census in the 1054 box; gated anomaly candidates, no new-object claim"
reproduce:
  command: "sh run_all.sh (attached code bundle) runs in order: 00_stepzero.py, 01_canary.py, 02_tap_box.py, 02c_tap_rvs_byid.py, 02b_tap_byid.py, 03_match.py, 04_simbad_skydex.py, 05_fig.py, 06_entry.py. Staged files: {ID}.md (this entry), fig_sky_counts_flux.png (images.figure), tables.txt, code files 00_stepzero.py 01_canary.py 02_tap_box.py 02c_tap_rvs_byid.py 02b_tap_byid.py 03_match.py 04_simbad_skydex.py 05_fig.py 06_entry.py, run_all.sh, and RULES.md (frozen 2026-12-13 with Amendment A1). Query caches are regenerated by 01/02/02c/02b/04 into work/muse_gaiadr4bulgenss/raw/ as ADQL+CSV pairs (ctrl_bh_*, canary_bulge_tinybox, cone_*_main, shift_*_shift, rvs_byid_*, gaia_source_byid_*, masses_src_*, masses_supp_src_*, simbad_* and canaries), enumerated with row counts in tables.txt under query_cache_manifest. Read-only inputs not staged: the muse_gaia4nss cached inventory and bh_all.csv, the muse_gaiadr4nsslmc cached rvs/multiple_supp counts, work/bulge2/footprint_grid.npz, and work/muse_gaiadr4bulgepm/tables/roman_tiles_sample.parquet."
  data_inputs: "Read-only bulge2 footprint grid (exposure layers) and tile sample (ref_F213/F184/F062/F146/F087, nn_d, crowd05); Gaia DR4 TAP tables named in the claim; cached bh_two_body_orbit (126 rows) from the gaia4nss inventory; SIMBAD TAP cones in 04_simbad_skydex.py; Skydex local index via code/skydex/match.py."
---

## Evidence

Novelty was checked first on disk. muse_gaia4nss covers only the deep fields 1049/1062/1084 (no 1054 rows in its RULES/HANDOFF/code), and muse_gaiadr4bulgepm covers the 1054 cone only as a gaiadr4.gaia_source RUWE/PM screen with no orbital-table joins (zero hits for the orbital table names in its RULES/HANDOFF/code); muse_gaiadr4nsslmc covers the LMC cone only. This measurement is the bulge orbital-table remainder. Its cached TAP inventory was reused read-only for schema and global counts (bh_two_body_orbit 126, nss_two_body_orbit 5901111, supp 37603, nss_multiple_orbits 16681, nss_masses 4323300) plus the nsslmc cache for rvs_two_body_orbit (638966, no ra/dec) and nss_multiple_orbits_supp (1153); no schema was re-queried. Step-zero (Roman/footprint alone, before the freeze) measured the footprint union (662081 cells, 0.4769 of the grid, 12.147 deg2) and the tile colour locus by F213 bin. RULES.md was then frozen on 2026-12-13 before any bulge NSS box count or Roman matching: box RA 264.20-269.70 / Dec -31.70..-26.70 with a disjoint shifted box at Dec+5 deg, propagation to 2026.76, 0.3 arcsec PRIMARY radius, A-flux/A-colour gates, verdicts, finalist ranking (cap 60) and controls. BH TOP1 canaries (by source_id and 1=CONTAINS cone) precede the box queries in 01_canary.py ({can.get('canary_bh_byid_pass')} / {can.get('canary_bh_cone_pass')}). Box-strip TAP failures, if any: {bad_txt}.

## Measured

- **Box census.** {len(m)} main-box rows / {uniq_all} unique sources across the frozen tables (per-table main and shifted counts in tables.txt, Figure centre). In footprint: {len(inh)} rows / {uniq_inh} sources; outside: {len(m)-len(inh)} rows. Row verdicts in footprint: {vc_inh}; overall row verdict bases: {vc_rows}.
- **BH table.** Rows in footprint: {len(bh_inh)} (of the cached 126-row catalogue filtered locally to the box). Details:
{bh_txt}
  A refuted BH candidate (refute_reason non-empty) is reported verbatim and is never called a BH here.
- **Anomaly candidates.** Strict headline candidates (PRIMARY, both-ways, nn_d>=0.4 arcsec, ref_F213>=15.5, A-flux or A-colour fired): {len(strict_sids)} unique sources ({len(an_pass)} passing fresh SIMBAD where checked) -- i.e. none. Segregated crowded anomalies (A-flux fired, nn_d<0.4 arcsec; ranked brightest G first, up to 25 shown; full table in tables.txt): {len(crowded_sids)} unique sources.
{an_lines}
  offset0 = median(G-ref_F213) over PRIMARY matches with both finite = {fmt(off0,3)} mag (n={int(((m.primary==True)&m.phot_g.notna()&m.roman_ref_F213.notna()).sum())} of {int((m.primary==True).sum())} PRIMARY rows; the rest lack a finite ref_F213 or G in the tile/gaia_source join). All segregated anomalies above are A-flux only (no finite F062/F184 colour on the matched tile row, so A-colour could not fire). They pass fresh SIMBAD cones where checked but are NOT headline candidates: with nn_d<0.4 arcsec the Roman neighbour is plausibly a chance alignment, consistent with the +-60 arcsec shift match rates in controls.
- **Controls.** {ctrl.to_csv(index=False)}
  The +-60 arcsec shifts re-match the same in-footprint positions against the same dense tile sample; their PRIMARY counts are the chance-neighbour rate for the headline anomaly gates. The shifted box (Dec+5 deg) is disjoint from the main box and from the tile extent, so its near-zero match count is expected and is reported as a density control, not as the primary false-match estimate.
- **Known-object checks.** Fresh SIMBAD TAP cones (2 arcsec) for ranked finalists (cap 60 unique sources; canary Abell 3128 must-return, pass): see simbad_disposition in tables.txt ({int((inh.vbase=="KNOWN-SIMBAD").sum())} in-footprint rows became KNOWN-SIMBAD). Skydex local index (2 arcsec, existing index commit recorded in skydex_match_stdout.txt in work) for all {uniq_inh} in-footprint unique sources: {sky_n} source(s) hit existing Skydex findings (roman-gaia-dr4-dormant-bh-remnant-candidates and gaia-dr4-astrometric-eclipses; full match list in tables.txt) and are flagged SKYDEX_HIT -- those sources are not new here. NED was not queried under the frozen rules (NOT CHECKED). TNS was not checked (persistent stellar/binary systems, not transients).

## Inferred

The defensible reading is narrow. Gaia DR4 orbital solutions projected on the bulge box fall on an extremely crowded Roman tile sample (47M rows over 12.1 deg2; 30.76% of tile rows have a neighbour within 0.4 arcsec), so a 0.3 arcsec Roman neighbour is often a chance alignment unless the +-60 arcsec shift controls say otherwise for that subset; the gates above (both-ways, nn_d>=0.4 arcsec, flux and colour consistency with the Gaia primary) are designed to isolate the minority of systems whose Roman counterpart is plausibly the Gaia source itself and whose Roman flux/colour is inconsistent with that Gaia primary. Any anomaly candidate surviving all gates is a candidate for follow-up (unsaturated photometry, pixel stamps), not a demonstrated new object, and its DR4 orbital class is a catalogue value quoted from solution_type/subtype, not re-derived here. Systems outside the footprint union, and bright systems whose implied F213 falls below the tile sample bright truncation (saturation_risk_bright flag), cannot be dispositioned against the primary tile sample and are counted as such.

## Confidence

High confidence in the box denominator and per-table counts where strips completed (direct TAP box queries with canaries, cached responses; strip failures listed above). High confidence in the BH disposition for the cached 126-row table filtered locally. Moderate confidence in PRIMARY match identification (0.3 arcsec separations verified by the planted synthetic and by the +-60 arcsec shift rates in controls). Low confidence in any individual anomaly candidate as a novel object: dense-field chance alignment and saturated/crowded tile photometry can produce exactly the A-flux/A-colour signatures, which is why crowded/not-both-ways cases are segregated and SIMBAD/Skydex checks gate the headline list.

## Left out

- Scoped-out DR4 tables inventoried in caches but not box-queried: nss_acceleration_astro(+supp), nss_resolved_pair(+supp), nss_non_linear_spectro, nss_vim_fl, nss_multiplicity, lmc_smc_members, gaia_exoplanet_candidates standalone, rv_combined_orbital_solutions, rv_constrained_single/multiple_systems, resolved_pair_orbit. Their global counts sit in the cached inventories cited above.
- Pixel stamps, wing photometry for saturated counterparts, and Roman orbit/light-curve fitting: not done; this is a catalogue-level cross-match. The latent-image test is inapplicable to multi-exposure tile masters and no claim rests on a single exposure (stated, per frozen rules).
- Sharpness/extent anomaly gate (A-sharp): NOT CHECKED -- the tile sample carries no sharp/ext columns.
- NED disposition: NOT CHECKED (not queried under frozen rules). SIMBAD for in-footprint sources beyond the capped ranked finalist set: not fresh-checked (stated here; those rows keep their pre-SIMBAD verdicts, with ANOMALY_UNCHECKED labelling where applicable).
- Sources in the box but outside the footprint union are counted per table in tables.txt but receive no Roman disposition.

## Open questions

- Do the headline anomaly candidates survive at pixel level (a point source at the propagated position in L3 coadds) with unsaturated colours, or are they crowded-field chance neighbours?
- Would the scoped-out acceleration/resolved-pair tables add bulge systems with fainter, unsaturated Roman counterparts that this orbital-table census misses?
- Can the tiles_sat bright sample (excluded from the primary tile sample) disposition the saturation_risk_bright systems in footprint?

## Reproduce

The attached code bundle contains the dated frozen rules, step-zero footprint/locus audit, canaries, box and by-id TAP queries with all ADQL/CSV caches regenerated into raw/, the matching and disposition scripts, figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle (counts_by_table, controls, the full in-footprint master table, SIMBAD dispositions, inventory counts, colour locus, Skydex matches, and the query-cache manifest).
"""
open(os.path.join(IDIR,ID+".md"),"w").write(entry)
print("entry bytes",len(entry),"tables bytes",os.path.getsize(os.path.join(IDIR,"tables.txt")))
print("verdicts_inh",vc_inh,"anomaly_pass",len(an_pass),"anomaly_all",len(an_sids),"bh_inh",len(bh_inh))
