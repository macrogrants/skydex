from pathlib import Path
import pandas as pd, numpy as np
from carry import carry
root=Path(__file__).resolve().parent
def inputs(col,ep,alt,step,neighbor):
    if col in ('smooth','circle'):
        b=pd.read_csv(root/'pixels.csv').query('epoch==@ep').copy()
        y=b[col+'_uncut'].values
        limit=5*max(.003,1.4826*np.nanmedian(np.abs(y)))
        b['signal']=np.clip(y,-limit,limit)
        b=b.dropna(subset=['t','signal','x','y'])
        t=b.t.to_numpy()
        x=np.column_stack([np.ones(len(t)),t-t.mean(),*[fun(h*2*np.pi*v) for v in (b.x,b.y) for h in (1,2) for fun in (np.sin,np.cos)]])
    else:
        b=pd.read_csv(root/'light.csv').query('epoch==@ep').dropna(subset=[col]).copy()
        b['signal']=b[col]
        t=b.t.to_numpy()
        x=np.column_stack([pd.get_dummies(b.filt,dtype=float).to_numpy(),t-t.mean()])
    if neighbor:
        g=pd.read_csv(root/'bright.csv').query('epoch==@ep').set_index('i').reindex(b.i)
        valid=g.neighbor.notna().values
        assert np.allclose(g.t.values[valid],t[valid],rtol=0,atol=2e-8)
        x=np.c_[x,100*g.neighbor.to_numpy()]
    k=np.isfinite(x).all(axis=1)
    return b.signal.values[k],np.pi*(alt.rate*t[k]-alt.peak),x[k],b.i.to_numpy()[k]//step
def run():
    data=[]
    for col in ('flux','aper','smooth','circle'):
        for ep in ('DA' if col in ('flux','aper') else 'A'):
            for neighbor in ([False,True] if ep=='A' else [False]):
                for alt in pd.read_csv(root/'rates.csv').itertuples():
                    for step in (12,24):
                        u,v=[inputs(col,q,alt,step,neighbor) for q in ['B',ep]]
                        r=carry(u,v)
                        r.pop('odd',None)
                        data.append(dict(ep=ep,col=col,neighbor=neighbor,rate=alt.rate,step=step,train=len(u[0]),test=len(v[0]),**r))
    z=pd.DataFrame(data)
    print(z[(z.step==24)&(~z.neighbor)][['ep','col','rate','ratio','gain','gain_min','gain_max']].round(5).to_string(index=False))
    print('successful omissions',z.n_omit.sum(),'of',z.n_blocks.sum())
    print('neighbor',z.query("neighbor and step==24 and abs(rate-6.473)<1e-8")[['col','gain','gain_min','gain_max']].round(5).to_string(index=False))
    return z
if __name__=='__main__':run().to_csv('prediction.csv',index=False)
