# extra.py: does the new-stack answer depend on the choices? other sky rings, median, depth weights, G1 added; real star profile; depth-matched error for the shallower place G9; loss of charge and galaxy size in the expected flux
import sys; sys.path.insert(0,'WORK/blind/scripts')
from phot import *
names,gx,gy=gal(); C=cat(); px=.03; X0,Y0,NX,NY=G['x0'],G['y0'],G['nx'],G['ny']; rng=np.random.default_rng(7); q=np.load(B+'out/new.npz'); Z=float(q['Z']); cov=q['cov']; dep=np.array(q['dep'],float); n=int(cov.sum())
w=np.load(B+'work/final_wht.npy',mmap_mode='r'); ok=np.array(w>1200); mask=np.load(B+'work/newmask.npy'); im=np.load(B+'work/final.npy',mmap_mode='r'); im=np.array(im)
X,Y=q['X'][:20000],q['Y'][:20000]; x,y=gx-X0,gy-Y0; P=np.load(B+'work/plant.npz')
wr=np.array([w[int(b),int(a)] for a,b in zip(X,Y)])/60876.7
def line(t,GA,E,exp,wt=None):
    if wt is None: M=GA.mean(); st=E[rng.integers(0,len(E),(20000,len(GA)))].mean(1)
    else: M=(GA*wt).sum()/wt.sum(); st=(E[rng.integers(0,len(E),(20000,len(GA)))]*wt).sum(1)/wt.sum()
    print(f'{t}: {M:.2f} +- {st.std():.2f} (random centre {st.mean():.2f}); minus random centre {(M-st.mean()):.2f}; distance from {exp}: {(M-st.mean()-exp)/st.std():.1f} sigma')
for r,exp in ((.3,12.24),(.15,11.28)):
    print('--- circle',r)
    for r1,r2 in ((.6,1.5),(.5,1.),(1.,2.5),(1.5,3.)):
        s=ring(im,ok&~mask,np.r_[x,X],np.r_[y,Y],r1/px,r2/px)[0]; f,a=circ(im,ok,np.r_[x,X],np.r_[y,Y],r/px); A=np.pi*(r/px)**2; F=njy(f*A/np.maximum(a,1e-9)-s*A,Z); gF,E=F[:10],F[10:]; E=E[np.isfinite(E)]; line(f'sky ring {r1}-{r2}',gF[cov],E,exp)
        if r1==.6: base=(gF,F[10:])
    gF,E0=base; k=np.isfinite(E0); print('median of the galaxies',round(float(np.median(gF[cov])),2),'+-',round(float(np.median(E0[k][rng.integers(0,k.sum(),(20000,n))],1).std()),2))
    lo=k&(wr<.8); hi=k&(wr>.9); print('spread of single places: depth 0.5-0.8',round(float(E0[lo].std()),2),lo.sum(),', above 0.9',round(float(E0[hi].std()),2),hi.sum()); 
    st=np.concatenate([E0[hi][rng.integers(0,hi.sum(),(20000,n-1))],E0[lo][rng.integers(0,lo.sum(),(20000,1))]],1).mean(1); print('depth-matched error of the plain mean',round(float(st.std()),2))
    line('depth-weighted mean',gF[cov],E0[k],exp,dep[cov]); g9=cov&(np.array(names)!='G9'); line('without the shallower G9',gF[g9],E0[hi],exp)
    M=gF[cov].mean()-E0[k].mean(); e=st.std()
    for t,f in (('point source',exp/14.19),('half-light radius 0.05',{.3:.877,.15:.729}[r]*exp/14.19/{.3:.882,.15:.802}[r]),('half-light radius 0.1',{.3:.828,.15:.535}[r]*exp/14.19/{.3:.882,.15:.802}[r]),('half-light radius 0.15',{.3:.724,.15:.381}[r]*exp/14.19/{.3:.882,.15:.802}[r])):
        for loss in (1.,.85): v=14.19*f*loss; print(f'  if {t}, {round(100*(1-loss))}% charge loss: expected {v:.1f} nJy, distance {(M-v)/e:.1f} sigma, with the claimed 0.15 mag error too {(M-v)/np.hypot(e,.138*v):.1f}; total light {M/f/loss:.2f} +- {e/f/loss:.2f} nJy, 2-sigma limit {31.4-2.5*np.log10((max(M,0)+2*e)/f/loss):.2f} mag')
print('--- real stars in the new stack, light inside 0.15 and 0.30 as a share of the light inside 0.6 arcsec (table: 0.877, 0.965); planted sources likewise')
s=(C['STAR']>0)&(C['MAG_F336W']<26.5)&(C['MAG_F336W']>15); sx,sy=C['X'][s]-1-X0,C['Y'][s]-1-Y0
for a,b,m in zip(sx,sy,C['MAG_F336W'][s]):
    if not(99<a<NX-99 and 99<b<NY-99): continue
    j,i=int(round(b)),int(round(a)); c=np.where(ok,im,0)[j-6:j+7,i-6:i+7].astype(float); yy,xx=np.mgrid[-6:7,-6:7]; c-=np.median(c); c[c<.1*c.max()]=0; a2,b2=i+(c*xx).sum()/c.sum(),j+(c*yy).sum()/c.sum()
    bk=ring(im,ok&~mask,np.array([a2]),np.array([b2]),40.,80.)[0][0]; f=[circ(im,ok,np.array([a2]),np.array([b2]),R/px) for R in (.15,.3,.6)]; v=[u[0][0]-bk*np.pi*(R/px)**2 for u,R in zip(f,(.15,.3,.6))]
    print('star F336W',round(m,2),'depth',round(float(w[j,i]/60876.7),2),'offset arcsec',round((a2-a)*px,3),round((b2-b)*px,3),'shares',round(v[0]/v[2],3),round(v[1]/v[2],3),'0.6-arcsec light minus catalogue, mag',round(float(Z-2.5*np.log10(v[2]/.914)-m),3))
i2=np.load(B+'work/finalinj.npy',mmap_mode='r'); D=np.array(i2)-im; f=[circ(D,ok,P['x']-X0,P['y']-Y0,R/px)[0] for R in (.15,.3,.6)]; print('planted:',[round(float(njy(v.mean(),Z)),2) for v in f],'nJy inside 0.15, 0.30, 0.60; shares',round(f[0].mean()/f[2].mean(),3),round(f[1].mean()/f[2].mean(),3))
