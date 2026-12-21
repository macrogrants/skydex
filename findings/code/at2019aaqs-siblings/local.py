from pathlib import Path
import pandas as pd,numpy as np
from scipy.ndimage import maximum_filter,map_coordinates,spline_filter
from scipy.signal import fftconvolve
from scipy.optimize import least_squares
from astropy.io import fits
from astropy.wcs import WCS
import warnings
warnings.filterwarnings('ignore',module='astropy.wcs')
root=Path(__file__).resolve().parent
meta=pd.read_csv(root/'images.csv').set_index('pid')
origin=np.array([133.7712431,37.0249747])
Y,X=np.mgrid[-17:18,-17:18];R=np.hypot(X,Y)
def prep(p):
 pid=int(p.stem)
 d,h=fits.getdata(p,header=True);w=WCS(h)
 d=d-np.nanmedian(d);d=np.nan_to_num(d);s=spline_filter(d,order=3)
 def stamp(coords):
    x,y=w.all_world2pix([coords],0)[0]
    # aligned axes pointing east and north, distortion mapped per pixel
    sky=np.stack([coords[0]+X/(3600*np.cos(np.deg2rad(coords[1]))),coords[1]+Y/3600],axis=2)
    pix=w.all_world2pix(sky.reshape(-1,2),0).reshape(35,35,2)
    im=map_coordinates(s,[pix[:,:,1],pix[:,:,0]],order=3,prefilter=False)
    return im-np.median(im[R>13])
 stars=[]
 for y,x in zip(*np.where((d==maximum_filter(d,17))&(d>180)&(d<30000))):
    if min(y,x,d.shape[0]-y,d.shape[1]-x)<19:continue
    pos=w.all_pix2world([[x,y]],0)[0]
    if np.linalg.norm((pos-origin)*[2874,3600])<20:continue
    im=stamp(pos);flux=im[R<4].sum()
    if flux<1200 or flux/im[17,17]>16 or im[R>6].max()>im[17,17]*.55:continue
    stars.append((flux,pos,im))
 return dict(pid=pid,stars=stars,host=stamp(origin),stamp=stamp,**meta.loc[pid].to_dict())
def match(a,b):
    pairs=[]
    for f,pos,im in a['stars']:
        other=b['stamp'](pos);g=other[R<4].sum()
        if g<800 or other[17,17]<70:continue
        pairs.append([im/f,other/g,g/f])
    if len(pairs)<2:return
    rr=np.array([p[2] for p in pairs]);good=abs(rr/np.median(rr)-1)<.08
    if good.sum()<2:return
    # identical weighting and same fiducial sky positions for every matched star
    ps,pt=[np.mean([p[k] for p,ok in zip(pairs,good) if ok],axis=0)*(R<5.2) for k in [0,1]]
    ratio=np.median(rr[good])
    conv=lambda u,v:fftconvolve(u,v,mode='same')
    diff=conv(a['host'],pt)-conv(b['host'],ps)/ratio
    shape=conv(ps,pt)
    use=R<5
    def res(z):
        x,y,f,c=z
        return (diff-f*map_coordinates(shape,[Y+17-y,X+17-x],order=3)-c)[use]
    x,y,f,c=least_squares(res,[0,0,800,0],bounds=([-2,-2,-3000,-100],[2,2,5000,100])).x
    def at(x0,y0):
        profile=map_coordinates(shape,[Y+17-y0,X+17-x0])[use]
        mat=np.stack([profile,np.ones_like(profile)],axis=1)
        amp,bg=np.linalg.lstsq(mat,diff[use],rcond=None)[0]
        return amp,np.sum((diff[use]-amp*profile-bg)**2)
    amp1,ss1=at(-.0157,.01388)
    amp2,ss2=at(-.35678,.32313)
    return dict(amp1=amp1,amp2=amp2,advantage=ss2-ss1,pid=a['pid'],ref=b['pid'],event=a['event'],night=a['night'],field=a['field'],band=a['filter'],stars=good.sum(),x=x,y=y,flux=f,rms=np.std(res([x,y,f,c])))
def main():
 frames=[prep(p) for p in sorted((root/'data').glob('*.fits'))]
 rows=[]
 for a in frames:
    for b in frames:
        if a['pid']==b['pid'] or a['field']!=b['field'] or a['filter']!=b['filter'] or b['event']!=0:continue
        row=match(a,b)
        if row:rows.append(row)
 df=pd.DataFrame(rows);df.to_csv(root/'pairs.csv',index=False)
 print('frames',len(frames),'stars',[(a['pid'],len(a['stars'])) for a in frames if len(a['stars'])<3])
 print(df.groupby(['field','band','event'])[['x','y','stars','flux','rms']].median().round(3))
 print(df.query('event>0').groupby('pid')[['x','y','flux','rms']].median().round(3))
if __name__=='__main__':main()
