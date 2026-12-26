# (1) free-position fit of the faint source in the 2018-2020 A images; (2) planted fakes; (3) flux at empty positions = real noise of the forced flux
import sys; from decam_phot import *; from astropy.time import Time
s,b,tag=sys.argv[1:4]; ra0,de0,sid=P[s]; g=pd.read_parquet(f'data/gs_{s}.parquet').reset_index(drop=True); g['r']=np.hypot((g.ra-ra0)*np.cos(np.radians(de0)),g.dec-de0)*3600
f=[f for f in glob.glob(f'data/decam_{s}/*{tag}*_{b}_*.fits.fz') if '_ooi_' in f][0]; h=fits.open(f); d=h[1].data.astype(float); HD=h[1].header; w=WCS(HD); yr=Time(h[0].header['MJD-OBS'],format='mjd').jyear; sat=HD.get('SATURATE') or 45000.
rng=np.random.default_rng(3); gg=g[g.r<270].reset_index(drop=True); t0=gg[gg.source_id==sid].index[0]
# add 300 empty positions as extra zero-flux "sources"
cd=np.cos(np.radians(de0)); E=[]; TT=cKDTree(np.c_[(gg.ra-ra0)*cd*3600,(gg.dec-de0)*3600])
while len(E)<250:
    p=rng.uniform(-110,110,2)
    if 4.5<TT.query(p)[0]<8: E.append(p)
o=run(d,w,gg,yr,sid,sat); X,Y,T,C=o['X'],o['Y'],o['T'],o['C']; it=o['it']
def fitxy(img,x,y,H=9,free=False,skip=()):
    x0,y0=int(round(x)),int(round(y)); c=img[y0-H:y0+H+1,x0-H:x0+H+1]; hy,hx=np.mgrid[y0-H:y0+H+1,x0-H:x0+H+1]; js=[j for j in T.query_ball_point([x,y],H*1.42+4) if j not in skip]
    if c.shape!=(2*H+1,)*2 or c.max()>0.9*sat: return np.nan,np.nan
    A=np.array([psf_eval(C,hx-x,hy-y).ravel(),np.ones(c.size)]+[psf_eval(C,hx-X[j],hy-Y[j]).ravel() for j in js]).T; A=A[:,(A**2).sum(0)>1e-4]; W=1/np.sqrt(np.clip(c.ravel(),o['sky']*.7,None)+25); z,*_=np.linalg.lstsq(A*W[:,None],c.ravel()*W,rcond=None); return z[0],(((c.ravel()-A@z)*W)**2).sum()
det=HD.get('CD1_2') or 7.28e-5; sx,sy=o['shift']; xx,yy=w.all_world2pix(ra0+np.array([p[0] for p in E])/3600/cd,de0+np.array([p[1] for p in E])/3600,0)
bk=np.array([fitxy(d,x+sx,y+sy)[0] for x,y in zip(xx,yy)]); bk=bk[np.isfinite(bk)]; med=np.median(bk); sd=1.48*np.median(abs(bk-med)); ft,c0=fitxy(d,X[it],Y[it],skip=(it,)); print(tag,'target forced',round(ft),'empty positions: median',round(med),'sd',round(sd),'n',len(bk),'95-99.5%',np.round(np.percentile(bk,[95,99,99.5])),'S/N',round((ft-med)/sd,1))
G=[(fitxy(d,X[it]+a,Y[it]+e,skip=(it,))[1],a*.2626,e*.2626,fitxy(d,X[it]+a,Y[it]+e,skip=(it,))[0]) for a in np.arange(-4,4.1,.25) for e in np.arange(-4,4.1,.25)]; q=min(G); print('  best free position offset (arcsec, detector x=Dec,y=RA)',np.round(q[1:3],2),'flux',round(q[3]),'dchi2 best vs none-moved',round(c0-q[0],1))
# planted fakes at 80 empty places with the target's flux
F=max(ft,3*sd); rec=[]
for x,y in list(zip(xx,yy))[:80]:
    x,y=x+sx,y+sy; im=d.copy() if False else d; x0,y0=int(round(x)),int(round(y)); H=12
    if not(14<x0<d.shape[1]-14 and 14<y0<d.shape[0]-14): continue
    sl=(slice(y0-H,y0+H+1),slice(x0-H,x0+H+1)); old=d[sl].copy(); hy,hx=np.mgrid[y0-H:y0+H+1,x0-H:x0+H+1]; b0=fitxy(d,x,y)[0]; d[sl]=old+F*psf_eval(C,hx-x,hy-y); rec.append(fitxy(d,x,y)[0]-b0); d[sl]=old
print('  planted fakes: in',round(F),'out median',round(np.nanmedian(rec)),'fakes+noise scatter',round(sd))

open(f'out/faint_{s}_{tag}.txt','w').write(f'{ft} {med} {sd}')
