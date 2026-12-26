import numpy as np,json; from scipy.spatial import cKDTree
P='PILOT/out/'; a=np.load(P+'plant_xy.npy'); print(a.shape,a.min(0),a.max(0)); d=cKDTree(a).query(a,k=2)[0][:,1]; print('closest pair',d.min())
from astropy.wcs import WCS; G=WCS(naxis=2); G.wcs.ctype=['RA---TAN','DEC--TAN']; G.wcs.crval=[53.1606,-27.7833]; G.wcs.crpix=[2350.5]*2; G.wcs.cdelt=[-.04/3600,.04/3600]; J=json.load(open(P+'pos_jades.json')); g=np.array([G.wcs_world2pix(*v,0) for v in J.values()]); print('closest to a galaxy',cKDTree(g).query(a)[0].min(),list(J)); np.save('out/plant_xy.npy',a)
