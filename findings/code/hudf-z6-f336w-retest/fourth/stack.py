"""My own check, part D: combine the samples of extract.py. Cosmic rays: each sample against the median of all exposures at the same place; then plain mean, exact circles, sky from a ring."""
import numpy as np, json, glob, sys
Z=np.load('places.npz'); K=Z['kind']; info=[json.load(open(f)) for f in sorted(glob.glob('ex/*.json'))]
# rule fixed before any flux was looked at: guiding flag normal, own shift within 0.15 arcsec of the median shift, objects agree to 0.1 arcsec
med=np.median([i['shift'] for i in info],0)
for i in info: i['ok']=i['flag']=='NORMAL' and i['scatter']<.1 and np.hypot(*(np.array(i['shift'])-med))<.15
print(len(info),'exposures; left out:',[(i['e'],i['n'],round(i['scatter'],3),round(i['snr'],1),i['flag'],np.round(i['shift'],2).tolist()) for i in info if not i['ok']]); print('kept',sum(i['ok'] for i in info),'median scatter of one object %.3f arcsec, objects %d'%(np.median([i['scatter'] for i in info if i['ok']]),np.median([i['n'] for i in info if i['ok']])),'shift RA,Dec',np.median([i['shift'] for i in info if i['ok']],0).round(3))
F=[np.load(f"ex/{i['e']}.npy",mmap_mode='r') for i in info if i['ok']]; T=np.array([i['T'] for i in info if i['ok']]); n=len(K); H=30; yy,xx=np.mgrid[-H:H+1,-H:H+1]*.04; R=np.hypot(xx,yy)
zp=-2.5*np.log10(1.292511e-18)-21.1-5*np.log10(3354.6558)+18.692; tot=10**(-.4*(28.52-zp))
def weight(r,ss=7):
    o=(np.arange(ss)-(ss-1)/2)/ss*.04; return np.mean([np.hypot(xx+a,yy+b)<r for a in o for b in o],0)
W={r:weight(r) for r in (.15,.2,.3)}; ring=(R>.75)&(R<1.15); from scipy.ndimage import binary_dilation,uniform_filter
P=np.full((n,3),np.nan); NE=np.zeros(n); IM={}; AREA=(.04/.03962)**2
for j in range(n):
    c=np.array([f[j] for f in F]); ok=np.isfinite(c).mean((1,2))>.7; NE[j]=ok.sum()
    if ok.sum()<5: continue
    c=c[ok]; t=T[ok]; s=np.nanmedian(c[:,ring],1); c=c-s[:,None,None]; m=np.nanmedian(c,0); mm=np.maximum(uniform_filter(np.nan_to_num(m),3),0); sg=np.sqrt(np.maximum(s,1)[:,None,None]+3.1**2+mm); q=(c-m)/sg
    hit=q>4; nb=np.array([binary_dilation(h,np.ones((5,5))) for h in hit]); bad=hit|(nb&(q>1.5))|(q<-5)|~np.isfinite(c); c=np.where(bad,np.nan,c); im=np.nanmean(c/t[:,None,None],0)
    v=im[ring]; a=np.nanmedian(v); b=1.4826*np.nanmedian(abs(v-a)); v=v[abs(v-a)<3*b]; im=im-v.mean(); P[j]=[np.nansum(W[r]*im)*AREA for r in W]
    IM[j]=im.astype('f4')
np.savez('stack_mine.npz',P=P/tot,NE=NE,ij=np.array(sorted(IM)),IM=np.array([IM[k] for k in sorted(IM)])); print('zero point %.3f, 28.52 mag = %.5f e/s'%(zp,tot)); G=['G%d'%i for i in range(1,11)]; full=np.median(NE[K==1])
print('exposures at the galaxies:',dict(zip(G,NE[K==0].astype(int))),'blank median',full); sel=np.where((K==0)&(NE>=.5*len(F)))[0]; mus=np.where((K==5))[0][sel]
for z,r in enumerate(W):
    p=P[:,z]/tot; B=p[(K==1)&(NE>=.5*len(F))]; B=B[np.isfinite(B)]; m=np.median(B); s=1.4826*np.median(abs(B-m)); D=B[abs(B-m)<5*s]; pl=p[(K==2)&(NE>=.5*len(F))]; pl=pl[abs(pl-np.nanmedian(pl))<5*s]; ret=pl.mean()-D.mean(); g=(p[sel]-D.mean())/ret; gm=(p[mus]-D.mean())/ret; e=D.std()/len(sel)**.5/ret; ea=B.std()/len(sel)**.5/ret
    rng=np.random.default_rng(1); st=rng.choice(D,(200000,len(sel))).mean(1); st=(st-D.mean())/ret
    print(f'2026 F336W r={r}: planted return {ret:.3f} of their total light ({len(pl)}); N={len(sel)} mean {g.mean():+.3f} +- {e:.3f} (no 5-sigma cut {ea:.3f}; dropped {len(B)-len(D)} of {len(B)}) | published excluded at {(1-g.mean())/e:.1f}, with its error {(1-g.mean())/np.hypot(e,.13816):.1f}, no cut {(1-g.mean())/ea:.1f} | MUSE places {gm.mean():+.3f} | blank stacks above published {(st>1).mean():.4%} | '+' '.join(f'{G[i]} {v:+.2f}' for i,v in zip(sel,g)))
    if r==.3: k3=p[np.where(K==3)[0][0]]; print('   HUDF-1181371 at r=0.3: %.1f sigma'%((k3-D.mean())/D.std()))
# brightest r=0.15 circle within 0.3 arcsec of each place
from scipy.ndimage import convolve; k9=weight(.15)[H-5:H+6,H-5:H+6]; near=R<=.3
def best(j): return np.nanmax(np.where(near,convolve(np.nan_to_num(IM[j]),k9)*AREA/tot,np.nan))
p=P[:,0]/tot; bl=[j for j in np.where((K==1)&(NE>=.5*len(F)))[0] if j in IM][:800]; b=np.array([best(j) for j in bl]); m=np.median(b); b=b[abs(b-m)<5*1.4826*np.median(abs(b-m))]; g=np.array([best(j) for j in sel]); q=np.array([best(j) for j in np.where((K==2)&(NE>=.5*len(F)))[0] if j in IM]); q=q[q<np.median(q)*3]
rng=np.random.default_rng(2); print(f'brightest r=0.15 circle within 0.3 arcsec, share of the total published light: galaxies {g.mean():.2f}; stacks of blank places {b.mean():.2f} +- {b.std()/len(sel)**.5:.2f}; planted {q.mean():.2f} +- {q.std()/len(sel)**.5:.2f}')
