import sys, time, numpy as np, pandas as pd
sys.path.insert(0,'hvs_work/code')
import orbits
from multiprocessing import Pool
POT=None
def init():
    global POT
    from galpy.potential.mwpotentials import McMillan17
    POT=McMillan17
def work(V):
    t=time.time()
    b,tb=orbits.rmin(V,POT,sign=-1); f,tf=orbits.rmin(V,POT,sign=+1)
    return b,tb,f,tf,time.time()-t
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else None
    s=pd.read_parquet('hvs_work/data/gaia_dr4_6d_vgc300_exact.parquet').reset_index(drop=True)
    if n: s=s.head(n)
    V=orbits.to_galpy(*(s[c].values for c in ['x','y','z','vx','vy','vz']))
    chunks=[V[i:i+500] for i in range(0,len(V),500)]
    t0=time.time(); outs=[]
    with Pool(4,initializer=init) as p:
        for k,o in enumerate(p.imap(work,chunks)):
            outs.append(o); print(k,len(chunks),round(o[4],1),round(time.time()-t0),flush=True)
    for k,name in enumerate(['rmin_back','tmin_back','rmin_fwd','tmin_fwd']):
        s[name]=np.concatenate([o[k] for o in outs])
    out='hvs_work/data/gaia_dr4_6d_vgc300_median_orbits_McM17%s.parquet'%('_test' if n else '')
    s.to_parquet(out); print('done',out)
    for lim in (0.5,1,2,4): print(lim,'back',(s.rmin_back<lim).sum(),'fwd',(s.rmin_fwd<lim).sum())
