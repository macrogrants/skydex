import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Step-zero INVENTORY ONLY (no pixel profiles): frozen plan from sibling inventory + L4 counts.
import csv, json, io, urllib.request
import numpy as np, pyarrow.parquet as pq, pyarrow as pa
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
OUT="work/muse_1043halo"; PROG="1043"
COLS=["x_psf","y_psf","psf_flux","psf_flux_err","nn_distance","is_extended","sharpness"]
def plan():
    inv=json.load(open("work/muse_1043psfspatial/exposures_1043.json"))
    sel=[r for r in inv if int(r["rep"])==2]
    sel=sorted(sel,key=lambda z:(int(z["epoch"]),z["filt"],z["exp"]))
    return sel
def fetch(exp,filt,det):
    fl=filt.lower(); slim=f"{OUT}/cat_slim/{exp}_wfi{det:02d}_{fl}.parquet"
    if os.path.exists(slim): return pq.read_table(slim).to_pandas()
    os.makedirs(os.path.dirname(slim),exist_ok=True)
    key=f"{BASE}/{PROG}/L4/{exp}_wfi{det:02d}_{fl}_cat.parquet"
    req=urllib.request.Request(key,headers={"User-Agent":"muse-1043halo-census/1.0"})
    with urllib.request.urlopen(req,timeout=300) as resp: data=resp.read()
    t=pq.read_table(io.BytesIO(data),columns=COLS).to_pandas()
    pq.write_table(pa.table({c:t[c].tolist() for c in COLS}),slim)
    return t
def main():
    P=plan()
    with open(f"{OUT}/exposures_candidate.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["prog","epoch","date","roll","rep","filt","exp"])
        for r in P: w.writerow([PROG,r["epoch"],r["date"],r["roll"],r["rep"],r["filt"],r["exp"]])
    print("plan exposures",len(P),flush=True)
    for r in P: print("PLAN",r["epoch"],r["date"],r["filt"],r["exp"],flush=True)
    cnts={}
    for r in P:
        for det in range(1,19):
            try: t=fetch(r["exp"],r["filt"],det)
            except Exception as e:
                print("FAIL",r["exp"],r["filt"],det,repr(e)[:120],flush=True); continue
            flux=t["psf_flux"].values.astype(float)
            mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
            snr=flux/np.where(t["psf_flux_err"].values.astype(float)>0,t["psf_flux_err"].values,np.nan)
            nn=t["nn_distance"].values.astype(float)
            ext=t["is_extended"].fillna(False).values.astype(bool)
            X=t["x_psf"].values.astype(float); Y=t["y_psf"].values.astype(float)
            base=(snr>20)&(~ext)&np.isfinite(X)&np.isfinite(Y)
            for lab,mlo,mhi in (("bright16_18.5",16.0,18.5),("bright15_18.5",15.0,18.5),("faint20.5_22",20.5,22.0)):
                for marg in (1020,):
                    m=base&(mag>=mlo)&(mag<mhi)&(X>=marg)&(X<=4088-marg)&(Y>=marg)&(Y<=4088-marg)&(nn>3.0)
                    k=f"E{r['epoch']}_{r['filt']}_{lab}_m{marg}"
                    cnts[k]=cnts.get(k,0)+int(m.sum())
                    kd=f"{k}_wfi{det:02d}"
                    cnts[kd]=cnts.get(kd,0)+int(m.sum())
            print(r["epoch"],r["filt"],r["exp"][:12],det,"rows",len(t),flush=True)
    json.dump(cnts,open(f"{OUT}/stepzero_counts.json","w"),indent=1)
    for r in P:
        for lab in ("bright16_18.5","bright15_18.5","faint20.5_22"):
            k=f"E{r['epoch']}_{r['filt']}_{lab}_m1020"
            dets=sum(1 for d in range(1,19) if cnts.get(f"{k}_wfi{d:02d}",0)>0)
            print(f"E{r['epoch']} {r['filt']} {lab}: total={cnts.get(k,0)} dets_with>=1={dets}/18")
    print("exposures",len(P))
if __name__=="__main__": main()
