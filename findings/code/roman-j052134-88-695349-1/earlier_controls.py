"""Diagnostic comparison in the extra Roman pointings only."""
from earlier_check import *
warnings.simplefilter('ignore',RuntimeWarning)
meta=pd.read_csv("earlier.csv").query("mask=='main' and method=='smooth'")
out=[]
for ep in 'ON':
    d=read_frames('earlier_results',ep)
    z=meta[meta.group==ep].reset_index(drop=True)
    k=z.i.to_numpy()
    assert np.allclose(z.mjd,d['mjd'][k],rtol=0,atol=2e-10)
    for method,s in zip(['smooth','circle'],phot(d)[:2]):
        u=np.full_like(s[k],np.nan)
        for ii in z.groupby('filt').indices.values():
            v=s[k[ii]]
            v=v/np.nanmedian(v,axis=0)-1
            v[:,np.isfinite(v).sum(axis=0)<3]=np.nan
            u[ii]=v
        for j in range(65):
            comp=np.delete(u[:,1:],j-1,axis=1) if j else u[:,1:]
            r=z.assign(delta=np.where(np.isfinite(comp).sum(axis=1)>=30,u[:,j]-np.nanmedian(comp,axis=1),np.nan))
            for det in [False,True] if ep=='O' else [False]:
                out.append(dict(epoch=ep,method=method,det=det,j=j,id=d['id'][0,j],**fit(r,'test',det)))
f=pd.DataFrame(out)
f['sn']=f.signed/f.error
f.to_csv('earlier_ranks.csv',index=False)
for key,x in f.groupby(['epoch','method','det']):
    j=x[x.j==0].iloc[0]
    q=x[(x.j>0)&(x.n>=j.n*.75)&(x.filters>=3)&(x.power>=j.power/2)]
    print(key,'target',round(j.signed,5),round(j.sn,2),'nctrl',len(q),'higher amplitude',sum(q.signed>=j.signed),'higher ratio',sum(q.sn>=j.sn),'ctrl range',np.round(np.percentile(q.signed,[5,50,95]),4))
