import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Diagnostics ONLY (no cut changes): nearest-Roman distances for unmatched in-box rows,
# why characterized/pointlike failed, distributions of matched mags/sharp/ext.
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work/muse_gaia4nss"); RAW=os.path.join(WORK,"raw")
BOXES={"1049":(149.58,150.91,1.61,2.94),"1062":(57.98,59.81,-49.93,-48.71),"1084":(261.07,267.35,72.27,73.91)}
CENTRES={"1049":(150.24,2.28),"1062":(58.89,-49.32),"1084":(264.21,73.09)}
MASTERS={"1049":"work/pm/cosmos/roman_master.parquet","1062":"work/pm/edfs1062/roman_master.parquet","1084":"work/ucd/p1084_p00/master.parquet"}
MEDYEAR={"1049":2026.862643,"1062":2026.761315,"1084":2026.848798}
M=pd.read_csv(os.path.join(WORK,"matches_all.csv"))
lines=[]
def log(s): print(s,flush=True); lines.append(s)
log("=== char/point failures ===")
for (lst,f),g in M.groupby(["list","field"]):
    log("%s %s n=%d char=%d point=%d | char-fail mag158 finite=%d sn158 med=%s | sharp med/q10/q90=%s ext med=%s"%(
        lst,f,len(g),g.characterized.sum(),g.pointlike.sum(),
        g.loc[~g.characterized,"mag_f158"].notna().sum(),
        ("%.1f"%g.loc[~g.characterized,"sn_f158"].median()) if (~g.characterized).any() else "NA",
        ("%.2f/%.2f/%.2f"%(g.sharp_med.median(),g.sharp_med.quantile(.1),g.sharp_med.quantile(.9))) if g.sharp_med.notna().any() else "NA",
        ("%.2f"%g.ext_med.median()) if g.ext_med.notna().any() else "NA"))
log("=== sep distribution quantiles (prop tier) ===")
for (lst,f),g in M.groupby(["list","field"]):
    q=g.sep_arcsec.quantile([0,.25,.5,.75,.9,.99,1]).values
    log("%s %s sep q0/25/50/75/90/99/max = %s"%(lst,f,np.round(q,4)))
log("=== unmatched in-box nearest distances ===")
matched_keys=set((a,str(b),c) for a,b,c in zip(M["list"],M["field"],M.source_id.astype(str)))
for prog in ["1049","1062","1084"]:
    master=pd.read_parquet(os.path.join(ROOT,MASTERS[prog]))
    ra0,dec0=CENTRES[prog]
    xy=np.column_stack([(master.ra.values-ra0)*np.cos(np.radians(dec0))*3600,(master.dec.values-dec0)*3600])
    tree=cKDTree(xy)
    dt=MEDYEAR[prog]-2017.5
    frames={}
    frames["EXO"]=pd.read_csv(os.path.join(RAW,"exo_joined_all.csv"))
    frames["NSS2"]=pd.read_csv(os.path.join(RAW,"nss2_%s.csv"%prog)) if os.path.exists(os.path.join(RAW,"nss2_%s.csv"%prog)) else pd.DataFrame()
    frames["NSS2S"]=pd.read_csv(os.path.join(RAW,"nss2s_%s.csv"%prog)) if os.path.exists(os.path.join(RAW,"nss2s_%s.csv"%prog)) else pd.DataFrame()
    frames["NSSM"]=pd.read_csv(os.path.join(RAW,"nssm_%s.csv"%prog)) if os.path.exists(os.path.join(RAW,"nssm_%s.csv"%prog)) else pd.DataFrame()
    ra1,ra2,dec1,dec2=BOXES[prog]
    for lst,g in frames.items():
        if len(g)==0: continue
        pra=g.ra.values+g.pmra.values*dt/(3.6e6*np.cos(np.radians(g.dec.values))); pdec=g.dec.values+g.pmdec.values*dt/3.6e6
        inbox=(pra>=ra1)&(pra<=ra2)&(pdec>=dec1)&(pdec<=dec2)&g.pmra.notna().values
        gg=g[inbox]; ppra,ppdec=pra[inbox],pdec[inbox]
        if len(gg)==0: continue
        qxy=np.column_stack([(ppra-ra0)*np.cos(np.radians(dec0))*3600,(ppdec-dec0)*3600])
        dist,idx=tree.query(qxy,k=1)
        unm=[i for i in range(len(gg)) if (lst,prog,str(int(gg.source_id.values[i]))) not in matched_keys]
        if unm:
            log("%s %s unmatched in-box n=%d nearest-dist arcsec: min=%.2f med=%.2f max=%.1f; frac<=5arcsec=%.2f <=30arcsec=%.2f"%(
                lst,prog,len(unm),dist[unm].min(),np.median(dist[unm]),dist[unm].max(),(dist[unm]<=5).mean(),(dist[unm]<=30).mean()))
            for i in unm[:200]:
                if lst in ("EXO","NSS2S","NSSM"):
                    log("  UNMATCHED %s %s sid=%d pra=%.6f pdec=%.6f nearest=%.3f arcsec gaiaG=%s period=%s"%(
                        lst,prog,int(gg.source_id.values[i]),ppra[i],ppdec[i],dist[i],
                        gg["phot_g_mean_mag"].values[i] if "phot_g_mean_mag" in gg else "NA",
                        gg["period"].values[i] if "period" in gg else "NA"))
with open(os.path.join(WORK,"diagnostics.txt"),"w") as f: f.write("\n".join(lines)+"\n")
print("DONE")
