"""Plot measured intensity on a tangent grid 1.8 arcsec wide, N up, E left."""
import sys
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
from direct import read_frames, X, Y

def stack(d):
    # All unflagged, finite samples of the target stamps, projected using local WCS derivatives.
    x,y=d['x'][:,0],d['y'][:,0]
    u=X-(x-np.rint(x))[:,None,None]
    v=Y-(y-np.rint(y))[:,None,None]
    r2=u*u+v*v
    xy=np.stack([u,v],axis=1).reshape(len(x),2,-1)
    east,north=np.linalg.solve(d['jac'],xy).transpose(1,0,2).reshape(2,len(x),21,21)
    f=d['data'][:,0].astype(float)
    ok=(d['dq'][:,0]==0)&np.isfinite(f)&(d['err'][:,0]>0)&np.isfinite(d['err'][:,0])
    sky=np.nanmedian(np.where(ok&(r2>=25)&(r2<=81),f,np.nan),axis=(1,2))
    h=lambda w:np.histogram2d(-north[ok],-east[ok],bins=640,range=[[-1.125,1.125]]*2,weights=w)[0]
    conv=lambda z:gaussian_filter(z,.021*512/1.8,mode='constant')[64:-64,64:-64]
    weights=conv(h(None))
    assert np.all(weights>0)
    return conv(h((f-sky[:,None,None])[ok]))/weights

if __name__=='__main__':
    flux=stack(read_frames(sys.argv[1],'A'))
    print('range, center',flux.min(),flux.max(),flux[256,256])
    # Inverse hyperbolic sine display scale. Equal intensities always get equal shades.
    shade=np.arcsinh(np.maximum(0.,flux+.12)/.25)/np.arcsinh(28./.25)
    Image.fromarray(np.round(255*shade.clip(0,1)).astype('uint8')).save(sys.argv[2],lossless=True)
