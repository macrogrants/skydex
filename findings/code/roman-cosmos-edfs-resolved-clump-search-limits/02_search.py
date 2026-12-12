import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
# usage: 02_search.py <prog>   (RULES.md frozen 2026-12-12 17:26 UTC)
prog=sys.argv[1]
SAMP=pd.read_parquet(f"work/muse_satclumps/samples/{prog}_point.parquet")
xy=np.column_stack([SAMP.x.values,SAMP.y.values]); C=SAMP.C.values; SL=SAMP.slice.values.astype(bool); M=SAMP.m158.values
dec0=float(np.median(SAMP.dec.values)); ra0=float(np.median(SAMP.ra.values))
print(prog,"denominator",len(SAMP),"slice",int(SL.sum()),flush=True)
SCALES=[30.0,60.0,120.0]; S_MIN,EX_MIN,N_MIN=7.0,10.0,10

MAXS={}
def run(xy_pts,sl,label,scales=SCALES):
    tree=cKDTree(xy_pts); out=[]; best=0.0
    xmin,ymin=xy_pts.min(axis=0); xmax,ymax=xy_pts.max(axis=0)
    for R in scales:
        step=R/2.0
        gx=np.arange(xmin+4*R,xmax-4*R+1,step); gy=np.arange(ymin+4*R,ymax-4*R+1,step)
        GX,GY=np.meshgrid(gx,gy); centres=np.column_stack([GX.ravel(),GY.ravel()])
        inn=tree.query_ball_point(centres,r=R)
        ann=tree.query_ball_point(centres,r=4*R)
        for ci,ctr in enumerate(centres):
            ia=np.array(ann[ci]); ii=np.array(inn[ci])
            if len(ia)<50: continue
            d2=((xy_pts[ia]-ctr)**2).sum(axis=1)
            ia=ia[(d2>(2*R)**2)]
            Nt=len(ii); Nat=len(ia)
            if Nt<15 or Nat<50: continue
            N=int(sl[ii].sum()); Na=int(sl[ia].sum())
            if N<N_MIN: continue
            f=Na/Nat
            if f<=0 or f>=1: continue
            mu=Nt*f; var=Nt*f*(1-f)*(1+Nt/Nat); S=(N-mu)/np.sqrt(var); ex=N-mu
            if S>best: best=S
            dens=Na/((np.pi*(4*R)**2)-(np.pi*(2*R)**2)); mu_abs=dens*np.pi*R*R; ex_abs=N-mu_abs
            if S>=S_MIN and ex>=EX_MIN:
                mm=M[ii][sl[ii]]
                out.append(dict(x=float(ctr[0]),y=float(ctr[1]),R=float(R),ra=float(ra0+ctr[0]/3600.0/np.cos(np.radians(dec0))),dec=float(dec0+ctr[1]/3600.0),
                                N=N,Nt=Nt,Na=Na,Nat=Nat,mu=float(mu),excess=float(ex),S=float(S),excess_abs=float(ex_abs),S_abs=float(ex_abs/np.sqrt(max(mu_abs*(1+1/12),1e-9))),
                                brightest_mag=float(mm.min()),median_mag=float(np.median(mm)),mode=label,prog=prog))
    MAXS[label]=best
    return out

def dedup(cand):
    cand=sorted(cand,key=lambda d:-d["S"]); kept=[]
    for c in cand:
        if not any((c["x"]-k["x"])**2+(c["y"]-k["y"])**2<=120**2 for k in kept): kept.append(c)
    return kept

centres_note="grid step R/2, bbox inset 4R"
results={}; maxima={}
real_raw=run(xy,SL,"real")
real=dedup(real_raw); results["real"]=real
maxima["real"]=MAXS.get("real",0.0)
print("REAL raw",len(real_raw),"dedup",len(real),"maxS",maxima["real"],flush=True)
for r in real: print(" REALCAND",r,flush=True)
# colour shuffle x3 (validity: permute C then recompute slice flag)
for k in range(3):
    rng=np.random.default_rng(20261212+k)
    Cp=rng.permutation(C); slp=(Cp>=0.5)&(Cp<=2.0)
    raw=run(xy,slp,f"colourshuffle{k}"); dd=dedup(raw)
    results[f"colourshuffle{k}"]=dd; maxima[f"colourshuffle{k}"]=MAXS.get(f"colourshuffle{k}",0.0)
    print(f"colourshuffle{k} raw={len(raw)} dedup={len(dd)} maxS={maxima[f'colourshuffle{k}']:.2f}",flush=True)
# 180deg rotation about centre x2: rotate xy, keep slice flags (M must follow points)
ctr=xy.mean(axis=0)
for k in range(2):
    rng=np.random.default_rng(777+k)
    ang=np.radians(180.0)  # exact 180 preserves footprint registration test; second: 180 + small jitter rotation via reflection swap
    if k==0:
        pp=2*ctr-xy
        ll="rotate180"
    else:
        pp=xy.copy(); pp[:,0]=2*ctr[0]-xy[:,0]; pp[:,1]=xy[:,1]  # mirror RA (preserves clustering, breaks registration)
        ll="mirrorRA"
    raw=run(pp,SL,ll); dd=dedup(raw)
    results[ll]=dd; maxima[ll]=MAXS.get(ll,0.0)
    print(f"{ll} raw={len(raw)} dedup={len(dd)} maxS={maxima[ll]:.2f}",flush=True)
# uniform scramble x1 within bbox
rng=np.random.default_rng(4242)
pp=np.column_stack([rng.uniform(xy[:,0].min(),xy[:,0].max(),len(xy)),rng.uniform(xy[:,1].min(),xy[:,1].max(),len(xy))])
raw=run(pp,SL,"posscramble"); dd=dedup(raw); results["posscramble"]=dd; maxima["posscramble"]=MAXS.get("posscramble",0.0)
print(f"posscramble raw={len(raw)} dedup={len(dd)} maxS={maxima['posscramble']:.2f}",flush=True)
# displaced colour slice
slp=((C+1.25)>=0.5)&((C+1.25)<=2.0)
raw=run(xy,slp,"displaced+1.25"); dd=dedup(raw); results["displaced"]=dd; maxima["displaced"]=MAXS.get("displaced+1.25",0.0)
print(f"displaced raw={len(raw)} dedup={len(dd)} maxS={maxima['displaced']:.2f}",flush=True)

os.makedirs("work/muse_satclumps/results",exist_ok=True)
rows=[]
for mode,lst in results.items():
    for r in lst: r=dict(r); r["mode"]=mode; rows.append(r)
pd.DataFrame(rows).to_csv(f"work/muse_satclumps/results/candidates_{prog}.csv",index=False)
summ=dict(prog=prog,n_denom=int(len(SAMP)),n_slice=int(SL.sum()),ra0=ra0,dec0=dec0,
          thresh=dict(S=S_MIN,excess=EX_MIN,N=N_MIN,scales=SCALES,annulus="2R-4R",centres=centres_note),
          counts_raw_note="counts below are deduped (120 arcsec)",counts={m:len(v) for m,v in results.items()},
          maxima_S=maxima)
json.dump(summ,open(f"work/muse_satclumps/results/summary_{prog}.json","w"),indent=1)
print(json.dumps(summ,indent=1),flush=True)
