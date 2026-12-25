"""Native detector photometry of candidate B. No target centering. See README.md for input options."""
from pathlib import Path
import json,hashlib,sys,warnings
import numpy as np,pandas as pd
from scipy.signal import fftconvolve
from scipy.ndimage import map_coordinates,gaussian_filter,distance_transform_edt,maximum_filter

par={ 'mag':dict(g=26.28,r=25.53,i=25.05,z=24.81), 'clip':4, 'coverage':.65, 'radius_FWHM':.70, 'sky_FWHM':[1.5,2.3], 'max_ref_in_raw_noise':8, 'seed':503841}
def controls():
 n,e=np.mgrid[-19:20,-19:20]
 c=(np.hypot(e,n)>=7)&(np.hypot(e,n)<=19)
 return np.r_[0.,e[c]],np.r_[0.,n[c]]
def sig(v):
 q=np.nanpercentile(v,[25,75]);return (q[1]-q[0])/1.3489795
def kernel(width):
 rad=np.clip(width*.7,2.15,6.)
 r1,r2=1.5*width,2.3*width
 k=int(np.ceil(r2+.7)); y,x=np.mgrid[-k:k+1,-k:k+1]
 area=np.zeros_like(x,dtype=float);sky=area.copy()
 for u in np.arange(-.4,.41,.2):
  for v in np.arange(-.4,.41,.2):
   r=(x+u)**2+(y+v)**2
   area+=(r<=rad*rad)/25.
   sky+=((r>=r1*r1)&(r<=r2*r2))/25.
 filt=area-sky*(area.sum()/sky.sum())
 psf=np.exp(-(x*x+y*y)/2/(width/2.355)**2)
 return filt,float((filt*psf).sum()/psf.sum()),rad,r2
def project(m,im,e,n):
 # Inverse of the fixed detector plate. Only sample the finished aperture sums.
 a,b,c,d=np.asarray(m['matrix']).ravel()
 xx=m['cx']+e*a+n*b;yy=m['cy']+e*c+n*d
 return map_coordinates(im,[yy,xx],order=1,mode='constant',cval=np.nan,prefilter=False)
def measure(m,img,ref):
 w=m['seeing']
 if not 25<m['magzero']<35:return 'calibration'
 if abs(m['dt_s'])>1.5:return 'midtime'
 if not 1.5<w<10:return 'seeing'
 if m['edge']<12:return 'detector edge'
 if np.isfinite(ref).mean()<.35:return 'reference coverage'
 fil,frac,rad,outer=kernel(w)
 bad=(~np.isfinite(img))|(img<=0)|(img>.93*m['saturate'])
 good=distance_transform_edt(np.pad(~bad,1))[1:-1,1:-1]>outer+.4
 rg=np.isfinite(ref)
 good &=distance_transform_edt(np.pad(rg,1))[1:-1,1:-1]>outer+.4
 if good.sum()<2500:return 'few pixels'
 a=fftconvolve(np.where(bad,0,img-np.nanmedian(img[good])),fil,'same')
 # LS DR10 stacks are calibrated to a mag 22.5 zero point. Approximate their resolution by 0.93 arcsec FWHM.
 zp=10**(.4*(m['magzero']-22.5))
 rr=gaussian_filter(np.where(rg,ref-np.nanmedian(ref[rg]),0),np.sqrt(max(.01,(w/2.355)**2-1.51**2)))
 r=fftconvolve(rr,fil,'same')*zp
 y,x=np.indices(img.shape)
 dist=np.hypot(x-m['cx'],y-m['cy'])*.262
 bg=good&(dist>6)&(dist<22)
 if bg.sum()<1500:return 'few background pixels'
 s0=sig(a[bg]);sr=sig(r[bg])
 if not min(s0,sr)>0:return 'unusable background'
 # One robust flux scale determined away from the trajectory. No adjustment to centre.
 use=bg&(np.abs(r)<40*s0)&(np.abs(a)<55*s0)
 scale=1.
 for i in range(4):
  res=(a[use]-scale*r[use])/s0
  weights=1/(1+(res/3)**2)
  fac=np.sum(weights*a[use]*r[use])+s0*s0*800
  scale=np.clip(fac/(np.sum(weights*r[use]**2)+s0*s0*800),.5,1.75)
 blank=good&(abs(r)<par['max_ref_in_raw_noise']*s0)
 net=a-r*scale
 s1=sig(net[blank&bg])
 if not s1>0:return 'bad scatter'
 norm=lambda im,s,msk:np.where(msk,(im-np.median(im[msk&bg]))/s,np.nan)
 one=norm(net,s1,blank)
 raw=norm(a,s0,good)
 template=norm(r,sr,good)
 # Verify transfer of field sources selected exclusively from the off-epoch reference.
 peaks=bg&(r==maximum_filter(r,size=11))&(r>6*sr)&(r>5*s0)&(r<50*s0)
 jj,ii=np.where(peaks)
 stars=[dict(exp=m['exp'],date=m['date'],x=int(i),y=int(j),science=raw[j,i],reference=template[j,i],
             raw_minus_shift=raw[j,i]-raw[j,i-14] if i>14 else np.nan,shifted=raw[j,i-14] if i>14 else np.nan) for j,i in zip(jj,ii)]
 incident=10**(.4*(m['magzero']-par['mag'][m['band']]))
 m.update(dict(expected_aperture=incident*frac,ap_fraction=frac,ap_radius=rad,ref_scale=scale,noise=s1,rawnoise=s0,weight=incident*frac/s1,weight_raw=incident*frac/s0))
 return m,np.stack([one,raw,template]).astype('f4'),stars
def extract(tags):
 rows=[];fields=[];rlist=[];stored=[];skip=[]
 for path in sorted(chips.glob('*.npz')):
  with np.load(path) as z:
   m=json.loads(str(z['meta']))
   if m['group'] not in tags:continue
   res=measure(m,z['science'],z['reference'])
  if isinstance(res,str):
   skip.append(dict(exp=m['exp'],date=m['date'],group=m['group'],reason=res));continue
  d,g,s=res;fields.extend(s);rows.append(d);stored.append(g)
 return pd.DataFrame(rows),np.asarray(stored),pd.DataFrame(fields),pd.DataFrame(skip)
def normstack(z):
 v=z[1:];mu=np.nanmean(v);sd=np.nanstd(v)
 return (z-mu)/sd,sd
def combine(values,w,coverage=par['coverage'],clip=par['clip']):
 # Shapes (number of visits, positions) and (number of visits,)
 w=w[:,None]
 a=np.clip(values,-clip,clip)
 den=np.sum(w*w*np.isfinite(a),axis=0)
 return np.where(den>=coverage*np.sum(w*w),np.nansum(w*a,axis=0)/np.sqrt(np.maximum(den,1e-16)),np.nan)
def data(f,maps,e,n):
 return np.array([[project(m,g[k],e,n) for k in range(3)] for m,g in zip(f.to_dict(orient='records'),maps)])
def nightly(f,a,channel=0):
 groups=[];stack=[];ws=[]
 for date,h in f.groupby('date'):
  w=(h.weight if channel!=1 else h.weight_raw).values
  z=combine(a[h.index,channel],w)
  if np.isfinite(z[1:]).sum()<100:continue
  z,s=normstack(z)
  groups.append(date);stack.append(z)
  ws.append(np.linalg.norm(w)/s)
 return np.array(groups),np.stack(stack),np.asarray(ws)
def stat(s,wt):
 y=combine(s,wt,clip=6)
 z,sd=normstack(y)
 cc=z[1:];v=np.isfinite(cc)
 return dict(score=z[0],valid=v.sum(),larger=(cc>=z[0]).sum() if np.isfinite(z[0]) else np.nan,maximum=np.nanmax(cc),minimum=np.nanmin(cc),noise=sd,exp_weight=np.linalg.norm(wt)),z
def evaluate(f,maps,tag,saveimages=True):
 e,n=controls()
 nm=len(e)
 gy,gx=np.mgrid[-35:36,-35:36];gx=gx.ravel()*.15;gy=gy.ravel()*.15
 # append the image grid, normalise exclusively to comparison paths
 a=data(f,maps,e,n)
 # Report an uncorrected (Subaru-only) check on whole paths
 b=np.array([project(m,g[0],e-m['off_e'],n-m['off_n']) for m,g in zip(f.to_dict(orient='records'),maps)])[:,None,:]
 alt_dates,bs,bw=nightly(f,b)
 aux_score,_=stat(bs,bw)
 off,r,base=[nightly(f,a,k) for k in range(3)]
 dates,s,w=off
 raw,_=stat(r[1],r[2]);persistent,_=stat(base[1],base[2])
 stats,vals=stat(s,w)
 subset=f.assign(test=a[:,0,0],native=a[:,1,0],ref_score=a[:,2,0])
 frames=subset[subset.test.notna()]
 stats.update(group=tag,eligible=len(f),count=len(frames),seconds=frames.seconds.sum(),nights=len(dates),usable_dates=np.isfinite(s[:,0]).sum(),pos=(s[:,0]>0).sum(),raw=raw['score'],reference=persistent['score'],unadjusted=aux_score['score'])
 rng=np.random.default_rng(par['seed']);runs=20000
 wrong=np.stack([rng.choice(z[1:],runs) for z in s])
 trial=combine(wrong,w,clip=6.)
 t=combine(s,w,clip=6)[0]
 stats.update(jitter_n=np.isfinite(trial).sum(),jitter_ge=(trial>=t).sum(),jitter_max_score=(np.nanmax(trial)-np.nanmean(trial))/np.nanstd(trial))
 subsets=[]
 for label,sel in [('odd dates',np.arange(len(s))%2==0),('even dates',np.arange(len(s))%2==1),('early dates',np.arange(len(s))<len(s)//2),('late dates',np.arange(len(s))>=len(s)//2)]:
  if not sel.any():continue
  d,_=stat(s[sel],w[sel]);subsets.append(dict(group=tag,subset=label,n=sel.sum(),**d))
 pieces=[]
 for j,date in enumerate(dates):
  sel=dates!=date
  exclude=stat(s[sel],w[sel])[0]['score'] if sel.any() else np.nan
  pieces.append(dict(group=tag,date=date,n=(frames.date==date).sum(),score=s[j,0],weight=w[j],without=exclude,raw=r[1][np.where(r[0]==date)[0][0],0] if date in r[0] else np.nan,reference=base[1][np.where(base[0]==date)[0][0],0] if date in base[0] else np.nan))
 if saveimages:
  q=data(f,maps,gx,gy)
  stacks=[];nd=[]
  for j,day in enumerate(dates):
   h=f[f.date==day];z=combine(a[h.index,0],h.weight.values)
   z1=combine(q[h.index,0],h.weight.values)
   nd.append((z1-np.nanmean(z[1:]))/np.nanstd(z[1:]))
  nd=np.asarray(nd)
  ctrl=combine(s,w,clip=6)[1:]
  image=(combine(nd,w,clip=6)-np.nanmean(ctrl))/np.nanstd(ctrl)
  assert np.isclose(image[len(image)//2],stats['score'],equal_nan=True,atol=1e-4)
  j=np.nanargmax(np.where(np.hypot(gx,gy)<1.5,image,np.nan))
  stats.update(local_e=gx[j],local_n=gy[j],local_peak=image[j])
  np.savez_compressed(results/(tag+'_maps.npz'),image=image.reshape(71,71),dates=dates.astype('U10'),nights=nd.reshape(-1,71,71),offset_e=e,offset_n=n,comparisons=vals,nightly_values=s)
 print(tag,'main',stats['count'],stats['nights'],[(k,round(float(stats[k]),3)) for k in ('score','valid','larger','maximum','raw','reference','unadjusted','jitter_ge','jitter_n')],flush=True)
 return stats,subset,pieces,subsets
def perform(tags,folder):
 f,m,stars,skips=extract(tags)
 print('n_staged',len(f)+len(skips),'rejected',len(skips))
 print(skips.groupby(['group','reason']).size())
 frames=[];overview=[];pieces=[];subsets=[]
 for key,h in f.groupby('group'):
  z,df,days,sub=evaluate(h.reset_index(drop=True),m[h.index],key)
  frames.append(df);overview.append(z);pieces.extend(days);subsets.extend(sub)
 for name,df in [('images',pd.concat(frames)),('scores',pd.DataFrame(overview)),('nights',pd.DataFrame(pieces)),('splits',pd.DataFrame(subsets)),('sources',stars),('rejected',skips)]:
  df.to_csv(folder/(name+'.csv'),index=False,float_format='%.10g')
 print('Positive control',len(stars),'median',stars.science.median(),'shifted',stars.shifted.median())

def rebuild_stamps(tags, cache):
 """Use the recorded CCD location and trial path. Only fetch public survey products."""
 import csv
 from urllib.parse import urlsplit
 from urllib.request import urlopen
 from astropy.io import fits
 from astropy.wcs import WCS
 def retrieve(url,digest):
  urlparts=urlsplit(url)
  if urlparts.scheme!='https' or urlparts.hostname not in ('astroarchive.noirlab.edu','www.legacysurvey.org','legacysurvey.org'):
   raise ValueError('Unexpected archive URL')
  path=cache/(hashlib.sha256(url.encode()).hexdigest()+'.fits')
  if not path.is_file():
   with urlopen(url,timeout=240) as resp:
    payload=resp.read()
   if not payload.startswith(b'SIMPLE'):raise ValueError('No FITS product returned')
   path.write_bytes(payload)
  if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
   print('Source bytes differ from the audit, verify the product',url)
  return path
 with (Path(__file__).resolve().parent/'decam.csv').open(encoding='utf-8') as f:
  for row in csv.DictReader(f):
   if row['group'] not in tags:continue
   dst=chips/(row['exp']+'.npz')
   if dst.is_file():continue
   m=dict(row)
   for key in ('aperture','reason'):m.pop(key)
   for key in ('x','y','edge','cx','cy','t','dt_s','path_ra','path_dec','off_e','off_n','seconds','magzero','seeing','saturate'):m[key]=float(m[key])
   m['matrix']=json.loads(m['matrix'])
   m['exp']=int(m['exp'])
   m['chip']=int(m['chip'])
   science=retrieve(m['url'],m['raw_sha'])
   with fits.open(science,memmap=False) as hd:
    assert hd[0].header['EXPNUM']==m['exp'] and hd[1].header['EXTNAME']==m['camera']
    assert hd[0].header['FILTER'][0]==m['band']
    assert abs(hd[0].header['MJD-OBS']+hd[0].header['EXPTIME']/172800-m['t'])<1e-7
    w=WCS(hd[1].header,naxis=2)
    x0=int(round(m['x']))
    y0=int(round(m['y']))
    x,y=w.all_world2pix([m['path_ra']],[m['path_dec']],0)
    assert abs(x[0]-m['x'])<.01 and abs(y[0]-m['y'])<.01
    ygrid,xgrid=np.mgrid[-99:100,-99:100]
    xgrid+=x0
    ygrid+=y0
    a=hd[1].data
    good=(xgrid>=0)&(xgrid<a.shape[1])&(ygrid>=0)&(ygrid<a.shape[0])
    chip=np.full(xgrid.shape,np.nan,dtype=np.float32)
    chip[good]=a[ygrid[good],xgrid[good]]
    ra,dec=w.all_pix2world(xgrid,ygrid,0)
   ref=np.full_like(chip,np.nan)
   if m['ref_url']:
    with fits.open(retrieve(m['ref_url'],m['ref_sha'])) as hd:
     header=hd[0].header
     u,v=WCS(header,naxis=2).all_world2pix(ra,dec,0)
     plane=hd[0].data[header['BANDS'].index(m['band'])]
     ref=map_coordinates(np.nan_to_num(plane),[v,u],order=3,cval=np.nan)
   np.savez_compressed(dst,meta=json.dumps(m),science=chip,reference=ref)
   print('Staged',m['exp'],flush=True)

if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser(description='DECam detector-photometry check of AW-TNO-001. Use a separate scratch folder.')
 parser.add_argument('folder',type=Path)
 parser.add_argument('--fetch',action='store_true',help='Download public CCD products and Legacy Surveys references into the scratch folder')
 parser.add_argument('--groups',nargs='+',choices=['s16','s17','j18','s18'],default=['s16','s17','j18','s18'])
 args=parser.parse_args()
 chips=args.folder/'chips'
 cache=args.folder/'cache'
 results=args.folder/'derived'
 for folder in [cache,chips,results]:folder.mkdir(parents=True,exist_ok=True)
 if args.fetch:rebuild_stamps(args.groups,cache)
 expected=pd.read_csv(Path(__file__).resolve().parent/'decam.csv')
 missing=[str(t.exp) for t in expected.itertuples() if t.group in args.groups and not (chips/(str(t.exp)+'.npz')).is_file()]
 if missing:raise SystemExit(f"{len(missing)} missing stamps. Run with --fetch to retrieve source data.")
 perform(args.groups,results)

