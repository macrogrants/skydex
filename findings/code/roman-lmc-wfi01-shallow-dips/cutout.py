"""Render the first measured F146 frame with a local astrometric transform."""
from pathlib import Path
import h5py
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image

with h5py.File('lmc.h5') as h:
    pos = np.column_stack([h['stars/'+k][:] for k in ('x', 'y')]).astype(float)
    sky = np.column_stack([h['stars/'+k][:] for k in ('ra', 'dec')]).astype(float)
    i = np.flatnonzero(h['stars/label'][:] == 21931).item()
    xy = pos[i]
    near = np.linalg.norm(pos-xy, axis=1) < 80
    tangent = (sky[near]-sky[i]) * [3600*np.cos(np.deg2rad(sky[i,1])), 3600]
    jac = np.linalg.lstsq(pos[near]-xy, tangent, rcond=None)[0]
    u, v = xy / 2044 - 1
    center = xy + [1,u,v,u*u,u*v,v*v] @ h['epochs/coef'][0]
    name = h['epochs/name'][0].decode()

with np.load('pixels/b000.npz') as f:
    assert f['names'][0].astype(str) == name
    j = np.flatnonzero(f['ids'] == 21931).item()
    a = f['data'][0,j] + f['dumo'][0,j]
    center = center - f['xy'][j] + 8
    yy, xx = np.indices((512,512))
    offsets = np.stack([255.5-xx, 255.5-yy], axis=-1) * (0.95 / 512)
    coords = center + offsets @ np.linalg.inv(jac)
    assert coords.min() >= 0 and coords.max() <= 16
    img = map_coordinates(a, coords[...,::-1].transpose(2,0,1), order=1)
    lo, hi = np.percentile(img,[5,99.98])
    val = np.arcsinh(12*np.clip((img-lo)/(hi-lo),0,1))/np.arcsinh(12)
    Image.fromarray(np.uint8(255*val)).save('cutout.png')
