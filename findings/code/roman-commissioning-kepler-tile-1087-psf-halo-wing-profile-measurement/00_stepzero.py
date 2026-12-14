import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Step-zero INVENTORY ONLY (no pixel profiles): frozen exposure subsample from RULES,
# then L4 catalogue counts for the sampled exposures (all 18 detectors).
import csv, json, urllib.request, io
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
OUT="work/muse_kephalo"
INV="work/muse_kepskyflat/inventory1087.csv"  # read-only reuse
def plan():
    d=pd.read_csv(INV,dtype={"exp":str})
    assert set(d.filt.unique())=={"F146"}, d.filt.unique()
    out=[]
    for epoch,prefix in (("A","r0108701"),("B","r0108702")):
        sub=d[d.exp.str.startswith(prefix)].sort_values("start").reset_index(drop=True)
        n=len(sub)
        idx=[(i*n)//7 for i in range(7)]
        for j in idx:
            r=sub.iloc[j]
            out.append(dict(prog="1087",filt="F146",epoch=epoch,exp=str(r.exp),start=str(r.start),exptime=float(r.exptime)))
        print(f"epoch {epoch}: n={n} picked indices {idx}")
    return out
COLS=["x_psf","y_psf","psf_flux","psf_flux_err","nn_distance","is_extended","sharpness"]
def fetch(exp,filt,det):
    fl=filt.lower(); slim=f"{OUT}/cat_slim/{exp}_wfi{det:02d}_{fl}.parquet"
    if os.path.exists(slim): return pq.read_table(slim).to_pandas()
    os.makedirs(os.path.dirname(slim),exist_ok=True)
    key=f"{BASE}/1087/L4/{exp}_wfi{det:02d}_{fl}_cat.parquet"
    req=urllib.request.Request(key,headers={"User-Agent":"muse-kephalo-census/1.0"})
    with urllib.request.urlopen(req,timeout=180) as resp: data=resp.read()
    t=pq.read_table(io.BytesIO(data),columns=COLS).to_pandas()
    pq.write_table(pa.table({c:t[c].tolist() for c in COLS}),slim)
    return t
def main():
    P=plan()
    with open(f"{OUT}/exposures_candidate.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["prog","filt","epoch","exp","start","exptime"]); w.writeheader(); w.writerows(P)
    cnts={}
    for e in P:
        for det in range(1,19):
            try: t=fetch(e["exp"],e["filt"],det)
            except Exception as ex:
                print("FAIL",e["exp"],det,repr(ex)[:160],flush=True); continue
            flux=t["psf_flux"].values.astype(float); mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
            snr=flux/np.where(t["psf_flux_err"].values.astype(float)>0,t["psf_flux_err"].values,np.nan)
            nn=t["nn_distance"].values.astype(float) if "nn_distance" in t else np.full(len(t),np.nan)
            ext=t["is_extended"].fillna(False).values.astype(bool) if "is_extended" in t else np.zeros(len(t),bool)
            X=t["x_psf"].values.astype(float); Y=t["y_psf"].values.astype(float)
            fin=np.isfinite(X)&np.isfinite(Y)
            for lab,mlo,mhi in (("bright16_18.5",16.0,18.5),("faint20.5_22",20.5,22.0)):
                base=(mag>=mlo)&(mag<mhi)&(snr>20)&(~ext)&fin
                m1020=base&(X>=1020)&(X<=3068)&(Y>=1020)&(Y<=3068)&(nn>3.0)
                k=f"{e['epoch']}_{e['exp']}_F146_wfi{det:02d}_{lab}_m1020"
                cnts[k]=int(m1020.sum())
            print(e["epoch"],e["exp"][:16],det,"rows",len(t),flush=True)
    json.dump(cnts,open(f"{OUT}/stepzero_counts.json","w"),indent=1)
    for epoch in ("A","B"):
        for lab in ("bright16_18.5","faint20.5_22"):
            tot=sum(v for k,v in cnts.items() if k.startswith(f"{epoch}_") and f"_{lab}_" in k)
            dets=sum(1 for d in range(1,19) if any(v>0 for k,v in cnts.items() if k.startswith(f"{epoch}_") and f"_wfi{d:02d}_" in k and f"_{lab}_" in k))
            testable=sum(min(v,5 if lab.startswith("bright") else 1) for k,v in cnts.items() if k.startswith(f"{epoch}_") and f"_{lab}_" in k)
            print(f"epoch {epoch} {lab}: total={tot} dets_with>=1={dets}/18 capped_testable={testable}")
    print("exposures",len(P))
if __name__=="__main__": main()
