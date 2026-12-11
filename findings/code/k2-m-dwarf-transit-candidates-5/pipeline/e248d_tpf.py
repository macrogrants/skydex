import sys, json, numpy as np, warnings
warnings.filterwarnings('ignore')
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
B='/workspace/k2-search'
h=fits.open('/var/tmp/k2-search-data/e248b/tpf_c14.fits.gz')
d=h[1].data; apm=h[2].data; w=WCS(h[2].header)
t=np.array(d['TIME'],float); fx=np.array(d['FLUX'],float); q=np.array(d['QUALITY'],int)
pc1=np.array(d['POS_CORR1'],float); pc2=np.array(d['POS_CORR2'],float)
pixok=np.isfinite(fx).mean(axis=0)>0.9
fx=np.where(pixok[None,:,:],np.nan_to_num(fx),0.0)
OTHERS=[(2.62415, 3076.0376, 0.05), (14.039, 3074.325, 0.1)]
def _omask(t):
    m=np.zeros(len(t),bool)
    for PP,TT,hw in OTHERS:
        ph=((t-TT+0.5*PP)%PP)-0.5*PP; m|=np.abs(ph)<hw
    return m
good=~_omask(t)&np.isfinite(t)&((q&1130799)==0)&np.isfinite(pc1)&np.isfinite(pc2)
print('good',good.sum(),'of',len(t))
P=21.9566; T0=3077.96
RA,DEC=157.839774,9.054213
xt,yt=w.all_world2pix([[RA,DEC]],0)[0]; print('target pix',xt,yt)
ny,nx=fx.shape[1:]; yy,xx=np.indices((ny,nx))
FX=fx.reshape(len(t),-1); npx=ny*nx
def gauss(x0,y0,sx,sy,th):
    out=np.zeros(xx.shape); c,s=np.cos(th),np.sin(th)
    for ox in (-1/3,0,1/3):
        for oy in (-1/3,0,1/3):
            X=xx-x0+ox; Y=yy-y0+oy; u=c*X+s*Y; v=-s*X+c*Y
            out+=np.exp(-0.5*((u/sx)**2+(v/sy)**2))
    return out/(9*2*np.pi*sx*sy)
mimg=np.nanmedian(fx[good],axis=0)
def model(p): a,dx,dy,sx,sy,th,bg=p; return a*gauss(xt+dx,yt+dy,sx,sy,th)+bg
res=least_squares(lambda p:((model(p)-mimg)*pixok).ravel(),[5000,0,0,0.9,0.9,0,0],bounds=([0,-1.5,-1.5,0.4,0.4,-1.6,-50],[1e6,1.5,1.5,2.5,2.5,1.6,50]))
pm=res.x; print('PSF fit amp %.0f shift (%.2f,%.2f) sig (%.2f,%.2f) th %.2f bg %.1f resid rms %.1f'%(pm[0],pm[1],pm[2],pm[3],pm[4],pm[5],pm[6],np.std(res.fun)))
sx,sy,th=pm[3:6]; X0,Y0=xt+pm[1],yt+pm[2]
G_t=gauss(X0,Y0,sx,sy,th)
ap=(apm&2)>0
HW=0.9; EXC=0.10; CORE=0.05
def design(dt,p1,p2): return np.vstack([np.ones_like(dt),dt,dt**2,dt**3,p1,p2,p1**2,p2**2,p1*p2]).T
def event_dip(tc,core_hw=CORE):
    wv=good&(np.abs(t-tc)<HW)
    if wv.sum()<50: return None
    dt=t-tc; inn=wv&(np.abs(dt)<EXC); fit=wv&~inn
    core=wv&(np.abs(dt)<core_hw)
    if core.sum()<1 or fit.sum()<40: return None
    p1=pc1-np.nanmean(pc1[wv]); p2=pc2-np.nanmean(pc2[wv])
    Xd=design(dt/HW,p1/np.nanstd(p1[wv]),p2/np.nanstd(p2[wv]))
    ok=fit&np.isfinite(Xd).all(axis=1)
    out=np.zeros(npx); err=np.zeros(npx)
    for k in range(npx):
        y=FX[:,k]; m=ok.copy()
        for it in range(3):
            c=np.linalg.lstsq(Xd[m],y[m],rcond=None)[0]; r=y-Xd@c; s=1.4826*np.median(np.abs(r[m]-np.median(r[m]))); m=ok&(np.abs(r)<4*s)
        out[k]=-(r[core].mean()); err[k]=max(s,1e-3)/np.sqrt(core.sum())
        if not pixok.ravel()[k]: out[k]=0.0; err[k]=1e9
    return out,err,int(core.sum())
ev=[T0+n*P for n in range(-1,30)]
ev=[e for e in ev if t[good].min()<e<t[good].max()]
import os
SUF=os.environ.get('SUF','')
if os.environ.get('EXCL'): ev=ev[1:]
R=[event_dip(e) for e in ev]
use=[(e,r) for e,r in zip(ev,R) if r is not None]
print('events used',len(use),'of',len(ev))
def stack(items):
    D=np.array([r[0] for r in items]); E=np.array([r[1] for r in items]); wt=1/E**2
    return ((D*wt).sum(0)/wt.sum(0)), (1/np.sqrt(wt.sum(0)))
Dr,Er=stack([r for e,r in use]); Dr2=Dr.reshape(ny,nx); Er2=Er.reshape(ny,nx)
flux_ap=float(np.nanmedian(FX[good][:,ap.ravel()].sum(axis=1)))
print('median aperture flux',round(flux_ap))
def fitpos(D):
    D=np.nan_to_num(D)
    f=lambda p:(p[0]*gauss(p[1],p[2],sx,sy,th)-D).ravel()
    r=least_squares(f,[float(np.clip(D.max()*6,1,5e4)),X0,Y0],bounds=([-1e5,-2,-2],[1e5,nx+1,ny+1]))
    cov=np.linalg.pinv(r.jac.T@r.jac)*np.var(r.fun); return r.x,np.sqrt(np.diag(cov))
def amp_fixed(D): return float(np.linalg.lstsq(G_t.ravel()[:,None],D.ravel(),rcond=None)[0][0])
pos,pe=fitpos(Dr2); a0=amp_fixed(Dr2)
print('REAL: aperture dip %.1f +- %.1f e/s -> depth %.0f ppm ; target-PSF amplitude %.1f e/s (total star ~%.0f e/s => %.0f ppm)'%(Dr2[ap].sum(),np.sqrt((Er2[ap]**2).sum()),Dr2[ap].sum()/flux_ap*1e6,a0,pm[0],a0/pm[0]*1e6))
print('free-position fit: pixel (%.3f,%.3f)+-(%.3f,%.3f) vs target (%.3f,%.3f): offset (%.2f", %.2f") +- (%.2f",%.2f")'%(pos[1],pos[2],pe[1],pe[2],X0,Y0,3.98*(pos[1]-X0),3.98*(pos[2]-Y0),3.98*pe[1],3.98*pe[2]))
print('per-event aperture dips (e/s):',[(round(float(e),2),round(float(r[0][ap.ravel()].sum()),1),round(float(np.sqrt((r[1][ap.ravel()]**2).sum())),1)) for e,r in use],flush=True)
# controls
rng=np.random.default_rng(5); ctr=[]
for k in range(300):
    items=[]
    for e in ev:
        off=rng.uniform(0.9,2.1)*rng.choice([-1,1]); r=event_dip(e+off)
        if r is not None and np.all(np.abs(r[0])<400): items.append(r)
    if len(items)<max(3,len(use)-1): continue
    D,E=stack(items); D2=D.reshape(ny,nx); ps,pse=fitpos(D2)
    ctr.append((D2[ap].sum(),amp_fixed(D2),ps[1]-X0,ps[2]-Y0))
ctr=np.array(ctr)
print('CONTROLS n=%d: aperture sum mean %.1f std %.1f; PSF amp std %.1f; centroid scatter (px) %.2f %.2f'%(len(ctr),ctr[:,0].mean(),ctr[:,0].std(),ctr[:,1].std(),ctr[:,2].std(),ctr[:,3].std()))
print('REAL aperture dip = %.1f sigma above controls; PSF amp %.1f sigma'%((Dr2[ap].sum()-ctr[:,0].mean())/ctr[:,0].std(),(a0-ctr[:,1].mean())/ctr[:,1].std()))
print('control centroid offsets >= real? frac of controls with a fitted centroid within the real offset radius of target: n/a; max |control offset| %.2f px'%np.max(np.hypot(ctr[:,2],ctr[:,3])))
# aperture-size test: radius from the target PSF centre
dist=np.hypot(xx-X0,yy-Y0)
print('depth vs aperture radius (r_px, npix, dip e/s +- control sigma, flux e/s, depth ppm):')
ap_rows=[]
# controls for each radius
ctrD=[]
rng=np.random.default_rng(9)
for k in range(200):
    items=[]
    for e in ev:
        off=rng.uniform(0.9,2.1)*rng.choice([-1,1]); r=event_dip(e+off)
        if r is not None and np.all(np.abs(r[0])<400): items.append(r)
    if len(items)>=max(3,len(use)-1): ctrD.append(stack(items)[0].reshape(ny,nx))
ctrD=np.array(ctrD)
for rad in (0.8,1.2,1.6,2.0,2.5,3.0,4.0):
    m=dist<=rad; fl=float(np.nanmedian(FX[good][:,m.ravel()].sum(axis=1)))
    dip=Dr2[m].sum(); sc=ctrD[:,m].sum(axis=1).std()
    ap_rows.append((rad,int(m.sum()),float(dip),float(sc),fl,float(dip/fl*1e6),float(sc/fl*1e6)))
    print('  r=%.1f n=%2d dip %.1f +- %.1f e/s flux %.0f depth %.0f +- %.0f ppm'%ap_rows[-1])
# per-pixel depth
print('per-pixel depth (ppm) where pixel flux>100 e/s:')
for j in range(ny-1,-1,-1):
    print(' '.join(('%6.0f'%(Dr2[j,i]/mimg[j,i]*1e6)) if mimg[j,i]>100 else '   --- ' for i in range(nx)))
print('per-pixel flux:'); print(np.round(mimg).astype(int))
print('per-pixel dip/err:'); print(np.round(Dr2/Er2,1))
# per-event aperture-sum dips
pe_=[(round(e,2),round(float(r[0][ap.ravel()].sum()),1),round(float(np.sqrt((r[1][ap.ravel()]**2).sum())),1)) for e,r in use]
print('per-event aperture dip (e/s):',pe_)
# per-event with scatter in controls: sigma from controls
json.dump(dict(Dr=Dr2.tolist(),Er=Er2.tolist(),pos=pos.tolist(),pe=pe.tolist(),X0=float(X0),Y0=float(Y0),ap=ap.astype(int).tolist(),mimg=mimg.tolist(),ctr=ctr.tolist(),ap_rows=ap_rows,flux_ap=flux_ap,per_event=pe_,a0=a0,psf_amp=float(pm[0]),events=[float(e) for e,r in use],sx=float(sx),sy=float(sy)),open(B+'/results/e248d_tpf'+SUF+'.json','w'))
