import numpy as np,pandas as pd
from scipy.ndimage import maximum_filter,gaussian_filter
from scipy.spatial import cKDTree
def rawgaia(yr):
 g=pd.read_csv(f'cf{int(yr)}.tsv',sep='\t',comment='#',dtype=str)
 g=g.iloc[2:].copy()
 g=g.apply(lambda col:pd.to_numeric(col.str.strip(),errors='coerce'))
 return g.fillna(0)
def refit(im,x,y,x0,y0,centroid):
 v=np.nanmedian(im);s=np.nanmedian(abs(im-v))*1.4826
 sm=gaussian_filter(np.nan_to_num(im),1.8)
 iy,ix=np.where((maximum_filter(sm,9)==sm)&(sm>v+2.8*s))
 use=(ix>12)&(iy>12)&(ix<im.shape[1]-13)&(iy<im.shape[0]-13)
 ix=ix[use];iy=iy[use]
 peaks=np.c_[ix,iy]
 inds=(x>-130)&(x<im.shape[1]+130)&(y>-130)&(y<im.shape[0]+130)
 q=np.c_[x[inds]-x0,y[inds]-y0]
 origin=np.array([x0,y0]);t=cKDTree(peaks)
 pairs=cKDTree(q+origin).sparse_distance_matrix(t,160,output_type='ndarray')
 if len(pairs)<5:raise ValueError('no peaks')
 delta=peaks[pairs['j']]-q[pairs['i']]-origin
 nn=cKDTree(delta).query_ball_point(delta,12,return_length=True)
 candidates=[]
 for k in np.argsort(-nn)[:32]:
  b=np.array([delta[k],[0.,0.],[0.,0.]])
  A=np.c_[np.ones(len(q)),q]
  for cut in [24,16,9,5,3,2.5]:
   d,j=t.query(q+origin+A@b)
   ok=d<cut
   if ok.sum()<4:break
   b=np.linalg.lstsq(A[ok],peaks[j[ok]]-q[ok]-origin,rcond=None)[0]
  if ok.sum()>=4 and abs(b[1:]).max()<.06:candidates.append((ok.sum(),-np.median(d[ok]),b))
 if not candidates:raise ValueError('no plate match')
 _,_,b=max(candidates,key=lambda r:r[:2])
 d,j=t.query(q+origin+A@b)
 matches=[]
 for i in np.where(d<2.5)[0]:
  x1,y1=peaks[j[i]]
  st=centroid(im,x1,y1,2.)
  if not (1<st[2]<4.2 and st[3]>6 and st[4]<np.hypot(2.5,.12*st[3])):continue
  matches.append([i,x1+st[0],y1+st[1],st[2]])
 if len(matches)<5:raise ValueError(('too few stars',len(matches),b[0]))
 m=np.asarray(matches);ii=m[:,0].astype(int);D=m[:,1:3]-q[ii]-origin
 U=A[ii]
 ok=np.ones(len(ii),bool)
 for cut in [2,1.5,1.,.9]:
  b=np.linalg.lstsq(U[ok],D[ok],rcond=None)[0]
  c=D-U@b
  ok&=np.linalg.norm(c,axis=1)<cut
 if ok.sum()<5:raise ValueError(('few left',len(matches),ok.sum()))
 b=np.linalg.lstsq(U[ok],D[ok],rcond=None)[0];c=D-U@b
 cv=c[ok]/(1-np.diag(U[ok]@np.linalg.pinv(U[ok])))[:,None]
 return b[0],np.median(D[ok],axis=0),np.median(m[ok,3]),ok.sum(),np.sqrt(np.mean(cv*cv)),b[1:]
