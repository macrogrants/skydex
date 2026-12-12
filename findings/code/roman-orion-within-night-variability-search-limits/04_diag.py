import os, json
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
OUT="./work/muse_orionvars"; W="./work/irvar"
st=pd.read_parquet(os.path.join(OUT,"groups.parquet"))
q=st[st.quality]; p=st[st["pass"]]
print("pass by has1028 rate (f146 only):")
f=q[q.filt=="f146"]
print(f.groupby("has1028")["pass"].agg(["sum","count","mean"]).to_string())
print("dm_range percentiles pass:", np.percentile(p.dm_range,[0,25,50,75,90,99,100]).round(3))
print("n dist pass:"); print(p.n.value_counts().sort_index().head(15).to_string())
print("medmag bins pass rate:")
q2=q.copy(); q2["bin"]=np.floor(q2.medmag)
print(q2.groupby("bin")["pass"].agg(["sum","count","mean"]).round(4).to_string())
print("unique cids pass",p.cid.nunique(),"cids pass in >=2 filters:", int((p.groupby("cid").size()>=2).sum()), ">=3:", int((p.groupby("cid").size()>=3).sum()))
print(p.groupby("cid").size().value_counts().sort_index().to_string())
# extremal fi: map fi to subexp/programme using exposures index + 1028 specials
ix=pd.read_csv(os.path.join(OUT,"orion_exposures_index.csv"))
fi2sub={i:ix.subexp.values[i] for i in range(len(ix))}; fi2sub[2160]="1028a"; fi2sub[2161]="1028b"
p2=p.copy(); p2["sub_bright"]=p2.fi_bright.map(fi2sub); p2["sub_faint"]=p2.fi_faint.map(fi2sub)
print("subexp at bright extremum:"); print(p2.sub_bright.value_counts().to_string())
print("subexp at faint extremum:"); print(p2.sub_faint.value_counts().to_string())
print("red subset pass rate:"); print(q.groupby("red_subset")["pass"].agg(["sum","count","mean"]).to_string())
# positive controls by position
targets={"J05345802":(83.741760,-5.633009)}
# V2455 Ori coords from irvar final table if present
try:
    fin=pd.read_csv(os.path.join(W,"cand","orion_final.csv"))
    print("final cols",list(fin.columns)[:30])
    for name in ["05345802","V2455","2455"]:
        m=fin[fin.astype(str).apply(lambda r: r.str.contains(name,case=False).any(),axis=1)] if len(fin) else fin
        print(name, len(m)); print(m.head(3).to_string())
except Exception as e: print("final err",e)
# nearest group rows for J05345802
for nm,(ra,dec) in targets.items():
    dd=np.hypot((st.ra.values-ra)*np.cos(np.radians(dec))*3600,(st.dec.values-dec)*3600)
    j=np.argmin(dd); print(nm,"nearest sep arcsec",dd[j]); print(st.iloc[np.where(st.cid.values==st.cid.values[j])[0]].to_string())
# ensemble bootstrap control (Amendment A1)
ddet=pd.read_parquet(os.path.join(W,"master","orion_det.parquet"))
