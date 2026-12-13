import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Step-zero INVENTORY ONLY (no pixel profiles): candidate exposures + L4 counts.
import csv, json, urllib.request
import numpy as np, pyarrow.parquet as pq
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
OUT="work/muse_psfhalo"
def rows_ok(p):
    return [r for r in csv.DictReader(open(f"data/index/exposures_{p}.csv")) if r["quality"]=="OK"]
def plan():
    out=[]
    for filt in ("F062","F158"):
        r=sorted([x for x in rows_ok("1049") if x["filt"]==filt],key=lambda z:z["start"])
        for x in r[::6][:4]: out.append(("1049",filt,x))
    ref=min(rows_ok("1062"),key=lambda z:z["start"]); ra0,dec0=float(ref["target_ra"]),float(ref["target_dec"])
    for filt in ("F062","F087","F106","F129","F158","F184"):
        r=sorted([x for x in rows_ok("1062") if x["filt"]==filt and abs(float(x["target_ra"])-ra0)<0.1 and abs(float(x["target_dec"])-dec0)<0.1],key=lambda z:z["start"])
        if r: out.append(("1062",filt,r[0]))
    return out
COLS=["x_psf","y_psf","psf_flux","psf_flux_err","nn_distance","is_extended","sharpness"]
def fetch(prog,exp,filt,det):
    fl=filt.lower(); slim=f"{OUT}/cat_slim/{exp}_wfi{det:02d}_{fl}.parquet"
    if os.path.exists(slim): return pq.read_table(slim).to_pandas()
    os.makedirs(os.path.dirname(slim),exist_ok=True)
    key=f"{BASE}/{prog}/L4/{exp}_wfi{det:02d}_{fl}_cat.parquet"
    req=urllib.request.Request(key,headers={"User-Agent":"muse-psfhalo-census/1.0"})
    with urllib.request.urlopen(req,timeout=120) as resp: data=resp.read()
    import io
    t=pq.read_table(io.BytesIO(data),columns=COLS).to_pandas()
    pq.write_table(__import__("pyarrow").table({c:t[c].tolist() for c in COLS}),slim)
    return t
def main():
    P=plan(); rows=[]
    with open(f"{OUT}/exposures_candidate.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["prog","filt","exp","start"])
        for prog,filt,x in P: w.writerow([prog,filt,x["exp"],x["start"]])
    cnts={}
    for prog,filt,x in P:
        for det in range(1,19):
            try: t=fetch(prog,x["exp"],filt,det)
            except Exception as e:
                print("FAIL",prog,x["exp"],filt,det,e,flush=True); continue
            flux=t["psf_flux"].values.astype(float); mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
            snr=flux/np.where(t["psf_flux_err"].values.astype(float)>0,t["psf_flux_err"].values,np.nan)
            nn=t["nn_distance"].values.astype(float) if "nn_distance" in t else np.full(len(t),np.nan)
            ext=t["is_extended"].fillna(False).values.astype(bool) if "is_extended" in t else np.zeros(len(t),bool)
            X=t["x_psf"].values.astype(float); Y=t["y_psf"].values.astype(float)
            for lab,mlo,mhi in (("bright15_18.5",15.0,18.5),("bright16_18.5",16.0,18.5),("faint20.5_22",20.5,22.0)):
                base=(mag>=mlo)&(mag<mhi)&(snr>20)&(~ext)&np.isfinite(X)&np.isfinite(Y)
                for marg in (600,950):
                    m=base&(X>=marg)&(X<=4088-marg)&(Y>=marg)&(Y<=4088-marg)&(nn>2.0)
                    k=f"{prog}_{filt}_wfi{det:02d}_{lab}_m{marg}"
                    cnts[k]=cnts.get(k,0)+int(m.sum())
            print(prog,filt,x["exp"][:12],det,"rows",len(t),flush=True)
    json.dump(cnts,open(f"{OUT}/stepzero_counts.json","w"),indent=1)
    # summary per prog-filt
    summ={}
    for k,v in cnts.items():
        parts=k.rsplit("_",2); key="_".join(parts[:-2]) if False else k
    for prog,filt,x in P:
        for lab in ("bright15_18.5","bright16_18.5","faint20.5_22"):
            for marg in (600,950):
                tot=sum(v for k,v in cnts.items() if k.startswith(f"{prog}_{filt}_") and f"_{lab}_m{marg}" in k)
                dets=sum(1 for d in range(1,19) if cnts.get(f"{prog}_{filt}_wfi{d:02d}_{lab}_m{marg}",0)>0)
                print(f"{prog} {filt} {lab} margin{marg}: total={tot} dets_with>=1={dets}/18")
    print("exposures",len(P))
if __name__=="__main__": main()
