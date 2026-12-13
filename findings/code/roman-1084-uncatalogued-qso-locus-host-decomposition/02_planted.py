import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
BASE="the project root"; OUT=f"{BASE}/work/muse_qsohosts/results"; ST=f"{BASE}/work/muse_qsohosts/stamps"
src=open(f"{BASE}/code/muse_qsohosts/01_measure.py").read().split("# build tasks")[0]
ns={}; exec(src,ns)
fit_stamp=ns["fit_stamp"]; templates=ns["templates"]
PX=ns["PX"]
try:
    load1=float(open("/proc/loadavg").read().split()[0])
except Exception: load1=0.0
print("load at planted launch (launcher gated):",load1,flush=True)
meas=pd.read_csv(f"{OUT}/measurements.csv",dtype={"prog":str})
samp=pd.read_csv(f"{OUT}/sample.csv",dtype={"prog":str})
mt=meas[(meas.filt=="f158")&(meas.group=="TARGET")&(meas.prog=="1084")]
Atot_med=float(np.nanmedian(mt.A_tot)); print("Atot_med 1084 targets f158",Atot_med,flush=True)
rows=[]; dropped=0; attempts=0
yy,xx=np.mgrid[0:43,0:43]; dxg=xx-21; dyg=yy-21
grid=[]
for fh in [0.0,0.10,0.25,0.50]:
    for h in ([0.27] if fh==0 else [0.12,0.27,0.60]): grid.append((fh,h))
for r in samp[(samp.prog=="1084")].itertuples():
    p=f"{ST}/{r.cid}_f158.npz"
    if not os.path.exists(p): continue
    z=np.load(p); stamp=z["stamp141"]; psf41=z["psf41"]; fcx=int(z["fcx"]); fcy=int(z["fcy"]); sig=float(z["sigma"])
    nbx=z["nbx"]; nby=z["nby"]
    for (odx,ody) in [(35,-35),(-35,35)]:
        ix,iy=fcx+odx,fcy+ody
        nb_sx=fcx+nbx; nb_sy=fcy+nby
        attempts+=len(grid)
        if len(nbx) and np.min(np.hypot(nb_sx-ix,nb_sy-iy))<27:
            dropped+=len(grid); continue
        base43=stamp[iy-21:iy+22,ix-21:ix+22]
        if base43.shape!=(43,43): dropped+=len(grid); continue
        mask=np.zeros((43,43),bool)
        for a,b in zip(nbx,nby):
            ndx=int((fcx+a)-ix); ndy=int((fcy+b)-iy)
            if np.hypot(ndx,ndy)<28: mask |= (dxg-ndx)**2+(dyg-ndy)**2<=25
        fitmask=(np.hypot(dxg,dyg)<=22)&(~mask)&np.isfinite(base43)
        tmpl=templates(psf41,fitmask,dyg,dxg)
        for fh_true,h_true in grid:
            inj=base43.copy()
            add=(1-fh_true)*tmpl[0.0]
            if fh_true>0: add=add+fh_true*tmpl[h_true]
            inj=inj+Atot_med*add
            inj=np.where(np.isfinite(inj),inj,base43)
            f=fit_stamp(inj,psf41,mask,sig)
            fh=f["fh"]; sf=f["sigma_fh"]; d2s=f["dchi2_scaled"]
            det=bool(np.isfinite(fh) and np.isfinite(sf) and fh>=0.15 and d2s>=25 and sf>0 and fh/sf>=3)
            rows.append(dict(cid=r.cid,group=r.group,offset=f"{odx},{ody}",fh_true=fh_true,h_true=h_true,
                             fh_meas=fh,sigma_fh=sf,dchi2=f["dchi2"],dchi2_scaled=d2s,h_best=f["h_best"],det_analogue=det,
                             abs_err=abs(fh-fh_true) if np.isfinite(fh) else np.nan))
    print(r.cid,"done",flush=True)
R=pd.DataFrame(rows); R.to_csv(f"{OUT}/planted.csv",index=False)
summ=R.groupby(["fh_true","h_true"]).agg(n=("fh_meas","size"),fh_med=("fh_meas","median"),frac_det=("det_analogue","mean"),med_abs_err=("abs_err","median")).reset_index()
summ.to_csv(f"{OUT}/planted_summary.csv",index=False)
print(summ.to_string()); print("attempts",attempts,"dropped_neighbour_or_edge",dropped,"done",len(R))
print("detection limit per h:")
for h in [0.12,0.27,0.60]:
    s=summ[summ.h_true==h]; ok=s[s.frac_det>=0.5]
    print(h, (float(ok.fh_true.min()) if len(ok) else "not reached in grid"))
