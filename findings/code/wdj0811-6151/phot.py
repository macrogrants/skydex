"""WDJ0811-6151 in DECam: aperture brightness against Gaia neighbours on the same detector image, every exposure (ooi files), plus cut-outs."""
import io,re,os,time,warnings,requests,numpy as np,pandas as pd; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.stats import sigma_clipped_stats as scs; from astropy.time import Time
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D='./runs/wd_rate/wdj0811/'; RA,DE=122.86536,-61.86640; H={'User-Agent':'generic-astro-client/1.0'}
X=pd.read_csv(D+'hdu_0811.csv'); X['fn']=X.archive_filename.str.split('/').str[-1]; X=X[X.fn.str.contains('_ooi_')].drop_duplicates('fn').sort_values('fn'); X['key']=X.fn.str[:17]; X=X.drop_duplicates('key',keep='last'); print(len(X),'exposures')
G=pd.read_csv(D+'gaia_nb_0811.csv')
def ap(im,x,y,r,ri=12,ro=18):
    yy,xx=np.ogrid[:im.shape[0],:im.shape[1]]; d=np.hypot(xx-x,yy-y); a=d<=r; s=im[(d>ri)&(d<ro)]; s=s[np.isfinite(s)]
    if len(s)<100 or not np.isfinite(im[a]).all(): return np.nan,np.nan
    m,md,sd=scs(s,sigma=2.5); n=a.sum(); return (im[a]-md).sum(),sd*np.sqrt(n*(1+n/len(s)))
R=[]; cut=[]
for r in X.itertuples():
    p=D+'fits/'+r.fn
    if not os.path.exists(p):
        for k in range(3):
            z=requests.get(re.sub(r'hdus=0,(\d+)',lambda m:'hdus=0,%d'%(int(m.group(1))+1),r.url),headers=H,timeout=280)
            if z.status_code==200 and len(z.content)>1e5: open(p,'wb').write(z.content); break
            time.sleep(3)
        else: print('failed',r.fn,z.status_code); continue
    h=fits.open(p); ph=h[0].header; im=None
    for e in h[1:]:
        w=WCS(e.header); x,y=w.all_world2pix(RA,DE,0)
        if 20<x<e.data.shape[1]-20 and 20<y<e.data.shape[0]-20: im=e.data.astype(float); hd=e.header; break
    if im is None: print('target off detector',r.fn); continue
    b=r.fn.split('_ooi_')[1][0]; mjd=ph.get('MJD-OBS',hd.get('MJD-OBS')); x0,x1,y0,y1=int(x)-260,int(x)+261,int(y)-260,int(y)+261; sx,sy=max(0,x0),max(0,y0); sub=im[sy:max(0,y1),sx:max(0,x1)]; fw=float(hd.get('FWHM',ph.get('FWHM',4)) or 4); rad=max(3.,min(6.,fw))
    q=[]
    for g in G.itertuples():
        gx,gy=w.all_world2pix(g.ra,g.dec,0); gx-=sx; gy-=sy
        if g.sep<1 or not(16.5<g.phot_g_mean_mag<20.2) or not(22<gx<sub.shape[1]-22 and 22<gy<sub.shape[0]-22): continue
        o=G[(G.source_id!=g.source_id)]; dn=np.hypot((o.ra-g.ra)*np.cos(np.radians(DE)),o.dec-g.dec)*3600
        if (dn[o.phot_g_mean_mag<g.phot_g_mean_mag+2.5]<3.5).any(): continue
        f,e_=ap(sub,gx,gy,rad)
        if f>0 and f/e_>10: q.append(g.phot_g_mean_mag+2.5*np.log10(f))
    if len(q)<3: print('too few comparison stars',r.fn,len(q)); continue
    zp=np.median(q); szp=1.4826*np.median(np.abs(np.array(q)-zp)); f,e_=ap(sub,x-sx,y-sy,rad); lim=zp-2.5*np.log10(5*e_); m=zp-2.5*np.log10(f) if f>0 else np.nan
    R.append(dict(date=Time(mjd,format='mjd').iso[:10],year=2000+(mjd-51544.5)/365.25,band=b,exp=float(ph.get('EXPTIME',0)),fwhm=fw,n=len(q),zp_sd=szp,snr=f/e_,m=m,em=1.0857*e_/f if f>0 else np.nan,lim5=lim,fn=r.fn)); c=sub[int(y-sy)-38:int(y-sy)+39,int(x-sx)-38:int(x-sx)+39]; cut.append((R[-1],c,w,x-sx-(int(x-sx)-38),y-sy-(int(y-sy)-38)))
T=pd.DataFrame(R).sort_values('year'); T.to_csv(D+'decam.csv',index=False); print(T.drop(columns='fn').round(2).to_string(index=False)); print('magnitudes are on the scale of neighbours\' Gaia G, not true g/r')
cut.sort(key=lambda a:(a[0]['year'])); k=len(cut); nc=7; nr=-(-k//nc); fig,ax=plt.subplots(nr,nc,figsize=(2*nc,2.2*nr),squeeze=False)
for a in ax.flat: a.axis('off')
for a,(q,c,w,xx,yy) in zip(ax.flat,cut):
    if c.size==0: continue
    _,md,sd=scs(c[np.isfinite(c)]); a.imshow(c,origin='lower',cmap='gray_r',vmin=md-2*sd,vmax=md+10*sd); a.plot(xx,yy,'o',ms=15,mfc='none',mec='#eb6834',mew=1.2); a.set_title(f"{q['date']} {q['band']} {q['exp']:.0f}s",fontsize=9)
plt.tight_layout(); plt.savefig(D+'stamps.png',dpi=95)
