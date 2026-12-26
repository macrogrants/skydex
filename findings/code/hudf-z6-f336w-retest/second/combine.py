"""Combine my per-exposure native-pixel sums.  Exposures are kept or dropped by my own alignment scatter only (decided before looking at the galaxies: quadrant residual < 60 mas, peak > 4.5)."""
import numpy as np, json, os, warnings; warnings.filterwarnings('ignore')
from scipy.spatial import cKDTree; from astropy.io import fits; from astropy.wcs import WCS
S='WORK/second'; Z=np.load(S+'/targets.npz'); NM=json.load(open(S+'/names.json')); xy=Z['xy']; rng=np.random.default_rng(9); cd=np.cos(np.radians(-27.7833)); off=Z['off']
F=sorted(f for f in os.listdir(S+'/ex') if f.endswith('.npz')); V=[];Cc=[];RW=[];good=[]
for f in F:
    z=np.load(S+'/ex/'+f); i=json.loads(str(z['info'])); ok=i['resid_mas']<60 and i['all'][2]>4.5
    if not ok: print('dropped',f[:9],round(i['resid_mas']),'mas, peak',round(i['all'][2],1)); continue
    good.append(f[:9]); V.append(z['res'][:,:,0]); Cc.append(z['res'][:,:,1]); RW.append(z['rows'])
V=np.array(V); RW=np.nanmean(np.array(RW),0); print(len(good),'exposures kept; shifts mas: see ex*.log')
med=np.nanmedian(V,0); sd=1.4826*np.nanmedian(abs(V-med),0); K=abs(V-med)<4*sd; M=np.nanmean(np.where(K,V,np.nan),0); n=K.sum(0)
half=[np.nanmean(np.where(K,V,np.nan)[k::2],0) for k in (0,1)]
ZP=-2.5*np.log10(1.29251105e-18)-21.1-5*np.log10(3354.57)+18.692; FL=10**(-.4*(28.52-ZP)); RAD=[.15,.2,.3,.5]; EE=[.775,.82,.86,.92]; use=[1,2,3,5,6,7,8,9]; GOLD=[1,2,3,9]
bl=slice(*NM['blank']); G=slice(*NM['grid']); pl=slice(*NM['plant']); fa=slice(*NM['faint'])
def net(M,l,nmin=26):
    v=M[bl,l]; ok=np.isfinite(v)&(n[bl,l]>=nmin); B=xy[bl][ok]; v=v[ok]; T=cKDTree(B); sky=lambda p,s=0:np.median(v[T.query(p,k=40+s)[1][:,s:]],1); d=v-sky(B,1); m0=np.median(d); return d-m0,lambda k:M[k,l]-sky(xy[k])-m0,ok
d20,_,ok20=net(M,1); s20=1.4826*np.median(abs(d20)); bright=np.zeros(NM['blank'][1]-NM['blank'][0],bool); bright[np.where(ok20)[0][abs(d20)>5*s20]]=True
for l,(r,ee) in enumerate(zip(RAD,EE)):
    d,f,ok=net(M,l); s=1.4826*np.median(abs(d)); D=d[~bright[ok]]; g=f(np.arange(*NM['grid'])).reshape(10,25); q=FL*ee; c=g[:,12]; nn=n[G,l].reshape(10,25)[:,12]
    print(f'\nr={r}: each / claim',' '.join(f'G{k+1} {c[k]/q:+.2f}({nn[k]})' for k in range(10)),f'| blank places {len(D)}, one place {s/q:.2f} core {D.std()/q:.2f} full')
    for lab,u in (('eight',use),('gold four',GOLD)):
        bs=rng.choice(D,(50000,len(u))).mean(1); x=c[u].mean(); print(f'   {lab}: {x:+.5f} +- {bs.std():.5f} = {x/q:+.2f} +- {bs.std()/q:.2f} of the claim ({x/bs.std():+.1f} sigma); claim {q/bs.std():.1f} sigma, excluded at {(q-x)/bs.std():.1f}; blank above claim {np.mean(bs>q):.3%}; with the claim\'s own 0.15 mag error {(q-x)/np.hypot(bs.std(),.138*q):.1f}; claim x 0.965 (dust) x 0.864 (transfer): {(q*.834-x)/bs.std():.1f}, both errors {(q*.834-x)/np.hypot(bs.std(),.138*.834*q):.1f}')
        dl=rng.choice(d,(50000,len(u))).mean(1); print(f'      no place dropped: +- {dl.std()/q:.2f}, blank above claim {np.mean(dl>q):.2%}')
    for k,h in enumerate(half): dh,fh,okh=net(h,l,0); print(f'   half {k}: {fh(np.arange(*NM["grid"])).reshape(10,25)[use,12].mean()/q:+.2f} +- {1.4826*np.median(abs(dh))/8**.5/q:.2f} (core)',end='; ')
    m=g[use].mean(0)/q; print(f'\n   common offsets, 5x5 grid to 0.2 arcsec: {m.min():+.2f} to {m.max():+.2f} of the claim')
    P=f(np.arange(*NM['plant'])); P=P[np.isfinite(P)&(n[pl,l]>=26)]; t=abs(P-np.median(P))<5*1.4826*np.median(abs(P-np.median(P))); print(f'   planted 28.52 mag sources ({t.sum()}): returned {P[t].mean()/q:.3f} +- {P[t].std()/t.sum()**.5/q:.3f} of what was put in')
# all ten: new data for eight, old mosaic for G1 and G5
o=np.load(S+'/old_f336w.npz'); 
for l,nm in ((1,'20'),(2,'30')):
    d,f,ok=net(M,l); q=FL*EE[l]; c=f(np.arange(*NM['grid'])).reshape(10,25)[:,12]/q; D=d[~bright[ok]]/q; oc,osd=o['c'+nm],o['s'+nm][0]; x=(c[use].sum()+oc[0]+oc[4])/10; e=np.sqrt(8*D.std()**2+2*osd**2)/10; print(f'\nALL TEN r=0.{nm[0]}: eight new + G1, G5 from the 2012 mosaic = {x:+.2f} +- {e:.2f} of the claim, excluded at {(1-x)/e:.1f}, with the claim\'s own error {(1-x)/np.hypot(e,.138):.1f}')
# MUSE places: nearest grid step for each galaxy
mu=[l.split('\t') for l in open(S+'/dl/muse_ten.tsv')]; mu={int(l[2]):(float(l[3]),float(l[4])) for l in mu}; ids=[3089,837,3281,3739,7974,8138,8462,8163,6326,3930]; mp=np.array([[(mu[i][0]-53.1606)*cd*3600+off[0],(mu[i][1]+27.7833)*3600+off[1]] for i in ids])
gr=xy[G].reshape(10,25,2); j=[int(np.hypot(*(gr[k]-mp[k]).T).argmin()) for k in range(10)]; print('grid step to the MUSE place, left over (arcsec):',[(tuple((gr[k,j[k]]-gr[k,12]).round(1)),round(float(np.hypot(*(gr[k,j[k]]-mp[k]))),2)) for k in use])
for l in (0,1,2): d,f,ok=net(M,l); g=f(np.arange(*NM['grid'])).reshape(10,25); q=FL*EE[l]; print(f'   MUSE places r={RAD[l]}: {np.mean([g[k,j[k]] for k in use])/q:+.2f} +- {d[~bright[ok]].std()/8**.5/q:.2f} of the claim')
# charge transfer: galaxies chosen by F435W, same aperture in the 2012 mosaic
U='PILOT/dl/uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_f336w_v2.0_drz.fits'; h=fits.open(U,memmap=True)[0]; w=WCS(h.header,naxis=2); w.sip=None; I=np.nan_to_num(np.array(h.data,'f4')); zu=24.669; p=np.array(w.all_world2pix(Z['ra']-off[0]/3600/cd,Z['dec']-off[1]/3600,0)).T
def ap(p,r=.3):
    o=np.full(len(p),np.nan); sub=(np.arange(5)-2)/5
    for i,(x,y) in enumerate(p):
        X,Y=int(round(x)),int(round(y))
        if X<20 or Y<20 or X>I.shape[1]-20 or Y>I.shape[0]-20: continue
        yy,xx=np.mgrid[-7:8,-7:8]; f=sum((np.hypot(xx+X+a-x,yy+Y+b-y)<r/.06) for a in sub for b in sub)/25; c=I[Y-7:Y+8,X-7:X+8]; o[i]=(f*c).sum() if (c!=0).all() else np.nan
    return o
ub=ap(p[bl][:3000]); uu=ap(p[fa]); d,f,ok=net(M,2); nw=f(np.arange(*NM['faint'])); ub0=np.nanmedian(ub); uu=(uu-ub0)*10**(-.4*(zu-ZP)); m4=Z['m435']; r_=RW[fa]; okf=np.isfinite(nw)&np.isfinite(uu)&(n[fa,2]>=26)
print('\ncharge transfer: new native-pixel sum / 2012 mosaic sum, r=0.3, galaxies chosen by F435W')
for a,b in ((25,26),(26,27),(27,28),(28,29.5)):
    k=okf&(m4>=a)&(m4<b); 
    for lab,kk in (('all rows',k),('far from the amplifier (>1300 rows)',k&(r_>1300))):
        A,B=nw[kk],uu[kk]; t=abs(A-B)<5*1.4826*np.median(abs(A-B-np.median(A-B))); A,B=A[t],B[t]; i=rng.integers(0,len(A),(3000,len(A))); R=A[i].sum(1)/B[i].sum(1); print(f'   F435W {a}-{b} {lab}: N={len(A)}, mean F336W {ZP-2.5*np.log10(max(B.mean(),1e-9)/.86):.2f} mag, ratio {A.sum()/B.sum():.3f} +- {R.std():.3f}')
print('mean transfer rows of the ten:',{f'G{k+1}':int(RW[G].reshape(10,25)[k,12]) if np.isfinite(RW[G].reshape(10,25)[k,12]) else None for k in range(10)}); print('COMBINE-DONE')
