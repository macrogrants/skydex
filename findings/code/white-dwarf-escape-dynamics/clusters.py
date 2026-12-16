"""Exploratory DR4 re-estimates for all 16 flagged label-2 pairs. See members-plan.md."""
import pandas as pd
import numpy as np
import sys
from conservation import BASE, test, load
def run():
    rng=np.random.default_rng(618004)
    a=load()
    z=pd.read_csv(BASE/'alternate.csv')
    y=test(a)
    a=a.loc[(y.label==2)&y.joint].copy()
    for k in ['ra','dec','pmra','pmdec','parallax']:
        a[k]=z.loc[a.index,'dr4_'+k]
    a['parallax']-=z.dr4_tentative_parallax_bias
    a=a.reset_index(drop=True)
    assert np.isfinite(a.parallax).all()
    t=pd.read_csv(BASE/'members.csv',float_precision='round_trip')
    def boot(x):
        med=np.median(x,axis=0)
        res=[np.median(x[rng.integers(len(x),size=(200,len(x)))],axis=1) for _ in range(10)]
        return np.vstack([med,*res])
    out=[]
    for threshold in [.8,.6]:
        for name,b in a.groupby('host'):
            g=t.loc[(t.host==name)&(t.Prob>=threshold)]
            v=g.rv.dropna().to_numpy()[:,None]
            usable=len(g)>=5 and len(v)>=3
            if usable:
                centers=np.hstack([boot(g[['ra','dec','plx','pmra','pmdec']].to_numpy()),boot(v)])
            for i in b.index:
                entry=dict(row=a.at[i,'row'],host=name,cut=threshold,n_ast=len(g),n_rv=len(v),usable=usable)
                if usable:
                    s=a.loc[[i]*len(centers)].reset_index(drop=True)
                    cols=['cra','cdec','cplx','cpe','cpn','crv']
                    s[cols]=centers
                    r=test(s)
                    entry.update(zip(cols,centers[0]))
                    entry.update(mw_margin=r.mw_margin.iloc[0],log_margin=r.log_margin.iloc[0],
                                 excluded=r.joint.iloc[0],boot_excluded=int(r.joint.iloc[1:].sum()))
                out.append(entry)
    return pd.DataFrame(out).sort_values(['cut','row'],ascending=[False,True])
if __name__=='__main__':
    z=run()
    print(z[['row','host','cut','n_ast','n_rv','crv','excluded','boot_excluded']].round(2).to_string(index=False))
    z.to_csv(sys.argv[1] if len(sys.argv)>1 else 'clusters.csv',index=False,float_format='%.10g')
