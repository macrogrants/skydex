import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Merge pixel (auto + visual adjudication in pixel_visual.csv), cones,
# skydex -> verdicts + UNKNOWN-OBJECTS headline table.
# Latent/multi-epoch: NOT TESTED (single exposure) - carried in every row.
import json, numpy as np, pandas as pd
OUT="work/muse_1026orphan"
F=pd.read_csv(f"{OUT}/finalists_pixel.csv")
P=pd.read_csv(f"{OUT}/pixel_log.csv") if os.path.exists(f"{OUT}/pixel_log.csv") else pd.DataFrame()
C=pd.read_csv(f"{OUT}/cone_disposition.csv") if os.path.exists(f"{OUT}/cone_disposition.csv") else pd.DataFrame()
try: SK=pd.read_csv(f"{OUT}/skydex_matches.csv")
except Exception: SK=pd.DataFrame(columns=["query"])
V=pd.read_csv(f"{OUT}/pixel_visual.csv") if os.path.exists(f"{OUT}/pixel_visual.csv") else pd.DataFrame(columns=["rid","visual_verdict","visual_note"])
S=json.load(open(f"{OUT}/select_summary.json")); dr4=S["gaia_dr4_checked"]
def idx(df): return df.set_index("rid") if len(df) and "rid" in df.columns else pd.DataFrame()
Pm,Cm,Vm=idx(P),idx(C),idx(V)
rows=[]
for _,r in F.iterrows():
    rid=int(r.rid)
    row=dict(rid=rid,ra=float(r.ra),dec=float(r.dec),mag=float(r.mag),stratum=r.stratum,det=int(r.det),
        sharpness=float(r.sharpness),nn_arcsec=float(r.nn_arcsec),
        dr3_dprop=float(r.dr3_dprop),dr4_dprop=float(r.dr4_dprop) if dr4 else np.nan,
        dr3_dcat=float(r.dr3_dcat),dr4_dcat=float(r.dr4_dcat) if dr4 else np.nan,
        gaia_dr4="checked" if dr4 else "NOT_CHECKED")
    row["pixel_auto"]=Pm.loc[rid,"verdict"] if rid in Pm.index else "NO_STAMP"
    row["centroid_off_px"]=float(Pm.loc[rid,"centroid_off_px"]) if rid in Pm.index else np.nan
    row["stamp"]=Pm.loc[rid,"stamp"] if rid in Pm.index else ""
    row["visual"]=Vm.loc[rid,"visual_verdict"] if rid in Vm.index else "UNVIEWED"
    row["visual_note"]=Vm.loc[rid,"visual_note"] if rid in Vm.index else ""
    row["simbad_minsep"]=float(Cm.loc[rid,"simbad_minsep"]) if rid in Cm.index else np.nan
    row["simbad_verdict"]=Cm.loc[rid,"simbad_verdict"] if rid in Cm.index else "NOT_RUN"
    row["ned_minsep"]=float(Cm.loc[rid,"ned_minsep"]) if rid in Cm.index else np.nan
    row["ned_verdict"]=Cm.loc[rid,"ned_verdict"] if rid in Cm.index else "NOT_RUN"
    hits=SK[SK.query.astype(str)==str(rid)] if len(SK) else SK
    row["skydex_hits"]=int(len(hits))
    row["latent_multi_epoch"]="NOT_TESTED_SINGLE_EXPOSURE"
    pix_ok=(row["pixel_auto"]=="PASS") and (row["visual"]=="PASS")
    sim_ok=pd.notna(row["simbad_minsep"]) and row["simbad_minsep"]>=2
    ned_ok=pd.notna(row["ned_minsep"]) and row["ned_minsep"]>=2
    sim_nc=not pd.notna(row["simbad_minsep"]); ned_nc=not pd.notna(row["ned_minsep"])
    gaia_ok=dr4  # DR3 already in orphan definition; DR4 unchecked -> distinct verdict
    if pix_ok and sim_ok and ned_ok and row["skydex_hits"]==0 and gaia_ok: verd="UNKNOWN"
    elif row["visual"]=="FAIL" or row["pixel_auto"]=="FAIL": verd="PIXEL-FAIL"
    elif row["visual"]=="UNCLEAR": verd="PIXEL-UNCLEAR"
    elif row["pixel_auto"]!="PASS": verd="NO-STAMP"
    elif (pd.notna(row["simbad_minsep"]) and row["simbad_minsep"]<2) or (pd.notna(row["ned_minsep"]) and row["ned_minsep"]<2): verd="KNOWN-CONE"
    elif row["skydex_hits"]>0: verd="KNOWN-SKYDEX"
    elif pix_ok and not gaia_ok and sim_ok and ned_ok and row["skydex_hits"]==0: verd="UNKNOWN-GAIA_DR4-NOT-CHECKED"
    elif sim_nc or ned_nc: verd=("UNKNOWN-SIMBAD-NOT-CHECKED" if sim_nc else "UNKNOWN-NED-NOT-CHECKED") if pix_ok else "NOT-CHECKED-CONE"
    elif row["visual"]!="PASS": verd="UNVIEWED"
    else: verd="OTHER"
    row["verdict"]=verd; rows.append(row)
T=pd.DataFrame(rows); T.to_csv(f"{OUT}/verdicts.csv",index=False)
cols=["rid","ra","dec","mag","stratum","det","sharpness","nn_arcsec","dr3_dprop","dr4_dprop","dr3_dcat","gaia_dr4","pixel_auto","visual","simbad_minsep","ned_minsep","skydex_hits","latent_multi_epoch","verdict"]
U=T[T.verdict.str.startswith("UNKNOWN")]; U.to_csv(f"{OUT}/unknown_objects.csv",index=False)
print(T[["rid","mag","stratum","pixel_auto","visual","simbad_minsep","ned_minsep","skydex_hits","verdict"]].to_string(index=False))
print("UNKNOWN-family n=",len(U)); print(U.verdict.value_counts().to_dict() if len(U) else "")
