"""TIC 178938417 • reconstruct from public SPOC FITS data. Times are BTJD."""
import numpy as np,pandas as pd
from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter
from scipy.signal import find_peaks
import warnings
out=Path('results');out.mkdir(exist_ok=True)
tic=178938417
slist=[5,32,98,106,107,108,109]
cat=6.265319211083487; ce=1443.0012232066001
def series():
    block=[]
    for s in slist:
        f=Path('input')/f'{tic}-{s}-lc.fits'
        if f.exists():
            with fits.open(f) as h:
                assert h[0].header['TICID']==tic and h[0].header['SECTOR']==s
                tab=h[1].data
                t,y,z,q=[tab[k].astype(float) for k in ['TIME','PDCSAP_FLUX','SAP_FLUX','QUALITY']]
        else:
            d=np.load(f'input/{tic}_{s}.npz')
            t,y,z,q=[d[k].astype(float) for k in ['t','flux','sap','q']]
        w=(q==0)&np.isfinite(t+y+z)
        def sub(y):
            y=y[w]/np.median(y[w]);return 1e6*(y-median_filter(y,361))
        block.append(pd.DataFrame(dict(s=s,t=t[w],y=sub(y),sap=sub(z))))
    return pd.concat(block,ignore_index=True)
def peaks(d):
    e=[]
    for s,h in d.groupby('s'):
        t,y=h.t.values,h.y.values
        z=pd.Series(y).rolling(15,center=True).median().to_numpy()
        ii=find_peaks(-z,distance=200,prominence=1700,height=1600)[0]
        for i in ii:
            w=abs(t-t[i])<.085
            u=t[w];v=y[w]
            if len(u)<95 or (np.diff(u)>.015).any():continue
            k=np.clip(-v-1000,0,None)
            tc=np.average(u,weights=k)
            core=abs(u-tc)<.012
            dep=-np.median(v[core])
            e.append([s,tc,dep,-np.median(h.sap.values[w][core]),(v<-1600).sum()*2])
    return pd.DataFrame(e,columns='sector center ppm sap_ppm min_below_1600'.split())
def circ(t,p,e):
    return ((t-e+p/2)%p)-p/2
def fitg(a):return np.polyfit(a.cycle,a.center,1)
def fit(e):
    # Exploratory cycle assignment from the mean spacing between the deep
    # S5 event near 1443 and the first S107 dip of that type near 4269.
    init=(4269.338-1443.001)/round((4269.338-1443.001)/5.97575)
    e=e.copy()
    e['cycle']=np.rint((e.center-ce)/init).astype(int)
    e['offset']=e.center-ce-e.cycle*init
    e['kind']=np.select([abs(e.offset)<.07,abs(e.offset+2.53)<.07],['A','B'],default='other')
    e['oc_min']=np.nan;e['early_pred_min']=np.nan
    params={}
    for k,h in e[e.kind!='other'].groupby('kind'):
        p,b=fitg(h);p1,b1=fitg(h[h.sector<=32])
        jack=[fitg(h[h.sector!=s])[0] for s in slist]
        print(k,len(h),'fit',p,b,'early',p1,b1,'jack',min(jack),max(jack))
        params[k]=(p,b)
        e.loc[h.index,'oc_min']=1440*(h.center-b-h.cycle*p)
        e.loc[h.index,'early_pred_min']=1440*(h.center-b1-h.cycle*p1)
    return e,params
def schedule(d,p,b):
    # Same +/-17.28 min core and minimum coverage, regardless of period.
    rows=[]
    for s,h in d.groupby('s'):
        t=h.t.values
        for n in range(int(np.floor((t[0]-b)/p)),int(np.ceil((t[-1]-b)/p))+1):
            tc=b+p*n;w=abs(t-tc)<.012
            if w.sum()<12:continue
            rows.append([s,n,tc,w.sum(),-np.median(h.y.values[w]),-np.median(h.sap.values[w])])
    return pd.DataFrame(rows,columns='s cycle t n depth sap'.split())
def pixels(e):
    rows=[];images={}
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',category=RuntimeWarning)
        for s in [5,32,98]:
            with fits.open(f'input/{tic}-{s}-tp.fits') as h:
                assert h[0].header['TICID']==tic and h[0].header['SECTOR']==s
                y=h[1].data;q=y['QUALITY']==0;t=y['TIME'][q];f=y['FLUX'][q].astype(float)
                x0,y0=map(float,WCS(h[2].header).world_to_pixel_values(68.276106,-24.013555))
                mask=(h[2].data&2)>0
                yy,xx=np.indices(mask.shape)
                for k in ['A','B']:
                    stacks=[];ref=[]
                    for tc in e[(e.kind==k)&(e.sector==s)].center:
                        dt=t-tc;a=(dt>-.11)&(dt<-.07);b=(dt>.07)&(dt<.11);c=abs(dt)<.012
                        if min(a.sum(),b.sum(),c.sum())<12:continue
                        base=.5*(np.nanmedian(f[a],axis=0)+np.nanmedian(f[b],axis=0))
                        stacks.append(base-np.nanmedian(f[c],axis=0));ref.append(base)
                    dif=np.nanmedian(stacks,axis=0);mean=np.nanmedian(ref,axis=0)
                    ky,kx=np.unravel_index(np.nanargmax(dif),dif.shape)
                    def cen(im):
                        wt=np.where(np.isfinite(im)&(np.hypot(xx-x0,yy-y0)<2.5),np.maximum(im,0),0)
                        return np.average(xx,weights=wt),np.average(yy,weights=wt)
                    x,y=cen(dif);u,v=cen(mean)
                    rows.append([s,k,len(stacks),x0,y0,kx,ky,x,y,u,v,np.hypot(x-x0,y-y0),np.hypot(x-u,y-v),1e6*np.nansum(dif[mask])/np.nansum(mean[mask])])
                    images[str(s)+k]=dif
    pd.DataFrame(rows,columns='s kind count target_x target_y peak_x peak_y diff_x diff_y reference_x reference_y offset_pix ref_offset_pix depth_ppm'.split()).to_csv(out/'pixels.csv',index=False,float_format='%.6f')
    np.savez(out/'maps.npz',**images)
def clocks(d,params):
    checks=[]
    for name,(p,b) in dict(Villanova=(cat,ce),original=(5.97575,4269.330971313882),**params).items():
        j=schedule(d,p,b)
        j['clock']=name;checks.append(j)
        print(name,'hits',sum(j.depth>2000),len(j),'median',round(j.depth.median()),'SAP',sum(j.sap>2000),'early',sum((j.s<=106)&(j.depth>2000)),sum(j.s<=106))
    pd.concat(checks).to_csv(out/'tests.csv',index=False,float_format='%.7f')
    data=[]
    for col in ['y','sap']:
        for name,(p,b) in dict(Villanova=(cat,ce),original=(5.97575,4269.330971313882),rotation=(5.6046,ce),**params).items():
            for subset,w in [('earlier',d.s<=106),('all',d.s>0)]:
                phase=circ(d.t.values[w],p,b)/p
                # A sliding interval with 0.006 cycle width tests for a deep coherent eclipse at ANY phase.
                i=np.floor((phase+.5)*1000).astype(int)%1000
                n=np.bincount(i,minlength=1000);y=np.bincount(i,d[col].values[w],minlength=1000)
                def sm(v):return sum(np.roll(v,k) for k in range(-3,3))
                m=-sm(y)/sm(n)
                data.append([col,name,subset,int(sm(n)[np.argmax(m)]),np.max(m)])
    pd.DataFrame(data,columns='source clock subset n max_depth'.split()).to_csv(out/'folds.csv',index=False,float_format='%.5f')
if __name__=='__main__':
    d=series();print(len(d));e,params=fit(peaks(d))
    e.to_csv(out/'events.csv',index=False,float_format='%.9f')
    print(e.groupby(['sector','kind'])[['ppm','oc_min','early_pred_min']].median().round(2))
    clocks(d,params);pixels(e)
