import sys, os, json, time, traceback, multiprocessing as mp
sys.path.insert(0,'/workspace/exo-search/scripts'); sys.path.insert(0,'/workspace/k2-search/scripts')
import pandas as pd, numpy as np
csv,outdir,nw=sys.argv[1],sys.argv[2],int(sys.argv[3])
lim=int(sys.argv[4]) if len(sys.argv)>4 else None
d=pd.read_csv(csv)
if lim: d=d.head(lim)
rows=[r for _,r in d.iterrows() if not os.path.exists(f'/workspace/k2-search/{outdir}/{int(r.epic)}.json')]
print('todo',len(rows),flush=True)
def work(r):
    import k2lib
    try:
        meta=dict(camps=str(r['camps']),rho=float(r['rho']) if np.isfinite(r['rho']) else 1.0,kp=float(r['k2_kepmag']),teff=float(r['k2_teff']),rad=float(r['k2_rad']))
        res=k2lib.run(int(r.epic),meta=meta,outdir=outdir)
        return int(r.epic),res.get('flag'),res.get('error')
    except Exception as ex:
        return int(r.epic),None,repr(ex)[:200]
if __name__=='__main__':
    t0=time.time(); n=0; nf=0
    with mp.Pool(nw,maxtasksperchild=100) as p:
        for e,fl,err in p.imap_unordered(work,rows,chunksize=2):
            n+=1; nf+=bool(fl)
            if err and err!='nodata': print('ERR',e,err,flush=True)
            if n%50==0: print(time.strftime('%H:%M:%S'),n,'done',nf,'flagged',round((time.time()-t0)/n,2),'s/star',flush=True)
    print('DONE',n,nf,flush=True)
