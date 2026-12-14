import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Step-zero INVENTORY ONLY (no pixel profiles): candidate exposures + L4 counts.
import csv, json, urllib.request
import numpy as np, pyarrow.parquet as pq
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
OUT="work/muse_1007halo"
INV="work/muse_1007persistence/exposures_1007_full.csv"
FILTERS=("F062","F087","F106","F129","F146","F158","F184","F213")
def plan():
    # Frozen RULES 2026-12-14 (frozen subsample): program 1007 only, from the
    # metadata-only persistence inventory (read-only input, same source as
    # muse_1007skyflat). Per filter: visits in chronological order; visit
    # indices [0,5,11,16] (= unique(round(linspace(0,16,4)))); repeat 2 only.
    # 8 filters x 4 visits = 32 exposures. Fails loudly if inventory absent.
    inv=[r for r in csv.DictReader(open(INV)) if r["quality"]=="OK"]
    out=[]
    for filt in FILTERS:
        fl=filt.lower(); rows=[r for r in inv if r["filt"]==fl]
        visits={}
        for r in rows: visits.setdefault(r["visit"],[]).append(r)
        vorder=sorted(visits, key=lambda v: min(x["start"] for x in visits[v]))
        assert len(vorder)==17, (filt,len(vorder))
        for vi in (0,5,11,16):
            cand=[r for r in visits[vorder[vi]] if int(float(r["repeat"]))==2]
            assert len(cand)==1, (filt,vi,len(cand))
            x=dict(cand[0]); x["visit_idx"]=vi; x["visit_id"]=vorder[vi]
            out.append(("1007",filt,x))
    return out
COLS=["x_psf","y_psf","psf_flux","psf_flux_err","nn_distance","is_extended","sharpness"]
def fetch(prog,exp,filt,det):
    fl=filt.lower(); slim=f"{OUT}/cat_slim/{exp}_wfi{det:02d}_{fl}.parquet"
    if os.path.exists(slim): return pq.read_table(slim).to_pandas()
    os.makedirs(os.path.dirname(slim),exist_ok=True)
    key=f"{BASE}/{prog}/L4/{exp}_wfi{det:02d}_{fl}_cat.parquet"
    req=urllib.request.Request(key,headers={"User-Agent":"muse-1007halo-census/1.0"})
    with urllib.request.urlopen(req,timeout=120) as resp: data=resp.read()
    import io
    t=pq.read_table(io.BytesIO(data),columns=COLS).to_pandas()
    pq.write_table(__import__("pyarrow").table({c:t[c].tolist() for c in COLS}),slim)
    return t
def main():
    P=plan(); rows=[]
    with open(f"{OUT}/exposures_candidate.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["prog","filt","exp","start","visit_idx","visit_id","repeat"])
        for prog,filt,x in P: w.writerow([prog,filt,x["exp"],x["start"],x["visit_idx"],x["visit_id"],x["repeat"]])
    for prog,filt,x in P: print("PLAN",prog,filt,"visit_idx",x["visit_idx"],x["visit_id"],"repeat",x["repeat"],x["exp"],x["start"],flush=True)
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
