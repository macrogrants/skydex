"""Photometry on the new GO 18004 F336W stack (out/nativeTAG.npz).   usage: phot.py TAG [quick]
the ten galaxies, blank stacks, common shifts, planted sources (if out/native_plant.npz exists), charge-transfer test on galaxies chosen by F435W, known sources, z=5-7 galaxies.  Writes out/phot_TAG.json and prints everything."""
import functools; print=functools.partial(print,flush=True); import numpy as np,warnings,logging,json,sys,os; warnings.filterwarnings('ignore'); logging.disable(logging.CRITICAL)
from astropy.wcs import WCS; from astropy.table import Table; from astropy.io import fits; from scipy import ndimage as nd; from scipy.signal import oaconvolve; from scipy.spatial import cKDTree; import pandas as pd
T='WORK'; P='PILOT'; tag=sys.argv[1]; rng=np.random.default_rng(88); N=4700; PX=.04; cd=np.cos(np.radians(27.7833)); ZP=-2.5*np.log10(1.29251105e-18)-21.1-5*np.log10(3354.57)+18.692
G=WCS(naxis=2); G.wcs.ctype=['RA---TAN','DEC--TAN']; G.wcs.crval=[53.1606,-27.7833]; G.wcs.crpix=[N/2+.5,N/2+.5]; G.wcs.cdelt=[-PX/3600,PX/3600]
EE={.15:.75,.2:.80,.3:.86,.5:.92}; TEN=['G%d'%i for i in range(1,11)]; GOLD=['G1','G2','G3','G4','G10']; SEV=['G1','G3','G4','G5','G6','G7','G8']
def tophat(r,S=9): h=int(r)+2; q=(np.arange((2*h+1)*S)+.5)/S-.5-h; return ((q[None,:]**2+q[:,None]**2)<r*r).reshape(2*h+1,S,2*h+1,S).mean((1,3))
def strips(I,k):   # the same as oaconvolve(...,'same'), in strips to save memory
    h=k.shape[0]//2; O=np.empty(I.shape,'f4')
    for r in range(0,I.shape[0],600): a,b=max(r-h,0),min(r+600+h,I.shape[0]); O[r:r+600]=oaconvolve(I[a:b],k,'same')[r-a:r-a+600]
    return O
z=np.load(f'{T}/out/native{tag}.npz'); m=z['m']; w=z['w']; wm=np.nanpercentile(w[1500:3200,1500:3200],98); rel=(w/wm).astype('f4'); im=np.nan_to_num(m); im[rel<=.02]=0; cor=nd.binary_erosion(rel>.5,iterations=10); del z,m,w
C=Table.read(P+'/dl/uvudf/cat.fits'); J=np.load(P+'/out/jades.npz'); ra=np.array(C['RA'])+.063/3600/cd; de=np.array(C['DEC'])-.262/3600; X,Y=G.wcs_world2pix(np.r_[ra,J['ra'][J['f200']>1]],np.r_[de,J['dec'][J['f200']>1]],0); TR=cKDTree(np.c_[X,Y]*PX)
POS=json.load(open(P+'/out/pos_jades.json'))
w2=WCS(fits.getheader(P+'/dl/uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_f336w_v2.0_drz.fits'),naxis=2); w2.sip=None; CEN=json.load(open(P+'/out/centres_uvudf_px.json'))
for g in ('G6','G8'): a,d=w2.wcs_pix2world(*CEN[g],0); POS[g]=[float(a)+.063/3600/cd,float(d)-.262/3600]
ten={g:np.array(G.wcs_world2pix(*POS[g],0),float) for g in TEN}; wt={g:float(nd.uniform_filter(rel,15)[int(round(ten[g][1])),int(round(ten[g][0]))]) for g in TEN}; use=[g for g in TEN if wt[g]>=.5]
json.dump([list(map(float,ten[g])) for g in TEN],open(T+'/out/ten_xy.json','w')); print(f'### {tag}: exposure weight at each galaxy (1 = full):',' '.join(f'{g} {wt[g]:.2f}' for g in TEN),'| used:',' '.join(use)); out=dict(tag=tag,weight=wt,used=use)
# blank places: 0.8 arcsec from every catalogued source and from every 5-sigma source of the mosaic itself
A2=strips(im,tophat(.2/PX).astype('f4')); A2-=nd.zoom(nd.median_filter(A2[::25,::25],9),(N/A2[::25,::25].shape[0],)*2,order=1)[:N,:N]; s2=1.4826*np.median(abs(A2[cor]-np.median(A2[cor]))); pk=(A2>5*s2)&(A2==nd.maximum_filter(A2,9))&(rel>.2); py,px=np.where(pk); TP=cKDTree(np.c_[px,py]*PX); del A2,pk; print(len(py),'sources above 5 sigma in the mosaic itself')
for g in use: d,i=TP.query(ten[g]*PX); print(f'   nearest 5-sigma source to {g}: {d:.2f} arcsec',end=';')
print()
yy,xx=np.where(cor[::9,::9]); yy=yy*9+rng.uniform(0,8,len(yy)); xx=xx*9+rng.uniform(0,8,len(xx)); d1=TR.query(np.c_[xx,yy]*PX)[0]; d2=TP.query(np.c_[xx,yy]*PX)[0]; far=(d1>.8); q=far&(d2>.8); bx,by=xx[q],yy[q]; print(f'blank apertures {q.sum()} (before the mosaic\'s own sources were removed {far.sum()})')
bt=cKDTree(np.c_[bx,by])
def maps(r,I=im):
    A=strips(I,tophat(r/PX).astype('f4')); at=lambda x,y:nd.map_coordinates(A,[np.atleast_1d(y),np.atleast_1d(x)],order=1); bl=at(bx,by)
    def net(x,y,skip=0): x=np.atleast_1d(x);y=np.atleast_1d(y); return at(x,y)-np.concatenate([np.median(bl[bt.query(np.c_[x[q:q+8000],y[q:q+8000]],k=60+skip)[1][:,skip:]],1) for q in range(0,len(x),8000)])
    return net
def stats(f,B,med,sg,q):
    n=len(f); v=f.mean()-med; bs=rng.choice(B,(50000,n)).mean(1)-med; return dict(n=n,mean=v,sd=bs.std(),core=sg/n**.5,q=q,above=float(np.mean(bs>q)),below=float(np.mean(bs+q<v)))
for r in (.15,.2,.3,.5):
    net=maps(r); B=net(bx,by,1); med=np.median(B); sg=1.4826*np.median(abs(B-med)); q=10**(-.4*(28.52-ZP))*EE[r]; f={g:float(net(*ten[g])[0]) for g in TEN}; print(f'\nr={r}: one aperture {sg:.5f} e-/s core, {B.std():.5f} full = {ZP-2.5*np.log10(sg/EE[r]):.2f} mag (1 sigma, total); claim {q:.5f}'); print('   each (sigma):',' '.join(f'{g} {(f[g]-med)/sg:+.1f}' for g in TEN),f'| claim per galaxy {q/sg:.1f}')
    for lab,L in (('all covered',use),('covered without G9',[g for g in use if g!='G9']),('gold',[g for g in use if g in GOLD]),('of the AstroSat seven',[g for g in use if g in SEV])):
        s=stats(np.array([f[g] for g in L]),B,med,sg,q); out[f'{r}_{lab}']=s; print(f"   {lab} N={s['n']}: {s['mean']:+.5f} +- {s['sd']:.5f} (core {s['core']:.5f}) = {s['mean']/s['sd']:+.1f} ({s['mean']/s['core']:+.1f}) sigma | claim {q/s['sd']:.1f} ({q/s['core']:.1f}) sigma, excluded at {(q-s['mean'])/s['sd']:.1f} ({(q-s['mean'])/s['core']:.1f}) | blank above claim {s['above']:.3%}, blank+claim below ours {s['below']:.4%} | 3-sigma limit {ZP-2.5*np.log10(3*s['sd']/EE[r]):.2f} mag")
    if r in (.15,.3):
        for dr in (.1,.2): sh=[np.mean([net(ten[g][0]+dr/PX*np.cos(a),ten[g][1]+dr/PX*np.sin(a))[0] for g in use])-med for a in np.arange(8)*np.pi/4]; print(f'   common shift {dr} arcsec, 8 directions: {min(sh)/sg*len(use)**.5:+.1f} to {max(sh)/sg*len(use)**.5:+.1f} core sigma'); out[f'{r}_shift{dr}']=[float(min(sh)/sg*len(use)**.5),float(max(sh)/sg*len(use)**.5)]
    if r==.3: STORE=(net,B,med,sg)
# planted sources
pf=T+'/out/native_plant.npz'
if tag=='_main' and os.path.exists(pf):
    zp=np.load(pf); I2=np.where(rel>.02,np.nan_to_num(zp['m']),0).astype('f4'); del zp; XY=np.load(T+'/out/plant_xy.npy'); ok=nd.map_coordinates(rel,[XY[:,1],XY[:,0]],order=1)>.5; XY=XY[ok]; fl=10**(-.4*(28.52-ZP))
    for r in (.15,.2,.3): n1=maps(r,I2)(*XY.T); n0=maps(r)(*XY.T); d=(n1-n0)/fl; e=rng.choice(d,(2000,len(d))).mean(1).std(); print(f'planted {len(XY)} sources of 28.52 mag, r={r}: returned {d.mean():.3f} +- {e:.3f} of the total light (put in {EE[r]:.2f}) -> ratio {d.mean()/EE[r]:.3f}'); out[f'plant_{r}']=[float(d.mean()/EE[r]),float(e/EE[r])]
    del I2
# charge-transfer test: galaxies chosen by F435W only, same apertures in UVUDF F336W (2012) and here
h=fits.open(P+'/dl/uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_f336w_v2.0_drz.fits')[0]; U=np.nan_to_num(h.data.astype('f4')); zu=-2.5*np.log10(h.header['PHOTFLAM'])-21.1-5*np.log10(h.header['PHOTPLAM'])+18.692; ux,uy=w2.wcs_world2pix(np.array(C['RA']),np.array(C['DEC']),0); zero=nd.binary_opening(U==0,iterations=2); ugood=nd.binary_erosion(~zero,iterations=30)
del zero; AU=strips(U,tophat(5.).astype('f4')); del U; uat=lambda x,y:nd.map_coordinates(AU,[np.atleast_1d(y),np.atleast_1d(x)],order=1); ba,bd=G.wcs_pix2world(bx,by,0); bux,buy=w2.wcs_world2pix(ba-.063/3600/cd,bd+.262/3600,0); ub=uat(bux,buy); inn=lambda x,y,M:M[np.clip(np.round(y).astype(int),0,M.shape[0]-1),np.clip(np.round(x).astype(int),0,M.shape[1]-1)]
net,B,med,sg=STORE; cx,cy=X[:len(C)],Y[:len(C)]; m4=np.array(C['MAG_F435W']); dn,_=cKDTree(np.c_[cx,cy]*PX).query(np.c_[cx,cy]*PX,k=2); st=np.array(C['STAR']); ok=(dn[:,1]>1.0)&(cx>5)&(cy>5)&(cx<N-6)&(cy<N-6); ok&=inn(cx,cy,cor)&inn(ux,uy,ugood); conv=10**(-.4*(zu-ZP)); 
rowf=T+'/out/transfer.npz'; RW=np.load(rowf)['rows'] if os.path.exists(rowf) else None
res=[]
for lo,hi in ((25,26),(26,27),(27,28),(28,29.5)):
    k=np.where(ok&(m4>lo)&(m4<=hi))[0]; a=net(cx[k],cy[k])-med; d,i=bt.query(np.c_[cx[k],cy[k]],k=60); u=(uat(ux[k],uy[k])-np.median(ub[i],1))
    # sky zero of the UVUDF apertures at blank places
    u=u/conv; j=rng.integers(0,len(k),(4000,len(k))); R=a[j].sum(1)/u[j].sum(1); mg=ZP-2.5*np.log10(u.mean()/.86); print(f'F435W {lo}-{hi}: N={len(k)}, mean F336W in UVUDF {u.mean():.4f} e-/s ({mg:.2f} mag), new data / UVUDF = {a.sum()/u.sum():.3f} +- {R.std():.3f}'); res.append((lo,hi,len(k),float(mg),float(a.sum()/u.sum()),float(R.std())))
    if RW is not None:
        tr=nd.map_coordinates(RW,[cy[k]/20,cx[k]/20],order=1); t3=np.quantile(tr,[1/3,2/3]); 
        for lab,s in (('near the amplifier',tr<t3[0]),('middle',(tr>=t3[0])&(tr<t3[1])),('far',tr>=t3[1])): j=np.where(s)[0]; b=rng.choice(j,(4000,len(j))); R=a[b].sum(1)/u[b].sum(1); print(f'      {lab} (mean {tr[s].mean():.0f} rows): {a[j].sum()/u[j].sum():.3f} +- {R.std():.3f} (N={len(j)})')
out['cte']=res
if RW is not None: tr={g:float(nd.map_coordinates(RW,[[ten[g][1]/20],[ten[g][0]/20]],order=1)[0]) for g in TEN}; print('mean transfer rows of the galaxies:',{g:round(v) for g,v in tr.items()}); out['rows']=tr
json.dump(out,open(f'{T}/out/phot{tag}.json','w'),indent=0,default=float); np.savez(f'{T}/out/blank{tag}.npz',bx=bx,by=by); del AU
if len(sys.argv)<3:
    D=pd.concat([c[(c.grade==3)&c.ra.between(53.12,53.2)] for c in pd.read_csv('PILOT/dl/dja_v4.6.csv.gz',usecols=['objid','ra','dec','z_best','grade'],chunksize=5000)]); D=D[(D.grade==3)&D.ra.between(53.12,53.2)&D.dec.between(-27.82,-27.74)&D.z_best.between(5,7)].drop_duplicates('objid').reset_index(drop=True); x,y=G.wcs_world2pix(D.ra.values,D.dec.values,0); o=(x>10)&(y>10)&(x<N-10)&(y<N-10)&inn(x,y,cor); D=D[o]; x,y=x[o],y[o]; keep=np.ones(len(x),bool)
    for i in range(len(x)): keep[i]=not any((np.hypot(x[i]-x[:i],y[i]-y[:i])*PX<.3)&keep[:i])   # one entry per galaxy
    D=D[keep]; x,y=x[keep],y[keep]; tj=cKDTree(np.c_[J['ra']*cd,J['dec']]*3600); dj,ij=tj.query(np.c_[D.ra*cd,D.dec]*3600); f2=np.where(dj<.3,J['f200'][ij],np.nan); print(f'\nz=5-7 JWST galaxies (one per 0.3 arcsec): {len(x)}, median redshift {D.z_best.median():.2f}, F200W known for {np.isfinite(f2).sum()}')
    for r in (.2,.3):
        net=maps(r); B=net(bx,by,1); med=np.median(B); sg=1.4826*np.median(abs(B-med)); v=net(x,y)-med; kk=abs(v/sg)<3; ob=B-med; ob=ob[abs(ob/sg)<3]
        for lab,s in (('all',np.ones(len(x),bool)),('z<%.2f'%D.z_best.median(),D.z_best.values<D.z_best.median()),('z above',D.z_best.values>=D.z_best.median()),('bright half',f2>=np.nanmedian(f2)),('faint half',f2<np.nanmedian(f2))):
            s=s&kk; bs=rng.choice(ob,(5000,s.sum())).mean(1); print(f'   r={r} {lab}: N={s.sum()} (dropped above 3 sigma: {(~kk).sum() if lab=="all" else "-"}), mean {v[s].mean():+.5f} +- {bs.std():.5f} = {(v[s].mean()-bs.mean())/bs.std():+.1f} sigma, 3-sigma limit {ZP-2.5*np.log10(3*bs.std()/EE[r]):.2f} mag'); out[f'z57_{r}_{lab}']=[int(s.sum()),float((v[s].mean()-bs.mean())/bs.std()),float(ZP-2.5*np.log10(3*bs.std()/EE[r]))]
    for nm,(a,d) in {'F336W-189':(53.1679012,-27.7979524),'1181371':(53.1358,-27.7955)}.items(): x1,y1=G.wcs_world2pix(a,d,0); g=np.array([[STORE[0](x1+i,y1+j)[0] for i in range(-6,7,2)] for j in range(-6,7,2)])-STORE[2]; print(f'known source {nm}: at the printed place {(STORE[0](x1,y1)[0]-STORE[2])/STORE[3]:+.1f} sigma, best within 0.25 arcsec {g.max()/STORE[3]:+.1f}')
json.dump(out,open(f'{T}/out/phot{tag}.json','w'),indent=0,default=float); np.savez(f'{T}/out/blank{tag}.npz',bx=bx,by=by)
