import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Merge pixel (automated per stamp + visual adjudication of BOTH stamps),
# cones, skydex, dedupe, latent -> verdicts + UNKNOWN headline table (RULES).
import numpy as np, pandas as pd
OUT="work/muse_1007orphan"
F=pd.read_csv(f"{OUT}/finalists_pixel.csv")
P=pd.read_csv(f"{OUT}/pixel_log.csv") if os.path.exists(f"{OUT}/pixel_log.csv") else pd.DataFrame()
C=pd.read_csv(f"{OUT}/cone_disposition.csv") if os.path.exists(f"{OUT}/cone_disposition.csv") else pd.DataFrame()
try: SK=pd.read_csv(f"{OUT}/skydex_matches.csv")
except Exception: SK=pd.DataFrame(columns=["query"])
DD=pd.read_csv(f"{OUT}/dedupe.csv") if os.path.exists(f"{OUT}/dedupe.csv") else pd.DataFrame()
L=pd.read_csv(f"{OUT}/latent_check.csv") if os.path.exists(f"{OUT}/latent_check.csv") else pd.DataFrame()
LA=pd.read_csv(f"{OUT}/latent_allfilter.csv") if os.path.exists(f"{OUT}/latent_allfilter.csv") else pd.DataFrame()
V=pd.read_csv(f"{OUT}/pixel_visual.csv") if os.path.exists(f"{OUT}/pixel_visual.csv") else pd.DataFrame(columns=["rid","visual_best","visual_first","visual_note"])
def midx(df): return df.set_index("rid") if len(df) and "rid" in df.columns else pd.DataFrame()
Cm,DDm,Lm,Vm,LAm=midx(C),midx(DD),midx(L),midx(V),midx(LA)
def pget(rid,kind,col):
    if len(P)==0: return np.nan
    s=P[(P.rid==rid)&(P.kind==kind)]
    return s[col].iloc[0] if len(s) else np.nan
rows=[]
for _,r in F.iterrows():
    rid=int(r.rid); row=dict(rid=rid,ra=float(r.ra),dec=float(r.dec),mag=float(r.mag),stratum=r.stratum,
      n_det=int(r.n_det),n_exp=int(r.n_exp),n_first=float(r.n_first),sharp_med=float(r.sharp_med),nn_arcsec=float(r.nn_arcsec),
      dr3_dprop=float(r.dr3_dprop),dr4_dprop=float(r.dr4_dprop),dr3_dcat=float(r.dr3_dcat),dr4_dcat=float(r.dr4_dcat),
      dr3_g=float(r.dr3_g) if "dr3_g" in r else np.nan,dr4_g=float(r.dr4_g) if "dr4_g" in r else np.nan)
    row["pixel_best_auto"]=str(pget(rid,"best","verdict")); row["pixel_first_auto"]=str(pget(rid,"first","verdict"))
    row["centroid_best_px"]=float(pget(rid,"best","centroid_off_px")); row["centroid_first_px"]=float(pget(rid,"first","centroid_off_px"))
    row["stamp_best"]=str(pget(rid,"best","stamp")) if pd.notna(pget(rid,"best","stamp")) else ""
    row["stamp_first"]=str(pget(rid,"first","stamp")) if pd.notna(pget(rid,"first","stamp")) else ""
    row["visual_best"]=Vm.loc[rid,"visual_best"] if rid in Vm.index else "UNVIEWED"
    row["visual_first"]=Vm.loc[rid,"visual_first"] if rid in Vm.index else "UNVIEWED"
    row["visual_note"]=Vm.loc[rid,"visual_note"] if rid in Vm.index and "visual_note" in Vm.columns else ""
    row["simbad_minsep"]=float(Cm.loc[rid,"simbad_minsep"]) if rid in Cm.index else np.nan
    row["simbad_verdict"]=Cm.loc[rid,"simbad_verdict"] if rid in Cm.index else "NOT_RUN"
    row["ned_minsep"]=float(Cm.loc[rid,"ned_minsep"]) if rid in Cm.index else np.nan
    row["ned_verdict"]=Cm.loc[rid,"ned_verdict"] if rid in Cm.index else "NOT_RUN"
    hits=SK[SK[chr(113)+"uery"].astype(str)==str(rid)] if len(SK) else SK
    row["skydex_hits"]=int(len(hits))
    for c in DD.columns:
        if c=="rid": continue
        row["dedupe_"+c]=float(DDm.loc[rid,c]) if rid in DDm.index and c in DD.columns else np.nan
    row["latent"]=Lm.loc[rid,"latent"] if rid in Lm.index else "NOT_RUN"
    row["latent_allfilter"]=LAm.loc[rid,"latent_allfilter"] if rid in LAm.index else "NOT_RUN"
    row["latent_allfilter_hits"]=float(LAm.loc[rid,"allfilter_hits"]) if rid in LAm.index else np.nan
    pix_ok=(row["visual_best"]=="PASS") and (row["visual_first"]=="PASS")
    ned_nc=not (row["ned_minsep"]==row["ned_minsep"])
    sim_ok=pd.notna(row["simbad_minsep"]) and row["simbad_minsep"]>=2
    ned_ok=pd.notna(row["ned_minsep"]) and row["ned_minsep"]>=2
    sky_ok=row["skydex_hits"]==0
    ded_ok=True
    for c in DD.columns:
        if c=="rid": continue
        v=row.get("dedupe_"+c,np.nan)
        if v==v and v<2: ded_ok=False
    lat_ok=(row["latent"]=="PASS") and (row["latent_allfilter"]=="PASS")
    if pix_ok and sim_ok and ned_ok and sky_ok and ded_ok and lat_ok: verd="UNKNOWN"
    elif pix_ok and sim_ok and sky_ok and ded_ok and lat_ok and ned_nc: verd="UNKNOWN-NED-NOT-CHECKED"
    elif row["visual_best"]=="FAIL" or row["visual_first"]=="FAIL": verd="PIXEL-FAIL"
    elif row["visual_best"]=="UNCLEAR" or row["visual_first"]=="UNCLEAR": verd="PIXEL-UNCLEAR"
    elif row["pixel_best_auto"]=="nan" or row["visual_best"]=="UNVIEWED" or row["visual_first"]=="UNVIEWED": verd="NO-STAMP"
    elif not sky_ok: verd="KNOWN-SKYDEX"
    elif not ded_ok: verd="KNOWN-DEDUPE"
    elif (row["simbad_minsep"]==row["simbad_minsep"] and row["simbad_minsep"]<2) or (row["ned_minsep"]==row["ned_minsep"] and row["ned_minsep"]<2): verd="KNOWN-CONE"
    elif not (sim_ok and ned_ok): verd="NOT-CHECKED-CONE"
    elif not lat_ok: verd="LATENT-SUSPECT"
    else: verd="UNVIEWED"
    row["verdict"]=verd; rows.append(row)
T=pd.DataFrame(rows); T.to_csv(f"{OUT}/verdicts.csv",index=False)
U=T[T.verdict.str.startswith("UNKNOWN")]; U.to_csv(f"{OUT}/unknown_objects.csv",index=False)
print(T[["rid","mag","stratum","pixel_best_auto","pixel_first_auto","visual_best","visual_first","simbad_minsep","ned_minsep","skydex_hits","latent","verdict"]].to_string(index=False))
print("UNKNOWN n=",len(U))
