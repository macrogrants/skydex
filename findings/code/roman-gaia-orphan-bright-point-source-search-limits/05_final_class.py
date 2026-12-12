import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
tops=[]
for prog in ("1049","1062","1084"):
    R=pd.read_parquet(f"work/muse_gaiaorphans/match_{prog}.parquet")
    q10=R[R.tier=="matched_prop1"].fwhm.quantile(0.10)
    O=pd.read_parquet(f"work/muse_gaiaorphans/orphans_triaged_{prog}.parquet")
    m=(O.tri_class=="transient-like-single-visit")&(O.nexp<=2)&(O.fwhm<q10)
    O.loc[m,"tri_class"]="artefact-spike-single-exposure"
    print(prog,"matched fwhm q10",round(float(q10),3),"relabelled spike",int(m.sum()),flush=True)
    print(O.tri_class.value_counts().to_string(),flush=True)
    O.to_parquet(f"work/muse_gaiaorphans/orphans_final_{prog}.parquet",index=False)
    O.to_csv(f"work/muse_gaiaorphans/orphans_final_{prog}.csv",index=False)
    # top subset for pixel/latent: brightest 6 single-visit-ish (incl spike), brightest 6 unexplained,
    # all likely-highPM, brightest 2 faint-below (controls)
    sel=[]
    for cls,n in [("transient-like-single-visit",6),("artefact-spike-single-exposure",6),
                  ("unexplained",6),("likely-high-PM",10),("faint-below-Gaia",2)]:
        d=O[O.tri_class==cls].sort_values("mag_f158").head(n)
        for r in d.itertuples(): sel.append((prog,cls,int(r.rid)))
    T=O[O.rid.isin([s[2] for s in sel])].copy()
    T["subset_class"]=[dict((s[2],s[1]) for s in sel).get(int(r),"?") for r in T.rid]
    tops.append(T)
    print(prog,"top subset",len(T),"\n",T[["rid","mag_f158","tri_class","subset_class"]].to_string(index=False),flush=True)
pd.concat(tops,ignore_index=True).to_csv("work/muse_gaiaorphans/top_subset.csv",index=False)
print("saved top_subset.csv")
