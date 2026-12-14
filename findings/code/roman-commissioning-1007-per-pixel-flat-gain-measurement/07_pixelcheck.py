"""muse_1007flatpix 07_pixelcheck: independent-estimator verification of
REPRODUCIBLE groups (RULES.md). Fresh re-read per finalist computing BOTH
frozen estimator (mean, 2-pass 5sig, 128 plane, 128 high-pass) and an
independent estimator (per-pixel MEDIAN, 3-pass 4sig, 256 plane, 64
high-pass). Validity cnt>=6 of 8 both. PASS iff corr>=0.5. No finalists
-> reports none."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, warnings
sys.path.insert(0,"code/muse_1007flatpix")
import numpy as np, pandas as pd
import pixlib
W="work/muse_1007flatpix"

def verify(grp, manf):
    filt,det=grp.split("_",1)
    shape=None; ssum=None; scnt=None; stack=None; nfr=0
    for _,r in manf.iterrows():
        exp=str(r["exp"])
        data,dq,dq2,cat,meta=pixlib.fetch_frame(exp,det,filt=filt)
        if shape is None:
            shape=data.shape; ssum=np.zeros(shape,dtype=np.float32); scnt=np.zeros(shape,dtype=np.uint16)
            stack=np.full((len(manf),)+shape,np.nan,dtype=np.float32)
        base=np.isfinite(data)&(dq==0)&(dq2==0)
        cmask=pixlib.catalogue_mask(data.shape,cat,bright=False)
        usable0=base&(~cmask); frac0=float(usable0.sum())/data.size
        if frac0<0.20:
            continue
        u=pixlib.clipped(data,usable0,passes=2,sigma=5.0)
        G,C,ey,ex=pixlib.block_grid(data.astype(np.float64),u,block=128)
        plane=pixlib.plane_from_grid(G*pixlib.SB)
        if plane[3]<100 or not np.isfinite(plane[0]):
            continue
        f=pixlib.fractional(data,plane)
        ssum+=np.where(u,f,np.float32(0.0)).astype(np.float32); scnt+=u.astype(np.uint16)
        ua=pixlib.clipped(data,usable0,passes=3,sigma=4.0)
        Ga,Ca,eya,exa=pixlib.block_grid(data.astype(np.float64),ua,block=256)
        planea=pixlib.plane_from_grid(Ga*pixlib.SB,eya,exa)
        if np.isfinite(planea[0]) and planea[0]!=0:
            fa=pixlib.fractional(data,planea)
            stack[nfr]=np.where(ua,fa,np.float32(np.nan)).astype(np.float32); nfr+=1
        del data,dq,dq2,cat,f,u,ua
    vall=scnt>=6
    meanAll=np.full(shape,np.nan,dtype=np.float32)
    meanAll[vall]=(ssum[vall]/scnt[vall].astype(np.float32)).astype(np.float32)
    Hall,vHall=pixlib.highpass(meanAll,vall,block=128,min_valid=8000)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",category=RuntimeWarning)
        med_stack=np.nanmedian(stack[:nfr],axis=0).astype(np.float32) if nfr else np.full(shape,np.nan,dtype=np.float32)
    cnt_stack=np.isfinite(stack[:nfr]).sum(axis=0) if nfr else np.zeros(shape,dtype=int)
    vmed=cnt_stack>=6
    Hmed,vHmed=pixlib.highpass(med_stack,vmed,block=64,min_valid=2000)
    lo1,hi1,_,_=pixlib.clip_bounds(Hall,vHall,nsig=5.0)
    lo2,hi2,_,_=pixlib.clip_bounds(Hmed,vHmed,nsig=5.0)
    H1=pixlib.apply_clip(Hall,lo1,hi1); H2=pixlib.apply_clip(Hmed,lo2,hi2)
    m=vHall&vHmed&np.isfinite(H1)&np.isfinite(H2)
    corr=pixlib.pearson(H1[m],H2[m])
    status="PASS" if (np.isfinite(corr) and corr>=0.5) else "FAIL"
    return dict(grp=grp,status=status,corr_pixel=corr,n_frames=int(nfr),n_pix=int(m.sum()))

def main():
    man=pd.read_csv(f"{W}/sample.csv",dtype={"exp":str})
    finals=[]
    try:
        M=pd.read_csv(f"{W}/maps_summary.csv")
        finals=sorted(M.loc[M["verdict"]=="REPRODUCIBLE-PER-PIXEL-FLAT","grp"].astype(str))
    except Exception:
        finals=[]
    # cap at 20 finalists by A_pix order if pathological (frozen in wave-39 templates; state if triggered)
    rows=[]
    for grp in finals[:20]:
        filt=grp.split("_")[0]
        manf=man[man["filt"]==filt].sort_values("start").reset_index(drop=True)
        rows.append(verify(grp,manf)); print(rows[-1],flush=True)
    cols=["grp","status","corr_pixel","n_frames","n_pix"]
    pd.DataFrame(rows,columns=cols).to_csv(f"{W}/pixelcheck.csv",index=False)
    lines=[f"pixelcheck {r['grp']} {r['status']} corr {r['corr_pixel']:.3f} n_frames {r['n_frames']}" for r in rows] if rows else ["pixelcheck: no REPRODUCIBLE finalists; none to verify"]
    if len(finals)>20:
        lines.append(f"WARNING {len(finals)} finalists > cap 20; only first 20 (sorted) verified")
    open(f"{W}/pixelcheck_report.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines))
if __name__=="__main__":
    main()
