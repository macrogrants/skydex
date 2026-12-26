import sys; sys.path.insert(0,'WORK/blind/scripts')
from lib import *
from scipy.ndimage import map_coordinates
lo=[];hi=[]; u=wcs60()   # corners of every chip from the headers
for e in EXPS:
    with fits.open(B+f'data/flc/{e}_flc.fits') as h:
        for k in (1,4):
            w=WCS(h[k].header,h); r,d=w.all_pix2world([0,4095,0,4095],[0,0,2050,2050],0); x,y=u.wcs_world2pix(r,d,0); q=np.c_[2*x+.5,2*y+.5]; lo.append(q.min(0)); hi.append(q.max(0))
lo=np.min(lo,0)-60; hi=np.max(hi,0)+60; g=dict(x0=int(lo[0])//2*2,y0=int(lo[1])//2*2); g['nx']=(int(hi[0]-g['x0'])//2+1)*2; g['ny']=(int(hi[1]-g['y0'])//2+1)*2; json.dump(g,open(B+'work/grid.json','w')); print(g)
im=fits.getdata(B+'data/uvudf/f336w_drz.fits').astype(np.float32); rms=fits.getdata(B+'data/uvudf/f336w_rms.fits'); im[~(np.isfinite(rms)&(rms>0)&(rms<1e3))]=0
yy=(np.arange(g['ny'])+g['y0']-.5)/2; xx=(np.arange(g['nx'])+g['x0']-.5)/2; from scipy.ndimage import spline_filter
s=spline_filter(im,order=3,output=np.float32); o=np.empty((g['ny'],g['nx']),np.float32)
for j in range(0,g['ny'],256): Y,X=np.meshgrid(yy[j:j+256],xx,indexing='ij'); o[j:j+256]=map_coordinates(s,[Y,X],order=3,prefilter=False)/4
np.save(B+'work/ref_uvudf.npy',o)
