"""Offline replay of public LCO and IRSA/ZTF cutout measurements."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
rng=np.random.default_rng(7331)
med=np.nanmedian
out=Path('results');out.mkdir(exist_ok=True)
periods={'early':('2018-01-01','2022-12-31'),'low':('2024-09-01','2024-12-31'),'summer':('2025-07-01','2025-10-31'),'winter':('2025-12-01','2026-07-31'),'autumn':('2026-09-01','2026-11-30')}
tests=[('ztf_r','summer','winter'),('lco_r','summer','winter'),('lco_r','winter','autumn'),('lco_i','low','autumn'),('lco_r','low','autumn'),('ztf_r','early','winter'),('lco_r','early','winter'),('lco_r','early','autumn'),('lco_i','early','autumn')]
def calibrate(arr):
    norm=med(arr[:,1:],axis=1)
    for j in range(4):
        diff=arr-norm[:,None]
        base=med(diff,axis=0)
        e=diff-base[None,:]
        err=med(abs(e),axis=0)*1.4826
        good=(err<.25)&(np.isfinite(e).sum(0)>=len(arr)*.4)
        good[0]=False
        if good.sum()<5:good[1:]=True
        norm=med((arr-base[None,:])[:,good],axis=1)
    corr=arr-norm[:,None]
    n=np.isfinite(corr[:,good]).sum(1)
    scat=med(abs((corr-base[None,:])[:,good]),axis=1)*1.4826
    fo=corr.copy()
    for j in np.where(good)[0]:
        use=good.copy();use[j]=False
        fo[:,j]=arr[:,j]-med((arr-base[None,:])[:,use],axis=1)
    return fo,n,scat,norm,good
def measure(z):
    yy,xx=np.mgrid[-6:7,-6:7]
    mask=np.isfinite(z)&(xx**2+yy**2<32)
    y=z[mask]
    def model(p):
        x0,y0,scale,amp,b,ax,ay=p
        return b+ax*xx+ay*yy+amp*np.exp(-.5*((xx-x0)**2+(yy-y0)**2)/scale**2)
    if len(y)<20:return [np.nan]*6
    v=least_squares(lambda p:model(p)[mask]-y,[0,0,1.8,z[6,6],0,0,0],
        bounds=([-3,-3,1,-np.inf,-np.inf,-np.inf,-np.inf],[3,3,3,np.inf,np.inf,np.inf,np.inf])).x
    return [v[0],v[1],np.hypot(*v[:2]),v[2]*2.355,v[3],np.std(y-model(v)[mask])]
def analyze():
    t=pd.read_csv('apertures.csv',dtype={'id':str,'inst':str})
    pix=pd.read_csv('pixels.csv',dtype={'id':str})
    assert (t.id.values==pix.id.values).all()
    z=pix.iloc[:,1:].to_numpy().reshape(-1,13,13)
    t['window']='other'
    for k,(a,b) in periods.items():t.loc[t.day.between(a,b),'window']=k
    t['good']=False
    for series,h in t.groupby('series'):
        ii=h.index
        for label in ['small','wide','main']:
            m=h.filter(regex='^'+label+'[0-9]+$').to_numpy()
            fo,n,s,norm,good=calibrate(m)
            t.loc[ii,label]=fo[:,0]
        t.loc[ii,'used_controls']=n;t.loc[ii,'field_MAD']=s
        t.loc[ii,'good']=np.isfinite(fo[:,0])&(n>=8)&(s<=.16)
        t.loc[ii,'norm']=norm
        for j in range(1,fo.shape[1]):t.loc[ii,'c'+str(j)]=fo[:,j]
        z[ii]*=10**(.4*norm[:,None,None])
    cols=['main','small','wide']+['c'+str(j) for j in range(1,fo.shape[1])]
    cols0=['id','series','inst','day','window','exptime','seeing','dx','dy','field_MAD','used_controls','good','norm']
    t[cols0+cols].to_csv(out/'frames.csv',index=False,float_format='%.6f')
    t=t[t.good].copy()
    g=t.groupby(['series','window','day'])
    days=g[cols].median().reset_index()
    daily=np.stack([med(z[kk.index],axis=0) for _,kk in g])
    days.to_csv(out/'nights.csv',index=False,float_format='%.6f')
    print('Counts, measurements, accepted, nights')
    print(t.groupby('series').size(),days.groupby('series').size())
    print(days.groupby(['series','window']).main.agg(['size','median','std']).round(3))
    changes=[];points=[];mosaics=[];subsets=[]
    def delta(h1,h2):
        return med(h2[cols].values,axis=0)-med(h1[cols].values,axis=0)
    for j,(series,w1,w2) in enumerate(tests):
        cur=days[days.series==series]
        a,b=[cur[cur.window==w] for w in [w1,w2]]
        if not len(a) or not len(b):continue
        dv=delta(a,b)
        def draw(u):return med(rng.choice(u.main.to_numpy(),size=(4000,len(u))),axis=1)
        lo,hi=np.percentile(draw(b)-draw(a),[2.5,97.5])
        c1=a.iloc[:,6:].count().values;c2=b.iloc[:,6:].count().values
        keep=(c1>=max(2,len(a)/2))&(c2>=max(2,len(b)/2))
        ctl=dv[3:][keep]
        for idx,v in enumerate(dv[3:]):
            points.append(dict(test=j,id=idx+1,change=v,n1=c1[idx],n2=c2[idx],used=keep[idx]))
        stackA,stackB=[med(daily[u.index],axis=0) for u in [a,b]]
        diff=stackB-stackA;pos=measure(diff)
        mosaics.append(dict(test=j,**{'p'+str(l):x for l,x in enumerate(diff.ravel())}))
        changes.append([j,series,w1,w2,len(a),len(b),*dv[:3],lo,hi,len(ctl),(abs(ctl)>=abs(dv[0])).sum(),np.max(abs(ctl)),*pos])
        for tag,cut in [('strict',t.field_MAD<=.12),('sharp',t.seeing<=3.0),('sq',t.inst.str.startswith('sq')),('fa',t.inst.str.startswith('fa')),('651',t.inst=='651'),('all',t.good)]:
            sub=t[(t.series==series)&cut]
            aa,bb=[sub[sub.window==w].groupby('day')[cols].median() for w in [w1,w2]]
            if len(aa) and len(bb):
                subsets.append([j,tag,len(aa),len(bb),delta(aa,bb)[0]])
        for parity in [0,1]:
            aa,bb=a.iloc[parity::2],b.iloc[parity::2]
            if len(aa) and len(bb):subsets.append([j,['odd','even'][parity],len(aa),len(bb),delta(aa,bb)[0]])
    result=pd.DataFrame(changes,columns='test series first last n1 n2 change small wide lo hi nc larger max_abs_ctrl east north offset fwhm amplitude rms'.split())
    print(result.round(3).to_string(index=False))
    result.to_csv(out/'changes.csv',index=False,float_format='%.7f')
    pd.DataFrame(points).to_csv(out/'controls.csv',index=False,float_format='%.6f')
    pd.DataFrame(mosaics).to_csv(out/'difference.csv',index=False,float_format='%.8g')
    pd.DataFrame(subsets,columns=['test','subset','n1','n2','change']).to_csv(out/'sensitivity.csv',index=False,float_format='%.6f')
if __name__=='__main__':analyze()
