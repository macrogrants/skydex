# forced PSF photometry at Gaia positions on cut-out images. empirical PSF from bright isolated Gaia stars; joint linear fit of all Gaia sources in a 21x21 px box + constant sky
import sys,glob,os,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates,spline_filter; from scipy.spatial import cKDTree
P={'A':(168.96404,-57.59871,5339891817928969728),'B':(173.10403,-62.83509,5333664562011214208)}
R=12
def psf_eval(c,dx,dy,K=R): # spline-filtered PSF value at offsets (pixels) from the star centre
    return map_coordinates(c,[np.asarray(dy)+K,np.asarray(dx)+K],order=3,prefilter=False,mode='constant',cval=0.)
def run(d,w,g,yr,sid,sat,half=2.2,pscale=None,verbose=''):
    ny,nx=d.shape; cd=np.cos(np.radians(g.dec)); pr=g.pmra.fillna(0); pd_=g.pmdec.fillna(0)
    ra=g.ra+pr/3.6e6/cd*(yr-2017.5); de=g.dec+pd_/3.6e6*(yr-2017.5)   # DR4 reference epoch 2017.5
    x,y=w.all_world2pix(ra.values,de.values,0); x=np.asarray(x,float); y=np.asarray(y,float); m=g.phot_rp_mean_mag.fillna(g.phot_g_mean_mag).values; sidv=g.source_id.values
    T=cKDTree(np.c_[x,y]); it=np.where(sidv==sid)[0][0]; inn=(x>R+2)&(x<nx-R-3)&(y>R+2)&(y<ny-R-3)
    sky0=np.nanmedian(d[max(0,int(y[it])-300):int(y[it])+300,max(0,int(x[it])-300):int(x[it])+300])
    # psf stars
    cand=[i for i in np.where(inn&(m>14.5)&(m<18.0))[0]]; cand=sorted(cand,key=lambda i:np.hypot(x[i]-x[it],y[i]-y[it])); st=[]
    for i in cand:
        if i==it: continue
        nb=[j for j in T.query_ball_point([x[i],y[i]],11) if j!=i]
        if any(m[j]<m[i]+3.5 for j in nb): continue
        c=d[int(round(y[i]))-R:int(round(y[i]))+R+1,int(round(x[i]))-R:int(round(x[i]))+R+1]
        if c.shape!=(2*R+1,)*2 or not np.isfinite(c).all() or c.max()>0.6*sat or c.max()<sky0+300*0+8*np.sqrt(max(sky0,50)): continue
        st.append(i)
        if len(st)>=90: break
    gy,gx=np.mgrid[-R:R+1,-R:R+1]; dxs=[];dys=[]; stk=[]
    ox=oy=0.
    for k in range(3):
        stk=[]; dxs=[]; dys=[]
        for i in st:
            x0,y0=int(round(x[i])),int(round(y[i])); c=d[y0-R:y0+R+1,x0-R:x0+R+1].astype(float); b=np.median(np.r_[c[0],c[-1],c[:,0],c[:,-1]]); c=c-b
            q=(np.hypot(gx-(x[i]+ox-x0),gy-(y[i]+oy-y0))<4); cx=(c*gx*q).sum()/(c*q).sum(); cy=(c*gy*q).sum()/(c*q).sum()
            dxs.append(x0+cx-x[i]); dys.append(y0+cy-y[i]); s=map_coordinates(c,[gy+R+cy,gx+R+cx],order=3,mode='nearest'); f=s[np.hypot(gx,gy)<6].sum(); stk.append(s/f)
        ox,oy=np.median(dxs),np.median(dys)
    psf=np.median(stk,0); rr=np.hypot(gx,gy); psf[rr>R-0.5]=0; psf/=psf[rr<6].sum(); C=spline_filter(psf,order=3)
    # smooth astrometric residual: linear in x,y
    A=np.c_[np.ones(len(st)),x[st]-x[it],y[st]-y[it]]; good=(abs(np.array(dxs)-ox)<1)&(abs(np.array(dys)-oy)<1); px=np.linalg.lstsq(A[good],np.array(dxs)[good],rcond=None)[0]; py=np.linalg.lstsq(A[good],np.array(dys)[good],rcond=None)[0]
    X=x+px[0]+px[1]*(x-x[it])+px[2]*(y-y[it]); Y=y+py[0]+py[1]*(x-x[it])+py[2]*(y-y[it]); fw=2*np.sqrt((psf>psf.max()/2).sum()/np.pi)
    res=[]; H=9
    def fit(i,dd=d):
        x0,y0=int(round(X[i])),int(round(Y[i])); 
        if x0<H+1 or y0<H+1 or x0>nx-H-2 or y0>ny-H-2: return None
        c=dd[y0-H:y0+H+1,x0-H:x0+H+1].astype(float); hy,hx=np.mgrid[-H:H+1,-H:H+1]; js=[i]+[j for j in T.query_ball_point([x[i],y[i]],H*1.42+4) if j!=i]
        M=[np.ones(c.size)]+[psf_eval(C,hx-(X[j]-x0),hy-(Y[j]-y0)).ravel() for j in js]; M=np.array(M).T; ok=np.isfinite(c.ravel())&(c.ravel()<0.9*sat); 
        if ok.sum()<200: return None
        W=1/np.sqrt(np.clip(np.where(np.isfinite(c),c,sky0).ravel(),sky0*0.7,None)/1.0+25); keep=[0]+[k for k in range(1,M.shape[1]) if (M[ok,k]**2).sum()>1e-4 or k==1]; MM=M[:,keep]
        s,*_=np.linalg.lstsq((MM*W[:,None])[ok],(c.ravel()*W)[ok],rcond=None); r=(c.ravel()-MM@s); cov=np.linalg.pinv((MM*W[:,None])[ok].T@(MM*W[:,None])[ok]); ch=np.mean((r*W)[ok]**2)
        q=np.hypot(hx-(X[i]-x0),hy-(Y[i]-y0))<3; rs=np.hypot(hx-(X[i]-x0),hy-(Y[i]-y0))<half; oth=(MM[:,2:]@s[2:]).reshape(c.shape); ap=(c-s[0]-oth)[q].sum()
        return s[1],np.sqrt(cov[1,1]*max(ch,1)),s[0],ch,ap,c[q].max(),len(keep)-2
    return dict(X=X,Y=Y,m=m,it=it,fit=fit,psf=psf,C=C,fwhm=fw,nst=len(st),shift=(ox,oy),T=T,sidv=sidv,sky=sky0,rms=(1.48*np.median(abs(np.array(dxs)-ox)),1.48*np.median(abs(np.array(dys)-oy))))
if __name__=='__main__':
    s=sys.argv[1]; band=sys.argv[2]; ra0,de0,sid=P[s]; g=pd.read_parquet(f'data/gs_{s}.parquet').reset_index(drop=True); g['r']=np.hypot((g.ra-ra0)*np.cos(np.radians(de0)),g.dec-de0)*3600
    rows=[]
    for f in sorted(f for f in glob.glob(f'data/decam_{s}/*_{band}_*.fits.fz') if '_ooi_' in f and (len(sys.argv)<4 or sys.argv[3] in f)):
        h=fits.open(f); d=h[1].data.astype(float); HD=h[1].header; w=WCS(HD); n=os.path.basename(f); from astropy.time import Time; mjd=h[0].header['MJD-OBS']; yr=Time(mjd,format='mjd').jyear
        sat=HD.get('SATURATE') or 45000.; gg=g[(g.r<270)].reset_index(drop=True); o=run(d,w,gg,yr,sid,sat)
        sel=np.where((gg.r<255)&(gg.phot_rp_mean_mag.between(15.5,19.6))|(gg.source_id==sid)|(gg.r<15))[0]; k=0
        for i in sel:
            z=o['fit'](i)
            if z: rows.append((n,mjd,gg.source_id[i],gg.r[i],gg.phot_rp_mean_mag[i],*z)); k+=1
        t=[r for r in rows if r[0]==n and r[2]==sid]; print(n,'psf stars',o['nst'],'fwhm',round(o['fwhm'],2),'shift',np.round(o['shift'],2),'rms',np.round(o['rms'],2),'fitted',k,'target',[round(float(v),1) for v in t[0][5:]] if t else None,flush=True)
    pd.DataFrame(rows,columns='img mjd source_id r rp flux err sky chi2 ap peak nnb'.split()).to_pickle(f'out/phot_{s}_{band}{"_"+sys.argv[3] if len(sys.argv)>3 else ""}.pkl')
