from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
import glob,numpy as np,csv
from pathlib import Path
P,E=5.104095,1330.0693
Q=5.1038035991524655
def load(tic,raw=False):
    series={}
    for k in glob.glob(f'{tic}-*.fits'):
        s=int(k.split('-')[1].split('.')[0])
        h=fits.getheader(k,1)
        assert h['BJDREFI']==2457000 and h['TIMESYS']=='TDB'
        f=fits.getdata(k)
        t,y=f['TIME'],f['SAP_FLUX' if raw else 'DET_FLUX' if 'DET_FLUX' in f.names else 'KSPSAP_FLUX']
        ok=(f['QUALITY']==0)&np.isfinite(t+y)&(y>0)
        series[s]=t[ok],y[ok].astype(float)/np.median(y[ok])
    return dict(sorted(series.items()))
def calcs(t,y,c):
    def window(a,b):
        l,r=np.searchsorted(t,c+a/24),np.searchsorted(t,c+b/24)
        n=r-l
        med=np.full(c.shape,np.nan)
        for k in np.unique(n[n>0]):
            ok=n==k
            med[ok]=np.median(y[l[ok,None]+np.arange(k)],axis=1)
        return med
    return 1e6*(.5*(window(-4,-1.5)+window(1.5,4))-window(-.4,.4))
def depths(series,p,e,phase):
    y=[];ids=[]
    for s,(t,f) in series.items():
        for n in range(int(np.floor((t[0]-e)/p))-1,int(np.ceil((t[-1]-e)/p))+1):
            d=calcs(t,f,e+p*(n+phase))
            if np.isfinite(d).any(): y.append(d);ids.append((s,n))
    return np.array(ids),np.array(y)
def null():
    r=np.random.default_rng(263176654)
    u=r.random(5000)
    return u[abs((u+.25)%.5-.25)>.08][:2000]
def test(series,p,e,label,extended=False):
    off=null()
    grid=np.arange(400,601)/1000
    ph=np.r_[0,.5,.4983,grid,off]
    fit=None
    for name,a in [('development',[s for s in series if s<=55]),('test',[s for s in series if s>55]),('latest',[max(series)])]:
        ids,d=depths({s:series[s] for s in a},p,e,ph)
        y=np.nanmedian(d,axis=0)
        if fit is None:
            fit=np.argmax(y[43:164])+43
            wide=np.argmax(y[3:204])+3
        print(label,name,a,'N samples',sum(len(series[s][0]) for s in a),'null median & robust scatter ppm',np.round([np.median(y[-2000:]),np.median(abs(y[-2000:]-np.median(y[-2000:])))*1.4826],1))
        for j in list(dict.fromkeys([0,fit,wide,1,2] if extended else [0])):
            print(' phase',ph[j], 'events',np.isfinite(d[:,j]).sum(),'depth ppm',round(y[j],1),'odd even',np.round([np.nanmedian(d[ids[:,1]%2==z,j]) for z in [1,0]],1),'# controls >=',np.sum(y[-2000:]>=y[j]))
        if extended:
            with open(label+'-'+name+'.csv','w',newline='') as f:
                w=csv.writer(f);w.writerow(['sector','cycle','primary_ppm','secondary_ppm','phase0.5_ppm','phase0.4983_ppm'])
                for k,v in zip(ids,d):
                    if np.isfinite(v[[0,fit,1,2]]).any():w.writerow([*k,*v[[0,fit,1,2]]])
def blind(t,y):
    b=BoxLeastSquares(t,y)
    q=b.autopower(np.array([.04,.055,.075,.11]),minimum_period=.32,maximum_period=10,frequency_factor=1)
    i=np.argmax(q.power)
    print('Blind BLS P,t0,depth,duration',q.period[i],q.transit_time[i],q.depth[i],q.duration[i])
if __name__=='__main__':
    control=load(100100827)
    blind(*control[min(control)])
    test(control,.941452230,2456740.8056-2457000,'WASP18b')
    target=load(263176654)
    test(target,P,E,'QLP',True)
    test(target,Q,E,'SB1fixed')
    test(load(263176654,True),P,E,'SAP',True)
