import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Planted tests (frozen RULES 2026-12-14): (a) synthetic stamp, known wing+ring;
# (b) planted PSF wing on a real frame (first sampled exposure, wfi01, offset centre).
import sys, time
sys.path.insert(0,"code/muse_kephalo")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from profilelib import profile_stamp, EDGES_PIX, HALF, NB
from measlib import stamp_and_valid, BADQ
from calio import read_cal
OUT="work/muse_kephalo"
def gate():
    while True:
        L=float(open("/proc/loadavg").read().split()[0])
        if L<40.0: return L
        print(f"[gate] load {L:.2f} >=40, waiting",flush=True); time.sleep(20)
def part_a():
    yy,xx=np.mgrid[-HALF:HALF+1,-HALF:HALF+1]
    r=np.hypot(xx,yy).astype(float)
    bg=250.0
    wing=8000.0/(1.0+(r/25.0)**2) + 300.0/(1.0+(r/200.0)**2)
    core=1.0e6*np.exp(-(r**2)/(2*3.0**2))
    ring=np.where((r>=109)&(r<245),37.0,0.0)
    inj=wing+core+ring
    vals=(bg+inj).astype(np.float32)
    valid=np.ones(vals.shape,bool); valid[0:500,0:300]=False
    got=profile_stamp(vals-bg, valid)
    rows=[]
    for i in range(NB):
        m=(r>=EDGES_PIX[i])&(r<EDGES_PIX[i+1])&valid
        exp=float(np.mean(inj[m].astype(float))) if m.any() else np.nan
        rec=float(got["mean"][i])
        rows.append(dict(test="a_synthetic",bin=i,r_lo_pix=float(EDGES_PIX[i]),r_hi_pix=float(EDGES_PIX[i+1]),expected_mean=exp,recovered_mean=rec,frac_err=(rec-exp)/exp if exp else np.nan,n_good=int(got["n_good"][i])))
    return rows
def wing_model(r_pix, f_star):
    # frozen formula (RULES 5b): per-pixel injected SB (nJy/pix), r in pixels from centre
    v=f_star*(0.002/(1.0+(r_pix/30.0)**2) + 0.00020*np.where((r_pix>=109)&(r_pix<245),1.0,0.0))
    return v
def part_b():
    exps=pd.read_csv(f"{OUT}/exposures_candidate.csv",dtype={"prog":str,"exp":str,"epoch":str})
    cand=pd.read_csv(f"{OUT}/targets_bright_candidates.csv",dtype={"prog":str,"exp":str})
    e0=exps.iloc[0]; filt=str(e0.filt); exp=str(e0.exp); det=1
    cat=pd.read_parquet(f"{OUT}/cat_slim/{exp}_wfi{det:02d}_{filt.lower()}.parquet")
    src_xy=np.c_[cat.x_psf.values.astype(float),cat.y_psf.values.astype(float)]
    flux=cat.psf_flux.values.astype(float); magv=31.4-2.5*np.log10(np.where(flux>0,flux,np.nan))
    tree=cKDTree(src_xy[np.isfinite(src_xy).all(axis=1)]) if len(src_xy) else None
    sub=cand[(cand.exp==exp)&(cand.det==det)].sort_values("test_rank")
    chosen=None
    for _,r in sub.iterrows():
        ox,oy=float(r.x)+350,float(r.y)-350
        ok=(1020<=ox<=3068 and 1020<=oy<=3068)
        if ok and tree is not None:
            b20=src_xy[np.isfinite(magv)&(magv<20.0)]
            if len(b20): ok=float(np.min(np.hypot(b20[:,0]-ox,b20[:,1]-oy)))>=60.0
        if ok:
            chosen=(r,ox,oy); break
    if chosen is None:
        raise RuntimeError("no offset centre passing frozen rule on first sampled exp wfi01")
    r,ox,oy=chosen
    L=gate(); print(f"[part_b] gate load {L:.2f}",flush=True)
    lkey=f"roman/public/1087/L2/{exp}_wfi{det:02d}_{filt.lower()}_cal.asdf"
    arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
    data=np.asarray(arr["data"],dtype=np.float32); dq=np.asarray(arr["dq"]); njy=float(meta["njy_per_pix"])
    samp=data[::4,::4]; sdq=dq[::4,::4]
    ys,xs=np.mgrid[0:data.shape[0]:4,0:data.shape[1]:4]
    pts=np.c_[xs.ravel(),ys.ravel()]
    good=((sdq.astype(np.uint32)&BADQ)==0).ravel()&np.isfinite(samp).ravel()
    if tree is not None and len(tree.data):
        dd,_=tree.query(pts,k=1); good &= dd>8.0
    bg=float(np.median(samp.ravel()[good])) if good.any() else 0.0
    data_njy=(data.astype(np.float32)-np.float32(bg))*np.float32(njy)
    sv=stamp_and_valid(data_njy,dq,ox,oy,src_xy,-999)
    if sv is None: raise RuntimeError("offset stamp outside frame")
    _,stamp,valid=sv
    yy,xx=np.mgrid[-HALF:HALF+1,-HALF:HALF+1]
    rpix=np.hypot(xx,yy).astype(float)
    f_star=float(r.psf_flux)
    inj=wing_model(rpix,f_star).astype(np.float32)
    prof0=profile_stamp(stamp,valid); prof1=profile_stamp(stamp+inj,valid)
    rows=[]
    for i in range(NB):
        m=(rpix>=EDGES_PIX[i])&(rpix<EDGES_PIX[i+1])&valid
        expv=float(np.mean(inj[m].astype(float))) if m.any() else np.nan
        rec=float(prof1["mean"][i]-prof0["mean"][i])
        rows.append(dict(test="b_realframe",bin=i,r_lo_pix=float(EDGES_PIX[i]),r_hi_pix=float(EDGES_PIX[i+1]),expected_mean=expv,recovered_mean=rec,frac_err=(rec-expv)/expv if expv else np.nan,n_good=int(prof1["n_good"][i]),
                         exp=exp,det=det,offset_x=ox,offset_y=oy,star_id=str(r.star_id),f_star=f_star,bg_njy_pix=bg*njy))
    return rows
def main():
    rows=part_a()+part_b()
    df=pd.DataFrame(rows); df.to_csv(f"{OUT}/planted_proof.csv",index=False)
    print(df.to_string())
    a=df[df.test=="a_synthetic"]; mxa=float(np.nanmax(np.abs(a.frac_err.values)))
    b=df[(df.test=="b_realframe")&(df.bin>=4)&(df.bin<=15)]; mxb=float(np.nanmax(np.abs(b.frac_err.values)))
    print(f"max |frac err| synthetic={mxa:.3e} (tol 0.05); realframe bins4-15={mxb:.3e} (tol 0.10)")
    assert mxa < 0.05, "planted (a) recovery failed frozen 5% tolerance"
    assert mxb < 0.10, "planted (b) recovery failed frozen 10% tolerance"
    print("PLANTED PASS (a and b)")
if __name__=="__main__": main()
