import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
REST={"Ha":656.28,"NII6583":658.34,"OIII5007":500.69,"OIII4959":495.89,"Hb":486.13,"OII3727":372.72,"SIII9531":953.14,"SIII9069":906.87,"HeI10830":1083.0,"Pagamma":1093.8,"Pabeta":1282.2,"FeII12567":1256.7}
F=pd.read_csv("work/muse_grism/final_passers_table.csv")
rows=[]
for r in F.itertuples():
    z=np.load(f"work/muse_grism/spec/stack/GRISM_{r.cid}.npz",allow_pickle=False)
    lam=z["lam"]; sn=np.where(z["sigma"]>0,z["flux"]/z["sigma"],np.nan)
    def mx(lo,win=10):
        k=np.abs(lam-lo)<=win
        return float(np.nanmax(sn[k])) if k.sum() and np.isfinite(sn[k]).any() else np.nan
    def argmx(lo,win=10):
        k=np.abs(lam-lo)<=win
        return float(lam[k][np.nanargmax(sn[k])]) if k.sum() else np.nan
    out=dict(cid=r.cid,lam_grism=r.lam_nm,verdict_wave1=r.verdict)
    for hyp,rest_main in [("HA",656.28),("OIII",500.69)]:
        zz=r.lam_nm/rest_main-1; out[f"z_{hyp}"]=zz
        for nm,rest in REST.items():
            lo=rest*(1+zz)
            if not (1000<=lo<=1930) or nm==("Ha" if hyp=="HA" else "OIII5007"): continue
            out[f"{hyp}_{nm}_sn10"]=mx(lo,10); out[f"{hyp}_{nm}_lam10"]=argmx(lo,10)
    rows.append(out)
R=pd.DataFrame(rows)
cols=["cid","lam_grism","verdict_wave1","z_HA","HA_OIII5007_sn10","HA_OIII5007_lam10","HA_OIII4959_sn10","HA_Hb_sn10","HA_NII6583_sn10","HA_OII3727_sn10","z_OIII","OIII_OIII4959_sn10","OIII_OIII4959_lam10","OIII_Hb_sn10","OIII_Ha_sn10","OIII_OII3727_sn10"]
R[cols].to_csv("work/muse_linesynth/grism_secondary_sn.csv",index=False)
pd.set_option("display.width",250)
print(R[cols].round(2).to_string(index=False))
