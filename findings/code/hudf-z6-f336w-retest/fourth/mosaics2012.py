"""My own check, part A: frames, coverage and plain sums on the 2012 mosaics. Written from scratch 2026-12-26."""
import numpy as np, csv, json, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.spatial import cKDTree
P='PILOT/dl/'; T='WORK/'
cat=fits.open(P+'uvudf/cat.fits')[1].data; ur,ud=np.array(cat['RA'],float),np.array(cat['DEC'],float); cd=np.cos(np.radians(-27.7833))
j=fits.open(P+'jades/hlsp_jades_jwst_nircam_goods-s-deep_photometry_v2.0_catalog.fits',memmap=True)
print([h.name for h in j])
t=j['CIRC'].data if 'CIRC' in [h.name for h in j] else j[1].data; jr,jd,jid=np.array(t['RA'],float),np.array(t['DEC'],float),np.array(t['ID'])
f200=np.array(t['F200W_CIRC2'],float) if 'F200W_CIRC2' in t.names else None; print('JADES rows',len(jr),'F200W column',f200 is not None)
# --- frame offset UVUDF minus JADES, all pairs within 0.6 arcsec of sources with F775W<26
b=np.array(cat['MAG_F775W'],float); s=(b<26)&(b>20); tr=cKDTree(np.c_[jr*cd,jd]*3600); q=np.c_[ur[s]*cd,ud[s]]*3600
o=np.array([0.,0.])
for _ in range(5):
    d,i=tr.query(q-o); k=d<.25+.3*(_<1); o=np.median((q-tr.data[i])[k],0)
print(f'UVUDF minus JADES: RA {o[0]:+.3f} Dec {o[1]:+.3f} arcsec from {k.sum()} pairs, scatter {1.48*np.median(abs((q-tr.data[i])[k]-o),0).round(3)}')
# --- the ten places: my own look-up by JADES number from the preprint's table
num={'G1':142397,'G2':131701,'G3':208145,'G4':127233,'G5':118814,'G7':117358,'G9':295448,'G10':110739}
pos={r['name']:(float(r['ra_jwst_frame']),float(r['dec_jwst_frame'])) for r in csv.DictReader(open('../positions.csv'))}
for g,n in num.items():
    i=np.where(jid==n)[0][0]; a,c=pos[g]; print(g,n,f'page place minus JADES catalogue {(a-jr[i])*cd*3600:+.3f} {(c-jd[i])*3600:+.3f} arcsec')
mu={}
import glob
for l in open(T+'muse_ten.tsv'):
    c=l.split('\t'); mu[int(c[2])]=(float(c[3]),float(c[4]))
ids=dict(G1=3089,G2=837,G3=3281,G4=3739,G5=7974,G6=8138,G7=8462,G8=8163,G9=6326,G10=3930)
G=['G%d'%i for i in range(1,11)]
old=np.array([[pos[g][0]+o[0]/3600/cd,pos[g][1]+o[1]/3600] for g in G]); mus=np.array([mu[ids[g]] for g in G])
print('distance MUSE to place used, in the 2012 frame:',' '.join(f'{g} {np.hypot((m[0]-p[0])*cd,m[1]-p[1])*3600:.2f}' for g,m,p in zip(G,mus,old)))
# known neighbours within 0.6 arcsec of the places
tu=cKDTree(np.c_[ur*cd,ud]*3600)
for g,p in zip(G,old):
    i=tu.query_ball_point([p[0]*cd*3600,p[1]*3600],.8); print(g,'UVUDF sources within 0.8 arcsec:',[(int(cat['ID'][k]),round(float(np.hypot((ur[k]-p[0])*cd,ud[k]-p[1])*3600),2),round(float(cat['MAG_F606W'][k]),1),round(float(cat['MAG_F336W'][k]),1)) for k in i])
rng=np.random.default_rng(77); mag={'f336w':28.52,'f275w':28.32,'f225w':27.16}
# encircled energy (STScI WFC3/UVIS tables, r=0.15/0.30): taken as in the star profile library for F336W, and measured by the other versions for the rest
EE={'f336w':{.15:.795,.3:.88},'f275w':{.15:.78,.3:.86},'f225w':{.15:.77,.3:.85}}
def aper(I,x,y,r,px,ss=5):
    h=int(np.ceil(r/px))+1; off=(np.arange(ss)-(ss-1)/2)/ss; yy,xx=np.mgrid[-h:h+1,-h:h+1]; out=np.full(len(x),np.nan)
    for n,(a,c) in enumerate(zip(x,y)):
        X,Y=int(round(a)),int(round(c))
        if min(X,Y)<h+1 or X>I.shape[1]-h-2 or Y>I.shape[0]-h-2: continue
        w=np.zeros(xx.shape)
        for u in off:
            for v in off: w+=np.hypot(xx+X+u-a,yy+Y+v-c)<r/px
        out[n]=(w/ss**2*I[Y-h:Y+h+1,X-h:X+h+1]).sum()
    return out
R={}
for f in ('f336w','f275w','f225w'):
    h=fits.open(P+f'uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_{f}_v2.0_drz.fits'); I=np.array(h[0].data,dtype='f4'); hd=h[0].header; w=WCS(hd,naxis=2); w.sip=None
    rms=fits.open(P+f'uvudf/hlsp_uvudf_hst_wfc3-uvis-60mas_udf-epoch3_{f}_v2.0_rms.fits')[0].data; zp=-2.5*np.log10(hd['PHOTFLAM'])-21.1-5*np.log10(hd['PHOTPLAM'])+18.692
    gx,gy=w.all_world2pix(old[:,0],old[:,1],0); mx,my=w.all_world2pix(mus[:,0],mus[:,1],0)
    cov=[np.mean(I[max(int(y)-42,0):int(y)+42,max(int(x)-42,0):int(x)+42]!=0) for x,y in zip(gx,gy)]; print(f,'zero point %.3f'%zp,'share of a 5 arcsec cut-out with data:',' '.join(f'{g} {c:.0%}' for g,c in zip(G,cov)))
    good=(I!=0)&(rms>0)&np.isfinite(rms); lim=1.5*np.median(rms[good][::97]); ux,uy=w.all_world2pix(ur,ud,0); jx,jy=w.all_world2pix(jr+o[0]/3600/cd,jd+o[1]/3600,0); near=cKDTree(np.r_[np.c_[ux,uy],np.c_[jx,jy][np.nan_to_num(f200,nan=9)>1 if f200 is not None else slice(None)]])
    x=rng.uniform(0,I.shape[1]-1,400000); y=rng.uniform(0,I.shape[0]-1,400000); k=good[y.round().astype(int),x.round().astype(int)]&(rms[y.round().astype(int),x.round().astype(int)]<lim); x,y=x[k],y[k]; k=near.query(np.c_[x,y])[0]>.8/.06; x,y=x[k][:6000],y[k][:6000]
    use=[i for i in range(10) if cov[i]>.9]; sel=use if f!='f225w' else [i for i in range(10) if G[i] in ('G1','G3','G4','G5','G6','G7','G8')]
    # sky: ring 0.8-1.5 arcsec median, the same for all
    yy,xx=np.mgrid[-26:27,-26:27]; ring=(np.hypot(xx,yy)*.06>.8)&(np.hypot(xx,yy)*.06<1.5)
    def sky(X,Y):
        o_=np.zeros(len(X))
        for n,(a,c) in enumerate(zip(X,Y)):
            a,c=int(round(a)),int(round(c)); v=I[max(c-26,0):c+27,max(a-26,0):a+27]
            if v.shape!=ring.shape: o_[n]=np.nan; continue
            v=v[ring]; m=np.median(v); s_=1.48*np.median(abs(v-m)); v=v[abs(v-m)<3*s_]; o_[n]=v.mean()
        return o_
    sb,sg,sm=sky(x,y),sky(gx,gy),sky(mx,my)
    for r in (.3,.15):
        A=np.pi*(r/.06)**2; unit=10**(-.4*(mag[f]-zp))*EE[f][r]; B=(aper(I,x,y,r,.06)-A*sb)/unit; B=B[np.isfinite(B)]; B0=B.copy(); m=np.median(B); sd=1.4826*np.median(abs(B-m)); cut=abs(B-m)<5*sd; B=B[cut]
        gal=(aper(I,gx,gy,r,.06)-A*sg)/unit-B.mean(); gm=(aper(I,mx,my,r,.06)-A*sm)/unit-B.mean(); e=B.std()/len(sel)**.5; e0=B0.std()/len(sel)**.5
        print(f'{f} r={r}: N={len(sel)} mean {np.nanmean(gal[sel]):+.2f} +- {e:.2f} (all blanks kept {e0:.2f}) | MUSE places {np.nanmean(gm[sel]):+.2f} | published = {1/e:.1f} sigma, excluded at {(1-np.nanmean(gal[sel]))/e:.1f} | dropped {1-cut.mean():.2%} of {len(B0)} blanks | '+' '.join(f'{g} {v:+.2f}' for g,v in zip(G,gal)))
        R[f,r]=(gal,B)
np.savez('old_mine.npz',**{f'{a}_{b}_g':v[0] for (a,b),v in R.items()},**{f'{a}_{b}_b':v[1] for (a,b),v in R.items()}); json.dump(dict(off=list(o)),open('off.json','w'))
