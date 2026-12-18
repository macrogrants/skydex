import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
# Planted recovery (frozen RULES.md): real bright-star stamp scaled by known
# coefficients, added at empty pixels of a victim image in the same exposure,
# recovered with the identical measure() estimator from 03_measure.py.
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"03_measure.py")).read()
exec(SRC.split("# jobs-dict marker")[0])
CATG={}
for (exp_,filt_,det_),g in CATS.groupby(["exp","filt","det"]):
    CATG[(exp_,filt_,int(det_))]=(g.x.values,g.y.values,g.aper04.values,g.aper04_err.values)
gate()
rng=np.random.default_rng(20261214)
er=SAMP.iloc[0]; exp=str(er.exp); filt=str(er.filt)
bright=TARG[(TARG.exp==exp)&(TARG.filt==filt)&(TARG['sample']=="bright")].sort_values("kron",ascending=False)
star=bright.iloc[0]; sdet=int(star.src_det); vdet=(sdet%18)+1
print(f"planted: exp={exp} filt={filt} src_det={sdet} victim_det={vdet} star uid={int(star.uid)} kron={star.kron:.3e} ab={star.ab_kron:.2f} at ({star.x:.1f},{star.y:.1f})",flush=True)
def loadimg(det):
    arr,meta=read_cal("roman/public/1043/L2/%s_wfi%02d_%s_cal.asdf"%(exp,det,filt),names=("data","dq"),nchunk=3)
    return arr["data"].astype(float),arr["dq"],float(meta["njy_per_pix"])
sdata,sdq,njy=loadimg(sdet)
cx_,cy_,a04,a04e=CATG.get((exp,filt,sdet),(np.array([]),np.array([]),np.array([]),np.array([])))
stree=cKDTree(np.c_[cx_,cy_]) if len(cx_) else None
sm=measure(sdata,sdq,float(star.x),float(star.y),njy,stree)
src_flux02=float(sm["flux02"]); sky_raw=float(sm["sky"])/njy
print(f"source stamp flux02={src_flux02:.4e} nJy sky={sm['sky']:.1f} nJy/pix ndq={sm['ndq']}",flush=True)
ix,iy=int(round(star.x)),int(round(star.y)); half=16
stamp=sdata[iy-half:iy+half+1,ix-half:ix+half+1].copy()
fracx=float(star.x)-ix; fracy=float(star.y)-iy
mint=measure(sdata,sdq,float(ix),float(iy),njy,stree)
print(f"subpixel diagnostic: source flux02 at fractional centre={src_flux02:.4e}; at integer centre={mint['flux02']:.4e}; ratio={mint['flux02']/src_flux02:.3f} (frac offset {fracx:.2f},{fracy:.2f})",flush=True)
OLD=open(W+"planted_summary.txt").read() if os.path.exists(W+"planted_summary.txt") else ""
vdata,vdq,_=loadimg(vdet)
vx_,vy_,va04,va04e=CATG.get((exp,filt,vdet),(np.array([]),np.array([]),np.array([]),np.array([])))
vtree=cKDTree(np.c_[vx_,vy_]) if len(vx_) else None
# empty positions: >25 px from any victim catalogue source at centre and shifts, DQ clean 5x5, spacing >60
cand=[]
grid=np.mgrid[80:4008:37,80:4008:37]
pts=[(float(x),float(y)) for x,y in zip(grid[1].ravel(),grid[0].ravel())]
rng.shuffle(pts)
for (x,y) in pts:
    if len(cand)>=90: break
    ok=True
    for (dx,dy) in [(0,0),(37,-29),(-29,41)]:
        px,py=x+dx,y+dy
        if not (60<=px<=4028 and 60<=py<=4028): ok=False; break
        if vtree is not None and vtree.query([px,py])[0]<25: ok=False; break
        if (vdq[int(round(py))-2:int(round(py))+3,int(round(px))-2:int(round(px))+3]!=0).any(): ok=False; break
    if not ok: continue
    if any(np.hypot(x-a,y-b)<60 for a,b in cand): continue
    cand.append((x,y))
print(f"empty positions chosen: {len(cand)}",flush=True)
coeffs=[0.0,5e-5,2e-4]; rows=[]
mod=vdata.copy()
assign=[]
for i,(x,y) in enumerate(cand):
    c=coeffs[i%3]; assign.append(c)
    if c>0:
        xi,yi=int(round(x)),int(round(y))
        mod[yi-half:yi+half+1,xi-half:xi+half+1]+= (stamp-sky_raw)*c
for (x,y),c in zip(cand,assign):
    xi,yi=int(round(x)),int(round(y))
    cxp,cyp=x+fracx,y+fracy  # plant at the star's fractional offset, as in the real measurement
    mc=measure(mod,vdq,cxp,cyp,njy,vtree)
    ma=measure(mod,vdq,cxp+37,cyp-29,njy,vtree)
    mb=measure(mod,vdq,cxp-29,cyp+41,njy,vtree)
    E=float(mc["flux02"]-0.5*(ma["flux02"]+mb["flux02"]))
    exp_flux=c*src_flux02
    rows.append(dict(exp=exp,filt=filt,src_det=sdet,victim_det=vdet,x=x,y=y,planted_coeff=c,
                     source_flux02=src_flux02,expected_flux02=exp_flux,recovered_E=E,
                     ratio=(E/exp_flux if exp_flux>0 else np.nan),
                     centre_flux02=mc["flux02"],shiftA_flux02=ma["flux02"],shiftB_flux02=mb["flux02"]))
R=pd.DataFrame(rows); R.to_csv(W+"planted_proof.csv",index=False)
lines=[]
if OLD.strip(): lines.append("Superseded first planted run (stamp planted at integer pixels; FAIL):\n"+OLD.strip()+"\n")
lines.append(f"Planted recovery (corrected geometry: stamp planted at the source star fractional offset {fracx:.2f},{fracy:.2f} px, thresholds unchanged): exp {exp} {filt} src wfi{sdet:02d} -> victim wfi{vdet:02d}, {len(R)} positions; subpixel diagnostic integer/fractional source flux ratio={mint['flux02']/src_flux02:.3f}")
for c,g in R.groupby("planted_coeff"):
    if c>0: lines.append(f"  coeff {c:g}: n={len(g)} median recovered/expected={g.ratio.median():.3f} 16-84% {g.ratio.quantile(0.16):.3f}-{g.ratio.quantile(0.84):.3f} median E={g.recovered_E.median():.1f} expected={g.expected_flux02.median():.1f}")
    else: lines.append(f"  coeff 0: n={len(g)} median E={g.recovered_E.median():.1f} nJy (control)")
nz=R[R.planted_coeff>0]
med2=float(R[R.planted_coeff==2e-4].ratio.median()); medpool=float(nz.ratio.median())
meds=[float(R[R.planted_coeff==c].recovered_E.median()) for c in coeffs]
passed=(0.7<=med2<=1.3) and (0.5<=medpool<=1.5) and (meds[0]<meds[1]<meds[2])
lines.append(f"  median ratio at 2e-4={med2:.3f} pooled-nonzero median={medpool:.3f} E medians by coeff={['%.1f'%m for m in meds]}")
lines.append("PLANTED PASS" if passed else "PLANTED FAIL (detections void, limits only)")
open(W+"planted_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines)); print("DONE planted")
