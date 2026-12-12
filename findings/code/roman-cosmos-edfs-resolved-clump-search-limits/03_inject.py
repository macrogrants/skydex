import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
# usage: 03_inject.py <prog>  (RULES section 4)
prog=sys.argv[1]
SAMP=pd.read_parquet(f"work/muse_satclumps/samples/{prog}_point.parquet")
xy=np.column_stack([SAMP.x.values,SAMP.y.values]); C=SAMP.C.values; SL=SAMP.slice.values.astype(bool); M=SAMP.m158.values
slice_xy=xy[SL]; slice_M=M[SL]
rng=np.random.default_rng(20261212)
# candidate centres: random real points inset from bbox by 500"
xmin,ymin=xy.min(axis=0); xmax,ymax=xy.max(axis=0)
ha=[]; rows=[]
for Rinj in (30.0,60.0,120.0):
  for Ninj in (10,20,40,80):
    ntr=10; rec_blind=0; rec_centre=0
    for t in range(ntr):
        ctr=np.array([rng.uniform(xmin+500,xmax-500),rng.uniform(ymin+500,ymax-500)])
        # empirical members: resample slice sources (positions replaced by Gaussian clump)
        idx=rng.integers(0,len(slice_xy),Ninj)
        pos=ctr+rng.normal(0,Rinj/2.0,size=(Ninj,2))
        xya=np.vstack([xy,pos]); sla=np.concatenate([SL,np.ones(Ninj,bool)]); Ma=np.concatenate([M,slice_M[idx]])
        tree=cKDTree(xya)
        # at-centre statistic at Rinj
        ii=np.array(tree.query_ball_point([ctr],r=Rinj)[0]); ia=np.array(tree.query_ball_point([ctr],r=4*Rinj)[0])
        d2=((xya[ia]-ctr)**2).sum(axis=1); ia=ia[d2>(2*Rinj)**2]
        N=int(sla[ii].sum()); Nt=len(ii); Na=int(sla[ia].sum()); Nat=len(ia); f=Na/max(Nat,1)
        mu=Nt*f; var=Nt*f*(1-f)*(1+Nt/max(Nat,1)); S=(N-mu)/np.sqrt(var) if var>0 else 0.0; ex=N-mu
        centre_pass = (S>=7.0 and ex>=10 and N>=10)
        rec_centre+=int(centre_pass)
        # blind: grid step Rinj/2 within 2*Rinj of ctr, same statistic, any pass within 0.5R
        blind=False
        for dx in np.arange(-2*Rinj,2*Rinj+1,Rinj/2):
          for dy in np.arange(-2*Rinj,2*Rinj+1,Rinj/2):
            c2=ctr+np.array([dx,dy])
            if np.hypot(dx,dy)>0.5*Rinj and (dx!=0 or dy!=0): 
                if np.hypot(dx,dy)>0.5*Rinj: continue
            jj=np.array(tree.query_ball_point([c2],r=Rinj)[0]); kk=np.array(tree.query_ball_point([c2],r=4*Rinj)[0])
            d2=((xya[kk]-c2)**2).sum(axis=1); kk=kk[d2>(2*Rinj)**2]
            NN=int(sla[jj].sum()); NT=len(jj); NAA=int(sla[kk].sum()); NAT=len(kk)
            if NT<15 or NAT<50 or NN<10: continue
            ff=NAA/NAT
            if ff<=0 or ff>=1: continue
            mmu=NT*ff; vv=NT*ff*(1-ff)*(1+NT/NAT); SS=(NN-mmu)/np.sqrt(vv)
            if SS>=7.0 and NN-mmu>=10: blind=True
        rec_blind+=int(blind)
        rows.append(dict(prog=prog,Rinj=Rinj,Ninj=Ninj,trial=t,S_centre=float(S),excess_centre=float(ex),N_centre=N,centre_pass=bool(centre_pass),blind_pass=bool(blind)))
    ha.append((Rinj,Ninj,rec_centre,rec_blind))
    print(prog,"R",Rinj,"N",Ninj,"centre",rec_centre,"/10 blind",rec_blind,"/10",flush=True)
os.makedirs("work/muse_satclumps/results",exist_ok=True)
pd.DataFrame(rows).to_csv(f"work/muse_satclumps/results/injections_{prog}.csv",index=False)
print("done",prog,ha,flush=True)
