import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Step-zero INVENTORY ONLY (no pixel profiles): candidate exposures + L4 counts
# and isolation statistics for the frozen ecliptic plan. Counts/distances only;
# no L2 pixel value is read in this script.
# Exposure plan source (read-only input): the muse_eclipticskyflat sample
# manifest for exactly these fields/classes (64 exposures: P1020_T307 28 =
# 7 filt x 4 epochs; P1020_T120 21 = 7x3 strip units 2026-11-29; P1083_T294
# strip 15 = 5 filt x 3 strip units 2026-10-08; the 1083 stare segments are
# not in that manifest and are excluded here by the same rule).
import csv, json, io, urllib.request
import numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow as pa
from scipy.spatial import cKDTree
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
OUT="work/muse_ecliptichalo"
def plan():
    s=pd.read_csv("work/muse_eclipticskyflat/sample.csv",dtype={"prog":str,"exp":str,"filt":str,"texp_class":str})
    s=s.sort_values(["texp_class","filt","start"]).reset_index(drop=True)
    return s
COLS=["x_psf","y_psf","ra","dec","psf_flux","psf_flux_err","nn_distance","is_extended","sharpness"]
def fetch(prog,exp,filt,det):
    fl=filt.lower(); slim=f"{OUT}/cat_slim/{exp}_wfi{det:02d}_{fl}.parquet"
    if os.path.exists(slim): return pq.read_table(slim).to_pandas()
    os.makedirs(os.path.dirname(slim),exist_ok=True)
    key=f"{BASE}/{prog}/L4/{exp}_wfi{det:02d}_{fl}_cat.parquet"
    req=urllib.request.Request(key,headers={"User-Agent":"muse-ecliptichalo-census/1.0"})
    with urllib.request.urlopen(req,timeout=300) as resp: data=resp.read()
    t=pq.read_table(io.BytesIO(data),columns=COLS).to_pandas()
    pq.write_table(pa.table({c:t[c].tolist() for c in COLS}),slim)
    return t
def main():
    s=plan(); rows=[]
    with open(f"{OUT}/exposures_candidate.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["prog","texp_class","filt","exp","start","exptime"])
        for _,x in s.iterrows(): w.writerow([x["prog"],x["texp_class"],x["filt"],x["exp"],x["start"],x["exptime"]])
    for _,x in s.iterrows(): print("PLAN",x["prog"],x["texp_class"],x["filt"],x["exp"],x["start"],flush=True)
    def gkey(tc,filt,lab): return f"{tc}__{filt}__{lab}"
    cnts={}
    neigh_flux_ratio=[]; nn_vals=[]
    for _,x in s.iterrows():
        prog=str(x["prog"]); tc=str(x["texp_class"]); filt=str(x["filt"]); exp=str(x["exp"])
        for det in range(1,19):
            try: t=fetch(prog,exp,filt,det)
            except Exception as e:
                print("FAIL",exp,filt,det,repr(e)[:120],flush=True); continue
            flux=t["psf_flux"].values.astype(float)
            mag=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
            err=t["psf_flux_err"].values.astype(float)
            snr=flux/np.where(err>0,err,np.nan)
            nn=t["nn_distance"].values.astype(float)
            ext=t["is_extended"].fillna(False).values.astype(bool)
            X=t["x_psf"].values.astype(float); Y=t["y_psf"].values.astype(float)
            fin=np.isfinite(X)&np.isfinite(Y)&np.isfinite(flux)&(flux>0)
            base=(snr>20)&(~ext)&(X>=1020)&(X<=3068)&(Y>=1020)&(Y<=3068)
            bright=base&(mag>=16.0)&(mag<18.5)
            faint=base&(mag>=20.5)&(mag<22.0)
            for lab,m in (("bright",bright),("faint",faint),("allrows",fin)):
                cnts[gkey(tc,filt,lab)]=cnts.get(gkey(tc,filt,lab),0)+int(m.sum())
                cnts[gkey(tc,"ALL",lab)]=cnts.get(gkey(tc,"ALL",lab),0)+int(m.sum())
            for th in (3.0,6.0,10.0,15.0,20.0,30.0):
                kk=gkey(tc,filt,f"bright_nn>{th:g}")
                cnts[kk]=cnts.get(kk,0)+int((bright&(nn>th)).sum())
            cnts[gkey(tc,filt,"det_with_bright_nn>10")]=cnts.get(gkey(tc,filt,"det_with_bright_nn>10"),0)+int((bright&(nn>10)).any())
            # neighbour-flux / isolation stats for bright candidates with nn>6
            # only (catalogue only; isolation requires nn>6).
            statmask=bright&(nn>6.0)
            if statmask.any() and fin.any():
                pts=np.c_[X[fin],Y[fin]]; fl=flux[fin]; mg=mag[fin]
                tree=cKDTree(pts)
                bidx=np.where(statmask)[0]
                pos={int(o):i for i,o in enumerate(np.where(fin)[0])}
                for bi in bidx:
                    if int(bi) not in pos: continue
                    pi=pos[int(bi)]; cx,cy=X[bi],Y[bi]
                    balls60=[j for j in tree.query_ball_point([cx,cy],r=545.0) if j!=pi]
                    fratio60=float(np.nansum(fl[balls60])/flux[bi]) if balls60 else 0.0
                    near=[j for j in tree.query_ball_point([cx,cy],r=273.0) if j!=pi]  # 30 arcsec
                    nbright30=int(np.sum(mg[near]<20.0)) if near else 0
                    neigh_flux_ratio.append(fratio60); nn_vals.append(float(nn[bi]))
                    for nth_nn in (6.0,10.0,15.0):
                        for fr in (1.0,2.0,5.0):
                            for nth in (0,1):
                                if float(nn[bi])>nth_nn and fratio60<fr and nbright30<=nth:
                                    kk=gkey(tc,filt,f"combo_nn>{nth_nn:g}_fr<{fr:g}_n20_30<={nth}")
                                    cnts[kk]=cnts.get(kk,0)+1
                                    kk2=gkey(tc,"ALL",f"combo_nn>{nth_nn:g}_fr<{fr:g}_n20_30<={nth}")
                                    cnts[kk2]=cnts.get(kk2,0)+1
            print(tc,filt,exp[:16],det,"rows",len(t),"bright",int(bright.sum()),flush=True)
    cnts["neigh_flux_ratio60_quantiles"]={q:float(np.quantile(neigh_flux_ratio,q)) if neigh_flux_ratio else None for q in (0.0,0.1,0.25,0.5,0.75,0.9,0.99,1.0)}
    cnts["nn_quantiles_bright_nn>6"]={q:float(np.quantile(nn_vals,q)) if nn_vals else None for q in (0.0,0.25,0.5,0.75,0.9,0.99,1.0)}
    json.dump(cnts,open(f"{OUT}/stepzero_counts.json","w"),indent=1)
    for k in sorted(cnts):
        if isinstance(cnts[k],(int,float)) or k.endswith("_quantiles"):
            print(k,cnts[k])
    print("exposures",len(s))
if __name__=="__main__": main()
