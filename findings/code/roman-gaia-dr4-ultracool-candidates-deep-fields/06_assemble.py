import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, glob
p=pd.read_csv("work/muse_gaiadr4ucool/results/preliminary_passers.csv")
try:
    e=pd.read_csv("work/muse_gaiadr4ucool/results/bprp_errors.csv"); p=p.merge(e,on=["source_id","prog"],how="left",suffixes=("","_tap"))
except Exception as ex: p["sigma_bprp"]=np.nan; print("bprp merge fail",ex)
try:
    px=pd.read_csv("work/muse_gaiadr4ucool/pixel_log.csv")
    px=px[px.status=="OK"].copy()
    # label sid last6
    px["source_id_tail"]=px.label.str.replace("sid","")
    p["tail6"]=p.source_id.astype(str).str[-6:]
    # pixel log rid = rom_rid, prog key safer: merge on prog+rid
    px2=px.rename(columns={"rid":"rom_rid"})
    p=p.merge(px2[["prog","rom_rid","peak_off_px","centre_frac","second_ratio","file"]],on=["prog","rom_rid"],how="left",suffixes=("","_px"))
except Exception as ex: print("pixel merge fail",ex); p["peak_off_px"]=np.nan; p["second_ratio"]=np.nan
# gaia4pm known
known_ids=set()
for f in ["work/muse_gaia4pm/candidates_new.csv","work/muse_gaia4pm/candidates.csv"]:
    try:
        d=pd.read_csv(f); col="g_id" if "g_id" in d else "source_id"; known_ids|=set(d[col].astype("int64").tolist())
    except Exception as ex: print(f,ex)
p["known_gaia4pm"]=p.source_id.astype("int64").isin(known_ids)
# skydex matches if present
p["skydex_hit"]=""
try:
    s=pd.read_csv("work/muse_gaiadr4ucool/results/skydex_matches.csv")
    print("skydex cols",s.columns.tolist(),len(s))
    # match.py output format inspected at runtime; store repr per label if columns allow
    if "label" in s.columns:
        mp={str(r.label):str(r.to_dict())[:300] for r in s.itertuples()}
        # our skydex_input label = sid tail? 04_checks copies label from input csv; we will feed label=full source_id
        for i,r in p.iterrows():
            for k in [str(r.source_id),str(r.tail6)]:
                if k in mp: p.loc[i,"skydex_hit"]=mp[k]
except Exception as ex: print("skydex merge fail",ex)
# simbad/ned if present
p["simbad_ned"]=""
try:
    s=pd.read_csv("work/muse_gaiadr4ucool/results/simbad_ned_matches.csv")
    mp={str(r.label):f"simbad_n={r.simbad_n} {r.simbad_names} | ned_n={r.ned_n} {r.ned_names}"[:500] for r in s.itertuples()}
    for i,r in p.iterrows():
        if str(r.source_id) in mp: p.loc[i,"simbad_ned"]=mp[str(r.source_id)]
except Exception as ex: print("simbad merge fail",ex)
# skydex min sep per query
p["skydex_min_sep"]=np.nan; p["skydex_finding"]=""
try:
    s=pd.read_csv("work/muse_gaiadr4ucool/results/skydex_matches.csv")
    for sid,g in s.groupby(s[q] if False else s.columns[0]):
        i=p[p.source_id.astype(str)==str(sid)]
        if len(i):
            j=g.sep_arcsec.idxmin(); p.loc[i.index[0],"skydex_min_sep"]=float(g.loc[j,"sep_arcsec"]); p.loc[i.index[0],"skydex_finding"]=str(g.loc[j,"finding_id"])
except Exception as ex: print("skydex parse",ex)
# simbad separations (04b)
p["simbad_min_sep"]=np.nan; p["simbad_nearest"]=""
try:
    s=pd.read_csv("work/muse_gaiadr4ucool/results/simbad_separations_headline.csv")
    for sid,g in s.groupby("source_id"):
        i=p[p.source_id==sid]
        if len(i):
            j=g.sep_arcsec.idxmin(); p.loc[i.index[0],"simbad_min_sep"]=float(g.loc[j,"sep_arcsec"]); p.loc[i.index[0],"simbad_nearest"]=f"{g.loc[j,"main_id"]} ({g.loc[j,"otype"]})"
except Exception as ex: print("simbad sep parse",ex)
p["R3_headline_nearby"]=((p.pm_tot>=20)|(p.plx_snr>=10))
p["bprp_err_pass"]=p.sigma_bprp<=0.20
p["pixel_pass"]=(p.peak_off_px<=5.5)&(p.second_ratio<0.5)
p["sep_lt_0p1"]=p.sep_arcsec<0.1
def verdict(r):
    if r.known_gaia4pm: return "known_gaia4pm"
    if pd.notna(r.get("simbad_min_sep")) and r.simbad_min_sep<2.0: return "known_simbad"
    if pd.notna(r.get("skydex_min_sep")) and r.skydex_min_sep<2.0: return "known_skydex"
    if not r.R3_headline_nearby: return "TierB_no_R3"
    if not (r.bprp_err_pass==True): return "fail_bprp_error_or_NOTCHECKED"
    if not (r.pixel_pass==True): return "fail_pixel"
    if str(r.prog)=="1084": return "tentative_1084_shuffle_no_excess"
    if str(r.skydex_hit).strip().startswith("{") and "2." in str(r.skydex_hit): pass
    return "HEADLINE_UNKNOWN"
p["verdict"]=p.apply(verdict,axis=1)
# single epoch flag (1084 nvis, else nep)
p["single_epoch"]=np.where(p.prog.astype(str)=="1084", p.rom_nvis.fillna(9)<=1, p.rom_nep.fillna(9)<=1)
p["dist_pc_inferred"]=np.where(p.plx_snr>=3,1000.0/p.parallax,np.nan)
p=p.sort_values(["verdict","prog","bp_rp"],ascending=[True,True,False])
p.to_csv("work/muse_gaiadr4ucool/results/verdicts.csv",index=False)
print(p.groupby("verdict").size().to_string())
cols=["prog","verdict","source_id","rom_rid","phot_g_mean_mag","bp_rp","sigma_bprp","pm_tot","parallax","plx_snr","rom_mag_f158","sep_arcsec","peak_off_px","second_ratio","known_gaia4pm","single_epoch"]
cols=[c for c in cols if c in p.columns]
print(p[cols].to_string(index=False))
with open("work/muse_gaiadr4ucool/results/verdict_counts.json","w") as f: json.dump(p.groupby("verdict").size().to_dict(),f,indent=1)
