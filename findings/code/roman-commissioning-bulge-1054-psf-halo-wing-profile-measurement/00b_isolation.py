import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Step-zero-2 INVENTORY ONLY (catalogue rows/distances/fluxes from cached slim
# files; NO L2 pixels). Purpose: choose frozen mandatory-isolation cuts for the
# crowded bulge from counts only. nn>10 arcsec pool is 0 (00_stepzero), so
# isolation must be defined on the nn>3 arcsec tail + neighbour-flux sums.
import json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_bulgehalo"; PIX_AS=0.11
def main():
    exps=pd.read_csv(f"{OUT}/exposures_candidate.csv",dtype={"prog":str,"exp":str})
    recs=[]
    for _,e in exps.iterrows():
        for det in range(1,19):
            f=f"{OUT}/cat_slim/{e.exp}_wfi{det:02d}_{e.filt.lower()}.parquet"
            try: t=pd.read_parquet(f)
            except Exception as ex: print("MISSING",f,ex); continue
            flux=t.psf_flux.values.astype(float)
            mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
            snr=flux/np.where(t.psf_flux_err.values.astype(float)>0,t.psf_flux_err.values,np.nan)
            X=t.x_psf.values.astype(float); Y=t.y_psf.values.astype(float); nn=t.nn_distance.values.astype(float)
            ext=t.is_extended.fillna(False).values.astype(bool)
            base=(snr>20)&(~ext)&(X>=1020)&(X<=3068)&(Y>=1020)&(Y<=3068)&np.isfinite(X)&np.isfinite(Y)&(flux>0)
            bright=base&(mag>=16.0)&(mag<18.5)&(nn>3.0)
            if not bright.any(): continue
            fin=np.isfinite(X)&np.isfinite(Y)&(flux>0)
            pts=np.c_[X[fin],Y[fin]]; fl=flux[fin]; mg=mag[fin]
            orig=np.where(fin)[0]; pos={int(o):i for i,o in enumerate(orig)}
            tree=cKDTree(pts)
            m20=mg<20.0
            tree20=cKDTree(pts[m20]) if m20.any() else None
            for bi in np.where(bright)[0]:
                if int(bi) not in pos: continue
                pi=pos[int(bi)]; cx,cy=float(X[bi]),float(Y[bi])
                rec=dict(filt=e.filt,exp=e.exp,det=det,cat_idx=int(bi),mag=float(mag[bi]),nn=float(nn[bi]))
                for ras,lab in ((20.0,"20"),(30.0,"30"),(60.0,"60")):
                    ball=[j for j in tree.query_ball_point([cx,cy],r=ras/PIX_AS) if j!=pi]
                    rec[f"fr{lab}"]=float(np.nansum(fl[ball])/flux[bi]) if ball else 0.0
                    rec[f"n{lab}"]=int(len(ball))
                ball30=[j for j in tree.query_ball_point([cx,cy],r=30.0/PIX_AS) if j!=pi]
                rec["n20_30"]=int(np.sum(mg[ball30]<20.0)) if ball30 else 0
                rec["nbright_30"]=int(np.sum(mg[ball30]<mag[bi])) if ball30 else 0
                if tree20 is not None:
                    d,_=tree20.query([cx,cy],k=2)
                    rec["dist_mag20_as"]=float(d[1]*PIX_AS) if len(d)>1 else np.nan
                else: rec["dist_mag20_as"]=np.nan
                recs.append(rec)
            print(e.filt,e.exp[:16],det,"nn>3 bright",int(bright.sum()),flush=True)
    R=pd.DataFrame(recs); R.to_csv(f"{OUT}/isolation_inventory.csv",index=False)
    out={"n_nn3_bright":int(len(R))}
    for filt,g in R.groupby("filt"):
        out[filt]=dict(n=int(len(g)),
            fr20_q={q:float(g.fr20.quantile(q)) for q in (0,.1,.25,.5,.75,.9,1)},
            fr30_q={q:float(g.fr30.quantile(q)) for q in (0,.1,.25,.5,.75,.9,1)},
            fr60_q={q:float(g.fr60.quantile(q)) for q in (0,.1,.25,.5,.75,.9,1)},
            dist20_q={q:float(g.dist_mag20_as.quantile(q)) for q in (0,.1,.25,.5,.75,.9,1)})
    combos={
      "nn3_fr30<1": (R.fr30<1),
      "nn3_fr30<0.5": (R.fr30<0.5),
      "nn3_fr60<2": (R.fr60<2),
      "nn3_fr60<5": (R.fr60<5),
      "nn3_fr60<1": (R.fr60<1),
      "nn3_fr20<0.5": (R.fr20<0.5),
      "nn3_n20_30==0": (R.n20_30==0),
      "nn3_n20_30<=1": (R.n20_30<=1),
      "nn3_dist20>15": (R.dist_mag20_as>15),
      "nn3_dist20>10": (R.dist_mag20_as>10),
      "nn3_fr30<1_n20<=1": (R.fr30<1)&(R.n20_30<=1),
      "nn3_fr60<5_n20<=1": (R.fr60<5)&(R.n20_30<=1),
      "nn3_fr30<2_n20<=2": (R.fr30<2)&(R.n20_30<=2),
      "nn3_fr60<10_n20<=2": (R.fr60<10)&(R.n20_30<=2),
    }
    out["combos_total"]={k:int(v.sum()) for k,v in combos.items()}
    out["combos_by_filt"]={f:{k:int(((R.filt==f)&v).sum()) for k,v in combos.items()} for f in sorted(R.filt.unique())}
    json.dump(out,open(f"{OUT}/isolation_inventory.json","w"),indent=1)
    print(json.dumps(out,indent=1))
if __name__=="__main__": main()
