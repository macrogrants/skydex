import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Step-zero INVENTORY ONLY (no pixel profiles): candidate exposures + L4 counts
# and isolation statistics for the frozen bulge plan. Counts/distances only;
# no L2 pixel value is read in this script.
import csv, json, io, urllib.request
import numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow as pa
from scipy.spatial import cKDTree
BASE="https://stpubdata.s3.amazonaws.com/roman/public"
OUT="work/muse_bulgehalo"
FILTERS=("F062","F146","F158","F213")
NPER=4
def plan():
    e=pd.read_csv("data/index/exposures_1054.csv",dtype={"exp":str})
    e=e[(e.quality=="OK") & (e.start>="2026-09-20")]  # exclude trailed 09-15/16 visits (AGENTS_COMMON lesson)
    out=[]
    for filt in FILTERS:
        r=e[e.filt==filt].sort_values("start").reset_index(drop=True)
        idx=sorted(set(int(round(i*(len(r)-1)/(NPER-1))) for i in range(NPER)))
        for i in idx: out.append((filt,r.iloc[i]))
    return out
COLS=["x_psf","y_psf","ra","dec","psf_flux","psf_flux_err","nn_distance","is_extended","sharpness"]
def fetch(exp,filt,det):
    fl=filt.lower(); slim=f"{OUT}/cat_slim/{exp}_wfi{det:02d}_{fl}.parquet"
    if os.path.exists(slim): return pq.read_table(slim).to_pandas()
    os.makedirs(os.path.dirname(slim),exist_ok=True)
    key=f"{BASE}/1054/L4/{exp}_wfi{det:02d}_{fl}_cat.parquet"
    req=urllib.request.Request(key,headers={"User-Agent":"muse-bulgehalo-census/1.0"})
    with urllib.request.urlopen(req,timeout=300) as resp: data=resp.read()
    t=pq.read_table(io.BytesIO(data),columns=COLS).to_pandas()
    pq.write_table(pa.table({c:t[c].tolist() for c in COLS}),slim)
    return t
def main():
    P=plan(); rows=[]
    with open(f"{OUT}/exposures_candidate.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["prog","filt","exp","start"])
        for filt,x in P: w.writerow([1054,filt,x["exp"],x["start"]])
    for filt,x in P: print("PLAN",filt,x["exp"],x["start"],flush=True)
    cnts={}
    neigh_flux_ratio=[]; nn_vals=[]
    for filt,x in P:
        for det in range(1,19):
            try: t=fetch(x["exp"],filt,det)
            except Exception as e:
                print("FAIL",x["exp"],filt,det,repr(e)[:120],flush=True); continue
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
                cnts[f"{filt}_{lab}"]=cnts.get(f"{filt}_{lab}",0)+int(m.sum())
            for th in (3.0,6.0,10.0,15.0,20.0,30.0):
                cnts[f"{filt}_bright_nn>{th:g}"]=cnts.get(f"{filt}_bright_nn>{th:g}",0)+int((bright&(nn>th)).sum())
            cnts[f"{filt}_det_with_bright_nn>10"]=cnts.get(f"{filt}_det_with_bright_nn>10",0)+int((bright&(nn>10)).any())
            # neighbour-flux / isolation stats for bright candidates with nn>6
            # only (catalogue only; all-bright ball queries are prohibitively
            # slow in this dense field and irrelevant: isolation requires nn>6).
            statmask=bright&(nn>6.0)
            if statmask.any() and fin.any():
                pts=np.c_[X[fin],Y[fin]]; fl=flux[fin]; mg=mag[fin]
                tree=cKDTree(pts)
                bidx=np.where(statmask)[0]
                # map original index -> position in fin arrays
                pos={int(o):i for i,o in enumerate(np.where(fin)[0])}
                for bi in bidx:
                    if int(bi) not in pos: continue
                    pi=pos[int(bi)]; cx,cy=X[bi],Y[bi]
                    balls=tree.query_ball_point([cx,cy],r=1000.0)
                    balls=[j for j in balls if j!=pi]
                    fratio=float(np.nansum(fl[balls])/flux[bi]) if balls else 0.0
                    balls60=[j for j in tree.query_ball_point([cx,cy],r=545.0) if j!=pi]
                    fratio60=float(np.nansum(fl[balls60])/flux[bi]) if balls60 else 0.0
                    cnts["fratio60_list_n"]=cnts.get("fratio60_list_n",0)+1
                    for fr in (1.0,2.0,5.0):
                        if fratio60<fr: cnts[f"bright_fr60<{fr:g}"]=cnts.get(f"bright_fr60<{fr:g}",0)+1
                    near=[j for j in tree.query_ball_point([cx,cy],r=273.0) if j!=pi]  # 30 arcsec
                    nbright30=int(np.sum(mg[near]<20.0)) if near else 0
                    neigh_flux_ratio.append(fratio); nn_vals.append(float(nn[bi]))
                    cnts["bright_tot_stats"]=cnts.get("bright_tot_stats",0)+1
                    for fr in (0.5,1.0,2.0,5.0):
                        if fratio<fr: cnts[f"bright_fluxratio<{fr:g}"]=cnts.get(f"bright_fluxratio<{fr:g}",0)+1
                    for nth in (0,1,3):
                        if nbright30<=nth: cnts[f"bright_nmag20_30as<={nth}"]=cnts.get(f"bright_nmag20_30as<={nth}",0)+1
                    for nth_nn in (6.0,10.0,15.0):
                        for fr in (1.0,2.0,5.0):
                            for nth in (0,1):
                                if float(nn[bi])>nth_nn and fratio<fr and nbright30<=nth:
                                    kk=f"combo_nn>{nth_nn:g}_fr<{fr:g}_n20_30<={nth}"
                                    cnts[kk]=cnts.get(kk,0)+1
                    for nth_nn in (6.0,10.0,15.0):
                        if float(nn[bi])>nth_nn:
                            for fr in (1.0,2.0,5.0):
                                if fratio<fr:
                                    kk=f"combo2_nn>{nth_nn:g}_fr<{fr:g}"
                                    cnts[kk]=cnts.get(kk,0)+1
            print(filt,x["exp"][:16],det,"rows",len(t),"bright",int(bright.sum()),flush=True)
    cnts["neigh_flux_ratio_quantiles"]={q:float(np.quantile(neigh_flux_ratio,q)) if neigh_flux_ratio else None for q in (0.0,0.1,0.25,0.5,0.75,0.9,0.99,1.0)}
    cnts["nn_quantiles_bright"]={q:float(np.quantile(nn_vals,q)) if nn_vals else None for q in (0.0,0.25,0.5,0.75,0.9,0.99,1.0)}
    # combined candidate counts (recompute cheap combos from stored? combos recorded separately)
    json.dump(cnts,open(f"{OUT}/stepzero_counts.json","w"),indent=1)
    for k in sorted(cnts):
        if isinstance(cnts[k],(int,float)) or k.endswith("_quantiles"):
            print(k,cnts[k])
    print("exposures",len(P))
if __name__=="__main__": main()
