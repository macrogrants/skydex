from pathlib import Path
import pandas as pd,numpy as np
from astropy.timeseries import LombScargle
root=Path(__file__).resolve().parent
src=Path('findings/code')
def find(part):return next(src.glob('gaia-dr4-'+part+'*'))
def model(t,f):
    x=2*np.pi*f*t
    return np.column_stack([np.ones(len(t)),np.cos(x),np.sin(x)])
def train(t,y,e,center,span=.03):
    freq=np.linspace(center-span,center+span,int(np.ptp(t)*2*span*12)+40)
    ls=LombScargle(t,y,e)
    pw=ls.power(freq,method='cython')
    f=freq[pw.argmax()]
    return f,model_fit(t,y,e,f),pw.max()
def model_fit(t,y,e,f):
    return np.linalg.lstsq(model(t,f)/e[:,None],y/e,rcond=None)[0]
def score(t,y,e,split,fc):
    f,b,pw=train(t[split],y[split],e[split],fc)
    v=~split
    null=((y[v]-np.average(y[split],weights=e[split]**-2))/e[v])**2
    resid=((y[v]-model(t[v],f)@b)/e[v])**2
    return f,1-resid.sum()/null.sum(),resid.sum(),null.sum()
def zz():
    d=pd.read_csv(find('495742')/'photometry_bjd_tdb.csv')
    d['y']=d.mag-d.groupby('band').mag.transform('median')
    d['year']=pd.to_datetime(d.bjd_tdb,origin='julian',unit='D').dt.year
    g=d[d.band=='Gaia_G']
    z=d[d.survey=='ZTF'].sort_values('bjd_tdb')
    for h in [g,z]:
        t=h.bjd_tdb.to_numpy()-2459000
        y=h.y.to_numpy()
        e=h.mag_err.to_numpy()
        print('global n',len(h),'center, -sid, +sid, short alias')
        for fc in [140.5,139.4972621,141.5027379,35.3956]:
            f,b,p=train(t,y,e,fc)
            print(round(f,7),round(p,4))
    print('year / N / full peak / 2-way alternate-night test R2 local, -sid, +sid / leave-year-out central R2')
    rows=[]
    for yr in sorted(z.year.unique()):
        keep=z.year.to_numpy()==yr
        u,v,s=t[keep],y[keep],e[keep]
        f,b,pw=train(u,v,s,140.5)
        split=np.unique(np.floor(u+.5),return_inverse=True)[1]%2==0
        fold=[]
        for fc in [140.5,139.4972621,141.5027379]:
            a=np.array([score(u,v,s,k,fc) for k in (split,~split)])
            fold.append(1-a[:,2].sum()/a[:,3].sum())
        global_fit=score(t,y,e,~keep,140.5)
        print(yr,len(u),round(f,6),np.round(fold,3),round(global_fit[1],3))
        rows.append([yr,len(u),f,*fold,*global_fit])
    tab=pd.DataFrame(rows,columns='year n peak local minus plus global_freq global_score global_loss global_null'.split())
    tab.to_csv(Path('season.csv'),index=False)
    print('pooled full-season holdout',1-tab.global_loss.sum()/tab.global_null.sum())
    print('chronological train pre-2023',score(t,y,e,z.year.to_numpy()<2023,140.5)[:2])
    # Noise control. Fixed phase and frequency sampled on the same nights, with
    # residuals sign-flipped by night after fitting each observed seasonal peak.
    rng=np.random.default_rng(421)
    synth=[]
    for yr in sorted(z.year.unique()):
        keep=z.year.to_numpy()==yr
        u,v,s=t[keep],y[keep],e[keep]
        f,b,pw=train(u,v,s,140.5)
        noise=v-model(u,f)@b
        n=np.unique(np.floor(u+.5),return_inverse=True)[1]
        vals=np.hypot(*b[1:])*np.sin(2*np.pi*140.5051*u)[:,None]+noise[:,None]*rng.choice([-1,1],(n.max()+1,300)) [n]
        grid=np.arange(140.47,140.53001,.0001)
        # Project all synthetic series on the weighted harmonic basis.
        def power(f):
            q=np.linalg.qr(model(u,f)/s[:,None])[0]
            return np.sum((q[:,1:].T@(vals/s[:,None]))**2,axis=0)
        synth.append(grid[np.argmax([power(f) for f in grid],axis=0)])
    spread=np.ptp(synth,axis=0)
    print('frequency span observed',np.ptp(tab.peak),'fixed control median/95/max',np.percentile(spread,[50,95,100]),'exceedances',sum(spread>=np.ptp(tab.peak)))
if __name__=='__main__':zz()
