import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
p=pd.read_parquet("work/muse_deepwidebin/pairs_all.parquet")
p["min_plx_snr"]=np.minimum(p.plx_snr1,p.plx_snr2); p["dmu_over_sig"]=p.dmu/p.sig_vec
p.to_parquet("work/muse_deepwidebin/pairs_all.parquet",index=False)
# widepairs dedup: match component positions (Roman epoch ra_a etc) within 2arcsec, both comps
wp=pd.read_csv("work/muse_widepairs/tables/pairs_passing_primary.csv")
def near(ra1,dec1,ra2,dec2):
    return np.hypot((ra1-ra2)*np.cos(np.deg2rad(dec1)),dec1-dec2)*3600
flag=np.zeros(len(p),bool)
for _,r in wp.iterrows():
    fwd=(near(p.ra1,p.dec1,r.ra_a,r.dec_a)<2)&(near(p.ra2,p.dec2,r.ra_b,r.dec_b)<2)
    rev=(near(p.ra1,p.dec1,r.ra_b,r.dec_b)<2)&(near(p.ra2,p.dec2,r.ra_a,r.dec_a)<2)
    flag|= (fwd|rev).values
p["widepairs_overlap"]=flag
print("widepairs primary pairs",len(wp),"overlaps in our pairs_all:",int(flag.sum()),flush=True)
print(p[flag][["prog","tier","sep","dmu","ra1","dec1","ra2","dec2"]].to_string() if flag.any() else "none",flush=True)
# positive control: widepairs COSMOS primary pair components in pool?
pool=pd.concat([pd.read_parquet(f"work/muse_deepwidebin/pool_{pr}.parquet") for pr in (1049,1062,1084)])
for _,r in wp.iterrows():
    d=np.hypot((pool.ra_roman-r.ra_a)*np.cos(np.deg2rad(r.dec_a)),pool.dec_roman-r.dec_a)*3600
    print("WP component",r["name_a"],"nearest DR4pool arcsec",float(d.min()) if len(d) else None,flush=True)
    d2=np.hypot((pool.ra_roman-r.ra_b)*np.cos(np.deg2rad(r.dec_b)),pool.dec_roman-r.dec_b)*3600
    print("WP component",r["name_b"],"nearest DR4pool arcsec",float(d2.min()) if len(d2) else None,flush=True)
# headline ranking
cand=p[(p.tier=="A")&(p.min_plx_snr>=5)&(~p.widepairs_overlap)].copy()
cand=cand.sort_values(["min_plx_snr","dmu_over_sig","sep"],ascending=[False,True,True])
head=[]
for prog,sub in cand.groupby("prog"):
    used=set(); n=0
    for idx,r in sub.iterrows():
        if r.sid1 in used or r.sid2 in used: continue
        used.add(r.sid1); used.add(r.sid2); head.append(idx); n+=1
        if n>=10: break
head=cand.loc[head].copy(); head["rank_in_field"]=head.groupby("prog").cumcount()+1
head.to_csv("work/muse_deepwidebin/headline_candidates.csv",index=False)
alltab=p.copy()
alltab.to_csv("work/muse_deepwidebin/pairs_all.csv.gz",index=False)
print("TierA minSNR>=5 unique-headline per field:")
print(head.groupby("prog").size())
print(head[["prog","sep","dmu","tier","plx_snr1","plx_snr2","plx1","plx2","ra_mid","dec_mid","sid1","sid2"]].to_string())
print("DONE03")
