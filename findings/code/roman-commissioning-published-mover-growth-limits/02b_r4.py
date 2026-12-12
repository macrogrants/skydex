import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
src=open("code/muse_activeast/02_measure_cat.py").read()
head=src.split("L=[]")[0]
g={}; exec(head,g)
process=g["process"]; COLS=g["COLS"]
OUT="work/muse_activeast"
cm=pd.read_csv("work/muse_comets/measurements.csv")
r4=cm[cm.desig.str.startswith("C/2024 R4")]
pc=[]; L=[]
def P(s): print(s,flush=True); L.append(s)
for r in r4.itertuples():
    fn=f"work/muse_comets/catcache/{r.exp}_wfi{int(r.det):02d}_{r.filt}_cat.parquet"
    cat=pd.read_parquet(fn,columns=COLS)
    # ephemeris position has no catalogue centroid: use ra/dec branch (1 arcsec), same branch as CT1 rows
    res,cout=process(cat,np.nan,np.nan,float(r.ra_used),float(r.dec_used),r.label)
    res.update(exp=r.exp,filt=r.filt,det=int(r.det)); pc.append(res)
    P(f"R4 {r.exp} det{int(r.det)}: match={res.get('match_ok')} sep_arcsec_equiv_px={res.get('sep_px',np.nan):.2f} G16={res.get('G16',np.nan):.3f} ctrl_med={res.get('G16_ctrl_median',np.nan):.3f} excess={res.get('G16_excess',np.nan):+.3f} sig={res.get('G16_excess_sig',np.nan):.3f} z={res.get('G16_z',np.nan):.1f} G84excess={res.get('G84_excess',np.nan):+.3f} z84={res.get('G84_z',np.nan):.1f} nctrl={res.get('n_controls')}")
pd.DataFrame(pc).to_csv(f"{OUT}/positive_control_r4.csv",index=False)
r4pass=any((p.get("G16_excess",-9)>=0.20 and p.get("G16_z",0)>=5) for p in pc)
P(f"R4 POSITIVE CONTROL (ra/dec 1arcsec branch) pass: {r4pass}")
open(f"{OUT}/positive_control_r4_summary.txt","w").write("\n".join(L)+"\n")
