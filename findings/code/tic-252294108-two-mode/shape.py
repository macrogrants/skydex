from predict import *
from astropy.io import fits
from astropy.wcs import WCS
import zipfile,io
out=[]
for p in sorted(Path('..').glob('cut125_*.zip')):
 z=zipfile.ZipFile(p);h=fits.open(io.BytesIO(z.read(next(x for x in z.namelist() if x.endswith('fits')))))
 d=h[1].data;x,y=WCS(h[2].header).world_to_pixel_values(73.761341276,55.13393035)
 t=d['TIME'];a=d['FLUX'].astype(float);m=(d['QUALITY']==0)&np.isfinite(t)&np.isfinite(a).all((1,2));a=a[m];t=t[m]
 Y,X=np.indices(a.shape[1:]);R=np.hypot(X-x,Y-y);a-=np.median(a[:,R>3],axis=1)[:,None,None]
 # additional sum terms and daily alias fitted simultaneously
 f=np.r_[freq,2*u+v,u+2*v,u+1]
 M=np.exp(2j*np.pi*np.outer(t,f));days=np.floor(t-t.min()).astype(int)
 B=np.column_stack([M.real,M.imag,a.reshape(len(t),-1)])
 # remove constant and slope within 1d chunks
 for day in np.unique(days):
  ix=days==day;H=np.column_stack([np.ones(ix.sum()),t[ix]-t[ix].mean()])
  B[ix]-=H@np.linalg.lstsq(H,B[ix],rcond=None)[0]
 D,A=B[:,:18],B[:,18:];b=A[:,R.ravel()<1.6].sum(1)
 keep=np.ones(len(t),bool)
 for _ in range(3):
  e=b-D@np.linalg.lstsq(D[keep],b[keep],rcond=None)[0];keep=np.abs(e)<6*np.median(abs(e[keep]))
 def amps(mask):
  c=np.linalg.lstsq(D[mask],A[mask],rcond=None)[0]
  return (c[:9]-1j*c[9:]).reshape(9,9,9)
 def diag(c):
  q=c[:,R<1.6].sum(1)
  closure=np.angle(q[4]/(q[0]*q[1]))
  # signed spatial profiles parallel to aperture phase
  P=(c*np.exp(-1j*np.angle(q))[:,None,None]).real
  L=P[:,R<=2.2];L=L/np.linalg.norm(L,axis=1)[:,None]
  return [closure,*(abs(q[[0,1,4,8]])),*(L[[1,4]]@L[0]),*[np.hypot(*[(Z[R<=2.2]@(L[i]/L[i].sum()-L[0]/L[0].sum())) for Z in (X,Y)]) for i in [1,4]]]
 a=diag(amps(keep));jj=np.array([diag(amps(keep&(days!=k))) for k in np.unique(days[keep])])
 err=np.std(jj,axis=0)*np.sqrt(len(jj)-1)
 out.append([p.stem,*a,err[0],err[3]])
df=pd.DataFrame(out,columns='sector phase long short sum alias cos12 cos1sum pix12 pix1sum phase_err sum_err'.split());print(df.round(4).to_string(index=False));df.to_csv('shape.csv',index=False)
for b in ['zr','zg','zi']:
 t,y=readz(b);c=fit(t,y);print(b,np.angle(c[4]/(c[0]*c[1])))
# estimate astrometric variation from phase using ZTF centroids and per-oid intercepts
d=pd.read_csv('../125.csv')
for b in ['zr','zg']:
 q=d[(d.filtercode==b)&(d.catflags==0)&(d.magerr<.08)].drop_duplicates('expid')
 t=q.hjd.values-2459000;M=mat(t)
 coords=np.column_stack([(q.ra-73.761341276)*np.cos(np.deg2rad(55.13393)),q.dec-55.13393035])*3600
 B=np.column_stack([pd.get_dummies(q.oid,dtype=float),M.real,M.imag])
 coef=np.linalg.lstsq(B,coords,rcond=None)[0][-12:]
 print(b,'centroid Fourier norms arcsec',np.sqrt(np.sum(coef.reshape(2,6,2)**2,axis=(0,2))),'position scatter',np.std(coords,axis=0))
