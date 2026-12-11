import numpy as np, pandas as pd
R=pd.read_csv('diffmags.csv')
W=[('2025-10-23','2025-11-11'),('2025-11-24','2025-12-21'),('2025-12-28','2026-02-04'),('2025-10-23','2026-02-04'),('2026-08-29','2026-10-07'),('2026-09-02','2026-09-30'),('2026-10-01','2026-10-07'),('2025-08-13','2025-10-20')]
def clip(x):
    x=x[np.isfinite(x)]
    if len(x)>=4:
        m=np.median(x); s=1.4826*np.median(abs(x-m))+1e-9; x=x[abs(x-m)<4*s]
    return x
def off(g,lo,hi,smax,ref):
    x=clip(g[(g.date>=lo)&(g.date<=hi)&(g.seeing<=smax)].dmag.values); n=len(x)
    r=clip(ref.dmag.values)
    return x.mean(), np.hypot(x.std(ddof=1)/np.sqrt(n), r.std(ddof=1)/np.sqrt(len(r))), n
rows=[]
for smax in [2.4,9]:
  for b in ['zg','zr']:
    B=R[R.band==b]
    for lo,hi in W:
        res={}
        for sid,g in B.groupby('star'):
            ref=g[g.season=='2024']
            res[sid]=off(g,lo,hi,smax,ref)
        c=np.array([v[0] for k,v in res.items() if k!='T']); t=res['T']
        rows.append(dict(seeing_max=smax,band=b,window=f'{lo}..{hi}',n=t[2],offset=t[0],err=t[1],chk_min=c.min(),chk_max=c.max(),chk_median=c.mean() if False else np.median(c),chk_sd=c.std(ddof=1),tgt_minus_chk_median=t[0]-np.median(c)))
O=pd.DataFrame(rows); pd.set_option('display.width',250); print(O.round(3).to_string()); O.to_csv('window_offsets.csv',index=False)
