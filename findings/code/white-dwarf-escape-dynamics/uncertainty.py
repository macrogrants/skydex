"""Use shared astrometric and cluster draws for the two force laws."""
import numpy as np
import pandas as pd
from pathlib import Path
from conservation import test, load
from orbit_audit import draw
import sys

def simulation(nd=128):
    a=draw(nd)
    results=[]
    for i in range(0,len(a),476*32):
        t=a.iloc[i:i+476*32]
        g=test(t)
        g['draw']=t.draw.values
        g['linear']=t.linear.values
        results.append(g[['row','draw','linear','energy','separate','joint','mw_margin','log_margin']])
        print('finished',i+len(g),flush=True)
    q=pd.concat(results,ignore_index=True)
    for name,f in [('all',q),('reselected',q[q.linear])]:
        print(name,f.groupby('draw')[['energy','separate','joint']].sum().quantile([.025,.5,.975]))
    return q

if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 128
    out=Path(sys.argv[2] if len(sys.argv)>2 else '.')
    q=simulation(n)
    g=q.groupby('row')
    t=load()[['row','source_id','host','label']].set_index('row')
    t['draws']=n
    t=t.join(g[['linear','energy','separate','joint']].sum())
    t['both_reselected_excluded']=(q.linear&q.joint).groupby(q.row).sum()
    for k in ['mw','log']:
        t[k+'_marg_p01']=g[k+'_margin'].quantile(.01)
    t.to_csv(out/('errors_'+str(n)+'.csv'),float_format='%.9g')
    if n==128:
        q.to_csv(out/'by_draw.csv',index=False)
    r=t.join(test(load()).set_index('row')[['joint']],rsuffix='_central')
    y=r[r.joint_central]
    print('nominal exclusions passing in at least 95/99% of draws',sum(y.joint>=.95*n),sum(y.joint>=.99*n))
    print(y.loc[y.source_id==4426435871273922560])
