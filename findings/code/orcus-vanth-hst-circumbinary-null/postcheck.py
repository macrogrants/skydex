"""Additional post-selection checks; no independent data. Run after reduce.py."""
import twist as tw
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from pathlib import Path
from matplotlib import colormaps

def blind():
    r=np.hypot(tw.x,tw.y)
    for k in range(6):
        im=np.nan_to_num(np.load('visit%d.npz'%k)['im']);f=tw.filt(im)
        # No expected Vanth location passed to peak selection.
        row,col=np.unravel_index(np.where(r>=7,f,-np.inf).argmax(),f.shape)
        delta=(np.array([col,row])-tw.C-tw.xy[:,k])*tw.step/tw.scale[k]
        print('brightest peak outside 7 pixels, visit',k,'distance from published Vanth (mas)',np.linalg.norm(delta))
        if k==0:
            crop=im[tw.C-32:tw.C+33,tw.C-32:tw.C+33][::-1,::-1]
            lum=np.arcsinh(np.maximum(crop,0)/5)/np.arcsinh(1e4/5)
            rgb=colormaps['magma'](lum,bytes=True)[:,:,:3]
            Image.fromarray(rgb).resize((512,512),Image.Resampling.BICUBIC).save('cutout.webp',quality=90,method=6)
            print('field width (arcsec)',65*tw.step/tw.scale[0]/1000)

def scramble():
    data=[tw.prep(k) for k in range(6)]
    orig=tw.t.copy();tw.t=orig[[3,4,5,0,1,2]]
    try:
        for s in [1,-1]:
            for b in tw.bins:tw.search(data,b,s)
    finally:tw.t=orig
if __name__=='__main__':blind();scramble()
