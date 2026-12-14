import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from stamps_lib import extract, ap_sums, clipped_mean, RING, HALF
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_lag7mapsecliptic/"; EW=ROOT+"/work/muse_eclipticpersistence/"
T=pd.read_csv(W+"targets_kept.csv",dtype={"succ_exp":str,"succ_filt":str})
keys=[]
for lag in (7,):
    for es in ("S120","S294","S307","S307Q"):
        sub=T[(T["lag"]==lag)&(T["sample"]==es)]
        if len(sub)==0: continue
        ks=sorted(set(zip(sub.prog.astype(int),sub.succ_exp.astype(str),sub.succ_filt.astype(str),sub.det.astype(int))))
        keys.append((lag,es)+ks[0])
print("images (first lag-L succ det-image per (lag,sample))",keys,flush=True)
rng=np.random.default_rng(20261214); rows=[]
exp_cycle=[10.0,20.0,40.0]
for lag,es,prog,exp,filt,det in keys:
    load=float(open("/proc/loadavg").read().split()[0])
    if load>=40:
        print("GATE WAIT load",load,flush=True); sys.exit(3)
    lkey="roman/public/%d/L2/%s_wfi%02d_%s_cal.asdf"%(prog,exp,det,filt)
    cxy=np.empty((0,2))
    for base in (W+"catxy/", EW+"catxy/"):
        cf="%s%d_%s_%s_wfi%02d.npy"%(base,prog,exp,filt,det)
        if os.path.exists(cf): cxy=np.load(cf).astype(float); break
    tr=cKDTree(cxy) if len(cxy) else None
    arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    src=None; srcA02=None
    cand=cxy[(cxy[:,0]>100)&(cxy[:,0]<3988)&(cxy[:,1]>100)&(cxy[:,1]<3988)] if len(cxy) else np.empty((0,2))
    def raw_stamp(cx,cy):
        st=data[cy-HALF:cy+HALF+1,cx-HALF:cx+HALF+1].astype(float)*njy
        dqst=dq[cy-HALF:cy+HALF+1,cx-HALF:cx+HALF+1]
        bad=(dqst!=0)|~np.isfinite(st)
        excl=np.zeros((41,41),bool)
        ys,xs=np.mgrid[cy-HALF:cy+HALF+1,cx-HALF:cx+HALF+1]
        if tr is not None:
            for jj in tr.query_ball_point([cx,cy],24.0):
                sx,sy=tr.data[jj]; excl |= np.hypot(xs-sx,ys-sy)<3.0
        ring=st[RING&~bad&~excl]
        if len(ring)<100: return None
        sky=clipped_mean(ring)
        if not np.isfinite(sky): return None
        st=st-sky; st[bad]=0.0
        return st
    if tr is not None and len(cand):
        order=rng.permutation(len(cand))[:800]
        for j in order:
            px,py=cand[j]
            d,_=tr.query([px,py],k=2)
            if len(d)>1 and d[1]<12: continue
            cx,cy=int(np.floor(px+0.5)),int(np.floor(py+0.5))
            st=raw_stamp(cx,cy)
            if st is None: continue
            a02,_=ap_sums(st)
            if srcA02 is None or a02>srcA02:
                src=st.copy(); srcA02=a02
    if src is None: print("NO SOURCE",lag,es,exp,filt,det,flush=True); continue
    print("source stamp A02",srcA02,"lag",lag,es,exp,filt,det,flush=True)
    inj=data*njy; planted=[]
    frozen=[exp_cycle[(len(rows)+k)%3] for k in range(6)]
    bright=[srcA02*f for f in (0.001,0.003,0.01,0.03)]
    plan=[("frozen",e) for e in frozen]+[("bright",e) for e in bright]
    for kind,expA in plan:
        tries=0; done=False
        while tries<20000 and not done:
            tries+=1
            px,py=rng.uniform(60,4028,2); ix,iy=int(round(px)),int(round(py))
            if tr is not None and tr.query([px,py],k=1)[0]<25: continue
            if any(np.hypot(ix-a,iy-b)<60 for a,b in planted): continue
            core=dq[iy-5:iy+6,ix-5:ix+6]
            if (core!=0).any(): continue
            planted.append((ix,iy)); done=True
            ea02,_=ap_sums(src)
            scale=expA/ea02
            stu,oku=extract(data,dq,ix,iy,njy,tr)
            uA,_=ap_sums(stu) if oku else (np.nan,np.nan)
            inj[iy-20:iy+21,ix-20:ix+21]+=src*scale
            st,ok=extract(inj/njy,dq,ix,iy,njy,tr)
            mA,_=ap_sums(st) if ok else (np.nan,np.nan)
            rows.append(dict(lag=int(lag),esample=es,kind=kind,prog=int(prog),exp=exp,filt=filt,det=int(det),x=int(ix),y=int(iy),expected_A02=float(expA),measured_A02=float(mA),valid=bool(ok),ratio=float(mA/expA) if ok else np.nan,
                             unplanted_A02=float(uA),unplanted_valid=bool(oku),diff_ratio=float((mA-uA)/expA) if (ok and oku) else np.nan))
            print(rows[-1],flush=True)
    del data,dq,arr,inj
D=pd.DataFrame(rows,columns=["lag","esample","kind","prog","exp","filt","det","x","y","expected_A02","measured_A02","valid","ratio","unplanted_A02","unplanted_valid","diff_ratio"]); D.to_csv(W+"planted.csv",index=False)
for kind in ("frozen","bright"):
    q=D[D.kind==kind] if len(D) else D
    if len(q):
        med=float(np.nanmedian(q.ratio))
        stack=float(q.measured_A02.mean()/q.expected_A02.mean())
        print("%s n=%d median_ratio=%.4f stack_meas_over_exp=%.4f diff_median=%.4f"%(kind,len(q),med,stack,float(np.nanmedian(q.diff_ratio))))
        print(q.groupby(["lag","esample"]).apply(lambda g: pd.Series(dict(n=len(g),med_ratio=float(np.nanmedian(g.ratio)),stack=float(g.measured_A02.mean()/g.expected_A02.mean()),diff_med=float(np.nanmedian(g.diff_ratio)))),include_groups=False).to_string())
