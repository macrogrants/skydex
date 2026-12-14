"""Pilot mechanics ONLY (pre-freeze): timing/coverage/level for 2 frames.
No gain map, RMS, correlation or pattern statistic is computed or printed.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, time
sys.path.insert(0,"code/muse_lmcflatpix")
import numpy as np, pandas as pd
import l3io, catread
import pyarrow as pa
ROOT=os.getcwd()
SB=1e15/206264.806**2
CATCOLS=["x_psf","y_psf","psf_flux","bbox_xmin","bbox_xmax","bbox_ymin","bbox_ymax"]
_sizes=None
def fetch(prog,exp,det,fl):
    global _sizes
    if _sizes is None:
        _sizes={}
        with open("data/index/keys.tsv") as fh:
            for line in fh:
                if line.startswith(("roman/public/1006/L4/","roman/public/1018/L4/")) and "_cat.parquet" in line:
                    p=line.rstrip("\n").split("\t")
                    if len(p)>=3: _sizes[p[0]]=int(p[2])
    ckey=f"roman/public/{prog}/L4/{exp}_{det}_{fl}_cat.parquet"
    cols,_m,_n=catread.read_remote_parquet_columns(ckey,_sizes[ckey],CATCOLS,gap=0)
    return pa.table(cols)
def bbox_mask(shape,cat):
    H,W=shape
    def col(n): return cat.column(n).to_numpy().astype(float)
    xmin,xmax,ymin,ymax=col("bbox_xmin"),col("bbox_xmax"),col("bbox_ymin"),col("bbox_ymax")
    ok=np.isfinite(xmin)&np.isfinite(xmax)&np.isfinite(ymin)&np.isfinite(ymax)
    bx0=np.clip(xmin[ok].astype(int)-2,0,W); bx1=np.clip(xmax[ok].astype(int)+3,0,W)
    by0=np.clip(ymin[ok].astype(int)-2,0,H); by1=np.clip(ymax[ok].astype(int)+3,0,H)
    kb=(bx1>bx0)&(by1>by0)
    diff=np.zeros((H+1,W+1),dtype=np.int32)
    np.add.at(diff,(by0[kb],bx0[kb]),1); np.add.at(diff,(by0[kb],bx1[kb]),-1)
    np.add.at(diff,(by1[kb],bx0[kb]),-1); np.add.at(diff,(by1[kb],bx1[kb]),1)
    return diff.cumsum(axis=0).cumsum(axis=1)[:H,:W]>0
frames=pd.read_csv("work/muse_lmcskyflat/frames_new.csv",dtype={"exp":str})
sample=pd.read_csv("work/muse_lmcskyflat/sample.csv",dtype={"exp":str})
# pilot frames: first 1006 F146 wfi07 and first 1018 F146 wfi07 in sample order
picks=[]
for prog,filt in [(1006,"F146"),(1018,"F146")]:
    s=sample[(sample.prog==prog)&(sample.filt==filt)]
    picks.append((prog,filt,str(s.iloc[0].exp),"wfi07"))
for prog,filt,exp,det in picks:
    t0=time.time(); fl=filt.lower()
    key=f"roman/public/{prog}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr=l3io.header(key); t_h=time.time()-t0
    data=l3io.read_array(key,"data",hdr=hdr).astype(np.float32); t_d=time.time()-t0
    dq=l3io.read_array(key,"dq",hdr=hdr); dq2=l3io.read_array(key,"dq2",hdr=hdr); t_q=time.time()-t0
    cat=fetch(prog,exp,det,fl); t_c=time.time()-t0
    base=np.isfinite(data)&(dq==0)&(dq2==0)
    cm=bbox_mask(data.shape,cat); t_m=time.time()-t0
    usable=base&(~cm)
    vals=data[usable]
    med=float(np.median(vals)); mad=float(np.median(np.abs(vals-med)))
    t_s=time.time()-t0
    # plane model eval timing (broadcast expression only)
    row=frames[(frames.exp==exp)&(frames.det==det)&(frames.filt==filt)]
    a=float(row.iloc[0].plane_a_njy_as2); bx=float(row.iloc[0].bx_njy_as2); by=float(row.iloc[0].by_njy_as2)
    H,W=data.shape
    u=(np.arange(W,dtype=np.float32)-2043.5)/2043.5
    v=(np.arange(H,dtype=np.float32)-2043.5)/2043.5
    plane=(a+bx*u[None,:]+by*v[:,None]).astype(np.float32)
    ratio=(data*SB)/plane
    t_p=time.time()-t0
    # roll timing
    sh=np.roll(ratio,shift=(1000,1500),axis=(0,1)); t_r=time.time()-t0
    print(f"PILOT prog={prog} filt={filt} exp={exp} det={det} shape={data.shape} dtype={data.dtype} dqshape={dq.shape}")
    print(f" times hdr={t_h:.2f} data={t_d-t_h:.2f} dq+dq2={t_q-t_d:.2f} cat={t_c-t_q:.2f} mask={t_m-t_c:.2f} medianmad={t_s-t_m:.2f} plane+ratio={t_p-t_s:.2f} roll={t_r-t_p:.2f} total={t_r-t0:.2f}")
    print(f" frac_base={base.mean():.4f} frac_usable0={usable.mean():.4f} ncat={cat.num_rows} med_data={med:.6g} mad_data={mad:.6g} plane_a_SB={a:.6g} bx={bx:.6g} by={by:.6g} conv_row_a_over_medSB={a/(med*SB):.4f}")
    del data,dq,dq2,cat,base,cm,usable,vals,plane,ratio,sh
print("PILOT_DONE no gain statistic computed")
