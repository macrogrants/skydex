# final.py: all numbers of the new data: galaxies, random stacks, planted stacks, exclusions, weights
import sys; sys.path.insert(0,'WORK/blind/scripts')
from phot import *
names,gx,gy=gal(); C=cat(); px=.03; X0,Y0,NX,NY=G['x0'],G['y0'],G['nx'],G['ny']; rng=np.random.default_rng(99); q=np.load(B+'out/new.npz'); Z=float(q['Z']); cov=q['cov']; n=int(cov.sum())
w=np.load(B+'work/final_wht.npy',mmap_mode='r'); wm=np.median(w[::7,::7][w[::7,::7]>.5*np.percentile(w[::7,::7],99)]); ok=np.array(w>.02*wm); mask=np.load(B+'work/newmask.npy'); P=np.load(B+'work/plant.npz'); x,y=P['x']-X0,P['y']-Y0
im=np.load(B+'work/final.npy'); p0,_=measure(im,ok,mask,x,y,px); g0,_=measure(im,ok,mask,gx-X0,gy-Y0,px)
i2=np.load(B+'work/finalinj.npy'); w2=np.load(B+'work/finalinj_wht.npy',mmap_mode='r'); ok2=np.array(w2>.02*wm); p1,_=measure(i2,ok2,mask,x,y,px); g1,_=measure(i2,ok2,mask,gx-X0,gy-Y0,px)
F0=14.19; out={}
for r,k in ((.3,'e30'),(.15,'e15')):
    e=njy(q[k],Z); a=njy(p0[r][0],Z); b=njy(p1[r][0],Z); g=np.isfinite(a)&np.isfinite(b); add=(b-a)[g]; GA=njy(g0[r][0],Z); M=GA[cov].mean(); st=e[rng.integers(0,len(e),(20000,n))].mean(1); sp=b[g][rng.integers(0,g.sum(),(20000,n))].mean(1); exp=add.mean()
    print(f'r={r}: galaxies',dict(zip(names,[round(float(v),1) for v in GA])),f'\n   mean of {n}: {M:.2f}; random stacks {st.mean():.2f} +- {st.std():.2f} (single place sd {e.std():.2f}); planted: added light {exp:.2f} +- {add.std()/np.sqrt(len(add)):.2f} nJy of {F0} (share {exp/F0:.3f}), stacks of {n} planted {sp.mean():.2f} +- {sp.std():.2f}\n   distance from 28.52: {(M-exp)/st.std():.1f} sigma (random-stack error); against its own +-0.15 mag too: {(M-exp)/np.hypot(st.std(),exp*.138):.1f}; share of planted stacks as low as the galaxies {(sp<=M).mean():.5f}; share of random stacks as high {(st>=M).mean():.3f}; 2-sigma upper limit in the circle {M+2*st.std():.2f} nJy -> total {-2.5*np.log10((max(M,0)+2*st.std())/exp*F0)+31.4:.2f} mag')
    loo=[(GA[cov].sum()-v)/(n-1) for v in GA[cov]]; print('   leave one out: mean from',round(min(loo),2),'to',round(max(loo),2),'; galaxies in the injected stack (control, nothing planted there):',round(float(njy(g1[r][0],Z)[cov].mean()),2))
    from scipy.spatial import cKDTree
    d,i=cKDTree(np.c_[C['X']-1,C['Y']-1]).query(np.c_[gx,gy],k=2); own=d[:,0]*.03<.15; nb=np.where(own,d[:,1],d[:,0])*.03; iso=cov&(nb>.6); print('   without galaxies with another catalogued object inside 0.6 arcsec:',[a for a,b_ in zip(names,iso) if b_],round(float(GA[iso].mean()),2),'+-',round(float(e[rng.integers(0,len(e),(20000,iso.sum()))].mean(1).std()),2))
    out[str(r)]=dict(mean=float(M),err=float(st.std()),planted=float(exp),planted_stack=[float(sp.mean()),float(sp.std())],gal=dict(zip(names,GA.tolist())),cov=cov.tolist())
print('relative depth',dict(zip(names,np.round(q['dep'],2)))); json.dump(out,open(B+'out/new.json','w'),indent=1)
