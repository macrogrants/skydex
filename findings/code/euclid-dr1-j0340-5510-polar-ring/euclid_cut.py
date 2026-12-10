"""Cutouts from Euclid DR1 MER background-subtracted mosaics on the public IRSA S3 bucket,
read with HTTP range requests (the mosaics are uncompressed 10200x10200 float32 FITS on a
shared 0.1"/px grid per tile, so a cutout is one contiguous strip of rows).

cutout(tile, ra, dec, size_px, band) -> 2-D float array (NaN outside the tile) and WCS.
band: 'VIS', 'NIR-Y', 'NIR-J', 'NIR-H', 'DES-G', 'DES-R', 'DES-I', 'DES-Z'.
"""
import functools, re, time, urllib.request
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS

B = "https://nasa-irsa-euclid-dr1.s3.us-east-1.amazonaws.com/"


def _get(url, rng=None, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url)
            if rng:
                req.add_header('Range', 'bytes=%d-%d' % rng)
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa
            err = e; time.sleep(1.5 * (i + 1))
    raise err


@functools.lru_cache(maxsize=4096)
def tile_keys(tile):
    xml = _get(B + "?list-type=2&prefix=dr1/MER/%s/" % tile).decode()
    keys = re.findall(r'<Key>([^<]*BGSUB-MOSAIC[^<]*\.fits)</Key>', xml)
    out = {}
    for k in sorted(keys):  # later timestamps sort last and win
        m = re.search(r'BGSUB-MOSAIC-(VIS|NIR-[YJH]|DES-[GRIZ]|[A-Z0-9-]+?)_TILE', k)
        if m:
            out[m.group(1)] = k
    return out


@functools.lru_cache(maxsize=8192)
def header(key):
    b = _get(B + key, (0, 2880 * 12 - 1))
    end = 0
    while True:
        blk = b[end:end + 2880]
        end += 2880
        if any(blk[i:i + 80].startswith(b'END     ') or blk[i:i + 80] == b'END' + b' ' * 77
               for i in range(0, 2880, 80)):
            break
    h = fits.Header.fromstring(b[:end].decode('ascii'))
    return h, end


def cutout(tile, ra, dec, size=256, band='VIS'):
    key = tile_keys(str(tile)).get(band)
    if key is None:
        return None, None
    h, off = header(key)
    w = WCS(h)
    nx, ny = h['NAXIS1'], h['NAXIS2']
    x, y = w.all_world2pix(ra, dec, 0)
    x0 = int(round(float(x))) - size // 2; y0 = int(round(float(y))) - size // 2
    out = np.full((size, size), np.nan, np.float32)
    ya, yb = max(y0, 0), min(y0 + size, ny)
    xa, xb = max(x0, 0), min(x0 + size, nx)
    if ya >= yb or xa >= xb:
        return None, None
    start = off + (ya * nx + xa) * 4
    stop = off + ((yb - 1) * nx + xb) * 4 - 1
    raw = np.frombuffer(_get(B + key, (start, stop)), dtype='>f4')
    full = np.concatenate([raw, np.zeros(nx - (xb - xa), '>f4')]).reshape(yb - ya, nx)
    out[ya - y0:yb - y0, xa - x0:xb - x0] = full[:, :xb - xa]
    ws = w.deepcopy(); ws.wcs.crpix = ws.wcs.crpix - np.array([x0, y0])
    return out, ws
