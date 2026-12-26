# old2.py: the three UVUDF mosaics with the image-based detection mask, point-source zero point check, star-made planted sources
from phot import *
from scipy.spatial import cKDTree
names,gx,gy=gal(); C=cat(); rng=np.random.default_rng(18004); px=0.06; tree=cKDTree(np.c_[C['X']-1,C['Y']-1]); x60=(gx-.5)/2; y60=(gy-.5)/2
def load(F): 
    hd=fits.getheader(B+f'data/uvudf/{F}_drz.fits'); r=fits.getdata(B+f'data/uvudf/{F}_rms.fits').astype(np.float32); i=fits.getdata(B+f'data/uvudf/{F}_drz.fits').astype(np.float32); return zp(hd['PHOTFLAM'],hd['PHOTPLAM']),i,r
Z,im,rms=load('f336w'); ok=np.isfinite(rms)&(rms>0)&(rms<1e3)&np.isfinite(im); det=detmask(im,np.where(ok,rms,1),ok,px); cm=srcmask(im.shape,2,C=C); MASK=det|cm; print('masked share of the field',MASK[ok].mean()); np.save(B+'work/oldmask.npy',MASK); del det,cm
EE1={'f225w':.93,'f275w':.94,'f336w':.947}
for l in open(B+'data/psf/ee2.csv'):
    q=l.split(',')
    if q[0]=='FILTER': hh=[float(a.split('#')[1]) for a in q[2:]]
    if q[0].lower() in EE1: EE1[q[0].lower()]=float(np.interp(0.6,hh,[float(a) for a in q[2:]]))
print('light inside 0.6 arcsec (STScI table)',EE1)
res={}
for F in ('f225w','f275w','f336w'):
    Z,im,rms=load(F)
    ok=np.isfinite(rms)&(rms>0)&(rms<1e3)&np.isfinite(im); med=np.median(rms[ok][::50]); deep=ok&(rms<1.42*med); FL=C['FLUX_'+F.upper()]; MG=C['MAG_'+F.upper()]
    # compact sources: zero point and light profile
    s=(MG<25.0)&(MG>19)&((C['STAR']>0)|(C['STELLARITY']>.8)); xs=(C['X'][s]-1.5)/2; ys=(C['Y'][s]-1.5)/2; f6,a=circ(im,ok,xs,ys,10.); sk,_=ring(im,ok&~MASK,xs,ys,1.2/px,2.4/px); f6-=sk*np.pi*100; g=(a/np.pi/100>.98)&(f6>0); dm=Z-2.5*np.log10(f6*1/EE1[F])-MG[s]
    print(F,'compact sources',g.sum(),'my total - catalogue mag:',np.round(np.c_[MG[s][g],dm[g]],2).tolist())
    # planted profile: STScI library profile (mean of the 56 positions, includes the detector pixel), widened by the 0.8 x 0.0396 arcsec drop and the 0.06 arcsec output pixel, normalised with the STScI light-fraction table
    from scipy.ndimage import shift,uniform_filter1d
    L=fits.open(B+f'data/psf/{F.upper()}.fits',output_verify='silentfix')[0].data.astype(float); L[L<=-.05]=0; L=L.mean(0); L/=L[np.hypot(*(np.indices(L.shape)-50))<=20].sum(); h_=0.0396/4   # 5 pixels = 0.198 arcsec
    fine=12; yy,xx=np.mgrid[-20.5+.5/fine:20.5:1/fine,-20.5+.5/fine:20.5:1/fine]*.06; from scipy.ndimage import map_coordinates
    q=map_coordinates(L,[yy/h_+50,xx/h_+50],order=1,mode='constant'); dr=int(round(.8*.0396/(.06/fine))); q=uniform_filter1d(uniform_filter1d(q,dr,axis=0),dr,axis=1); psf=q.reshape(41,fine,41,fine).sum((1,3)); one=np.ones_like(psf,bool); yy,xx=np.mgrid[-20:21,-20:21]
    c5=q[np.hypot(*(np.indices(q.shape)-(q.shape[0]-1)/2))*.06/fine<=.198].sum(); full=np.where(np.hypot(*(np.indices(q.shape)-(q.shape[0]-1)/2))*.06/fine<=.45,q,0).sum(); EE45={r_[0].lower():float(np.interp(.45,hh,[float(a) for a in r_[2:]])) for r_ in (l.split(',') for l in open(B+'data/psf/ee2.csv')) if r_[0].lower()==F}[F]
    psf*=EE45/full
    s2=(C['STAR']>0)&(C['MAG_F336W']<26.5)&(C['MAG_F336W']>10)&(C['UVUDF_COVERAGE']>0)
    for x,y,m,mm in zip((C['X'][s2]-1.5)/2,(C['Y'][s2]-1.5)/2,C['MAG_F336W'][s2],MG[s2]):
        ff=[circ(im,ok,np.array([x]),np.array([y]),r_/px)[0][0] for r_ in (.15,.3,.6)]; b_=ring(im,ok&~MASK,np.array([x]),np.array([y]),1.2/px,2.4/px)[0][0]; ff=[f_-b_*np.pi*(r_/px)**2 for f_,r_ in zip(ff,(.15,.3,.6))]; print('    catalogued star',round(m,2),'own band',round(mm,2),'mine (0.6 arcsec, corrected)',round(float(Z-2.5*np.log10(max(ff[2],1e-9)/EE1[F])),2),'light 0.15/0.6, 0.3/0.6:',round(ff[0]/ff[2],3),round(ff[1]/ff[2],3))
    ns='library'
    e=[circ(psf,one,np.array([20.]),np.array([20.]),r/px)[0][0] for r in (.15,.3)]; print('  profile from',ns,'; light in 0.15 / 0.30 arcsec',np.round(e,3))
    o,sk=measure(im,ok,MASK,x60,y60,px); cov=np.array([deep[int(round(b)),int(round(a))] for a,b in zip(x60,y60)])&(o[.3][1]>.98)
    X=rng.uniform(25,5224,900000); Y=rng.uniform(25,5224,900000); k=deep[(Y+.5).astype(int),(X+.5).astype(int)]; X,Y=X[k],Y[k]; dd,_=tree.query(np.c_[2*X+.5,2*Y+.5]); k=dd*.03>.6; X,Y=X[k],Y[k]; k=circ(im,MASK,X,Y,.3/px)[1]==0; X,Y=X[k][:60000],Y[k][:60000]
    ro,rs=measure(im,ok,MASK,X,Y,px); g=np.isfinite(rs)&(ro[.3][1]>.98); n=int(cov.sum())
    # does any F336W detection touch a galaxy circle?
    touch=circ(im,MASK,x60,y60,.3/px)[1]/(np.pi*(.3/px)**2)
    print('  covered',n,[a for a,b in zip(names,cov) if b],'empty places',g.sum(),'share of each circle under the mask',np.round(touch,2))
    # planted: 1500 well-separated empty places, 28.52 mag
    idx=np.where(g)[0]; pts=[]; t2=None; cell={}
    for i in idx:
        c=(int(X[i]//50),int(Y[i]//50))
        if c in cell: continue
        cell[c]=i
        if len(cell)>=1500: break
    pi=np.array(list(cell.values())); F0=10**(-.4*(28.52-Z)); im2=im.copy()
    from scipy.ndimage import map_coordinates
    for i in pi:
        ix,iy=int(round(X[i])),int(round(Y[i])); s_=shift(psf,(Y[i]-iy,X[i]-ix),order=1); im2[iy-20:iy+21,ix-20:ix+21]+=(F0*s_).astype(np.float32)
    rp,_=measure(im2,ok,MASK,X[pi],Y[pi],px)
    for r in (.3,.15):
        v=njy(ro[r][0][g],Z); G_=njy(o[r][0],Z); st=v[rng.integers(0,len(v),(20000,n))].mean(1); P=njy(rp[r][0],Z); P0=njy(ro[r][0][pi],Z); sp=P[rng.integers(0,len(P),(20000,n))].mean(1); add=(P-P0).mean()
        print(f'  r={r}: empty mean {v.mean():.2f} sd {v.std():.2f} robust {1.4826*np.median(abs(v-np.median(v))):.2f}; galaxies',dict(zip(names,[round(float(q),1) for q in G_])),f'| MEAN {G_[cov].mean():.2f} +- {st.std():.2f} (empty stacks centre {st.mean():.2f}); planted 28.52: stacks of {n} give {sp.mean():.2f} +- {sp.std():.2f}, added light {add:.2f} of {njy(F0,Z):.2f}; distance {(G_[cov].mean()-add)/st.std():.1f} sigma; planted stacks as low as the galaxies: {(sp<=G_[cov].mean()).mean():.5f}')
        res[f'{F}_{r}']=dict(mean=float(G_[cov].mean()),err=float(st.std()),planted=float(sp.mean()),add=float(add),gal=dict(zip(names,G_.tolist())),cov=cov.tolist(),sd=float(v.std()),empty=float(v.mean()))
json.dump(res,open(B+'out/old.json','w'),indent=1)
