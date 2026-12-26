"""Second method: no resampling at all.  For each galaxy and exposure, the plain sum of the clean detector pixels within r=0.3 (0.15) arcsec, then the mean over exposures; the same at 4,000 blank places.
usage: direct.py i/n (one part of the exposures) | direct.py sum"""
import sys; WHAT=sys.argv[1]; sys.argv=['x','none',WHAT if '/' in WHAT else '0/1']; exec(open('code/stack.py').read().replace('cache=True','cache=False').split("if MODE=='align':")[0]); MINE=[(i,e) for i,e in enumerate(EX) if PART and i%PART[1]==PART[0]]; from scipy.spatial import cKDTree
import json; pl=False; ph={}; b=np.load(T+'/out/blank_main.npz'); rng=np.random.default_rng(3); j=rng.choice(len(b['bx']),4000,replace=False); TEN=['G%d'%i for i in range(1,11)]; ten=np.array(json.load(open(T+'/out/ten_xy.json'))); POS=np.vstack([ten,np.c_[b['bx'][j],b['by'][j]]]); os.makedirs(W+'/direct',exist_ok=True)
if WHAT!='sum':
    for i,e in MINE:
        if e[:6] in BADV: continue
        O=json.load(open(W+'/align.json')); d,bad,XY_,sg,t=prep(e,O[e]); x,y=XY_[0],XY_[1]; m=np.unpackbits(np.load(f'{W}/mask_{e}.npy'))[:d.size].reshape(d.shape).astype(bool); out=np.full((len(POS),2,2),np.nan)
        for k in (0,1):
            s=slice(2051*k,2051*(k+1)); X,Y,D,M=x[s],y[s],d[s],m[s]; rr,ss=np.arange(0,2051,40),np.arange(0,4096,40); tr=cKDTree(np.c_[X[np.ix_(rr,ss)].ravel(),Y[np.ix_(rr,ss)].ravel()]); dist,ii=tr.query(POS)
            for q in np.where(dist<60)[0]:
                r0,s0=rr[ii[q]//len(ss)],ss[ii[q]%len(ss)]; a0,a1,b0,b1=max(r0-55,0),min(r0+56,2051),max(s0-55,0),min(s0+56,4096); R=np.hypot(X[a0:a1,b0:b1]-POS[q,0],Y[a0:a1,b0:b1]-POS[q,1])*PX
                if R.min()>.05: continue
                for l,rad in enumerate((.3,.15)):
                    f=np.clip((rad-R)/.0396+.5,0,1); ok=~M[a0:a1,b0:b1]; c=(f*ok).sum(); full=np.pi*(rad/.0396)**2
                    if c>.7*full: out[q,l]=(f*ok*D[a0:a1,b0:b1]).sum()/c*full,c/full
        np.save(f'{W}/direct/{e}.npy',out); print(e,'places measured',np.isfinite(out[:,0,0]).sum(),flush=True)
else:
    E=[e for e in EX if e[:6] not in BADV]; a=np.array([np.load(f'{W}/direct/{e}.npy') for e in E]); FL=10**(-.4*(28.52-ZP))
    for l,(rad,ee) in enumerate(((.3,.86),(.15,.75))):
        v=a[:,:,l,0]; med=np.nanmedian(v,0); sd=1.4826*np.nanmedian(abs(v-med),0); v=np.where(abs(v-med)<4*sd,v,np.nan); n=np.isfinite(v).sum(0); f=np.nanmean(v,0); g,bk=f[:10],f[10:]; nb=n[10:]; kb=nb>=26; tb=cKDTree(POS[10:][kb]); loc=lambda p,sk:np.median(bk[kb][tb.query(p,k=40+sk)[1][:,sk:]],1); gb=g-loc(POS[:10],0); B=bk[kb]-loc(POS[10:][kb],1); B-=np.median(B); s=1.4826*np.median(abs(B)); use=[i for i in range(10) if n[i]>=26]; bs=rng.choice(B,(50000,len(use))).mean(1); q=FL*ee; mm=gb[use].mean()
        print(f'r={rad}: each (sigma, exposures)',' '.join(f'{TEN[i]} {gb[i]/s:+.1f}({n[i]})' for i in range(10)),f'\n   stack of {len(use)}: {mm:+.5f} +- {bs.std():.5f} (core {s/len(use)**.5:.5f}) = {mm/bs.std():+.1f} ({mm/s*len(use)**.5:+.1f}) sigma; claim {q:.5f} excluded at {(q-mm)/bs.std():.1f} ({(q-mm)/s*len(use)**.5:.1f}); blank above claim {np.mean(bs>q):.3%}')
