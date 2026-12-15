"""Fetch pinned Hubble SCI windows (~1.06 GB transferred). No full FITS files.
The small local archive has just the science and Gaia stamps. Display images
are not an input to astrometry. Run motion.py after this file.
"""
from pathlib import Path
import csv
import hashlib
import io
import json
import urllib.request
import warnings

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.utils.exceptions import AstropyWarning
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent
MAN = json.loads((ROOT / 'ranges.json').read_text())
F = {int(k): v for k, v in MAN['frames'].items()}
G = (ROOT / 'gaia.csv').read_bytes()
assert hashlib.sha256(G).hexdigest() == MAN['gaia']['sha256']
GAIA = list(csv.DictReader(io.StringIO(G.decode())))
GDATA = np.array([[float(g[k]) for k in ('ra','dec','pmra','pmdec','pmra_error','pmdec_error','ruwe','phot_g_mean_mag')] for g in GAIA])
ORIGIN = MAN['origin_deg']
SCALE = F[168]['scale_arcsec']
S = [136,135,122,124,88,86]  # increasing visit number, F673N
H = [138,139,117,116,87,90]  # F656N
# Bounding boxes in 1997 F673N grid units relative to ORIGIN, x west and y north.
# Upper bounds exclusive. Store native slices with margins; do not resample yet.
TARGET = (-65, 164, -102, 82)
NORTH = (-440, -309, 1147, 1277)
RIM = (0, 106, 80, 129)
STAR_R = 6


def midpoint(k):
    return (F[k]['expstart_mjd'] + F[k]['expend_mjd']) / 2


def get_range(url, a, b, digest):
    req = urllib.request.Request(url, headers={'Range': f'bytes={a}-{b}'})
    with urllib.request.urlopen(req, timeout=120) as response:
        if response.status != 206 or not response.headers['Content-Range'].startswith(f'bytes {a}-{b}/'):
            raise ValueError(f'Range response required for {url}')
        data = response.read(b - a + 1)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'{url} bytes {a}-{b} changed; check for a new HAP processing, not the archived reduction.')
    return data


def fetch(k):
    d = F[k] if k > 0 else MAN['oxygen'][str(k)]
    header = get_range(d['url'], 0, d['header_bytes'] - 1, d['header_sha256'])
    # We only request enough to include the primary and first extension headers.
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', AstropyWarning)
        with fits.open(io.BytesIO(header), memmap=False) as hd:
            sci = hd[1]
            assert sci.name == 'SCI' and sci.header['BITPIX'] == -32
            assert sci.fileinfo()['datLoc'] == d['offset'] and list(sci.shape) == d['shape']
            wcs = WCS(sci.header)
    x0,y0 = d['strips'][0]['xy0']
    height = max(s['xy0'][1] + s['shape'][0] - y0 for s in d['strips'])
    arr = np.full((height,d['strips'][0]['shape'][1]),np.nan,np.float32)
    nx = d['shape'][1]
    for strip in d['strips']:
        a,b = strip['bounds']
        x,y = strip['xy0']
        nr,nc = strip['shape']
        assert x == x0 and nc == arr.shape[1]
        assert a == d['offset'] + 4 * (y * nx + x) and b - a + 1 == 4 * ((nr-1)*nx + nc)
        data = get_range(d['url'], a, b, strip['sha256'])
        arr[y-y0:y-y0+nr] = np.ndarray((nr,nc),'>f4',data,strides=(4*nx,4))
    return wcs, arr


def pack(k,wcs,arr):
    """Native floats and 13x13 Gaia stamps. No astrometric correction here."""
    d = F[k]
    ref = d['strips'][0]['xy0']
    ctr = wcs.all_world2pix([ORIGIN],0)[0] - ref
    factor = SCALE / d['scale_arcsec']
    assert abs(wcs.pixel_scale_matrix[0,1]) < 1e-10 and abs(wcs.pixel_scale_matrix[1,0]) < 1e-10
    dt = (midpoint(k) - 57388.5) / 365.25
    sky = GDATA[:,:2].copy()
    sky[:,0] += dt * GDATA[:,2] / (3.6e6*np.cos(np.deg2rad(sky[:,1])))
    sky[:,1] += dt * GDATA[:,3] / 3.6e6
    xy = wcs.all_world2pix(sky,0) - ref
    ids = np.where(np.all((xy>10)&(xy<np.array(arr.shape[::-1])-10),axis=1))[0]
    ids = ids[np.isfinite(arr[xy[ids,1].astype(int),xy[ids,0].astype(int)])]
    n = STAR_R
    stamps = np.stack([arr[y-n:y+n+1,x-n:x+n+1] for x,y in np.rint(xy[ids]).astype(int)])
    data = dict(ids=ids, xy=xy[ids], stamps=stamps, center=ctr)
    windows = [('arc',TARGET), ('jet',NORTH)]
    if d['filter'] == 'F673N':
        windows.append(('rim',RIM))
    for key, bounds in windows:
        x1,x2,y1,y2 = np.rint(np.repeat(ctr,2) + np.array(bounds)*factor).astype(int)
        x1 -= 4; x2 += 4; y1 -= 4; y2 += 4
        assert 0 <= x1 < x2 <= arr.shape[1] and 0 <= y1 < y2 <= arr.shape[0]
        data[key] = arr[y1:y2,x1:x2].copy()
        data[key+'_xy0'] = np.array([x1,y1])
    return {str(k)+'_'+key: val for key,val in data.items()}


def sample(k,wcs,arr,box,shift=(0,0)):
    d = F[k] if k > 0 else MAN['oxygen'][str(k)]
    cx,cy = wcs.all_world2pix([ORIGIN],0)[0] - d['strips'][0]['xy0'] + shift
    factor = SCALE / (abs(wcs.pixel_scale_matrix[0,0])*3600)
    x0,x1,y0,y1 = box
    y,x = np.mgrid[y0:y1,x0:x1]
    return ndi.map_coordinates(arr,[cy+y*factor,cx+x*factor],order=1,cval=np.nan)


def portrait(planes):
    # Assign sulfur / hydrogen / oxygen to warm / intermediate / cool.
    # Use only valid dithers, with a 6-pixel guard around the chip gap.
    colors = []
    for frames,black,span in zip(planes,(.035,.118,.019),(.069,.23,.052)):
        assert np.isfinite(frames).sum(0).min() >= 4
        light = np.nanmedian(frames,axis=0)
        smooth = ndi.gaussian_filter(ndi.median_filter(light,3),1.25)
        colors.append(np.maximum((smooth-black)/span,0))
    s,h,o = colors
    rgb = np.dstack([1.1*s+.03*h,.16*s+.43*h+.5*o,.09*s+.14*h+1.23*o])
    q = rgb.mean(2)
    rgb *= (np.arcsinh(q*2.5)/np.arcsinh(2.1*2.5)/np.maximum(q,.0001))[:,:,None]
    rgb /= 1+.85*np.maximum(rgb.max(2,keepdims=True)-1,0)
    white = np.clip((q-1.4)/3,0,1)[:,:,None]
    rgb = rgb*(1-white)+white*np.clip(rgb.max(2,keepdims=True),0,1)
    return Image.fromarray(np.uint8(255*np.clip(rgb[::-1],0,1))).resize((512,512),Image.Resampling.LANCZOS)


def assemble():
    from motion import astrometry
    data = {}
    plates = [[],[],[]]
    for k in [*F,-168,*[-i for i in S]]:
        print('Fetching', k, flush=True)
        w,arr = fetch(k)
        if k > 0:
            data.update(pack(k,w,arr))
        else:
            # Oxygen: no star fit or tuning; use the archive grid for a visibility check.
            data[f'{k}_oxygen'] = sample(k,w,arr,TARGET)
        if abs(k) in S+H:
            shift = astrometry(k,data)[0] if k>0 else (0,0)
            z = sample(k,w,arr,(-955,585,-160,1380),shift)
            z[ndi.maximum_filter(~np.isfinite(z)|(z==0),size=13)] = np.nan
            plates[2 if k<0 else int(k in H)].append(z)
    np.savez_compressed(ROOT/'native.npz',**data)
    portrait(plates).save(ROOT/'cutout.webp',quality=94,method=6)


if __name__ == '__main__':
    assemble()
