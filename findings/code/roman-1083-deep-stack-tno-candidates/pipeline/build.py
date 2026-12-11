#!/usr/bin/env python
"""Stage 2 (per detector): inject fakes, mask Orbit Lab movers, per-filter median template, difference,
per-pixel temporal-scatter inflation + 6 sigma clip, matched-filter correlate -> memmaps A.dat (K*d/V) and B.dat (K^2*1/V).
usage: build.py wfi05 [nfake_per_mag]"""
import sys, time
from common import *
from scipy.ndimage import correlate
det=sys.argv[1]; NF=int(sys.argv[2]) if len(sys.argv)>2 else 40
W=wdir(det); F,tm=frames(det); n=len(F); t=F.t_h.values
J,curv,(ra0,de0),wmid=jac_and_curv(det,F,tm)
json.dump(dict(J=J.tolist(),ra0=ra0,de0=de0,tm=tm,n=n),open(W+'/geom.json','w'))
np.save(W+'/curv.npy',curv)
rng=np.random.default_rng(12345)
# ---- fakes (truth at t_ref=tm, binned px) ----
mags=[25.5,26.0,26.5,27.0,27.5,28.0,28.5]
sim=np.load(f'{ROOT}/sim_i60.npy')
fk=[]
for m in mags:
    for k in range(NF):
        for _ in range(100):
            x,y=rng.uniform(140,NB-140,2)
            if all((x-f['x'])**2+(y-f['y'])**2>30**2 for f in fk): break
        v=sim[rng.integers(len(sim))]
        fk.append(dict(fid=len(fk),mag=m,x=x,y=y,vx=float(v[0]),vy=float(v[1]),dist=float(v[2])))
FK=pd.DataFrame(fk); FK.to_csv(W+'/fakes.csv',index=False)
# ---- known movers (Orbit Lab detections on this chip), predicted per epoch in native px ----
D=pd.read_csv('/workspace/roman-s3/products/object_detections_all.csv')
D=D[D.det==det]
ep_mjd=F.mjd_utc_mid.values
mask_tracks=[]
for oid,g in D.groupby('obj_id'):
    if oid in TEST_OBJS.get(det,[]): continue
    g=g[np.isfinite(g.x_psf)&np.isfinite(g.y_psf)]
    if len(g)<2: continue
    tt=(g.mjd_utc_mid.values-tm)*24; deg=2 if (np.ptp(tt)>3 and len(g)>=8) else 1
    px=np.polyfit(tt,g.x_psf.values,deg); py=np.polyfit(tt,g.y_psf.values,deg)
    mag=np.nanmedian(g.kron_abmag.values); rad=5 if mag>24 else (9 if mag>21.5 else 16)
    mask_tracks.append((np.polyval(px,t),np.polyval(py,t),rad))
print('mask tracks',len(mask_tracks),flush=True)
def mmap(name,mode='w+'): return np.lib.format.open_memmap(W+'/'+name,mode=mode,dtype=np.float32,shape=(n,NB,NB))
Fm=mmap('F.npy'); Vm=mmap('V.npy')
yy,xx=np.mgrid[0:9,0:9]
for i in range(n):
    z=np.load(W+f'/bin/e{i:03d}.npz'); f=z['F'].copy(); v=z['V']
    # inject fakes (flat F_nu, uJy), 3 sub-positions across the exposure
    for r in FK.itertuples():
        fl=10**((23.9-r.mag)/2.5)
        for dtx in (-294/3600/3,0,294/3600/3):
            off=J@(np.array([r.vx,r.vy])*(t[i]+dtx)+curv[i])
            xb=r.x+off[0]; yb=r.y+off[1]
            ix=int(np.floor(xb+0.5)); iy=int(np.floor(yb+0.5))
            if ix<5 or iy<5 or ix>NB-6 or iy>NB-6: continue
            st=fake_stamp(2*(xb-ix),2*(yb-iy))*fl/3
            f[iy-4:iy+5,ix-4:ix+5]+=st
    # Poisson noise of the fake is negligible (faint, sky-dominated)
    for (tx,ty,rad) in mask_tracks:
        xb=(tx[i]-0.5)/2; yb=(ty[i]-0.5)/2
        x0,x1=int(max(0,xb-rad)),int(min(NB,xb+rad+1)); y0,y1=int(max(0,yb-rad)),int(min(NB,yb+rad+1))
        if x1>x0 and y1>y0:
            sy,sx=np.mgrid[y0:y1,x0:x1]; f[y0:y1,x0:x1][(sx-xb)**2+(sy-yb)**2<=rad*rad]=np.nan
    Fm[i]=f; Vm[i]=v
print('loaded',time.ctime(),flush=True)
Fm.flush(); Vm.flush()
Am=mmap('A.npy'); Bm=mmap('B.npy')
filt=F['filter'].values
step=128
for y0 in range(0,NB,step):
    y1=min(NB,y0+step)
    for fl in np.unique(filt):
        idx=np.where(filt==fl)[0]
        f=np.array(Fm[idx,y0:y1]); v=np.array(Vm[idx,y0:y1])
        T=np.nanmedian(f,axis=0)
        d=f-T
        # median template noise added: var of median ~ (pi/2) var/N
        v=v*(1+np.pi/2/len(idx))
        zz=d/np.sqrt(v)
        s=1.4826*np.nanmedian(np.abs(zz-np.nanmedian(zz,axis=0)),axis=0)
        s=np.where(np.isfinite(s),np.maximum(s,1.0),np.inf)
        ve=v*s*s
        bad=~np.isfinite(d)|~np.isfinite(ve)|(np.abs(d)/np.sqrt(ve)>6)
        a=np.where(bad,0,d/ve); b=np.where(bad,0,1/ve)
        Am[idx,y0:y1]=a; Bm[idx,y0:y1]=b
print('diff done',time.ctime(),flush=True)
K=kernel(); K2=K**2
for i in range(n):
    Am[i]=correlate(np.array(Am[i]),K,mode='constant'); Bm[i]=correlate(np.array(Bm[i]),K2,mode='constant')
Am.flush(); Bm.flush()
del Fm, Vm
if os.environ.get('DELFV')=='1': os.remove(W+'/F.npy'); os.remove(W+'/V.npy')
open(W+'/BUILDDONE','w').write(time.ctime())
print('BUILDDONE',time.ctime())
