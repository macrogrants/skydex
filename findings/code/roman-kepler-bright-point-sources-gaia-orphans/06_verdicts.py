import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Merge pixel (automated + visual adjudication), cones, skydex, dedupe,
# latent -> final verdicts + UNKNOWN-OBJECTS headline table.
import numpy as np, pandas as pd
OUT="work/muse_keporphanx"
F=pd.read_csv(f"{OUT}/finalists_pixel.csv")
P=pd.read_csv(f"{OUT}/pixel_log.csv") if os.path.exists(f"{OUT}/pixel_log.csv") else pd.DataFrame()
C=pd.read_csv(f"{OUT}/cone_disposition.csv") if os.path.exists(f"{OUT}/cone_disposition.csv") else pd.DataFrame()
if os.path.exists(f"{OUT}/ned_retry_disposition.csv"):
    NR=pd.read_csv(f"{OUT}/ned_retry_disposition.csv")
    if len(C) and "rid" in C.columns and len(NR):
        C=C.drop(columns=[c for c in ("ned_n","ned_minsep","ned_verdict") if c in C.columns]).merge(NR,on="rid",how="left")
        print("NED retry overlay applied")
try: SK=pd.read_csv(f"{OUT}/skydex_matches.csv")
except Exception: SK=pd.DataFrame(columns=["query"])
DD=pd.read_csv(f"{OUT}/dedupe.csv") if os.path.exists(f"{OUT}/dedupe.csv") else pd.DataFrame()
L=pd.read_csv(f"{OUT}/latent_check.csv") if os.path.exists(f"{OUT}/latent_check.csv") else pd.DataFrame()
V=pd.read_csv(f"{OUT}/pixel_visual.csv") if os.path.exists(f"{OUT}/pixel_visual.csv") else pd.DataFrame(columns=["rid","visual_verdict","visual_note"])
def m(df,cols):
    return df.set_index("rid") if len(df) and "rid" in df.columns else pd.DataFrame()
Pm,Cm,DDm,Lm,Vm=m(P,None),m(C,None),m(DD,None),m(L,None),m(V,None)
rows=[]
for _,r in F.iterrows():
    rid=int(r.rid); row=dict(rid=rid,ra=float(r.ra),dec=float(r.dec),mag=float(r.mag),stratum=r.stratum,
        n_det=int(r.n_det),n_dates=float(r.n_dates),sharp_med=float(r.sharp_med),nn_arcsec=float(r.nn_arcsec),
        dr3_dprop=float(r.dr3_dprop),dr4_dprop=float(r.dr4_dprop),dr3_dcat=float(r.dr3_dcat),dr4_dcat=float(r.dr4_dcat),
        dr3_g=float(r.dr3_g) if "dr3_g" in r else np.nan, dr4_g=float(r.dr4_g) if "dr4_g" in r else np.nan)
    row["pixel_auto"]=Pm.loc[rid,"verdict"] if rid in Pm.index else "NO_STAMP"
    row["centroid_off_px"]=float(Pm.loc[rid,"centroid_off_px"]) if rid in Pm.index else np.nan
    row["stamp"]=Pm.loc[rid,"stamp"] if rid in Pm.index else ""
    row["visual"]=Vm.loc[rid,"visual_verdict"] if rid in Vm.index else "UNVIEWED"
    row["visual_note"]=Vm.loc[rid,"visual_note"] if rid in Vm.index else ""
    row["simbad_minsep"]=float(Cm.loc[rid,"simbad_minsep"]) if rid in Cm.index else np.nan
    row["simbad_verdict"]=Cm.loc[rid,"simbad_verdict"] if rid in Cm.index else "NOT_RUN"
    row["ned_minsep"]=float(Cm.loc[rid,"ned_minsep"]) if rid in Cm.index else np.nan
    row["ned_verdict"]=Cm.loc[rid,"ned_verdict"] if rid in Cm.index else "NOT_RUN"
    hits=SK[SK[chr(113)+"uery"].astype(str)==str(rid)] if len(SK) else SK
    row["skydex_hits"]=int(len(hits)); row["skydex_best"]=float(hits.sep_arcsec.min()) if len(hits) else np.inf
    row["dedupe_pm_d"]=float(DDm.loc[rid,"pm_kepler_d"]) if rid in DDm.index and "pm_kepler_d" in DDm.columns else np.nan
    row["dedupe_keppm_d"]=float(DDm.loc[rid,"keppmroman_passers_d"]) if rid in DDm.index and "keppmroman_passers_d" in DDm.columns else np.nan
    row["latent"]=Lm.loc[rid,"latent"] if rid in Lm.index else "NOT_RUN"
    pix_ok = (row["visual"]=="PASS") and (row["centroid_off_px"]==row["centroid_off_px"] and row["centroid_off_px"]<2.0)
    cone_ok = (pd.notna(row["simbad_minsep"]) and row["simbad_minsep"]>=2) and (pd.notna(row["ned_minsep"]) and row["ned_minsep"]>=2)
    ned_nc = not (row["ned_minsep"]==row["ned_minsep"])
    sky_ok = row["skydex_hits"]==0
    ded_ok = not ((row["dedupe_pm_d"]==row["dedupe_pm_d"] and row["dedupe_pm_d"]<2) or (row["dedupe_keppm_d"]==row["dedupe_keppm_d"] and row["dedupe_keppm_d"]<2))
    lat_ok = row["latent"]=="PASS"
    if pix_ok and cone_ok and sky_ok and ded_ok and lat_ok: verd="UNKNOWN"
    elif pix_ok and sky_ok and ded_ok and lat_ok and ned_nc and pd.notna(row["simbad_minsep"]) and row["simbad_minsep"]>=2: verd="UNKNOWN-NED-NOT-CHECKED"
    elif row["visual"]=="FAIL": verd="PIXEL-FAIL"
    elif row["visual"]=="UNCLEAR": verd="PIXEL-UNCLEAR"
    elif row["pixel_auto"]=="NO_STAMP" or row["visual"]=="UNVIEWED": verd="NO-STAMP"
    elif not sky_ok: verd="KNOWN-SKYDEX"
    elif not ded_ok: verd="KNOWN-DEDUPE"
    elif not cone_ok: verd="KNOWN-CONE" if ((row["simbad_minsep"]==row["simbad_minsep"] and row["simbad_minsep"]<2) or (row["ned_minsep"]==row["ned_minsep"] and row["ned_minsep"]<2)) else "NOT-CHECKED-CONE"
    elif not lat_ok: verd="LATENT-SUSPECT"
    else: verd="UNVIEWED"
    row["verdict"]=verd
    rows.append(row)
T=pd.DataFrame(rows)
T.to_csv(f"{OUT}/verdicts.csv",index=False)
U=T[T.verdict.str.startswith("UNKNOWN")]
U.to_csv(f"{OUT}/unknown_objects.csv",index=False)
print(T[["rid","mag","stratum","pixel_auto","visual","simbad_minsep","ned_minsep","skydex_hits","dedupe_pm_d","dedupe_keppm_d","latent","verdict"]].to_string(index=False))
print("UNKNOWN n=",len(U))
