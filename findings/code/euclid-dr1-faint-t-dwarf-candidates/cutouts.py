"""Euclid DR1 MER cutouts by HTTP range reads of the uncompressed tile mosaics on AWS S3 (no full download).
Bands: VIS, NIR Y/J/H, DES g/r/i/z (resampled to the MER tile grid by the Euclid pipeline).
cutout(tileid, ra, dec, size_pix) -> dict band -> (array, wcs)."""
import re, io, functools, numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS

B = 'https://nasa-irsa-euclid-dr1.s3.amazonaws.com/'
S = requests.Session()

@functools.lru_cache(maxsize=256)
def tile_files(tileid):
    keys = []; tok = None
    while True:
        url = f'{B}?list-type=2&max-keys=1000&prefix=dr1/MER/{tileid}/' + (f'&continuation-token={requests.utils.quote(tok)}' if tok else '')
        t = S.get(url, timeout=60).text
        keys += re.findall(r'<Key>(.*?)</Key>', t)
        m = re.search(r'<NextContinuationToken>(.*?)</NextContinuationToken>', t)
        if not m: break
        tok = m.group(1)
    out = {}
    for k in keys:
        m = re.search(r'EUC_MER_BGSUB-MOSAIC-(VIS|NIR-[YJH]|DES-[GRIZ])_TILE', k)
        if m: out[m.group(1).replace('NIR-', '').replace('DES-', 'DES_')] = k
        m = re.search(r'EUC_MER_MOSAIC-NIR-([YJH])-RMS_TILE', k)
        if m: out['RMS_' + m.group(1)] = k
    return out

@functools.lru_cache(maxsize=512)
def header(key):
    raw = b''; off = 0
    while True:
        blk = S.get(B + key, headers={'Range': f'bytes={off}-{off+28799}'}, timeout=60).content
        raw += blk; off += len(blk)
        if b'END' + b' '*77 in [raw[i:i+80] for i in range(0, len(raw), 80)]: break
    cards = [raw[i:i+80] for i in range(0, len(raw), 80)]
    n = [i for i, c in enumerate(cards) if c.startswith(b'END ')][0]
    h = fits.Header.fromstring(b''.join(cards[:n+1]).decode('ascii'))
    hlen = int(np.ceil((n+1)*80/2880)*2880)
    return h, hlen

def cut_one(key, ra, dec, half):
    h, hlen = header(key)
    w = WCS(h); nx, ny = h['NAXIS1'], h['NAXIS2']; bp = abs(h['BITPIX'])//8
    x, y = w.all_world2pix(ra, dec, 0); x, y = int(round(float(x))), int(round(float(y)))
    y0, y1 = max(0, y-half), min(ny, y+half+1); x0, x1 = max(0, x-half), min(nx, x+half+1)
    if y1 <= y0 or x1 <= x0: return None, None
    a = hlen + (y0*nx + x0)*bp; b = hlen + ((y1-1)*nx + x1)*bp - 1
    raw = S.get(B + key, headers={'Range': f'bytes={a}-{b}'}, timeout=120).content
    dt = {-32: '>f4', 32: '>i4', 16: '>i2', -64: '>f8'}[h['BITPIX']]
    buf = np.frombuffer(raw, dtype=dt)
    full = np.full(((y1-y0)*nx,), np.nan); full[x0:x0+len(buf)] = buf
    img = full.reshape(y1-y0, nx)[:, x0:x1].astype(float)
    return img, w[y0:y1, x0:x1]

def cutout(tileid, ra, dec, half=30, bands=('VIS', 'Y', 'J', 'H', 'DES_G', 'DES_R', 'DES_I', 'DES_Z')):
    f = tile_files(int(tileid)); out = {}
    for b in bands:
        if b in f:
            try:
                out[b] = cut_one(f[b], ra, dec, half)
            except Exception as e:
                out[b] = (None, str(e))
    return out
